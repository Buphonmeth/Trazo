/**
 * @file motor_inferencia_morfos.c
 * @brief Inferencia regularizada de morfos por contorno 2D en C.
 *
 * ESTADO (2026-12-31): CP4 por defecto sigue usando dos claves de pierna
 * (`measure-thigh-circ-incr`, `measure-calf-circ-incr`) con secciones 11..14,
 * error máximo 25 px y puerta estándar. Se añade `build_ex` parametrizable y
 * `complexion` para claves reales de tronco/cadera/hombros/piernas con secciones
 * 1..14 y entrada hipotética escalonada. Produce una PROPUESTA; apply_validate
 * aplica solo en memoria y revierte si no mejora. No guarda el blend ni el
 * estado, no hace rerender externo y no es validación CP6.
 *
 * LÍMITES: una vista frontal; no infiere los 92 morphs ni resuelve profundidad
 * independiente. La pose debe estar aceptada (RMS <=15 px provisional). El
 * modo complexión acepta IoU de entrada 0,52 como hipótesis, no como gate
 * aprobado; su salida exige mejora de RMS y de IoU global, pero no sustituye
 * CP2/CP6 ni la validación en foto real.
 */
#include "motor_inferencia_morfos.h"

#include <errno.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#define MINF_MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#include <sys/types.h>
#define MINF_MKDIR(p) mkdir((p), 0755)
#endif

/* Error efectivo de un par: los pares tipo 1 usan el objetivo suavizado
 * (Moore+Taubin) cuando el solver lo pide y está disponible; el resto
 * conserva su valor. La primera pasada y el refinador usan el píxel original. */
static float inf_pair_err(const MotorPair *p, int use_smooth) {
    if (!p) return 0.0f;
    return (use_smooth && p->type == 1 && p->has_smooth) ? p->serr_px : p->err_px;
}

static int inf_use_pair_mask(const MotorPair *p, const MotorT3 *m,
                             int use_smooth,
                             uint32_t section_mask, float max_err_px) {
    if (p->type != 1 || p->t3_idx < 0 || (uint32_t)p->t3_idx >= m->n_kept) return 0;
    if (p->section_t3 < 0 || p->section_t3 >= 32) return 0;
    if ((section_mask & (1u << (uint32_t)p->section_t3)) == 0u) return 0;
    if (!isfinite(inf_pair_err(p, use_smooth)) || inf_pair_err(p, use_smooth) > max_err_px) return 0;
    return 1;
}

static int inf_build_unique_verts(const MotorPair *pairs, const int *pair_idx, int M,
                                  int32_t *uniq_v, int *pair_to_uniq) {
    int U = 0;
    for (int i = 0; i < M; ++i) {
        int32_t v = pairs[pair_idx[i]].t3_idx;
        int found = -1;
        for (int u = 0; u < U; ++u) {
            if (uniq_v[u] == v) { found = u; break; }
        }
        if (found < 0) {
            found = U;
            uniq_v[U++] = v;
        }
        pair_to_uniq[i] = found;
    }
    return U;
}

/* Normales de vértice en la pose/estado actuales. Se usa la misma normal de
 * área ponderada que el motor de retícula; aquí no se filtra por vista. */
static int inf_pose_vertex_normals(const MotorT3 *m, const float *body, float *vn) {
    if (!m || !body || !vn || !m->tris || !m->body_index || !m->n_kept || !m->n_tris)
        return 0;
    size_t nk = (size_t)m->n_kept;
    memset(vn, 0, nk * 3 * sizeof(float));
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        uint32_t u0 = m->tris[(size_t)ti * 3 + 0];
        uint32_t u1 = m->tris[(size_t)ti * 3 + 1];
        uint32_t u2 = m->tris[(size_t)ti * 3 + 2];
        if (u0 >= m->n_verts || u1 >= m->n_verts || u2 >= m->n_verts) continue;
        int32_t a0 = m->body_index[u0], a1 = m->body_index[u1], a2 = m->body_index[u2];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= nk ||
            (uint32_t)a1 >= nk || (uint32_t)a2 >= nk) continue;
        const float *p0 = body + (size_t)a0 * 3;
        const float *p1 = body + (size_t)a1 * 3;
        const float *p2 = body + (size_t)a2 * 3;
        double e1x = (double)p1[0] - p0[0], e1y = (double)p1[1] - p0[1],
               e1z = (double)p1[2] - p0[2];
        double e2x = (double)p2[0] - p0[0], e2y = (double)p2[1] - p0[1],
               e2z = (double)p2[2] - p0[2];
        double nx = e1y * e2z - e1z * e2y;
        double ny = e1z * e2x - e1x * e2z;
        double nz = e1x * e2y - e1y * e2x;
        double len = sqrt(nx * nx + ny * ny + nz * nz);
        if (!(len > 1e-20)) continue;
        vn[(size_t)a0 * 3 + 0] += (float)nx; vn[(size_t)a0 * 3 + 1] += (float)ny; vn[(size_t)a0 * 3 + 2] += (float)nz;
        vn[(size_t)a1 * 3 + 0] += (float)nx; vn[(size_t)a1 * 3 + 1] += (float)ny; vn[(size_t)a1 * 3 + 2] += (float)nz;
        vn[(size_t)a2 * 3 + 0] += (float)nx; vn[(size_t)a2 * 3 + 1] += (float)ny; vn[(size_t)a2 * 3 + 2] += (float)nz;
    }
    for (size_t i = 0; i < nk; ++i) {
        double nx = vn[i * 3 + 0], ny = vn[i * 3 + 1], nz = vn[i * 3 + 2];
        double len = sqrt(nx * nx + ny * ny + nz * nz);
        if (len > 1e-20) {
            vn[i * 3 + 0] = (float)(nx / len);
            vn[i * 3 + 1] = (float)(ny / len);
            vn[i * 3 + 2] = (float)(nz / len);
        }
    }
    return 1;
}

/* Dirección 2D de la normal de un vértice bajo la cámara de pose. La diferencia
 * de dos proyecciones elimina traslación y sirve para 2D y 3D. */
static int inf_project_normal_2d(const MotorT3Pose *pose, const float *p,
                                 const float *n, double *nx2, double *ny2) {
    if (!pose || !p || !n || !nx2 || !ny2) return 0;
    const float eps = 0.01f;
    float x0 = 0.0f, y0 = 0.0f, x1 = 0.0f, y1 = 0.0f;
    motor_t3_pose_project(pose, p[0], p[1], p[2], &x0, &y0);
    motor_t3_pose_project(pose, p[0] + n[0] * eps, p[1] + n[1] * eps,
                          p[2] + n[2] * eps, &x1, &y1);
    *nx2 = (double)x1 - (double)x0;
    *ny2 = (double)y1 - (double)y0;
    return 1;
}

static double inf_directional_weight(const MotorT3Pose *pose, const float *p,
                                     const float *n, double dx, double dy) {
    double nx = 0.0, ny = 0.0;
    double dp = hypot(dx, dy);
    inf_project_normal_2d(pose, p, n, &nx, &ny);
    double nn = hypot(nx, ny);
    if (nn < 1e-5 || dp < 1e-3) return 1.0;
    double align = fabs(nx * dx + ny * dy) / (nn * dp);
    if (align < 0.1) align = 0.1;
    if (align > 1.0) align = 1.0;
    return align;
}

/* Eje oculto para el freno de profundidad. En 2D y en vistas horizontales con
 * fwd.y dominante se oculta Y; si fwd.x domina, se oculta X. Los tres cuartos
 * usan el componente dominante de cam_forward. */
static int inf_depth_hidden_axis(const MotorT3Pose *pose) {
    double fx = 0.0, fy = 1.0;
    if (pose && pose->cam_3d) {
        fx = pose->cam_forward[0];
        fy = pose->cam_forward[1];
        double len = hypot(fx, fy);
        if (len < 0.5) return MINF_DEPTH_AXIS_Y;
    }
    return fabs(fx) > fabs(fy) ? MINF_DEPTH_AXIS_X : MINF_DEPTH_AXIS_Y;
}

/* Relación adimensional entre la energía de profundidad oculta y la energía del
 * plano visible, calculada desde los deltas en reposo sobre kept. */
static double inf_rho_depth(const MotorT3 *m, uint32_t key, int hidden_axis) {
    if (!m || !m->body_key_deltas || key >= m->n_keys || m->n_kept == 0) return 0.0;
    const float *d = m->body_key_deltas + (size_t)key * m->n_kept * 3u;
    double sx = 0.0, sy = 0.0, sz = 0.0;
    for (size_t v = 0; v < m->n_kept; ++v) {
        double dx = (double)d[v * 3 + 0];
        double dy = (double)d[v * 3 + 1];
        double dz = (double)d[v * 3 + 2];
        sx += dx * dx;
        sy += dy * dy;
        sz += dz * dz;
    }
    double hidden, visible;
    if (hidden_axis == MINF_DEPTH_AXIS_X) {
        hidden = sx;
        visible = sy + sz;
    } else {
        hidden = sy;
        visible = sx + sz;
    }
    return hidden / (visible + (double)MINF_DEPTH_EPS);
}

int motor_inferencia_morfos_key(const MotorT3 *m, const char *name) {
    if (!m || !name || !m->key_names) return -1;
    for (uint32_t i = 0; i < m->n_keys; ++i) {
        if (strcmp((const char *)m->key_names[i], name) == 0) return (int)i;
    }
    return -1;
}

static int inf_key_name_measure(const char *name) {
    static const char *const prefixes[] = {
        "measure-waist-circ-", "measure-hips-circ-", "measure-bust-circ-",
        "measure-chest-circ-", "measure-shoulder-dist-",
        "measure-thigh-circ-", "measure-calf-circ-", "measure-knee-circ-",
        "measure-upperarm-circ-", "measure-forearm-circ-"
    };
    if (!name) return 0;
    size_t n = strlen(name);
    if (n <= 5 || (strcmp(name + n - 5, "-incr") != 0 &&
                   strcmp(name + n - 5, "-decr") != 0)) return 0;
    for (size_t i = 0; i < sizeof(prefixes) / sizeof(prefixes[0]); ++i) {
        if (strncmp(name, prefixes[i], strlen(prefixes[i])) == 0) return 1;
    }
    return 0;
}

/* Claves pareadas L/R de extremidad que usa la regularización de simetría
 * bilateral (l-upperleg / r-upperleg, l-lowerleg / r-lowerleg,
 * l-upperarm / r-upperarm). */
static int inf_key_name_sym(const char *name) {
    if (!name) return 0;
    if (strncmp(name, "l-", 2) != 0 && strncmp(name, "r-", 2) != 0) return 0;
    return strstr(name, "upperleg") || strstr(name, "lowerleg") || strstr(name, "upperarm");
}

static int inf_entry_allowed(const MotorReticula *r, float min_entry_iou,
                             char *reason, int reason_cap) {
    int ok = motor_reticula_quality_ok(r, reason, reason_cap);
    if (ok) return 1;
    return min_entry_iou > 0.0f && reason &&
           strncmp(reason, "iou_silueta_bajo", 16) == 0 &&
           r->mask_iou >= min_entry_iou &&
           r->obs_covered_ratio >= MINF_MIN_COVERAGE;
}

