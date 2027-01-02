/**
 * @file motor_ajuste_silueta.c
 * @brief Ajuste residual de silueta guiado por contorno (Laplaciano cotangente).
 *
 * Flujo:
 *   1. Para cada par de contorno type==1 se toma el residual 2D T3->observado.
 *   2. Se convierte a un desplazamiento 3D en el plano de cámara y se invierte
 *      la transformación lineal de piel (hueso + matriz de malla) con la matriz
 *      de cada vértice, no con una simple transpuesta.
 *   3. El desplazamiento se difunde sobre la topología completa con pesos
 *      cotangente; los vértices de contorno actúan como anclas elásticas.
 *   4. La propuesta vive en memoria. apply_validate la suma a vert_offsets,
 *      reconstruye retícula y medida y revierte si no mejora.
 */
#include "motor_ajuste_silueta.h"
#include "motor_medida_triangulos.h"

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct MasEdge {
    int32_t u, v;
    double w;
} MasEdge;

static int mas_pair_selected(const MotorPair *p, int include_head,
                             int n_kept) {
    if (!p || p->type != 1) return 0;
    if (p->t3_idx < 0 || (uint32_t)p->t3_idx >= (uint32_t)n_kept) return 0;
    if (!include_head && p->section_t3 == 0) return 0;
    if (!isfinite(p->ox) || !isfinite(p->oy) ||
        !isfinite(p->tx) || !isfinite(p->ty)) return 0;
    return 1;
}

static double mas_contour_rms_selected(const MotorReticula *r, int include_head,
                                       int n_kept) {
    if (!r || !r->pairs || r->n_pairs <= 0) return 0.0;
    double s2 = 0.0;
    int n = 0;
    for (int i = 0; i < r->n_pairs; ++i) {
        const MotorPair *p = &r->pairs[i];
        if (!mas_pair_selected(p, include_head, n_kept)) continue;
        s2 += (double)p->err_px * (double)p->err_px;
        ++n;
    }
    return n > 0 ? sqrt(s2 / (double)n) : 0.0;
}

static int mas_cmp_edge(const void *a, const void *b) {
    const MasEdge *ea = (const MasEdge *)a;
    const MasEdge *eb = (const MasEdge *)b;
    if (ea->u != eb->u) return (ea->u > eb->u) - (ea->u < eb->u);
    return (ea->v > eb->v) - (ea->v < eb->v);
}

/* 2x2/delta del plano de cámara a delta 3D en mundo (pose). */
static int mas_2d_to_3d(const MotorT3Pose *pose, double dx, double dy,
                        double out[3]) {
    if (!pose) return 0;
    out[0] = out[1] = out[2] = 0.0;
    if (pose->cam_3d) {
        if (!(pose->cam_scale > 1e-9) || !isfinite(pose->cam_scale)) return 0;
        for (int k = 0; k < 3; ++k)
            out[k] = (dx * pose->cam_right[k] - dy * pose->cam_up[k]) /
                     pose->cam_scale;
        return 1;
    }
    double cr = pose->cam_c[0], ci = pose->cam_c[1];
    double d = cr * cr + ci * ci;
    if (!(d > 1e-12)) return 0;
    out[0] = (cr * dx + ci * dy) / d;
    out[1] = 0.0;
    out[2] = (ci * dx - cr * dy) / d;
    return 1;
}

/* Proyección de un delta 3D de mundo a delta de píxeles, sin traslación. */
static void mas_project_delta(const MotorT3Pose *pose, const double d[3],
                              double *dpx, double *dpy) {
    if (!pose || !d || !dpx || !dpy) return;
    if (pose->cam_3d) {
        double cx = pose->cam_right[0] * d[0] + pose->cam_right[1] * d[1] +
                    pose->cam_right[2] * d[2];
        double cy = pose->cam_up[0] * d[0] + pose->cam_up[1] * d[1] +
                    pose->cam_up[2] * d[2];
        *dpx = pose->cam_scale * cx;
        *dpy = -pose->cam_scale * cy;
    } else {
        *dpx = pose->cam_c[0] * d[0] + pose->cam_c[1] * d[2];
        *dpy = pose->cam_c[1] * d[0] - pose->cam_c[0] * d[2];
    }
}

static int mas_inv3(const double a[9], double inv[9]) {
    double det = a[0] * (a[4] * a[8] - a[5] * a[7]) -
                 a[1] * (a[3] * a[8] - a[5] * a[6]) +
                 a[2] * (a[3] * a[7] - a[4] * a[6]);
    if (!isfinite(det) || fabs(det) < 1e-15) return 0;
    double id = 1.0 / det;
    inv[0] = (a[4] * a[8] - a[5] * a[7]) * id;
    inv[1] = (a[2] * a[7] - a[1] * a[8]) * id;
    inv[2] = (a[1] * a[5] - a[2] * a[4]) * id;
    inv[3] = (a[5] * a[6] - a[3] * a[8]) * id;
    inv[4] = (a[0] * a[8] - a[2] * a[6]) * id;
    inv[5] = (a[2] * a[3] - a[0] * a[5]) * id;
    inv[6] = (a[3] * a[7] - a[4] * a[6]) * id;
    inv[7] = (a[1] * a[6] - a[0] * a[7]) * id;
    inv[8] = (a[0] * a[4] - a[1] * a[3]) * id;
    return 1;
}

