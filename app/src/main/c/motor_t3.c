/**
 * @file motor_t3.c
 * @brief Primera pieza del motor T3 en C: carga, shape keys, skinning y proyección.
 *
 * El binario lo genera una vez el exportador de Blender (solo datos). Aquí no hay
 * Python: el motor evalúa p = Basis + suma(valor_k * delta_k), aplica el skinning
 * lineal con las matrices de hueso de la pose guardada, aplica la máscara del
 * modificador Hide helpers (grupo body) y proyecta con la cámara ortográfica.
 *
 * ESTADO (2026-12-30): piezas 1 (modelo) y 2 (pose/cámara) del motor en C.
 *
 * MAPA:
 *   - Binario: rd/rd_u32/rd_f32 y motor_t3_load; formato v2 con esqueleto.
 *   - Evaluación: eval_stream, motor_t3_eval, motor_t3_eval_kept.
 *   - Cámara de la órbita guardada: motor_t3_project.
 *   - Pose/cámara de foto: motor_t3_pose_init/fit (2D), pose_rotate_bone_y,
 *     motor_t3_pose_fit_3d (3D ortográfico con LM), motor_t3_eval_kept_pose,
 *     motor_t3_eval_kept_subset_pose, motor_t3_pose_refina_3d (3D con
 *     correspondencias de contorno) y motor_t3_pose_project.
 *   - Silueta para verdad sintética: motor_t3_render_silhouette (z-buffer).
 *   - Autotest sintético: motor_t3_autotest.
 *
 * ESPACIOS: las posiciones de body/pose están en metros (mundo); las
 * proyecciones en px de la cámara de la pose. Las matrices de hueso son 4x4
 * fila-mayor en mundo.
 *
 * PENDIENTE (no implementado en este módulo):
 *   - la ruta 2D sigue siendo una similitud frontal con giros en el plano; la
 *     ruta 3D es ortográfica con rotación libre de cámara y rotaciones 3D de
 *     huesos, refinada desde la 2D con LM. FALTA perspectiva/distorsión,
 *     confianza calibrada por punto, datos 3D de articulaciones y validación
 *     con foto/vídeo real y pose real. La calidad/rechazo añadida es
 *     provisional y no valida el gate CP2;
 *   - el ajuste 3D tiene 36 parámetros para 30 observaciones y una sola vista:
 *     puede bajar el RMS de articulaciones sin garantizar mejor silueta; en la
 *     foto de prueba el RMS baja 52,8→9,2 px pero la cobertura de retícula
 *     baja 87,8→83,1 %. No es una validación de pose 3D;
 *   - no hay gate CP2 aprobado; los umbrales de torso/RMS/profundidad y la
 *     confianza son heurísticos sin calibrar en lote; no infiere deformaciones
 *     de malla ni dosis (piezas posteriores).
 */
#include "motor_t3.h"

#include <stddef.h>

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int rd(FILE *f, void *dst, size_t bytes) {
    return bytes == 0 || fread(dst, 1, bytes, f) == bytes;
}

static uint32_t rd_u32(FILE *f, int *ok) {
    unsigned char b[4];
    if (!rd(f, b, 4)) { *ok = 0; return 0; }
    return (uint32_t)b[0] | ((uint32_t)b[1] << 8) | ((uint32_t)b[2] << 16) | ((uint32_t)b[3] << 24);
}

static float rd_f32(FILE *f, int *ok) {
    uint32_t u = rd_u32(f, ok);
    float v;
    memcpy(&v, &u, sizeof(v));
    return v;
}

void motor_t3_free(MotorT3 *m) {
    if (!m) return;
    free(m->rest);
    free(m->tris);
    free(m->key_deltas);
    free(m->key_values);
    free(m->mesh_mw);
    free(m->bone_mats);
    free(m->skin_idx);
    free(m->skin_w);
    free(m->keep);
    free(m->ref_actual);
    free(m->ref_dose);
    free(m->ref_px);
    free(m->key_names);
    free(m->body_rest);
    free(m->body_key_deltas);
    free(m->body_skin_idx);
    free(m->body_skin_w);
    free(m->vert_offsets);
    free(m->bone_parent);
    free(m->bone_rest_head);
    free(m->joint_rest);
    free(m->joint_bone);
    free(m->c_target);
    free(m->c_parent);
    free(m->c_bone);
    free(m->body_index);
    free(m->desc_mask);
    memset(m, 0, sizeof(*m));
}

int motor_t3_load(MotorT3 *m, const char *path) {
    if (!m || !path) return 0;
    memset(m, 0, sizeof(*m));
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    int ok = 1;
    char magic[8];
    if (!rd(f, magic, 8) || memcmp(magic, "TRZ3MOT1", 8) != 0) { fclose(f); return 0; }
    m->version = rd_u32(f, &ok);
    m->n_verts = rd_u32(f, &ok);
    m->n_tris = rd_u32(f, &ok);
    m->n_keys = rd_u32(f, &ok);
    m->n_bones = rd_u32(f, &ok);
    m->n_kept = rd_u32(f, &ok);
    m->n_ref = rd_u32(f, &ok);
    m->dose_key = rd_u32(f, &ok);
    m->dose_value = rd_f32(f, &ok);
    for (int i = 0; i < 3; ++i) m->cam_pos[i] = rd_f32(f, &ok);
    for (int i = 0; i < 3; ++i) m->cam_right[i] = rd_f32(f, &ok);
    for (int i = 0; i < 3; ++i) m->cam_up[i] = rd_f32(f, &ok);
    m->px_per_m = rd_f32(f, &ok);
    m->cam_w = rd_u32(f, &ok);
    m->cam_h = rd_u32(f, &ok);
    m->skin_k = rd_u32(f, &ok);
    m->flags = rd_u32(f, &ok);
    m->mesh_mw = (float *)malloc(16 * sizeof(float));
    if (!m->mesh_mw || !rd(f, m->mesh_mw, 16 * sizeof(float))) ok = 0;
    if (!ok || m->version != 2 || m->n_verts == 0 || m->n_verts > 200000 ||
        m->n_tris > 2000000 || m->n_keys == 0 || m->n_keys > 512 || m->n_bones == 0 ||
        m->n_bones > 1024 || m->n_kept > m->n_verts || m->n_ref != m->n_kept ||
        m->skin_k > 16 || m->dose_key >= m->n_keys) {
        fclose(f);
        motor_t3_free(m);
        return 0;
    }
    size_t nv = m->n_verts;
    m->rest = (float *)malloc(nv * 3 * sizeof(float));
    m->tris = (int32_t *)malloc((size_t)m->n_tris * 3 * sizeof(int32_t));
    m->key_deltas = (float *)malloc((size_t)m->n_keys * nv * 3 * sizeof(float));
    m->key_values = (float *)malloc((size_t)m->n_keys * sizeof(float));
    m->key_names = (unsigned char (*)[64])malloc((size_t)m->n_keys * 64);
    m->bone_mats = (float *)malloc((size_t)m->n_bones * 16 * sizeof(float));
    m->skin_idx = (uint16_t *)malloc(nv * m->skin_k * sizeof(uint16_t));
    m->skin_w = (float *)malloc(nv * m->skin_k * sizeof(float));
    m->keep = (uint8_t *)malloc(nv);
    m->ref_actual = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    m->ref_dose = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    m->ref_px = (float *)malloc((size_t)m->n_kept * 2 * sizeof(float));
    m->body_index = (int32_t *)malloc(nv * sizeof(int32_t));
    m->bone_parent = (int32_t *)malloc((size_t)m->n_bones * sizeof(int32_t));
    m->bone_rest_head = (float *)malloc((size_t)m->n_bones * 3 * sizeof(float));
    m->joint_rest = (float *)malloc(MOTOR_T3_NJOINTS * 3 * sizeof(float));
    m->joint_bone = (uint16_t *)malloc(MOTOR_T3_NJOINTS * sizeof(uint16_t));
    m->c_target = (uint16_t *)malloc(MOTOR_T3_NCONSTR * sizeof(uint16_t));
    m->c_parent = (int16_t *)malloc(MOTOR_T3_NCONSTR * sizeof(int16_t));
    m->c_bone = (uint16_t *)malloc(MOTOR_T3_NCONSTR * sizeof(uint16_t));
    m->desc_mask = (uint8_t *)calloc((size_t)m->n_bones * m->n_bones, 1);
    if (!m->rest || !m->tris || !m->key_deltas || !m->key_values || !m->key_names ||
        !m->bone_mats || !m->skin_idx || !m->skin_w || !m->keep || !m->ref_actual ||
        !m->ref_dose || !m->ref_px || !m->body_index || !m->bone_parent ||
        !m->bone_rest_head || !m->joint_rest || !m->joint_bone || !m->c_target ||
        !m->c_parent || !m->c_bone || !m->desc_mask) {
        fclose(f);
        motor_t3_free(m);
        return 0;
    }
    int r = 1;
    r &= rd(f, m->rest, nv * 3 * sizeof(float));
    r &= rd(f, m->tris, (size_t)m->n_tris * 3 * sizeof(int32_t));
    r &= rd(f, m->key_deltas, (size_t)m->n_keys * nv * 3 * sizeof(float));
    r &= rd(f, m->key_values, (size_t)m->n_keys * sizeof(float));
    r &= rd(f, m->key_names, (size_t)m->n_keys * 64);
    r &= rd(f, m->mesh_mw, 16 * sizeof(float));
    r &= rd(f, m->bone_mats, (size_t)m->n_bones * 16 * sizeof(float));
    r &= rd(f, m->skin_idx, nv * m->skin_k * sizeof(uint16_t));
    r &= rd(f, m->skin_w, nv * m->skin_k * sizeof(float));
    r &= rd(f, m->keep, nv);
    r &= rd(f, m->ref_actual, (size_t)m->n_kept * 3 * sizeof(float));
    r &= rd(f, m->ref_dose, (size_t)m->n_kept * 3 * sizeof(float));
    r &= rd(f, m->ref_px, (size_t)m->n_kept * 2 * sizeof(float));
    r &= rd(f, m->bone_parent, (size_t)m->n_bones * sizeof(int32_t));
    r &= rd(f, m->bone_rest_head, (size_t)m->n_bones * 3 * sizeof(float));
    r &= rd(f, m->joint_rest, MOTOR_T3_NJOINTS * 3 * sizeof(float));
    r &= rd(f, m->joint_bone, MOTOR_T3_NJOINTS * sizeof(uint16_t));
    r &= rd(f, m->c_target, MOTOR_T3_NCONSTR * sizeof(uint16_t));
    r &= rd(f, m->c_parent, MOTOR_T3_NCONSTR * sizeof(int16_t));
    r &= rd(f, m->c_bone, MOTOR_T3_NCONSTR * sizeof(uint16_t));
    fclose(f);
    if (!r) { motor_t3_free(m); return 0; }
    /* Tabla de descendientes precalculada una vez: en cada giro de hueso se
     * recorre una fila contigua en vez de subir la cadena de padres. */
    for (uint32_t anc = 0; anc < m->n_bones; ++anc) {
        for (uint32_t b = 0; b < m->n_bones; ++b) {
            int cur = (int)b;
            while (cur >= 0 && (uint32_t)cur < m->n_bones) {
                if ((uint32_t)cur == anc) {
                    m->desc_mask[(size_t)anc * m->n_bones + b] = 1;
                    break;
                }
                cur = m->bone_parent[cur];
            }
        }
    }
    for (size_t v = 0; v < nv; ++v) m->body_index[v] = -1;
    /* Compactar el cuerpo visible una vez al cargar: la evaluación caliente
       trabaja solo sobre n_kept vértices y en orden secuencial. */
    m->n_body = m->n_kept;
    if (m->n_kept > 0) {
        size_t nb = m->n_kept, nk = m->n_keys, sk = m->skin_k;
        m->body_rest = (float *)malloc(nb * 3 * sizeof(float));
        m->body_key_deltas = (float *)malloc(nk * nb * 3 * sizeof(float));
        m->body_skin_idx = sk ? (uint16_t *)malloc(nb * sk * sizeof(uint16_t)) : NULL;
        m->body_skin_w = sk ? (float *)malloc(nb * sk * sizeof(float)) : NULL;
        if (!m->body_rest || !m->body_key_deltas ||
            (sk && (!m->body_skin_idx || !m->body_skin_w))) {
            motor_t3_free(m);
            return 0;
        }
        size_t k = 0;
        for (size_t v = 0; v < nv; ++v) {
            if (!m->keep[v]) continue;
            if (k >= nb) break;
            m->body_index[v] = (int32_t)k;
            memcpy(m->body_rest + k * 3, m->rest + v * 3, 3 * sizeof(float));
            for (size_t key = 0; key < nk; ++key)
                memcpy(m->body_key_deltas + (key * nb + k) * 3,
                       m->key_deltas + (key * nv + v) * 3, 3 * sizeof(float));
            if (sk) {
                memcpy(m->body_skin_idx + k * sk, m->skin_idx + v * sk, sk * sizeof(uint16_t));
                memcpy(m->body_skin_w + k * sk, m->skin_w + v * sk, sk * sizeof(float));
            }
            ++k;
        }
        if (k != nb) { motor_t3_free(m); return 0; }
    }
    return 1;
}

