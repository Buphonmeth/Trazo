/**
 * @file trazo_relieve_anatomico.h
 * @brief Relieve 2D -> 3D sobre los vértices visibles de T3.
 *
 * Toma la pose ya alineada con la foto, muestrea la luminancia local en la
 * proyección de cada vértice visible y devuelve deltas de relieve en metros
 * para cada vértice kept (mismo orden que MotorT3::body_index). Los deltas se
 * aplican en espacio de reposo a lo largo de la normal de reposo; están
 * pensados para un Shape Key dedicado (trazo_relieve_foto).
 *
 * LÍMITES: es una aproximación de relieve por contraste local (una banda de
 * luminancia, no una reconstrucción 3D ni una garantía anatómica). No sustituye
 * la textura UV, R7 ni las puertas de medición. La foto y la pose deben estar
 * en las mismas coordenadas de trabajo (px de g_rc_img / g_pose_rc).
 */
#ifndef TRAZO_RELIEVE_ANATOMICO_H
#define TRAZO_RELIEVE_ANATOMICO_H

#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "motor_t3.h"
#include "motor_reticula.h"
#include "motor_registro_reticula.h"

#ifndef TRAZO_RELIEVE_RING_PX
#define TRAZO_RELIEVE_RING_PX 14.0f
#endif
#ifndef TRAZO_RELIEVE_GAIN
#define TRAZO_RELIEVE_GAIN 6.0f
#endif

/* Muestreo bilineal de luminancia [0..1]. Acepta RGB (3 B/px) o RGBA (4 B/px)
 * deduciendo el número de canales de stride/width. Devuelve -1 fuera de
 * cuadro o con una imagen no soportada. */
static inline float trazo_relieve_sample_luma(const uint8_t *img, int w, int h,
                                              int stride, float fx, float fy) {
    if (!img || w < 2 || h < 2 || stride <= 0) return -1.0f;
    if (fx < 0.0f || fy < 0.0f || fx >= (float)(w - 1) || fy >= (float)(h - 1))
        return -1.0f;
    if (stride % w != 0) return -1.0f;
    int ch = stride / w;
    if (ch != 3 && ch != 4) return -1.0f;
    int x0 = (int)fx, y0 = (int)fy;
    float tx = fx - (float)x0, ty = fy - (float)y0;
    const uint8_t *p00 = img + (size_t)y0 * (size_t)stride + (size_t)x0 * (size_t)ch;
    const uint8_t *p10 = p00 + ch;
    const uint8_t *p01 = p00 + stride;
    const uint8_t *p11 = p01 + ch;
    float l00 = (0.299f * p00[0] + 0.587f * p00[1] + 0.114f * p00[2]) / 255.0f;
    float l10 = (0.299f * p10[0] + 0.587f * p10[1] + 0.114f * p10[2]) / 255.0f;
    float l01 = (0.299f * p01[0] + 0.587f * p01[1] + 0.114f * p01[2]) / 255.0f;
    float l11 = (0.299f * p11[0] + 0.587f * p11[1] + 0.114f * p11[2]) / 255.0f;
    return (1.0f - ty) * ((1.0f - tx) * l00 + tx * l10) +
           ty * ((1.0f - tx) * l01 + tx * l11);
}

/* fg_mask (img_w*img_h, 0/1) es opcional; si se da, solo se muestrean vértices
 * y muestras del anillo que caen dentro de la silueta observada. */