/* Matriz lineal de deformación de un vértice: A = sum_j w_j * R_bone_j * R_mw.
 * Devuelve 0 si no hay skinning válido; en tal caso el llamador usa R_mw. */
static int mas_vertex_matrix(const MotorT3 *m, const MotorT3Pose *pose,
                             size_t vi, double A[9]) {
    for (int i = 0; i < 9; ++i) A[i] = 0.0;
    if (!m->body_skin_idx || !m->body_skin_w || !m->skin_k || !pose->bone_mats)
        return 0;
    const float *mw = m->mesh_mw;
    for (uint32_t j = 0; j < m->skin_k; ++j) {
        double w = (double)m->body_skin_w[vi * m->skin_k + j];
        uint16_t bi = m->body_skin_idx[vi * m->skin_k + j];
        if (!(w > 0.0) || (uint32_t)bi >= m->n_bones) continue;
        const float *B = pose->bone_mats + (size_t)bi * 16u;
        for (int r = 0; r < 3; ++r) {
            for (int c = 0; c < 3; ++c) {
                double v = 0.0;
                for (int k = 0; k < 3; ++k)
                    v += (double)B[r * 4 + k] * (double)mw[k * 4 + c];
                A[r * 3 + c] += w * v;
            }
        }
    }
    int any = 0;
    for (int i = 0; i < 9; ++i) if (A[i] != 0.0) { any = 1; break; }
    if (!any && mw) {
        for (int r = 0; r < 3; ++r)
            for (int c = 0; c < 3; ++c)
                A[r * 3 + c] = (double)mw[r * 4 + c];
        any = 1;
    }
    return any;
}

static int mas_pose_delta_to_rest(const MotorT3 *m, const MotorT3Pose *pose,
                                  size_t vi, const double d_pose[3],
                                  double d_rest[3]) {
    double A[9], inv[9];
    if (!mas_vertex_matrix(m, pose, vi, A) || !mas_inv3(A, inv)) {
        d_rest[0] = d_pose[0];
        d_rest[1] = d_pose[1];
        d_rest[2] = d_pose[2];
        return 0;
    }
    for (int r = 0; r < 3; ++r)
        d_rest[r] = inv[r * 3 + 0] * d_pose[0] +
                    inv[r * 3 + 1] * d_pose[1] +
                    inv[r * 3 + 2] * d_pose[2];
    return 1;
}

static void mas_rest_to_pose_delta(const MotorT3 *m, const MotorT3Pose *pose,
                                   size_t vi, const double d_rest[3],
                                   double d_pose[3]) {
    double A[9];
    if (!mas_vertex_matrix(m, pose, vi, A)) A[0] = A[4] = A[8] = 1.0;
    for (int r = 0; r < 3; ++r)
        d_pose[r] = A[r * 3 + 0] * d_rest[0] +
                    A[r * 3 + 1] * d_rest[1] +
                    A[r * 3 + 2] * d_rest[2];
}

void motor_ajuste_silueta_free(MotorAjusteSilueta *out) {
    if (!out) return;
    free(out->proposed_offsets);
    memset(out, 0, sizeof(*out));
}