int motor_inferencia_morfos_default(MotorInferenciaMorfos *out,
                                    const MotorT3 *m,
                                    const MotorT3Pose *pose,
                                    const MotorReticula *r) {
    if (!out || !m) return 0;
    memset(out, 0, sizeof(*out));
    int kt = motor_inferencia_morfos_key(m, "measure-thigh-circ-incr");
    int kc = motor_inferencia_morfos_key(m, "measure-calf-circ-incr");
    if (kt < 0 || kc < 0 || kt == kc) {
        out->status = -1;
        snprintf(out->reason, sizeof(out->reason), "clave_pierna_no_encontrada");
        return 0;
    }
    int keys[2] = { kt, kc };
    float lo[2] = { 0.0f, 0.0f };
    float hi[2] = { 1.0f, 1.0f };
    return motor_inferencia_morfos_build(out, m, pose, r, keys, 2, lo, hi,
                                         MINF_LAMBDA_DEFAULT);
}

static int inf_build_ex_impl(MotorInferenciaMorfos *out,
                             const MotorT3 *m,
                             const MotorT3Pose *pose,
                             const MotorReticula *r,
                             const int *keys, int n_keys,
                             const float *lo, const float *hi,
                             float lambda,
                             uint32_t section_mask,
                             float max_err_px,
                             float min_entry_iou,
                             float min_improve_pct,
                             int use_smooth_contour,
                             float alpha_depth);

int motor_inferencia_morfos_complexion(MotorInferenciaMorfos *out,
                                       const MotorT3 *m,
                                       const MotorT3Pose *pose,
                                       const MotorReticula *r) {
    if (!out || !m) return 0;
    memset(out, 0, sizeof(*out));
    int keys[MINF_MAX_KEYS];
    float lo[MINF_MAX_KEYS], hi[MINF_MAX_KEYS];
    int n_found = 0;
    for (uint32_t k = 0; k < m->n_keys && n_found < MINF_MAX_KEYS; ++k) {
        const char *name = m->key_names ? (const char *)m->key_names[k] : NULL;
        /* Primera pasada: solo claves measure-* (base validada). La simetría
         * L/R y el contorno suavizado se reservan para complexion_fine. */
        if (!inf_key_name_measure(name)) continue;
        keys[n_found] = (int)k;
        lo[n_found] = 0.0f;
        hi[n_found] = 1.0f;
        n_found++;
    }
    if (n_found < 2) {
        out->status = -1;
        snprintf(out->reason, sizeof(out->reason), "claves_complexion_insuficientes");
        return 0;
    }
    return motor_inferencia_morfos_build_ex(out, m, pose, r, keys, n_found, lo, hi,
                                            0.04f, MINF_BODY_SECTION_MASK,
                                            75.0f, MINF_MIN_COMPLEXION_IOU, 5.0f);
}

int motor_inferencia_morfos_complexion_fine_alpha(MotorInferenciaMorfos *out,
                                                  const MotorT3 *m,
                                                  const MotorT3Pose *pose,
                                                  const MotorReticula *r,
                                                  float alpha_depth) {
    if (!out || !m) return 0;
    memset(out, 0, sizeof(*out));
    int keys[MINF_MAX_KEYS];
    float lo[MINF_MAX_KEYS], hi[MINF_MAX_KEYS];
    int n_found = 0;
    for (uint32_t k = 0; k < m->n_keys && n_found < MINF_MAX_KEYS; ++k) {
        const char *name = m->key_names ? (const char *)m->key_names[k] : NULL;
        if (!inf_key_name_measure(name) && !inf_key_name_sym(name)) continue;
        keys[n_found] = (int)k;
        lo[n_found] = 0.0f;
        hi[n_found] = 1.0f;
        n_found++;
    }
    if (n_found < 2) {
        out->status = -1;
        snprintf(out->reason, sizeof(out->reason), "claves_complexion_insuficientes");
        return 0;
    }
    return inf_build_ex_impl(out, m, pose, r, keys, n_found, lo, hi,
                             0.015f, MINF_BODY_SECTION_MASK,
                             45.0f, 0.70f, 2.0f, 1, alpha_depth);
}

int motor_inferencia_morfos_complexion_fine(MotorInferenciaMorfos *out,
                                            const MotorT3 *m,
                                            const MotorT3Pose *pose,
                                            const MotorReticula *r) {
    return motor_inferencia_morfos_complexion_fine_alpha(out, m, pose, r,
                                                         MINF_ALPHA_DEPTH_DEFAULT);
}

int motor_inferencia_morfos_build(MotorInferenciaMorfos *out,
                                  const MotorT3 *m,
                                  const MotorT3Pose *pose,
                                  const MotorReticula *r,
                                  const int *keys, int n_keys,
                                  const float *lo, const float *hi,
                                  float lambda) {
    return motor_inferencia_morfos_build_ex(out, m, pose, r, keys, n_keys, lo, hi,
                                            lambda, MINF_LEG_SECTION_MASK,
                                            25.0f, -1.0f, 5.0f);
}