/* Núcleo de evaluación. Se usa con la malla completa o con el cuerpo compacto. */
static int eval_stream(const MotorT3 * restrict m, const float * restrict rest,
                       const float * restrict key_deltas, const uint16_t * restrict skin_idx,
                       const float * restrict skin_w, const float * restrict bone_mats, size_t n,
                       const float * restrict values, float * restrict out) {
    if (!m || !out || !rest || !key_deltas || !bone_mats || !m->mesh_mw ||
        (m->skin_k && (!skin_idx || !skin_w))) return 0;
    const float * restrict vals = values ? values : m->key_values;
    const size_t n_keys = m->n_keys;
    const size_t n3 = n * 3;
    const uint32_t skin_k = m->skin_k;
    const uint32_t n_bones = m->n_bones;

    /* 1. Copiar Basis. 2. Shape keys con k fuera y v dentro: lectura secuencial. */
    memcpy(out, rest, n3 * sizeof(float));
    for (size_t k = 1; k < n_keys; ++k) {
        const float w = vals[k];
        if (w == 0.0f) continue;
        const float * restrict deltas = key_deltas + k * n3;
        for (size_t i = 0; i < n3; ++i) out[i] += w * deltas[i];
    }

    /* 2b. Residual opcional de silueta, ya en espacio de reposo. Para la
     * evaluación compacta (n==n_kept) se suma directamente; para la malla
     * completa se traduce cada vértice por body_index. Así el sesgo/evaluación
     * caliente y la verificación completa ven la misma deformación. */
    if (m->vert_offsets) {
        if (n == (size_t)m->n_kept) {
            for (size_t i = 0; i < n3; ++i) out[i] += m->vert_offsets[i];
        } else if (m->n_kept && m->body_index) {
            for (size_t v = 0; v < n; ++v) {
                int32_t k = m->body_index[v];
                if (k < 0 || (uint32_t)k >= m->n_kept) continue;
                out[v * 3 + 0] += m->vert_offsets[(size_t)k * 3 + 0];
                out[v * 3 + 1] += m->vert_offsets[(size_t)k * 3 + 1];
                out[v * 3 + 2] += m->vert_offsets[(size_t)k * 3 + 2];
            }
        }
    }

    const float * restrict mw = m->mesh_mw;
    const float mw0 = mw[0], mw1 = mw[1], mw2 = mw[2], mw3 = mw[3];
    const float mw4 = mw[4], mw5 = mw[5], mw6 = mw[6], mw7 = mw[7];
    const float mw8 = mw[8], mw9 = mw[9], mw10 = mw[10], mw11 = mw[11];

    /* 3. Matriz de malla + skinning lineal. Los pesos exportados con flags&1
       ya vienen normalizados; no se vuelve a dividir por su suma. */
    for (size_t v = 0; v < n; ++v) {
        const size_t v3 = v * 3;
        const float x = out[v3 + 0], y = out[v3 + 1], z = out[v3 + 2];
        const float px = mw0 * x + mw1 * y + mw2 * z + mw3;
        const float py = mw4 * x + mw5 * y + mw6 * z + mw7;
        const float pz = mw8 * x + mw9 * y + mw10 * z + mw11;
        float ax = 0.0f, ay = 0.0f, az = 0.0f;
        int any = 0;
        const size_t base_o = v * skin_k;
        for (uint32_t j = 0; j < skin_k; ++j) {
            const size_t o = base_o + j;
            const float w = skin_w[o];
            const uint16_t bi = skin_idx[o];
            if (w <= 0.0f || (uint32_t)bi >= n_bones) continue;
            any = 1;
            const float * restrict B = bone_mats + (size_t)bi * 16;
            const float qx = B[0] * px + B[1] * py + B[2] * pz + B[3];
            const float qy = B[4] * px + B[5] * py + B[6] * pz + B[7];
            const float qz = B[8] * px + B[9] * py + B[10] * pz + B[11];
            ax += w * qx;
            ay += w * qy;
            az += w * qz;
        }
        if (any) {
            out[v3 + 0] = ax;
            out[v3 + 1] = ay;
            out[v3 + 2] = az;
        } else {
            out[v3 + 0] = px;
            out[v3 + 1] = py;
            out[v3 + 2] = pz;
        }
    }
    return 1;
}

int motor_t3_eval(const MotorT3 * restrict m, const float * restrict values,
                  float * restrict out) {
    if (!m) return 0;
    return eval_stream(m, m->rest, m->key_deltas, m->skin_idx, m->skin_w, m->bone_mats,
                       m->n_verts, values, out);
}

int motor_t3_eval_kept(const MotorT3 * restrict m, const float * restrict values,
                       float * restrict out) {
    if (!m || !m->body_rest || !m->body_key_deltas) return 0;
    return eval_stream(m, m->body_rest, m->body_key_deltas, m->body_skin_idx,
                       m->body_skin_w, m->bone_mats, m->n_kept, values, out);
}

static void pose_update_joints(const MotorT3 *m, MotorT3Pose *p) {
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        int b = m->joint_bone[j];
        const float *M = p->bone_mats + (size_t)b * 16;
        const float *r = m->joint_rest + j * 3;
        p->joints[j][0] = M[0] * r[0] + M[1] * r[1] + M[2] * r[2] + M[3];
        p->joints[j][1] = M[4] * r[0] + M[5] * r[1] + M[6] * r[2] + M[7];
        p->joints[j][2] = M[8] * r[0] + M[9] * r[1] + M[10] * r[2] + M[11];
    }
}

/* Rotación en el plano de la cámara (eje Y de mundo) alrededor de la cabeza del
 * hueso, aplicada a ese hueso y a todos sus descendientes en espacio de mundo. */
/* PENDIENTE: rotación solo alrededor del eje Y de mundo (giro en el plano de
 * cámara). Para pose 3D real hace falta un eje arbitrario/cuaternión y resolver
 * azimut/elevación; ahora el orden de las restricciones es fijo. */
static void pose_rotate_bone_y(const MotorT3 *m, MotorT3Pose *p, int bone,
                               const float center[3], float angle) {
    float cs = cosf(angle), sn = sinf(angle);
    float A[16];
    A[0] = cs; A[1] = 0.0f; A[2] = sn; A[3] = center[0] - (cs * center[0] + sn * center[2]);
    A[4] = 0.0f; A[5] = 1.0f; A[6] = 0.0f; A[7] = 0.0f;
    A[8] = -sn; A[9] = 0.0f; A[10] = cs; A[11] = center[2] - (-sn * center[0] + cs * center[2]);
    A[12] = 0.0f; A[13] = 0.0f; A[14] = 0.0f; A[15] = 1.0f;
    const uint8_t *row = m->desc_mask + (size_t)bone * m->n_bones;
    for (uint32_t d = 0; d < m->n_bones; ++d) {
        if (!row[d]) continue;
        float *M = p->bone_mats + (size_t)d * 16;
        float o[16];
        for (int r = 0; r < 4; ++r)
            for (int c = 0; c < 4; ++c) {
                float s = 0.0f;
                for (int k = 0; k < 4; ++k) s += A[r * 4 + k] * M[k * 4 + c];
                o[r * 4 + c] = s;
            }
        memcpy(M, o, sizeof(o));
    }
}

/* Similitud 2D compleja: p ≈ c·m + t (m = X - iZ en metros, p en píxeles). */
static void fit_similarity_2d(const double *mx, const double *my, const double *ox,
                              const double *oy, int n, double c[2], double t[2]) {
    double mmx = 0.0, mmy = 0.0, oox = 0.0, ooy = 0.0;
    for (int i = 0; i < n; ++i) {
        mmx += mx[i]; mmy += my[i]; oox += ox[i]; ooy += oy[i];
    }
    mmx /= (double)n; mmy /= (double)n; oox /= (double)n; ooy /= (double)n;
    double nr = 0.0, ni = 0.0, den = 0.0;
    for (int i = 0; i < n; ++i) {
        double ax = mx[i] - mmx, ay = my[i] - mmy;
        double bx = ox[i] - oox, by = oy[i] - ooy;
        nr += bx * ax + by * ay;
        ni += by * ax - bx * ay;
        den += ax * ax + ay * ay;
    }
    double cr = den > 1e-18 ? nr / den : 1.0;
    double ci = den > 1e-18 ? ni / den : 0.0;
    c[0] = cr; c[1] = ci;
    t[0] = oox - (cr * mmx - ci * mmy);
    t[1] = ooy - (ci * mmx + cr * mmy);
}