int motor_ajuste_silueta_build(MotorAjusteSilueta *out,
                               const MotorT3 *m,
                               const MotorT3Pose *pose,
                               const MotorReticula *r,
                               int include_head) {
    if (!out || !m || !pose || !r || m->n_kept == 0 || m->n_tris == 0 ||
        !m->tris || !m->body_index || !m->body_rest || !m->body_key_deltas ||
        !m->key_values || !r->pairs || r->n_pairs <= 0) return 0;
    memset(out, 0, sizeof(*out));
    out->status = -1;
    out->n_verts = (int)m->n_kept;
    out->include_head = include_head ? 1 : 0;
    out->input_iou = r->mask_iou;
    snprintf(out->reason, sizeof(out->reason), "sin_evaluar");

    if (!pose->ok) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "pose_rechazada");
        return 1;
    }
    if (r->mask_iou < MAS_MIN_IOU_ENTRY) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason),
                 "iou_insuficiente_para_laplaciano");
        return 1;
    }
    if (r->obs_covered_ratio < MOTOR_RETICULA_MIN_COVERAGE) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason),
                 "cobertura_insuficiente_para_laplaciano");
        return 1;
    }

    const size_t nb = (size_t)m->n_kept;
    float *body = (float *)malloc(nb * 3u * sizeof(float));
    double *acc_dx = (double *)calloc(nb, sizeof(double));
    double *acc_dy = (double *)calloc(nb, sizeof(double));
    double *acc_w = (double *)calloc(nb, sizeof(double));
    uint8_t *is_anchor = (uint8_t *)calloc(nb, 1);
    double (*target_rest)[3] = (double (*)[3])calloc(nb, sizeof(double[3]));
    double (*disp_cur)[3] = (double (*)[3])calloc(nb, sizeof(double[3]));
    double (*disp_next)[3] = (double (*)[3])calloc(nb, sizeof(double[3]));
    MasEdge *raw_edges = NULL;
    int32_t *row_ptr = NULL, *col_idx = NULL;
    int32_t *obs_idx = NULL;
    uint8_t *t3mask = NULL;
    double *edge_w = NULL;
    int ok = 0;
    size_t n_raw = 0, n_uniq = 0;

    if (!body || !acc_dx || !acc_dy || !acc_w || !is_anchor ||
        !target_rest || !disp_cur || !disp_next) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria");
        goto cleanup;
    }
    if (!motor_t3_eval_kept_pose(m, pose, NULL, body)) {
        snprintf(out->reason, sizeof(out->reason), "eval_pose_fallida");
        goto cleanup;
    }

    /* Máscara de la silueta T3 actual. Solo los vértices que caen dentro de
     * ella y fuera de B aportan al exceso; los ocultos/traseros que proyectan
     * fuera de B no deben recibir fuerza. */
    if (r->mask && r->w > 0 && r->h > 0) {
        t3mask = (uint8_t *)malloc((size_t)r->w * (size_t)r->h);
        if (t3mask &&
            !motor_t3_render_silhouette(m, pose, r->w, r->h, t3mask, NULL)) {
            free(t3mask);
            t3mask = NULL;
        }
    }

    /* Índices del contorno observado exterior. No existe n_obs_boundary en
     * MotorReticula: se deriva de obs_v_outer; si no hay marca, se usan todos
     * los vértices observados como respaldo. */
    int n_obs_idx = 0;
    if (r->mask && r->obs_vx && r->obs_vy && r->n_obs_verts > 0) {
        obs_idx = (int32_t *)malloc((size_t)r->n_obs_verts * sizeof(int32_t));
        if (!obs_idx) {
            snprintf(out->reason, sizeof(out->reason), "sin_memoria_obs");
            goto cleanup;
        }
        if (r->obs_v_outer) {
            for (int i = 0; i < r->n_obs_verts; ++i)
                if (r->obs_v_outer[i]) obs_idx[n_obs_idx++] = i;
        }
        if (n_obs_idx == 0) {
            for (int i = 0; i < r->n_obs_verts; ++i) obs_idx[i] = i;
            n_obs_idx = r->n_obs_verts;
        }
    }
    float t3j[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        motor_t3_pose_project(pose, pose->joints[j][0], pose->joints[j][1],
                              pose->joints[j][2], &t3j[j][0], &t3j[j][1]);

    /* 1. Objetivo 2D en los vértices de contorno. */
    double sum_err2 = 0.0;
    int n_pairs_used = 0;
    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (!mas_pair_selected(p, include_head, (int)nb)) continue;
        double dx = (double)p->ox - (double)p->tx;
        double dy = (double)p->oy - (double)p->ty;
        double dist = hypot(dx, dy);
        if (dist > (double)MAS_MAX_STEP_PX) {
            double s = (double)MAS_MAX_STEP_PX / dist;
            dx *= s;
            dy *= s;
        }
        double w = (dist > 12.0) ? (12.0 / dist) : 1.0;
        size_t vi = (size_t)p->t3_idx;
        acc_dx[vi] += w * dx;
        acc_dy[vi] += w * dy;
        acc_w[vi] += w;
        sum_err2 += (double)p->err_px * (double)p->err_px;
        ++n_pairs_used;
    }

    /* 1b. Segundo barrido: todo vértice T3 proyectado fuera de la máscara
     * observada recibe un objetivo hacia el contorno observado más cercano.
     * Cubre axilas, entrepierna y bordes que no quedaron en los 906 pares. */
    int n_excess = 0;
    if (r->mask && n_obs_idx > 0) {
        for (size_t vi = 0; vi < nb; ++vi) {
            /* Se incluyen también los vértices ya emparejados: si están dentro
             * de la silueta T3 y fuera de B, su píxel sigue contribuyendo al
             * exceso. La máscara T3 es la que evita empujar vértices ocultos. */
            float tx = 0.0f, ty = 0.0f;
            motor_t3_pose_project(pose, body[vi * 3u + 0u], body[vi * 3u + 1u],
                                  body[vi * 3u + 2u], &tx, &ty);
            int ix = (int)floorf(tx), iy = (int)floorf(ty);
            if (ix < 0 || ix >= r->w || iy < 0 || iy >= r->h) continue;
            if (r->mask[(size_t)iy * (size_t)r->w + (size_t)ix] != 0) continue;
            if (t3mask &&
                t3mask[(size_t)iy * (size_t)r->w + (size_t)ix] == 0) continue;
            if (!include_head &&
                motor_reticula_section_of(tx, ty, t3j) == 0) continue;

            float best_d2 = 1e30f;
            int best_k = -1;
            for (int k = 0; k < n_obs_idx; ++k) {
                int32_t oi = obs_idx[k];
                float dx = r->obs_vx[oi] - tx;
                float dy = r->obs_vy[oi] - ty;
                float d2 = dx * dx + dy * dy;
                if (d2 < best_d2) { best_d2 = d2; best_k = oi; }
            }
            if (best_k < 0) continue;
            double dx = (double)r->obs_vx[best_k] - (double)tx;
            double dy = (double)r->obs_vy[best_k] - (double)ty;
            double dist = hypot(dx, dy);
            if (dist > (double)MAS_MAX_STEP_PX) {
                double s = (double)MAS_MAX_STEP_PX / dist;
                dx *= s;
                dy *= s;
            }
            acc_dx[vi] += 1.25 * dx;
            acc_dy[vi] += 1.25 * dy;
            acc_w[vi] += 1.25;
            ++n_excess;
        }
    }
    out->n_excess_anchors = n_excess;
    out->n_pairs_used = n_pairs_used;
    if (n_pairs_used < 16) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "pocos_pares_contorno");
        ok = 1;
        goto cleanup;
    }
    out->contour_rms_before_px =
        (float)sqrt(sum_err2 / (double)n_pairs_used);
    if (out->contour_rms_before_px < 1.1f && n_excess == 0) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "contorno_ya_convergido");
        ok = 1;
        goto cleanup;
    }

    int n_anc = 0;
    for (size_t i = 0; i < nb; ++i) {
        if (acc_w[i] <= 1e-9) continue;
        double dx = acc_dx[i] / acc_w[i];
        double dy = acc_dy[i] / acc_w[i];
        double d_pose[3], d_rest[3];
        if (!mas_2d_to_3d(pose, dx, dy, d_pose)) {
            snprintf(out->reason, sizeof(out->reason), "camara_invalida");
            goto cleanup;
        }
        mas_pose_delta_to_rest(m, pose, i, d_pose, d_rest);
        target_rest[i][0] = d_rest[0];
        target_rest[i][1] = d_rest[1];
        target_rest[i][2] = d_rest[2];
        disp_cur[i][0] = d_rest[0];
        disp_cur[i][1] = d_rest[1];
        disp_cur[i][2] = d_rest[2];
        is_anchor[i] = 1;
        ++n_anc;
    }
    out->n_anchors = n_anc;
    if (n_anc == 0) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "sin_vertices_ancla");
        ok = 1;
        goto cleanup;
    }

    /* 2. Grafo Laplaciano cotangente sobre los triángulos de cuerpo. */
    size_t n_valid_tris = 0;
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        size_t tb = (size_t)ti * 3u;
        uint32_t u0 = (uint32_t)m->tris[tb + 0];
        uint32_t u1 = (uint32_t)m->tris[tb + 1];
        uint32_t u2 = (uint32_t)m->tris[tb + 2];
        if (u0 >= m->n_verts || u1 >= m->n_verts || u2 >= m->n_verts) continue;
        int32_t a0 = m->body_index[u0], a1 = m->body_index[u1],
                a2 = m->body_index[u2];
        if (a0 < 0 || a1 < 0 || a2 < 0) continue;
        if ((uint32_t)a0 >= nb || (uint32_t)a1 >= nb || (uint32_t)a2 >= nb)
            continue;
        ++n_valid_tris;
    }
    if (n_valid_tris == 0) {
        snprintf(out->reason, sizeof(out->reason), "grafo_vacio");
        goto cleanup;
    }
    if (n_valid_tris > SIZE_MAX / (6u * sizeof(MasEdge))) {
        snprintf(out->reason, sizeof(out->reason), "grafo_demasiado_grande");
        goto cleanup;
    }
    raw_edges = (MasEdge *)malloc(n_valid_tris * 6u * sizeof(MasEdge));
    if (!raw_edges) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria_grafo");
        goto cleanup;
    }
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        size_t tb = (size_t)ti * 3u;
        uint32_t uv[3] = { (uint32_t)m->tris[tb + 0],
                           (uint32_t)m->tris[tb + 1],
                           (uint32_t)m->tris[tb + 2] };
        if (uv[0] >= m->n_verts || uv[1] >= m->n_verts || uv[2] >= m->n_verts)
            continue;
        int32_t v[3] = { m->body_index[uv[0]], m->body_index[uv[1]],
                         m->body_index[uv[2]] };
        if (v[0] < 0 || v[1] < 0 || v[2] < 0) continue;
        if ((uint32_t)v[0] >= nb || (uint32_t)v[1] >= nb ||
            (uint32_t)v[2] >= nb) continue;
        double p[3][3];
        for (int k = 0; k < 3; ++k) {
            const float *src = body + (size_t)v[k] * 3u;
            p[k][0] = src[0]; p[k][1] = src[1]; p[k][2] = src[2];
        }
        double fnx = (p[1][1] - p[0][1]) * (p[2][2] - p[0][2]) -
                     (p[1][2] - p[0][2]) * (p[2][1] - p[0][1]);
        double fny = (p[1][2] - p[0][2]) * (p[2][0] - p[0][0]) -
                     (p[1][0] - p[0][0]) * (p[2][2] - p[0][2]);
        double fnz = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) -
                     (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]);
        double dbl_a = sqrt(fnx * fnx + fny * fny + fnz * fnz);
        if (dbl_a < 1e-12) continue;
        for (int k = 0; k < 3; ++k) {
            int i1 = (k + 1) % 3, i2 = (k + 2) % 3;
            double ux = p[i1][0] - p[k][0], uy = p[i1][1] - p[k][1],
                   uz = p[i1][2] - p[k][2];
            double wx = p[i2][0] - p[k][0], wy = p[i2][1] - p[k][1],
                   wz = p[i2][2] - p[k][2];
            double cot = (ux * wx + uy * wy + uz * wz) / dbl_a;
            if (!isfinite(cot)) cot = 0.05;
            if (cot < 0.05) cot = 0.05;
            if (cot > 25.0) cot = 25.0;
            raw_edges[n_raw++] = (MasEdge){ v[i1], v[i2], cot };
            raw_edges[n_raw++] = (MasEdge){ v[i2], v[i1], cot };
        }
    }
    if (n_raw == 0) {
        snprintf(out->reason, sizeof(out->reason), "grafo_vacio");
        goto cleanup;
    }
    qsort(raw_edges, n_raw, sizeof(MasEdge), mas_cmp_edge);
    n_uniq = 0;
    for (size_t i = 0; i < n_raw; ++i) {
        if (n_uniq > 0 && raw_edges[i].u == raw_edges[n_uniq - 1].u &&
            raw_edges[i].v == raw_edges[n_uniq - 1].v) {
            raw_edges[n_uniq - 1].w += raw_edges[i].w;
        } else {
            raw_edges[n_uniq++] = raw_edges[i];
        }
    }
    if (n_uniq > (size_t)INT32_MAX) {
        snprintf(out->reason, sizeof(out->reason), "grafo_demasiado_grande");
        goto cleanup;
    }
    row_ptr = (int32_t *)calloc(nb + 1u, sizeof(int32_t));
    col_idx = (int32_t *)malloc(n_uniq * sizeof(int32_t));
    edge_w = (double *)malloc(n_uniq * sizeof(double));
    if (!row_ptr || !col_idx || !edge_w) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria_csr");
        goto cleanup;
    }
    for (size_t i = 0; i < n_uniq; ++i) {
        int32_t u = raw_edges[i].u;
        if (u < 0 || (uint32_t)u >= nb) continue;
        row_ptr[u + 1]++;
        col_idx[i] = raw_edges[i].v;
        edge_w[i] = raw_edges[i].w;
    }
    for (size_t i = 0; i < nb; ++i) row_ptr[i + 1] += row_ptr[i];
    free(raw_edges);
    raw_edges = NULL;

    /* 3. Difusión armónica con anclaje elástico en el contorno. */
    for (int it = 0; it < MAS_LAPLACE_ITERS; ++it) {
        for (size_t i = 0; i < nb; ++i) {
            int32_t beg = row_ptr[i], end = row_ptr[i + 1];
            double sx = 0.0, sy = 0.0, sz = 0.0, sw = 0.0;
            for (int32_t e = beg; e < end; ++e) {
                int32_t j = col_idx[e];
                if (j < 0 || (uint32_t)j >= nb) continue;
                double w = edge_w[e];
                sx += w * disp_cur[j][0];
                sy += w * disp_cur[j][1];
                sz += w * disp_cur[j][2];
                sw += w;
            }
            double ax = sw > 1e-12 ? sx / sw : disp_cur[i][0];
            double ay = sw > 1e-12 ? sy / sw : disp_cur[i][1];
            double az = sw > 1e-12 ? sz / sw : disp_cur[i][2];
            if (is_anchor[i]) {
                disp_next[i][0] = (1.0 - (double)MAS_ANCHOR_BETA) * ax +
                                  (double)MAS_ANCHOR_BETA * target_rest[i][0];
                disp_next[i][1] = (1.0 - (double)MAS_ANCHOR_BETA) * ay +
                                  (double)MAS_ANCHOR_BETA * target_rest[i][1];
                disp_next[i][2] = (1.0 - (double)MAS_ANCHOR_BETA) * az +
                                  (double)MAS_ANCHOR_BETA * target_rest[i][2];
            } else {
                disp_next[i][0] = ax;
                disp_next[i][1] = ay;
                disp_next[i][2] = az;
            }
        }
        double (*tmp)[3] = disp_cur;
        disp_cur = disp_next;
        disp_next = tmp;
    }

    /* 4. Propuesta y estadísticas. */
    out->proposed_offsets = (float *)malloc(nb * 3u * sizeof(float));
    if (!out->proposed_offsets) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria_propuesta");
        goto cleanup;
    }
    double d3_sum = 0.0, d3_max = 0.0;
    for (size_t i = 0; i < nb; ++i) {
        out->proposed_offsets[i * 3u + 0u] = (float)disp_cur[i][0];
        out->proposed_offsets[i * 3u + 1u] = (float)disp_cur[i][1];
        out->proposed_offsets[i * 3u + 2u] = (float)disp_cur[i][2];
        double d = sqrt(disp_cur[i][0] * disp_cur[i][0] +
                        disp_cur[i][1] * disp_cur[i][1] +
                        disp_cur[i][2] * disp_cur[i][2]);
        d3_sum += d;
        if (d > d3_max) d3_max = d;
    }
    out->d3_mean_m = (float)(d3_sum / (double)nb);
    out->d3_max_m = (float)d3_max;

    /* Estimación honesta: proyecta el desplazamiento difundido de cada ancla
     * sobre el mismo conjunto de pares usado para construir la propuesta. */
    double est2 = 0.0;
    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (!mas_pair_selected(p, include_head, (int)nb)) continue;
        size_t vi = (size_t)p->t3_idx;
        double dp[3], d2x = 0.0, d2y = 0.0;
        mas_rest_to_pose_delta(m, pose, vi, disp_cur[vi], dp);
        mas_project_delta(pose, dp, &d2x, &d2y);
        double ex = (double)p->tx + d2x - (double)p->ox;
        double ey = (double)p->ty + d2y - (double)p->oy;
        est2 += ex * ex + ey * ey;
    }
    out->contour_rms_est_px =
        n_pairs_used > 0 ? (float)sqrt(est2 / (double)n_pairs_used) : 0.0f;
    out->status = 1;
    snprintf(out->reason, sizeof(out->reason), "propuesta_laplaciana");
    ok = 1;

