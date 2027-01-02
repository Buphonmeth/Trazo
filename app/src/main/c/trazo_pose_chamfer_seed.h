/**
 * @file trazo_pose_chamfer_seed.h
 * @brief DT2D exacta + banco de semillas de pose con silueta T3 real.
 *
 * - trazo_dt1d_sq / trazo_dt2d_compute: transformada de distancia euclidiana
 *   exacta (Felzenszwalb-Huttenlocher) en dos pasadas lineales.
 * - trazo_pose_seed_init: construye un MotorT3Pose real desde una semilla:
 *   escribe las rotaciones totales en p->pose_rot[c] (mapeadas por c_target:
 *   11/12 muslo, 13/14 tibia), aplica el skinning real a p->bone_mats con
 *   m->c_bone y m->desc_mask y fija la cámara ortográfica por yaw/pitch.
 *   arm_abd_rad queda reservado: el reposo de T3 ya tiene brazos abajo y
 *   rotarlo en Y los sube (medido en el rig).
 * - trazo_eval_pose_seeds: ajusta escala/traslación por bounding box y compara
 *   la silueta T3 renderizada con la máscara observada usando dt_fg (invasión
 *   fuera de la silueta) y dt_edge (Chamfer de contorno). Devuelve ranking.
 *
 * LÍMITES: las semillas son heurísticas; la cuenca correcta no garantiza pose
 * 3D verdadera. motor_t3_pose_fit_3d (sin semilla) sigue reiniciando a reposo;
 * motor_t3_pose_fit_3d_from_seed parte de p->pose_rot y reconstruye bone_mats.
 * Esta cabecera no incluye la app ni aprueba pose/R7; el gate de profundidad
 * 0.75 rad rechaza la semilla sentada (profundidad 1.43 rad) en p->ok.
 */
#ifndef TRAZO_POSE_CHAMFER_SEED_H
#define TRAZO_POSE_CHAMFER_SEED_H

#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "motor_t3.h"

/* -------------------------------------------------------------------------
 * 1. Transformada de distancia euclidiana exacta 1D/2D
 * ------------------------------------------------------------------------- */
static inline int trazo_dt1d_sq(const float *f, float *d, int n) {
    if (!f || !d || n <= 0) return 0;
    int *v = (int *)malloc((size_t)n * sizeof(int));
    float *z = (float *)malloc((size_t)(n + 1) * sizeof(float));
    if (!v || !z) { free(v); free(z); return 0; }
    int k = 0;
    v[0] = 0; z[0] = -1e20f; z[1] = 1e20f;
    for (int q = 1; q < n; ++q) {
        float s = ((f[q] + (float)q * (float)q) - (f[v[k]] + (float)v[k] * (float)v[k])) /
                  (float)(2 * q - 2 * v[k]);
        while (s <= z[k]) {
            k--;
            s = ((f[q] + (float)q * (float)q) - (f[v[k]] + (float)v[k] * (float)v[k])) /
                (float)(2 * q - 2 * v[k]);
        }
        k++;
        v[k] = q; z[k] = s; z[k + 1] = 1e20f;
    }
    k = 0;
    for (int q = 0; q < n; ++q) {
        while (z[k + 1] < (float)q) k++;
        float dx = (float)(q - v[k]);
        d[q] = dx * dx + f[v[k]];
    }
    free(v); free(z);
    return 1;
}

