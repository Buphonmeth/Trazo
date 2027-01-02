/**
 * @file trazo_auto_landmarks.h
 * @brief Detector geométrico de 15 puntos desde una máscara binaria de persona.
 *
 * Basado en el código aportado por el usuario. La máscara puede ser 0/1 o
 * 0/255: se considera foreground todo valor distinto de cero.
 *
 * IMPORTANTE (convención): este header conserva la convención del código
 * aportado, donde el índice 3 (hombro_L) está en +X de pantalla y el 4 en -X.
 * PhotoRef y el motor T3 de esta app usan L = izquierda de pantalla (-X); el
 * llamador debe intercambiar los pares 3<->4, 5<->6, 7<->8, 9<->10, 11<->12 y
 * 13<->14 al copiar los puntos. photo.c lo hace en photo_auto_joints.
 *
 * LÍMITES: heurística geométrica sobre una máscara; no detecta puntos anatómicos
 * internos ni corrige una segmentación mala. El llamador debe revisar los
 * puntos. No sustituye al ajuste de pose.
 */
#ifndef TRAZO_AUTO_LANDMARKS_H
#define TRAZO_AUTO_LANDMARKS_H

#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "motor_t3.h"

typedef struct {
    int ok;
    int y_top, y_bot;
    int y_neck, y_shoulder, y_crotch;
    int legs_split_found;
    int arms_split_rows;
} TrazoAutoLandmarksInfo;

/* Conserva únicamente la componente conexa 4-vecinos más grande. */
static inline int trazo_clean_largest_component(const uint8_t *in_mask, int w,
                                                int h, uint8_t *out_clean) {
    if (!in_mask || !out_clean || w <= 2 || h <= 2) return 0;
    size_t total = (size_t)w * (size_t)h;
    memset(out_clean, 0, total);

    int32_t *labels = (int32_t *)calloc(total, sizeof(int32_t));
    int32_t *queue = (int32_t *)malloc(total * sizeof(int32_t));
    if (!labels || !queue) { free(labels); free(queue); return 0; }

    int32_t best_lbl = 0;
    size_t best_sz = 0;
    int32_t cur_lbl = 0;

    for (size_t i = 0; i < total; ++i) {
        if (in_mask[i] == 0 || labels[i] != 0) continue;
        cur_lbl++;
        size_t head = 0, tail = 0;
        labels[i] = cur_lbl;
        queue[tail++] = (int32_t)i;

        while (head < tail) {
            int32_t idx = queue[head++];
            int x = idx % w;
            int y = idx / w;
            const int dx[4] = { -1, 1, 0, 0 };
            const int dy[4] = { 0, 0, -1, 1 };
            for (int d = 0; d < 4; ++d) {
                int nx = x + dx[d], ny = y + dy[d];
                if (nx < 0 || nx >= w || ny < 0 || ny >= h) continue;
                size_t nidx = (size_t)ny * (size_t)w + (size_t)nx;
                if (in_mask[nidx] != 0 && labels[nidx] == 0) {
                    labels[nidx] = cur_lbl;
                    queue[tail++] = (int32_t)nidx;
                }
            }
        }
        if (tail > best_sz) {
            best_sz = tail;
            best_lbl = cur_lbl;
        }
    }

    if (best_lbl > 0) {
        for (size_t i = 0; i < total; ++i)
            if (labels[i] == best_lbl) out_clean[i] = 255;
    }

    free(labels);
    free(queue);
    return (best_sz >= 200) ? 1 : 0;
}

typedef struct {
    int x0, x1;
    float cx;
    int width;
} TrazoRowRun;

/* -------------------------------------------------------------------------
 * Rastreo de brazos levantados o doblados por cresta interior (DT) y
 * máxima curvatura geodésica (sin IA, C puro).
 * ------------------------------------------------------------------------- */

static inline int trazo_arm_dt1d(const float *f, float *d, int n) {
    if (!f || !d || n <= 0) return 0;
    int *v = (int *)malloc((size_t)n * sizeof(int));
    float *z = (float *)malloc((size_t)(n + 1) * sizeof(float));
    if (!v || !z) { free(v); free(z); return 0; }
    int k = 0;
    v[0] = 0; z[0] = -1e20f; z[1] = 1e20f;
    for (int q = 1; q < n; ++q) {
        float s = ((f[q] + (float)(q * q)) -
                   (f[v[k]] + (float)(v[k] * v[k]))) /
                  (float)(2 * q - 2 * v[k]);
        while (s <= z[k]) {
            k--;
            s = ((f[q] + (float)(q * q)) -
                 (f[v[k]] + (float)(v[k] * v[k]))) /
                (float)(2 * q - 2 * v[k]);
        }
        k++; v[k] = q; z[k] = s; z[k + 1] = 1e20f;
    }
    k = 0;
    for (int q = 0; q < n; ++q) {
        while (z[k + 1] < (float)q) k++;
        float dx = (float)(q - v[k]);
        d[q] = dx * dx + f[v[k]];
    }
    free(v);
    free(z);
    return 1;
}

