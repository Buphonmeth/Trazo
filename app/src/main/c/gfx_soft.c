/**
 * @file gfx_soft.c
 * @brief Backend software de @ref gfx: rasteriza en un búfer BGRA de 32 bits.
 *
 * Lo usan Windows (blit directo con `StretchDIBits`) y el renderizador de
 * capturas (`tests/host`). Interpola color y UV con funciones de arista y
 * muestrea el atlas con filtrado bilineal; no genera mipmaps.
 *
 * El búfer es opaco: el canal alfa se escribe a 255 y la mezcla se hace en el
 * acto, de modo que el blit no necesita composición adicional.
 */
#include "gfx.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

static uint32_t *g_pixels;
static int g_w, g_h;
static const uint8_t *g_tex;
static int g_tw, g_th;
static uint32_t g_clear = 0x0E1116FFu;
static int g_clip_on;
static float g_cx, g_cy, g_cw, g_ch;

static float ease01(float e0, float e1, float x) {
    if (e0 == e1) return x < e0 ? 0.0f : 1.0f;
    float t = (x - e0) / (e1 - e0);
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    return t * t * (3.0f - 2.0f * t);
}

void gfx_begin(int w, int h) {
    if (w <= 0 || h <= 0) return;
    if (w != g_w || h != g_h || !g_pixels) {
        free(g_pixels);
        g_pixels = (uint32_t *)malloc((size_t)w * (size_t)h * 4);
        g_w = g_pixels ? w : 0;
        g_h = g_pixels ? h : 0;
    }
    g_clip_on = 0;
    if (!g_pixels) return;
    uint32_t bgra = ((g_clear >> 8) & 0xFFu) |                     /* B */
                    (((g_clear >> 16) & 0xFFu) << 8) |             /* G */
                    (((g_clear >> 24) & 0xFFu) << 16) |            /* R */
                    0xFF000000u;
    size_t n = (size_t)g_w * (size_t)g_h;
    for (size_t i = 0; i < n; i++) g_pixels[i] = bgra;
}

void gfx_end(void) { g_clip_on = 0; }

int gfx_width(void) { return g_w; }
int gfx_height(void) { return g_h; }

/** @brief Acceso al búfer BGRA (solo backend software). */
const uint32_t *gfx_soft_pixels(int *w, int *h) {
    if (w) *w = g_w;
    if (h) *h = g_h;
    return g_pixels;
}

void gfx_set_font_texture(const uint8_t *alpha, int w, int h) {
    g_tex = alpha;
    g_tw = w;
    g_th = h;
}

void gfx_set_clear_color(uint32_t rgba) { g_clear = rgba; }
uint32_t gfx_get_clear_color(void) { return g_clear; }

void gfx_scissor(float x, float y, float w, float h) {
    g_clip_on = 1;
    g_cx = x;
    g_cy = y;
    g_cw = w;
    g_ch = h;
}

void gfx_scissor_off(void) { g_clip_on = 0; }

static float sample_alpha(float u, float v) {
    if (!g_tex || g_tw <= 0 || g_th <= 0) return 1.0f;
    float x = u * (float)g_tw - 0.5f;
    float y = v * (float)g_th - 0.5f;
    if (x < 0.0f) x = 0.0f;
    if (y < 0.0f) y = 0.0f;
    if (x > (float)(g_tw - 1)) x = (float)(g_tw - 1);
    if (y > (float)(g_th - 1)) y = (float)(g_th - 1);
    int x0 = (int)x, y0 = (int)y;
    int x1 = x0 + 1 < g_tw ? x0 + 1 : x0;
    int y1 = y0 + 1 < g_th ? y0 + 1 : y0;
    float fx = x - (float)x0, fy = y - (float)y0;
    float a00 = (float)g_tex[y0 * g_tw + x0] * (1.0f / 255.0f);
    float a10 = (float)g_tex[y0 * g_tw + x1] * (1.0f / 255.0f);
    float a01 = (float)g_tex[y1 * g_tw + x0] * (1.0f / 255.0f);
    float a11 = (float)g_tex[y1 * g_tw + x1] * (1.0f / 255.0f);
    float a0 = a00 + (a10 - a00) * fx;
    float a1 = a01 + (a11 - a01) * fx;
    float a = a0 + (a1 - a0) * fy;
    /* Corrección de contraste para texto fino: expande los grises del atlas
       sin cambiar la cobertura opaca ni las posiciones. */
    return a > 0.0f ? sqrtf(a) : 0.0f;
}

