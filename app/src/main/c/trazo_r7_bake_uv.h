/**
 * @file trazo_r7_bake_uv.h
 * @brief Horneador C puro de una capa RGBA recortada (R7/ref04) a un atlas UV TZUV.
 *
 * Precondición: la pose/cámara de MotorT3 ya debe estar alineada con la foto
 * de la capa (p. ej. ref04 sentada). NO debe llamarse con una pose de pie.
 * El atlas TZUV debe ser el exportado sobre la misma malla/triangulación que
 * MotorT3 (magic TZUV, n_tris == m->n_tris y n_kept_verts == m->n_kept).
 *
 * El z-buffer se construye con los triángulos de cuerpo poseados; la
 * profundidad es dot(posición_mundo, cam_forward), coherente con la proyección
 * ortográfica de motor_t3_pose_project. La capa se proyecta atlas->UV->foto y
 * se escribe en el atlas; se acumula multi-pose en io_uv_atlas_rgba y
 * io_uv_filled_mask (el llamador los inicializa una vez).
 *
 * LÍMITES:
 * - Solo escribe color RGB/alpha en UV: no sustituye una decisión de R7 ni
 *   verifica por sí solo todos los grupos visuales.
 * - attended_direct_px son píxeles con impacto UV directo escrito. Los píxeles
 *   "seam" (radio 2 px) se informan aparte como attended_seam_px según el
 *   criterio del usuario, pero NO se cuentan como estrictamente atendidos:
 *   strict_unattended_px = input_fg_px - attended_direct_px. Para R7 estricto
 *   el llamador debe exigir strict_unattended_px == 0, no solo unattended_px.
 * - La cobertura uv_body_coverage_pct es sobre texels del cuerpo del atlas, no
 *   sobre las 368.233 marcas; no se usa para declarar R7_marks_applied.
 */
#ifndef TRAZO_R7_BAKE_UV_H
#define TRAZO_R7_BAKE_UV_H

#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "motor_t3.h"

#ifndef TRAZO_UV_MAGIC
#define TRAZO_UV_MAGIC 0x545A5556u /* "TZUV" */
#endif

#ifndef TRAZO_UV_ATLAS_FORMAT_TYPES
#define TRAZO_UV_ATLAS_FORMAT_TYPES
#pragma pack(push, 1)
typedef struct {
    uint32_t magic;
    uint32_t version;
    uint32_t n_tris;
    uint32_t n_kept_verts;
    uint32_t valid_uv_tris;
    uint32_t out_of_bounds_uvs;
} TrazoUvHeader;

typedef struct {
    float    uv[6];        /* u0, v0, u1, v1, u2, v2 (por loop del triángulo) */
    uint16_t sem_group_id;
    uint16_t flags;        /* bit 0: cuerpo kept; bit 1: uv_valida (finita, en rango, no colapsada) */
} TrazoUvTriRecord;
#pragma pack(pop)
#endif

typedef struct {
    int   crop_x, crop_y, crop_w, crop_h; /* p. ej. 0, 850, 920, 521 */
    int   tex_w, tex_h;                   /* p. ej. 2048, 2048 */
    float z_eps_m;                        /* tolerancia z-buffer en metros (p. ej. 0.003f) */
    float min_facing_cos;                 /* p. ej. 0.2588f (cos 75°) */
} TrazoR7BakeCfg;

typedef struct {
    int      ok;
    uint32_t input_fg_px;              /* píxeles alpha > 127 en el recorte */
    uint32_t attended_direct_px;       /* píxeles con impacto UV directo escrito */
    uint32_t attended_seam_px;         /* píxeles alpha>127 a <=2 px de un impacto directo */
    uint32_t unattended_px;            /* ni directo ni dentro de radio 2 */
    uint32_t strict_unattended_px;     /* input_fg_px - attended_direct_px (métrica estricta) */
    uint32_t body_uv_texels_total;     /* texels del dominio UV de los triángulos de cuerpo */
    uint32_t body_uv_texels_filled;    /* texels del dominio con marca escrita (acumulado) */
    float    uv_body_coverage_pct;     /* % de texels de cuerpo cubiertos en el atlas */
} TrazoR7BakeStats;