static void pose_sim_project(const MotorT3Pose *p, float x, float y, float z,
                             float *px, float *py) {
    if (p->cam_3d) {
        double cx = p->cam_right[0] * x + p->cam_right[1] * y + p->cam_right[2] * z;
        double cy = p->cam_up[0] * x + p->cam_up[1] * y + p->cam_up[2] * z;
        if (px) *px = (float)(p->cam_scale * cx + p->cam_tx);
        if (py) *py = (float)(-p->cam_scale * cy + p->cam_ty);
        return;
    }
    double mx = (double)x, my = -(double)z;
    if (px) *px = (float)(p->cam_c[0] * mx - p->cam_c[1] * my + p->cam_t[0]);
    if (py) *py = (float)(p->cam_c[1] * mx + p->cam_c[0] * my + p->cam_t[1]);
}

/* Calidad provisional del ajuste: confianza por articulación relativa al torso
 * y rechazo por torso/RMS/profundidad. Los umbrales no están calibrados contra
 * verdad de pose; separar un caso malo no demuestra que el gate sea válido. */
static void pose_evaluate_quality(MotorT3Pose *p, const float *obs_px, int is_3d) {
    if (!p || !obs_px) return;
    float torso_h = hypotf(obs_px[2 * 2] - 0.5f * (obs_px[9 * 2] + obs_px[10 * 2]),
                           obs_px[2 * 2 + 1] - 0.5f * (obs_px[9 * 2 + 1] + obs_px[10 * 2 + 1]));
    float ref_len = torso_h > MOTOR_T3_MIN_TORSO_PX ? torso_h : MOTOR_T3_MIN_TORSO_PX;
    float conf_sum = 0.0f;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px, py;
        pose_sim_project(p, p->joints[j][0], p->joints[j][1], p->joints[j][2], &px, &py);
        float e = hypotf(px - obs_px[j * 2 + 0], py - obs_px[j * 2 + 1]);
        p->reproj_px[j] = e;
        /* Confianza suavizada: 12 % del torso equivale a 0.5 de confianza. */
        float norm_err = e / (0.12f * ref_len);
        float c = 1.0f / (1.0f + norm_err * norm_err);
        p->joint_conf[j] = c;
        conf_sum += c;
    }
    float q = conf_sum / (float)MOTOR_T3_NJOINTS;
    p->reject_reason[0] = '\0';
    int rejected = 0;
    if (torso_h < MOTOR_T3_MIN_TORSO_PX) {
        q *= 0.25f;
        snprintf(p->reject_reason, sizeof(p->reject_reason),
                 "torso demasiado pequeño (%.1f px)", (double)torso_h);
        rejected = 1;
    } else if (!is_3d && p->rms_px > MOTOR_T3_MAX_RMS_2D_PX) {
        q *= 0.4f;
        snprintf(p->reject_reason, sizeof(p->reject_reason),
                 "RMS 2D alto (%.1f px): posible giro fuera de plano o punto mal puesto",
                 (double)p->rms_px);
        rejected = 1;
    } else if (is_3d && p->depth_ambiguity > MOTOR_T3_MAX_DEPTH_TILT) {
        q *= 0.45f;
        snprintf(p->reject_reason, sizeof(p->reject_reason),
                 "ambigüedad de profundidad alta (%.2f rad)", (double)p->depth_ambiguity);
        rejected = 1;
    } else if (is_3d && p->rms_px > MOTOR_T3_MAX_RMS_3D_PX) {
        q *= 0.5f;
        snprintf(p->reject_reason, sizeof(p->reject_reason),
                 "RMS 3D residual alto (%.1f px)", (double)p->rms_px);
        rejected = 1;
    }
    if (q > 1.0f) q = 1.0f;
    if (q < 0.0f) q = 0.0f;
    p->quality = q;
    p->ok = rejected ? 0 : 1;
}

int motor_t3_pose_refresh_quality(const MotorT3 *m, MotorT3Pose *p,
                                  const float *obs_px) {
    if (!m || !p || !p->bone_mats || !obs_px) return 0;
    pose_update_joints(m, p);
    double sum = 0.0;
    float mx = 0.0f;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px, py;
        pose_sim_project(p, p->joints[j][0], p->joints[j][1], p->joints[j][2],
                         &px, &py);
        float ex = px - obs_px[j * 2], ey = py - obs_px[j * 2 + 1];
        float e = sqrtf(ex * ex + ey * ey);
        p->reproj_px[j] = e;
        sum += (double)e * e;
        if (e > mx) mx = e;
    }
    p->rms_px = (float)sqrt(sum / MOTOR_T3_NJOINTS);
    p->max_px = mx;
    double oop = 0.0;
    if (p->cam_3d) {
        oop = hypot(p->cam_rot[0], p->cam_rot[2]);
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
            double r_xz = hypot(p->pose_rot[c][0], p->pose_rot[c][2]);
            if (r_xz > oop) oop = r_xz;
        }
    }
    p->depth_ambiguity = (float)oop;
    pose_evaluate_quality(p, obs_px, p->cam_3d);
    return 1;
}

int motor_t3_pose_init(const MotorT3 *m, MotorT3Pose *p) {
    if (!m || !p || !m->bone_mats || !m->bone_parent || !m->joint_rest || !m->joint_bone) return 0;
    memset(p, 0, sizeof(*p));
    p->bone_mats = (float *)malloc((size_t)m->n_bones * 16 * sizeof(float));
    if (!p->bone_mats) return 0;
    memcpy(p->bone_mats, m->bone_mats, (size_t)m->n_bones * 16 * sizeof(float));
    p->cam_c[0] = 1.0; p->cam_c[1] = 0.0; p->cam_t[0] = 0.0; p->cam_t[1] = 0.0;
    pose_update_joints(m, p);
    /* La pose de reposo no está ajustada a observaciones: no es un ajuste
     * aceptado. Los casos sintéticos que usan una cámara conocida deben marcar
     * su verdad Known explícitamente (ok=1, quality=1). */
    p->ok = 0;
    p->quality = 0.0f;
    snprintf(p->reject_reason, sizeof(p->reject_reason), "pose_sin_ajustar");
    return 1;
}

void motor_t3_pose_free(MotorT3Pose *p) {
    if (!p) return;
    free(p->bone_mats);
    memset(p, 0, sizeof(*p));
}

int motor_t3_eval_kept_pose(const MotorT3 *m, const MotorT3Pose *p,
                            const float *values, float *out_kept) {
    if (!m || !p || !p->bone_mats || !m->body_rest) return 0;
    return eval_stream(m, m->body_rest, m->body_key_deltas, m->body_skin_idx,
                       m->body_skin_w, p->bone_mats, m->n_kept, values, out_kept);
}

int motor_t3_eval_kept_subset_pose(const MotorT3 *m, const MotorT3Pose *p,
                                   const float *values, const int32_t *indices,
                                   int n_indices, float *out_xyz) {
    if (!m || !p || !p->bone_mats || !m->body_rest || !m->body_key_deltas ||
        !m->mesh_mw || !indices || !out_xyz || n_indices < 0) return 0;
    if (m->skin_k && (!m->body_skin_idx || !m->body_skin_w)) return 0;
    const float *vals = values ? values : m->key_values;
    const size_t nk = (size_t)m->n_kept;
    const size_t nkeys = (size_t)m->n_keys;
    const uint32_t skin_k = m->skin_k, n_bones = m->n_bones;
    const float *mw = m->mesh_mw;
    for (int u = 0; u < n_indices; ++u) {
        int32_t vi = indices[u];
        if (vi < 0 || (size_t)vi >= nk) return 0;
        size_t v3 = (size_t)vi * 3;
        float x = m->body_rest[v3 + 0];
        float y = m->body_rest[v3 + 1];
        float z = m->body_rest[v3 + 2];
        for (size_t k = 1; k < nkeys; ++k) {
            float w = vals[k];
            if (w == 0.0f) continue;
            const float *d = m->body_key_deltas + k * nk * 3 + v3;
            x += w * d[0]; y += w * d[1]; z += w * d[2];
        }
        if (m->vert_offsets) {
            x += m->vert_offsets[v3 + 0];
            y += m->vert_offsets[v3 + 1];
            z += m->vert_offsets[v3 + 2];
        }
        float px = mw[0] * x + mw[1] * y + mw[2] * z + mw[3];
        float py = mw[4] * x + mw[5] * y + mw[6] * z + mw[7];
        float pz = mw[8] * x + mw[9] * y + mw[10] * z + mw[11];
        float ax = 0.0f, ay = 0.0f, az = 0.0f;
        int any = 0;
        size_t base_o = (size_t)vi * skin_k;
        for (uint32_t j = 0; j < skin_k; ++j) {
            float w = m->body_skin_w[base_o + j];
            uint16_t bi = m->body_skin_idx[base_o + j];
            if (w <= 0.0f || (uint32_t)bi >= n_bones) continue;
            any = 1;
            const float *B = p->bone_mats + (size_t)bi * 16;
            float qx = B[0] * px + B[1] * py + B[2] * pz + B[3];
            float qy = B[4] * px + B[5] * py + B[6] * pz + B[7];
            float qz = B[8] * px + B[9] * py + B[10] * pz + B[11];
            ax += w * qx; ay += w * qy; az += w * qz;
        }
        if (any) { out_xyz[(size_t)u * 3 + 0] = ax; out_xyz[(size_t)u * 3 + 1] = ay; out_xyz[(size_t)u * 3 + 2] = az; }
        else { out_xyz[(size_t)u * 3 + 0] = px; out_xyz[(size_t)u * 3 + 1] = py; out_xyz[(size_t)u * 3 + 2] = pz; }
    }
    return 1;
}

void motor_t3_pose_project(const MotorT3Pose *p, float x, float y, float z,
                           float *px, float *py) {
    if (!p) return;
    pose_sim_project(p, x, y, z, px, py);
}