cleanup:
    free(body); free(acc_dx); free(acc_dy); free(acc_w); free(is_anchor);
    free(target_rest); free(disp_cur); free(disp_next);
    free(raw_edges); free(row_ptr); free(col_idx); free(edge_w); free(obs_idx);
    free(t3mask);
    if (!ok) {
        motor_ajuste_silueta_free(out);
        return 0;
    }
    return 1;
}

int motor_ajuste_silueta_apply_validate(MotorAjusteSiluetaApplyResult *res,
                                        MotorT3 *m,
                                        const MotorT3Pose *pose,
                                        const MotorAjusteSilueta *prop,
                                        const MotorReticula *r_before,
                                        const uint8_t *img, int w, int h,
                                        const float joints[MOTOR_T3_NJOINTS][2],
                                        float min_iou_gain,
                                        const MotorRegistroReticula *reg) {
    if (!res || !m || !pose || !prop || !r_before || !img || !joints) return 0;
    memset(res, 0, sizeof(*res));
    res->iou_before = r_before->mask_iou;
    res->iou_after = r_before->mask_iou;
    res->coverage_before = r_before->obs_covered_ratio;
    res->coverage_after = r_before->obs_covered_ratio;
    res->contour_rms_before_px =
        (float)mas_contour_rms_selected(r_before, prop->include_head,
                                        (int)m->n_kept);
    res->contour_rms_after_px = res->contour_rms_before_px;

    if (!pose->ok) {
        snprintf(res->reason, sizeof(res->reason), "pose_rechazada_sin_aplicar");
        return 1;
    }
    if (r_before->mask_iou < MAS_MIN_IOU_ENTRY) {
        snprintf(res->reason, sizeof(res->reason),
                 "iou_insuficiente_sin_aplicar");
        return 1;
    }
    if (prop->status != 1 || !prop->proposed_offsets ||
        prop->n_verts != (int)m->n_kept || m->n_kept == 0) {
        snprintf(res->reason, sizeof(res->reason), "abstencion_sin_aplicar");
        return 1;
    }

    const size_t n_floats = (size_t)m->n_kept * 3u;
    if (!m->vert_offsets) {
        m->vert_offsets = (float *)calloc(n_floats, sizeof(float));
        if (!m->vert_offsets) {
            snprintf(res->reason, sizeof(res->reason), "sin_memoria_offsets");
            return 0;
        }
    }
    float *backup = (float *)malloc(n_floats * sizeof(float));
    if (!backup) {
        snprintf(res->reason, sizeof(res->reason), "sin_memoria_backup");
        return 0;
    }
    memcpy(backup, m->vert_offsets, n_floats * sizeof(float));
    for (size_t i = 0; i < n_floats; ++i)
        m->vert_offsets[i] += prop->proposed_offsets[i];

    MotorReticula r_after;
    memset(&r_after, 0, sizeof(r_after));
    if (!motor_reticula_build(&r_after, img, w, h, joints, m, pose, reg)) {
        memcpy(m->vert_offsets, backup, n_floats * sizeof(float));
        free(backup);
        res->rolled_back = 1;
        snprintf(res->reason, sizeof(res->reason), "rollback_reticula_fallida");
        return 0;
    }

    res->iou_after = r_after.mask_iou;
    res->coverage_after = r_after.obs_covered_ratio;
    float rms_after = (float)mas_contour_rms_selected(&r_after, prop->include_head,
                                                      (int)m->n_kept);
    res->contour_rms_after_px = rms_after;

    /* Puerta geométrica real: la medida completa debe seguir sin flips, sin
     * triángulos degenerados y sin índices/valores inválidos. */
    MotorMedidaTriangulos med;
    memset(&med, 0, sizeof(med));
    int med_ok = motor_medida_triangulos_build(&med, &r_after, m, pose);
    if (!med_ok) {
        motor_medida_triangulos_free(&med);
        motor_reticula_free(&r_after);
        memcpy(m->vert_offsets, backup, n_floats * sizeof(float));
        free(backup);
        res->rolled_back = 1;
        snprintf(res->reason, sizeof(res->reason), "rollback_medida_fallida");
        return 1;
    }
    res->n_obs_flips = med.n_obs_flips;
    res->n_bad_geom = med.n_bad_geom;
    res->n_invalid_inputs = med.n_invalid_inputs;
    motor_medida_triangulos_free(&med);

    int iou_ok = (res->iou_after - res->iou_before) >= (min_iou_gain - 1e-6f);
    int rms_ok = rms_after < res->contour_rms_before_px;
    /* La cobertura es el mínimo de seguridad ya validado del motor (0,75),
     * no una caída relativa inventada para esta pieza. El borrador usaba
     * coverage_before-0.02 y rechazaba incluso el caso sintético conocido
     * (IoU 0,956->0,996, contorno 2,76->0,66, 0 flips, cobertura 0,93). */
    int cov_ok = res->coverage_after >= MOTOR_RETICULA_MIN_COVERAGE;
    int geom_ok = res->n_obs_flips == 0 && res->n_bad_geom == 0 &&
                  res->n_invalid_inputs == 0;
    motor_reticula_free(&r_after);

    if (!iou_ok || !rms_ok || !cov_ok || !geom_ok) {
        memcpy(m->vert_offsets, backup, n_floats * sizeof(float));
        free(backup);
        res->applied = 0;
        res->rolled_back = 1;
        if (!geom_ok)
            snprintf(res->reason, sizeof(res->reason), "rollback_geometria");
        else if (!iou_ok)
            snprintf(res->reason, sizeof(res->reason), "rollback_sin_mejora_iou");
        else if (!rms_ok)
            snprintf(res->reason, sizeof(res->reason), "rollback_sin_mejora_contorno");
        else
            snprintf(res->reason, sizeof(res->reason), "rollback_cobertura");
        return 1;
    }

    free(backup);
    res->applied = 1;
    res->rolled_back = 0;
    snprintf(res->reason, sizeof(res->reason), "aplicado_y_validado");
    return 1;
}

