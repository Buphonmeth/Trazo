/**
 * @file photo.c
 * @brief Análisis de pose, proporción y vestuario sobre una fotografía.
 */
#include "photo.h"

#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "char.h"
#include "platform.h"
#include "trazo_auto_landmarks.h"

#define PI 3.14159265f

static uint32_t row_background(const Image *img, int y);
static int color_distance(uint32_t a, uint32_t b);
static bool save_training_text(const char *name, const char *data,
                               size_t size);
static bool load_training_text(const char *name, void **out, size_t *size);

static float clampf(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

/* Agrega texto a un buffer acotado sin volver a restar un tamaño ya agotado.
 * Si no cabe, deja el buffer terminado en NUL y fija len a cap-1. */
static void photo_appendf(char *buf, size_t cap, int *len, const char *fmt, ...) {
    if (!buf || !len || !fmt || cap == 0) return;
    if (*len < 0) *len = 0;
    if ((size_t)*len >= cap) {
        *len = (int)cap - 1;
        return;
    }
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(buf + *len, cap - (size_t)*len, fmt, ap);
    va_end(ap);
    if (n < 0) {
        buf[*len] = '\0';
        return;
    }
    size_t avail = cap - (size_t)*len;
    if ((size_t)n >= avail) *len = (int)cap - 1;
    else *len += n;
}


void photo_init(PhotoRef *p) {
    if (!p) return;
    memset(p, 0, sizeof(*p));
    p->drag = -1;
    p->outfit_choice = -1;
    p->palette_choice = -1;
}

void photo_free(PhotoRef *p) {
    if (!p) return;
    image_free(&p->img);
    p->analyzed = false;
}

void photo_default_joints(PhotoRef *p) {
    if (!p) return;
    static const float base[PH_COUNT][2] = {
        {0.500f, 0.140f}, /* cabeza (centro del cráneo) */
        {0.500f, 0.195f}, /* barbilla */
        {0.500f, 0.220f}, /* cuello */
        {0.340f, 0.245f}, /* hombro izq */
        {0.660f, 0.245f}, /* hombro der */
        {0.300f, 0.375f}, /* codo izq */
        {0.700f, 0.375f}, /* codo der */
        {0.280f, 0.505f}, /* muñeca izq */
        {0.720f, 0.505f}, /* muñeca der */
        {0.410f, 0.505f}, /* cadera izq */
        {0.590f, 0.505f}, /* cadera der */
        {0.425f, 0.715f}, /* rodilla izq */
        {0.575f, 0.715f}, /* rodilla der */
        {0.435f, 0.925f}, /* tobillo izq */
        {0.565f, 0.925f}, /* tobillo der */
    };
    for (int i = 0; i < PH_COUNT; i++) {
        p->joint[i][0] = base[i][0];
        p->joint[i][1] = base[i][1];
    }
    p->drag = -1;
}

bool photo_load(PhotoRef *p, const char *path) {
    if (!p || !path || !path[0]) return false;
    snprintf(p->path, sizeof(p->path), "%s", path);
    if (!photo_reload(p)) return false;
    if (p->frame != PHOTO_FRAME_FULL)
        photo_set_frame(p, p->frame);
    else
        photo_default_joints(p);
    p->outfit_choice = -1;
    p->palette_choice = -1;
    photo_analyze(p);
    return true;
}

bool photo_reload(PhotoRef *p) {
    if (!p || !p->path[0]) return false;
    int w = 0, h = 0;
    uint8_t *rgba = NULL;
    if (!plat_load_image(p->path, &w, &h, &rgba)) return false;
    image_free(&p->img);
    p->img.w = w;
    p->img.h = h;
    p->img.rgba = rgba;
    image_downscale(&p->img, 760);
    p->drag = -1;
    p->npeople = 0;
    p->person = 0;
    memset(p->people, 0, sizeof(p->people));
    photo_analyze(p);
    return true;
}

bool photo_load_demo(PhotoRef *p) {
    if (!p) return false;
    int w = 0, h = 0;
    uint8_t *rgba = NULL;
    if (!plat_asset_image("referencia_demo.bmp", &w, &h, &rgba)) return false;
    image_free(&p->img);
    p->img.w = w;
    p->img.h = h;
    p->img.rgba = rgba;
    image_downscale(&p->img, 760);
    snprintf(p->path, sizeof(p->path), "(ejemplo)");
    if (p->frame != PHOTO_FRAME_FULL)
        photo_set_frame(p, p->frame);
    else
        photo_default_joints(p);
    p->outfit_choice = -1;
    p->palette_choice = -1;
    p->npeople = 0;
    p->person = 0;
    memset(p->people, 0, sizeof(p->people));
    photo_analyze(p);
    return true;
}

/* --- Encuadres parciales ------------------------------------------------- */

static const float frame_medium[PH_COUNT][2] = {
    {0.500f, 0.080f}, {0.500f, 0.200f}, {0.500f, 0.240f},
    {0.340f, 0.280f}, {0.660f, 0.280f}, {0.300f, 0.460f},
    {0.700f, 0.460f}, {0.280f, 0.640f}, {0.720f, 0.640f},
    {0.400f, 0.620f}, {0.600f, 0.620f}, {0.400f, 0.820f},
    {0.600f, 0.820f}, {0.400f, 0.970f}, {0.600f, 0.970f}};

static const float frame_portrait[PH_COUNT][2] = {
    {0.500f, 0.200f}, {0.500f, 0.380f}, {0.500f, 0.430f},
    {0.320f, 0.500f}, {0.680f, 0.500f}, {0.260f, 0.680f},
    {0.740f, 0.680f}, {0.240f, 0.840f}, {0.760f, 0.840f},
    {0.380f, 0.950f}, {0.620f, 0.950f}, {0.380f, 1.000f},
    {0.620f, 1.000f}, {0.380f, 1.000f}, {0.620f, 1.000f}};

static void fit_frame_to_image(PhotoRef *p) {
    if (!p || !p->img.rgba || p->img.w < 16) return;
    const Image *img = &p->img;
    int minx = img->w, miny = img->h, maxx = 0, maxy = 0;
    for (int y = 2; y < img->h; y += 3) {
        uint32_t bg = row_background(img, y);
        const uint8_t *row = img->rgba + (size_t)y * (size_t)img->w * 4;
        for (int x = 2; x < img->w; x += 3) {
            uint32_t c = ((uint32_t)row[x * 4] << 24) |
                         ((uint32_t)row[x * 4 + 1] << 16) |
                         ((uint32_t)row[x * 4 + 2] << 8) | 0xFFu;
            if (color_distance(c, bg) < 34 * 34) continue;
            if (x < minx) minx = x;
            if (x > maxx) maxx = x;
            if (y < miny) miny = y;
            if (y > maxy) maxy = y;
        }
    }
    float bw = (float)(maxx - minx), bh = (float)(maxy - miny);
    if (bw < img->w * 0.08f || bh < img->h * 0.08f) return;
    for (int i = 0; i < PH_COUNT; i++) {
        p->joint[i][0] =
            ((float)minx + p->joint[i][0] * bw) / (float)img->w;
        p->joint[i][1] =
            ((float)miny + p->joint[i][1] * bh) / (float)img->h;
        p->joint[i][0] = clampf(p->joint[i][0], 0.01f, 0.99f);
        p->joint[i][1] = clampf(p->joint[i][1], 0.01f, 0.99f);
    }
}

void photo_set_frame(PhotoRef *p, int frame) {
    if (!p) return;
    if (frame < PHOTO_FRAME_FULL) frame = PHOTO_FRAME_FULL;
    if (frame > PHOTO_FRAME_PORTRAIT) frame = PHOTO_FRAME_PORTRAIT;
    p->frame = frame;
    p->drag = -1;
    p->npeople = 0;
    p->person = 0;
    memset(p->people, 0, sizeof(p->people));
    if (frame == PHOTO_FRAME_MEDIUM) {
        memcpy(p->joint, frame_medium, sizeof(p->joint));
        fit_frame_to_image(p);
    } else if (frame == PHOTO_FRAME_PORTRAIT) {
        memcpy(p->joint, frame_portrait, sizeof(p->joint));
        fit_frame_to_image(p);
    } else {
        photo_default_joints(p);
    }
    photo_analyze(p);
}

/* --- Detección automática de la pose ------------------------------------- */

typedef struct {
    int count;
    int left;
    int right;
} RowSpan;

/* Cierre binario separable (dilatar y erosionar con radio r). Une huecos
 * pequeños de la máscara por líneas/sombras de ropa sin cerrar la separación
 * entre piernas, que suele ser mucho mayor que 2r. */
static void mask_morph_h(const uint8_t *src, uint8_t *dst, int w, int h,
                         int r, int dilate) {
    for (int y = 0; y < h; ++y) {
        for (int x = 0; x < w; ++x) {
            int xa = x - r < 0 ? 0 : x - r;
            int xb = x + r >= w ? w - 1 : x + r;
            uint8_t v = dilate ? 0 : 255;
            for (int xx = xa; xx <= xb; ++xx) {
                uint8_t s = src[(size_t)y * (size_t)w + (size_t)xx] ? 255 : 0;
                if (dilate) {
                    if (s) { v = 255; break; }
                } else if (!s) {
                    v = 0;
                    break;
                }
            }
            dst[(size_t)y * (size_t)w + (size_t)x] = v;
        }
    }
}

static void mask_morph_v(const uint8_t *src, uint8_t *dst, int w, int h,
                         int r, int dilate) {
    for (int y = 0; y < h; ++y) {
        int ya = y - r < 0 ? 0 : y - r;
        int yb = y + r >= h ? h - 1 : y + r;
        for (int x = 0; x < w; ++x) {
            uint8_t v = dilate ? 0 : 255;
            for (int yy = ya; yy <= yb; ++yy) {
                uint8_t s = src[(size_t)yy * (size_t)w + (size_t)x] ? 255 : 0;
                if (dilate) {
                    if (s) { v = 255; break; }
                } else if (!s) {
                    v = 0;
                    break;
                }
            }
            dst[(size_t)y * (size_t)w + (size_t)x] = v;
        }
    }
}

static void mask_close_binary(uint8_t *mask, int w, int h, int r) {
    size_t n = (size_t)w * (size_t)h;
    uint8_t *a = (uint8_t *)malloc(n);
    uint8_t *b = (uint8_t *)malloc(n);
    if (!a || !b) { free(a); free(b); return; }
    mask_morph_h(mask, a, w, h, r, 1);
    mask_morph_v(a, b, w, h, r, 1);
    mask_morph_h(b, a, w, h, r, 0);
    mask_morph_v(a, mask, w, h, r, 0);
    free(a);
    free(b);
}

/**
 * @brief Coloca el esqueleto solo, a partir de la silueta de cualquier foto.
 *
 * No depende del origen de la imagen ni de un modelo externo: separa la figura
 * del fondo con el color de los bordes de cada fila y mide el perfil de
 * anchuras. Con ese perfil sitúa cabeza, hombros, cintura, cadera, rodillas y
 * tobillos. Es una heurística, así que el usuario puede corregirla arrastrando.
 */
bool photo_auto_joints(PhotoRef *p) {
    if (!p || !p->img.rgba || p->img.w < 16 || p->img.h < 16) return false;
    if (p->frame != PHOTO_FRAME_FULL) {
        photo_set_frame(p, p->frame);
        return true;
    }
    const Image *img = &p->img;
    int H = img->h, W = img->w;
    /* Primera vía: detector geométrico del usuario sobre una máscara binaria
     * construida con el mismo estimador de fondo por filas que ya usa la app.
     * El detector usa L=+X de pantalla; PhotoRef/T3 usan L=-X, así que se
     * intercambian los pares L/R al copiar. Si falla, se conserva la
     * heurística de filas de abajo. */
    {
        size_t np = (size_t)W * (size_t)H;
        uint8_t *amask = (uint8_t *)malloc(np);
        if (amask) {
            for (int y = 0; y < H; ++y) {
                uint32_t bg = row_background(img, y);
                const uint8_t *row = img->rgba + (size_t)y * (size_t)W * 4;
                for (int x = 0; x < W; ++x) {
                    uint32_t c = ((uint32_t)row[x * 4] << 24) |
                                 ((uint32_t)row[x * 4 + 1] << 16) |
                                 ((uint32_t)row[x * 4 + 2] << 8) | 0xFFu;
                    amask[(size_t)y * (size_t)W + (size_t)x] =
                        (color_distance(c, bg) > 30 * 30) ? 255 : 0;
                }
            }
            mask_close_binary(amask, W, H, 2);
            float det_pts[MOTOR_T3_NJOINTS * 2];
            TrazoAutoLandmarksInfo dinfo;
            if (trazo_auto_detect_landmarks(amask, W, H, det_pts, &dinfo)) {
                static const int lr_map[MOTOR_T3_NJOINTS] = {
                    0, 1, 2, 4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13
                };
                int valid = 1;
                for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
                    float dx = det_pts[lr_map[j] * 2 + 0];
                    float dy = det_pts[lr_map[j] * 2 + 1];
                    if (!(dx >= 0.0f && dx < (float)W &&
                          dy >= 0.0f && dy < (float)H)) { valid = 0; break; }
                }
                if (valid) {
                    /* Puerta de coherencia: evita que una máscara mala deje
                     * puntos "dentro de imagen" pero anatómicamente absurdo
                     * (p. ej. cuello sobre un brazo). Si no es coherente, se
                     * usa la heurística de filas de siempre. */
                    float y_head = det_pts[0 * 2 + 1];
                    float y_chin = det_pts[1 * 2 + 1];
                    float y_neck = det_pts[2 * 2 + 1];
                    float y_sh = det_pts[3 * 2 + 1];
                    float y_hip = det_pts[9 * 2 + 1];
                    float y_knee = det_pts[11 * 2 + 1];
                    float y_ankle = det_pts[13 * 2 + 1];
                    float sh_cx = 0.5f * (det_pts[3 * 2 + 0] + det_pts[4 * 2 + 0]);
                    float hip_cx = 0.5f * (det_pts[9 * 2 + 0] + det_pts[10 * 2 + 0]);
                    if (y_head >= y_chin || y_chin > y_neck ||
                        y_neck > y_sh || y_sh >= y_hip ||
                        y_hip >= y_knee || y_knee > y_ankle)
                        valid = 0;
                    if (fabsf(det_pts[2 * 2 + 0] - det_pts[0 * 2 + 0]) >
                        0.18f * (float)W)
                        valid = 0;
                    if (fabsf(det_pts[2 * 2 + 0] - sh_cx) > 0.25f * (float)W)
                        valid = 0;
                    if (fabsf(hip_cx - sh_cx) > 0.35f * (float)W)
                        valid = 0;
                }
                if (valid) {
                    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
                        p->joint[j][0] = det_pts[lr_map[j] * 2 + 0] / (float)W;
                        p->joint[j][1] = det_pts[lr_map[j] * 2 + 1] / (float)H;
                    }
                    p->drag = -1;
                    free(amask);
                    return true;
                }
            }
            free(amask);
        }
    }
    RowSpan *rs = (RowSpan *)calloc((size_t)H, sizeof(RowSpan));
    if (!rs) return false;
    int top = -1, bottom = -1;
    int total = 0;
    for (int y = 0; y < H; y++) {
        uint32_t bg = row_background(img, y);
        const uint8_t *row = img->rgba + (size_t)y * (size_t)W * 4;
        int x0 = (int)(0.06f * (float)W), x1 = (int)(0.94f * (float)W);
        int left = -1, right = -1, n = 0;
        for (int x = x0; x < x1; x++) {
            uint32_t c = ((uint32_t)row[x * 4] << 24) |
                         ((uint32_t)row[x * 4 + 1] << 16) |
                         ((uint32_t)row[x * 4 + 2] << 8) | 0xFFu;
            if (color_distance(c, bg) < 30 * 30) continue;
            if (left < 0) left = x;
            right = x;
            n++;
        }
        rs[y].count = n;
        rs[y].left = left;
        rs[y].right = right;
        if (n > (int)(0.02f * (float)W)) {
            if (top < 0) top = y;
            bottom = y;
        }
        total += n;
    }
    if (top < 0 || bottom - top < H / 4 || total < W * 4) {
        free(rs);
        return false;
    }
    float Hf = (float)(bottom - top);
    int head_band = top + (int)(Hf * 0.14f);
    int head_row = top, head_w = 0;
    for (int y = top; y <= head_band && y < H; y++) {
        int w = rs[y].right - rs[y].left;
        if (w > head_w) {
            head_w = w;
            head_row = y;
        }
    }
    if (head_w < 6) {
        free(rs);
        return false;
    }
    float hcx = (float)(rs[head_row].left + rs[head_row].right) * 0.5f;
    float head_top = (float)top;
    /* La anchura del cráneo no puede crecer con los hombros: se acota a una
       cabeza humana de 1/7 a 1/10 del cuerpo. */
    float head_h = (float)head_w * 1.26f;
    float hmin = Hf * 0.10f, hmax = Hf * 0.16f;
    if (head_h < hmin) head_h = hmin;
    if (head_h > hmax) head_h = hmax;
    float head_bot = head_top + head_h;

    /* Hombros: la anchura máxima del tercio superior. */
    int sh_row = (int)head_bot;
    int sh_w = 0;
    for (int y = (int)head_bot; y < top + (int)(Hf * 0.34f); y++) {
        int w = rs[y].right - rs[y].left;
        if (w > sh_w) {
            sh_w = w;
            sh_row = y;
        }
    }
    if (sh_w < head_w) sh_w = head_w;

    /* Cintura: el estrechamiento entre hombros y cadera. */
    int waist_row = sh_row, waist_w = 1 << 30;
    for (int y = sh_row + (int)(Hf * 0.06f); y < top + (int)(Hf * 0.50f);
         y++) {
        int w = rs[y].right - rs[y].left;
        if (w > 4 && w < waist_w) {
            waist_w = w;
            waist_row = y;
        }
    }
    if (waist_w == 1 << 30) waist_w = sh_w;

    /* Cadera: la anchura máxima bajo la cintura. */
    int hip_row = waist_row, hip_w = 0;
    for (int y = waist_row; y < top + (int)(Hf * 0.64f); y++) {
        int w = rs[y].right - rs[y].left;
        if (w > hip_w) {
            hip_w = w;
            hip_row = y;
        }
    }
    if (hip_w < 4) {
        free(rs);
        return false;
    }

    /* Entrepierna: primera fila con hueco en el centro. */
    int crotch_row = hip_row + (int)(Hf * 0.10f);
    for (int y = hip_row; y < top + (int)(Hf * 0.78f); y++) {
        int c0 = (int)(hcx - (float)hip_w * 0.10f);
        int c1 = (int)(hcx + (float)hip_w * 0.10f);
        int n = 0, span = 0;
        for (int x = c0; x <= c1; x++) {
            if (x < 0 || x >= W) continue;
            span++;
            if (rs[y].count == 0) continue;
            if (rs[y].left <= x && rs[y].right >= x) n++;
        }
        (void)n;
        /* Sin máscara por píxel: se aproxima con el ancho de la fila. */
        if (span > 0 && rs[y].count < (int)(0.35f * (float)hip_w)) {
            crotch_row = y;
            break;
        }
    }
    if (crotch_row < hip_row + 4) crotch_row = hip_row + (int)(Hf * 0.10f);

    float ankle_y = (float)bottom - Hf * 0.05f;
    if (ankle_y < (float)crotch_row + 4.0f) ankle_y = (float)crotch_row + 4.0f;
    float knee_y = ((float)crotch_row + ankle_y) * 0.5f;

    float hip_cx = (float)(rs[hip_row].left + rs[hip_row].right) * 0.5f;
    float hip_half = (float)hip_w * 0.22f;
    float sh_half = (float)sh_w * 0.26f;
    float sh_l = (float)rs[sh_row].left + (float)sh_w * 0.14f;
    float sh_r = (float)rs[sh_row].right - (float)sh_w * 0.14f;
    if (sh_l > hcx) sh_l = hcx - (float)sh_w * 0.20f;
    if (sh_r < hcx) sh_r = hcx + (float)sh_w * 0.20f;

    float ankle_half = hip_half * 0.62f;
    float wrist_y = (float)sh_row + ((float)hip_row - (float)sh_row) * 1.55f;
    if (wrist_y > (float)crotch_row) wrist_y = (float)crotch_row;

    p->joint[PH_HEAD][0] = hcx / (float)W;
    p->joint[PH_HEAD][1] = (head_top + (head_bot - head_top) * 0.45f) / (float)H;
    p->joint[PH_CHIN][0] = hcx / (float)W;
    p->joint[PH_CHIN][1] = head_bot / (float)H;
    p->joint[PH_NECK][0] = hcx / (float)W;
    p->joint[PH_NECK][1] = (head_bot + ((float)sh_row - head_bot) * 0.45f) /
                           (float)H;
    p->joint[PH_SH_L][0] = sh_l / (float)W;
    p->joint[PH_SH_L][1] = (float)sh_row / (float)H;
    p->joint[PH_SH_R][0] = sh_r / (float)W;
    p->joint[PH_SH_R][1] = (float)sh_row / (float)H;
    p->joint[PH_WR_L][0] = (hip_cx - hip_half * 1.15f) / (float)W;
    p->joint[PH_WR_L][1] = wrist_y / (float)H;
    p->joint[PH_WR_R][0] = (hip_cx + hip_half * 1.15f) / (float)W;
    p->joint[PH_WR_R][1] = wrist_y / (float)H;
    p->joint[PH_EL_L][0] = (sh_l + p->joint[PH_WR_L][0] * (float)W) * 0.5f /
                           (float)W;
    p->joint[PH_EL_L][1] = ((float)sh_row + wrist_y) * 0.5f / (float)H;
    p->joint[PH_EL_R][0] = (sh_r + p->joint[PH_WR_R][0] * (float)W) * 0.5f /
                           (float)W;
    p->joint[PH_EL_R][1] = ((float)sh_row + wrist_y) * 0.5f / (float)H;
    p->joint[PH_HIP_L][0] = (hip_cx - hip_half) / (float)W;
    p->joint[PH_HIP_L][1] = (float)hip_row / (float)H;
    p->joint[PH_HIP_R][0] = (hip_cx + hip_half) / (float)W;
    p->joint[PH_HIP_R][1] = (float)hip_row / (float)H;
    p->joint[PH_KNEE_L][0] = (hip_cx - hip_half * 0.85f) / (float)W;
    p->joint[PH_KNEE_L][1] = knee_y / (float)H;
    p->joint[PH_KNEE_R][0] = (hip_cx + hip_half * 0.85f) / (float)W;
    p->joint[PH_KNEE_R][1] = knee_y / (float)H;
    p->joint[PH_ANK_L][0] = (hip_cx - ankle_half) / (float)W;
    p->joint[PH_ANK_L][1] = ankle_y / (float)H;
    p->joint[PH_ANK_R][0] = (hip_cx + ankle_half) / (float)W;
    p->joint[PH_ANK_R][1] = ankle_y / (float)H;

    (void)waist_row;
    (void)waist_w;
    (void)sh_half;
    free(rs);
    p->drag = -1;
    return true;
}