/* Área/borde con signo usada por el rasterizador. */
static inline float trazo_r7_edge2d(float ax, float ay, float bx, float by,
                                    float px, float py) {
    return (px - ax) * (by - ay) - (py - ay) * (bx - ax);
}

/* Rasteriza el z-buffer de los triángulos de cuerpo poseados (depths en metros,
 * dot con cam_forward; menor = más cerca de la cámara). */
static inline void trazo_r7_build_zbuf(
    const MotorT3 *m,
    const TrazoUvTriRecord *recs,
    const float *proj_xy,
    const float *proj_z,
    int full_w, int full_h,
    float *zbuf) {
    size_t total = (size_t)full_w * (size_t)full_h;
    for (size_t i = 0; i < total; ++i) zbuf[i] = FLT_MAX;
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        if ((recs[ti].flags & 1u) == 0) continue;
        if (m->tris[ti * 3 + 0] >= m->n_verts || m->tris[ti * 3 + 1] >= m->n_verts ||
            m->tris[ti * 3 + 2] >= m->n_verts) continue;
        int32_t a0 = m->body_index[m->tris[ti * 3 + 0]];
        int32_t a1 = m->body_index[m->tris[ti * 3 + 1]];
        int32_t a2 = m->body_index[m->tris[ti * 3 + 2]];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= m->n_kept ||
            (uint32_t)a1 >= m->n_kept || (uint32_t)a2 >= m->n_kept) continue;
        float x0 = proj_xy[(size_t)a0 * 2], y0 = proj_xy[(size_t)a0 * 2 + 1], z0 = proj_z[a0];
        float x1 = proj_xy[(size_t)a1 * 2], y1 = proj_xy[(size_t)a1 * 2 + 1], z1 = proj_z[a1];
        float x2 = proj_xy[(size_t)a2 * 2], y2 = proj_xy[(size_t)a2 * 2 + 1], z2 = proj_z[a2];
        float area = trazo_r7_edge2d(x0, y0, x1, y1, x2, y2);
        if (fabsf(area) < 1e-6f) continue;
        float inv_area = 1.0f / area;
        int minx = (int)floorf(fminf(x0, fminf(x1, x2)));
        int maxx = (int)ceilf(fmaxf(x0, fmaxf(x1, x2)));
        int miny = (int)floorf(fminf(y0, fminf(y1, y2)));
        int maxy = (int)ceilf(fmaxf(y0, fmaxf(y1, y2)));
        if (minx < 0) minx = 0;
        if (miny < 0) miny = 0;
        if (maxx >= full_w) maxx = full_w - 1;
        if (maxy >= full_h) maxy = full_h - 1;
        for (int y = miny; y <= maxy; ++y) {
            float py = (float)y + 0.5f;
            for (int x = minx; x <= maxx; ++x) {
                float px = (float)x + 0.5f;
                float w0 = trazo_r7_edge2d(x1, y1, x2, y2, px, py) * inv_area;
                float w1 = trazo_r7_edge2d(x2, y2, x0, y0, px, py) * inv_area;
                float w2 = 1.0f - w0 - w1;
                if (w0 >= -1e-4f && w1 >= -1e-4f && w2 >= -1e-4f) {
                    float z = w0 * z0 + w1 * z1 + w2 * z2;
                    size_t idx = (size_t)y * (size_t)full_w + (size_t)x;
                    if (z < zbuf[idx]) zbuf[idx] = z;
                }
            }
        }
    }
}