/* Ajusta la cámara con cuello/hombros/caderas y después gira cada hueso en Y
 * para apuntar su articulación hija a la observada.
 * PENDIENTE: devolver confianza/calidad por articulación y rechazar ajustes
 * cuya RMS indique pose fuera del caso frontal; hoy el RMS alto no distingue
 * entre mala pose, puntos manuales mal puestos y oclusión. */
int motor_t3_pose_fit(const MotorT3 *m, MotorT3Pose *p, const float *obs_px) {
    if (!m || !p || !obs_px || !m->bone_mats || !m->bone_parent || !m->joint_rest ||
        !m->joint_bone || !m->bone_rest_head || !p->bone_mats) return 0;
    p->cam_3d = 0;
    p->depth_ambiguity = 0.0f;
    memset(p->cam_rot, 0, sizeof(p->cam_rot));
    memset(p->pose_rot, 0, sizeof(p->pose_rot));
    memcpy(p->bone_mats, m->bone_mats, (size_t)m->n_bones * 16 * sizeof(float));
    pose_update_joints(m, p);
    /* Cámara: similitud 2D (escala, giro en el plano, traslación) con el torso. */
    const int idx[5] = {2, 3, 4, 9, 10};
    double mx[5], my[5], ox[5], oy[5];
    for (int i = 0; i < 5; ++i) {
        int j = idx[i];
        mx[i] = (double)p->joints[j][0];
        my[i] = -(double)p->joints[j][2];
        ox[i] = (double)obs_px[j * 2 + 0];
        oy[i] = (double)obs_px[j * 2 + 1];
    }
    fit_similarity_2d(mx, my, ox, oy, 5, p->cam_c, p->cam_t);
    /* Pose: cada hueso apunta su articulación hija hacia la observada, con giro
       en el plano de la cámara. El orden respeta las cadenas (padre antes que hijo). */
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        int t = m->c_target[c], b = m->c_bone[c];
        (void)m->c_parent[c];
        if (t < 0 || t >= MOTOR_T3_NJOINTS || b < 0 || (uint32_t)b >= m->n_bones) continue;
        const float *M = p->bone_mats + (size_t)b * 16;
        const float *rh = m->bone_rest_head + (size_t)b * 3;
        float hx = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
        float hy = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
        float hz = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
        float hpx, hpy, tpx, tpy;
        pose_sim_project(p, hx, hy, hz, &hpx, &hpy);
        pose_sim_project(p, p->joints[t][0], p->joints[t][1], p->joints[t][2], &tpx, &tpy);
        float d0x = tpx - hpx, d0y = tpy - hpy;
        float d1x = obs_px[t * 2 + 0] - hpx, d1y = obs_px[t * 2 + 1] - hpy;
        float ang = atan2f(d0x * d1y - d0y * d1x, d0x * d1x + d0y * d1y);
        p->angles[c] = ang;
        float ctr[3];
        ctr[0] = hx; ctr[1] = hy; ctr[2] = hz;
        pose_rotate_bone_y(m, p, b, ctr, ang);
        pose_update_joints(m, p);
    }
    double sum = 0.0; float mxerr = 0.0f;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px, py;
        pose_sim_project(p, p->joints[j][0], p->joints[j][1], p->joints[j][2], &px, &py);
        float ex = px - obs_px[j * 2 + 0], ey = py - obs_px[j * 2 + 1];
        float e = sqrtf(ex * ex + ey * ey);
        p->reproj_px[j] = e;
        sum += (double)e * (double)e;
        if (e > mxerr) mxerr = e;
    }
    p->rms_px = (float)sqrt(sum / MOTOR_T3_NJOINTS);
    p->max_px = mxerr;
    pose_evaluate_quality(p, obs_px, 0);
    return 1;
}

/* --- Pose/camara 3D ortografica (refinamiento local del ajuste 2D) ----------
 * PENDIENTE: no hay perspectiva, distorsion, confianza por punto, datos de
 * profundidad ni validacion en foto/video real. La ambiguedad de una sola
 * vista se regulariza hacia el ajuste 2D; no se afirma recuperar la pose 3D
 * verdadera. */
#define POSE3_NPARAM (6 + 3 * MOTOR_T3_NCONSTR)

static void pose_rotvec3(const double r[3], double R[3][3]) {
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

static void pose_rotate_bone_R(const MotorT3 *m, MotorT3Pose *p, int bone,
                               const float center[3], const double R[3][3]) {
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

static double pose3_prior_w(int i) {
    /* Regularización anisotrópica: penaliza más los giros fuera del plano
     * (cámara X/Z y huesos X/Z) para no colapsar la silueta monocular. Los
     * pesos son provisionales y se probaron en copia temporal; no constituyen
     * una validación de pose 3D real. */
    if (i == 0 || i == 2) return 4.5;  /* pitch/roll de cámara (fuera de plano) */
    if (i == 1) return 1.5;            /* yaw de cámara (en plano) */
    if (i == 3) return 4.0;            /* log escala */
    if (i == 4 || i == 5) return 0.05; /* traslación px */
    int cidx = (i - 6) / 3;
    int axis = (i - 6) % 3;
    if (axis == 1) return 1.0;         /* Y (plano) libre; X/Z (profundidad) regularizados */
    /* Tibias (restricciones 5 y 7, lowerleg01.R/L): en vista frontal una
     * flexión de rodilla hacia la cámara es una ambigüedad de escorzo clásica.
     * Un prior más fuerte evita la flexión fantasma de ~87° y permite que el
     * solver ajuste escala/cadera antes que doblar la tibia. Peso 10.0 probado
     * en copia temporal: la rodilla pasa de 1.53 a ~0.06 rad y pose.ok=1. */
    if (cidx == 5 || cidx == 7) return 10.0;
    /* Mandíbula (restricción 9, target 1): tras reparar su pivote real en el
     * rig T3, la mandíbula ya no puede usarse como una palanca larga para
     * absorber la profundidad de la cabeza. Sin esta regularización el ajuste
     * 3D baja el RMS de 13,19 a 8,15 px, pero gira jaw X/Z -1,283 rad y el
     * gate vigente de 0,75 rad rechaza la pose. Prior X/Z 30,0 mantiene el
     * giro en el plano y deja la foto en depth 0,689 rad; el umbral no cambia.
     * Barrido en build (5..80) y banco sintético de 48 casos: holdout limpio
     * IoU 0,9206 -> 0,9242, jerr 33,74 -> 34,10 mm, ambos PASS. */
    if (cidx == 9) return 30.0;
    return 3.2;
}

static int pose3_eval(const MotorT3 *m, const float *base_bone,
                      const double base_r[3], const double base_u[3],
                      const double base_f[3], double base_scale,
                      double base_tx, double base_ty, const double *x,
                      const float *obs_px, float *work_bone, double *res) {
    const int N = POSE3_NPARAM;
    (void)base_f;
    memcpy(work_bone, base_bone, (size_t)m->n_bones * 16 * sizeof(float));
    MotorT3Pose w;
    memset(&w, 0, sizeof(w));
    w.bone_mats = work_bone;
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        int b = m->c_bone[c];
        if (b < 0 || (uint32_t)b >= m->n_bones) continue;
        const float *M = w.bone_mats + (size_t)b * 16;
        const float *rh = m->bone_rest_head + (size_t)b * 3;
        float ctr[3];
        ctr[0] = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
        ctr[1] = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
        ctr[2] = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
        double rr[3] = { x[6 + 3 * c], x[7 + 3 * c], x[8 + 3 * c] };
        double R[3][3];
        pose_rotvec3(rr, R);
        pose_rotate_bone_R(m, &w, b, ctr, R);
    }
    pose_update_joints(m, &w);
    double Rc[3][3];
    double cr[3] = { x[0], x[1], x[2] };
    pose_rotvec3(cr, Rc);
    double right[3], up[3];
    for (int k = 0; k < 3; ++k) {
        right[k] = Rc[k][0] * base_r[0] + Rc[k][1] * base_r[1] + Rc[k][2] * base_r[2];
        up[k] = Rc[k][0] * base_u[0] + Rc[k][1] * base_u[1] + Rc[k][2] * base_u[2];
    }
    double scale = base_scale * exp(x[3]);
    double tx = base_tx + x[4], ty = base_ty + x[5];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        double px = right[0] * w.joints[j][0] + right[1] * w.joints[j][1] + right[2] * w.joints[j][2];
        double py = up[0] * w.joints[j][0] + up[1] * w.joints[j][1] + up[2] * w.joints[j][2];
        res[j * 2 + 0] = scale * px + tx - obs_px[j * 2 + 0];
        res[j * 2 + 1] = -scale * py + ty - obs_px[j * 2 + 1];
    }
    for (int i = 0; i < N; ++i) res[30 + i] = pose3_prior_w(i) * x[i];
    return 1;
}

/* Eliminación gaussiana con pivote parcial para H·δ = b. */
static int pose3_solve(double *A, double *b, int n, double *x) {
    for (int k = 0; k < n; ++k) {
        int piv = k;
        double best = fabs(A[k * n + k]);
        for (int i = k + 1; i < n; ++i) {
            double v = fabs(A[i * n + k]);
            if (v > best) { best = v; piv = i; }
        }
        if (best < 1e-18) return 0;
        if (piv != k) {
            for (int j = k; j < n; ++j) {
                double t = A[k * n + j]; A[k * n + j] = A[piv * n + j]; A[piv * n + j] = t;
            }
            double t = b[k]; b[k] = b[piv]; b[piv] = t;
        }
        double d = A[k * n + k];
        for (int i = k + 1; i < n; ++i) {
            double f = A[i * n + k] / d;
            if (f == 0.0) continue;
            for (int j = k; j < n; ++j) A[i * n + j] -= f * A[k * n + j];
            b[i] -= f * b[k];
        }
    }
    for (int i = n - 1; i >= 0; --i) {
        double s = b[i];
        for (int j = i + 1; j < n; ++j) s -= A[i * n + j] * x[j];
        x[i] = s / A[i * n + i];
    }
    return 1;
}

/* Prepara p->bone_mats desde reposo aplicando las rotaciones totales
 * p->pose_rot (semilla) y ajusta la cámara 2D base con el torso. No modifica
 * pose_rot. Devuelve el RMS 2D inicial en p->rms_px, que es la base contra la
 * que se mide la mejora del refinamiento 3D. */