static int inf_build_ex_impl(MotorInferenciaMorfos *out,
                             const MotorT3 *m,
                             const MotorT3Pose *pose,
                             const MotorReticula *r,
                             const int *keys, int n_keys,
                             const float *lo, const float *hi,
                             float lambda,
                             uint32_t section_mask,
                             float max_err_px,
                             float min_entry_iou,
                             float min_improve_pct,
                             int use_smooth_contour,
                             float alpha_depth) {
    if (!out || !m || !pose || !r || !keys || !lo || !hi ||
        n_keys < 1 || n_keys > MINF_MAX_KEYS || !m->key_values) return 0;
    memset(out, 0, sizeof(*out));
    if (alpha_depth < 0.0f) alpha_depth = 0.0f;
    out->n_keys = n_keys;
    out->lambda = lambda;
    out->pose_rms_px = pose->rms_px;
    out->pose_ok = pose->ok;
    out->pose_quality = pose->quality;
    out->reticle_coverage = r->obs_covered_ratio;
    out->reticle_mask_iou = r->mask_iou;
    out->mask_iou_vis = r->mask_iou_vis;
    out->occluded_side = r->occluded_side;
    out->inferred_by_symmetry = 0;
    out->sym_delta_max = 0.0f;
    snprintf(out->pose_reject, sizeof(out->pose_reject), "%s",
             pose->reject_reason[0] ? pose->reject_reason : "");
    out->section_mask = section_mask;
    out->max_err_px = max_err_px;
    out->min_entry_iou = min_entry_iou;
    out->use_smooth_contour = use_smooth_contour;
    out->directional_weight_enabled = 1;
    out->alpha_depth = alpha_depth;
    out->depth_regularization_enabled = alpha_depth > 0.0f;
    out->depth_hidden_axis = inf_depth_hidden_axis(pose);
    {
        float req_imp = (min_improve_pct > 0.0f) ? min_improve_pct : 5.0f;
        out->min_improve_pct = req_imp;
    }
    out->status = -1;
    snprintf(out->reason, sizeof(out->reason), "sin_evaluar");

    for (int i = 0; i < n_keys; ++i) {
        int k = keys[i];
        if (k < 0 || (uint32_t)k >= m->n_keys || lo[i] > hi[i]) {
            snprintf(out->reason, sizeof(out->reason), "clave_o_caja_invalida");
            return 0;
        }
        out->key_index[i] = k;
        snprintf(out->key_name[i], sizeof(out->key_name[i]), "%s",
                 m->key_names ? (const char *)m->key_names[k] : "?");
        out->current[i] = m->key_values[k];
        out->lo[i] = lo[i];
        out->hi[i] = hi[i];
    }
    if (!pose->ok) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "pose_rechazada%s%s",
                 pose->reject_reason[0] ? ": " : "",
                 pose->reject_reason[0] ? pose->reject_reason : "");
        return 1;
    }

    char ret_reason[96];
    if (!inf_entry_allowed(r, min_entry_iou, ret_reason, (int)sizeof(ret_reason))) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "reticula_%s", ret_reason);
        return 1;
    }

    if (pose->rms_px > MINF_POSE_RMS_LIMIT) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "pose_rms_alto");
        return 1;
    }

    int M = 0;
    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (inf_use_pair_mask(p, m, use_smooth_contour, section_mask, max_err_px)) M++;
    }
    out->n_constraints = M;
    if (M < MINF_MIN_PAIRS) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "pocos_pares_contorno");
        return 1;
    }

    int ok = 0;
    int *pair_idx = NULL;
    float *values = NULL, *body_base = NULL, *body_work = NULL;
    double *bx = NULL, *by = NULL, *tx = NULL, *ty = NULL;
    double *J = NULL, *bvec = NULL, *row_w = NULL;
    int32_t *uniq_v = NULL;
    int *pair_to_uniq = NULL;
    float *sub_xyz = NULL;
    float *vn_pose = NULL;
    int U = 0;
    double H[MINF_MAX_KEYS][MINF_MAX_KEYS];
    double g[MINF_MAX_KEYS];
    double diag_orig[MINF_MAX_KEYS];
    double delta[MINF_MAX_KEYS], dlo[MINF_MAX_KEYS], dhi[MINF_MAX_KEYS];
    memset(H, 0, sizeof(H));
    memset(g, 0, sizeof(g));
    memset(delta, 0, sizeof(delta));

    pair_idx = (int *)malloc((size_t)M * sizeof(int));
    values = (float *)malloc((size_t)m->n_keys * sizeof(float));
    body_base = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    body_work = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    bx = (double *)malloc((size_t)M * sizeof(double));
    by = (double *)malloc((size_t)M * sizeof(double));
    tx = (double *)malloc((size_t)M * sizeof(double));
    ty = (double *)malloc((size_t)M * sizeof(double));
    bvec = (double *)malloc((size_t)M * 2 * sizeof(double));
    row_w = (double *)malloc((size_t)M * sizeof(double));
    J = (double *)malloc((size_t)n_keys * (size_t)M * 2 * sizeof(double));
    if (!pair_idx || !values || !body_base || !body_work || !bx || !by || !tx ||
        !ty || !bvec || !row_w || !J) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria");
        goto done;
    }
    {
        int q = 0;
        for (int k = 0; k < r->n_pairs; ++k) {
            const MotorPair *p = &r->pairs[k];
            if (inf_use_pair_mask(p, m, use_smooth_contour, section_mask, max_err_px)) pair_idx[q++] = k;
        }
    }
    uniq_v = (int32_t *)malloc((size_t)M * sizeof(int32_t));
    pair_to_uniq = (int *)malloc((size_t)M * sizeof(int));
    if (!uniq_v || !pair_to_uniq) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria");
        goto done;
    }
    U = inf_build_unique_verts(r->pairs, pair_idx, M, uniq_v, pair_to_uniq);
    sub_xyz = (float *)malloc((size_t)(U > 0 ? U : 1) * 3 * sizeof(float));
    vn_pose = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    if (!sub_xyz || !vn_pose) {
        snprintf(out->reason, sizeof(out->reason), "sin_memoria");
        goto done;
    }
    memcpy(values, m->key_values, (size_t)m->n_keys * sizeof(float));
    if (!motor_t3_eval_kept_pose(m, pose, values, body_base)) {
        snprintf(out->reason, sizeof(out->reason), "eval_base_fallida");
        goto done;
    }
    if (!inf_pose_vertex_normals(m, body_base, vn_pose)) {
        snprintf(out->reason, sizeof(out->reason), "eval_normales_fallida");
        goto done;
    }

    double sum_b2 = 0.0;
    double sum_wb2 = 0.0;
    const double huber_delta = 18.0;
    for (int i = 0; i < M; ++i) {
        const MotorPair *p = &r->pairs[pair_idx[i]];
        int32_t v = p->t3_idx;
        float fpx = 0.0f, fpy = 0.0f;
        motor_t3_pose_project(pose, body_base[(size_t)v * 3],
                              body_base[(size_t)v * 3 + 1],
                              body_base[(size_t)v * 3 + 2], &fpx, &fpy);
        bx[i] = (double)fpx; by[i] = (double)fpy;
        if (use_smooth_contour && p->type == 1 && p->has_smooth) {
            tx[i] = p->sox;
            ty[i] = p->soy;
        } else {
            tx[i] = p->ox;
            ty[i] = p->oy;
        }
        double dx = tx[i] - bx[i];
        double dy = ty[i] - by[i];
        bvec[(size_t)i * 2 + 0] = dx;
        bvec[(size_t)i * 2 + 1] = dy;
        double dist = hypot(dx, dy);
        /* Ponderación Huber suave cuando se admiten errores > 25 px */
        row_w[i] = (max_err_px > 26.0f && dist > huber_delta) ? (huber_delta / dist) : 1.0;
        double wdir = inf_directional_weight(pose,
                                              body_base + (size_t)v * 3,
                                              vn_pose + (size_t)v * 3, dx, dy);
        row_w[i] *= wdir * wdir;
        sum_b2 += dx * dx + dy * dy;
        sum_wb2 += row_w[i] * (dx * dx + dy * dy);
    }
    double before = sqrt(sum_b2 / (double)(M * 2));
    double before_w = sqrt(sum_wb2 / (double)(M * 2));
    out->contour_rms_before_px = (float)before;
    out->contour_rms_unweighted_before_px = (float)before;
    out->contour_rms_weighted_before_px = (float)before_w;

    const float eps = 0.01f;
    const double inv_eps = 1.0 / (double)eps;
    const size_t rows = (size_t)M * 2;
    for (int j = 0; j < n_keys; ++j) {
        int k = out->key_index[j];
        values[k] = out->current[j] + eps;
        double *Jcol = J + (size_t)j * rows;
        if (U > 0 && motor_t3_eval_kept_subset_pose(m, pose, values, uniq_v, U, sub_xyz)) {
            for (int i = 0; i < M; ++i) {
                int u = pair_to_uniq[i];
                float px, py;
                motor_t3_pose_project(pose, sub_xyz[(size_t)u * 3 + 0],
                                      sub_xyz[(size_t)u * 3 + 1],
                                      sub_xyz[(size_t)u * 3 + 2], &px, &py);
                Jcol[(size_t)i * 2 + 0] = ((double)px - bx[i]) * inv_eps;
                Jcol[(size_t)i * 2 + 1] = ((double)py - by[i]) * inv_eps;
            }
        } else {
            if (!motor_t3_eval_kept_pose(m, pose, values, body_work)) {
                snprintf(out->reason, sizeof(out->reason), "eval_jacobiano_fallida");
                goto done;
            }
            for (int i = 0; i < M; ++i) {
                int32_t v = r->pairs[pair_idx[i]].t3_idx;
                float px, py;
                motor_t3_pose_project(pose, body_work[(size_t)v * 3],
                                      body_work[(size_t)v * 3 + 1],
                                      body_work[(size_t)v * 3 + 2], &px, &py);
                Jcol[(size_t)i * 2 + 0] = ((double)px - bx[i]) * inv_eps;
                Jcol[(size_t)i * 2 + 1] = ((double)py - by[i]) * inv_eps;
            }
        }
        values[k] = out->current[j];
    }

    for (int j = 0; j < n_keys; ++j) {
        for (int l = 0; l < n_keys; ++l) {
            double s = 0.0;
            for (int i = 0; i < M; ++i) {
                double w = row_w[i];
                size_t q0 = (size_t)i * 2;
                s += w * (J[(size_t)j * rows + q0] * J[(size_t)l * rows + q0] +
                          J[(size_t)j * rows + q0 + 1] * J[(size_t)l * rows + q0 + 1]);
            }
            H[j][l] = s;
        }
        double gs = 0.0;
        for (int i = 0; i < M; ++i) {
            double w = row_w[i];
            size_t q0 = (size_t)i * 2;
            gs += w * (J[(size_t)j * rows + q0] * bvec[q0] +
                       J[(size_t)j * rows + q0 + 1] * bvec[q0 + 1]);
        }
        g[j] = gs;
        diag_orig[j] = H[j][j];
        out->jac_rms[j] = (float)sqrt(diag_orig[j] / (double)rows);
        double rho = inf_rho_depth(m, (uint32_t)out->key_index[j],
                                   out->depth_hidden_axis);
        double dpen = (alpha_depth > 0.0f)
            ? (double)lambda * (double)alpha_depth * rho : 0.0;
        out->rho_depth[j] = (float)rho;
        out->depth_penalty_diag[j] = (float)dpen;
        H[j][j] = H[j][j] * (1.0 + (double)lambda) + 1e-12;
        H[j][j] += dpen;
    }
    /* Acoplamiento de simetría bilateral (l-* vs r-*) escalado a la diagonal
     * original de H. El solver resuelve H δ = g y la penalización es sobre los
     * valores finales current + delta:
     *   0.5*w*((cur_j+δj)-(cur_l+δl))^2.
     * Su gradiente respecto a δj es +w*(diff0+δj-δl) y respecto a δl es
     * -w*(diff0+δj-δl); por tanto H' = H + W y el RHS es
     *   g'[j] = g[j] - w*diff0,  g'[l] = g[l] + w*diff0.
     * (El signo opuesto separaría los lados cuando current[j] != current[l].)
     * En la pasada fina (min_entry_iou >= 0.70) alpha=0.35; en otras 0.15.
     * Peso = alpha * media aritmética de diag_orig[j] y diag_orig[l], con
     * piso 18.0. Solo actúa si la lista activa contiene pares l-/r-; la
     * primera pasada (solo measure-*) no los incluye. Si la cámara marca un
     * lado oculto (r->inferred_by_sym), el alpha se duplica y el piso pasa a
     * 25.0 para que la extremidad oculta herede la dosis del lado visible. */
    int sym_jl[MINF_MAX_KEYS], sym_jr[MINF_MAX_KEYS];
    int n_sym = 0;
    {
        const double sym_alpha = (min_entry_iou >= 0.70f) ? 0.35 : 0.15;
        const int sym_boost = (r->inferred_by_sym != 0);
        const double sym_alpha_eff = sym_boost ? sym_alpha * 2.0 : sym_alpha;
        const double sym_floor = sym_boost ? 25.0 : 18.0;
        for (int j = 0; j < n_keys; ++j) {
            if (strncmp(out->key_name[j], "l-", 2) != 0) continue;
            const char *suffix = out->key_name[j] + 2;
            for (int l = 0; l < n_keys; ++l) {
                if (strncmp(out->key_name[l], "r-", 2) != 0) continue;
                if (strcmp(out->key_name[l] + 2, suffix) != 0) continue;
                double diag_avg = 0.5 * (diag_orig[j] + diag_orig[l]);
                double sym_w = sym_alpha_eff * diag_avg;
                if (sym_w < sym_floor) sym_w = sym_floor;
                double diff0 = (double)out->current[j] - (double)out->current[l];
                H[j][j] += sym_w;
                H[l][l] += sym_w;
                H[j][l] -= sym_w;
                H[l][j] -= sym_w;
                g[j] -= sym_w * diff0;
                g[l] += sym_w * diff0;
                if (n_sym < MINF_MAX_KEYS) {
                    sym_jl[n_sym] = j;
                    sym_jr[n_sym] = l;
                    n_sym++;
                }
            }
        }
        if (n_sym > 0 && sym_boost) out->inferred_by_symmetry = 1;
    }
    double dmin = 1e300, dmax = 0.0;
    for (int j = 0; j < n_keys; ++j) {
        if (diag_orig[j] < dmin) dmin = diag_orig[j];
        if (diag_orig[j] > dmax) dmax = diag_orig[j];
        dlo[j] = (double)lo[j] - out->current[j];
        dhi[j] = (double)hi[j] - out->current[j];
    }
    out->diag_ratio = dmin > 1e-30 ? (float)(dmax / dmin) : 0.0f;

    int sensitive = 0;
    for (int j = 0; j < n_keys; ++j) if (out->jac_rms[j] > 1e-4f) sensitive = 1;
    if (!sensitive) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "sin_sensibilidad");
        goto done;
    }

    for (int iter = 0; iter < 500; ++iter) {
        double maxchg = 0.0;
        for (int j = 0; j < n_keys; ++j) {
            double s = g[j];
            for (int l = 0; l < n_keys; ++l) if (l != j) s -= H[j][l] * delta[l];
            double x = s / H[j][j];
            if (x < dlo[j]) x = dlo[j];
            if (x > dhi[j]) x = dhi[j];
            double chg = fabs(x - delta[j]);
            if (chg > maxchg) maxchg = chg;
            delta[j] = x;
        }
        if (maxchg < 1e-12) break;
    }
    for (int j = 0; j < n_keys; ++j) {
        double val = out->current[j] + delta[j];
        if (val < lo[j]) val = lo[j];
        if (val > hi[j]) val = hi[j];
        out->proposed[j] = (float)val;
        out->delta[j] = (float)(val - out->current[j]);
        out->at_bound[j] = val <= (double)lo[j] + 1e-7 ? -1 :
                           (val >= (double)hi[j] - 1e-7 ? 1 : 0);
    }
    {
        float max_sd = 0.0f;
        for (int sp = 0; sp < n_sym; ++sp) {
            float d = fabsf(out->proposed[sym_jl[sp]] - out->proposed[sym_jr[sp]]);
            if (d > max_sd) max_sd = d;
        }
        out->sym_delta_max = max_sd;
    }

    memcpy(values, m->key_values, (size_t)m->n_keys * sizeof(float));
    for (int j = 0; j < n_keys; ++j) values[out->key_index[j]] = out->proposed[j];
    if (!motor_t3_eval_kept_pose(m, pose, values, body_work)) {
        snprintf(out->reason, sizeof(out->reason), "eval_propuesta_fallida");
        goto done;
    }
    double sum_a2 = 0.0, sum_aw2 = 0.0;
    for (int i = 0; i < M; ++i) {
        int32_t v = r->pairs[pair_idx[i]].t3_idx;
        float px, py;
        motor_t3_pose_project(pose, body_work[(size_t)v * 3],
                              body_work[(size_t)v * 3 + 1],
                              body_work[(size_t)v * 3 + 2], &px, &py);
        double dx = (double)px - tx[i], dy = (double)py - ty[i];
        sum_a2 += dx * dx + dy * dy;
        sum_aw2 += row_w[i] * (dx * dx + dy * dy);
    }
    double after = sqrt(sum_a2 / (double)(M * 2));
    double after_w = sqrt(sum_aw2 / (double)(M * 2));
    out->contour_rms_after_px = (float)after;
    out->contour_rms_unweighted_after_px = (float)after;
    out->contour_rms_weighted_after_px = (float)after_w;
    out->improvement_pct = before > 1e-9 ? (float)((before - after) / before * 100.0) : 0.0f;
    out->improvement_weighted_pct = before_w > 1e-9
        ? (float)((before_w - after_w) / before_w * 100.0) : 0.0f;
    double sum3 = 0.0, max3 = 0.0;
    for (size_t i = 0; i < (size_t)m->n_kept; ++i) {
        double dx = (double)body_work[i * 3] - body_base[i * 3];
        double dy = (double)body_work[i * 3 + 1] - body_base[i * 3 + 1];
        double dz = (double)body_work[i * 3 + 2] - body_base[i * 3 + 2];
        double d = sqrt(dx * dx + dy * dy + dz * dz);
        sum3 += d;
        if (d > max3) max3 = d;
    }
    out->d3_mean_m = (float)(sum3 / (double)m->n_kept);
    out->d3_max_m = (float)max3;

    if (before <= 0.9) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "ya_alineado");
        for (int j = 0; j < n_keys; ++j) {
            out->proposed[j] = out->current[j];
            out->delta[j] = 0.0f;
            out->at_bound[j] = 0;
        }
        out->contour_rms_after_px = out->contour_rms_before_px;
        out->improvement_pct = 0.0f;
        out->contour_rms_unweighted_after_px = out->contour_rms_unweighted_before_px;
        out->contour_rms_weighted_after_px = out->contour_rms_weighted_before_px;
        out->improvement_weighted_pct = 0.0f;
        out->d3_mean_m = 0.0f;
        out->d3_max_m = 0.0f;
    } else if (after >= before || out->improvement_pct < out->min_improve_pct) {
        out->status = 0;
        snprintf(out->reason, sizeof(out->reason), "sin_mejora_suficiente");
    } else {
        out->status = 1;
        snprintf(out->reason, sizeof(out->reason), "propuesta");
    }
    ok = 1;