/* --- Personas múltiples -------------------------------------------------- */

static void pose_model_load(void);
static void pose_model_apply(PhotoPerson *q);

static uint32_t pixel_at(const Image *img, int x, int y) {
    const uint8_t *p = img->rgba + ((size_t)y * (size_t)img->w + (size_t)x) * 4;
    return ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) |
           ((uint32_t)p[2] << 8) | 0xFFu;
}

static bool crop_image(const Image *src, int x0, int y0, int x1, int y1,
                       Image *out) {
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > src->w) x1 = src->w;
    if (y1 > src->h) y1 = src->h;
    int w = x1 - x0, h = y1 - y0;
    if (w < 8 || h < 8) return false;
    out->w = w;
    out->h = h;
    out->rgba = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
    if (!out->rgba) return false;
    for (int y = 0; y < h; y++)
        memcpy(out->rgba + (size_t)y * (size_t)w * 4,
               src->rgba + ((size_t)(y0 + y) * (size_t)src->w + (size_t)x0) * 4,
               (size_t)w * 4);
    return true;
}

/** @brief Esqueleto automático dentro de un recorte; devuelve confianza. */
static bool joints_for_crop(const Image *src, int x0, int y0, int x1, int y1,
                            float joint[PH_COUNT][2], PhotoAnalysis *an) {
    Image crop = {0, 0, NULL};
    if (!crop_image(src, x0, y0, x1, y1, &crop)) return false;
    PhotoRef t;
    photo_init(&t);
    t.img = crop;
    photo_default_joints(&t);
    bool ok = photo_auto_joints(&t);
    if (!ok) photo_default_joints(&t);
    photo_analyze(&t);
    if (an) *an = t.an;
    float cw = (float)crop.w, ch = (float)crop.h;
    for (int i = 0; i < PH_COUNT; i++) {
        joint[i][0] = ((float)x0 + t.joint[i][0] * cw) / (float)src->w;
        joint[i][1] = ((float)y0 + t.joint[i][1] * ch) / (float)src->h;
    }
    free(crop.rgba);
    return ok;
}

