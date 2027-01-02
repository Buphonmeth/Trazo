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

    out_pts_px[5 * 2 + 0] = elbow_lx; out_pts_px[5 * 2 + 1] = (float)y_elbow;
    out_pts_px[6 * 2 + 0] = elbow_rx; out_pts_px[6 * 2 + 1] = (float)y_elbow;
    out_pts_px[7 * 2 + 0] = wrist_lx; out_pts_px[7 * 2 + 1] = (float)y_wrist;
    out_pts_px[8 * 2 + 0] = wrist_rx; out_pts_px[8 * 2 + 1] = (float)y_wrist;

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