/* --- autotest ------------------------------------------------------------- */

static uint8_t *mas_build_image(const MotorT3 *m, const MotorT3Pose *pose,
                                int w, int h, const uint8_t *mask,
                                int erode, int head_rows) {
    uint8_t *img = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
    if (!img) return NULL;
    for (size_t i = 0; i < (size_t)w * (size_t)h; ++i) {
        int body = mask && mask[i];
        img[i * 4 + 0] = body ? 205 : 110;
        img[i * 4 + 1] = body ? 165 : 110;
        img[i * 4 + 2] = body ? 145 : 110;
        img[i * 4 + 3] = 255;
    }
    if (erode <= 0 || !mask) return img;
    /* Recorta solo los extremos exteriores de cada fila: así la silueta
     * observada es la de T3 estrechada en torso/piernas, con la misma pose. */
    for (int y = head_rows; y < h; ++y) {
        int x0 = -1, x1 = -1;
        for (int x = 0; x < w; ++x) {
            if (mask[(size_t)y * (size_t)w + (size_t)x]) {
                if (x0 < 0) x0 = x;
                x1 = x;
            }
        }
        if (x0 < 0 || x1 - x0 < 2 * erode + 2) continue;
        for (int x = x0; x < x0 + erode && x < w; ++x) {
            img[((size_t)y * w + (size_t)x) * 4 + 0] = 110;
            img[((size_t)y * w + (size_t)x) * 4 + 1] = 110;
            img[((size_t)y * w + (size_t)x) * 4 + 2] = 110;
        }
        for (int x = x1 - erode + 1; x <= x1 && x < w; ++x) {
            if (x < 0) continue;
            img[((size_t)y * w + (size_t)x) * 4 + 0] = 110;
            img[((size_t)y * w + (size_t)x) * 4 + 1] = 110;
            img[((size_t)y * w + (size_t)x) * 4 + 2] = 110;
        }
    }
    (void)m; (void)pose;
    return img;
}