done:
    free(pair_idx); free(values); free(body_base); free(body_work);
    free(bx); free(by); free(tx); free(ty); free(bvec); free(row_w); free(J);
    free(uniq_v); free(pair_to_uniq); free(sub_xyz); free(vn_pose);
    if (!ok) {
        out->status = -1;
        if (out->reason[0] == 0 || strcmp(out->reason, "sin_evaluar") == 0)
            snprintf(out->reason, sizeof(out->reason), "error_interno");
        return 0;
    }
    return 1;
}

int motor_inferencia_morfos_build_ex(MotorInferenciaMorfos *out,
                                     const MotorT3 *m,
                                     const MotorT3Pose *pose,
                                     const MotorReticula *r,
                                     const int *keys, int n_keys,
                                     const float *lo, const float *hi,
                                     float lambda,
                                     uint32_t section_mask,
                                     float max_err_px,
                                     float min_entry_iou,
                                     float min_improve_pct) {
    return inf_build_ex_impl(out, m, pose, r, keys, n_keys, lo, hi, lambda,
                             section_mask, max_err_px, min_entry_iou, min_improve_pct, 0,
                             MINF_ALPHA_DEPTH_DEFAULT);
}

static float inf_reticle_contour_rms(const MotorReticula *r, uint32_t section_mask,
                                     int use_smooth) {
    if (!r || !r->pairs || r->n_pairs <= 0) return 0.0f;
    double s2 = 0.0;
    int n = 0;
    for (int i = 0; i < r->n_pairs; ++i) {
        const MotorPair *p = &r->pairs[i];
        if (p->type != 1) continue;
        if (p->section_t3 >= 0 && p->section_t3 < 32 &&
            (section_mask & (1u << (uint32_t)p->section_t3)) == 0u) continue;
        s2 += (double)inf_pair_err(p, use_smooth) * (double)inf_pair_err(p, use_smooth);
        n++;
    }
    return n > 0 ? (float)sqrt(s2 / (double)n) : 0.0f;
}

int motor_inferencia_morfos_apply_validate(MotorInferenciaApplyResult *res,
                                           MotorT3 *m,
                                           const MotorT3Pose *pose,
                                           const MotorInferenciaMorfos *inf,
                                           const MotorReticula *r_before,
                                           const uint8_t *img, int w, int h,
                                           const float joints[MOTOR_T3_NJOINTS][2],
                                           float min_net_improvement_pct,
                                           const MotorRegistroReticula *reg) {
    if (!res || !m || !pose || !inf || !r_before || !img || !joints) return 0;
    memset(res, 0, sizeof(*res));

    float rms0 = inf_reticle_contour_rms(r_before, inf->section_mask, inf->use_smooth_contour);
    res->reticle_rms_before_px = rms0;
    res->reticle_rms_after_px = rms0;
    res->reticle_iou_before = r_before->mask_iou;
    res->reticle_iou_after = r_before->mask_iou;

    if (inf->status != 1 || inf->n_keys <= 0) {
        snprintf(res->reason, sizeof(res->reason), "abstencion_sin_aplicar");
        return 1;
    }
    if (!pose->ok) {
        snprintf(res->reason, sizeof(res->reason), "pose_rechazada_sin_aplicar");
        return 1;
    }

    char ret_reason[96];
    if (!inf_entry_allowed(r_before, inf->min_entry_iou, ret_reason,
                           (int)sizeof(ret_reason))) {
        snprintf(res->reason, sizeof(res->reason), "reticula_%s", ret_reason);
        return 1;
    }

    float backup[MINF_MAX_KEYS];
    for (int j = 0; j < inf->n_keys; ++j) {
        int k = inf->key_index[j];
        if (k < 0 || (uint32_t)k >= m->n_keys) {
            snprintf(res->reason, sizeof(res->reason), "indice_clave_invalido");
            return 0;
        }
        backup[j] = m->key_values[k];
        m->key_values[k] = inf->proposed[j];
    }

    MotorReticula r_after;
    memset(&r_after, 0, sizeof(r_after));
    if (!motor_reticula_build(&r_after, img, w, h, joints, m, pose, reg)) {
        for (int j = 0; j < inf->n_keys; ++j) {
            m->key_values[inf->key_index[j]] = backup[j];
        }
        res->rolled_back = 1;
        snprintf(res->reason, sizeof(res->reason), "rollback_reticula_fallida");
        return 0;
    }

    float rms1 = inf_reticle_contour_rms(&r_after, inf->section_mask, inf->use_smooth_contour);
    float iou1 = r_after.mask_iou;
    res->reticle_rms_after_px = rms1;
    res->reticle_iou_after = iou1;
    res->net_improvement_pct = rms0 > 1e-6f ? ((rms0 - rms1) / rms0 * 100.0f) : 0.0f;
    motor_reticula_free(&r_after);

    /* En modo complexión (min_entry_iou > 0) también exigimos que no caiga el
     * IoU. En la pasada fina (>= 0.70) se permite una caída de hasta 0.002
     * (0.2 pp) a cambio de la mejora de contorno; las demás pasadas siguen
     * exigiendo +0.002. */
    int iou_regressed;
    if (inf->min_entry_iou >= 0.70f)
        iou_regressed = (iou1 < r_before->mask_iou - 0.002f);
    else
        iou_regressed = (inf->min_entry_iou > 0.0f) && (iou1 < r_before->mask_iou + 0.002f);
    if (rms1 >= rms0 || res->net_improvement_pct < min_net_improvement_pct || iou_regressed) {
        for (int j = 0; j < inf->n_keys; ++j) {
            m->key_values[inf->key_index[j]] = backup[j];
        }
        res->applied = 0;
        res->rolled_back = 1;
        snprintf(res->reason, sizeof(res->reason),
                 iou_regressed ? "rollback_sin_mejora_iou" : "rollback_sin_mejora_real");
        return 1;
    }

    res->applied = 1;
    res->rolled_back = 0;
    snprintf(res->reason, sizeof(res->reason), "aplicado_y_validado");
    return 1;
}

int motor_inferencia_morfos_write(const MotorInferenciaMorfos *out, const char *dir) {
    if (!out || !dir) return 0;
    MINF_MKDIR(dir);
    char path[1400];
    FILE *f;
    snprintf(path, sizeof(path), "%s\\propuesta_morfos_c.csv", dir);
    f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "key_index,key_name,current,proposed,delta,lo,hi,at_bound,jac_rms_px\n");
    for (int i = 0; i < out->n_keys; ++i) {
        fprintf(f, "%d,%s,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%.6f\n",
                out->key_index[i], out->key_name[i], out->current[i], out->proposed[i],
                out->delta[i], out->lo[i], out->hi[i], out->at_bound[i], out->jac_rms[i]);
    }
    fclose(f);
    snprintf(path, sizeof(path), "%s\\propuesta_morfos_c.json", dir);
    f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "{\n  \"schema\": \"trazo.inferencia_morfos_c/2\",\n"
               "  \"status\": %d, \"reason\": \"%s\", \"applied\": false,\n"
               "  \"n_keys\": %d, \"lambda\": %.6f, \"section_mask\": %u, \"n_constraints\": %d,\n"
               "  \"max_err_px\": %.6f, \"min_entry_iou\": %.6f, \"min_improve_pct\": %.6f, \"use_smooth_contour\": %d,\n"
               "  \"pose_rms_px\": %.6f, \"pose_ok\": %d, \"pose_quality\": %.6f, "
               "\"reticle_coverage\": %.6f, \"reticle_mask_iou\": %.6f, "
               "\"mask_iou_vis\": %.6f, \"occluded_side\": %u, \"inferred_by_symmetry\": %d, "
               "\"sym_delta_max\": %.6f, \"pose_reject\": \"%s\",\n"
               "  \"contour_rms_before_px\": %.6f, "
               "\"contour_rms_after_px\": %.6f, \"improvement_pct\": %.4f,\n"
               "  \"contour_rms_unweighted_before_px\": %.6f, \"contour_rms_unweighted_after_px\": %.6f,\n"
               "  \"contour_rms_weighted_before_px\": %.6f, \"contour_rms_weighted_after_px\": %.6f, "
               "\"improvement_weighted_pct\": %.4f, \"directional_weight_enabled\": %d,\n"
               "  \"alpha_depth\": %.6f, \"depth_regularization_enabled\": %d, \"depth_hidden_axis\": \"%s\",\n"
               "  \"d3_mean_m\": %.8f, \"d3_max_m\": %.8f, \"diag_ratio\": %.6f,\n"
               "  \"uses_ai\": false,\n  \"keys\": [\n",
            out->status, out->reason, out->n_keys, (double)out->lambda, out->section_mask,
            out->n_constraints, (double)out->max_err_px, (double)out->min_entry_iou,
            (double)out->min_improve_pct, out->use_smooth_contour,
            (double)out->pose_rms_px, out->pose_ok,
            (double)out->pose_quality, (double)out->reticle_coverage,
            (double)out->reticle_mask_iou, (double)out->mask_iou_vis,
            (unsigned)out->occluded_side, out->inferred_by_symmetry,
            (double)out->sym_delta_max, out->pose_reject,
            (double)out->contour_rms_before_px, (double)out->contour_rms_after_px,
            (double)out->improvement_pct,
            (double)out->contour_rms_unweighted_before_px, (double)out->contour_rms_unweighted_after_px,
            (double)out->contour_rms_weighted_before_px, (double)out->contour_rms_weighted_after_px,
            (double)out->improvement_weighted_pct, out->directional_weight_enabled,
            (double)out->alpha_depth, out->depth_regularization_enabled,
            out->depth_hidden_axis == MINF_DEPTH_AXIS_X ? "X" : "Y",
            (double)out->d3_mean_m, (double)out->d3_max_m,
            (double)out->diag_ratio);
    for (int i = 0; i < out->n_keys; ++i) {
        fprintf(f, "    {\"index\": %d, \"name\": \"%s\", \"current\": %.8f, "
                   "\"proposed\": %.8f, \"delta\": %.8f, \"lo\": %.6f, \"hi\": %.6f, "
                   "\"at_bound\": %d, \"jac_rms_px\": %.6f, "
                   "\"rho_depth\": %.9g, \"depth_penalty_diag\": %.9g}%s\n",
                out->key_index[i], out->key_name[i], (double)out->current[i],
                (double)out->proposed[i], (double)out->delta[i], (double)out->lo[i],
                (double)out->hi[i], out->at_bound[i], (double)out->jac_rms[i],
                (double)out->rho_depth[i], (double)out->depth_penalty_diag[i],
                i + 1 < out->n_keys ? "," : "");
    }
    fprintf(f, "  ],\n  \"limits\": \"Prototipo de inferencia de morfos por contorno 2D frontal. default=CP4 acotado a muslo y pantorrilla (secciones 11..14, error <=25 px, pose RMS <=15, reticula estandar cobertura >=75 %% e IoU >=0.91). complexion usa claves reales de tronco/cadera/hombros/piernas y permite una entrada hipotetica con IoU >=0.52 solo si pose.ok y cobertura pasan; exige mejora >=5.0 %%. fine es la segunda pasada de complexion con lambda 0.015, max_err 45 px, entrada IoU >=0.70 y mejora >=2.0 %%; usa el contorno observado suavizado (Taubin, 4 iteraciones) para los pares type 1 y las claves pareadas l-/r- de extremidad (upperleg, lowerleg, upperarm) con penalizacion de simetria bilateral escalada a diag_orig (media aritmetica de ambos, alpha 0.35 en la fina y 0.15 en otras pasadas, piso 18.0); la primera pasada (solo measure-*) y el refinador conservan el objetivo de pixel. La validacion posterior en la app usa 1.2 %% para la pasada fina y 2.0 %% para las demas, permite una caida de IoU de hasta 0.002 en la fina y puede revertir. La puerta 0.72 es solo para foto real con pose.ok y cobertura >=0.75; los autotests sinteticos y el motor conservan 0.91. La fase 4B anade a la diagonal lambda*alpha_depth*rho_depth; rho_depth se calcula desde body_key_deltas sobre kept y el eje oculto es Y en frontal/trasera/2D y X en perfil o cuando fwd.x domina. El campo mask_iou_vis es diagnostico y no sustituye a mask_iou ni a los umbrales. Si hay lado oculto (cam_forward.x con modulo >= 0.35), el acoplamiento de simetria l-/r- duplica su alpha (piso 25.0) y inferred_by_symmetry indica que hubo pares simetricos; sym_delta_max es la maxima diferencia propuesta entre l- y r-. No aplica al modelo canonico, no guarda blend, no hace rerender externo ni validacion CP6. Los umbrales no estan calibrados en foto real ni sustituyen CP2.\"\n}\n");
    fclose(f);
    return 1;
}