/* Rastrea un brazo (side = +1 para L/+X, side = -1 para R/-X) sobre la
 * máscara limpia. El recorrido es geodésico sobre los píxeles interiores;
 * la cresta medial se favorece con un coste que crece al acercarse al borde. */
static inline int trazo_track_single_arm_medial(
    const uint8_t *clean, int w, int h,
    float sh_x, float sh_y,
    float axis_cx,
    int y_neck, int y_crotch, int body_H,
    int side, /* +1 = L (+X), -1 = R (-X) */
    float *out_elbow_x, float *out_elbow_y,
    float *out_wrist_x, float *out_wrist_y
) {
    /* Incluye la zona por encima del cuello para poder seguir brazos
     * levantados por encima de la cabeza; el eje central de cabeza/torso se
     * excluye por fila más abajo. */
    int y0 = 0;
    (void)y_neck;
    int y1 = y_crotch < h ? y_crotch : (h - 1);
    int sub_h = y1 - y0 + 1;
    if (sub_h < 20 || body_H < 40 || !clean) return 0;

    size_t sub_n = (size_t)w * (size_t)sub_h;
    float *dt = (float *)malloc(sub_n * sizeof(float));
    int max_dim = w > sub_h ? w : sub_h;
    float *cin  = (float *)malloc((size_t)max_dim * sizeof(float));
    float *cout = (float *)malloc((size_t)max_dim * sizeof(float));
    if (!dt || !cin || !cout) {
        free(dt); free(cin); free(cout);
        return 0;
    }

    /* 1. Distancia al borde exterior (0 fuera de la silueta). */
    const float INF = 1e10f;
    for (int y = 0; y < sub_h; ++y) {
        const uint8_t *row = clean + (size_t)(y + y0) * (size_t)w;
        for (int x = 0; x < w; ++x)
            dt[(size_t)y * (size_t)w + (size_t)x] = (row[x] > 0) ? INF : 0.0f;
    }
    for (int x = 0; x < w; ++x) {
        for (int y = 0; y < sub_h; ++y)
            cin[y] = dt[(size_t)y * (size_t)w + (size_t)x];
        if (!trazo_arm_dt1d(cin, cout, sub_h)) {
            free(dt); free(cin); free(cout);
            return 0;
        }
        for (int y = 0; y < sub_h; ++y)
            dt[(size_t)y * (size_t)w + (size_t)x] = cout[y];
    }
    for (int y = 0; y < sub_h; ++y) {
        if (!trazo_arm_dt1d(&dt[(size_t)y * (size_t)w], cout, w)) {
            free(dt); free(cin); free(cout);
            return 0;
        }
        for (int x = 0; x < w; ++x) {
            float v = cout[x] > 0.0f ? sqrtf(cout[x]) : 0.0f;
            dt[(size_t)y * (size_t)w + (size_t)x] = v;
        }
    }

    /* 2. Dijkstra sobre la cresta interior partiendo del hombro. */
    float   *dist   = (float *)malloc(sub_n * sizeof(float));
    int32_t *parent = (int32_t *)malloc(sub_n * sizeof(int32_t));
    float   *geo    = (float *)calloc(sub_n, sizeof(float));
    float   *nclen  = (float *)calloc(sub_n, sizeof(float));
    uint8_t *vis    = (uint8_t *)calloc(sub_n, 1);
    uint8_t *central = (uint8_t *)calloc(sub_n, 1);
    int32_t *heap   = (int32_t *)malloc(sub_n * sizeof(int32_t));
    int32_t *hpos   = (int32_t *)malloc(sub_n * sizeof(int32_t));
    if (!dist || !parent || !geo || !nclen || !vis || !central || !heap || !hpos) {
        free(dt); free(cin); free(cout);
        free(dist); free(parent); free(geo); free(nclen); free(vis); free(central);
        free(heap); free(hpos);
        return 0;
    }

    /* Marca, fila a fila, el bloque que contiene el eje del torso. Los brazos
     * son las ramas laterales separadas de ese bloque; no se permite recorrer
     * el torso salvo en una banda estrecha alrededor del hombro, donde el
     * brazo nace unido a la silueta. */
    float core_half = 0.10f * (float)body_H;
    for (int yy = 0; yy < sub_h; ++yy) {
        const uint8_t *row = clean + (size_t)(yy + y0) * (size_t)w;
        int best_l = -1, best_r = -1;
        float best_d = 1e30f;
        int x = 0;
        while (x < w) {
            while (x < w && row[x] == 0) x++;
            if (x >= w) break;
            int x0 = x;
            while (x < w && row[x] != 0) x++;
            int x1 = x - 1;
            if (x1 - x0 + 1 < 2) continue;
            float d = 0.0f;
            if (axis_cx < (float)x0) d = (float)x0 - axis_cx;
            else if (axis_cx > (float)x1) d = axis_cx - (float)x1;
            if (d < best_d) {
                best_d = d;
                best_l = x0;
                best_r = x1;
                if (d == 0.0f) break;
            }
        }
        if (best_l >= 0) {
            int ml = best_l, mr = best_r;
            int ca = (int)floorf(axis_cx - core_half);
            int cb = (int)ceilf(axis_cx + core_half);
            if (ca > ml) ml = ca;
            if (cb < mr) mr = cb;
            if (ml <= mr)
                memset(&central[(size_t)yy * (size_t)w + (size_t)ml], 1,
                       (size_t)(mr - ml + 1));
        }
    }

    int grace0 = (int)floorf(sh_y - 0.08f * (float)body_H);
    int grace1 = (int)ceilf(sh_y + 0.15f * (float)body_H);

    for (size_t i = 0; i < sub_n; ++i) {
        dist[i] = 1e20f;
        parent[i] = -1;
        hpos[i] = -1;
    }

    /* El punto de siembra se desplaza hacia el brazo para no arrancar en el eje
     * del torso; se elige el píxel con mayor grosor interior en un radio de 5. */
    int sx = (int)roundf(sh_x + (float)side * 0.15f * core_half);
    int sy = (int)roundf(sh_y) - y0;
    if (sx < 1) sx = 1;
    if (sx >= w - 1) sx = w - 2;
    if (sy < 1) sy = 1;
    if (sy >= sub_h - 1) sy = sub_h - 2;

    /* El detector de hombros puede situar J03/J04 dentro del brazo cuando
     * éste está extendido (T) porque el bloque de hombros incluye los brazos.
     * Si el hombro está en el mismo bloque que el eje del torso y demasiado
     * lejos de él, se retrocede la siembra al borde de la banda central. */
    int sh_merged = 0;
    int y_sh_row = (int)roundf(sh_y);
    if (y_sh_row >= 0 && y_sh_row < h) {
        const uint8_t *srow = clean + (size_t)y_sh_row * (size_t)w;
        int px = (int)roundf(sh_x);
        if (px < 0) px = 0;
        if (px >= w) px = w - 1;
        if (srow[px]) {
            int l = px, r = px;
            while (l > 0 && srow[l - 1]) l--;
            while (r + 1 < w && srow[r + 1]) r++;
            if (axis_cx >= (float)l && axis_cx <= (float)r) sh_merged = 1;
        }
    }
    int has_upper_branch = 0;
    if (sh_merged) {
        int y_up0 = (int)floorf(sh_y - 0.25f * (float)body_H);
        if (y_up0 < 0) y_up0 = 0;
        int y_up1 = y_sh_row - 2;
        if (y_up1 >= h) y_up1 = h - 1;
        if (side > 0) {
            int x_up = (int)ceilf(axis_cx + core_half + 2.0f);
            if (x_up < 0) x_up = 0;
            for (int y = y_up0; y <= y_up1 && !has_upper_branch; ++y) {
                const uint8_t *r = clean + (size_t)y * (size_t)w;
                for (int x = x_up; x < w; ++x)
                    if (r[x]) { has_upper_branch = 1; break; }
            }
        } else {
            int x_up = (int)floorf(axis_cx - core_half - 2.0f);
            if (x_up >= w) x_up = w - 1;
            for (int y = y_up0; y <= y_up1 && !has_upper_branch; ++y) {
                const uint8_t *r = clean + (size_t)y * (size_t)w;
                for (int x = 0; x <= x_up; ++x)
                    if (r[x]) { has_upper_branch = 1; break; }
            }
        }
    }
    if (sh_merged && !has_upper_branch &&
        ((float)sx - axis_cx) * (float)side > 1.25f * core_half) {
        sx = (int)roundf(axis_cx + (float)side * 1.25f * core_half);
        if (sx < 1) sx = 1;
        if (sx >= w - 1) sx = w - 2;
    }

    int best_sx = sx, best_sy = sy;
    float best_sdt = -1.0f;
    for (int dy = -5; dy <= 5; ++dy) {
        for (int dx = -5; dx <= 5; ++dx) {
            int nx = sx + dx, ny = sy + dy;
            if (nx < 0 || nx >= w || ny < 0 || ny >= sub_h) continue;
            float dv = dt[(size_t)ny * (size_t)w + (size_t)nx];
            if (dv > best_sdt) { best_sdt = dv; best_sx = nx; best_sy = ny; }
        }
    }

    int32_t start_idx = (int32_t)(best_sy * w + best_sx);
    dist[start_idx] = 0.0f;
    geo[start_idx] = 0.0f;

    /* Min-heap con decrease-key: una sola entrada por píxel, sin desbordes
     * por relajaciones repetidas. */
    int heap_sz = 0;
    #define HEAP_SWAP(i, j) do { \
        int32_t ht = heap[(i)]; heap[(i)] = heap[(j)]; heap[(j)] = ht; \
        hpos[heap[(i)]] = (i); hpos[heap[(j)]] = (j); \
    } while (0)
    #define HEAP_UP(idx_) do { \
        int hup = (idx_); \
        while (hup > 0) { \
            int hp = (hup - 1) >> 1; \
            if (dist[heap[hup]] < dist[heap[hp]]) { \
                HEAP_SWAP(hup, hp); hup = hp; \
            } else break; \
        } \
    } while (0)
    #define HEAP_DOWN(idx_) do { \
        int hdn = (idx_); \
        while (1) { \
            int hl = (hdn << 1) + 1, hr = hl + 1, hs = hdn; \
            if (hl < heap_sz && dist[heap[hl]] < dist[heap[hs]]) hs = hl; \
            if (hr < heap_sz && dist[heap[hr]] < dist[heap[hs]]) hs = hr; \
            if (hs != hdn) { HEAP_SWAP(hdn, hs); hdn = hs; } \
            else break; \
        } \
    } while (0)

    heap[0] = start_idx;
    hpos[start_idx] = 0;
    heap_sz = 1;

    const int nx8[8] = { -1,  1,  0,  0, -1,  1, -1,  1 };
    const int ny8[8] = {  0,  0, -1,  1, -1, -1,  1,  1 };
    const float step8[8] = { 1.0f, 1.0f, 1.0f, 1.0f, 1.4142f, 1.4142f, 1.4142f, 1.4142f };

    float wall_x = axis_cx + (float)side * (0.45f * core_half);
    int32_t best_end = -1;
    float max_reach = 0.0f;
    int32_t best_high = -1;
    int best_high_y = h + 1;
    float best_high_geod = 0.0f;

    while (heap_sz > 0) {
        int32_t u = heap[0];
        heap_sz--;
        hpos[u] = -1;
        if (heap_sz > 0) {
            heap[0] = heap[heap_sz];
            hpos[heap[0]] = 0;
            HEAP_DOWN(0);
        }
        if (vis[u]) continue;
        vis[u] = 1;

        int ux = u % w;
        int uy = u / w;

        /* La longitud que importa es la del camino geodésico, no la cuerda
         * hombro-mano: un brazo doblado puede tener la mano cerca del hombro
         * y seguir siendo una rama larga. */
        float geod = geo[u];
        int gy_u = uy + y0;
        if (!central[u] &&
            ((float)ux - axis_cx) * (float)side > 0.45f * core_half) {
            if (geod > max_reach) {
                max_reach = geod;
                best_end = u;
            }
            /* Candidato de brazo levantado: el píxel más alto que tenga un
             * tramo lateral real (no una hebra de pelo que solo baja del
             * centro). La manga colgante del brazo levantado puede ser el
             * punto más lejano; la mano está en el extremo alto. */
            if (nclen[u] >= 0.04f * (float)body_H &&
                nclen[u] >= 0.5f * geod &&
                (gy_u < best_high_y ||
                 (gy_u == best_high_y && geod > best_high_geod))) {
                best_high = u;
                best_high_y = gy_u;
                best_high_geod = geod;
            }
        }

        for (int d = 0; d < 8; ++d) {
            int vx = ux + nx8[d];
            int vy = uy + ny8[d];
            if (vx < 0 || vx >= w || vy < 0 || vy >= sub_h) continue;
            if (((float)vx - wall_x) * (float)side < 0.0f) continue;

            size_t vidx = (size_t)vy * (size_t)w + (size_t)vx;
            if (vis[vidx]) continue;
            int gy = vy + y0;
            if (central[vidx] && (gy < grace0 || gy > grace1)) continue;
            float dv = dt[vidx];
            if (dv <= 0.5f) continue;

            float w_cost = step8[d] * (1.0f + 12.0f / (dv * dv + 0.5f));
            float nd = dist[u] + w_cost;
            if (nd < dist[vidx]) {
                dist[vidx] = nd;
                parent[vidx] = u;
                geo[vidx] = geo[u] + step8[d];
                nclen[vidx] = nclen[u] + (central[vidx] ? 0.0f : step8[d]);
                int hi = hpos[vidx];
                if (hi < 0) {
                    hi = heap_sz++;
                    heap[hi] = (int32_t)vidx;
                    hpos[vidx] = hi;
                }
                HEAP_UP(hi);
            }
        }
    }

    #undef HEAP_SWAP
    #undef HEAP_UP
    #undef HEAP_DOWN

    /* 3. Elegir muñeca y validar longitud mínima. Si hay una rama clara que
     * sube por encima del hombro (brazo levantado), su extremo alto es la
     * mano; si no, se usa el extremo geodésico más lejano (brazo caído,
     * abierto o doblado a la cintura). Después se extrae el codo. */
    int32_t chosen = best_end;
    float chosen_geod = max_reach;
    float need = 0.22f * (float)body_H;
    if (best_high >= 0 &&
        (float)best_high_y < sh_y - 0.04f * (float)body_H) {
        chosen = best_high;
        chosen_geod = best_high_geod;
        need = 0.05f * (float)body_H;
    }
    int found = 0;
    if (chosen >= 0 && chosen_geod >= need) {
        float wx = (float)(chosen % w);
        float wy = (float)(chosen / w + y0);
        *out_wrist_x = wx;
        *out_wrist_y = wy;

        float seg_dx = wx - sh_x;
        float seg_dy = wy - sh_y;
        float seg_len = sqrtf(seg_dx * seg_dx + seg_dy * seg_dy);

        float max_perp = -1.0f;
        float ex = 0.5f * (sh_x + wx);
        float ey = 0.5f * (sh_y + wy);

        int32_t cur = chosen;
        int steps = 0;
        while (cur >= 0 && steps < 4000) {
            float px = (float)(cur % w);
            float py = (float)(cur / w + y0);
            float t_proj = ((px - sh_x) * seg_dx + (py - sh_y) * seg_dy) /
                           (seg_len * seg_len + 1e-6f);
            if (t_proj >= 0.22f && t_proj <= 0.78f && seg_len > 1.0f) {
                float perp = fabsf((px - sh_x) * seg_dy - (py - sh_y) * seg_dx) / seg_len;
                if (perp > max_perp) {
                    max_perp = perp;
                    ex = px;
                    ey = py;
                }
            }
            cur = parent[cur];
            steps++;
        }

        if (max_perp > 0.035f * (float)body_H) {
            *out_elbow_x = ex;
            *out_elbow_y = ey;
        } else {
            *out_elbow_x = 0.5f * (sh_x + wx);
            *out_elbow_y = 0.5f * (sh_y + wy);
        }
        found = 1;
    }

    free(dt); free(cin); free(cout);
    free(dist); free(parent); free(geo); free(nclen); free(vis); free(central);
    free(heap); free(hpos);
    return found;
}