static float edge(float ax, float ay, float bx, float by, float px, float py) {
    return (px - ax) * (by - ay) - (py - ay) * (bx - ax);
}

static void blend_px(int x, int y, float r, float g, float b, float a) {
    if (a <= 0.0015f) return;
    if (a > 1.0f) a = 1.0f;
    uint32_t *p = g_pixels + (size_t)y * (size_t)g_w + (size_t)x;
    uint32_t d = *p;
    /* El búfer está en BGRA: byte 0 = B, byte 1 = G, byte 2 = R. */
    float b_old = (float)(d & 0xFFu);
    float g_old = (float)((d >> 8) & 0xFFu);
    float r_old = (float)((d >> 16) & 0xFFu);
    float r_new = r * a + r_old * (1.0f - a);
    float g_new = g * a + g_old * (1.0f - a);
    float b_new = b * a + b_old * (1.0f - a);
    *p = ((uint32_t)(r_new + 0.5f) << 16) | ((uint32_t)(g_new + 0.5f) << 8) |
         (uint32_t)(b_new + 0.5f) | 0xFF000000u;
}

static void raster_tri(const GfxVertex *v0, const GfxVertex *v1,
                       const GfxVertex *v2) {
    float minx = fminf(v0->x, fminf(v1->x, v2->x));
    float maxx = fmaxf(v0->x, fmaxf(v1->x, v2->x));
    float miny = fminf(v0->y, fminf(v1->y, v2->y));
    float maxy = fmaxf(v0->y, fmaxf(v1->y, v2->y));
    if (maxx < 0.0f || maxy < 0.0f || minx > (float)g_w || miny > (float)g_h)
        return;
    int x0 = (int)floorf(minx), x1 = (int)ceilf(maxx);
    int y0 = (int)floorf(miny), y1 = (int)ceilf(maxy);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > g_w - 1) x1 = g_w - 1;
    if (y1 > g_h - 1) y1 = g_h - 1;
    if (g_clip_on) {
        int cx0 = (int)floorf(g_cx), cy0 = (int)floorf(g_cy);
        int cx1 = (int)ceilf(g_cx + g_cw) - 1, cy1 = (int)ceilf(g_cy + g_ch) - 1;
        if (x0 < cx0) x0 = cx0;
        if (y0 < cy0) y0 = cy0;
        if (x1 > cx1) x1 = cx1;
        if (y1 > cy1) y1 = cy1;
    }
    if (x0 > x1 || y0 > y1) return;

    float area = edge(v0->x, v0->y, v1->x, v1->y, v2->x, v2->y);
    if (fabsf(area) < 1e-7f) return;
    const GfxVertex *a = v0, *b = v1, *c = v2;
    if (area < 0.0f) { /* normaliza el sentido para aceptar cualquier orden */
        b = v2;
        c = v1;
        area = -area;
    }
    const float inv_area = 1.0f / area;
    const int same_color = (a->rgba == b->rgba && a->rgba == c->rgba);
    const int same_uv = (a->u == b->u && a->u == c->u &&
                         a->v == b->v && a->v == c->v);
    if (same_color && same_uv) {
        /* Fondos, tarjetas, bordes y arcos: color plano. Antes se interpolaba
         * color y UV por píxel y se muestreaba la fuente con powf en cada uno. */
        const uint32_t col = a->rgba;
        const float cr = (float)((col >> 24) & 0xFFu);
        const float cg = (float)((col >> 16) & 0xFFu);
        const float cb = (float)((col >> 8) & 0xFFu);
        const float alpha = ((float)(col & 0xFFu) / 255.0f) *
                            sample_alpha(a->u, a->v);
        const uint32_t packed = ((uint32_t)cr << 16) | ((uint32_t)cg << 8) |
                                (uint32_t)cb | 0xFF000000u;
        const int opaque = alpha >= 0.999f;
        for (int y = y0; y <= y1; y++) {
            float py = (float)y + 0.5f;
            uint32_t *row = g_pixels + (size_t)y * (size_t)g_w;
            for (int x = x0; x <= x1; x++) {
                float px = (float)x + 0.5f;
                float w0 = edge(b->x, b->y, c->x, c->y, px, py) * inv_area;
                float w1 = edge(c->x, c->y, a->x, a->y, px, py) * inv_area;
                float w2 = 1.0f - w0 - w1;
                if (w0 < 0.0f || w1 < 0.0f || w2 < 0.0f) continue;
                if (opaque) row[x] = packed;
                else blend_px(x, y, cr, cg, cb, alpha);
            }
        }
        return;
    }
    const float const_uv_alpha = same_uv ? sample_alpha(a->u, a->v) : 1.0f;
    for (int y = y0; y <= y1; y++) {
        float py = (float)y + 0.5f;
        for (int x = x0; x <= x1; x++) {
            float px = (float)x + 0.5f;
            float w0 = edge(b->x, b->y, c->x, c->y, px, py) * inv_area;
            float w1 = edge(c->x, c->y, a->x, a->y, px, py) * inv_area;
            float w2 = 1.0f - w0 - w1;
            if (w0 < 0.0f || w1 < 0.0f || w2 < 0.0f) continue;
            float cr = (float)((a->rgba >> 24) & 0xFFu) * w0 +
                       (float)((b->rgba >> 24) & 0xFFu) * w1 +
                       (float)((c->rgba >> 24) & 0xFFu) * w2;
            float cg = (float)((a->rgba >> 16) & 0xFFu) * w0 +
                       (float)((b->rgba >> 16) & 0xFFu) * w1 +
                       (float)((c->rgba >> 16) & 0xFFu) * w2;
            float cb = (float)((a->rgba >> 8) & 0xFFu) * w0 +
                       (float)((b->rgba >> 8) & 0xFFu) * w1 +
                       (float)((c->rgba >> 8) & 0xFFu) * w2;
            float ca = (float)(a->rgba & 0xFFu) * w0 +
                       (float)(b->rgba & 0xFFu) * w1 +
                       (float)(c->rgba & 0xFFu) * w2;
            float alpha;
            if (same_uv) {
                alpha = (ca * (1.0f / 255.0f)) * const_uv_alpha;
            } else {
                float u = a->u * w0 + b->u * w1 + c->u * w2;
                float v = a->v * w0 + b->v * w1 + c->v * w2;
                alpha = (ca * (1.0f / 255.0f)) * sample_alpha(u, v);
            }
            blend_px(x, y, cr, cg, cb, alpha);
        }
    }
}