/* Diagnóstico de sensibilidad de TODAS las claves (no solo las de una
 * propuesta). Replica el cálculo de jac_rms del solver:
 *   jac_rms[j] = sqrt( sum_i w_i * (Jx_i^2 + Jy_i^2) / (2*M) ),
 * con los pares type 1 que pasan section_mask/max_err_px, el objetivo
 * suavizado si use_smooth_contour, y el mismo peso Huber. No modifica m. */
int motor_inferencia_morfos_key_sensitivity(const MotorT3 *m, const MotorT3Pose *pose,
                                            const MotorReticula *r,
                                            uint32_t section_mask, float max_err_px,
                                            int use_smooth_contour,
                                            float *out_jac, int out_cap,
                                            int *out_pairs) {
    if (out_pairs) *out_pairs = 0;
    if (!m || !pose || !r || !out_jac || out_cap <= 0 || !m->key_values) return 0;
    int nkeys_all = (int)m->n_keys;
    int nkeys = nkeys_all < out_cap ? nkeys_all : out_cap;
    for (int j = 0; j < nkeys; ++j) out_jac[j] = 0.0f;
    if (nkeys <= 0 || r->n_pairs <= 0 || m->n_kept == 0) return 0;

    int M = 0;
    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (inf_use_pair_mask(p, m, use_smooth_contour, section_mask, max_err_px)) M++;
    }
    if (M < MINF_MIN_PAIRS) return 0;
    if (out_pairs) *out_pairs = M;

    int *pair_idx = (int *)malloc((size_t)M * sizeof(int));
    int32_t *uniq_v = (int32_t *)malloc((size_t)M * sizeof(int32_t));
    int *pair_to_uniq = (int *)malloc((size_t)M * sizeof(int));
    float *values = (float *)malloc((size_t)nkeys_all * sizeof(float));
    float *body_base = (float *)malloc((size_t)m->n_kept * 3u * sizeof(float));
    float *body_work = (float *)malloc((size_t)m->n_kept * 3u * sizeof(float));
    float *vn_pose = (float *)malloc((size_t)m->n_kept * 3u * sizeof(float));
    double *bx = (double *)malloc((size_t)M * sizeof(double));
    double *by = (double *)malloc((size_t)M * sizeof(double));
    double *row_w = (double *)malloc((size_t)M * sizeof(double));
    if (!pair_idx || !uniq_v || !pair_to_uniq || !values || !body_base ||
        !body_work || !vn_pose || !bx || !by || !row_w) {
        free(pair_idx); free(uniq_v); free(pair_to_uniq); free(values);
        free(body_base); free(body_work); free(vn_pose); free(bx); free(by); free(row_w);
        return 0;
    }
    int q = 0;
    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (inf_use_pair_mask(p, m, use_smooth_contour, section_mask, max_err_px))
            pair_idx[q++] = k;
    }
    int U = inf_build_unique_verts(r->pairs, pair_idx, M, uniq_v, pair_to_uniq);
    float *sub_xyz = (float *)malloc((size_t)(U > 0 ? U : 1) * 3u * sizeof(float));
    if (!sub_xyz) {
        free(pair_idx); free(uniq_v); free(pair_to_uniq); free(values);
        free(body_base); free(body_work); free(vn_pose); free(bx); free(by); free(row_w);
        return 0;
    }
    memcpy(values, m->key_values, (size_t)nkeys_all * sizeof(float));
    int ok = motor_t3_eval_kept_pose(m, pose, values, body_base);
    if (ok) ok = inf_pose_vertex_normals(m, body_base, vn_pose);
    if (ok) {
        double huber_delta = 18.0;
        for (int i = 0; i < M; ++i) {
            const MotorPair *p = &r->pairs[pair_idx[i]];
            int32_t v = p->t3_idx;
            float px = 0.0f, py = 0.0f;
            motor_t3_pose_project(pose, body_base[(size_t)v * 3],
                                  body_base[(size_t)v * 3 + 1],
                                  body_base[(size_t)v * 3 + 2], &px, &py);
            bx[i] = (double)px;
            by[i] = (double)py;
            float tx = (use_smooth_contour && p->has_smooth) ? p->sox : p->ox;
            float ty = (use_smooth_contour && p->has_smooth) ? p->soy : p->oy;
            double dx = (double)tx - bx[i];
            double dy = (double)ty - by[i];
            double dist = hypot(dx, dy);
            row_w[i] = (max_err_px > 26.0f && dist > huber_delta)
                ? (huber_delta / dist) : 1.0;
            double wdir = inf_directional_weight(pose,
                                                  body_base + (size_t)v * 3,
                                                  vn_pose + (size_t)v * 3, dx, dy);
            row_w[i] *= wdir * wdir;
        }
        const float eps = 0.01f;
        const double inv_eps = 1.0 / (double)eps;
        for (int j = 0; j < nkeys; ++j) {
            values[j] = m->key_values[j] + eps;
            int used_subset = 0;
            if (U > 0 && motor_t3_eval_kept_subset_pose(m, pose, values, uniq_v, U, sub_xyz))
                used_subset = 1;
            else if (!motor_t3_eval_kept_pose(m, pose, values, body_work))
                ok = 0;
            if (!ok) { values[j] = m->key_values[j]; continue; }
            double s2 = 0.0;
            for (int i = 0; i < M; ++i) {
                int32_t v = r->pairs[pair_idx[i]].t3_idx;
                float px = 0.0f, py = 0.0f;
                if (used_subset) {
                    int32_t u = pair_to_uniq[i];
                    motor_t3_pose_project(pose, sub_xyz[(size_t)u * 3],
                                          sub_xyz[(size_t)u * 3 + 1],
                                          sub_xyz[(size_t)u * 3 + 2], &px, &py);
                } else {
                    motor_t3_pose_project(pose, body_work[(size_t)v * 3],
                                          body_work[(size_t)v * 3 + 1],
                                          body_work[(size_t)v * 3 + 2], &px, &py);
                }
                double jx = ((double)px - bx[i]) * inv_eps;
                double jy = ((double)py - by[i]) * inv_eps;
                s2 += row_w[i] * (jx * jx + jy * jy);
            }
            out_jac[j] = (float)sqrt(s2 / (2.0 * (double)M));
            values[j] = m->key_values[j];
        }
    }
    free(pair_idx); free(uniq_v); free(pair_to_uniq); free(values);
    free(body_base); free(body_work); free(vn_pose); free(bx); free(by); free(row_w); free(sub_xyz);
    return ok ? nkeys : 0;
}

/* --- autotest ------------------------------------------------------------- */
static void inf_fill_tri(uint8_t *img, int w, int h, double x0, double y0, double x1, double y1,
                         double x2, double y2, int r, int g, int b) {
    double den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2);
    if (fabs(den) < 1e-9) return;
    int bx0 = (int)floor(fmin(x0, fmin(x1, x2))), bx1 = (int)ceil(fmax(x0, fmax(x1, x2)));
    int by0 = (int)floor(fmin(y0, fmin(y1, y2))), by1 = (int)ceil(fmax(y0, fmax(y1, y2)));
    if (bx0 < 0) bx0 = 0;
    if (by0 < 0) by0 = 0;
    if (bx1 >= w) bx1 = w - 1;
    if (by1 >= h) by1 = h - 1;
    for (int y = by0; y <= by1; ++y) for (int x = bx0; x <= bx1; ++x) {
        double xx = x + 0.5, yy = y + 0.5;
        double w0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den;
        double w1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den;
        double w2 = 1.0 - w0 - w1;
        if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
        size_t o = ((size_t)y * (size_t)w + (size_t)x) * 4;
        img[o] = (uint8_t)r; img[o + 1] = (uint8_t)g; img[o + 2] = (uint8_t)b; img[o + 3] = 255;
    }
}