static inline int trazo_r7_bake_layer_to_uv(
    const MotorT3 *m,
    const MotorT3Pose *pose,
    const float *keys_override,
    const char *uv_atlas_bin_path,
    const uint8_t *crop_rgba,
    int full_img_w, int full_img_h,
    const TrazoR7BakeCfg *cfg,
    uint8_t *io_uv_atlas_rgba,
    uint8_t *io_uv_filled_mask,
    TrazoR7BakeStats *out_stats) {
    if (!m || !pose || !uv_atlas_bin_path || !crop_rgba || !cfg ||
        !io_uv_atlas_rgba || !io_uv_filled_mask || !out_stats) return -1;
    memset(out_stats, 0, sizeof(*out_stats));
    if (full_img_w <= 0 || full_img_h <= 0 || cfg->tex_w <= 0 || cfg->tex_h <= 0 ||
        cfg->crop_w <= 0 || cfg->crop_h <= 0 || cfg->crop_x < 0 || cfg->crop_y < 0 ||
        cfg->crop_x + cfg->crop_w > full_img_w ||
        cfg->crop_y + cfg->crop_h > full_img_h ||
        !(cfg->z_eps_m >= 0.0f) || !(cfg->min_facing_cos >= 0.0f) ||
        cfg->min_facing_cos > 1.0f) return -1;
    if (!m->body_index || !m->tris || m->n_kept == 0 || m->n_tris == 0) return -1;

    FILE *f = fopen(uv_atlas_bin_path, "rb");
    if (!f) return -2;
    TrazoUvHeader hdr;
    if (fread(&hdr, sizeof(hdr), 1, f) != 1 || hdr.magic != TRAZO_UV_MAGIC ||
        hdr.version != 1u || hdr.n_tris != m->n_tris ||
        hdr.n_kept_verts != (uint32_t)m->n_kept) {
        fclose(f);
        return -3;
    }
    TrazoUvTriRecord *recs = (TrazoUvTriRecord *)malloc((size_t)hdr.n_tris * sizeof(TrazoUvTriRecord));
    if (!recs) { fclose(f); return -4; }
    if (fread(recs, sizeof(TrazoUvTriRecord), (size_t)hdr.n_tris, f) != (size_t)hdr.n_tris) {
        free(recs); fclose(f); return -5;
    }
    fclose(f);

    size_t nb = (size_t)m->n_kept;
    float *body_posed = (float *)malloc(nb * 3 * sizeof(float));
    float *proj_xy = (float *)malloc(nb * 2 * sizeof(float));
    float *proj_z = (float *)malloc(nb * sizeof(float));
    float *zbuf = (float *)malloc((size_t)full_img_w * (size_t)full_img_h * sizeof(float));
    uint8_t *fg_state = (uint8_t *)calloc((size_t)cfg->crop_w * (size_t)cfg->crop_h, 1);
    uint8_t *uv_body_domain = (uint8_t *)calloc((size_t)cfg->tex_w * (size_t)cfg->tex_h, 1);
    if (!body_posed || !proj_xy || !proj_z || !zbuf || !fg_state || !uv_body_domain) {
        free(recs); free(body_posed); free(proj_xy); free(proj_z); free(zbuf);
        free(fg_state); free(uv_body_domain);
        return -6;
    }
    if (!motor_t3_eval_kept_pose(m, pose, keys_override, body_posed)) {
        free(recs); free(body_posed); free(proj_xy); free(proj_z); free(zbuf);
        free(fg_state); free(uv_body_domain);
        return -7;
    }

    /* Dirección de cámara normalizada. En T3 la cámara frontal mira hacia +Y;
     * la profundidad crece a lo largo de cam_forward y el z-buffer conserva la
     * menor (superficie más cercana). */
    float fwd_x = pose->cam_forward[0], fwd_y = pose->cam_forward[1], fwd_z = pose->cam_forward[2];
    float flen = sqrtf(fwd_x * fwd_x + fwd_y * fwd_y + fwd_z * fwd_z);
    if (flen > 1e-6f) { fwd_x /= flen; fwd_y /= flen; fwd_z /= flen; }
    else { fwd_x = 0.0f; fwd_y = 1.0f; fwd_z = 0.0f; }
    for (size_t i = 0; i < nb; ++i) {
        const float *p = &body_posed[i * 3];
        motor_t3_pose_project(pose, p[0], p[1], p[2], &proj_xy[i * 2], &proj_xy[i * 2 + 1]);
        proj_z[i] = p[0] * fwd_x + p[1] * fwd_y + p[2] * fwd_z;
    }
    trazo_r7_build_zbuf(m, recs, proj_xy, proj_z, full_img_w, full_img_h, zbuf);

    size_t crop_px_total = (size_t)cfg->crop_w * (size_t)cfg->crop_h;
    for (size_t p = 0; p < crop_px_total; ++p) {
        if (crop_rgba[p * 4 + 3] > 127) {
            fg_state[p] = 1; /* pendiente */
            out_stats->input_fg_px++;
        }
    }

    /* Rasterización inversa UV -> 3D -> foto. */
    for (uint32_t ti = 0; ti < hdr.n_tris; ++ti) {
        if ((recs[ti].flags & 3u) != 3u) continue;
        size_t tb = (size_t)ti * 3u;
        if (m->tris[tb + 0] >= m->n_verts || m->tris[tb + 1] >= m->n_verts ||
            m->tris[tb + 2] >= m->n_verts) continue;
        int32_t a0 = m->body_index[m->tris[tb + 0]];
        int32_t a1 = m->body_index[m->tris[tb + 1]];
        int32_t a2 = m->body_index[m->tris[tb + 2]];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= nb ||
            (uint32_t)a1 >= nb || (uint32_t)a2 >= nb) continue;
        const float *v0 = &body_posed[(size_t)a0 * 3], *v1 = &body_posed[(size_t)a1 * 3],
                    *v2 = &body_posed[(size_t)a2 * 3];
        float e1x = v1[0] - v0[0], e1y = v1[1] - v0[1], e1z = v1[2] - v0[2];
        float e2x = v2[0] - v0[0], e2y = v2[1] - v0[1], e2z = v2[2] - v0[2];
        float nx = e1y * e2z - e1z * e2y;
        float ny = e1z * e2x - e1x * e2z;
        float nz = e1x * e2y - e1y * e2x;
        float nlen = sqrtf(nx * nx + ny * ny + nz * nz);
        int face_visible = 0;
        if (nlen > 1e-8f) {
            float dot_fwd = (nx * fwd_x + ny * fwd_y + nz * fwd_z) / nlen;
            if (-dot_fwd >= cfg->min_facing_cos) face_visible = 1;
        }

        /* UV en texels: V de Blender es abajo->arriba; la imagen del atlas es
         * top-down. Mismo convenio que la imagen de la textura UV. */
        float u0 = recs[ti].uv[0] * (float)cfg->tex_w;
        float vv0 = (1.0f - recs[ti].uv[1]) * (float)cfg->tex_h;
        float u1 = recs[ti].uv[2] * (float)cfg->tex_w;
        float vv1 = (1.0f - recs[ti].uv[3]) * (float)cfg->tex_h;
        float u2 = recs[ti].uv[4] * (float)cfg->tex_w;
        float vv2 = (1.0f - recs[ti].uv[5]) * (float)cfg->tex_h;
        float uv_area = trazo_r7_edge2d(u0, vv0, u1, vv1, u2, vv2);
        if (fabsf(uv_area) < 1e-6f) continue;
        float inv_uv_area = 1.0f / uv_area;
        int min_u = (int)floorf(fminf(u0, fminf(u1, u2)));
        int max_u = (int)ceilf(fmaxf(u0, fmaxf(u1, u2)));
        int min_v = (int)floorf(fminf(vv0, fminf(vv1, vv2)));
        int max_v = (int)ceilf(fmaxf(vv0, fmaxf(vv1, vv2)));
        if (min_u < 0) min_u = 0;
        if (min_v < 0) min_v = 0;
        if (max_u >= cfg->tex_w) max_u = cfg->tex_w - 1;
        if (max_v >= cfg->tex_h) max_v = cfg->tex_h - 1;
        for (int ty = min_v; ty <= max_v; ++ty) {
            float py_uv = (float)ty + 0.5f;
            for (int tx = min_u; tx <= max_u; ++tx) {
                float px_uv = (float)tx + 0.5f;
                float w0 = trazo_r7_edge2d(u1, vv1, u2, vv2, px_uv, py_uv) * inv_uv_area;
                float w1 = trazo_r7_edge2d(u2, vv2, u0, vv0, px_uv, py_uv) * inv_uv_area;
                float w2 = 1.0f - w0 - w1;
                if (w0 < -1e-4f || w1 < -1e-4f || w2 < -1e-4f) continue;
                size_t tidx = (size_t)ty * (size_t)cfg->tex_w + (size_t)tx;
                uv_body_domain[tidx] = 1;
                if (!face_visible) continue;
                float ix = w0 * proj_xy[(size_t)a0 * 2] + w1 * proj_xy[(size_t)a1 * 2] + w2 * proj_xy[(size_t)a2 * 2];
                float iy = w0 * proj_xy[(size_t)a0 * 2 + 1] + w1 * proj_xy[(size_t)a1 * 2 + 1] + w2 * proj_xy[(size_t)a2 * 2 + 1];
                float iz = w0 * proj_z[a0] + w1 * proj_z[a1] + w2 * proj_z[a2];
                int sx = (int)floorf(ix), sy = (int)floorf(iy);
                if (sx < 0 || sy < 0 || sx >= full_img_w || sy >= full_img_h) continue;
                if (iz > zbuf[(size_t)sy * (size_t)full_img_w + (size_t)sx] + cfg->z_eps_m) continue;
                int cx = sx - cfg->crop_x, cy = sy - cfg->crop_y;
                if (cx < 0 || cy < 0 || cx >= cfg->crop_w || cy >= cfg->crop_h) continue;
                size_t cidx = (size_t)cy * (size_t)cfg->crop_w + (size_t)cx;
                if (crop_rgba[cidx * 4 + 3] <= 127) continue;
                io_uv_atlas_rgba[tidx * 4 + 0] = crop_rgba[cidx * 4 + 0];
                io_uv_atlas_rgba[tidx * 4 + 1] = crop_rgba[cidx * 4 + 1];
                io_uv_atlas_rgba[tidx * 4 + 2] = crop_rgba[cidx * 4 + 2];
                io_uv_atlas_rgba[tidx * 4 + 3] = 255;
                io_uv_filled_mask[tidx] = 1;
                if (fg_state[cidx] == 1) {
                    fg_state[cidx] = 2; /* atendido directo (escrito en el atlas) */
                    out_stats->attended_direct_px++;
                }
            }
        }
    }

    /* Diagnóstico de borde/pliegue: píxeles pendientes a <=2 px de un impacto
     * directo. NO se escriben al atlas y NO cuentan como atendidos estrictos. */
    for (int y = 0; y < cfg->crop_h; ++y) {
        for (int x = 0; x < cfg->crop_w; ++x) {
            size_t cidx = (size_t)y * (size_t)cfg->crop_w + (size_t)x;
            if (fg_state[cidx] != 1) continue;
            int near_hit = 0;
            for (int dy = -2; dy <= 2 && !near_hit; ++dy) {
                int ny = y + dy;
                if (ny < 0 || ny >= cfg->crop_h) continue;
                for (int dx = -2; dx <= 2; ++dx) {
                    int nx = x + dx;
                    if (nx < 0 || nx >= cfg->crop_w) continue;
                    if (fg_state[(size_t)ny * (size_t)cfg->crop_w + (size_t)nx] == 2) {
                        near_hit = 1; break;
                    }
                }
            }
            if (near_hit) {
                fg_state[cidx] = 3;
                out_stats->attended_seam_px++;
            } else {
                out_stats->unattended_px++;
            }
        }
    }
    out_stats->strict_unattended_px = out_stats->input_fg_px - out_stats->attended_direct_px;

    /* Cobertura del dominio UV del cuerpo (diagnóstico; no es cobertura de las
     * 368.233 marcas ni aprobación R7). */
    size_t uv_total = (size_t)cfg->tex_w * (size_t)cfg->tex_h;
    for (size_t t = 0; t < uv_total; ++t) {
        if (uv_body_domain[t]) {
            out_stats->body_uv_texels_total++;
            if (io_uv_filled_mask[t]) out_stats->body_uv_texels_filled++;
        }
    }
    if (out_stats->body_uv_texels_total > 0) {
        out_stats->uv_body_coverage_pct =
            100.0f * (float)out_stats->body_uv_texels_filled / (float)out_stats->body_uv_texels_total;
    }
    out_stats->ok = 1;
    free(recs); free(body_posed); free(proj_xy); free(proj_z); free(zbuf);
    free(fg_state); free(uv_body_domain);
    return 0;
}

#endif /* TRAZO_R7_BAKE_UV_H */