void gfx_triangles(const GfxVertex *v, int n) {
    if (!g_pixels || !v || n < 3) return;
    for (int i = 0; i + 2 < n; i += 3) raster_tri(&v[i], &v[i + 1], &v[i + 2]);
}

void gfx_draw_image(const GfxImage *img, float x, float y, float w, float h) {
    if (!g_pixels || !img || !img->rgba || img->w <= 0 || img->h <= 0) return;
    if (w <= 0.0f || h <= 0.0f) return;
    int x0 = (int)floorf(x), y0 = (int)floorf(y);
    int x1 = (int)ceilf(x + w), y1 = (int)ceilf(y + h);
    if (x0 < 0) x0 = 0;
    if (y0 < 0) y0 = 0;
    if (x1 > g_w) x1 = g_w;
    if (y1 > g_h) y1 = g_h;
    if (g_clip_on) {
        int cx1 = (int)ceilf(g_cx + g_cw) - 1, cy1 = (int)ceilf(g_cy + g_ch) - 1;
        if (x0 < (int)g_cx) x0 = (int)g_cx;
        if (y0 < (int)g_cy) y0 = (int)g_cy;
        if (x1 > cx1) x1 = cx1;
        if (y1 > cy1) y1 = cy1;
    }
    for (int py = y0; py < y1; py++) {
        float v = ((float)py + 0.5f - y) / h;
        float sy = v * (float)img->h - 0.5f;
        int sy0 = (int)floorf(sy);
        float fy = sy - (float)sy0;
        int sy1 = sy0 + 1;
        if (sy0 < 0) sy0 = 0;
        if (sy0 > img->h - 1) sy0 = img->h - 1;
        if (sy1 < 0) sy1 = 0;
        if (sy1 > img->h - 1) sy1 = img->h - 1;
        for (int px = x0; px < x1; px++) {
            float u = ((float)px + 0.5f - x) / w;
            float sx = u * (float)img->w - 0.5f;
            int sx0 = (int)floorf(sx);
            float fx = sx - (float)sx0;
            int sx1 = sx0 + 1;
            if (sx0 < 0) sx0 = 0;
            if (sx0 > img->w - 1) sx0 = img->w - 1;
            if (sx1 < 0) sx1 = 0;
            if (sx1 > img->w - 1) sx1 = img->w - 1;
            const uint8_t *p00 = img->rgba + ((size_t)sy0 * (size_t)img->w + (size_t)sx0) * 4;
            const uint8_t *p10 = img->rgba + ((size_t)sy0 * (size_t)img->w + (size_t)sx1) * 4;
            const uint8_t *p01 = img->rgba + ((size_t)sy1 * (size_t)img->w + (size_t)sx0) * 4;
            const uint8_t *p11 = img->rgba + ((size_t)sy1 * (size_t)img->w + (size_t)sx1) * 4;
            float c[4];
            for (int k = 0; k < 4; k++) {
                float c0 = (float)p00[k] + ((float)p10[k] - (float)p00[k]) * fx;
                float c1 = (float)p01[k] + ((float)p11[k] - (float)p01[k]) * fx;
                c[k] = c0 + (c1 - c0) * fy;
            }
            blend_px(px, py, c[0], c[1], c[2], c[3] / 255.0f);
        }
    }
}