static int pose_prepare_from_seed(const MotorT3 *m, MotorT3Pose *p, const float *obs_px) {
    if (!m || !p || !obs_px || !m->bone_mats || !m->bone_parent || !m->joint_rest ||
        !m->joint_bone || !m->bone_rest_head || !p->bone_mats) return 0;
    p->cam_3d = 0;
    p->depth_ambiguity = 0.0f;
    memset(p->cam_rot, 0, sizeof(p->cam_rot));
    memset(p->angles, 0, sizeof(p->angles));
    memcpy(p->bone_mats, m->bone_mats, (size_t)m->n_bones * 16 * sizeof(float));
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        int b = m->c_bone[c];
        if (b < 0 || (uint32_t)b >= m->n_bones) continue;
        double rr[3] = { p->pose_rot[c][0], p->pose_rot[c][1], p->pose_rot[c][2] };
        if (fabs(rr[0]) + fabs(rr[1]) + fabs(rr[2]) < 1e-12) continue;
        const float *M = p->bone_mats + (size_t)b * 16;
        const float *rh = m->bone_rest_head + (size_t)b * 3;
        float ctr[3];
        ctr[0] = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
        ctr[1] = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
        ctr[2] = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
        double R[3][3];
        pose_rotvec3(rr, R);
        pose_rotate_bone_R(m, p, b, ctr, R);
    }
    pose_update_joints(m, p);
    const int idx[5] = { 2, 3, 4, 9, 10 };
    double mx[5], my[5], ox[5], oy[5];
    for (int i = 0; i < 5; ++i) {
        int j = idx[i];
        mx[i] = (double)p->joints[j][0];
        my[i] = -(double)p->joints[j][2];
        ox[i] = (double)obs_px[j * 2 + 0];
        oy[i] = (double)obs_px[j * 2 + 1];
    }
    fit_similarity_2d(mx, my, ox, oy, 5, p->cam_c, p->cam_t);
    double sum = 0.0;
    float mxerr = 0.0f;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px, py;
        pose_sim_project(p, p->joints[j][0], p->joints[j][1], p->joints[j][2], &px, &py);
        float ex = px - obs_px[j * 2 + 0], ey = py - obs_px[j * 2 + 1];
        float e = sqrtf(ex * ex + ey * ey);
        p->reproj_px[j] = e;
        sum += (double)e * (double)e;
        if (e > mxerr) mxerr = e;
    }
    p->rms_px = (float)sqrt(sum / MOTOR_T3_NJOINTS);
    p->max_px = mxerr;
    pose_evaluate_quality(p, obs_px, 0);
    return 1;
}

static int pose3_fit_impl(const MotorT3 *m, MotorT3Pose *p, const float *obs_px, int use_seed) {
    if (use_seed) {
        if (!pose_prepare_from_seed(m, p, obs_px)) return 0;
    } else {
        if (!motor_t3_pose_fit(m, p, obs_px)) return 0;
    }
    if (!m || !p || !obs_px) return 0;
    const int N = POSE3_NPARAM, rows = 30 + N;
    double base_scale = hypot(p->cam_c[0], p->cam_c[1]);
    if (base_scale < 1e-9) return 1;
    double theta = atan2(p->cam_c[1], p->cam_c[0]);
    double base_r[3] = { cos(theta), 0.0, sin(theta) };
    double base_u[3] = { -sin(theta), 0.0, cos(theta) };
    double base_f[3] = { 0.0, 1.0, 0.0 };
    double base_tx = p->cam_t[0], base_ty = p->cam_t[1];
    float *base_bone = (float *)malloc((size_t)m->n_bones * 16 * sizeof(float));
    float *work_bone = (float *)malloc((size_t)m->n_bones * 16 * sizeof(float));
    double *x = (double *)calloc((size_t)N, sizeof(double));
    double *xt = (double *)malloc((size_t)N * sizeof(double));
    double *res = (double *)malloc((size_t)rows * sizeof(double));
    double *res2 = (double *)malloc((size_t)rows * sizeof(double));
    double *J = (double *)malloc((size_t)rows * (size_t)N * sizeof(double));
    double *H = (double *)malloc((size_t)N * (size_t)N * sizeof(double));
    double *A = (double *)malloc((size_t)N * (size_t)N * sizeof(double));
    double *g = (double *)malloc((size_t)N * sizeof(double));
    double *b = (double *)malloc((size_t)N * sizeof(double));
    double *delta = (double *)malloc((size_t)N * sizeof(double));
    int ok = 0;
    if (!base_bone || !work_bone || !x || !xt || !res || !res2 || !J || !H || !A ||
        !g || !b || !delta) goto done3;
    memcpy(base_bone, p->bone_mats, (size_t)m->n_bones * 16 * sizeof(float));
    double cost = 0.0;
    if (!pose3_eval(m, base_bone, base_r, base_u, base_f, base_scale, base_tx, base_ty,
                    x, obs_px, work_bone, res)) goto done3;
    for (int r = 0; r < rows; ++r) cost += res[r] * res[r];
    double mu = 1e-3;
    for (int iter = 0; iter < 8; ++iter) {
        for (int j = 0; j < N; ++j) {
            memcpy(xt, x, (size_t)N * sizeof(double));
            double eps = (j < 3 || j >= 6) ? 1e-3 : (j == 3 ? 1e-3 : 1e-2);
            xt[j] += eps;
            if (!pose3_eval(m, base_bone, base_r, base_u, base_f, base_scale, base_tx,
                            base_ty, xt, obs_px, work_bone, res2)) goto done3;
            for (int r = 0; r < 30; ++r)
                J[(size_t)r * N + j] = (res2[r] - res[r]) / eps;
            for (int r = 0; r < N; ++r)
                J[(size_t)(30 + r) * N + j] = (r == j) ? pose3_prior_w(r) : 0.0;
        }
        for (int i = 0; i < N; ++i) {
            double s = 0.0;
            for (int r = 0; r < rows; ++r) s += J[(size_t)r * N + i] * res[r];
            g[i] = s;
            for (int j = 0; j < N; ++j) {
                double h = 0.0;
                for (int r = 0; r < rows; ++r)
                    h += J[(size_t)r * N + i] * J[(size_t)r * N + j];
                H[(size_t)i * N + j] = h;
            }
        }
        int accepted = 0;
        for (int attempt = 0; attempt < 5 && !accepted; ++attempt) {
            for (int i = 0; i < N * N; ++i) A[i] = H[i];
            for (int i = 0; i < N; ++i) {
                A[(size_t)i * N + i] += mu * (H[(size_t)i * N + i] + 1.0);
                b[i] = -g[i];
            }
            if (!pose3_solve(A, b, N, delta)) { mu *= 10.0; continue; }
            memcpy(xt, x, (size_t)N * sizeof(double));
            for (int i = 0; i < N; ++i) {
                double v = x[i] + delta[i];
                if (i < 3 || i >= 6) { if (v > 1.5) v = 1.5; if (v < -1.5) v = -1.5; }
                else if (i == 3) { if (v > 0.5) v = 0.5; if (v < -0.5) v = -0.5; }
                else { if (v > 300.0) v = 300.0; if (v < -300.0) v = -300.0; }
                xt[i] = v;
            }
            if (!pose3_eval(m, base_bone, base_r, base_u, base_f, base_scale, base_tx,
                            base_ty, xt, obs_px, work_bone, res2)) goto done3;
            double c2 = 0.0;
            for (int r = 0; r < rows; ++r) c2 += res2[r] * res2[r];
            if (c2 < cost) {
                memcpy(x, xt, (size_t)N * sizeof(double));
                memcpy(res, res2, (size_t)rows * sizeof(double));
                cost = c2; mu *= 0.3; accepted = 1;
            } else {
                mu *= 10.0;
            }
        }
        if (!accepted) break;
    }
    double final_rms2 = 0.0;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        final_rms2 += res[2 * j] * res[2 * j] + res[2 * j + 1] * res[2 * j + 1];
    double final_rms = sqrt(final_rms2 / MOTOR_T3_NJOINTS);
    int commit = (final_rms < p->rms_px - 0.005);
    /* La semilla es una pose 3D completa, no un ajuste 2D: si el LM no la
     * mejora se conserva tal cual y se evalúa con los gates 3D. */
    if (use_seed && !commit) {
        memset(x, 0, (size_t)N * sizeof(double));
        commit = 1;
    }
    if (commit) {
        if (!pose3_eval(m, base_bone, base_r, base_u, base_f, base_scale, base_tx,
                        base_ty, x, obs_px, work_bone, res)) goto done3;
        memcpy(p->bone_mats, work_bone, (size_t)m->n_bones * 16 * sizeof(float));
        p->cam_3d = 1;
        double Rc[3][3];
        pose_rotvec3(x, Rc);
        for (int k = 0; k < 3; ++k) {
            p->cam_right[k] = Rc[k][0] * base_r[0] + Rc[k][1] * base_r[1] + Rc[k][2] * base_r[2];
            p->cam_up[k] = Rc[k][0] * base_u[0] + Rc[k][1] * base_u[1] + Rc[k][2] * base_u[2];
            p->cam_forward[k] = Rc[k][0] * base_f[0] + Rc[k][1] * base_f[1] + Rc[k][2] * base_f[2];
        }
        p->cam_scale = base_scale * exp(x[3]);
        p->cam_tx = base_tx + x[4];
        p->cam_ty = base_ty + x[5];
        memcpy(p->cam_rot, x, 3 * sizeof(double));
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
            if (use_seed) {
                for (int k = 0; k < 3; ++k)
                    p->pose_rot[c][k] += x[6 + 3 * c + k];
            } else {
                memcpy(p->pose_rot[c], x + 6 + 3 * c, 3 * sizeof(double));
            }
        }
        /* Recalcular las articulaciones con las rotaciones aceptadas y el error
         * real con la cámara 3D; no reutilizar solo el residual del LM. */
        pose_update_joints(m, p);
        double sum = 0.0; float mx = 0.0f;
        for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
            float px, py;
            pose_sim_project(p, p->joints[j][0], p->joints[j][1], p->joints[j][2], &px, &py);
            float ex = px - obs_px[j * 2], ey = py - obs_px[j * 2 + 1];
            float e = sqrtf(ex * ex + ey * ey);
            p->reproj_px[j] = e; sum += (double)e * e; if (e > mx) mx = e;
        }
        p->rms_px = (float)sqrt(sum / MOTOR_T3_NJOINTS);
        p->max_px = mx;
        /* Ambigüedad de profundidad: máximo giro fuera del plano (X/Z) entre
         * cámara y huesos, no suma acumulada. Así el umbral se interpreta por
         * elemento y no por el número de articulaciones. PENDIENTE: calibrar. */
        double oop = hypot(x[0], x[2]);
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
            double r_xz;
            if (use_seed)
                r_xz = hypot(p->pose_rot[c][0], p->pose_rot[c][2]);
            else
                r_xz = hypot(x[6 + 3 * c + 0], x[6 + 3 * c + 2]);
            if (r_xz > oop) oop = r_xz;
        }
        p->depth_ambiguity = (float)oop;
        pose_evaluate_quality(p, obs_px, 1);
    }
    ok = 1;