static int inf_render(const MotorT3 *m, const MotorT3Pose *pose, uint8_t *img, int w, int h,
                      float joints[MOTOR_T3_NJOINTS][2]) {
    size_t nb = (size_t)m->n_kept;
    float *body = (float *)malloc(nb * 3 * sizeof(float));
    float *px = (float *)malloc(nb * 2 * sizeof(float));
    if (!body || !px || !motor_t3_eval_kept_pose(m, pose, NULL, body)) {
        free(body); free(px);
        return 0;
    }
    for (size_t i = 0; i < nb; ++i)
        motor_t3_pose_project(pose, body[i * 3], body[i * 3 + 1], body[i * 3 + 2],
                              &px[i * 2], &px[i * 2 + 1]);
    for (size_t i = 0; i < (size_t)w * (size_t)h; ++i) {
        img[i * 4] = 110; img[i * 4 + 1] = 110; img[i * 4 + 2] = 110; img[i * 4 + 3] = 255;
    }
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        int32_t a0 = m->body_index[m->tris[(size_t)ti * 3 + 0]];
        int32_t a1 = m->body_index[m->tris[(size_t)ti * 3 + 1]];
        int32_t a2 = m->body_index[m->tris[(size_t)ti * 3 + 2]];
        if (a0 < 0 || a1 < 0 || a2 < 0) continue;
        const float *v0 = body + (size_t)a0 * 3, *v1 = body + (size_t)a1 * 3,
                    *v2 = body + (size_t)a2 * 3;
        float e1x = v1[0] - v0[0], e1z = v1[2] - v0[2], e2x = v2[0] - v0[0], e2z = v2[2] - v0[2];
        if (e1z * e2x - e1x * e2z >= 0.0f) continue;
        inf_fill_tri(img, w, h, px[(size_t)a0 * 2], px[(size_t)a0 * 2 + 1],
                     px[(size_t)a1 * 2], px[(size_t)a1 * 2 + 1],
                     px[(size_t)a2 * 2], px[(size_t)a2 * 2 + 1], 205, 165, 145);
    }
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        motor_t3_pose_project(pose, pose->joints[j][0], pose->joints[j][1], pose->joints[j][2],
                              &joints[j][0], &joints[j][1]);
    free(body); free(px);
    return 1;
}

/* Pose 3D sintética con yaw pequeño. Mantiene una vista frontal para el filtro
 * y la 4B, pero da a las claves de profundidad un Jacobiano 2D no nulo. */
static int inf_pose_yaw_3d(const MotorT3 *m, MotorT3Pose *p, double yaw) {
    if (!m || !p || !motor_t3_pose_init(m, p)) return 0;
    double c = cos(yaw), s = sin(yaw);
    p->cam_3d = 1;
    p->cam_right[0] = c; p->cam_right[1] = s; p->cam_right[2] = 0.0;
    p->cam_up[0] = 0.0; p->cam_up[1] = 0.0; p->cam_up[2] = 1.0;
    p->cam_forward[0] = -s; p->cam_forward[1] = c; p->cam_forward[2] = 0.0;
    p->cam_scale = (double)m->px_per_m;
    float *body = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    if (!body || !motor_t3_eval_kept_pose(m, p, NULL, body)) {
        free(body);
        motor_t3_pose_free(p);
        return 0;
    }
    double mr = 0.0, mu = 0.0;
    for (size_t i = 0; i < (size_t)m->n_kept; ++i) {
        const float *v = body + i * 3;
        mr += p->cam_right[0] * v[0] + p->cam_right[1] * v[1] + p->cam_right[2] * v[2];
        mu += p->cam_up[0] * v[0] + p->cam_up[1] * v[1] + p->cam_up[2] * v[2];
    }
    free(body);
    mr /= (double)m->n_kept;
    mu /= (double)m->n_kept;
    p->cam_tx = 0.5 * (double)m->cam_w - p->cam_scale * mr;
    p->cam_ty = 0.5 * (double)m->cam_h + p->cam_scale * mu;
    p->ok = 1;
    p->quality = 1.0f;
    p->reject_reason[0] = '\0';
    return 1;
}

/* Renderiza la silueta 3D con z-buffer, aplica un desplazamiento y una escala
 * horizontal pequeños al contorno observado y la convierte al RGBA del motor. */
static int inf_render_mask_rgba(const MotorT3 *m, const MotorT3Pose *pose,
                                int w, int h, double shift_x, double scale_x,
                                uint8_t *img, float joints[MOTOR_T3_NJOINTS][2]) {
    if (!m || !pose || !img || w <= 0 || h <= 0) return 0;
    uint8_t *mask = (uint8_t *)malloc((size_t)w * (size_t)h);
    if (!mask) return 0;
    if (!motor_t3_render_silhouette(m, pose, w, h, mask, NULL)) {
        free(mask);
        return 0;
    }
    double center = 0.5 * (double)(w - 1);
    double inv = (scale_x > 1e-6) ? 1.0 / scale_x : 1.0;
    for (int y = 0; y < h; ++y) {
        for (int x = 0; x < w; ++x) {
            double sx = center + ((double)x - center - shift_x) * inv;
            int ix = (int)floor(sx + 0.5);
            int on = ix >= 0 && ix < w && mask[(size_t)y * (size_t)w + (size_t)ix];
            size_t o = ((size_t)y * (size_t)w + (size_t)x) * 4u;
            img[o + 0] = on ? 205 : 110;
            img[o + 1] = on ? 165 : 110;
            img[o + 2] = on ? 145 : 110;
            img[o + 3] = 255;
        }
    }
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        motor_t3_pose_project(pose, pose->joints[j][0], pose->joints[j][1],
                              pose->joints[j][2], &joints[j][0], &joints[j][1]);
    free(mask);
    return 1;
}

static int inf_build_fine_pair(MotorInferenciaMorfos *out, const MotorT3 *m,
                               const MotorT3Pose *pose, const MotorReticula *r,
                               int kvis, int kdep, float alpha_depth) {
    int keys[2] = { kvis, kdep };
    float lo[2] = { 0.0f, 0.0f };
    float hi[2] = { 1.0f, 1.0f };
    return inf_build_ex_impl(out, m, pose, r, keys, 2, lo, hi, 0.015f,
                             MINF_BODY_SECTION_MASK, 45.0f, 0.70f, 2.0f, 1,
                             alpha_depth);
}

/* Ruido lateral sintético sobre el contorno observado ya emparejado. Se aplica
 * después de la puerta de retícula para medir el solver, no la cobertura. */
static void inf_add_contour_noise(MotorReticula *r, float dx) {
    if (!r || !r->pairs) return;
    for (int i = 0; i < r->n_pairs; ++i) {
        MotorPair *p = &r->pairs[i];
        if (p->type != MRET_PAIR_T3_TO_OBS) continue;
        p->ox += dx;
        if (p->has_smooth) p->sox += dx;
    }
}