static inline int trazo_extraer_relieve_malla(
    const MotorT3 *m,
    const MotorT3Pose *pose,
    const MotorRegistroReticula *reg,
    const float *keys_override,
    const uint8_t *img,
    int img_w, int img_h, int img_stride,
    const uint8_t *fg_mask,
    float max_depth_m,
    float *out_deltas_kept) {
    if (!m || !pose || !img || !out_deltas_kept || m->n_kept == 0 || m->n_verts == 0 ||
        !m->body_index || !m->tris || img_w < 2 || img_h < 2 || img_stride <= 0 ||
        !(max_depth_m > 0.0f)) return 0;
    size_t nb = (size_t)m->n_kept;
    int ch = (img_stride % img_w == 0) ? img_stride / img_w : 0;
    if (ch != 3 && ch != 4) return 0;
    memset(out_deltas_kept, 0, nb * 3 * sizeof(float));

    float *body_rest = (float *)malloc(nb * 3 * sizeof(float));
    float *body_posed = (float *)malloc(nb * 3 * sizeof(float));
    float *normals = (float *)calloc(nb * 3, sizeof(float));
    float *disp_s = (float *)calloc(nb, sizeof(float));
    float *disp_tmp = (float *)calloc(nb, sizeof(float));
    uint8_t *view_bits = (uint8_t *)calloc(nb, 1);
    int *deg = (int *)calloc(nb, sizeof(int));
    if (!body_rest || !body_posed || !normals || !disp_s || !disp_tmp || !view_bits || !deg) {
        free(body_rest); free(body_posed); free(normals); free(disp_s); free(disp_tmp);
        free(view_bits); free(deg);
        return 0;
    }
    if (!motor_t3_eval_kept(m, keys_override, body_rest) ||
        !motor_t3_eval_kept_pose(m, pose, keys_override, body_posed)) {
        free(body_rest); free(body_posed); free(normals); free(disp_s); free(disp_tmp);
        free(view_bits); free(deg);
        return 0;
    }

    int have_view = 0;
    if (reg && reg->loaded && reg->view_mask && (uint32_t)reg->n_nodes == (uint32_t)nb) {
        for (uint32_t j = 0; j < reg->n_nodes; ++j) {
            uint32_t a = reg->anchor[j];
            if (a < nb) view_bits[a] = reg->view_mask[j];
        }
        have_view = 1;
    }

    /* 1. Normales de vértice en espacio de reposo. */
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        size_t tb = (size_t)ti * 3u;
        uint32_t u0 = (uint32_t)m->tris[tb + 0];
        uint32_t u1 = (uint32_t)m->tris[tb + 1];
        uint32_t u2 = (uint32_t)m->tris[tb + 2];
        if (u0 >= m->n_verts || u1 >= m->n_verts || u2 >= m->n_verts) continue;
        int32_t a0 = m->body_index[u0];
        int32_t a1 = m->body_index[u1];
        int32_t a2 = m->body_index[u2];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= nb ||
            (uint32_t)a1 >= nb || (uint32_t)a2 >= nb) continue;
        const float *v0 = &body_rest[(size_t)a0 * 3], *v1 = &body_rest[(size_t)a1 * 3],
                    *v2 = &body_rest[(size_t)a2 * 3];
        float e1x = v1[0] - v0[0], e1y = v1[1] - v0[1], e1z = v1[2] - v0[2];
        float e2x = v2[0] - v0[0], e2y = v2[1] - v0[1], e2z = v2[2] - v0[2];
        float nx = e1y * e2z - e1z * e2y;
        float ny = e1z * e2x - e1x * e2z;
        float nz = e1x * e2y - e1y * e2x;
        normals[(size_t)a0 * 3] += nx; normals[(size_t)a0 * 3 + 1] += ny; normals[(size_t)a0 * 3 + 2] += nz;
        normals[(size_t)a1 * 3] += nx; normals[(size_t)a1 * 3 + 1] += ny; normals[(size_t)a1 * 3 + 2] += nz;
        normals[(size_t)a2 * 3] += nx; normals[(size_t)a2 * 3 + 1] += ny; normals[(size_t)a2 * 3 + 2] += nz;
    }
    for (size_t i = 0; i < nb; ++i) {
        float *n = &normals[i * 3];
        float len = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
        if (len > 1e-8f) { n[0] /= len; n[1] /= len; n[2] /= len; }
    }

    /* 2. Contraste local sobre vértices visibles. */
    const float rad_px = TRAZO_RELIEVE_RING_PX;
    const float gain = TRAZO_RELIEVE_GAIN;
    const float offs[8][2] = {
        {-1, 0}, {1, 0}, {0, -1}, {0, 1},
        {-0.70710678f, -0.70710678f}, {0.70710678f, -0.70710678f},
        {-0.70710678f, 0.70710678f}, {0.70710678f, 0.70710678f}
    };
    for (size_t i = 0; i < nb; ++i) {
        if (have_view && (view_bits[i] & RET_BACK)) continue;
        float px, py;
        motor_t3_pose_project(pose, body_posed[i * 3], body_posed[i * 3 + 1],
                              body_posed[i * 3 + 2], &px, &py);
        if (fg_mask) {
            int mx = (int)floorf(px), my = (int)floorf(py);
            if (mx < 0 || mx >= img_w || my < 0 || my >= img_h ||
                !fg_mask[(size_t)my * (size_t)img_w + (size_t)mx]) continue;
        }
        float c = trazo_relieve_sample_luma(img, img_w, img_h, img_stride, px, py);
        if (c < 0.0f) continue;
        float ring = 0.0f;
        int valid = 0;
        for (int s = 0; s < 8; ++s) {
            float rx = px + offs[s][0] * rad_px;
            float ry = py + offs[s][1] * rad_px;
            if (fg_mask) {
                int mx = (int)floorf(rx), my = (int)floorf(ry);
                if (mx < 0 || mx >= img_w || my < 0 || my >= img_h ||
                    !fg_mask[(size_t)my * (size_t)img_w + (size_t)mx]) continue;
            }
            float v = trazo_relieve_sample_luma(img, img_w, img_h, img_stride, rx, ry);
            if (v >= 0.0f) { ring += v; valid++; }
        }
        if (valid < 6) continue;
        float delta_luma = c - (ring / (float)valid);
        float d = delta_luma * (max_depth_m * gain);
        if (d > max_depth_m) d = max_depth_m;
        if (d < -max_depth_m) d = -max_depth_m;
        disp_s[i] = d;
    }

    /* 3. Suavizado topológico (2 pasadas) sobre la rejilla de triángulos. */
    for (int pass = 0; pass < 2; ++pass) {
        memset(disp_tmp, 0, nb * sizeof(float));
        memset(deg, 0, nb * sizeof(int));
        for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
            size_t tb = (size_t)ti * 3u;
            uint32_t u[3] = { (uint32_t)m->tris[tb + 0], (uint32_t)m->tris[tb + 1],
                              (uint32_t)m->tris[tb + 2] };
            if (u[0] >= m->n_verts || u[1] >= m->n_verts || u[2] >= m->n_verts) continue;
            int32_t v[3] = { m->body_index[u[0]], m->body_index[u[1]], m->body_index[u[2]] };
            if (v[0] < 0 || v[1] < 0 || v[2] < 0 ||
                (uint32_t)v[0] >= nb || (uint32_t)v[1] >= nb || (uint32_t)v[2] >= nb) continue;
            for (int e = 0; e < 3; ++e) {
                int a = v[e], b = v[(e + 1) % 3];
                disp_tmp[a] += disp_s[b]; deg[a]++;
                disp_tmp[b] += disp_s[a]; deg[b]++;
            }
        }
        for (size_t i = 0; i < nb; ++i) {
            if (deg[i] > 0)
                disp_s[i] = 0.5f * disp_s[i] + 0.5f * (disp_tmp[i] / (float)deg[i]);
        }
    }

    /* 4. Proyectar el escalar a desplazamiento 3D por la normal de reposo. */
    for (size_t i = 0; i < nb; ++i) {
        out_deltas_kept[i * 3 + 0] = disp_s[i] * normals[i * 3 + 0];
        out_deltas_kept[i * 3 + 1] = disp_s[i] * normals[i * 3 + 1];
        out_deltas_kept[i * 3 + 2] = disp_s[i] * normals[i * 3 + 2];
    }

    free(body_rest); free(body_posed); free(normals); free(disp_s); free(disp_tmp);
    free(view_bits); free(deg);
    return 1;
}

#endif /* TRAZO_RELIEVE_ANATOMICO_H */