done3:
    free(base_bone); free(work_bone); free(x); free(xt); free(res); free(res2);
    free(J); free(H); free(A); free(g); free(b); free(delta);
    return ok;
}

int motor_t3_pose_fit_3d(const MotorT3 *m, MotorT3Pose *p, const float *obs_px) {
    return pose3_fit_impl(m, p, obs_px, 0);
}

int motor_t3_pose_fit_3d_from_seed(const MotorT3 *m, MotorT3Pose *p, const float *obs_px) {
    return pose3_fit_impl(m, p, obs_px, 1);
}

/* Evaluador del refinamiento: mismas rotaciones y cámara que pose3_eval, pero
 * con un bloque de correspondencias de contorno. Los residuos se normalizan
 * por grupo (media de articulaciones y media de contorno) para que el número
 * de pares no decida por sí solo el equilibrio del objetivo. */
static int pose3_eval_corr(const MotorT3 *m, const float *base_bone,
                           const double base_r[3], const double base_u[3],
                           double base_scale, double base_tx, double base_ty,
                           const double *x, const float *obs_px,
                           const MotorT3Correspondencia *corr, int n_corr,
                           const int32_t *corr_idx, float *corr_xyz,
                           double w_joint, double w_corr, float *work_bone,
                           double *res) {
    const int N = POSE3_NPARAM;
    memcpy(work_bone, base_bone, (size_t)m->n_bones * 16 * sizeof(float));
    MotorT3Pose w;
    memset(&w, 0, sizeof(w));
    w.bone_mats = work_bone;
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        int b = m->c_bone[c];
        if (b < 0 || (uint32_t)b >= m->n_bones) continue;
        const float *M = w.bone_mats + (size_t)b * 16;
        const float *rh = m->bone_rest_head + (size_t)b * 3;
        float ctr[3];
        ctr[0] = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
        ctr[1] = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
        ctr[2] = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
        double rr[3] = { x[6 + 3 * c], x[7 + 3 * c], x[8 + 3 * c] };
        double R[3][3];
        pose_rotvec3(rr, R);
        pose_rotate_bone_R(m, &w, b, ctr, R);
    }
    pose_update_joints(m, &w);

    double Rc[3][3];
    double cr[3] = { x[0], x[1], x[2] };
    pose_rotvec3(cr, Rc);
    double right[3], up[3];
    for (int k = 0; k < 3; ++k) {
        right[k] = Rc[k][0] * base_r[0] + Rc[k][1] * base_r[1] + Rc[k][2] * base_r[2];
        up[k] = Rc[k][0] * base_u[0] + Rc[k][1] * base_u[1] + Rc[k][2] * base_u[2];
    }
    double scale = base_scale * exp(x[3]);
    double tx = base_tx + x[4], ty = base_ty + x[5];
    double sj = w_joint > 0.0 ? sqrt(w_joint / (double)MOTOR_T3_NJOINTS) : 0.0;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        double px = right[0] * w.joints[j][0] + right[1] * w.joints[j][1] +
                    right[2] * w.joints[j][2];
        double py = up[0] * w.joints[j][0] + up[1] * w.joints[j][1] +
                    up[2] * w.joints[j][2];
        res[j * 2 + 0] = sj * (scale * px + tx - obs_px[j * 2 + 0]);
        res[j * 2 + 1] = sj * (-scale * py + ty - obs_px[j * 2 + 1]);
    }
    int off = 30;
    if (n_corr > 0) {
        if (!corr || !corr_idx || !corr_xyz ||
            !motor_t3_eval_kept_subset_pose(m, &w, NULL, corr_idx, n_corr, corr_xyz))
            return 0;
        double sc = w_corr > 0.0 ? sqrt(w_corr / (double)n_corr) : 0.0;
        for (int i = 0; i < n_corr; ++i) {
            const float *P = corr_xyz + (size_t)i * 3;
            double cx = right[0] * P[0] + right[1] * P[1] + right[2] * P[2];
            double cy = up[0] * P[0] + up[1] * P[1] + up[2] * P[2];
            double wi = sc * (double)corr[i].weight;
            res[off++] = wi * (scale * cx + tx - corr[i].ox);
            res[off++] = wi * (-scale * cy + ty - corr[i].oy);
        }
    }
    for (int i = 0; i < N; ++i) res[off + i] = pose3_prior_w(i) * x[i];
    return 1;
}

int motor_t3_pose_refina_3d(const MotorT3 *m, MotorT3Pose *p, const float *obs_px,
                            const MotorT3Correspondencia *corr, int n_corr,
                            float w_joint, float w_corr) {
    if (!m || !p || !p->bone_mats || !obs_px || n_corr < 1 || !corr ||
        w_joint < 0.0f || w_corr < 0.0f || !isfinite(w_joint) || !isfinite(w_corr))
        return 0;
    for (int i = 0; i < n_corr; ++i) {
        if (corr[i].t3_idx < 0 || (uint32_t)corr[i].t3_idx >= m->n_kept ||
            !isfinite(corr[i].ox) || !isfinite(corr[i].oy) ||
            !isfinite(corr[i].weight) || corr[i].weight < 0.0f) return 0;
    }

    MotorT3Pose base;
    memset(&base, 0, sizeof(base));
    if (!motor_t3_pose_init(m, &base)) return 0;
    if (!motor_t3_pose_fit(m, &base, obs_px)) {
        motor_t3_pose_free(&base);
        return 0;
    }
    const int N = POSE3_NPARAM;
    const int rows = 30 + 2 * n_corr + N;
    double base_scale = hypot(base.cam_c[0], base.cam_c[1]);
    if (base_scale < 1e-9) {
        motor_t3_pose_free(&base);
        return 0;
    }
    double theta = atan2(base.cam_c[1], base.cam_c[0]);
    double base_r[3] = { cos(theta), 0.0, sin(theta) };
    double base_u[3] = { -sin(theta), 0.0, cos(theta) };
    double base_f[3] = { 0.0, 1.0, 0.0 };
    double base_tx = base.cam_t[0], base_ty = base.cam_t[1];
    double x[POSE3_NPARAM] = {0};
    if (p->cam_3d) {
        if (!isfinite(p->cam_scale) || p->cam_scale <= 1e-9) {
            motor_t3_pose_free(&base);
            return 0;
        }
        for (int i = 0; i < 3; ++i) x[i] = p->cam_rot[i];
        x[3] = log(p->cam_scale / base_scale);
        x[4] = p->cam_tx - base_tx;
        x[5] = p->cam_ty - base_ty;
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c)
            for (int k = 0; k < 3; ++k) x[6 + 3 * c + k] = p->pose_rot[c][k];
    }

    float *work_bone = (float *)malloc((size_t)m->n_bones * 16 * sizeof(float));
    double *xt = (double *)malloc((size_t)N * sizeof(double));
    double *res = (double *)malloc((size_t)rows * sizeof(double));
    double *res2 = (double *)malloc((size_t)rows * sizeof(double));
    double *J = (double *)malloc((size_t)rows * (size_t)N * sizeof(double));
    double *H = (double *)malloc((size_t)N * (size_t)N * sizeof(double));
    double *A = (double *)malloc((size_t)N * (size_t)N * sizeof(double));
    double *g = (double *)malloc((size_t)N * sizeof(double));
    double *b = (double *)malloc((size_t)N * sizeof(double));
    double *delta = (double *)malloc((size_t)N * sizeof(double));
    int32_t *corr_idx = (int32_t *)malloc((size_t)n_corr * sizeof(int32_t));
    float *corr_xyz = (float *)malloc((size_t)n_corr * 3 * sizeof(float));
    int ok = 0;
    if (!work_bone || !xt || !res || !res2 || !J || !H || !A || !g || !b ||
        !delta || !corr_idx || !corr_xyz) goto done4;
    for (int i = 0; i < n_corr; ++i) corr_idx[i] = corr[i].t3_idx;
    if (!pose3_eval_corr(m, base.bone_mats, base_r, base_u, base_scale, base_tx,
                         base_ty, x, obs_px, corr, n_corr, corr_idx, corr_xyz,
                         (double)w_joint, (double)w_corr, work_bone, res))
        goto done4;
    double initial_cost = 0.0;
    for (int r = 0; r < rows; ++r) initial_cost += res[r] * res[r];
    double cost = initial_cost;
    double mu = 1e-3;
    for (int iter = 0; iter < 8; ++iter) {
        for (int j = 0; j < N; ++j) {
            memcpy(xt, x, (size_t)N * sizeof(double));
            double eps = (j < 3 || j >= 6) ? 1e-3 : (j == 3 ? 1e-3 : 1e-2);
            xt[j] += eps;
            if (!pose3_eval_corr(m, base.bone_mats, base_r, base_u, base_scale,
                                 base_tx, base_ty, xt, obs_px, corr, n_corr, corr_idx,
                                 corr_xyz, (double)w_joint, (double)w_corr, work_bone,
                                 res2))
                goto done4;
            for (int r = 0; r < rows; ++r)
                J[(size_t)r * N + j] = (res2[r] - res[r]) / eps;
        }
        for (int i = 0; i < N; ++i) {
            double s = 0.0;
            for (int r = 0; r < rows; ++r) s += J[(size_t)r * N + i] * res[r];
            g[i] = s;
            for (int j = 0; j < N; ++j) {
                double h = 0.0;
                for (int r = 0; r < rows; ++r)
                    h += J[(size_t)r * N + i] * J[(size_t)r * N + j];
                H[(size_t)i * N + j] = h;
            }
        }
        int accepted = 0;
        for (int attempt = 0; attempt < 5 && !accepted; ++attempt) {
            memcpy(A, H, (size_t)N * (size_t)N * sizeof(double));
            for (int i = 0; i < N; ++i) {
                A[(size_t)i * N + i] += mu * (H[(size_t)i * N + i] + 1.0);
                b[i] = -g[i];
            }
            if (!pose3_solve(A, b, N, delta)) { mu *= 10.0; continue; }
            memcpy(xt, x, (size_t)N * sizeof(double));
            for (int i = 0; i < N; ++i) {
                double v = x[i] + delta[i];
                if (i < 3 || i >= 6) { if (v > 1.5) v = 1.5; if (v < -1.5) v = -1.5; }
                else if (i == 3) { if (v > 0.5) v = 0.5; if (v < -0.5) v = -0.5; }
                else { if (v > 300.0) v = 300.0; if (v < -300.0) v = -300.0; }
                xt[i] = v;
            }
            if (!pose3_eval_corr(m, base.bone_mats, base_r, base_u, base_scale, base_tx,
                                 base_ty, xt, obs_px, corr, n_corr, corr_idx, corr_xyz,
                                 (double)w_joint, (double)w_corr, work_bone, res2))
                goto done4;
            double c2 = 0.0;
            for (int r = 0; r < rows; ++r) c2 += res2[r] * res2[r];
            if (c2 < cost) {
                memcpy(x, xt, (size_t)N * sizeof(double));
                memcpy(res, res2, (size_t)rows * sizeof(double));
                cost = c2; mu *= 0.3; accepted = 1;
            } else {
                mu *= 10.0;
            }
        }
        if (!accepted) break;
    }
    if (cost + 1e-9 < initial_cost) {
        if (!pose3_eval_corr(m, base.bone_mats, base_r, base_u, base_scale, base_tx,
                             base_ty, x, obs_px, corr, n_corr, corr_idx, corr_xyz,
                             (double)w_joint, (double)w_corr, work_bone, res))
            goto done4;
        memcpy(p->bone_mats, work_bone, (size_t)m->n_bones * 16 * sizeof(float));
        p->cam_3d = 1;
        double Rc[3][3];
        pose_rotvec3(x, Rc);
        for (int k = 0; k < 3; ++k) {
            p->cam_right[k] = Rc[k][0] * base_r[0] + Rc[k][1] * base_r[1] +
                              Rc[k][2] * base_r[2];
            p->cam_up[k] = Rc[k][0] * base_u[0] + Rc[k][1] * base_u[1] +
                           Rc[k][2] * base_u[2];
            p->cam_forward[k] = Rc[k][0] * base_f[0] + Rc[k][1] * base_f[1] +
                                Rc[k][2] * base_f[2];
        }
        p->cam_scale = base_scale * exp(x[3]);
        p->cam_tx = base_tx + x[4];
        p->cam_ty = base_ty + x[5];
        memcpy(p->cam_rot, x, 3 * sizeof(double));
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c)
            memcpy(p->pose_rot[c], x + 6 + 3 * c, 3 * sizeof(double));
        pose_update_joints(m, p);
        double sum = 0.0; float mx = 0.0f;
        for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
            float px, py;
            pose_sim_project(p, p->joints[j][0], p->joints[j][1], p->joints[j][2],
                             &px, &py);
            float ex = px - obs_px[j * 2], ey = py - obs_px[j * 2 + 1];
            float e = sqrtf(ex * ex + ey * ey);
            p->reproj_px[j] = e; sum += (double)e * e; if (e > mx) mx = e;
        }
        p->rms_px = (float)sqrt(sum / MOTOR_T3_NJOINTS);
        p->max_px = mx;
        double oop = hypot(x[0], x[2]);
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
            double r_xz = hypot(x[6 + 3 * c + 0], x[6 + 3 * c + 2]);
            if (r_xz > oop) oop = r_xz;
        }
        p->depth_ambiguity = (float)oop;
        pose_evaluate_quality(p, obs_px, 1);
    }
    ok = 1;