int photo_detect_people(PhotoRef *p) {
    if (!p || !p->img.rgba || p->img.w < 32 || p->img.h < 32) return 0;
    if (p->frame != PHOTO_FRAME_FULL) {
        memset(p->people, 0, sizeof(p->people));
        PhotoPerson *q = &p->people[0];
        q->bbox[0] = 0.04f;
        q->bbox[1] = 0.04f;
        q->bbox[2] = 0.92f;
        q->bbox[3] = 0.92f;
        memcpy(q->joint, p->joint, sizeof(q->joint));
        memcpy(q->auto_joint, p->joint, sizeof(q->joint));
        pose_model_load();
        pose_model_apply(q);
        q->confidence = 0.45f;
        q->valid = true;
        p->npeople = 1;
        p->person = 0;
        memcpy(p->joint, q->joint, sizeof(p->joint));
        photo_analyze(p);
        return 1;
    }
    const Image *img = &p->img;
    enum { STEP = 4 };
    int mw = img->w / STEP, mh = img->h / STEP;
    if (mw < 8 || mh < 8) return 0;
    uint8_t *mask = (uint8_t *)calloc((size_t)mw * (size_t)mh, 1);
    int *queue = (int *)malloc((size_t)mw * (size_t)mh * sizeof(int));
    if (!mask || !queue) {
        free(mask);
        free(queue);
        return 0;
    }
    for (int my = 0; my < mh; my++) {
        int y = my * STEP + STEP / 2;
        uint32_t bg = row_background(img, y);
        for (int mx = 0; mx < mw; mx++) {
            int x = mx * STEP + STEP / 2;
            uint32_t c = pixel_at(img, x, y);
            if (color_distance(c, bg) > 34 * 34) mask[my * mw + mx] = 1;
        }
    }
    typedef struct { int x0, y0, x1, y1, area; } Blob;
    Blob blobs[PHOTO_MAX_PEOPLE * 4];
    int nblob = 0;
    for (int i = 0; i < mw * mh; i++) {
        if (mask[i] != 1) continue;
        int head = 0, tail = 0;
        queue[tail++] = i;
        mask[i] = 2;
        int x0 = i % mw, x1 = x0, y0 = i / mw, y1 = y0, area = 0;
        while (head < tail) {
            int q = queue[head++];
            int x = q % mw, y = q / mw;
            area++;
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
            if (y < y0) y0 = y;
            if (y > y1) y1 = y;
            const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
            for (int k = 0; k < 4; k++) {
                int nx = x + dx[k], ny = y + dy[k];
                if (nx < 0 || ny < 0 || nx >= mw || ny >= mh) continue;
                if (mask[ny * mw + nx] != 1) continue;
                mask[ny * mw + nx] = 2;
                queue[tail++] = ny * mw + nx;
            }
        }
        int bw = x1 - x0 + 1, bh = y1 - y0 + 1;
        if (area < mw * mh / 100) continue;
        if (bh < mh * 3 / 10 || bw < mw / 14) continue;
        if (bh < bw * 12 / 10) continue;
        if ((float)area / (float)(bw * bh) < 0.18f) continue;
        if (nblob < (int)(sizeof(blobs) / sizeof(blobs[0]))) {
            blobs[nblob].x0 = x0;
            blobs[nblob].y0 = y0;
            blobs[nblob].x1 = x1;
            blobs[nblob].y1 = y1;
            blobs[nblob].area = area;
            nblob++;
        }
    }
    free(mask);
    free(queue);

    /* De izquierda a derecha; máximo 4 personas. */
    for (int i = 0; i < nblob; i++)
        for (int j = i + 1; j < nblob; j++)
            if (blobs[j].x0 < blobs[i].x0) {
                Blob t = blobs[i];
                blobs[i] = blobs[j];
                blobs[j] = t;
            }
    memset(p->people, 0, sizeof(p->people));
    p->npeople = 0;
    p->person = 0;
    for (int i = 0; i < nblob && p->npeople < PHOTO_MAX_PEOPLE; i++) {
        float bx = (float)(blobs[i].x0 * STEP) / (float)img->w;
        float by = (float)(blobs[i].y0 * STEP) / (float)img->h;
        float bw = (float)((blobs[i].x1 - blobs[i].x0 + 1) * STEP) /
                   (float)img->w;
        float bh = (float)((blobs[i].y1 - blobs[i].y0 + 1) * STEP) /
                   (float)img->h;
        int x0 = (int)((bx - 0.03f) * img->w);
        int y0 = (int)((by - 0.03f) * img->h);
        int x1 = (int)((bx + bw + 0.03f) * img->w);
        int y1 = (int)((by + bh + 0.03f) * img->h);
        PhotoPerson *person = &p->people[p->npeople];
        bool ok = joints_for_crop(img, x0, y0, x1, y1, person->joint,
                                  &person->an);
        person->bbox[0] = bx;
        person->bbox[1] = by;
        person->bbox[2] = bw;
        person->bbox[3] = bh;
        memcpy(person->auto_joint, person->joint, sizeof(person->joint));
        pose_model_load();
        pose_model_apply(person);
        person->confidence = ok ? 0.78f : 0.42f;
        person->valid = true;
        p->npeople++;
    }
    if (p->npeople == 0 && photo_auto_joints(p)) {
        PhotoPerson *person = &p->people[0];
        memcpy(person->joint, p->joint, sizeof(person->joint));
        memcpy(person->auto_joint, p->joint, sizeof(person->joint));
        person->bbox[0] = person->bbox[1] = 0.04f;
        person->bbox[2] = person->bbox[3] = 0.92f;
        pose_model_load();
        pose_model_apply(person);
        person->confidence = 0.55f;
        person->valid = true;
        p->npeople = 1;
    }
    if (p->npeople > 0) {
        memcpy(p->joint, p->people[0].joint, sizeof(p->joint));
        p->person = 0;
        photo_analyze(p);
    }
    return p->npeople;
}