static inline int trazo_dt2d_compute(const uint8_t *obs_mask, int w, int h,
                                     float *out_dt_fg, float *out_dt_edge) {
    if (!obs_mask || !out_dt_fg || !out_dt_edge || w <= 2 || h <= 2) return 0;
    size_t total = (size_t)w * (size_t)h;
    float *grid_fg = (float *)malloc(total * sizeof(float));
    float *grid_edge = (float *)malloc(total * sizeof(float));
    int max_dim = w > h ? w : h;
    float *col_in = (float *)malloc((size_t)max_dim * sizeof(float));
    float *col_out = (float *)malloc((size_t)max_dim * sizeof(float));
    if (!grid_fg || !grid_edge || !col_in || !col_out) {
        free(grid_fg); free(grid_edge); free(col_in); free(col_out);
        return 0;
    }
    const float INF = 1e12f;
    for (int y = 0; y < h; ++y) {
        for (int x = 0; x < w; ++x) {
            size_t idx = (size_t)y * (size_t)w + (size_t)x;
            int fg = obs_mask[idx] != 0;
            grid_fg[idx] = fg ? 0.0f : INF;
            int is_edge = 0;
            if (fg) {
                if (x == 0 || y == 0 || x == w - 1 || y == h - 1) is_edge = 1;
                else if (obs_mask[idx - 1] == 0 || obs_mask[idx + 1] == 0 ||
                         obs_mask[idx - w] == 0 || obs_mask[idx + w] == 0) is_edge = 1;
            }
            grid_edge[idx] = is_edge ? 0.0f : INF;
        }
    }
    float *targets[2] = { grid_fg, grid_edge };
    float *outputs[2] = { out_dt_fg, out_dt_edge };
    for (int pass = 0; pass < 2; ++pass) {
        float *g = targets[pass];
        float *out = outputs[pass];
        for (int x = 0; x < w; ++x) {
            for (int y = 0; y < h; ++y) col_in[y] = g[(size_t)y * (size_t)w + (size_t)x];
            if (!trazo_dt1d_sq(col_in, col_out, h)) {
                free(grid_fg); free(grid_edge); free(col_in); free(col_out);
                return 0;
            }
            for (int y = 0; y < h; ++y) g[(size_t)y * (size_t)w + (size_t)x] = col_out[y];
        }
        for (int y = 0; y < h; ++y) {
            if (!trazo_dt1d_sq(&g[(size_t)y * (size_t)w], col_out, w)) {
                free(grid_fg); free(grid_edge); free(col_in); free(col_out);
                return 0;
            }
            for (int x = 0; x < w; ++x) {
                float v = col_out[x] > 0.0f ? col_out[x] : 0.0f;
                out[(size_t)y * (size_t)w + (size_t)x] = sqrtf(v);
            }
        }
    }
    free(grid_fg); free(grid_edge); free(col_in); free(col_out);
    return 1;
}

/* -------------------------------------------------------------------------
 * 2. Semillas de pose y aplicación al rig real T3
 * ------------------------------------------------------------------------- */
typedef struct {
    const char *name;
    float yaw_rad;
    float pitch_rad;
    float hip_flex_rad;    /* + = flexión hacia delante (-Y en T3) */
    float hip_abd_rad;     /* + = apertura lateral */
    float knee_flex_rad;   /* - = flexión posterior de pantorrilla */
    float arm_abd_rad;     /* reservado; el banco actual no rota brazos */
} TrazoPoseSeedDef;

typedef struct {
    int   best_seed_idx;
    char  best_seed_name[48];
    float best_score;
    float chamfer_edge_px;
    float outside_penalty_px;
    float est_scale;
    float est_tx;
    float est_ty;
} TrazoSeedEvalResult;

static inline int trazo_get_canonical_seeds(const TrazoPoseSeedDef **out_seeds) {
    static const TrazoPoseSeedDef k_seeds[] = {
        { "pie_frontal_neutra",   0.00f,  0.00f, 0.00f, 0.05f,  0.00f, 1.15f },
        { "sentada_frontal",      0.00f,  0.05f, 1.42f, 0.12f, -1.42f, 1.25f },
        { "sentada_abierta",      0.00f,  0.08f, 1.28f, 0.28f, -1.25f, 1.10f },
        { "tres_cuartos_izq",     0.55f,  0.00f, 0.00f, 0.05f,  0.00f, 1.15f },
        { "tres_cuartos_der",    -0.55f,  0.00f, 0.00f, 0.05f,  0.00f, 1.15f },
        { "perfil_izquierdo",     1.45f,  0.00f, 0.00f, 0.02f,  0.00f, 1.25f }
    };
    if (out_seeds) *out_seeds = k_seeds;
    return (int)(sizeof(k_seeds) / sizeof(k_seeds[0]));
}

static inline void trazo_seed_rotvec3(const double r[3], double R[3][3]) {
    double a = sqrt(r[0] * r[0] + r[1] * r[1] + r[2] * r[2]);
    if (a < 1e-12) {
        memset(R, 0, 9 * sizeof(double));
        R[0][0] = R[1][1] = R[2][2] = 1.0;
        return;
    }
    double x = r[0] / a, y = r[1] / a, z = r[2] / a;
    double c = cos(a), s = sin(a), C = 1.0 - c;
    R[0][0] = c + x * x * C; R[0][1] = x * y * C - z * s; R[0][2] = x * z * C + y * s;
    R[1][0] = y * x * C + z * s; R[1][1] = c + y * y * C; R[1][2] = y * z * C - x * s;
    R[2][0] = z * x * C - y * s; R[2][1] = z * y * C + x * s; R[2][2] = c + z * z * C;
}

/* Matriz de rotación total -> vector axis-angle, para guardar la semilla en
 * p->pose_rot[c] (que después reconstruye pose_prepare_from_seed). */