done4:
    free(work_bone); free(xt); free(res); free(res2); free(J); free(H); free(A);
    free(g); free(b); free(delta); free(corr_idx); free(corr_xyz);
    motor_t3_pose_free(&base);
    return ok;
}

void motor_t3_project(const MotorT3 *m, float x, float y, float z, float *px, float *py) {
    if (!m) return;
    float dx = x - m->cam_pos[0], dy = y - m->cam_pos[1], dz = z - m->cam_pos[2];
    float r = dx * m->cam_right[0] + dy * m->cam_right[1] + dz * m->cam_right[2];
    float u = dx * m->cam_up[0] + dy * m->cam_up[1] + dz * m->cam_up[2];
    if (px) *px = 0.5f * (float)m->cam_w + r * m->px_per_m;
    if (py) *py = 0.5f * (float)m->cam_h - u * m->px_per_m;
}

/* Silueta geométrica con z-buffer. No usa culling por normal: cualquier cara
 * puede cubrir, pero la profundidad decide qué queda visible. Es la verdad de
 * render para el banco sintético; no es una máscara de foto real. skip_tri
 * permite omitir triángulos (p. ej. el lado oculto) sin cambiar la z-buffer
 * ni la proyección: solo deja de dibujarlos. */
int motor_t3_render_silhouette_ex(const MotorT3 *m, const MotorT3Pose *p,
                                  int w, int h, uint8_t *mask, float *depth,
                                  const uint8_t *skip_tri) {
    if (!m || !p || !mask || w <= 0 || h <= 0 || !m->body_rest ||
        !m->body_index || !m->tris || m->n_kept == 0) return 0;
    size_t n = (size_t)w * (size_t)h;
    float *dbuf = depth;
    int own_depth = 0;
    if (!dbuf) {
        dbuf = (float *)malloc(n * sizeof(float));
        if (!dbuf) return 0;
        own_depth = 1;
    }
    memset(mask, 0, n);
    for (size_t i = 0; i < n; ++i) dbuf[i] = 1e30f;
    size_t nb = (size_t)m->n_kept;
    float *body = (float *)malloc(nb * 3 * sizeof(float));
    float *px = (float *)malloc(nb * 2 * sizeof(float));
    int ok = 0;
    if (!body || !px) goto done;
    if (!motor_t3_eval_kept_pose(m, p, NULL, body)) goto done;
    for (size_t i = 0; i < nb; ++i) {
        motor_t3_pose_project(p, body[i * 3 + 0], body[i * 3 + 1],
                              body[i * 3 + 2], &px[i * 2 + 0], &px[i * 2 + 1]);
    }

    double fwd[3] = { 0.0, 1.0, 0.0 };
    if (p->cam_3d) {
        fwd[0] = p->cam_forward[0]; fwd[1] = p->cam_forward[1];
        fwd[2] = p->cam_forward[2];
    }
    double fn = sqrt(fwd[0] * fwd[0] + fwd[1] * fwd[1] + fwd[2] * fwd[2]);
    if (fn < 0.5) goto done;

    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        if (skip_tri && skip_tri[ti]) continue;
        int32_t a0 = m->body_index[m->tris[(size_t)ti * 3 + 0]];
        int32_t a1 = m->body_index[m->tris[(size_t)ti * 3 + 1]];
        int32_t a2 = m->body_index[m->tris[(size_t)ti * 3 + 2]];
        if ((uint32_t)a0 >= (uint32_t)nb || (uint32_t)a1 >= (uint32_t)nb ||
            (uint32_t)a2 >= (uint32_t)nb) continue;
        const float *v0 = body + (size_t)a0 * 3;
        const float *v1 = body + (size_t)a1 * 3;
        const float *v2 = body + (size_t)a2 * 3;
        double x0 = px[(size_t)a0 * 2 + 0], y0 = px[(size_t)a0 * 2 + 1];
        double x1 = px[(size_t)a1 * 2 + 0], y1 = px[(size_t)a1 * 2 + 1];
        double x2 = px[(size_t)a2 * 2 + 0], y2 = px[(size_t)a2 * 2 + 1];
        double den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2);
        if (fabs(den) < 1e-12) continue;
        double d0 = v0[0] * fwd[0] + v0[1] * fwd[1] + v0[2] * fwd[2];
        double d1 = v1[0] * fwd[0] + v1[1] * fwd[1] + v1[2] * fwd[2];
        double d2 = v2[0] * fwd[0] + v2[1] * fwd[1] + v2[2] * fwd[2];
        int bx0 = (int)floor(fmin(x0, fmin(x1, x2)));
        int bx1 = (int)ceil(fmax(x0, fmax(x1, x2)));
        int by0 = (int)floor(fmin(y0, fmin(y1, y2)));
        int by1 = (int)ceil(fmax(y0, fmax(y1, y2)));
        if (bx0 < 0) bx0 = 0;
        if (by0 < 0) by0 = 0;
        if (bx1 >= w) bx1 = w - 1;
        if (by1 >= h) by1 = h - 1;
        if (bx1 < bx0 || by1 < by0) continue;
        for (int y = by0; y <= by1; ++y) {
            double yy = (double)y + 0.5;
            for (int x = bx0; x <= bx1; ++x) {
                double xx = (double)x + 0.5;
                double w0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den;
                double w1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den;
                double w2 = 1.0 - w0 - w1;
                if (w0 < -1e-7 || w1 < -1e-7 || w2 < -1e-7) continue;
                double d = w0 * d0 + w1 * d1 + w2 * d2;
                size_t idx = (size_t)y * (size_t)w + (size_t)x;
                if (d < (double)dbuf[idx]) {
                    dbuf[idx] = (float)d;
                    mask[idx] = 1;
                }
            }
        }
    }
    ok = 1;

done:
    free(body); free(px);
    if (own_depth) free(dbuf);
    return ok;
}

int motor_t3_render_silhouette(const MotorT3 *m, const MotorT3Pose *p,
                               int w, int h, uint8_t *mask, float *depth) {
    return motor_t3_render_silhouette_ex(m, p, w, h, mask, depth, NULL);
}