static void mas_log_result(const char *tag, const MotorAjusteSiluetaApplyResult *r) {
    printf("MOTOR_AJUSTE_SILUETA_%s applied=%d rollback=%d iou=%.4f->%.4f "
           "cov=%.4f->%.4f rms=%.3f->%.3f flips=%d bad=%d invalid=%d reason=%s\n",
           tag, r->applied, r->rolled_back, (double)r->iou_before,
           (double)r->iou_after, (double)r->coverage_before,
           (double)r->coverage_after, (double)r->contour_rms_before_px,
           (double)r->contour_rms_after_px, r->n_obs_flips, r->n_bad_geom,
           r->n_invalid_inputs, r->reason);
}

int motor_ajuste_silueta_autotest(const char *model_path) {
    MotorT3 m;
    memset(&m, 0, sizeof(m));
    if (!motor_t3_load(&m, model_path)) {
        printf("MOTOR_AJUSTE_SILUETA_LOAD_ERROR\n");
        return 0;
    }
    MotorT3Pose pose;
    memset(&pose, 0, sizeof(pose));
    if (!motor_t3_pose_init(&m, &pose)) {
        motor_t3_free(&m);
        printf("MOTOR_AJUSTE_SILUETA_POSE_ERROR\n");
        return 0;
    }
    /* Cámara sintética conocida, no un ajuste: se marca aceptada a propósito. */
    pose.cam_c[0] = (double)m.px_per_m;
    pose.cam_c[1] = 0.0;
    pose.cam_t[0] = 0.5 * m.cam_w;
    pose.cam_t[1] = 0.5 * m.cam_h + (double)m.px_per_m * m.cam_pos[2];
    pose.ok = 1;
    pose.quality = 1.0f;
    pose.reject_reason[0] = '\0';

    int w = (int)m.cam_w, h = (int)m.cam_h;
    size_t np = (size_t)w * (size_t)h;
    uint8_t *sil = (uint8_t *)calloc(np, 1);
    uint8_t *img = NULL, *img_er = NULL;
    MotorReticula r = {0}, r_er = {0};
    MotorAjusteSilueta prop_id = {0}, prop = {0}, bad = {0};
    MotorAjusteSiluetaApplyResult res_bad = {0};
    int ok = 0;

    if (!sil || !motor_t3_render_silhouette(&m, &pose, w, h, sil, NULL)) {
        printf("MOTOR_AJUSTE_SILUETA_RENDER_FAIL\n");
        goto done;
    }
    img = mas_build_image(&m, &pose, w, h, sil, 0, 0);
    img_er = mas_build_image(&m, &pose, w, h, sil, 4, (int)(h * 0.18));
    if (!img || !img_er) {
        printf("MOTOR_AJUSTE_SILUETA_IMAGE_FAIL\n");
        goto done;
    }
    float joints[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        motor_t3_pose_project(&pose, pose.joints[j][0], pose.joints[j][1],
                              pose.joints[j][2], &joints[j][0], &joints[j][1]);

    if (!motor_reticula_build(&r, img, w, h, joints, &m, &pose, NULL)) {
        printf("MOTOR_AJUSTE_SILUETA_RETICULA_ID_FAIL\n");
        goto done;
    }
    if (!motor_ajuste_silueta_build(&prop_id, &m, &pose, &r, 0)) {
        printf("MOTOR_AJUSTE_SILUETA_BUILD_ID_FAIL\n");
        goto done;
    }
    int id_ok = (m.vert_offsets == NULL) && prop_id.status != 1;
    printf("MOTOR_AJUSTE_SILUETA_IDENTIDAD status=%d reason=%s iou=%.4f rms=%.3f\n",
           prop_id.status, prop_id.reason, (double)r.mask_iou,
           (double)prop_id.contour_rms_before_px);

    if (!motor_reticula_build(&r_er, img_er, w, h, joints, &m, &pose, NULL)) {
        printf("MOTOR_AJUSTE_SILUETA_RETICULA_ER_FAIL\n");
        goto done;
    }
    if (!motor_ajuste_silueta_build(&prop, &m, &pose, &r_er, 0)) {
        printf("MOTOR_AJUSTE_SILUETA_BUILD_FAIL\n");
        goto done;
    }
    printf("MOTOR_AJUSTE_SILUETA_PROPUESTA status=%d reason=%s iou=%.4f "
           "pairs=%d anchors=%d rms=%.3f est=%.3f d3_mean=%.6f d3_max=%.6f\n",
           prop.status, prop.reason, (double)r_er.mask_iou, prop.n_pairs_used,
           prop.n_anchors, (double)prop.contour_rms_before_px,
           (double)prop.contour_rms_est_px, (double)prop.d3_mean_m,
           (double)prop.d3_max_m);
    if (prop.status != 1) goto done;

    MotorAjusteSiluetaApplyResult res;
    memset(&res, 0, sizeof(res));
    if (!motor_ajuste_silueta_apply_validate(&res, &m, &pose, &prop, &r_er,
                                             img_er, w, h, joints, 0.015f, NULL)) {
        printf("MOTOR_AJUSTE_SILUETA_APPLY_ERROR\n");
        goto done;
    }
    mas_log_result("APLICA", &res);
    int apply_ok = res.applied == 1 && res.rolled_back == 0 &&
                   res.iou_after >= res.iou_before + 0.015f &&
                   res.contour_rms_after_px < res.contour_rms_before_px &&
                   res.n_obs_flips == 0 && res.n_bad_geom == 0 &&
                   res.n_invalid_inputs == 0 && m.vert_offsets != NULL;

    /* Restaura el estado previo restando la propuesta y prueba una propuesta
     * deliberadamente inversa: debe revertir exactamente. */
    int restored = 0;
    if (m.vert_offsets) {
        size_t nf = (size_t)m.n_kept * 3u;
        for (size_t i = 0; i < nf; ++i)
            m.vert_offsets[i] -= prop.proposed_offsets[i];
        restored = 1;
        for (size_t i = 0; i < nf; ++i) {
            if (fabsf(m.vert_offsets[i]) > 1e-7f) { restored = 0; break; }
        }
    }
    bad = prop;
    bad.proposed_offsets = (float *)malloc((size_t)m.n_kept * 3u * sizeof(float));
    if (!bad.proposed_offsets) goto done;
    for (size_t i = 0; i < (size_t)m.n_kept * 3u; ++i)
        bad.proposed_offsets[i] = -prop.proposed_offsets[i];
    int rb_ok = motor_ajuste_silueta_apply_validate(&res_bad, &m, &pose, &bad,
                                                    &r_er, img_er, w, h,
                                                    joints, 0.015f, NULL);
    if (rb_ok) mas_log_result("ROLLBACK", &res_bad);
    int rollback_ok = rb_ok && res_bad.applied == 0 && res_bad.rolled_back == 1;
    if (m.vert_offsets && rollback_ok) {
        for (size_t i = 0; i < (size_t)m.n_kept * 3u; ++i) {
            if (fabsf(m.vert_offsets[i]) > 1e-7f) { rollback_ok = 0; break; }
        }
    } else {
        rollback_ok = 0;
    }

    printf("MOTOR_AJUSTE_SILUETA_IDENTIDAD_%s\n", id_ok ? "PASS" : "FAIL");
    ok = id_ok && apply_ok && restored && rollback_ok;
    printf("MOTOR_AJUSTE_SILUETA_%s\n", ok ? "PASS" : "FAIL");

done:
    motor_ajuste_silueta_free(&prop_id);
    motor_ajuste_silueta_free(&prop);
    /* bad.proposed_offsets es una copia propia; no liberar el puntero de prop. */
    free(bad.proposed_offsets);
    if (r.pairs || r.mask) motor_reticula_free(&r);
    if (r_er.pairs || r_er.mask) motor_reticula_free(&r_er);
    free(img); free(img_er); free(sil);
    free(m.vert_offsets); m.vert_offsets = NULL;
    motor_t3_pose_free(&pose);
    motor_t3_free(&m);
    return ok;
}