static inline void trazo_seed_mat_to_rotvec(const double R[3][3], double r[3]) {
    double c = 0.5 * (R[0][0] + R[1][1] + R[2][2] - 1.0);
    if (c > 1.0) c = 1.0;
    if (c < -1.0) c = -1.0;
    double a = acos(c);
    if (a < 1e-12) { r[0] = r[1] = r[2] = 0.0; return; }
    double s = sin(a);
    if (fabs(s) > 1e-9) {
        double k = a / (2.0 * s);
        r[0] = k * (R[2][1] - R[1][2]);
        r[1] = k * (R[0][2] - R[2][0]);
        r[2] = k * (R[1][0] - R[0][1]);
        return;
    }
    /* Cerca de pi: eje desde la diagonal simétrica. */
    double ax = sqrt(fmax(0.0, (R[0][0] + 1.0) * 0.5));
    double ay = sqrt(fmax(0.0, (R[1][1] + 1.0) * 0.5));
    double az = sqrt(fmax(0.0, (R[2][2] + 1.0) * 0.5));
    if (R[0][1] + R[1][0] < 0.0) ay = -ay;
    if (R[0][2] + R[2][0] < 0.0) az = -az;
    double n = sqrt(ax * ax + ay * ay + az * az);
    if (n < 1e-12) { r[0] = r[1] = r[2] = 0.0; return; }
    r[0] = a * ax / n;
    r[1] = a * ay / n;
    r[2] = a * az / n;
}

/* Misma composición que pose_rotate_bone_R de motor_t3.c: aplica R alrededor
 * de center a bone y a sus descendientes mediante m->desc_mask. */
static inline void trazo_seed_rotate_bone(const MotorT3 *m, MotorT3Pose *p, int bone,
                                          const float center[3], const double R[3][3]) {
    if (!m || !p || !p->bone_mats || !m->desc_mask || bone < 0 || (uint32_t)bone >= m->n_bones)
        return;
    float A[16];
    for (int r = 0; r < 3; ++r) {
        A[r * 4 + 0] = (float)R[r][0];
        A[r * 4 + 1] = (float)R[r][1];
        A[r * 4 + 2] = (float)R[r][2];
        A[r * 4 + 3] = (float)(center[r] -
            (R[r][0] * center[0] + R[r][1] * center[1] + R[r][2] * center[2]));
    }
    A[12] = A[13] = A[14] = 0.0f; A[15] = 1.0f;
    const uint8_t *row = m->desc_mask + (size_t)bone * m->n_bones;
    for (uint32_t d = 0; d < m->n_bones; ++d) {
        if (!row[d]) continue;
        float *M = p->bone_mats + (size_t)d * 16;
        float O[16];
        for (int r = 0; r < 4; ++r) for (int c = 0; c < 4; ++c) {
            float s = 0.0f;
            for (int k = 0; k < 4; ++k) s += A[r * 4 + k] * M[k * 4 + c];
            O[r * 4 + c] = s;
        }
        memcpy(M, O, sizeof(O));
    }
}

static inline void trazo_seed_center(const MotorT3 *m, const MotorT3Pose *p, int bone,
                                     float ctr[3]) {
    const float *M = p->bone_mats + (size_t)bone * 16;
    const float *rh = m->bone_rest_head + (size_t)bone * 3;
    ctr[0] = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
    ctr[1] = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
    ctr[2] = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
}

/* Construye un MotorT3Pose real desde la semilla: llena p->pose_rot[c] y
 * p->bone_mats con muslos/tibias (c_target 11/12 y 13/14) y fija cámara
 * yaw/pitch. No aplica arm_abd_rad. El llamador libera con motor_t3_pose_free. */