static int pose_autotest(const MotorT3 *m) {
    MotorT3Pose known, fit;
    if (!motor_t3_pose_init(m, &known) || !motor_t3_pose_init(m, &fit)) {
        motor_t3_pose_free(&known); motor_t3_pose_free(&fit);
        printf("MOTOR_T3_POSE_ERROR init\n");
        return 0;
    }
    /* Pose conocida: giro de 0.35 rad del brazo izquierdo de la imagen y cámara
       conocida (escala 420 px/m, giro 0.2 rad, traslación 450,600). */
    int b = m->c_bone[0];
    const float *M = known.bone_mats + (size_t)b * 16;
    const float *rh = m->bone_rest_head + (size_t)b * 3;
    float ctr[3];
    ctr[0] = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
    ctr[1] = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
    ctr[2] = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
    const float arm_angle = 0.35f;
    pose_rotate_bone_y(m, &known, b, ctr, arm_angle);
    pose_update_joints(m, &known);
    double cc[2] = {420.0 * cos(0.2), 420.0 * sin(0.2)};
    double tt[2] = {450.0, 600.0};
    known.cam_c[0] = cc[0]; known.cam_c[1] = cc[1];
    known.cam_t[0] = tt[0]; known.cam_t[1] = tt[1];
    float obs[MOTOR_T3_NJOINTS * 2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        pose_sim_project(&known, known.joints[j][0], known.joints[j][1], known.joints[j][2],
                         &obs[j * 2], &obs[j * 2 + 1]);
    int ok_fit = motor_t3_pose_fit(m, &fit, obs);
    double camerr = 0.0;
    if (ok_fit) {
        for (int i = 0; i < 2; ++i) {
            double e1 = fabs(fit.cam_c[i] - cc[i]);
            double e2 = fabs(fit.cam_t[i] - tt[i]);
            if (e1 > camerr) camerr = e1;
            if (e2 > camerr) camerr = e2;
        }
    }
    float scale = (float)hypot(fit.cam_c[0], fit.cam_c[1]);
    float rot_deg = (float)(atan2(fit.cam_c[1], fit.cam_c[0]) * 57.29577951308232);
    printf("MOTOR_T3_POSE_OK rms_px=%.4f max_px=%.4f cam_scale=%.3f cam_rot_deg=%.3f cam_err=%.3e arm_angle_deg=%.3f\n",
           ok_fit ? fit.rms_px : -1.0f, ok_fit ? fit.max_px : -1.0f, scale, rot_deg, camerr,
           fit.angles[0] * 57.29577951308232f);
    float da = fit.angles[0] - arm_angle;
    while (da > 3.14159265f) da -= 6.2831853f;
    while (da < -3.14159265f) da += 6.2831853f;
    int good2 = ok_fit && fit.ok && fit.quality > 0.9f && fit.rms_px < 0.05f &&
                fit.max_px < 0.1f && camerr < 1e-2 && fabsf(da) < 1e-3f;
    printf("MOTOR_T3_POSE_QUALITY mode=2D ok=%d quality=%.3f depth=%.3f reason=%s\n",
           fit.ok, (double)fit.quality, (double)fit.depth_ambiguity,
           fit.reject_reason[0] ? fit.reject_reason : "-");
    printf("MOTOR_T3_POSE_%s\n", good2 ? "PASS" : "FAIL");

    /* Caso 3D sintético: rotación de hueso fuera del plano + cámara girada en
     * 3 ejes. El 2D se queda con el plano; el refinamiento 3D debe bajar la
     * reproyección. PENDIENTE: no prueba recuperar la pose 3D única (la vista
     * frontal es ambigua en profundidad). */
    int good3 = 0;
    {
        MotorT3Pose k3, f2, f3;
        int init3 = motor_t3_pose_init(m, &k3) && motor_t3_pose_init(m, &f2) &&
                    motor_t3_pose_init(m, &f3);
        if (init3) {
            int b3 = m->c_bone[0];
            const float *M3 = k3.bone_mats + (size_t)b3 * 16;
            const float *rh3 = m->bone_rest_head + (size_t)b3 * 3;
            float ctr3[3];
            ctr3[0] = M3[0] * rh3[0] + M3[1] * rh3[1] + M3[2] * rh3[2] + M3[3];
            ctr3[1] = M3[4] * rh3[0] + M3[5] * rh3[1] + M3[6] * rh3[2] + M3[7];
            ctr3[2] = M3[8] * rh3[0] + M3[9] * rh3[1] + M3[10] * rh3[2] + M3[11];
            double brot[3] = { 0.18, 0.32, 0.12 };
            double Rb[3][3];
            pose_rotvec3(brot, Rb);
            pose_rotate_bone_R(m, &k3, b3, ctr3, Rb);
            pose_update_joints(m, &k3);
            double crot[3] = { 0.18, -0.12, 0.22 };
            double Rc[3][3];
            pose_rotvec3(crot, Rc);
            double br[3] = { 1.0, 0.0, 0.0 }, bu[3] = { 0.0, 0.0, 1.0 }, bf[3] = { 0.0, 1.0, 0.0 };
            for (int k = 0; k < 3; ++k) {
                k3.cam_right[k] = Rc[k][0] * br[0] + Rc[k][1] * br[1] + Rc[k][2] * br[2];
                k3.cam_up[k] = Rc[k][0] * bu[0] + Rc[k][1] * bu[1] + Rc[k][2] * bu[2];
                k3.cam_forward[k] = Rc[k][0] * bf[0] + Rc[k][1] * bf[1] + Rc[k][2] * bf[2];
            }
            k3.cam_3d = 1;
            k3.cam_scale = 420.0;
            k3.cam_tx = 450.0; k3.cam_ty = 600.0;
            float obs3[MOTOR_T3_NJOINTS * 2];
            for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
                pose_sim_project(&k3, k3.joints[j][0], k3.joints[j][1], k3.joints[j][2],
                                 &obs3[j * 2], &obs3[j * 2 + 1]);
            int ok2 = motor_t3_pose_fit(m, &f2, obs3);
            int ok3 = motor_t3_pose_fit_3d(m, &f3, obs3);
            printf("MOTOR_T3_POSE3_OK rms2_px=%.4f rms3_px=%.4f cam3d=%d max3_px=%.4f\n",
                   ok2 ? f2.rms_px : -1.0f, ok3 ? f3.rms_px : -1.0f, f3.cam_3d,
                   ok3 ? f3.max_px : -1.0f);
            printf("MOTOR_T3_POSE3_QUALITY ok2=%d ok3=%d quality3=%.3f depth3=%.3f reason3=%s\n",
                   f2.ok, f3.ok, (double)f3.quality, (double)f3.depth_ambiguity,
                   f3.reject_reason[0] ? f3.reject_reason : "-");
            good3 = ok2 && ok3 && f3.cam_3d == 1 && f3.rms_px < f2.rms_px - 0.01f &&
                    f3.rms_px < 1.0f && f3.ok && f3.quality > 0.9f;
            printf("MOTOR_T3_POSE3_%s\n", good3 ? "PASS" : "FAIL");
        } else {
            printf("MOTOR_T3_POSE3_FAIL init\n");
        }
        motor_t3_pose_free(&k3);
        motor_t3_pose_free(&f2);
        motor_t3_pose_free(&f3);
    }

    /* Caso malo: se colapsa el torso observado a 10 px. El solver numérico
     * puede devolver una solución, pero la puerta de calidad debe rechazarla. */
    int good_reject = 0;
    {
        MotorT3Pose bad;
        if (motor_t3_pose_init(m, &bad)) {
            float obs_bad[MOTOR_T3_NJOINTS * 2];
            memcpy(obs_bad, obs, sizeof(obs_bad));
            const int torso_idx[5] = {2, 3, 4, 9, 10};
            for (int i = 0; i < 5; ++i) {
                int j = torso_idx[i];
                obs_bad[j * 2 + 0] = 300.0f + 2.0f * (float)i;
                obs_bad[j * 2 + 1] = 200.0f + 2.0f * (float)i;
            }
            int ok_bad = motor_t3_pose_fit(m, &bad, obs_bad);
            printf("MOTOR_T3_QUALITY_REJECT ok_fit=%d ok=%d quality=%.3f reason=%s\n",
                   ok_bad, bad.ok, (double)bad.quality,
                   bad.reject_reason[0] ? bad.reject_reason : "-");
            good_reject = ok_bad && bad.ok == 0 && bad.quality < 1.0f &&
                          bad.reject_reason[0] != '\0';
            printf("MOTOR_T3_QUALITY_%s\n", good_reject ? "PASS" : "FAIL");
            motor_t3_pose_free(&bad);
        }
    }
    motor_t3_pose_free(&known);
    motor_t3_pose_free(&fit);
    return good2 && good3 && good_reject;
}

int motor_t3_autotest(const char *path) {
    MotorT3 m;
    if (!motor_t3_load(&m, path)) {
        printf("MOTOR_T3_LOAD_ERROR path=%s\n", path ? path : "(null)");
        return 0;
    }
    size_t nv = m.n_verts, nk = m.n_keys, nkept = m.n_kept;
    float *vals = (float *)malloc(nk * sizeof(float));
    float *cur = (float *)malloc(nkept * 3 * sizeof(float));
    float *dose = (float *)malloc(nkept * 3 * sizeof(float));
    if (!vals || !cur || !dose) { free(vals); free(cur); free(dose); motor_t3_free(&m); return 0; }
    memcpy(vals, m.key_values, nk * sizeof(float));
    if (!motor_t3_eval_kept(&m, NULL, cur) || !motor_t3_eval_kept(&m, (vals[m.dose_key] = m.dose_value, vals), dose)) {
        free(vals); free(cur); free(dose); motor_t3_free(&m); return 0;
    }
    double e_cur = 0.0, e_dose = 0.0, e_px = 0.0, e_py = 0.0;
    for (size_t i = 0; i < nkept * 3; ++i) {
        double d = fabs((double)cur[i] - (double)m.ref_actual[i]);
        if (d > e_cur) e_cur = d;
        d = fabs((double)dose[i] - (double)m.ref_dose[i]);
        if (d > e_dose) e_dose = d;
    }
    for (size_t i = 0; i < nkept; ++i) {
        float x, y;
        motor_t3_project(&m, cur[i * 3 + 0], cur[i * 3 + 1], cur[i * 3 + 2], &x, &y);
        double dx = fabs((double)x - (double)m.ref_px[i * 2 + 0]);
        double dy = fabs((double)y - (double)m.ref_px[i * 2 + 1]);
        if (dx > e_px) e_px = dx;
        if (dy > e_py) e_py = dy;
    }
    printf("MOTOR_T3_OK verts=%u tris=%u keys=%u bones=%u kept=%u skin_k=%u skin_norm=%u\n",
           (unsigned)nv, (unsigned)m.n_tris, (unsigned)nk, (unsigned)m.n_bones,
           (unsigned)nkept, (unsigned)m.skin_k, (unsigned)(m.flags & 1u));
    printf("MOTOR_T3_VERIFY actual_m=%.3e dose_m=%.3e proj_px=%.6f proj_py=%.6f\n",
           e_cur, e_dose, e_px, e_py);
    printf("MOTOR_T3_DOSE key=%u name=%s old=%.6f new=%.6f\n", (unsigned)m.dose_key,
           (const char *)m.key_names[m.dose_key], (double)m.key_values[m.dose_key], (double)m.dose_value);
    /* 92 = modelo base; 96 = base calibrada con shape key de calibración y tres
     * claves measure-{chest,upperarm,forearm}-circ-decr. */
    int good = (nv == 19158 && m.n_tris == 36972 &&
                (nk == 92 || nk == 96) && m.n_bones == 163 && nkept == 13380 &&
                e_cur < 1e-4 && e_dose < 1e-4 && e_px < 0.05 && e_py < 0.05);
    int pose_good = pose_autotest(&m);
    good = good && pose_good;
    printf("MOTOR_T3_%s\n", good ? "PASS" : "FAIL");
    free(vals); free(cur); free(dose);
    motor_t3_free(&m);
    return good;
}
