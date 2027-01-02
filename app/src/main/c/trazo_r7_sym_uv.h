/**
 * @file trazo_r7_sym_uv.h
 * @brief Relleno de texels UV vacíos por simetría sagital 3D (-X <-> +X).
 *
 * No espeja píxeles en el layout UV (las islas pueden no estar centradas en
 * u=0.5). Para cada texel vacío del dominio de cuerpo:
 *   1) interpola su posición 3D de reposo en el triángulo ti;
 *   2) la refleja a (-x, y, z);
 *   3) busca el triángulo de cuerpo más cercano a ese punto en el espacio 3D;
 *   4) evalúa la UV exacta del puntoespejo en ese triángulo y copia el texel
 *      solo si el origen tiene dato directo (io_uv_filled_mask == 1).
 *
 * El relleno simétrico se marca con io_uv_filled_mask == 2 y no se usa como
 * fuente para encadenar más copias. La búsqueda usa una rejilla espacial 3D de
 * cajas de triángulo expandidas por la tolerancia; es equivalente a recorrer
 * todos los triángulos, pero viable a 2048x2048.
 *
 * LÍMITES: aproximación de partes ocultas por simetría; no sustituye una
 * observación real ni valida R7 por sí solo. La cobertura que devuelve es de
 * texels del cuerpo, no de las 368.233 marcas.
 */
#ifndef TRAZO_R7_SYM_UV_H
#define TRAZO_R7_SYM_UV_H

#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "motor_t3.h"
#include "trazo_r7_bake_uv.h"

/* Proyección de P sobre el triángulo 3D (A,B,C): distancia^2 y baricéntricas. */
static inline float trazo_r7_closest_point_tri3d(
    const float P[3], const float A[3], const float B[3], const float C[3],
    float *out_w0, float *out_w1, float *out_w2) {
    float ab[3] = { B[0] - A[0], B[1] - A[1], B[2] - A[2] };
    float ac[3] = { C[0] - A[0], C[1] - A[1], C[2] - A[2] };
    float ap[3] = { P[0] - A[0], P[1] - A[1], P[2] - A[2] };
    float d1 = ab[0] * ap[0] + ab[1] * ap[1] + ab[2] * ap[2];
    float d2 = ac[0] * ap[0] + ac[1] * ap[1] + ac[2] * ap[2];
    float v = 0.0f, w = 0.0f;
    if (d1 <= 0.0f && d2 <= 0.0f) goto done;
    {
        float bp[3] = { P[0] - B[0], P[1] - B[1], P[2] - B[2] };
        float d3 = ab[0] * bp[0] + ab[1] * bp[1] + ab[2] * bp[2];
        float d4 = ac[0] * bp[0] + ac[1] * bp[1] + ac[2] * bp[2];
        if (d3 >= 0.0f && d4 <= d3) { v = 1.0f; w = 0.0f; goto done; }
        float vc = d1 * d4 - d3 * d2;
        if (vc <= 0.0f && d1 >= 0.0f && d3 <= 0.0f) {
            v = d1 / (d1 - d3); w = 0.0f; goto done;
        }
        float cp[3] = { P[0] - C[0], P[1] - C[1], P[2] - C[2] };
        float d5 = ab[0] * cp[0] + ab[1] * cp[1] + ab[2] * cp[2];
        float d6 = ac[0] * cp[0] + ac[1] * cp[1] + ac[2] * cp[2];
        if (d6 >= 0.0f && d5 <= d6) { v = 0.0f; w = 1.0f; goto done; }
        float vb = d5 * d2 - d1 * d6;
        if (vb <= 0.0f && d2 >= 0.0f && d6 <= 0.0f) {
            v = 0.0f; w = d2 / (d2 - d6); goto done;
        }
        float va = d3 * d6 - d5 * d4;
        if (va <= 0.0f && (d4 - d3) >= 0.0f && (d5 - d6) >= 0.0f) {
            w = (d4 - d3) / ((d4 - d3) + (d5 - d6));
            v = 1.0f - w; goto done;
        }
        float denom = va + vb + vc;
        if (fabsf(denom) < 1e-20f) { v = 0.0f; w = 0.0f; goto done; }
        denom = 1.0f / denom;
        v = vb * denom; w = vc * denom;
    }
done:
    *out_w0 = 1.0f - v - w;
    *out_w1 = v;
    *out_w2 = w;
    float qx = A[0] + ab[0] * v + ac[0] * w - P[0];
    float qy = A[1] + ab[1] * v + ac[1] * w - P[1];
    float qz = A[2] + ab[2] * v + ac[2] * w - P[2];
    return qx * qx + qy * qy + qz * qz;
}