static inline int trazo_pose_seed_init(const MotorT3 *m, const TrazoPoseSeedDef *seed,
                                       MotorT3Pose *p) {
    if (!m || !seed || !p) return 0;
    if (!motor_t3_pose_init(m, p)) return 0;
    if (!m->c_bone || !m->c_target || !m->bone_rest_head || !m->desc_mask) return 0;

    /* Rotaciones totales por restricción, mapeadas por c_target real:
     *   t=11/12 (rodilla L/R) -> muslo: Ry(+-hip_abd) * Rx(-hip_flex)
     *   t=13/14 (tobillo L/R) -> tibia: Rx(-knee_flex)
     * Signos medidos en el rig: esta convención deja las rodillas delante
     * (y=-0.418) y los tobillos debajo (z=0.454); la opuesta las manda detrás
     * (y=+0.389), que es arrodillarse hacia atrás, no sentarse.
     * arm_abd_rad NO se aplica: el reposo de T3 ya tiene brazos abajo
     * (muñecas z=0.919) y girar 1.25 rad en Y las sube a z=1.16-1.23 en los
     * cuatro signos probados; queda reservado hasta definir su semántica. */
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        int tgt = m->c_target[c];
        int b = m->c_bone[c];
        double R[3][3];
        int has = 1;
        if (tgt == 11 || tgt == 12) {
            double flex = (double)seed->hip_flex_rad;
            double abd = (double)seed->hip_abd_rad * (tgt == 11 ? 1.0 : -1.0);
            double rvx[3] = { -flex, 0.0, 0.0 };
            double rvy[3] = { 0.0, abd, 0.0 };
            double Rx[3][3], Ry[3][3];
            trazo_seed_rotvec3(rvx, Rx);
            trazo_seed_rotvec3(rvy, Ry);
            for (int r = 0; r < 3; ++r)
                for (int cc = 0; cc < 3; ++cc)
                    R[r][cc] = Ry[r][0] * Rx[0][cc] + Ry[r][1] * Rx[1][cc] + Ry[r][2] * Rx[2][cc];
        } else if (tgt == 13 || tgt == 14) {
            double knee = -(double)seed->knee_flex_rad;
            double rv[3] = { knee, 0.0, 0.0 };
            trazo_seed_rotvec3(rv, R);
        } else {
            has = 0;
        }
        if (!has || b < 0 || (uint32_t)b >= m->n_bones) continue;
        trazo_seed_mat_to_rotvec(R, p->pose_rot[c]);
        float ctr[3];
        trazo_seed_center(m, p, b, ctr);
        trazo_seed_rotate_bone(m, p, b, ctr, R);
    }

    /* Cámara ortográfica: frente (r=+X, u=+Z, f=+Y), yaw alrededor de Z y pitch
     * alrededor del right de la cámara. */
    double yaw = (double)seed->yaw_rad, pitch = (double)seed->pitch_rad;
    double r0[3] = { cos(yaw), sin(yaw), 0.0 };
    double f0[3] = { -sin(yaw), cos(yaw), 0.0 };
    double u0[3] = { 0.0, 0.0, 1.0 };
    double Rc[3][3];
    double rv[3] = { r0[0] * pitch, r0[1] * pitch, r0[2] * pitch };
    trazo_seed_rotvec3(rv, Rc);
    double u[3], f[3];
    for (int i = 0; i < 3; ++i) {
        u[i] = Rc[i][0] * u0[0] + Rc[i][1] * u0[1] + Rc[i][2] * u0[2];
        f[i] = Rc[i][0] * f0[0] + Rc[i][1] * f0[1] + Rc[i][2] * f0[2];
    }
    p->cam_3d = 1;
    for (int i = 0; i < 3; ++i) {
        p->cam_right[i] = r0[i];
        p->cam_up[i] = u[i];
        p->cam_forward[i] = f[i];
    }
    p->cam_scale = 1.0;
    p->cam_tx = 0.0;
    p->cam_ty = 0.0;
    return 1;
}

/* Evalúa las semillas contra la máscara observada. obs_mask debe ser la silueta
 * completa de la persona (no el recorte R7 de 920x521). Devuelve 1 si hay
 * ganadora y deja ranking/medidas en out_res. */