/* Silencia el aviso de función sin usar en builds que no la necesiten. */
void gfx_draw_image_ex(const GfxImage *img, float cx, float cy, float w, float h, float angle_deg, float opacity) {
    if (!g_pixels || !img || !img->rgba || img->w <= 0 || img->h <= 0 || w <= 0 || h <= 0) return;
    float a = angle_deg * 0.01745329252f, ca = cosf(a), sa = sinf(a);
    float r = 0.5f * sqrtf(w * w + h * h) + 2.0f;
    int x0 = (int)floorf(cx - r), y0 = (int)floorf(cy - r), x1 = (int)ceilf(cx + r), y1 = (int)ceilf(cy + r);
    if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > g_w) x1 = g_w; if (y1 > g_h) y1 = g_h;
    if (opacity < 0) opacity = 0; if (opacity > 1) opacity = 1;
    for (int py = y0; py < y1; ++py) for (int px = x0; px < x1; ++px) {
        float dx = (float)px + 0.5f - cx, dy = (float)py + 0.5f - cy;
        float lx = (ca * dx + sa * dy) / w + 0.5f, ly = (-sa * dx + ca * dy) / h + 0.5f;
        if (lx < 0 || lx >= 1 || ly < 0 || ly >= 1) continue;
        float sx = lx * img->w - 0.5f, sy = ly * img->h - 0.5f;
        int sx0 = (int)floorf(sx), sy0 = (int)floorf(sy); float fx = sx - sx0, fy = sy - sy0;
        int sx1 = sx0 + 1, sy1 = sy0 + 1; if (sx0 < 0) sx0 = 0; if (sx0 > img->w - 1) sx0 = img->w - 1; if (sx1 < 0) sx1 = 0; if (sx1 > img->w - 1) sx1 = img->w - 1; if (sy0 < 0) sy0 = 0; if (sy0 > img->h - 1) sy0 = img->h - 1; if (sy1 < 0) sy1 = 0; if (sy1 > img->h - 1) sy1 = img->h - 1;
        const uint8_t *p00 = img->rgba + ((size_t)sy0 * img->w + sx0) * 4, *p10 = img->rgba + ((size_t)sy0 * img->w + sx1) * 4, *p01 = img->rgba + ((size_t)sy1 * img->w + sx0) * 4, *p11 = img->rgba + ((size_t)sy1 * img->w + sx1) * 4;
        float c[4]; for (int k = 0; k < 4; ++k) { float c0 = p00[k] + (p10[k] - p00[k]) * fx, c1 = p01[k] + (p11[k] - p01[k]) * fx; c[k] = c0 + (c1 - c0) * fy; }
        blend_px(px, py, c[0], c[1], c[2], c[3] / 255.0f * opacity);
    }
}

/* Silencia el aviso de función sin usar en builds que no la necesiten. */
void gfx_soft_unused_(void) { (void)ease01; }