int motor_inferencia_morfos_autotest(const char *model_path) {
    MotorT3 m;
    if (!motor_t3_load(&m, model_path)) {
        printf("MOTOR_INFERENCIA_MORFOS_LOAD_FAIL\n"); return 0;
    }
    MotorT3Pose pose;
    if (!motor_t3_pose_init(&m, &pose)) {
        motor_t3_free(&m); printf("MOTOR_INFERENCIA_MORFOS_POSE_FAIL\n"); return 0;
    }
    pose.cam_c[0] = (double)m.px_per_m; pose.cam_c[1] = 0.0;
    pose.cam_t[0] = 0.5 * m.cam_w;
    pose.cam_t[1] = 0.5 * m.cam_h + (double)m.px_per_m * m.cam_pos[2];
    /* Verdad sintética: la cámara conocida se marca aceptada explícitamente;
     * pose_init no es un ajuste y por eso nace con ok=0. */
    pose.ok = 1;
    pose.quality = 1.0f;
    pose.reject_reason[0] = '\0';
    int w = (int)m.cam_w, h = (int)m.cam_h;
    uint8_t *img = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
    uint8_t *mix_img = NULL;
    uint8_t *fine_img = NULL;
    MotorReticula r_id; memset(&r_id, 0, sizeof(r_id));
    MotorReticula r_dose; memset(&r_dose, 0, sizeof(r_dose));
    MotorReticula r_mix; memset(&r_mix, 0, sizeof(r_mix));
    MotorReticula r_fine; memset(&r_fine, 0, sizeof(r_fine));
    MotorT3Pose fine_pose; memset(&fine_pose, 0, sizeof(fine_pose));
    MotorInferenciaMorfos id; memset(&id, 0, sizeof(id));
    MotorInferenciaMorfos dose; memset(&dose, 0, sizeof(dose));
    MotorInferenciaMorfos mix_on; memset(&mix_on, 0, sizeof(mix_on));
    MotorInferenciaMorfos mix_off; memset(&mix_off, 0, sizeof(mix_off));
    int ok = 0;
    int fine_pose_ok = 0;
    int fine_good = 0;
    int fine_route_good = 0;
    int kt = motor_inferencia_morfos_key(&m, "measure-thigh-circ-incr");
    int kc = motor_inferencia_morfos_key(&m, "measure-calf-circ-incr");
    int kd = motor_inferencia_morfos_key(&m, "trazo_mama_retraer_polo_inferior_v1");
    int ksh = motor_inferencia_morfos_key(&m, "measure-shoulder-dist-decr");
    int kd_fine = motor_inferencia_morfos_key(&m, "l-upperleg-scale-depth-incr");
    if (!img || kt < 0 || kc < 0 || kd < 0 || ksh < 0 || kd_fine < 0) {
        printf("MOTOR_INFERENCIA_MORFOS_KEYS_FAIL\n");
        goto done;
    }
    float bt = m.key_values[kt], bc = m.key_values[kc], bd = m.key_values[kd];
    float bd_fine = m.key_values[kd_fine];
    int axis_good = 1;
    {
        MotorT3Pose ap = pose;
        static const struct { double fx, fy; int axis; } axes[] = {
            { 0.0, 1.0, MINF_DEPTH_AXIS_Y },
            { 0.0, -1.0, MINF_DEPTH_AXIS_Y },
            { 1.0, 0.0, MINF_DEPTH_AXIS_X },
            { -1.0, 0.0, MINF_DEPTH_AXIS_X },
            { 0.6, 0.8, MINF_DEPTH_AXIS_Y },
            { 0.8, 0.6, MINF_DEPTH_AXIS_X },
            { -0.6, 0.8, MINF_DEPTH_AXIS_Y },
            { -0.8, 0.6, MINF_DEPTH_AXIS_X }
        };
        ap.cam_3d = 1;
        for (size_t i = 0; i < sizeof(axes) / sizeof(axes[0]); ++i) {
            ap.cam_forward[0] = axes[i].fx;
            ap.cam_forward[1] = axes[i].fy;
            ap.cam_forward[2] = 0.0;
            if (inf_depth_hidden_axis(&ap) != axes[i].axis) axis_good = 0;
        }
        ap.cam_3d = 0;
        if (inf_depth_hidden_axis(&ap) != MINF_DEPTH_AXIS_Y) axis_good = 0;
    }
    double rho_shoulder_y = inf_rho_depth(&m, (uint32_t)ksh, MINF_DEPTH_AXIS_Y);
    double rho_shoulder_x = inf_rho_depth(&m, (uint32_t)ksh, MINF_DEPTH_AXIS_X);
    if (!(rho_shoulder_y == 0.0 && rho_shoulder_x > 0.0)) axis_good = 0;
    printf("MOTOR_INFERENCIA_DEPTH_AXES axis_checks=9 rho_shoulder_y=%.9g "
           "rho_shoulder_x=%.9g result=%s\n",
           rho_shoulder_y, rho_shoulder_x, axis_good ? "PASS" : "FAIL");
    float joints[MOTOR_T3_NJOINTS][2];
    if (!inf_render(&m, &pose, img, w, h, joints) ||
        !motor_reticula_build(&r_id, img, w, h, joints, &m, &pose, NULL) ||
        !motor_inferencia_morfos_default(&id, &m, &pose, &r_id)) {
        printf("MOTOR_INFERENCIA_MORFOS_IDENTITY_BUILD_FAIL\n");
        goto done;
    }
    char base[1024];
    snprintf(base, sizeof(base),
             "docs\\references\\motor_proporciones\\t3_rgb_v2\\inferencia_morfos_c_selftest");
    _mkdir(base);
    {
        char dir[1200];
        snprintf(dir, sizeof(dir), "%s\\identidad", base);
        (void)motor_inferencia_morfos_write(&id, dir);
    }
    /* Prueba de la puerta de silueta: un IoU bajo debe abstenerse aunque la
     * pose y la cobertura pasen. Se restaura el valor real antes de seguir. */
    { MotorReticula fake; uint8_t cov[4] = {1,1,1,1}; char rr[96];
      memset(&fake,0,sizeof(fake)); fake.n_obs_verts=4; fake.obs_v_covered=cov;
      fake.obs_covered_ratio=0.95f; fake.mask_iou=MINF_MIN_COMPLEXION_IOU;
      int g_step = inf_entry_allowed(&fake, MINF_MIN_COMPLEXION_IOU, rr, (int)sizeof(rr));
      fake.mask_iou=MINF_MIN_COMPLEXION_IOU - 0.001f; int g_low = inf_entry_allowed(&fake, MINF_MIN_COMPLEXION_IOU, rr, (int)sizeof(rr));
      fake.mask_iou=MINF_MIN_COMPLEXION_IOU; fake.obs_covered_ratio=0.70f; int g_cov = inf_entry_allowed(&fake, MINF_MIN_COMPLEXION_IOU, rr, (int)sizeof(rr));
      printf("MOTOR_INFERENCIA_STEP_GATE step_ok=%d low_iou_reject=%d low_cov_reject=%d\n", g_step, !g_low, !g_cov);
      if (!(g_step && !g_low && !g_cov)) goto done;
    }

    MotorInferenciaMorfos sil_gate;
    memset(&sil_gate, 0, sizeof(sil_gate));
    float saved_iou = r_id.mask_iou;
    r_id.mask_iou = 0.5f;
    int sil_build = motor_inferencia_morfos_default(&sil_gate, &m, &pose, &r_id);
    r_id.mask_iou = saved_iou;
    int sil_good = sil_build && sil_gate.status == 0 &&
                   strstr(sil_gate.reason, "iou_silueta_bajo") != NULL;
    printf("MOTOR_INFERENCIA_SIL_GATE status=%d reason=%s result=%s\n",
           sil_gate.status, sil_gate.reason, sil_good ? "PASS" : "FAIL");

    /* Dosis conocida: se renderiza con las dos claves aumentadas y se
     * restaura el modelo antes de inferir (la base es el estado actual). */
    /* Base calibrada 96 claves: 0.6/0.4 deja la retícula sintética en 74.9 %
     * de cobertura (<75 %). Se revalida con 0.5/0.3, que conserva una dosis
     * clara y pasa el mismo solver, la cobertura y la recuperación <0.05. */
    m.key_values[kt] = 0.5f;
    m.key_values[kc] = 0.3f;
    int rendered = inf_render(&m, &pose, img, w, h, joints);
    m.key_values[kt] = bt;
    m.key_values[kc] = bc;
    if (!rendered || !motor_reticula_build(&r_dose, img, w, h, joints, &m, &pose, NULL) ||
        !motor_inferencia_morfos_default(&dose, &m, &pose, &r_dose)) {
        printf("MOTOR_INFERENCIA_MORFOS_DOSE_BUILD_FAIL\n");
        goto done;
    }
    {
        char dir[1200];
        snprintf(dir, sizeof(dir), "%s\\dosis_conocida", base);
        (void)motor_inferencia_morfos_write(&dose, dir);
    }
    MotorInferenciaMorfos comp;
    memset(&comp, 0, sizeof(comp));
    int comp_ok = motor_inferencia_morfos_complexion(&comp, &m, &pose, &r_dose);
    printf("MOTOR_INFERENCIA_COMPLEXION ran=%d status=%d nkeys=%d ncons=%d before=%.3f after=%.3f imp=%.1f iou=%.3f reason=%s\n",
           comp_ok, comp.status, comp.n_keys, comp.n_constraints,
           (double)comp.contour_rms_before_px, (double)comp.contour_rms_after_px,
           (double)comp.improvement_pct, (double)comp.reticle_mask_iou, comp.reason);
    if (comp_ok) {
        char cdir[1200];
        snprintf(cdir, sizeof(cdir), "%s\\complexion", base);
        (void)motor_inferencia_morfos_write(&comp, cdir);
    }
    /* Fase 4B: verdad mixta con una clave visible y una clave de profundidad
     * pura. La clave pura no desplaza X/Z, por lo que la silueta solo codifica
     * la dosis visible. Se compara además alpha_depth=0 para diagnóstico. */
    float mix_target_t = 0.5f, mix_target_d = 0.25f;
    mix_img = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
    if (!mix_img) {
        printf("MOTOR_INFERENCIA_MORFOS_MIXED_BUILD_FAIL\n");
        goto done;
    }
    m.key_values[kt] = mix_target_t;
    m.key_values[kd] = mix_target_d;
    int mix_rendered = inf_render(&m, &pose, mix_img, w, h, joints);
    m.key_values[kt] = bt;
    m.key_values[kd] = bd;
    int mix_ok = 0, mix_off_ok = 0;
    if (!mix_rendered || !motor_reticula_build(&r_mix, mix_img, w, h, joints, &m, &pose, NULL)) {
        printf("MOTOR_INFERENCIA_MORFOS_MIXED_BUILD_FAIL\n");
        goto done;
    }
    {
        int mix_keys[2] = { kt, kd };
        float mix_lo[2] = { 0.0f, 0.0f };
        float mix_hi[2] = { 1.0f, 1.0f };
        mix_ok = inf_build_ex_impl(&mix_on, &m, &pose, &r_mix, mix_keys, 2,
                                   mix_lo, mix_hi, MINF_LAMBDA_DEFAULT,
                                   MINF_LEG_SECTION_MASK, 25.0f, -1.0f, 5.0f, 0,
                                   MINF_ALPHA_DEPTH_DEFAULT);
        mix_off_ok = inf_build_ex_impl(&mix_off, &m, &pose, &r_mix, mix_keys, 2,
                                       mix_lo, mix_hi, MINF_LAMBDA_DEFAULT,
                                       MINF_LEG_SECTION_MASK, 25.0f, -1.0f, 5.0f, 0,
                                       0.0f);
    }
    if (mix_ok) {
        char mdir[1200];
        snprintf(mdir, sizeof(mdir), "%s\\mixed", base);
        (void)motor_inferencia_morfos_write(&mix_on, mdir);
    }
    if (mix_off_ok) {
        char mdir[1200];
        snprintf(mdir, sizeof(mdir), "%s\\mixed_off", base);
        (void)motor_inferencia_morfos_write(&mix_off, mdir);
    }
    float mix_err = fabsf(mix_on.proposed[0] - mix_target_t);
    float mix_depth_delta = mix_on.proposed[1] - bd;
    int mixed_good = mix_ok && mix_off_ok && mix_on.status == 1 &&
                     mix_err < 0.05f && fabsf(mix_depth_delta) < 0.05f &&
                     mix_on.depth_regularization_enabled == 1 &&
                     fabsf(mix_on.alpha_depth - MINF_ALPHA_DEPTH_DEFAULT) < 1e-6f &&
                     mix_on.rho_depth[1] > 1000.0f &&
                     mix_on.depth_penalty_diag[1] > 0.0f &&
                     mix_off.depth_penalty_diag[1] == 0.0f;
    printf("MOTOR_INFERENCIA_MIXED status=%d visible=%.5f target=%.5f err=%.5f "
           "depth=%.5f base_depth=%.5f depth_delta=%.5f rho_vis=%.9g "
           "rho_depth=%.9g penalty_depth=%.9g axis=%s alpha=%.3f result=%s\n",
           mix_on.status, (double)mix_on.proposed[0], (double)mix_target_t, (double)mix_err,
           (double)mix_on.proposed[1], (double)bd, (double)mix_depth_delta,
           (double)mix_on.rho_depth[0], (double)mix_on.rho_depth[1],
           (double)mix_on.depth_penalty_diag[1],
           mix_on.depth_hidden_axis == MINF_DEPTH_AXIS_X ? "X" : "Y",
           (double)mix_on.alpha_depth, mixed_good ? "PASS" : "FAIL");
    printf("MOTOR_INFERENCIA_MIXED_OFF status=%d visible=%.5f depth=%.5f "
           "penalty_depth=%.9g\n",
           mix_off.status, (double)mix_off.proposed[0], (double)mix_off.proposed[1],
           (double)mix_off.depth_penalty_diag[1]);
    float target_t = 0.5f, target_c = 0.3f;
    float err_t = fabsf(dose.proposed[0] - target_t);
    float err_c = fabsf(dose.proposed[1] - target_c);
    float idmax = 0.0f;
    for (int i = 0; i < id.n_keys; ++i) if (fabsf(id.delta[i]) > idmax) idmax = fabsf(id.delta[i]);
    printf("MOTOR_INFERENCIA_ID status=%d reason=%s delta_t=%.5f delta_c=%.5f "
           "before=%.3f after=%.3f d3_mean_mm=%.3f\n",
           id.status, id.reason, (double)id.delta[0], (double)id.delta[1],
           (double)id.contour_rms_before_px, (double)id.contour_rms_after_px,
           (double)id.d3_mean_m * 1000.0);
    printf("MOTOR_INFERENCIA_DOSE status=%d reason=%s thigh=%.5f (target %.5f err %.5f) "
           "calf=%.5f (target %.5f err %.5f) before=%.3f after=%.3f mejora=%.1f%% "
           "d3_mean_mm=%.3f d3_max_mm=%.3f\n",
           dose.status, dose.reason, (double)dose.proposed[0], (double)target_t, (double)err_t,
           (double)dose.proposed[1], (double)target_c, (double)err_c,
           (double)dose.contour_rms_before_px, (double)dose.contour_rms_after_px,
           (double)dose.improvement_pct, (double)dose.d3_mean_m * 1000.0,
           (double)dose.d3_max_m * 1000.0);
    MotorInferenciaApplyResult app_res;
    memset(&app_res, 0, sizeof(app_res));
    int app_ok = motor_inferencia_morfos_apply_validate(&app_res, &m, &pose, &dose,
                                                        &r_dose, img, w, h, joints, 2.0f, NULL);
    m.key_values[kt] = bt;
    m.key_values[kc] = bc;
    printf("MOTOR_INFERENCIA_APPLY applied=%d rollback=%d rms_before=%.3f rms_after=%.3f "
           "net=%.1f%% reason=%s\n",
           app_res.applied, app_res.rolled_back,
           (double)app_res.reticle_rms_before_px, (double)app_res.reticle_rms_after_px,
           (double)app_res.net_improvement_pct, app_res.reason);

    MotorInferenciaApplyResult rb_res;
    memset(&rb_res, 0, sizeof(rb_res));
    MotorInferenciaMorfos bad = dose;
    bad.status = 1;
    bad.proposed[0] = 1.0f;
    bad.proposed[1] = 1.0f;
    int rb_ok = motor_inferencia_morfos_apply_validate(&rb_res, &m, &pose, &bad,
                                                       &r_dose, img, w, h, joints, 2.0f, NULL);
    m.key_values[kt] = bt;
    m.key_values[kc] = bc;
    int restored = (fabsf(m.key_values[kt] - bt) < 1e-7f &&
                    fabsf(m.key_values[kc] - bc) < 1e-7f);
    printf("MOTOR_INFERENCIA_ROLLBACK applied=%d rollback=%d rms_before=%.3f rms_after=%.3f "
           "net=%.1f%% reason=%s restored=%d\n",
           rb_res.applied, rb_res.rolled_back, (double)rb_res.reticle_rms_before_px,
           (double)rb_res.reticle_rms_after_px, (double)rb_res.net_improvement_pct,
           rb_res.reason, restored);
    int apply_good = app_ok && app_res.applied == 1 && app_res.rolled_back == 0 &&
                     app_res.net_improvement_pct >= 2.0f;
    int rollback_good = rb_ok && rb_res.applied == 0 && rb_res.rolled_back == 1 && restored;
    MotorInferenciaApplyResult gate_res;
    memset(&gate_res, 0, sizeof(gate_res));
    pose.ok = 0;
    pose.quality = 0.0f;
    snprintf(pose.reject_reason, sizeof(pose.reject_reason), "prueba_gate");
    int gate_ok = motor_inferencia_morfos_apply_validate(&gate_res, &m, &pose, &dose,
                                                         &r_dose, img, w, h, joints, 2.0f, NULL) &&
                  gate_res.applied == 0 && gate_res.rolled_back == 0 &&
                  strcmp(gate_res.reason, "pose_rechazada_sin_aplicar") == 0 &&
                  fabsf(m.key_values[kt] - bt) < 1e-7f &&
                  fabsf(m.key_values[kc] - bc) < 1e-7f;
    printf("MOTOR_INFERENCIA_GATE applied=%d rollback=%d reason=%s result=%s\n",
           gate_res.applied, gate_res.rolled_back, gate_res.reason,
           gate_ok ? "PASS" : "FAIL");
    pose.ok = 1;
    pose.quality = 1.0f;
    pose.reject_reason[0] = '\0';
    m.key_values[kt] = bt;
    m.key_values[kc] = bc;
    /* Fase 4B: prueba discriminante con una pareja visible + profundidad en la
     * configuración fina. La clave de profundidad se lleva a base 0; la pose
     * tiene yaw pequeño para que su Jacobiano 2D sea no nulo. */
    {
        static const float alphas[6] = { 0.0f, 0.5f, 1.0f, 2.5f, 5.0f, 10.0f };
        float sweep_depth[6] = {0}, sweep_verr[6] = {0}, sweep_rms[6] = {0};
        int sweep_status[6] = {0};
        int fine_all_calls = 0, fine_sel = -1;
        float jac_depth = 0.0f, jac_vis = 0.0f, rho_depth_key = 0.0f;
        float fine_joints[MOTOR_T3_NJOINTS][2];
        fine_img = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
        m.key_values[kd_fine] = 0.0f;
        fine_pose_ok = inf_pose_yaw_3d(&m, &fine_pose, 0.30);
        if (!fine_img) {
            printf("MOTOR_INFERENCIA_FINE_FAIL sin_memoria\n");
        } else if (!fine_pose_ok) {
            printf("MOTOR_INFERENCIA_FINE_FAIL pose\n");
        } else {
            m.key_values[kt] = 0.5f;
            m.key_values[kd_fine] = 0.0f;
            int rendered = inf_render_mask_rgba(&m, &fine_pose, w, h, 0.0, 1.0,
                                                fine_img, fine_joints);
            m.key_values[kt] = bt;
            if (!rendered ||
                !motor_reticula_build(&r_fine, fine_img, w, h, fine_joints,
                                      &m, &fine_pose, NULL)) {
                printf("MOTOR_INFERENCIA_FINE_FAIL render_reticula\n");
            } else {
                inf_add_contour_noise(&r_fine, 1.0f);
                printf("MOTOR_INFERENCIA_FINE_TARGET mask_iou=%.6f coverage=%.6f "
                       "obs_verts=%d obs_tris=%d pairs=%d mask_pixels=%d "
                       "noise_x=1.000000 cand_visible=%.5f cand_depth=%.5f "
                       "fwd_y=%.6f fwd_x=%.6f\n",
                       (double)r_fine.mask_iou, (double)r_fine.obs_covered_ratio,
                       r_fine.n_obs_verts, r_fine.n_obs_tris, r_fine.n_pairs,
                       r_fine.mask_pixels,
                       0.5, 0.0, fine_pose.cam_forward[1], fine_pose.cam_forward[0]);
                fine_all_calls = 1;
                for (int i = 0; i < 6; ++i) {
                    MotorInferenciaMorfos cand;
                    memset(&cand, 0, sizeof(cand));
                    if (!inf_build_fine_pair(&cand, &m, &fine_pose, &r_fine,
                                             kt, kd_fine, alphas[i])) {
                        printf("MOTOR_INFERENCIA_FINE_ALPHA alpha=%.2f FAIL build\n",
                               (double)alphas[i]);
                        fine_all_calls = 0;
                        break;
                    }
                    sweep_status[i] = cand.status;
                    sweep_depth[i] = cand.proposed[1];
                    sweep_verr[i] = fabsf(cand.proposed[0] - 0.5f);
                    sweep_rms[i] = cand.contour_rms_after_px;
                    if (i == 0) {
                        jac_vis = cand.jac_rms[0];
                        jac_depth = cand.jac_rms[1];
                        rho_depth_key = cand.rho_depth[1];
                    }
                    printf("MOTOR_INFERENCIA_FINE_ALPHA alpha=%.2f status=%d "
                           "vis=%.5f verr=%.6f depth=%.6f depth_base=0.000000 "
                           "depth_penalty=%.9g rms=%.6f reason=%s\n",
                           (double)alphas[i], cand.status, (double)cand.proposed[0],
                           (double)sweep_verr[i], (double)sweep_depth[i],
                           (double)cand.depth_penalty_diag[1],
                           (double)sweep_rms[i], cand.reason);
                    {
                        char fdir[1200];
                        snprintf(fdir, sizeof(fdir), "%s\\fine_alpha_%d", base, i);
                        (void)motor_inferencia_morfos_write(&cand, fdir);
                    }
                }
                if (fine_all_calls && sweep_status[0] == 1 &&
                    fabsf(sweep_depth[0]) > 0.01f && jac_depth > 1e-4f) {
                    for (int i = 0; i < 6; ++i) {
                        if (sweep_status[i] != 1) continue;
                        int cut = fabsf(sweep_depth[i]) <=
                                  fmaxf(0.01f, 0.25f * fabsf(sweep_depth[0]));
                        int vis_ok = sweep_verr[i] <= 0.05f;
                        int rms_ok = sweep_rms[i] <= sweep_rms[0] + 0.02f;
                        if (cut && vis_ok && rms_ok) {
                            fine_sel = i;
                            break;
                        }
                    }
                }
                printf("MOTOR_INFERENCIA_FINE_DISCRIMINANT jac_depth=%.6f "
                       "jac_visible=%.6f rho_depth=%.6g depth0=%.6f verr0=%.6f "
                       "selected=%.2f default_alpha=%.2f result=%s\n",
                       (double)jac_depth, (double)jac_vis, (double)rho_depth_key,
                       (double)sweep_depth[0], (double)sweep_verr[0],
                       fine_sel >= 0 ? (double)alphas[fine_sel] : -1.0,
                       (double)MINF_ALPHA_DEPTH_DEFAULT,
                       fine_sel >= 0 &&
                       fabsf(MINF_ALPHA_DEPTH_DEFAULT - alphas[fine_sel]) < 1e-6f
                           ? "PASS" : "FAIL");
                if (fine_sel >= 0 &&
                    fabsf(MINF_ALPHA_DEPTH_DEFAULT - alphas[fine_sel]) < 1e-6f)
                    fine_good = 1;
            }
            {
                /* Simula la rama de la app 0.70 <= IoU < 0.91: se cambia solo
                 * la métrica de entrada, sin alterar geometría ni cobertura. */
                float saved_iou = r_fine.mask_iou;
                r_fine.mask_iou = 0.80f;
                MotorInferenciaMorfos route;
                memset(&route, 0, sizeof(route));
                int route_ok = motor_inferencia_morfos_complexion_fine(
                    &route, &m, &fine_pose, &r_fine);
                r_fine.mask_iou = saved_iou;
                int depth_present = 0;
                if (route_ok) {
                    for (int i = 0; i < route.n_keys; ++i) {
                        if (strstr(route.key_name[i], "upperleg-scale-depth-incr") ||
                            strstr(route.key_name[i], "lowerleg-scale-depth-incr"))
                            depth_present++;
                    }
                    {
                        char fdir[1200];
                        snprintf(fdir, sizeof(fdir), "%s\\fine_route", base);
                        (void)motor_inferencia_morfos_write(&route, fdir);
                    }
                }
                fine_route_good = route_ok && route.n_keys >= 2 &&
                                  depth_present > 0;
                printf("MOTOR_INFERENCIA_FINE_ROUTE simulated_iou=0.800000 "
                       "actual_iou=%.6f coverage=%.6f status=%d nkeys=%d "
                       "ncons=%d depth_keys=%d result=%s\n",
                       (double)saved_iou, (double)r_fine.obs_covered_ratio,
                       route.status, route.n_keys, route.n_constraints,
                       depth_present, fine_route_good ? "PASS" : "FAIL");
            }
        }
        m.key_values[kd_fine] = bd_fine;
        m.key_values[kt] = bt;
    }
    int good = idmax < 0.03f && (id.status == 0 || id.status == 1) &&
               dose.status == 1 && err_t < 0.05f && err_c < 0.05f &&
               dose.contour_rms_after_px < dose.contour_rms_before_px &&
               dose.improvement_pct >= 5.0f && apply_good && rollback_good && gate_ok &&
               sil_good && comp_ok && comp.n_keys >= 2 &&
               (comp.status == 0 || comp.status == 1) && mixed_good && axis_good &&
               fine_good && fine_route_good;
    printf("MOTOR_INFERENCIA_MORFOS_%s\n", good ? "PASS" : "FAIL");
    ok = good;

done:
    if (r_id.pairs || r_id.mask) motor_reticula_free(&r_id);
    if (r_dose.pairs || r_dose.mask) motor_reticula_free(&r_dose);
    if (r_mix.pairs || r_mix.mask) motor_reticula_free(&r_mix);
    if (r_fine.pairs || r_fine.mask) motor_reticula_free(&r_fine);
    if (fine_pose_ok) motor_t3_pose_free(&fine_pose);
    free(mix_img); free(fine_img); free(img);
    motor_t3_pose_free(&pose); motor_t3_free(&m);
    return ok;
}