static inline int trazo_eval_pose_seeds(
    const MotorT3 *m,
    const uint8_t *obs_mask,
    int img_w, int img_h,
    int crop_y_start,
    TrazoSeedEvalResult *out_res) {
    if (!m || !obs_mask || !out_res || !m->body_rest || !m->body_index ||
        !m->tris || m->n_kept <= 0 || img_w <= 2 || img_h <= 2) return 0;
    memset(out_res, 0, sizeof(*out_res));
    out_res->best_seed_idx = -1;
    out_res->best_score = FLT_MAX;
    if (crop_y_start < 0) crop_y_start = 0;

    int obs_minx = img_w, obs_maxx = -1, obs_miny = img_h, obs_maxy = -1;
    for (int y = crop_y_start; y < img_h; ++y) {
        for (int x = 0; x < img_w; ++x) {
            if (obs_mask[(size_t)y * (size_t)img_w + (size_t)x] != 0) {
                if (x < obs_minx) obs_minx = x;
                if (x > obs_maxx) obs_maxx = x;
                if (y < obs_miny) obs_miny = y;
                if (y > obs_maxy) obs_maxy = y;
            }
        }
    }
    if (obs_maxx < obs_minx || obs_maxy < obs_miny) {
        return 0;
    }
    float obs_w = (float)(obs_maxx - obs_minx + 1);
    float obs_h = (float)(obs_maxy - obs_miny + 1);
    float obs_cx = 0.5f * (float)(obs_minx + obs_maxx);
    float obs_cy = 0.5f * (float)(obs_miny + obs_maxy);

    size_t total = (size_t)img_w * (size_t)img_h;
    float *dt_fg = (float *)malloc(total * sizeof(float));
    float *dt_edge = (float *)malloc(total * sizeof(float));
    uint8_t *sil = (uint8_t *)malloc(total);
    if (!dt_fg || !dt_edge || !sil) {
        free(dt_fg); free(dt_edge); free(sil); return 0;
    }
    if (!trazo_dt2d_compute(obs_mask, img_w, img_h, dt_fg, dt_edge)) {
        free(dt_fg); free(dt_edge); free(sil);
        return 0;
    }

    const TrazoPoseSeedDef *seeds = NULL;
    int n_seeds = trazo_get_canonical_seeds(&seeds);
    size_t nb = (size_t)m->n_kept;
    float *posed = (float *)malloc(nb * 3 * sizeof(float));
    if (!posed) { free(dt_fg); free(dt_edge); free(sil); return 0; }

    for (int s = 0; s < n_seeds; ++s) {
        MotorT3Pose p;
        memset(&p, 0, sizeof(p));
        if (!trazo_pose_seed_init(m, &seeds[s], &p)) continue;
        if (!motor_t3_eval_kept_pose(m, &p, NULL, posed)) {
            motor_t3_pose_free(&p);
            continue;
        }
        /* Proyección con cámara yaw/pitch y escala 1 para derivar el bbox T3. */
        float minx = FLT_MAX, maxx = -FLT_MAX, miny = FLT_MAX, maxy = -FLT_MAX;
        for (size_t i = 0; i < nb; ++i) {
            float x, y;
            motor_t3_pose_project(&p, posed[i * 3 + 0], posed[i * 3 + 1], posed[i * 3 + 2], &x, &y);
            if (x < minx) minx = x;
            if (x > maxx) maxx = x;
            if (y < miny) miny = y;
            if (y > maxy) maxy = y;
        }
        float tw = maxx - minx, th = maxy - miny;
        if (tw < 1e-5f || th < 1e-5f) { motor_t3_pose_free(&p); continue; }
        float scale = 0.5f * (obs_w / tw + obs_h / th);
        float t3cx = 0.5f * (minx + maxx), t3cy = 0.5f * (miny + maxy);
        float tx = obs_cx - scale * t3cx;
        float ty = obs_cy - scale * t3cy;
        p.cam_scale = (double)scale;
        p.cam_tx = (double)tx;
        p.cam_ty = (double)ty;

        if (!motor_t3_render_silhouette(m, &p, img_w, img_h, sil, NULL)) {
            motor_t3_pose_free(&p);
            continue;
        }
        double sum_out = 0.0, sum_edge = 0.0;
        int n_sil = 0, n_boundary = 0;
        for (int y = 0; y < img_h; ++y) {
            for (int x = 0; x < img_w; ++x) {
                size_t idx = (size_t)y * (size_t)img_w + (size_t)x;
                if (!sil[idx]) continue;
                n_sil++;
                sum_out += (double)dt_fg[idx];
                int in = (x > 0 && x < img_w - 1 && y > 0 && y < img_h - 1 &&
                          sil[idx - 1] && sil[idx + 1] && sil[idx - img_w] && sil[idx + img_w]);
                if (!in) { n_boundary++; sum_edge += (double)dt_edge[idx]; }
            }
        }
        if (n_sil > 0 && n_boundary > 0) {
            float avg_out = (float)(sum_out / (double)n_sil);
            float avg_edge = (float)(sum_edge / (double)n_boundary);
            float aspect_err = fabsf((obs_w / obs_h) - (tw / th)) * 20.0f;
            float total_score = avg_out * 2.5f + avg_edge * 0.5f + aspect_err;
            if (total_score < out_res->best_score) {
                out_res->best_score = total_score;
                out_res->best_seed_idx = s;
                memset(out_res->best_seed_name, 0, sizeof(out_res->best_seed_name));
                strncpy(out_res->best_seed_name, seeds[s].name, sizeof(out_res->best_seed_name) - 1);
                out_res->chamfer_edge_px = avg_edge;
                out_res->outside_penalty_px = avg_out;
                out_res->est_scale = scale;
                out_res->est_tx = tx;
                out_res->est_ty = ty;
            }
        }
        motor_t3_pose_free(&p);
    }
    free(posed); free(dt_fg); free(dt_edge); free(sil);
    return (out_res->best_seed_idx >= 0) ? 1 : 0;
}

#endif /* TRAZO_POSE_CHAMFER_SEED_H */