/* Detecta automáticamente los 15 puntos [MOTOR_T3_NJOINTS * 2] desde la
 * silueta binaria. */
static inline int trazo_auto_detect_landmarks(
    const uint8_t *obs_mask,
    int w, int h,
    float out_pts_px[MOTOR_T3_NJOINTS * 2],
    TrazoAutoLandmarksInfo *out_info
) {
    if (!obs_mask || !out_pts_px || w <= 16 || h <= 16) return 0;
    if (out_info) memset(out_info, 0, sizeof(*out_info));

    uint8_t *clean = (uint8_t *)malloc((size_t)w * (size_t)h);
    if (!clean) return 0;
    if (!trazo_clean_largest_component(obs_mask, w, h, clean)) {
        free(clean);
        return 0;
    }

    TrazoRowRun (*runs)[8] = (TrazoRowRun (*)[8])calloc((size_t)h, sizeof(*runs));
    int *run_cnt = (int *)calloc((size_t)h, sizeof(int));
    float *row_cx = (float *)calloc((size_t)h, sizeof(float));
    uint8_t *row_split = (uint8_t *)calloc((size_t)h, 1);
    if (!runs || !run_cnt || !row_cx || !row_split) {
        free(clean); free(runs); free(run_cnt); free(row_cx); free(row_split);
        return 0;
    }

    int y_top = h, y_bot = -1;
    for (int y = 0; y < h; ++y) {
        const uint8_t *row = clean + (size_t)y * (size_t)w;
        int x = 0;
        while (x < w) {
            while (x < w && row[x] == 0) x++;
            if (x >= w) break;
            int x0 = x;
            while (x < w && row[x] != 0) x++;
            int x1 = x - 1;
            int rw = x1 - x0 + 1;
            if (rw >= 2 && run_cnt[y] < 8) {
                int k = run_cnt[y]++;
                runs[y][k].x0 = x0;
                runs[y][k].x1 = x1;
                runs[y][k].cx = 0.5f * (float)(x0 + x1);
                runs[y][k].width = rw;
                if (y < y_top) y_top = y;
                if (y > y_bot) y_bot = y;
            }
        }
    }

    int H = y_bot - y_top;
    if (H < 40) {
        free(clean); free(runs); free(run_cnt); free(row_cx); free(row_split);
        return 0;
    }

    #define ROW_CENTRAL_RUN(yy, out_r) do { \
        int best_k = 0; \
        for (int kk = 1; kk < run_cnt[yy]; ++kk) \
            if (runs[yy][kk].width > runs[yy][best_k].width) best_k = kk; \
        (out_r) = runs[yy][best_k]; \
    } while (0)

    /* Elige el bloque más cercano a una referencia horizontal. Si la
     * referencia cae dentro de un bloque, ése gana. Se usa para no confundir
     * un brazo o mechón lateral con el torso/cuello cuando hay varios bloques. */
    #define ROW_RUN_NEAR(yy, refx, out_r) do { \
        int best_k = 0; \
        float best_d = FLT_MAX; \
        for (int kk = 0; kk < run_cnt[yy]; ++kk) { \
            float d = 0.0f; \
            if ((refx) < (float)runs[yy][kk].x0) \
                d = (float)runs[yy][kk].x0 - (refx); \
            else if ((refx) > (float)runs[yy][kk].x1) \
                d = (refx) - (float)runs[yy][kk].x1; \
            if (d < best_d) { best_d = d; best_k = kk; } \
        } \
        (out_r) = runs[yy][best_k]; \
    } while (0)

    /* 1. Cabeza (0), barbilla (1) y cuello (2). */
    int y_head = y_top + (int)roundf(0.025f * (float)H);
    while (y_head < y_bot && run_cnt[y_head] == 0) y_head++;
    TrazoRowRun r_head;
    ROW_CENTRAL_RUN(y_head, r_head);
    float head_cx = r_head.cx;

    int neck_y0 = y_top + (int)roundf(0.09f * (float)H);
    int neck_y1 = y_top + (int)roundf(0.20f * (float)H);
    int y_neck = y_top + (int)roundf(0.145f * (float)H);
    int min_neck_w = w + 1;
    float neck_cx = head_cx;

    for (int y = neck_y0; y <= neck_y1 && y <= y_bot; ++y) {
        if (run_cnt[y] == 0) continue;
        TrazoRowRun r;
        ROW_RUN_NEAR(y, head_cx, r);
        if (r.width < min_neck_w) {
            min_neck_w = r.width;
            y_neck = y;
            neck_cx = r.cx;
        }
    }

    int y_chin = y_top + (int)roundf(0.78f * (float)(y_neck - y_top));
    if (y_chin <= y_head) y_chin = (y_head + y_neck) / 2;
    float chin_cx = neck_cx;
    if (run_cnt[y_chin] > 0) {
        TrazoRowRun r_chin;
        ROW_RUN_NEAR(y_chin, neck_cx, r_chin);
        chin_cx = r_chin.cx;
    }

    out_pts_px[0 * 2 + 0] = head_cx; out_pts_px[0 * 2 + 1] = (float)y_head;
    out_pts_px[1 * 2 + 0] = chin_cx; out_pts_px[1 * 2 + 1] = (float)y_chin;
    out_pts_px[2 * 2 + 0] = neck_cx; out_pts_px[2 * 2 + 1] = (float)y_neck;

    /* 2. Hombros (3: L/+X en este detector, 4: R/-X). */
    int sh_y0 = y_neck + (int)roundf(0.02f * (float)H);
    int sh_y1 = y_top + (int)roundf(0.25f * (float)H);
    int y_sh = y_neck + (int)roundf(0.045f * (float)H);
    int max_sh_w = 0;
    TrazoRowRun r_sh = { (int)(neck_cx - 20), (int)(neck_cx + 20), neck_cx, 40 };

    for (int y = sh_y0; y <= sh_y1 && y <= y_bot; ++y) {
        if (run_cnt[y] == 0) continue;
        TrazoRowRun r;
        ROW_RUN_NEAR(y, neck_cx, r);
        if (r.width > max_sh_w) {
            max_sh_w = r.width;
            y_sh = y;
            r_sh = r;
        }
    }
    float sh_half = 0.36f * (float)r_sh.width;
    out_pts_px[3 * 2 + 0] = r_sh.cx + sh_half; out_pts_px[3 * 2 + 1] = (float)y_sh;
    out_pts_px[4 * 2 + 0] = r_sh.cx - sh_half; out_pts_px[4 * 2 + 1] = (float)y_sh;

    /* 3. Entrepierna y caderas (9: L/+X, 10: R/-X en este detector).
     * Sigue el centro del bloque que contiene el eje del torso desde los
     * hombros hacia abajo. Se detecta la separación cuando ese eje deja de
     * estar cubierto y hay bloques anchos a ambos lados; así los brazos o
     * accesorios laterales no se confunden con las piernas. */

    float body_cx = r_sh.cx;
    int cr_y0 = y_top + (int)roundf(0.42f * (float)H);
    int cr_y1 = y_top + (int)roundf(0.58f * (float)H);
    int track_end = cr_y1 + 4;
    if (track_end > y_bot) track_end = y_bot;
    for (int y = y_sh; y <= track_end; ++y) {
        row_cx[y] = body_cx;
        row_split[y] = 0;
        int found = -1;
        for (int k = 0; k < run_cnt[y]; ++k) {
            if (body_cx >= (float)runs[y][k].x0 &&
                body_cx <= (float)runs[y][k].x1) {
                found = k;
                break;
            }
        }
        if (found >= 0) {
            body_cx = 0.5f * body_cx + 0.5f * runs[y][found].cx;
            row_cx[y] = body_cx;
        } else {
            int has_left = 0, has_right = 0;
            for (int k = 0; k < run_cnt[y]; ++k) {
                if (runs[y][k].width < 4) continue;
                if ((float)runs[y][k].x1 < body_cx) has_left = 1;
                else if ((float)runs[y][k].x0 > body_cx) has_right = 1;
            }
            if (has_left && has_right) row_split[y] = 1;
        }
    }

    int y_crotch = -1;
    for (int y = cr_y0; y <= cr_y1 && y <= y_bot; ++y) {
        int split_streak = 0;
        for (int dy = 0; dy < 5 && (y + dy) <= y_bot; ++dy) {
            if (row_split[y + dy]) split_streak++;
        }
        if (split_streak >= 4) {
            y_crotch = y;
            break;
        }
    }

    int legs_split = (y_crotch > 0);
    if (!legs_split) y_crotch = y_top + (int)roundf(0.50f * (float)H);

    int y_hip = y_crotch - (int)roundf(0.035f * (float)H);
    if (y_hip <= y_sh) y_hip = y_top + (int)roundf(0.46f * (float)H);
    TrazoRowRun r_hip = r_sh;
    if (y_hip >= y_top && y_hip <= y_bot && run_cnt[y_hip] > 0) {
        float hip_ref = (y_hip >= y_sh && row_cx[y_hip] > 0.0f)
                            ? row_cx[y_hip] : r_sh.cx;
        ROW_RUN_NEAR(y_hip, hip_ref, r_hip);
    }
    float hip_half = 0.25f * (float)r_hip.width;
    out_pts_px[9 * 2 + 0] = r_hip.cx + hip_half; out_pts_px[9 * 2 + 1] = (float)y_hip;
    out_pts_px[10 * 2 + 0] = r_hip.cx - hip_half; out_pts_px[10 * 2 + 1] = (float)y_hip;

    /* 4. Rodillas (11: L/+X, 12: R/-X) y tobillos (13: L/+X, 14: R/-X). */
    int y_ankle = y_bot - (int)roundf(0.045f * (float)H);
    if (y_ankle <= y_crotch + 10) y_ankle = y_bot - 4;
    int y_knee = y_crotch + (int)roundf(0.50f * (float)(y_ankle - y_crotch));

    float knee_lx = out_pts_px[9 * 2 + 0], knee_rx = out_pts_px[10 * 2 + 0];
    float ankle_lx = knee_lx, ankle_rx = knee_rx;

    if (legs_split) {
        double kl_sum = 0, kr_sum = 0; int kc = 0;
        for (int y = y_knee - 4; y <= y_knee + 4 && y <= y_bot; ++y) {
            if (y >= y_crotch && run_cnt[y] == 2) {
                kr_sum += runs[y][0].cx;
                kl_sum += runs[y][run_cnt[y] - 1].cx;
                kc++;
            }
        }
        if (kc > 0) { knee_rx = (float)(kr_sum / kc); knee_lx = (float)(kl_sum / kc); }

        double al_sum = 0, ar_sum = 0; int ac = 0;
        for (int y = y_ankle - 4; y <= y_ankle + 4 && y <= y_bot; ++y) {
            if (y >= y_crotch && run_cnt[y] == 2) {
                ar_sum += runs[y][0].cx;
                al_sum += runs[y][run_cnt[y] - 1].cx;
                ac++;
            }
        }
        if (ac > 0) { ankle_rx = (float)(ar_sum / ac); ankle_lx = (float)(al_sum / ac); }
    }

    out_pts_px[11 * 2 + 0] = knee_lx;  out_pts_px[11 * 2 + 1] = (float)y_knee;
    out_pts_px[12 * 2 + 0] = knee_rx;  out_pts_px[12 * 2 + 1] = (float)y_knee;
    out_pts_px[13 * 2 + 0] = ankle_lx; out_pts_px[13 * 2 + 1] = (float)y_ankle;
    out_pts_px[14 * 2 + 0] = ankle_rx; out_pts_px[14 * 2 + 1] = (float)y_ankle;

    /* 5. Codos (5: L/+X, 6: R/-X) y muñecas (7: L/+X, 8: R/-X). */
    int y_elbow = y_sh + (int)roundf(0.55f * (float)(y_hip - y_sh));
    int y_wrist = y_hip + (int)roundf(0.04f * (float)H);

    float elbow_lx = out_pts_px[3 * 2 + 0] + 0.08f * (float)r_sh.width;
    float elbow_rx = out_pts_px[4 * 2 + 0] - 0.08f * (float)r_sh.width;
    float wrist_lx = elbow_lx + 0.04f * (float)r_sh.width;
    float wrist_rx = elbow_rx - 0.04f * (float)r_sh.width;

    int arm_rows = 0;
    for (int y = y_sh + 4; y <= y_wrist && y <= y_bot; ++y)
        if (run_cnt[y] >= 3) arm_rows++;
    if (arm_rows >= 6) {
        if (y_elbow <= y_bot && run_cnt[y_elbow] >= 3) {
            elbow_rx = runs[y_elbow][0].cx;
            elbow_lx = runs[y_elbow][run_cnt[y_elbow] - 1].cx;
        }
        for (int y = y_wrist; y >= y_elbow; --y) {
            if (run_cnt[y] >= 3) {
                wrist_rx = runs[y][0].cx;
                wrist_lx = runs[y][run_cnt[y] - 1].cx;
                y_wrist = y;
                break;
            }
        }
    }

    /* Primera vía para brazos levantados/abiertos/doblados: rastreo por
     * cresta medial y longitud geodésica. Si un lado no tiene una rama
     * lateral suficiente, se conserva el respaldo de arriba. */
    float elbow_ly = (float)y_elbow, elbow_ry = (float)y_elbow;
    float wrist_ly = (float)y_wrist, wrist_ry = (float)y_wrist;
    float tx = 0.0f, ty = 0.0f, twx = 0.0f, twy = 0.0f;
    if (trazo_track_single_arm_medial(
            clean, w, h, out_pts_px[3 * 2 + 0], (float)y_sh,
            neck_cx, y_neck, y_crotch, H,
            +1, &tx, &ty, &twx, &twy)) {
        elbow_lx = tx; elbow_ly = ty;
        wrist_lx = twx; wrist_ly = twy;
    }
    if (trazo_track_single_arm_medial(
            clean, w, h, out_pts_px[4 * 2 + 0], (float)y_sh,
            neck_cx, y_neck, y_crotch, H,
            -1, &tx, &ty, &twx, &twy)) {
        elbow_rx = tx; elbow_ry = ty;
        wrist_rx = twx; wrist_ry = twy;
    }

    out_pts_px[5 * 2 + 0] = elbow_lx; out_pts_px[5 * 2 + 1] = elbow_ly;
    out_pts_px[6 * 2 + 0] = elbow_rx; out_pts_px[6 * 2 + 1] = elbow_ry;
    out_pts_px[7 * 2 + 0] = wrist_lx; out_pts_px[7 * 2 + 1] = wrist_ly;
    out_pts_px[8 * 2 + 0] = wrist_rx; out_pts_px[8 * 2 + 1] = wrist_ry;

    #undef ROW_CENTRAL_RUN
    #undef ROW_RUN_NEAR

    if (out_info) {
        out_info->ok = 1;
        out_info->y_top = y_top;
        out_info->y_bot = y_bot;
        out_info->y_neck = y_neck;
        out_info->y_shoulder = y_sh;
        out_info->y_crotch = y_crotch;
        out_info->legs_split_found = legs_split;
        out_info->arms_split_rows = arm_rows;
    }

    free(clean);
    free(runs);
    free(run_cnt);
    free(row_cx);
    free(row_split);
    return 1;
}

#endif /* TRAZO_AUTO_LANDMARKS_H */