static inline uint32_t trazo_r7_fill_uv_symmetry_3d(
    const MotorT3 *m,
    const char *uv_atlas_bin_path,
    int tex_w, int tex_h,
    float max_mirror_dist_m,
    uint8_t *io_uv_atlas_rgba,
    uint8_t *io_uv_filled_mask,
    float *out_new_coverage_pct) {
    if (!m || !uv_atlas_bin_path || !io_uv_atlas_rgba || !io_uv_filled_mask ||
        !m->body_rest || !m->body_index || !m->tris || tex_w <= 0 || tex_h <= 0 ||
        !(max_mirror_dist_m > 0.0f)) return 0;

    FILE *f = fopen(uv_atlas_bin_path, "rb");
    if (!f) return 0;
    TrazoUvHeader hdr;
    if (fread(&hdr, sizeof(hdr), 1, f) != 1 || hdr.magic != TRAZO_UV_MAGIC ||
        hdr.version != 1u || hdr.n_tris != m->n_tris ||
        hdr.n_kept_verts != (uint32_t)m->n_kept) {
        fclose(f);
        return 0;
    }
    TrazoUvTriRecord *recs = (TrazoUvTriRecord *)malloc((size_t)hdr.n_tris * sizeof(TrazoUvTriRecord));
    if (!recs) { fclose(f); return 0; }
    if (fread(recs, sizeof(TrazoUvTriRecord), (size_t)hdr.n_tris, f) != (size_t)hdr.n_tris) {
        free(recs); fclose(f); return 0;
    }
    fclose(f);

    size_t uv_total = (size_t)tex_w * (size_t)tex_h;
    uint8_t *src_rgba = (uint8_t *)malloc(uv_total * 4);
    uint8_t *src_mask = (uint8_t *)malloc(uv_total);
    float *tri_bmin = (float *)malloc((size_t)hdr.n_tris * 3 * sizeof(float));
    float *tri_bmax = (float *)malloc((size_t)hdr.n_tris * 3 * sizeof(float));
    if (!src_rgba || !src_mask || !tri_bmin || !tri_bmax) {
        free(recs); free(src_rgba); free(src_mask); free(tri_bmin); free(tri_bmax);
        return 0;
    }
    memcpy(src_rgba, io_uv_atlas_rgba, uv_total * 4);
    memcpy(src_mask, io_uv_filled_mask, uv_total);

    const float *rest = m->body_rest;
    float gmin[3] = { FLT_MAX, FLT_MAX, FLT_MAX };
    float gmax[3] = { -FLT_MAX, -FLT_MAX, -FLT_MAX };
    float max_d2 = max_mirror_dist_m * max_mirror_dist_m;
    size_t n_body_tris = 0;
    for (uint32_t ti = 0; ti < hdr.n_tris; ++ti) {
        if ((recs[ti].flags & 3u) != 3u) continue;
        size_t tb = (size_t)ti * 3u;
        if (m->tris[tb + 0] >= m->n_verts || m->tris[tb + 1] >= m->n_verts ||
            m->tris[tb + 2] >= m->n_verts) continue;
        int32_t a0 = m->body_index[m->tris[tb + 0]];
        int32_t a1 = m->body_index[m->tris[tb + 1]];
        int32_t a2 = m->body_index[m->tris[tb + 2]];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= m->n_kept ||
            (uint32_t)a1 >= m->n_kept || (uint32_t)a2 >= m->n_kept) continue;
        for (int c = 0; c < 3; ++c) {
            float v0 = rest[(size_t)a0 * 3 + c], v1 = rest[(size_t)a1 * 3 + c],
                  v2 = rest[(size_t)a2 * 3 + c];
            float lo = fminf(v0, fminf(v1, v2)) - max_mirror_dist_m;
            float hi = fmaxf(v0, fmaxf(v1, v2)) + max_mirror_dist_m;
            tri_bmin[(size_t)ti * 3 + c] = lo;
            tri_bmax[(size_t)ti * 3 + c] = hi;
            if (lo < gmin[c]) gmin[c] = lo;
            if (hi > gmax[c]) gmax[c] = hi;
        }
        n_body_tris++;
    }
    if (n_body_tris == 0) {
        free(recs); free(src_rgba); free(src_mask); free(tri_bmin); free(tri_bmax);
        return 0;
    }

    /* Rejilla espacial 3D: cada triángulo se inscribe en las celdas de su caja
     * expandida por la tolerancia. Cualquier triángulo a distancia <= tolerancia
     * de P_mir está en la celda de P_mir. */
    float cell = max_mirror_dist_m * 2.0f;
    if (cell < 0.01f) cell = 0.01f;
    int nx = (int)ceilf((gmax[0] - gmin[0]) / cell);
    int ny = (int)ceilf((gmax[1] - gmin[1]) / cell);
    int nz = (int)ceilf((gmax[2] - gmin[2]) / cell);
    if (nx < 1) nx = 1; if (ny < 1) ny = 1; if (nz < 1) nz = 1;
    if (nx > 256) nx = 256; if (ny > 256) ny = 256; if (nz > 256) nz = 256;
    size_t ncells = (size_t)nx * (size_t)ny * (size_t)nz;
    size_t *counts = (size_t *)calloc(ncells, sizeof(size_t));
    if (!counts) {
        free(recs); free(src_rgba); free(src_mask); free(tri_bmin); free(tri_bmax);
        return 0;
    }
    for (uint32_t ti = 0; ti < hdr.n_tris; ++ti) {
        if ((recs[ti].flags & 3u) != 3u) continue;
        const float *lo = &tri_bmin[(size_t)ti * 3];
        const float *hi = &tri_bmax[(size_t)ti * 3];
        int x0 = (int)floorf((lo[0] - gmin[0]) / cell), x1 = (int)floorf((hi[0] - gmin[0]) / cell);
        int y0 = (int)floorf((lo[1] - gmin[1]) / cell), y1 = (int)floorf((hi[1] - gmin[1]) / cell);
        int z0 = (int)floorf((lo[2] - gmin[2]) / cell), z1 = (int)floorf((hi[2] - gmin[2]) / cell);
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (z0 < 0) z0 = 0;
        if (x1 >= nx) x1 = nx - 1; if (y1 >= ny) y1 = ny - 1; if (z1 >= nz) z1 = nz - 1;
        if (x1 < x0 || y1 < y0 || z1 < z0) continue;
        for (int z = z0; z <= z1; ++z)
            for (int y = y0; y <= y1; ++y)
                for (int x = x0; x <= x1; ++x)
                    counts[((size_t)z * (size_t)ny + (size_t)y) * (size_t)nx + (size_t)x]++;
    }
    size_t *offsets = (size_t *)malloc((ncells + 1) * sizeof(size_t));
    if (!offsets) {
        free(counts); free(recs); free(src_rgba); free(src_mask); free(tri_bmin); free(tri_bmax);
        return 0;
    }
    offsets[0] = 0;
    for (size_t i = 0; i < ncells; ++i) offsets[i + 1] = offsets[i] + counts[i];
    size_t total_entries = offsets[ncells];
    uint32_t *cell_tris = (uint32_t *)malloc((total_entries ? total_entries : 1) * sizeof(uint32_t));
    if (!cell_tris) {
        free(offsets); free(counts); free(recs); free(src_rgba); free(src_mask);
        free(tri_bmin); free(tri_bmax);
        return 0;
    }
    size_t *cursor = (size_t *)malloc(ncells * sizeof(size_t));
    if (!cursor) {
        free(cell_tris); free(offsets); free(counts); free(recs); free(src_rgba);
        free(src_mask); free(tri_bmin); free(tri_bmax);
        return 0;
    }
    memcpy(cursor, offsets, ncells * sizeof(size_t));
    for (uint32_t ti = 0; ti < hdr.n_tris; ++ti) {
        if ((recs[ti].flags & 3u) != 3u) continue;
        const float *lo = &tri_bmin[(size_t)ti * 3];
        const float *hi = &tri_bmax[(size_t)ti * 3];
        int x0 = (int)floorf((lo[0] - gmin[0]) / cell), x1 = (int)floorf((hi[0] - gmin[0]) / cell);
        int y0 = (int)floorf((lo[1] - gmin[1]) / cell), y1 = (int)floorf((hi[1] - gmin[1]) / cell);
        int z0 = (int)floorf((lo[2] - gmin[2]) / cell), z1 = (int)floorf((hi[2] - gmin[2]) / cell);
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (z0 < 0) z0 = 0;
        if (x1 >= nx) x1 = nx - 1; if (y1 >= ny) y1 = ny - 1; if (z1 >= nz) z1 = nz - 1;
        if (x1 < x0 || y1 < y0 || z1 < z0) continue;
        for (int z = z0; z <= z1; ++z)
            for (int y = y0; y <= y1; ++y)
                for (int x = x0; x <= x1; ++x) {
                    size_t ci = ((size_t)z * (size_t)ny + (size_t)y) * (size_t)nx + (size_t)x;
                    cell_tris[cursor[ci]++] = ti;
                }
    }
    free(cursor);

    uint32_t filled_by_sym = 0;
    uint32_t body_texels_total = 0, body_texels_filled = 0;
    for (uint32_t ti = 0; ti < hdr.n_tris; ++ti) {
        if ((recs[ti].flags & 3u) != 3u) continue;
        size_t tb = (size_t)ti * 3u;
        if (m->tris[tb + 0] >= m->n_verts || m->tris[tb + 1] >= m->n_verts ||
            m->tris[tb + 2] >= m->n_verts) continue;
        int32_t a0 = m->body_index[m->tris[tb + 0]];
        int32_t a1 = m->body_index[m->tris[tb + 1]];
        int32_t a2 = m->body_index[m->tris[tb + 2]];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= m->n_kept ||
            (uint32_t)a1 >= m->n_kept || (uint32_t)a2 >= m->n_kept) continue;
        float u0 = recs[ti].uv[0] * (float)tex_w, v0_px = (1.0f - recs[ti].uv[1]) * (float)tex_h;
        float u1 = recs[ti].uv[2] * (float)tex_w, v1_px = (1.0f - recs[ti].uv[3]) * (float)tex_h;
        float u2 = recs[ti].uv[4] * (float)tex_w, v2_px = (1.0f - recs[ti].uv[5]) * (float)tex_h;
        float uv_area = trazo_r7_edge2d(u0, v0_px, u1, v1_px, u2, v2_px);
        if (fabsf(uv_area) < 1e-6f) continue;
        float inv_uv_area = 1.0f / uv_area;
        int min_u = (int)floorf(fminf(u0, fminf(u1, u2)));
        int max_u = (int)ceilf(fmaxf(u0, fmaxf(u1, u2)));
        int min_v = (int)floorf(fminf(v0_px, fminf(v1_px, v2_px)));
        int max_v = (int)ceilf(fmaxf(v0_px, fmaxf(v1_px, v2_px)));
        if (min_u < 0) min_u = 0; if (min_v < 0) min_v = 0;
        if (max_u >= tex_w) max_u = tex_w - 1; if (max_v >= tex_h) max_v = tex_h - 1;
        for (int ty = min_v; ty <= max_v; ++ty) {
            float py_uv = (float)ty + 0.5f;
            for (int tx = min_u; tx <= max_u; ++tx) {
                float px_uv = (float)tx + 0.5f;
                float w0 = trazo_r7_edge2d(u1, v1_px, u2, v2_px, px_uv, py_uv) * inv_uv_area;
                float w1 = trazo_r7_edge2d(u2, v2_px, u0, v0_px, px_uv, py_uv) * inv_uv_area;
                float w2 = 1.0f - w0 - w1;
                if (w0 < -1e-4f || w1 < -1e-4f || w2 < -1e-4f) continue;
                size_t tidx = (size_t)ty * (size_t)tex_w + (size_t)tx;
                body_texels_total++;
                if (src_mask[tidx] != 0) { body_texels_filled++; continue; }
                float P_mir[3];
                P_mir[0] = -(w0 * rest[(size_t)a0 * 3 + 0] + w1 * rest[(size_t)a1 * 3 + 0] + w2 * rest[(size_t)a2 * 3 + 0]);
                P_mir[1] =   w0 * rest[(size_t)a0 * 3 + 1] + w1 * rest[(size_t)a1 * 3 + 1] + w2 * rest[(size_t)a2 * 3 + 1];
                P_mir[2] =   w0 * rest[(size_t)a0 * 3 + 2] + w1 * rest[(size_t)a1 * 3 + 2] + w2 * rest[(size_t)a2 * 3 + 2];
                if (fabsf(P_mir[0]) < 0.003f) continue;
                if (P_mir[0] < gmin[0] || P_mir[0] > gmax[0] ||
                    P_mir[1] < gmin[1] || P_mir[1] > gmax[1] ||
                    P_mir[2] < gmin[2] || P_mir[2] > gmax[2]) continue;
                int cx = (int)floorf((P_mir[0] - gmin[0]) / cell);
                int cy = (int)floorf((P_mir[1] - gmin[1]) / cell);
                int cz = (int)floorf((P_mir[2] - gmin[2]) / cell);
                if (cx < 0) cx = 0; if (cy < 0) cy = 0; if (cz < 0) cz = 0;
                if (cx >= nx) cx = nx - 1; if (cy >= ny) cy = ny - 1; if (cz >= nz) cz = nz - 1;
                size_t ci = ((size_t)cz * (size_t)ny + (size_t)cy) * (size_t)nx + (size_t)cx;
                float best_d2 = max_d2;
                uint32_t best_tj = UINT32_MAX;
                float mw0 = 0.0f, mw1 = 0.0f, mw2 = 0.0f;
                for (size_t q = offsets[ci]; q < offsets[ci + 1]; ++q) {
                    uint32_t tj = cell_tris[q];
                    size_t jb = (size_t)tj * 3u;
                    if (m->tris[jb + 0] >= m->n_verts || m->tris[jb + 1] >= m->n_verts ||
                        m->tris[jb + 2] >= m->n_verts) continue;
                    int32_t b0 = m->body_index[m->tris[jb + 0]];
                    int32_t b1 = m->body_index[m->tris[jb + 1]];
                    int32_t b2 = m->body_index[m->tris[jb + 2]];
                    if (b0 < 0 || b1 < 0 || b2 < 0 || (uint32_t)b0 >= m->n_kept ||
                        (uint32_t)b1 >= m->n_kept || (uint32_t)b2 >= m->n_kept) continue;
                    float tw0, tw1, tw2;
                    float d2 = trazo_r7_closest_point_tri3d(
                        P_mir, &rest[(size_t)b0 * 3], &rest[(size_t)b1 * 3], &rest[(size_t)b2 * 3],
                        &tw0, &tw1, &tw2);
                    if (d2 < best_d2) {
                        best_d2 = d2; best_tj = tj; mw0 = tw0; mw1 = tw1; mw2 = tw2;
                        if (best_d2 <= 1e-12f) break;
                    }
                }
                if (best_tj != UINT32_MAX) {
                    float mu = mw0 * recs[best_tj].uv[0] + mw1 * recs[best_tj].uv[2] + mw2 * recs[best_tj].uv[4];
                    float mv = mw0 * recs[best_tj].uv[1] + mw1 * recs[best_tj].uv[3] + mw2 * recs[best_tj].uv[5];
                    int stx = (int)floorf(mu * (float)tex_w);
                    int sty = (int)floorf((1.0f - mv) * (float)tex_h);
                    if (stx >= 0 && stx < tex_w && sty >= 0 && sty < tex_h) {
                        size_t sidx = (size_t)sty * (size_t)tex_w + (size_t)stx;
                        if (src_mask[sidx] == 1) {
                            io_uv_atlas_rgba[tidx * 4 + 0] = src_rgba[sidx * 4 + 0];
                            io_uv_atlas_rgba[tidx * 4 + 1] = src_rgba[sidx * 4 + 1];
                            io_uv_atlas_rgba[tidx * 4 + 2] = src_rgba[sidx * 4 + 2];
                            io_uv_atlas_rgba[tidx * 4 + 3] = 255;
                            io_uv_filled_mask[tidx] = 2;
                            filled_by_sym++;
                            body_texels_filled++;
                        }
                    }
                }
            }
        }
    }
    if (out_new_coverage_pct) {
        *out_new_coverage_pct = (body_texels_total > 0)
            ? (100.0f * (float)body_texels_filled / (float)body_texels_total) : 0.0f;
    }
    free(cell_tris); free(offsets); free(counts); free(recs);
    free(src_rgba); free(src_mask); free(tri_bmin); free(tri_bmax);
    return filled_by_sym;
}

#endif /* TRAZO_R7_SYM_UV_H */