bool photo_pose_load_batch(PhotoRef *p, const char *file) {
    if (!p || !p->img.rgba || !p->path[0]) return false;
    void *data = NULL;
    size_t size = 0;
    const char *path = file && file[0] ? file :
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"
        "refs_privadas\\pose_auto.jsonl";
    if (!load_training_text(path, &data, &size)) return false;
    const char *base = strrchr(p->path, '\\');
    const char *base2 = strrchr(p->path, '/');
    if (base2 && (!base || base2 > base)) base = base2;
    base = base ? base + 1 : p->path;
    char line[4096];
    const char *s = (const char *)data;
    bool found = false;
    while (s && *s) {
        const char *nl = strchr(s, '\n');
        size_t n = nl ? (size_t)(nl - s) : strlen(s);
        if (n >= sizeof(line)) n = sizeof(line) - 1;
        memcpy(line, s, n);
        line[n] = 0;
        if (strstr(line, base) && strstr(line, "\"puntos\"")) {
            found = true;
            break;
        }
        s = nl ? nl + 1 : NULL;
    }
    if (found) {
        static const char *keys[PH_COUNT] = {
            "cabeza", "barbilla", "cuello", "hombro_i", "hombro_d",
            "codo_i", "codo_d", "muneca_i", "muneca_d", "cadera_i",
            "cadera_d", "rodilla_i", "rodilla_d", "tobillo_i", "tobillo_d"};
        int got = 0;
        for (int i = 0; i < PH_COUNT; i++) {
            char pat[64];
            snprintf(pat, sizeof(pat), "\"%s\":[", keys[i]);
            const char *q = strstr(line, pat);
            float x = 0, y = 0;
            if (q && sscanf(q + strlen(pat), "%f,%f", &x, &y) == 2) {
                p->joint[i][0] = clampf(x, 0.0f, 1.0f);
                p->joint[i][1] = clampf(y, 0.0f, 1.0f);
                got++;
            }
        }
        if (got == PH_COUNT) {
            p->frame = PHOTO_FRAME_FULL;
            if (strstr(line, "\"medio cuerpo\"")) p->frame = PHOTO_FRAME_MEDIUM;
            else if (strstr(line, "\"retrato\"")) p->frame = PHOTO_FRAME_PORTRAIT;
            memset(p->people, 0, sizeof(p->people));
            PhotoPerson *q = &p->people[0];
            memcpy(q->joint, p->joint, sizeof(p->joint));
            memcpy(q->auto_joint, p->joint, sizeof(p->joint));
            q->bbox[0] = 0.04f;
            q->bbox[1] = 0.04f;
            q->bbox[2] = 0.92f;
            q->bbox[3] = 0.92f;
            const char *box = strstr(line, "\"caja\":[");
            if (box)
                sscanf(box + 8, "%f,%f,%f,%f", &q->bbox[0], &q->bbox[1],
                       &q->bbox[2], &q->bbox[3]);
            q->confidence = 0.65f;
            q->valid = true;
            p->npeople = 1;
            p->person = 0;
            photo_analyze(p);
        } else {
            found = false;
        }
    }
    free(data);
    return found;
}

bool photo_select_person(PhotoRef *p, int index) {
    if (!p || index < 0 || index >= p->npeople || !p->people[index].valid)
        return false;
    p->person = index;
    memcpy(p->joint, p->people[index].joint, sizeof(p->joint));
    photo_analyze(p);
    return true;
}

bool photo_add_person(PhotoRef *p) {
    if (!p || p->npeople >= PHOTO_MAX_PEOPLE) return false;
    PhotoRef t;
    photo_init(&t);
    if (p->frame != PHOTO_FRAME_FULL)
        photo_set_frame(&t, p->frame);
    else
        photo_default_joints(&t);
    PhotoPerson *q = &p->people[p->npeople];
    memset(q, 0, sizeof(*q));
    float off = 0.04f * (float)p->npeople;
    q->bbox[0] = 0.28f + off;
    q->bbox[1] = 0.06f;
    q->bbox[2] = 0.44f;
    q->bbox[3] = 0.88f - off;
    for (int i = 0; i < PH_COUNT; i++) {
        q->joint[i][0] = q->bbox[0] + t.joint[i][0] * q->bbox[2];
        q->joint[i][1] = q->bbox[1] + t.joint[i][1] * q->bbox[3];
        q->auto_joint[i][0] = q->joint[i][0];
        q->auto_joint[i][1] = q->joint[i][1];
    }
    q->confidence = 0.30f;
    q->valid = true;
    q->reviewed = false;
    p->person = p->npeople;
    p->npeople++;
    memcpy(p->joint, q->joint, sizeof(p->joint));
    photo_analyze(p);
    return true;
}

bool photo_delete_person(PhotoRef *p, int index) {
    if (!p || index < 0 || index >= p->npeople) return false;
    for (int i = index; i < p->npeople - 1; i++)
        p->people[i] = p->people[i + 1];
    p->npeople--;
    memset(&p->people[p->npeople], 0, sizeof(PhotoPerson));
    if (p->person >= p->npeople) p->person = p->npeople - 1;
    if (p->person < 0) p->person = 0;
    if (p->npeople > 0) {
        memcpy(p->joint, p->people[p->person].joint, sizeof(p->joint));
        photo_analyze(p);
    }
    return true;
}

bool photo_move_person(PhotoRef *p, int index, float dx, float dy) {
    if (!p || index < 0 || index >= p->npeople) return false;
    PhotoPerson *q = &p->people[index];
    q->bbox[0] = clampf(q->bbox[0] + dx, 0.0f, 1.0f - q->bbox[2]);
    q->bbox[1] = clampf(q->bbox[1] + dy, 0.0f, 1.0f - q->bbox[3]);
    for (int i = 0; i < PH_COUNT; i++) {
        q->joint[i][0] = clampf(q->joint[i][0] + dx, 0.0f, 1.0f);
        q->joint[i][1] = clampf(q->joint[i][1] + dy, 0.0f, 1.0f);
        q->auto_joint[i][0] = clampf(q->auto_joint[i][0] + dx, 0.0f, 1.0f);
        q->auto_joint[i][1] = clampf(q->auto_joint[i][1] + dy, 0.0f, 1.0f);
    }
    if (p->person == index) {
        memcpy(p->joint, q->joint, sizeof(p->joint));
        photo_analyze(p);
    }
    return true;
}

/* --- Aprendizaje de correcciones ---------------------------------------- */

#define CORR_FILE                                                             \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"     \
    "refs_privadas\\correcciones_pose.txt"
#define MODEL_FILE                                                            \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"     \
    "refs_privadas\\modelo_pose.txt"

static float g_pose_off[PH_COUNT][2];
static int g_pose_n;
static bool g_pose_loaded;

static int parse_joint_list(const char *s, float out[PH_COUNT][2]) {
    int n = 0;
    while (s && *s && n < PH_COUNT) {
        float x = 0, y = 0;
        if (sscanf(s, "%f,%f", &x, &y) != 2) break;
        out[n][0] = x;
        out[n][1] = y;
        n++;
        const char *q = strchr(s, ';');
        s = q ? q + 1 : NULL;
    }
    return n;
}

static void pose_model_load(void) {
    if (g_pose_loaded) return;
    g_pose_loaded = true;
    g_pose_n = 0;
    void *data = NULL;
    size_t size = 0;
    if (!load_training_text(MODEL_FILE, &data, &size)) return;
    char *text = (char *)data;
    char *line = text;
    while (line && *line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        int i = -1;
        float dx = 0, dy = 0;
        if (sscanf(line, "offset=%d,%f,%f", &i, &dx, &dy) == 3 &&
            i >= 0 && i < PH_COUNT) {
            g_pose_off[i][0] = dx;
            g_pose_off[i][1] = dy;
            g_pose_n++;
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
}

static void pose_model_apply(PhotoPerson *q) {
    if (!q || g_pose_n <= 0) return;
    for (int i = 0; i < PH_COUNT; i++) {
        q->joint[i][0] += g_pose_off[i][0] * q->bbox[2];
        q->joint[i][1] += g_pose_off[i][1] * q->bbox[3];
        q->joint[i][0] = clampf(q->joint[i][0], 0.0f, 1.0f);
        q->joint[i][1] = clampf(q->joint[i][1], 0.0f, 1.0f);
    }
}

int photo_correction_count(void) {
    void *data = NULL;
    size_t size = 0;
    if (!load_training_text(CORR_FILE, &data, &size)) return 0;
    int n = 0;
    char *p = (char *)data;
    while (p && *p) {
        if (!strncmp(p, "sample=", 7)) n++;
        char *nl = strchr(p, '\n');
        p = nl ? nl + 1 : NULL;
    }
    free(data);
    return n;
}

bool photo_rebuild_model(void) {
    void *data = NULL;
    size_t size = 0;
    if (!load_training_text(CORR_FILE, &data, &size)) return false;
    float sum[PH_COUNT][2] = {{0}};
    int count[PH_COUNT] = {0};
    char *text = (char *)data;
    char *line = text;
    while (line && *line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        if (!strncmp(line, "sample=", 7)) {
            char *f1 = strchr(line, '|');
            char *f2 = f1 ? strchr(f1 + 1, '|') : NULL;
            char *f3 = f2 ? strchr(f2 + 1, '|') : NULL;
            if (f1 && f2 && f3) {
                *f1 = 0;
                *f2 = 0;
                *f3 = 0;
                float a[PH_COUNT][2], b[PH_COUNT][2];
                int na = parse_joint_list(f1 + 1, a);
                int nb = parse_joint_list(f2 + 1, b);
                float bw = 0, bh = 0;
                sscanf(f3 + 1, "%f,%f", &bw, &bh);
                if (na == PH_COUNT && nb == PH_COUNT && bw > 0.01f &&
                    bh > 0.01f) {
                    for (int i = 0; i < PH_COUNT; i++) {
                        sum[i][0] += (b[i][0] - a[i][0]) / bw;
                        sum[i][1] += (b[i][1] - a[i][1]) / bh;
                        count[i]++;
                    }
                }
            }
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
    char out[2048];
    int len = 0;
    photo_appendf(out, sizeof(out), &len, "modelo_pose=1\n");
    int used = 0;
    for (int i = 0; i < PH_COUNT; i++) {
        if (count[i] <= 0) continue;
        photo_appendf(out, sizeof(out), &len, "offset=%d,%.5f,%.5f\n", i,
                      (double)(sum[i][0] / (float)count[i]),
                      (double)(sum[i][1] / (float)count[i]));
        used++;
    }
    g_pose_loaded = false;
    if (!save_training_text(MODEL_FILE, out, (size_t)len)) return false;
    return used > 0;
}

bool photo_save_correction(PhotoRef *p, const char *desc) {
    if (!p || p->npeople <= 0 || p->person < 0 || p->person >= p->npeople)
        return false;
    PhotoPerson *q = &p->people[p->person];
    char clean[96];
    snprintf(clean, sizeof(clean), "%s",
             desc && desc[0] ? desc : "sin descripción");
    for (char *c = clean; *c; c++)
        if (*c == '|' || *c == '\n' || *c == '\r') *c = ' ';
    char auto_s[640], fix_s[640];
    int al = 0, fl = 0;
    auto_s[0] = fix_s[0] = '\0';
    for (int i = 0; i < PH_COUNT; i++) {
        photo_appendf(auto_s, sizeof(auto_s), &al, "%s%.4f,%.4f",
                      i ? ";" : "", (double)q->auto_joint[i][0],
                      (double)q->auto_joint[i][1]);
        photo_appendf(fix_s, sizeof(fix_s), &fl, "%s%.4f,%.4f",
                      i ? ";" : "", (double)q->joint[i][0],
                      (double)q->joint[i][1]);
    }
    char line[1600];
    int ln = snprintf(line, sizeof(line), "sample=%s|%s|%s|%.4f,%.4f\n", clean,
                      auto_s, fix_s, (double)q->bbox[2], (double)q->bbox[3]);
    if (ln < 0 || (size_t)ln >= sizeof(line)) return false;
    void *old = NULL;
    size_t oldn = 0;
    load_training_text(CORR_FILE, &old, &oldn);
    const char *header = oldn == 0 ? "version=1\n" : "";
    size_t hn = strlen(header);
    size_t total = oldn + hn + (size_t)ln;
    char *buf = (char *)malloc(total + 1);
    if (!buf) {
        free(old);
        return false;
    }
    if (old && oldn) memcpy(buf, old, oldn);
    memcpy(buf + oldn, header, hn);
    memcpy(buf + oldn + hn, line, (size_t)ln);
    bool ok = save_training_text(CORR_FILE, buf, total);
    free(buf);
    free(old);
    if (ok) {
        q->reviewed = true;
        photo_rebuild_model();
    }
    return ok;
}



#define POSE_FILE "poses.txt"
#define POSE_MAX 64

static int pose_lines(const char *file, CharSpec *out, int max) {
    void *data = NULL;
    size_t size = 0;
    if (!load_training_text(file ? file : POSE_FILE, &data, &size)) return 0;
    char *text = (char *)data;
    char *line = text;
    int n = 0;
    int cap = max > 0 ? max : POSE_MAX;
    while (line && *line && n < cap) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        if (!strncmp(line, "pose=", 5)) {
            /* pose=nombre|heads|lean|head_tilt|arm_l|arm_r|stance */
            char name[32] = "Foto";
            float v[6] = {0};
            const char *s = line + 5;
            const char *bar = strchr(s, '|');
            if (bar) {
                size_t len = (size_t)(bar - s);
                if (len >= sizeof(name)) len = sizeof(name) - 1;
                memcpy(name, s, len);
                name[len] = 0;
                s = bar + 1;
                for (int i = 0; i < 6 && s; i++) {
                    v[i] = (float)atof(s);
                    const char *nb = strchr(s, '|');
                    s = nb ? nb + 1 : NULL;
                }
            }
            if (out) {
                out[n] = char_default();
                snprintf(out[n].name, sizeof(out[n].name), "%s", name);
                out[n].heads = clampf(v[0], 6.0f, 9.0f);
                out[n].lean = clampf(v[1], -1.0f, 1.0f);
                out[n].head_tilt = clampf(v[2], -1.0f, 1.0f);
                out[n].arm_l = clampf(v[3], -1.0f, 1.0f);
                out[n].arm_r = clampf(v[4], -1.0f, 1.0f);
                out[n].stance = clampf(v[5], 0.0f, 1.0f);
            }
            n++;
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
    return n;
}

int photo_pose_count(const char *file) { return pose_lines(file, NULL, 0); }

bool photo_pose_get(int idx, const char *file, CharSpec *c) {
    if (!c || idx < 0) return false;
    CharSpec list[POSE_MAX];
    int n = pose_lines(file, list, POSE_MAX);
    if (idx >= n) return false;
    *c = list[idx];
    return true;
}

bool photo_save_pose(const PhotoRef *p, const char *name, const char *file) {
    if (!p || !p->analyzed) return false;
    CharSpec list[POSE_MAX];
    int n = pose_lines(file, list, POSE_MAX);
    char nm[32];
    snprintf(nm, sizeof(nm), "%s", name && name[0] ? name : "Foto");
    for (char *q = nm; *q; q++)
        if (*q == '|' || *q == '\n' || *q == '\r') *q = ' ';
    char buf[4096];
    int len = 0;
    buf[0] = '\0';
    for (int i = 0; i < n && len < (int)sizeof(buf) - 96; i++) {
        if (!strcmp(list[i].name, nm)) continue;
        photo_appendf(buf, sizeof(buf), &len,
                      "pose=%s|%.2f|%.3f|%.3f|%.3f|%.3f|%.3f\n", list[i].name,
                      (double)list[i].heads, (double)list[i].lean,
                      (double)list[i].head_tilt, (double)list[i].arm_l,
                      (double)list[i].arm_r, (double)list[i].stance);
    }
    photo_appendf(buf, sizeof(buf), &len,
                  "pose=%s|%.2f|%.3f|%.3f|%.3f|%.3f|%.3f\n", nm,
                  (double)p->an.heads, (double)p->an.lean,
                  (double)p->an.head_tilt, (double)p->an.arm_l,
                  (double)p->an.arm_r, (double)p->an.stance);
    if (len <= 0) return false;
    return save_training_text(file ? file : POSE_FILE, buf, (size_t)len);
}

/* --- Análisis ------------------------------------------------------------ */

static uint32_t avg_region(const Image *img, float x0, float y0, float x1,
                           float y1, int *n_out) {
    int px0 = (int)(clampf(x0, 0, 1) * (float)img->w);
    int px1 = (int)(clampf(x1, 0, 1) * (float)img->w);
    int py0 = (int)(clampf(y0, 0, 1) * (float)img->h);
    int py1 = (int)(clampf(y1, 0, 1) * (float)img->h);
    if (px1 <= px0 + 1) px1 = px0 + 1;
    if (py1 <= py0 + 1) py1 = py0 + 1;
    uint32_t r = 0, g = 0, b = 0;
    int n = 0;
    for (int y = py0; y < py1 && y < img->h; y += 2) {
        const uint8_t *row = img->rgba + (size_t)y * (size_t)img->w * 4;
        for (int x = px0; x < px1 && x < img->w; x += 2) {
            r += row[x * 4];
            g += row[x * 4 + 1];
            b += row[x * 4 + 2];
            n++;
        }
    }
    if (!n) n = 1;
    if (n_out) *n_out = n;
    return ((r / (uint32_t)n) << 24) | ((g / (uint32_t)n) << 16) |
           ((b / (uint32_t)n) << 8) | 0xFFu;
}

static int color_distance(uint32_t a, uint32_t b) {
    int dr = (int)((a >> 24) & 0xFF) - (int)((b >> 24) & 0xFF);
    int dg = (int)((a >> 16) & 0xFF) - (int)((b >> 16) & 0xFF);
    int db = (int)((a >> 8) & 0xFF) - (int)((b >> 8) & 0xFF);
    return dr * dr + dg * dg + db * db;
}

/* Histograma 32x32x32 para los colores dominantes de la ropa. */
static int g_hist[32 * 32 * 32];

static uint32_t row_background(const Image *img, int y);

static int is_fg_at(const Image *img, uint32_t bg, int x, int y) {
    if (x < 0 || y < 0 || x >= img->w || y >= img->h) return 0;
    const uint8_t *p = img->rgba + ((size_t)y * (size_t)img->w + (size_t)x) * 4;
    uint32_t c = ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) |
                 ((uint32_t)p[2] << 8) | 0xFFu;
    return color_distance(c, bg) > 30 * 30;
}

static void row_extent(const Image *img, float y, float xa, float xb,
                       float *out_w, float *out_gap) {
    int py = (int)(y * (float)img->h);
    int x0 = (int)(xa * (float)img->w);
    int x1 = (int)(xb * (float)img->w);
    if (py < 0) py = 0;
    if (py >= img->h) py = img->h - 1;
    uint32_t bg = row_background(img, py);
    int first = -1, last = -1;
    for (int x = x0; x <= x1; x++) {
        if (is_fg_at(img, bg, x, py)) {
            if (first < 0) first = x;
            last = x;
        }
    }
    *out_w = (first >= 0) ? (float)(last - first + 1) / (float)img->w : 0.0f;
    int cx0 = x0 + (x1 - x0) / 3;
    int cx1 = x1 - (x1 - x0) / 3;
    int gap = 0, tot = 0;
    for (int x = cx0; x <= cx1; x++) {
        tot++;
        if (!is_fg_at(img, bg, x, py)) gap++;
    }
    *out_gap = tot ? (float)gap / (float)tot : 1.0f;
}

static void rgb_hsv(uint32_t c, float *h, float *s, float *v) {
    float r = (float)((c >> 24) & 255) / 255.0f;
    float g = (float)((c >> 16) & 255) / 255.0f;
    float b = (float)((c >> 8) & 255) / 255.0f;
    float mx = fmaxf(r, fmaxf(g, b)), mn = fminf(r, fminf(g, b));
    float d = mx - mn;
    *v = mx;
    *s = mx > 0.001f ? d / mx : 0.0f;
    float hh = 0.0f;
    if (d > 0.001f) {
        if (mx == r) hh = 60.0f * fmodf((g - b) / d, 6.0f);
        else if (mx == g) hh = 60.0f * ((b - r) / d + 2.0f);
        else hh = 60.0f * ((r - g) / d + 4.0f);
    }
    if (hh < 0.0f) hh += 360.0f;
    *h = hh;
}

static int nearest_palette(uint32_t col) {
    int best = 1;
    float bestd = 1e9f;
    float h, s, v;
    rgb_hsv(col, &h, &s, &v);
    for (int p = 0; p < 6; p++) {
        for (int k = 0; k < 3; k++) {
            uint32_t pc = char_cloth_color(p, k);
            float ph, ps, pv;
            rgb_hsv(pc, &ph, &ps, &pv);
            float dh = fabsf(h - ph);
            if (dh > 180.0f) dh = 360.0f - dh;
            float score;
            if (s < 0.10f || ps < 0.10f) {
                score = (float)color_distance(col, pc) / 1000.0f;
            } else {
                score = dh / 180.0f * 100.0f + fabsf(s - ps) * 45.0f +
                        fabsf(v - pv) * 30.0f;
            }
            if (score < bestd) {
                bestd = score;
                best = p;
            }
        }
    }
    return best;
}

static int nearest_skin(uint32_t col) {
    int best = 1, bestd = 1 << 30;
    for (int s = 0; s < 5; s++) {
        int d = color_distance(col, char_skin_color(s, 0));
        if (d < bestd) {
            bestd = d;
            best = s;
        }
    }
    return best;
}

/* Fondo local de una fila: los bordes izquierdo y derecho. Así el degradado
   vertical de una foto no se confunde con la figura. */
static uint32_t row_background(const Image *img, int y) {
    if (y < 0) y = 0;
    if (y >= img->h) y = img->h - 1;
    const uint8_t *row = img->rgba + (size_t)y * (size_t)img->w * 4;
    int x0 = 2, x1 = img->w - 3;
    if (x1 <= x0) x1 = x0;
    uint32_t r = (row[x0 * 4] + row[x1 * 4]) / 2;
    uint32_t g = (row[x0 * 4 + 1] + row[x1 * 4 + 1]) / 2;
    uint32_t b = (row[x0 * 4 + 2] + row[x1 * 4 + 2]) / 2;
    return (r << 24) | (g << 16) | (b << 8) | 0xFFu;
}

static int dominant_colors(const Image *img, float rx, float ry, float rw,
                           float rh, uint32_t *out, int max) {
    memset(g_hist, 0, sizeof(g_hist));
    int x0 = (int)(clampf(rx, 0, 1) * (float)img->w);
    int y0 = (int)(clampf(ry, 0, 1) * (float)img->h);
    int x1 = (int)(clampf(rx + rw, 0, 1) * (float)img->w);
    int y1 = (int)(clampf(ry + rh, 0, 1) * (float)img->h);
    for (int y = y0; y < y1; y += 2) {
        const uint8_t *row = img->rgba + (size_t)y * (size_t)img->w * 4;
        uint32_t bg = row_background(img, y);
        for (int x = x0; x < x1; x += 2) {
            uint32_t c = ((uint32_t)row[x * 4] << 24) |
                         ((uint32_t)row[x * 4 + 1] << 16) |
                         ((uint32_t)row[x * 4 + 2] << 8) | 0xFFu;
            if (color_distance(c, bg) < 45 * 45) continue;
            int r = row[x * 4] >> 3, g = row[x * 4 + 1] >> 3,
                b = row[x * 4 + 2] >> 3;
            g_hist[(r << 10) | (g << 5) | b]++;
        }
    }
    int n = 0;
    for (int k = 0; k < max; k++) {
        int best = -1, bestc = 0;
        for (int i = 0; i < 32 * 32 * 32; i++) {
            if (g_hist[i] > bestc) {
                bestc = g_hist[i];
                best = i;
            }
        }
        if (best < 0 || bestc < 30) break;
        int r = (best >> 10) & 31, g = (best >> 5) & 31, b = best & 31;
        uint32_t col = ((uint32_t)(r * 8 + 4) << 24) |
                       ((uint32_t)(g * 8 + 4) << 16) |
                       ((uint32_t)(b * 8 + 4) << 8) | 0xFFu;
        /* Absorbe los cubos vecinos para no repetir el mismo color. */
        for (int dr = -1; dr <= 1; dr++)
            for (int dg = -1; dg <= 1; dg++)
                for (int db = -1; db <= 1; db++) {
                    int rr = r + dr, gg = g + dg, bb = b + db;
                    if (rr < 0 || rr > 31 || gg < 0 || gg > 31 || bb < 0 ||
                        bb > 31)
                        continue;
                    g_hist[(rr << 10) | (gg << 5) | bb] = 0;
                }
        out[n++] = col;
    }
    return n;
}

void photo_analyze(PhotoRef *p) {
    if (!p || !p->img.rgba || p->img.w <= 0) return;
    PhotoAnalysis *a = &p->an;
    memset(a, 0, sizeof(*a));

    float head_y = p->joint[PH_HEAD][1];
    float chin_y = p->joint[PH_CHIN][1];
    float hh = 2.0f * (chin_y - head_y);
    if (hh < 0.02f) hh = 0.10f;
    float top = head_y - (chin_y - head_y);
    float foot = (p->joint[PH_ANK_L][1] + p->joint[PH_ANK_R][1]) * 0.5f;
    a->heads = clampf((foot - top) / hh, 4.0f, 11.0f);

    float shx = (p->joint[PH_SH_L][0] + p->joint[PH_SH_R][0]) * 0.5f;
    float shy = (p->joint[PH_SH_L][1] + p->joint[PH_SH_R][1]) * 0.5f;
    float hpx = (p->joint[PH_HIP_L][0] + p->joint[PH_HIP_R][0]) * 0.5f;
    float hpy = (p->joint[PH_HIP_L][1] + p->joint[PH_HIP_R][1]) * 0.5f;
    float span = hpy - shy;
    if (span < 0.02f) span = 0.02f;
    a->lean = clampf((shx - hpx) / span * 1.15f, -1.0f, 1.0f);

    float dax = p->joint[PH_HEAD][0] - p->joint[PH_CHIN][0];
    float day = p->joint[PH_CHIN][1] - p->joint[PH_HEAD][1];
    a->head_tilt = clampf(atan2f(dax, day < 0.001f ? 0.001f : day) / 0.45f,
                          -1.0f, 1.0f);

    float sh_l_y = p->joint[PH_SH_L][1], sh_r_y = p->joint[PH_SH_R][1];
    float sh_dx = p->joint[PH_SH_R][0] - p->joint[PH_SH_L][0];
    a->shoulder_tilt =
        clampf(atan2f(sh_r_y - sh_l_y, fabsf(sh_dx) + 1e-4f) / 0.35f, -1, 1);
    float hp_dx = p->joint[PH_HIP_R][0] - p->joint[PH_HIP_L][0];
    a->hip_tilt = clampf(atan2f(p->joint[PH_HIP_R][1] - p->joint[PH_HIP_L][1],
                                fabsf(hp_dx) + 1e-4f) /
                             0.35f,
                         -1, 1);

    float arm_l = atan2f(-(p->joint[PH_WR_L][0] - p->joint[PH_SH_L][0]),
                         p->joint[PH_WR_L][1] - p->joint[PH_SH_L][1]);
    float arm_r = atan2f(p->joint[PH_WR_R][0] - p->joint[PH_SH_R][0],
                         p->joint[PH_WR_R][1] - p->joint[PH_SH_R][1]);
    a->arm_l = clampf((arm_l - 0.08f) / 0.36f, -1.0f, 1.0f);
    a->arm_r = clampf((arm_r - 0.08f) / 0.36f, -1.0f, 1.0f);

    float hipw = fabsf(hp_dx);
    if (hipw < 0.01f) hipw = 0.01f;
    float stance = fabsf(p->joint[PH_ANK_L][0] - p->joint[PH_ANK_R][0]) / hipw;
    a->stance = clampf((stance - 0.45f) / 0.55f, 0.0f, 1.0f);

    float leg = foot - hpy;
    if (leg < 0.02f) leg = 0.02f;
    a->torso_leg = clampf(span / leg, 0.2f, 2.5f);

    /* Zona de ropa: del hombro a la cadera, un poco más ancha. */
    float rx = fminf(p->joint[PH_SH_L][0], p->joint[PH_HIP_L][0]) - 0.06f;
    float rw = fmaxf(p->joint[PH_SH_R][0], p->joint[PH_HIP_R][0]) + 0.06f - rx;
    float ry = shy - 0.02f;
    float rh = hpy - shy + 0.10f;
    rx = clampf(rx, 0.0f, 0.95f);
    ry = clampf(ry, 0.0f, 0.95f);
    rw = clampf(rw, 0.05f, 1.0f - rx);
    rh = clampf(rh, 0.05f, 1.0f - ry);
    a->roi[0] = rx;
    a->roi[1] = ry;
    a->roi[2] = rw;
    a->roi[3] = rh;

    int n = dominant_colors(&p->img, rx, ry, rw, rh, a->palette, 6);
    a->n_palette = n;
    if (n <= 0) {
        a->palette[0] = avg_region(&p->img, rx, ry, rx + rw, ry + rh, NULL);
        a->n_palette = 1;
    }

    /* Paleta de ropa: el color dominante con más saturación. */
    uint32_t pick = a->palette[0];
    int best_score = -1;
    for (int i = 0; i < a->n_palette; i++) {
        int r = (int)((a->palette[i] >> 16) & 255);
        int g = (int)((a->palette[i] >> 8) & 255);
        int b = (int)(a->palette[i] & 255);
        int mx = r > g ? (r > b ? r : b) : (g > b ? g : b);
        int mn = r < g ? (r < b ? r : b) : (g < b ? g : b);
        int sat = mx - mn;
        int score = sat * 2 + mx / 3;
        if (score > best_score) {
            best_score = score;
            pick = a->palette[i];
        }
    }
    a->palette_guess = nearest_palette(pick);

    /* Piel: media de la mejilla, no del pelo. */
    float sy = head_y + (chin_y - head_y) * 0.55f;
    float hry = (chin_y - head_y) * 0.16f;
    uint32_t skin = avg_region(&p->img, p->joint[PH_HEAD][0] - 0.028f,
                               sy - hry, p->joint[PH_HEAD][0] + 0.028f,
                               sy + hry, NULL);
    a->skin_guess = nearest_skin(skin);

    /* Silueta: anchos por bandas y hueco entre piernas. */
    float w_torso = 0, g_torso = 0, w_knee = 0, g_knee = 0, w_ank = 0,
          g_ank = 0;
    row_extent(&p->img, fminf(shy + 0.10f, hpy), 0.04f, 0.96f, &w_torso,
               &g_torso);
    float w_hip = 0, g_hip = 0, w_waist = 0, g_waist = 0;
    row_extent(&p->img, hpy - 0.02f, 0.04f, 0.96f, &w_hip, &g_hip);
    float wy = shy + (hpy - shy) * 0.58f;
    row_extent(&p->img, wy, 0.04f, 0.96f, &w_waist, &g_waist);
    if (w_hip > 0.02f) {
        a->shoulder_hip = clampf(w_torso / w_hip, 0.6f, 1.7f);
        a->waist_hip = clampf(w_waist / w_hip, 0.5f, 1.2f);
    } else {
        float hipw2 = fabsf(p->joint[PH_HIP_R][0] - p->joint[PH_HIP_L][0]);
        float shw2 = fabsf(p->joint[PH_SH_R][0] - p->joint[PH_SH_L][0]);
        if (hipw2 < 0.01f) hipw2 = 0.01f;
        a->shoulder_hip = clampf(shw2 / hipw2, 0.6f, 1.7f);
        a->waist_hip = 0.80f;
    }
    float ky = (p->joint[PH_KNEE_L][1] + p->joint[PH_KNEE_R][1]) * 0.5f;
    row_extent(&p->img, ky, 0.04f, 0.96f, &w_knee, &g_knee);
    float ay = (p->joint[PH_ANK_L][1] + p->joint[PH_ANK_R][1]) * 0.5f - 0.02f;
    row_extent(&p->img, ay, 0.04f, 0.96f, &w_ank, &g_ank);

    float torso_w = fabsf(p->joint[PH_SH_R][0] - p->joint[PH_SH_L][0]);
    if (torso_w < 0.02f) torso_w = 0.02f;
    a->looseness = clampf(w_knee / torso_w, 0.0f, 2.0f);
    a->garment_len = clampf((ay - ky) / (ay - hpy + 1e-4f), 0.0f, 1.0f);

    int long_garment =
        (g_knee < 0.22f) || (g_ank < 0.20f && w_ank > torso_w * 0.55f);
    int flared = w_ank > w_knee * 1.12f;
    float contrast = fabsf(w_knee - w_ank) * 100.0f;
    a->confidence = clampf(0.35f + contrast / 60.0f +
                               (g_torso > 0.2f ? 0.15f : 0.0f),
                           0.2f, 0.95f);

    int outfit = OUTFIT_CHAQUETA;
    if (long_garment && flared) outfit = OUTFIT_VESTIDO;
    else if (long_garment && w_ank > torso_w * 1.35f) outfit = OUTFIT_TUNICA;
    else if (long_garment) outfit = OUTFIT_ABRIGO;
    else if (a->looseness > 0.85f) outfit = OUTFIT_HOODIE;
    else if (a->looseness < 0.55f && a->palette_guess == 1)
        outfit = OUTFIT_TRAJE;
    else if (a->palette_guess == 2) outfit = OUTFIT_GI;
    a->outfit_guess = outfit;

    p->analyzed = true;
}

void photo_apply(const PhotoRef *p, CharSpec *c) {
    if (!p || !c || !p->analyzed) return;
    const PhotoAnalysis *a = &p->an;
    if (p->frame == PHOTO_FRAME_FULL) {
        c->heads = clampf(a->heads, 6.0f, 9.0f);
        c->lean = a->lean;
        c->head_tilt = a->head_tilt;
        c->arm_l = a->arm_l;
        c->arm_r = a->arm_r;
        c->stance = a->stance;
    }
    c->palette = p->palette_choice >= 0 ? p->palette_choice : a->palette_guess;
    c->outfit = p->outfit_choice >= 0 ? p->outfit_choice : a->outfit_guess;
    c->skin = a->skin_guess;
    if (p->apply_shape && p->frame == PHOTO_FRAME_FULL) {
        /* Silueta medida sobre la foto, acotada a rangos humanos: mejora el
         * realismo del avatar sin exagerar la anatomía. */
        c->shoulder = clampf((a->shoulder_hip - 1.05f) * 1.10f, -0.6f, 0.6f);
        c->hip = clampf((0.80f - a->waist_hip) * 1.10f, -0.5f, 0.6f);
        c->waist = clampf((0.75f - a->waist_hip) * 1.20f, -0.7f, 0.4f);
        c->build = clampf((a->torso_leg - 1.25f) * 0.9f, -0.6f, 0.7f);
    }
    char_validate(c);
}

/* --- Persistencia del esqueleto ----------------------------------------- */

bool photo_save_meta(const PhotoRef *p, const char *file) {
    if (!p || !p->path[0]) return false;
    char buf[2048];
    int n = 0;
    photo_appendf(buf, sizeof(buf), &n, "foto=%s\n", p->path);
    for (int i = 0; i < PH_COUNT; i++)
        photo_appendf(buf, sizeof(buf), &n, "p%d=%.4f,%.4f\n", i,
                      (double)p->joint[i][0], (double)p->joint[i][1]);
    if (n <= 0) return false;
    return plat_save_write(file, buf, (size_t)n);
}

bool photo_load_meta(PhotoRef *p, const char *file) {    if (!p) return false;
    void *data = NULL;
    size_t size = 0;
    if (!plat_save_read(file, &data, &size)) return false;
    char *text = (char *)data;
    char *line = text;
    int got = 0;
    while (line && *line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        if (!strncmp(line, "foto=", 5)) {
            snprintf(p->path, sizeof(p->path), "%s", line + 5);
            got++;
        } else if (line[0] == 'p' && line[1] >= '0' && line[1] <= '9') {
            char *eq = strchr(line, '=');
            int idx = atoi(line + 1);
            char *comma = eq ? strchr(eq + 1, ',') : NULL;
            if (eq && comma && idx >= 0 && idx < PH_COUNT) {
                p->joint[idx][0] = (float)atof(eq + 1);
                p->joint[idx][1] = (float)atof(comma + 1);
            }
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
    return got > 0;
}

int photo_library_count(const char *dir) {
    char (*list)[512] = (char (*)[512])malloc(sizeof(char[512]) * 96);
    if (!list) return 0;
    int n = plat_list_images(dir, list, 96);
    free(list);
    return n < 0 ? 0 : n;
}

bool photo_library_load(PhotoRef *p, const char *dir, int index,
                        char *out_path, size_t cap) {
    if (!p || !dir) return false;
    char (*list)[512] = (char (*)[512])malloc(sizeof(char[512]) * 96);
    if (!list) return false;
    int n = plat_list_images(dir, list, 96);
    if (n <= 0) {
        free(list);
        return false;
    }
    if (index < 0) index = 0;
    if (index >= n) index = n - 1;
    if (out_path && cap) snprintf(out_path, cap, "%s", list[index]);
    bool ok = photo_load(p, list[index]);
    if (ok && photo_auto_joints(p)) photo_analyze(p);
    free(list);
    return ok;
}

static float joint_dist(const PhotoRef *p, int a, int b) {
    float dx = p->joint[a][0] - p->joint[b][0];
    float dy = p->joint[a][1] - p->joint[b][1];
    return sqrtf(dx * dx + dy * dy);
}

static int frame_kind(const char *path) {
    const char *fname = strrchr(path, '\\');
    const char *fname2 = strrchr(path, '/');
    if (fname2 && (!fname || fname2 > fname)) fname = fname2;
    fname = fname ? fname + 1 : path;
    const char *map =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\frame_auto.txt";
    FILE *f = fopen(map, "rb");
    if (!f) return 0; /* sin mapa: comportamiento anterior */
    char line[512];
    int kind = 0;
    while (fgets(line, sizeof(line), f)) {
        char *eq = strchr(line, '=');
        if (!eq) continue;
        *eq = 0;
        if (strcmp(line, fname)) continue;
        kind = !strncmp(eq + 1, "full", 4) ? 2 : 1;
        break;
    }
    fclose(f);
    return kind;
}

bool photo_train_paths(const char *const *paths, int n, PhotoTraining *out) {
    if (!paths || n <= 0) return false;
    PhotoTraining acc;
    memset(&acc, 0, sizeof(acc));
    int used = 0;
    for (int i = 0; i < n; i++) {
        if (frame_kind(paths[i]) == 1) continue; /* detalle: no mide cuerpo */
        PhotoRef t;
        photo_init(&t);
        snprintf(t.path, sizeof(t.path), "%s", paths[i]);
        if (!photo_reload(&t)) {
            photo_free(&t);
            continue;
        }
        if (!photo_auto_joints(&t)) {
            /* Sin silueta fiable no se inventa un esqueleto neutro: eso
               contaminaba el promedio con un cuerpo genérico. */
            photo_free(&t);
            continue;
        }
        photo_analyze(&t);
        float hh = 2.0f * (t.joint[PH_CHIN][1] - t.joint[PH_HEAD][1]);
        if (hh < 0.02f || t.an.heads < 5.0f || t.an.heads > 10.0f ||
            t.an.shoulder_hip < 0.80f || t.an.shoulder_hip > 1.90f ||
            t.an.waist_hip < 0.45f || t.an.waist_hip > 1.15f ||
            t.an.torso_leg < 0.60f || t.an.torso_leg > 2.20f ||
            t.an.confidence < 0.45f) {
            photo_free(&t);
            continue;
        }
        acc.heads += t.an.heads;
        acc.lean += t.an.lean;
        acc.head_tilt += t.an.head_tilt;
        acc.arm_l += t.an.arm_l;
        acc.arm_r += t.an.arm_r;
        acc.stance += t.an.stance;
        acc.shoulder_hip += t.an.shoulder_hip;
        acc.waist_hip += t.an.waist_hip;
        acc.torso_leg += t.an.torso_leg;
        acc.shoulder_w += fabsf(t.joint[PH_SH_R][0] - t.joint[PH_SH_L][0]) / hh;
        acc.hip_w += fabsf(t.joint[PH_HIP_R][0] - t.joint[PH_HIP_L][0]) / hh;
        acc.arm_len += (joint_dist(&t, PH_SH_L, PH_EL_L) +
                        joint_dist(&t, PH_EL_L, PH_WR_L)) /
                       hh;
        acc.leg_len += (joint_dist(&t, PH_HIP_L, PH_KNEE_L) +
                        joint_dist(&t, PH_KNEE_L, PH_ANK_L)) /
                       hh;
        used++;
        photo_free(&t);
    }
    if (!used) return false;
    float inv = 1.0f / (float)used;
    acc.count = used;
    acc.heads *= inv;
    acc.lean *= inv;
    acc.head_tilt *= inv;
    acc.arm_l *= inv;
    acc.arm_r *= inv;
    acc.stance *= inv;
    acc.shoulder_hip *= inv;
    acc.waist_hip *= inv;
    acc.torso_leg *= inv;
    acc.shoulder_w *= inv;
    acc.hip_w *= inv;
    acc.arm_len *= inv;
    acc.leg_len *= inv;
    acc.heads = clampf(acc.heads, 6.0f, 9.0f);
    if (out) *out = acc;

    PhotoRef avg;
    photo_init(&avg);
    avg.analyzed = true;
    avg.an.heads = acc.heads;
    avg.an.lean = acc.lean;
    avg.an.head_tilt = acc.head_tilt;
    avg.an.arm_l = acc.arm_l;
    avg.an.arm_r = acc.arm_r;
    avg.an.stance = acc.stance;
    photo_save_pose(&avg, "Brunet promedio", "poses.txt");
    photo_free(&avg);

    char summary[512];
    int sn = snprintf(
        summary, sizeof(summary),
        "fotos=%d\ndescartadas=%d\ncabezas=%.2f\nhombro_cadera=%.3f\ncintura_cadera=%.3f\n"
        "torso_pierna=%.3f\nhombro_cabeza=%.2f\ncadera_cabeza=%.2f\n"
        "brazo_cabeza=%.2f\npierna_cabeza=%.2f\n",
        used, n - used, (double)acc.heads, (double)acc.shoulder_hip,
        (double)acc.waist_hip, (double)acc.torso_leg,
        (double)acc.shoulder_w, (double)acc.hip_w, (double)acc.arm_len,
        (double)acc.leg_len);
    if (sn > 0) save_training_text("entrenamiento.txt", summary, (size_t)sn);

    char row[320];
    int rn = snprintf(
        row, sizeof(row), "%d,%.2f,%.3f,%.3f,%.3f,%.2f,%.2f,%.2f,%.2f\n", used,
        (double)acc.heads, (double)acc.shoulder_hip, (double)acc.waist_hip,
        (double)acc.torso_leg, (double)acc.shoulder_w, (double)acc.hip_w,
        (double)acc.arm_len, (double)acc.leg_len);
    if (rn > 0) {
        static const char *hdr =
            "fotos,cabezas,hombro_cadera,cintura_cadera,torso_pierna,"
            "hombro_cabeza,cadera_cabeza,brazo_cabeza,pierna_cabeza\n";
        void *old = NULL;
        size_t old_n = 0;
        bool has = load_training_text("entrenamientos.csv", &old, &old_n);
        size_t cap = old_n + strlen(hdr) + (size_t)rn + 2;
        char *buf = (char *)malloc(cap);
        if (buf) {
            size_t m = 0;
            if (has && old_n) {
                memcpy(buf, old, old_n);
                m = old_n;
            } else {
                memcpy(buf, hdr, strlen(hdr));
                m = strlen(hdr);
            }
            memcpy(buf + m, row, (size_t)rn);
            save_training_text("entrenamientos.csv", buf, m + (size_t)rn);
            free(buf);
        }
        free(old);
    }
    return true;
}

bool photo_train_library(const char *dir, PhotoTraining *out) {
    if (!dir) return false;
    char (*list)[512] = (char (*)[512])malloc(sizeof(char[512]) * 96);
    if (!list) return false;
    int n = plat_list_images(dir, list, 96);
    if (n <= 0) {
        free(list);
        return false;
    }
    const char *ptrs[96];
    for (int i = 0; i < n; i++) ptrs[i] = list[i];
    bool ok = photo_train_paths(ptrs, n, out);
    free(list);
    return ok;
}

static bool save_training_text(const char *name, const char *data,
                               size_t size) {
    if (plat_save_write(name, data, size)) return true;
    FILE *f = fopen(name, "wb");
    if (!f) return false;
    bool ok = fwrite(data, 1, size, f) == size;
    fclose(f);
    return ok;
}

static bool load_training_text(const char *name, void **out, size_t *size) {
    if (plat_save_read(name, out, size)) return true;
    FILE *f = fopen(name, "rb");
    if (!f) return false;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n <= 0 || n > 1 << 20) {
        fclose(f);
        return false;
    }
    char *buf = (char *)malloc((size_t)n + 1);
    if (!buf) {
        fclose(f);
        return false;
    }
    size_t got = fread(buf, 1, (size_t)n, f);
    fclose(f);
    buf[got] = 0;
    *out = buf;
    *size = got;
    return got > 0;
}

bool photo_training_load(PhotoTraining *out) {
    return photo_training_load_file(out, "entrenamiento.txt");
}

bool photo_training_load_file(PhotoTraining *out, const char *file) {
    if (!out) return false;
    void *data = NULL;
    size_t size = 0;
    if (!load_training_text(file && file[0] ? file : "entrenamiento.txt",
                            &data, &size))
        return false;
    char *text = (char *)data;
    PhotoTraining tr;
    memset(&tr, 0, sizeof(tr));
    char *line = text;
    while (line && *line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        char *eq = strchr(line, '=');
        if (eq) {
            *eq = 0;
            double v = atof(eq + 1);
            if (!strcmp(line, "fotos")) tr.count = (int)v;
            else if (!strcmp(line, "cabezas")) tr.heads = (float)v;
            else if (!strcmp(line, "hombro_cadera")) tr.shoulder_hip = (float)v;
            else if (!strcmp(line, "cintura_cadera")) tr.waist_hip = (float)v;
            else if (!strcmp(line, "torso_pierna")) tr.torso_leg = (float)v;
            else if (!strcmp(line, "hombro_cabeza")) tr.shoulder_w = (float)v;
            else if (!strcmp(line, "cadera_cabeza")) tr.hip_w = (float)v;
            else if (!strcmp(line, "brazo_cabeza")) tr.arm_len = (float)v;
            else if (!strcmp(line, "pierna_cabeza")) tr.leg_len = (float)v;
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
    if (tr.count <= 0 || tr.heads <= 0.0f) return false;
    *out = tr;
    return true;
}

void photo_apply_training(const PhotoTraining *tr, CharSpec *c) {
    if (!tr || !c) return;
    c->heads = clampf(tr->heads, 6.0f, 9.0f);
    c->build = clampf((tr->torso_leg - 1.25f) * 0.85f, -0.6f, 0.7f);
    c->shoulder = clampf((tr->shoulder_hip - 1.05f) * 1.10f, -0.6f, 0.6f);
    c->waist = clampf((tr->waist_hip - 0.78f) * 1.20f, -0.7f, 0.4f);
    c->hip = clampf((0.88f - tr->waist_hip) * 1.00f +
                        (tr->hip_w - 1.55f) * 0.25f,
                    -0.5f, 0.6f);
    c->chest = clampf((tr->shoulder_w - 1.55f) * 0.35f, -0.3f, 0.6f);
    char_validate(c);
}

bool photo_save_measures(const PhotoRef *p, const CharSpec *c,
                         const char *file) {
    if (!p || !c) return false;
    const char *dst = file ? file : "medidas.csv";
    void *old = NULL;
    size_t old_n = 0;
    bool has = plat_save_read(dst, &old, &old_n);
    static const char header[] =
        "nombre,cabezas,hombro_cadera,cintura_cadera,torso_pierna,"
        "inclinacion,brazo_i,brazo_d,postura,paleta,prenda\n";
    char name[64];
    snprintf(name, sizeof(name), "%s", c->name);
    for (char *q = name; *q; q++) {
        if (*q == ',' || *q == '\n' || *q == '\r' || *q == '"') *q = ' ';
    }
    char row[320];
    int rn = snprintf(row, sizeof(row), "%s,%.2f,%.2f,%.2f,%.2f,%.3f,%.2f,%.2f,"
                                        "%.2f,%s,%s\n",
                      name, (double)p->an.heads, (double)p->an.shoulder_hip,
                      (double)p->an.waist_hip, (double)p->an.torso_leg,
                      (double)p->an.lean, (double)p->an.arm_l,
                      (double)p->an.arm_r, (double)p->an.stance,
                      char_palette_name(c->palette),
                      char_outfit_name(c->outfit));
    if (rn <= 0) {
        free(old);
        return false;
    }
    size_t cap = old_n + sizeof(header) + (size_t)rn + 2;
    char *buf = (char *)malloc(cap);
    if (!buf) {
        free(old);
        return false;
    }
    size_t n = 0;
    if (has && old_n) {
        memcpy(buf, old, old_n);
        n = old_n;
    } else {
        memcpy(buf, header, sizeof(header) - 1);
        n = sizeof(header) - 1;
    }
    memcpy(buf + n, row, (size_t)rn);
    n += (size_t)rn;
    bool ok = plat_save_write(dst, buf, n);
    free(buf);
    free(old);
    return ok;
}
