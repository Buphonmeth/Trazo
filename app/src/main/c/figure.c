/**
 * @file figure.c
 * @brief Construcción y entintado procedural del personaje.
 *
 * ## Orden de dibujo
 * papel → sombra de apoyo → piernas → falda/abrigo → torso → ropa → brazos
 * → cuello → pelo trasero → cabeza → cara → flequillo → detalles → lápiz de
 * construcción → marco.
 *
 * ## Proporción
 * La figura se mide en **cabezas**: `hh = alto / cabezas`. Los hitos (barbilla,
 * hombro, pecho, cintura, cadera, entrepierna, rodilla, tobillo) se colocan en
 * unidades de cabeza y se comprimen cuando el canon es corto, de modo que un
 * personaje de 6 cabezas sigue siendo coherente y uno de 9 resulta estilizado.
 */
#include "figure.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "ink.h"
#include "palette.h"

#define PI 3.14159265f
#define MAXP 96

typedef struct {
    float x, y;
} V2;

typedef struct {
    const CharSpec *c;
    UiRect area;
    float top, H, hh;
    float cx;
    float chin, neck_y, shoulder, bust, waist, hip, crotch, knee, ankle, sole;
    float shoulder_cx, hip_cx, head_cx, head_cy;
    float head_rx, head_ry, head_rot;
    float sw, bw, ww, hw, nw;
    float inkw;
    V2 chin_pt;
    V2 sh_l, sh_r, el_l, el_r, wr_l, wr_r;
    V2 hip_l, hip_r, knee_l, knee_r, ank_l, ank_r;
} Fig;

static void polyfill(Ui *u, const V2 *p, int n, uint32_t fill);

/* --- Utilidades ---------------------------------------------------------- */

static float clampf(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

static uint32_t skin_hi(uint32_t skin);
static void limb_glow(Ui *u, V2 a, V2 b, float w, uint32_t hi);

static float lerpf(float a, float b, float t) { return a + (b - a) * t; }

static float smooth(float t) {
    t = clampf(t, 0.0f, 1.0f);
    return t * t * (3.0f - 2.0f * t);
}

static V2 v2(float x, float y) {
    V2 p = {x, y};
    return p;
}

static V2 add(V2 a, V2 b) { return v2(a.x + b.x, a.y + b.y); }

static V2 mul(V2 a, float s) { return v2(a.x * s, a.y * s); }

static V2 rot(V2 p, float a) {
    float c = cosf(a), s = sinf(a);
    return v2(p.x * c - p.y * s, p.x * s + p.y * c);
}

/** @brief Punto local (unidades de rx/ry) alrededor de la cabeza. */
static V2 hp(const Fig *g, float lx, float ly) {
    V2 p = v2(lx * g->head_rx, ly * g->head_ry);
    p = rot(p, g->head_rot);
    return v2(g->head_cx + p.x, g->head_cy + p.y);
}

/** @brief Dirección de un miembro: 0 = abajo, positivo = hacia fuera. */
static V2 dirv(float a, int side) {
    return v2(sinf(a) * (float)side, cosf(a));
}

static uint32_t with_alpha(uint32_t c, float a) {
    uint32_t al = c & 0xFFu;
    uint32_t na = (uint32_t)((float)al * clampf(a, 0.0f, 1.0f) + 0.5f);
    return (c & 0xFFFFFF00u) | na;
}

/* --- Geometría del cuerpo ------------------------------------------------ */

static Fig fig_build(UiRect area, const CharSpec *c) {
    Fig g;
    memset(&g, 0, sizeof(g));
    g.c = c;
    g.area = area;
    g.H = area.h * c->fill;
    if (g.H < 80.0f) g.H = 80.0f;
    g.hh = g.H / c->heads;
    g.top = area.y + (area.h - g.H) * 0.5f + c->fill * 0.01f * area.h;
    g.cx = area.x + area.w * 0.5f;

    g.chin = g.top + g.hh;
    g.neck_y = g.chin + g.hh * 0.04f;
    g.shoulder = g.top + g.hh * 1.30f;
    g.bust = g.top + g.hh * 1.85f;
    g.waist = g.top + g.hh * 2.55f;
    g.crotch = g.top + g.H * 0.50f;
    g.hip = g.top + g.hh * 3.30f;
    g.knee = g.crotch + (g.H - g.crotch) * 0.55f;
    g.ankle = g.top + g.H * 0.95f;
    g.sole = g.top + g.H;

    if (g.hip > g.crotch - g.hh * 0.18f) g.hip = g.crotch - g.hh * 0.18f;
    if (g.waist > g.hip - g.hh * 0.22f) g.waist = g.hip - g.hh * 0.22f;
    if (g.bust > g.waist - g.hh * 0.18f) g.bust = g.waist - g.hh * 0.18f;
    if (g.shoulder > g.bust - g.hh * 0.15f) g.shoulder = g.bust - g.hh * 0.15f;

    float lean = c->lean;
    g.shoulder_cx = g.cx + lean * g.hh * 0.52f;
    g.hip_cx = g.cx - lean * g.hh * 0.16f;
    g.head_cx = g.shoulder_cx + lean * g.hh * 0.26f;
    g.head_cy = g.top + g.hh * 0.49f;
    g.head_rx = g.hh * (0.352f + 0.012f * (float)c->jaw);
    g.head_ry = g.hh * 0.505f;
    g.head_rot = c->head_tilt * 0.16f;

    float bmul = c->body == BODY_FEM ? 0.94f : (c->body == BODY_MASC ? 1.08f : 1.0f);
    float fmul = c->body == BODY_FEM ? 1.05f : (c->body == BODY_MASC ? 0.97f : 1.0f);
    g.sw = g.hh * (0.76f + 0.18f * c->build + 0.10f * c->shoulder +
                   0.045f * (c->muscle - 0.30f)) * bmul;
    g.bw = g.hh * (0.70f + 0.14f * c->build + 0.10f * c->chest +
                   0.045f * (c->muscle - 0.30f)) *
           (c->body == BODY_MASC ? 1.05f : 0.97f);
    if (c->body == BODY_FEM) g.bw += g.hh * 0.13f * c->bust;
    g.ww = g.hh * (0.55f + 0.06f * c->build + 0.10f * c->waist -
                   0.020f * (c->muscle - 0.30f)) *
           (c->body == BODY_FEM ? 0.94f : 1.02f);
    g.hw = g.hh * (0.72f + 0.08f * c->build + 0.12f * c->hip +
                   0.035f * c->thigh) * fmul;
    g.nw = g.hh * (0.150f + 0.040f * c->neck);
    g.inkw = g.hh * 0.023f * (c->ink == INK_HEAVY ? 1.55f
                              : c->ink == INK_ROUGH ? 0.95f : 1.0f);
    if (g.inkw < 0.7f) g.inkw = 0.7f;

    g.chin_pt = hp(&g, 0.0f, 1.0f);

    g.sh_l = v2(g.shoulder_cx - g.sw * 0.88f, g.shoulder + g.hh * 0.05f);
    g.sh_r = v2(g.shoulder_cx + g.sw * 0.88f, g.shoulder + g.hh * 0.05f);
    float ua_l = 0.10f + c->arm_l * 0.34f;
    float ua_r = 0.10f + c->arm_r * 0.34f;
    float fa_l = ua_l * 0.52f + 0.02f;
    float fa_r = ua_r * 0.52f + 0.02f;
    float upper = g.hh * 1.30f, fore = g.hh * 1.22f;
    g.el_l = add(g.sh_l, mul(dirv(ua_l, -1), upper));
    g.el_r = add(g.sh_r, mul(dirv(ua_r, 1), upper));
    g.wr_l = add(g.el_l, mul(dirv(fa_l, -1), fore));
    g.wr_r = add(g.el_r, mul(dirv(fa_r, 1), fore));

    g.hip_l = v2(g.hip_cx - g.hw * 0.40f, g.hip + g.hh * 0.05f);
    g.hip_r = v2(g.hip_cx + g.hw * 0.40f, g.hip + g.hh * 0.05f);
    float axl = g.hip_cx - (g.hw * 0.40f + c->stance * g.hh * 0.30f);
    float axr = g.hip_cx + (g.hw * 0.40f + c->stance * g.hh * 0.30f);
    g.ank_l = v2(axl, g.ankle);
    g.ank_r = v2(axr, g.ankle);
    g.knee_l = v2(lerpf(g.hip_l.x, axl, 0.52f) - g.hh * 0.015f,
                  lerpf(g.hip_l.y, g.ankle, 0.54f));
    g.knee_r = v2(lerpf(g.hip_r.x, axr, 0.52f) + g.hh * 0.015f,
                  lerpf(g.hip_r.y, g.ankle, 0.54f));
    return g;
}

static float cx_at(const Fig *g, float y) {
    if (y >= g->hip) return g->hip_cx;
    float t = (y - g->hip) / (g->shoulder - g->hip);
    return lerpf(g->hip_cx, g->shoulder_cx, clampf(t, 0.0f, 1.0f));
}

static float hw_at(const Fig *g, float y) {
    if (y <= g->neck_y) return g->nw;
    if (y < g->shoulder)
        return lerpf(g->nw, g->sw, smooth((y - g->neck_y) / (g->shoulder - g->neck_y)));
    if (y < g->bust)
        return lerpf(g->sw, g->bw, smooth((y - g->shoulder) / (g->bust - g->shoulder)));
    if (y < g->waist) {
        float t = (y - g->bust) / (g->waist - g->bust);
        /* Cintura anatómica: el punto más estrecho no es una recta. */
        return lerpf(g->bw, g->ww, smooth(t)) -
               g->bw * 0.045f * sinf(3.14159265f * t);
    }
    if (y < g->hip)
        return lerpf(g->ww, g->hw, smooth((y - g->waist) / (g->hip - g->waist)));
    return lerpf(g->hw, g->hw * 0.52f,
                 smooth((y - g->hip) / (g->crotch - g->hip)));
}

/* --- Rellenos ------------------------------------------------------------ */

static void band(Ui *u, const Fig *g, float y0, float y1, float f0, float f1,
                 uint32_t col) {
    if (y1 <= y0) return;
    float step = g->hh * 0.035f;
    if (step < 1.4f) step = 1.4f;
    if (step > 3.0f) step = 3.0f;
    for (float y = y0; y < y1; y += step) {
        float hw = hw_at(g, y);
        float cx = cx_at(g, y);
        float x0 = cx + f0 * hw, x1 = cx + f1 * hw;
        if (x1 < x0) {
            float t = x0;
            x0 = x1;
            x1 = t;
        }
        if (x1 - x0 < 0.4f) continue;
        ui_rect_fill(u, ui_rect(x0, y, x1 - x0, step + 0.7f), col);
    }
}

static void torso_outline(Ui *u, const Fig *g, float y0, float y1, uint32_t col,
                          float weight) {
    float pts[MAXP * 2];
    int n = 24;
    for (int i = 0; i < n; i++) {
        float y = lerpf(y0, y1, (float)i / (float)(n - 1));
        pts[i * 2] = cx_at(g, y) + hw_at(g, y);
        pts[i * 2 + 1] = y;
    }
    ink_taper(u, pts, n, weight * 0.8f, weight * 1.25f, col);
    for (int i = 0; i < n; i++) {
        float y = lerpf(y0, y1, (float)i / (float)(n - 1));
        pts[i * 2] = cx_at(g, y) - hw_at(g, y);
        pts[i * 2 + 1] = y;
    }
    ink_taper(u, pts, n, weight * 0.8f, weight * 1.25f, col);
}

static void capsule(Ui *u, V2 a, V2 b, float w0, float w1, uint32_t col) {
    float dx = b.x - a.x, dy = b.y - a.y;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 0.01f) return;
    float nx = -dy / len, ny = dx / len;
    int n = 10;
    float prevx = 0, prevy = 0, prevw = 0;
    for (int i = 0; i <= n; i++) {
        float t = (float)i / (float)n;
        float w = lerpf(w0, w1, t);
        float x = lerpf(a.x, b.x, t), y = lerpf(a.y, b.y, t);
        if (i > 0) {
            ui_quad(u, prevx + nx * prevw, prevy + ny * prevw, x + nx * w,
                    y + ny * w, x - nx * w, y - ny * w, prevx - nx * prevw,
                    prevy - ny * prevw, col);
        }
        prevx = x;
        prevy = y;
        prevw = w;
    }
    ui_circle(u, a.x, a.y, w0, col);
    ui_circle(u, b.x, b.y, w1, col);
}

static void capsule_outline(Ui *u, V2 a, V2 b, float w0, float w1,
                            uint32_t col, float weight) {
    float dx = b.x - a.x, dy = b.y - a.y;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 0.01f) return;
    float nx = -dy / len, ny = dx / len;
    float pts[12];
    for (int s = -1; s <= 1; s += 2) {
        for (int i = 0; i < 6; i++) {
            float t = (float)i / 5.0f;
            float w = lerpf(w0, w1, t);
            pts[i * 2] = lerpf(a.x, b.x, t) + nx * w * (float)s;
            pts[i * 2 + 1] = lerpf(a.y, b.y, t) + ny * w * (float)s;
        }
        ink_taper(u, pts, 6, weight * 0.85f, weight * 1.1f, col);
    }
}

static float limb_w(float t, float w0, float wm, float w1, float bulge) {
    float a = (1.0f - t) * (1.0f - t);
    float b = 2.0f * (1.0f - t) * t;
    float c = t * t;
    return a * w0 + b * wm + c * w1 + bulge * sinf(t * PI);
}

/**
 * @brief Miembro con perfil: relleno, sombra lateral y contorno entintado.
 *
 * A diferencia de un cilindro, el grosor pasa por un punto medio y suma un
 * abultamiento (bíceps, muslo, gemelo), que es lo que separa un brazo dibujado
 * de un tubo.
 */
static void limb_shape(Ui *u, V2 a, V2 b, float w0, float wm, float w1,
                       float bulge, uint32_t fill, uint32_t shade,
                       uint32_t ink, float weight, int shade_mode) {
    float dx = b.x - a.x, dy = b.y - a.y;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 0.5f) return;
    float nx = -dy / len, ny = dx / len;
    enum { N = 12 };
    V2 left[N + 1], right[N + 1];
    for (int i = 0; i <= N; i++) {
        float t = (float)i / (float)N;
        float w = limb_w(t, w0, wm, w1, bulge);
        V2 p = v2(a.x + dx * t, a.y + dy * t);
        left[i] = v2(p.x + nx * w, p.y + ny * w);
        right[i] = v2(p.x - nx * w, p.y - ny * w);
    }
    /* Relleno por cuñas: evita los abanicos degenerados de un miembro largo. */
    for (int i = 0; i < N; i++) {
        ui_quad(u, left[i].x, left[i].y, right[i].x, right[i].y,
                right[i + 1].x, right[i + 1].y, left[i + 1].x,
                left[i + 1].y, fill);
    }
    ui_circle(u, a.x, a.y, w0, fill);
    ui_circle(u, b.x, b.y, w1, fill);

    if (shade_mode != SHADE_FLAT) {
        float sa = shade_mode == SHADE_CEL ? 0.62f : 0.34f;
        V2 q0 = v2(a.x + nx * w0 * 0.55f, a.y + ny * w0 * 0.55f);
        V2 q1 = v2(a.x + nx * w0 * 0.99f, a.y + ny * w0 * 0.99f);
        V2 q2 = v2(b.x + nx * w1 * 0.99f, b.y + ny * w1 * 0.99f);
        V2 q3 = v2(b.x + nx * w1 * 0.55f, b.y + ny * w1 * 0.55f);
        polyfill(u, (V2[]){q0, q1, q2, q3}, 4, with_alpha(shade, sa));
        /* Reflejo al lado de la luz: convierte el tubo en un cilindro. */
        uint32_t hi = ui_mix(fill, 0xFFFFFFFFu, 0.55f);
        V2 r0 = v2(a.x - nx * w0 * 0.02f, a.y - ny * w0 * 0.02f);
        V2 r1 = v2(a.x - nx * w0 * 0.42f, a.y - ny * w0 * 0.42f);
        V2 r2 = v2(b.x - nx * w1 * 0.38f, b.y - ny * w1 * 0.38f);
        V2 r3 = v2(b.x - nx * w1 * 0.02f, b.y - ny * w1 * 0.02f);
        polyfill(u, (V2[]){r0, r1, r2, r3}, 4,
                 with_alpha(hi, shade_mode == SHADE_CEL ? 0.62f : 0.38f));
        V2 s0 = v2(a.x + nx * w0 * 0.84f, a.y + ny * w0 * 0.84f);
        V2 s1 = v2(a.x + nx * w0 * 0.99f, a.y + ny * w0 * 0.99f);
        V2 s2 = v2(b.x + nx * w1 * 0.99f, b.y + ny * w1 * 0.99f);
        V2 s3 = v2(b.x + nx * w1 * 0.84f, b.y + ny * w1 * 0.84f);
        polyfill(u, (V2[]){s0, s1, s2, s3}, 4,
                 with_alpha(shade, 0.34f));
    }
    float xy[(N + 1) * 2];
    for (int i = 0; i <= N; i++) {
        xy[i * 2] = left[i].x;
        xy[i * 2 + 1] = left[i].y;
    }
    ink_taper(u, xy, N + 1, weight * 0.9f, weight * 1.15f, ink);
    for (int i = 0; i <= N; i++) {
        xy[i * 2] = right[i].x;
        xy[i * 2 + 1] = right[i].y;
    }
    ink_taper(u, xy, N + 1, weight * 0.9f, weight * 1.15f, ink);
}

/** @brief Polígono relleno con relleno de abanico y contorno suave. */
static void polyfill(Ui *u, const V2 *p, int n, uint32_t fill) {
    float xy[MAXP * 2];
    if (n > MAXP) n = MAXP;
    for (int i = 0; i < n; i++) {
        xy[i * 2] = p[i].x;
        xy[i * 2 + 1] = p[i].y;
    }
    ui_poly(u, xy, n, fill);
}

static void polyink(Ui *u, const V2 *p, int n, uint32_t col, float w) {
    float xy[MAXP * 2];
    if (n > MAXP) n = MAXP;
    for (int i = 0; i < n; i++) {
        xy[i * 2] = p[i].x;
        xy[i * 2 + 1] = p[i].y;
    }
    ink_curve_closed(u, xy, n, 4, w, col);
}

/** @brief Curva cerrada suave a partir de puntos de control. */
static int smooth_loop(const V2 *in, int n, V2 *out, int steps, int cap) {
    int count = 0;
    for (int i = 0; i < n && count + steps < cap; i++) {
        V2 p0 = in[(i - 1 + n) % n], p1 = in[i], p2 = in[(i + 1) % n],
           p3 = in[(i + 2) % n];
        for (int s = 0; s < steps && count < cap; s++) {
            float t = (float)s / (float)steps;
            float t2 = t * t, t3 = t2 * t;
            float a = -0.5f * t3 + t2 - 0.5f * t;
            float b = 1.5f * t3 - 2.5f * t2 + 1.0f;
            float c = -1.5f * t3 + 2.0f * t2 + 0.5f * t;
            float d = 0.5f * t3 - 0.5f * t2;
            out[count].x = a * p0.x + b * p1.x + c * p2.x + d * p3.x;
            out[count].y = a * p0.y + b * p1.y + c * p2.y + d * p3.y;
            count++;
        }
    }
    return count;
}

/** @brief Cabeza local para dibujar óvalos y sombras. */
typedef struct {
    V2 c;
    float rx, ry, rot;
} Head;

/** @brief Pinta una banda de sombra en el lado derecho del torso. */
static void head_local(const Fig *g, Head *h) {
    h->c = v2(g->head_cx, g->head_cy);
    h->rx = g->head_rx;
    h->ry = g->head_ry;
    h->rot = g->head_rot;
}

static void draw_head_shape(Ui *u, const Fig *g, uint32_t skin, uint32_t shade,
                            uint32_t ink, int with_shade) {
    Head h;
    head_local(g, &h);
    V2 ctrl[20], loop[220];
    /* Mandíbula ancha y mentón redondeado: nada de gota. */
    float jx = 0.78f + 0.05f * (float)g->c->jaw;
    int n = 0;
    ctrl[n++] = v2(0.0f, -1.02f);
    ctrl[n++] = v2(0.55f, -0.95f);
    ctrl[n++] = v2(0.88f, -0.64f);
    ctrl[n++] = v2(1.00f, -0.15f);
    ctrl[n++] = v2(0.97f, 0.18f);
    ctrl[n++] = v2(0.88f, 0.44f);
    ctrl[n++] = v2(jx, 0.62f);
    ctrl[n++] = v2(0.52f, 0.84f);
    ctrl[n++] = v2(0.28f, 0.95f);
    ctrl[n++] = v2(0.0f, 1.00f);
    ctrl[n++] = v2(-0.28f, 0.95f);
    ctrl[n++] = v2(-0.52f, 0.84f);
    ctrl[n++] = v2(-jx, 0.62f);
    ctrl[n++] = v2(-0.88f, 0.44f);
    ctrl[n++] = v2(-0.97f, 0.18f);
    ctrl[n++] = v2(-1.00f, -0.15f);
    ctrl[n++] = v2(-0.88f, -0.64f);
    ctrl[n++] = v2(-0.55f, -0.95f);
    for (int i = 0; i < n; i++) {
        V2 p = v2(ctrl[i].x * h.rx, ctrl[i].y * h.ry);
        p = rot(p, h.rot);
        loop[i] = v2(h.c.x + p.x, h.c.y + p.y);
    }
    V2 smooth_face[220];
    int m = smooth_loop(loop, n, smooth_face, 5, 220);
    polyfill(u, smooth_face, m, skin);
    if (with_shade && g->c->shading != SHADE_FLAT) {
        V2 sh[7];
        sh[0] = hp(g, 0.34f, -0.48f);
        sh[1] = hp(g, 0.72f, -0.46f);
        sh[2] = hp(g, 0.96f, -0.02f);
        sh[3] = hp(g, 0.86f, 0.34f);
        sh[4] = hp(g, 0.62f, 0.58f);
        sh[5] = hp(g, 0.42f, 0.36f);
        sh[6] = hp(g, 0.30f, -0.02f);
        uint32_t col = g->c->shading == SHADE_CEL ? shade
                                                  : with_alpha(shade, 0.45f);
        polyfill(u, sh, 7, col);
    }
    polyink(u, smooth_face, m, ink, g->inkw);
    /* Orejas. */
    for (int s = -1; s <= 1; s += 2) {
        V2 ear = hp(g, (float)s * 0.98f, 0.06f);
        ui_ellipse(u, ear.x, ear.y, h.rx * 0.11f, h.ry * 0.20f, skin);
        ui_ellipse(u, ear.x, ear.y, h.rx * 0.11f, h.ry * 0.20f,
                   with_alpha(shade, 0.25f));
        ui_line(u, ear.x - h.rx * 0.03f, ear.y - h.ry * 0.08f,
                ear.x - h.rx * 0.03f, ear.y + h.ry * 0.09f, g->inkw * 0.7f, ink);
    }
}

/* --- Ojos, cejas, boca --------------------------------------------------- */

static uint32_t iris_color(const CharSpec *c) {
    static const uint32_t tab[6] = {0x3A2A20FFu, 0x6B4A2AFFu, 0x4A7A5AFFu,
                                    0xC08A3AFFu, 0x5A7A9AFFu, 0x6A5A8AFFu};
    int i = c->hair_color < 0 ? 0 : (c->hair_color > 5 ? 5 : c->hair_color);
    return tab[i];
}

static void draw_eye(Ui *u, const Fig *g, int side, uint32_t ink) {
    const CharSpec *c = g->c;
    float sx = (float)side;
    float lx = sx * 0.42f;
    float ly = 0.10f;
    float hw = 0.205f * c->eye_size;
    float hh = 0.085f * c->eye_size;
    if (c->eyes == 1) hh *= 1.30f;
    else if (c->eyes == 2) hh *= 0.80f;
    else if (c->eyes == 3) hh *= 1.45f;
    else if (c->eyes == 4) hh *= 0.82f;
    else if (c->eyes == 5) hh *= 0.92f;
    float tilt = c->eye_tilt * 0.30f;
    if (c->eyes == 5) tilt += 0.09f;

    V2 inner = hp(g, lx - sx * hw, ly + tilt * 0.35f);
    V2 outer = hp(g, lx + sx * hw, ly - tilt);
    V2 top = hp(g, lx + sx * hw * 0.10f, ly - hh);
    V2 bot = hp(g, lx + sx * hw * 0.05f, ly + hh * 0.85f);
    V2 p[6] = {inner,
               hp(g, lx - sx * hw * 0.45f, ly - hh * 0.80f),
               top,
               hp(g, lx + sx * hw * 0.70f, ly - hh * 0.42f),
               outer,
               bot};
    polyfill(u, p, 6, 0xFCF8F0FFu);

    float ir = hh * 0.92f;
    if (ir > hw * 0.70f) ir = hw * 0.70f;
    /* `ir` está en coordenadas de cabeza: hay que pasarlo a píxeles. */
    float irp = ir * g->head_ry;
    V2 ic = hp(g, lx + sx * hw * 0.02f, ly + hh * 0.02f);
    ui_circle(u, ic.x, ic.y, irp, iris_color(c));
    ui_circle(u, ic.x, ic.y + irp * 0.35f, irp * 0.90f,
              ui_alpha(iris_color(c), 0.60f));
    ui_circle(u, ic.x, ic.y, irp * 0.40f, 0x1A120EFFu);
    ui_circle(u, ic.x - irp * 0.33f, ic.y - irp * 0.36f, irp * 0.20f,
              0xFFFFFFFFu);
    ui_circle(u, ic.x + irp * 0.30f, ic.y + irp * 0.28f, irp * 0.09f,
              with_alpha(0xFFFFFFFFu, 0.6f));

    /* Párpado superior: el trazo que da carácter. */
    V2 lid[4] = {inner, hp(g, lx - sx * hw * 0.30f, ly - hh * 1.05f),
                 hp(g, lx + sx * hw * 0.62f, ly - hh * 0.92f), outer};
    float xy[8];
    for (int i = 0; i < 4; i++) {
        xy[i * 2] = lid[i].x;
        xy[i * 2 + 1] = lid[i].y;
    }
    ink_curve(u, xy, 4, 6, g->inkw * 1.45f, g->inkw * 0.75f, ink);
    if (c->eyes == 4) {
        V2 cr0 = hp(g, lx - sx * hw * 0.55f, ly - hh * 1.55f);
        V2 cr1 = hp(g, lx + sx * hw * 0.80f, ly - hh * 1.25f);
        ui_line(u, cr0.x, cr0.y, cr1.x, cr1.y, g->inkw * 0.55f,
                with_alpha(ink, 0.55f));
    }
    /* Pestaña exterior. */
    V2 e0 = outer;
    V2 e1 = hp(g, lx + sx * hw * 1.22f, ly - tilt - hh * 0.35f);
    ui_line(u, e0.x, e0.y, e1.x, e1.y, g->inkw * 0.9f, ink);
    /* Párpado inferior. */
    V2 low[3] = {hp(g, lx - sx * hw * 0.80f, ly + hh * 0.45f), bot,
                 hp(g, lx + sx * hw * 0.90f, ly + hh * 0.20f)};
    for (int i = 0; i < 3; i++) {
        xy[i * 2] = low[i].x;
        xy[i * 2 + 1] = low[i].y;
    }
    ink_curve(u, xy, 3, 4, g->inkw * 0.45f, g->inkw * 0.3f,
              with_alpha(ink, 0.7f));
}

static void draw_brow(Ui *u, const Fig *g, int side, uint32_t ink) {
    const CharSpec *c = g->c;
    float sx = (float)side;
    float lx = sx * 0.42f;
    float ly = 0.10f - 0.075f - (0.085f * c->eye_size) * 1.65f;
    float hw = 0.19f;
    float inner_y = 0.0f, mid_y = -0.02f, outer_y = 0.0f;
    switch (c->brows) {
        case 1: inner_y = 0.035f; outer_y = -0.030f; mid_y = 0.0f; break;
        case 2: mid_y = -0.055f; outer_y = -0.010f; break;
        case 3: inner_y = -0.045f; outer_y = 0.020f; mid_y = 0.0f; break;
        default: mid_y = -0.030f; break;
    }
    V2 p[3];
    p[0] = hp(g, lx - sx * hw, ly + inner_y);
    p[1] = hp(g, lx + sx * hw * 0.15f, ly + mid_y);
    p[2] = hp(g, lx + sx * hw * 1.05f, ly + outer_y);
    float xy[6] = {p[0].x, p[0].y, p[1].x, p[1].y, p[2].x, p[2].y};
    ink_curve(u, xy, 3, 6, g->inkw * 1.45f, g->inkw * 0.8f, ink);
}

static void draw_nose(Ui *u, const Fig *g, uint32_t ink, uint32_t shade) {
    const CharSpec *c = g->c;
    float y0 = c->nose == 3 ? 0.32f : 0.28f;
    float y1 = c->nose == 3 ? 0.43f : 0.44f;
    float w = c->nose == 0 ? 0.035f
            : c->nose == 2 ? 0.10f
            : c->nose == 3 ? 0.085f
            : c->nose == 4 ? 0.055f
                           : 0.06f;
    if (c->nose == 4) {
        V2 a = hp(g, 0.015f, y0);
        V2 b = hp(g, -0.012f, y1 - 0.075f);
        V2 d = hp(g, 0.025f, y1);
        float xy[6] = {a.x, a.y, b.x, b.y, d.x, d.y};
        ink_curve(u, xy, 3, 5, g->inkw * 0.6f, g->inkw * 0.4f,
                  with_alpha(ink, 0.75f));
    } else {
        V2 a = hp(g, 0.015f, y0), b = hp(g, 0.035f, y1);
        ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.55f,
                with_alpha(ink, 0.75f));
    }
    V2 c0 = hp(g, -w, y1 + 0.015f), c1 = hp(g, w + 0.02f, y1 + 0.01f);
    ui_line(u, c0.x, c0.y, c1.x, c1.y, g->inkw * 0.65f,
            with_alpha(ink, 0.8f));
    if (c->nose == 2 || c->nose == 3) {
        V2 n0 = hp(g, -w * 1.1f, y1 - 0.01f);
        ui_circle(u, n0.x, n0.y, g->inkw * 0.5f, with_alpha(ink, 0.7f));
    }
    if (c->nose == 3) {
        V2 n1 = hp(g, w * 1.15f, y1 - 0.01f);
        ui_circle(u, n1.x, n1.y, g->inkw * 0.45f, with_alpha(ink, 0.55f));
    }
    V2 s = hp(g, 0.06f, 0.40f);
    ui_circle(u, s.x, s.y, g->inkw * 0.5f, with_alpha(shade, 0.5f));
}

static void draw_mouth(Ui *u, const Fig *g, uint32_t ink, uint32_t lip) {
    const CharSpec *c = g->c;
    float ly = 0.635f;
    float full = c->lip < 0.6f ? 0.6f : (c->lip > 1.4f ? 1.4f : c->lip);
    float hw = 0.20f * (0.85f + 0.15f * full);
    if (c->mouth != 3 && c->mouth != 5) {
        V2 lp = hp(g, 0.0f, ly + 0.012f);
        ui_ellipse(u, lp.x, lp.y, g->head_rx * 0.15f * full,
                   g->head_ry * 0.040f * full, with_alpha(lip, 0.42f));
        if (c->style == ST_HENTAI) {
            ui_ellipse(u, lp.x + g->head_rx * 0.04f,
                       lp.y + g->head_ry * 0.018f, g->head_rx * 0.055f,
                       g->head_ry * 0.014f, 0xFFFFFF66u);
        }
    }
    V2 p0 = hp(g, -hw, ly), p1 = hp(g, 0.0f, ly), p2 = hp(g, hw, ly);
    float xy[6];
    switch (c->mouth) {
        case 3: {
            V2 e = hp(g, 0.0f, ly + 0.035f);
            ui_ellipse(u, e.x, e.y, g->head_rx * 0.20f, g->head_ry * 0.10f,
                       lip);
            ui_ellipse(u, e.x, e.y - g->head_ry * 0.035f, g->head_rx * 0.17f,
                       g->head_ry * 0.035f, 0xFBF3E6FFu);
            ui_ellipse(u, e.x, e.y + g->head_ry * 0.045f, g->head_rx * 0.12f,
                       g->head_ry * 0.030f, 0xC05A5EFFu);
            break;
        }
        case 5: {
            V2 a = hp(g, -hw, ly - 0.02f), b = hp(g, hw, ly - 0.02f);
            V2 c2 = hp(g, hw, ly + 0.03f), d = hp(g, -hw, ly + 0.03f);
            ui_quad(u, a.x, a.y, b.x, b.y, c2.x, c2.y, d.x, d.y, 0xFBF3E6FFu);
            ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 1.1f, ink);
            ui_line(u, a.x, a.y, d.x, d.y, g->inkw * 0.8f, ink);
            ui_line(u, b.x, b.y, c2.x, c2.y, g->inkw * 0.8f, ink);
            for (int i = -2; i <= 2; i++) {
                V2 t0 = hp(g, (float)i * 0.075f, ly - 0.018f);
                V2 t1 = hp(g, (float)i * 0.075f, ly + 0.028f);
                ui_line(u, t0.x, t0.y, t1.x, t1.y, g->inkw * 0.4f,
                        with_alpha(ink, 0.5f));
            }
            break;
        }
        case 4: {
            p1 = hp(g, 0.0f, ly - 0.03f);
            p0 = hp(g, -hw, ly + 0.015f);
            p2 = hp(g, hw, ly + 0.015f);
            xy[0] = p0.x; xy[1] = p0.y;
            xy[2] = p1.x; xy[3] = p1.y;
            xy[4] = p2.x; xy[5] = p2.y;
            ink_curve(u, xy, 3, 5, g->inkw * 0.9f, g->inkw * 0.9f, ink);
            break;
        }
        case 1: {
            p0 = hp(g, -hw, ly - 0.02f);
            p1 = hp(g, 0.0f, ly + 0.045f);
            p2 = hp(g, hw, ly - 0.02f);
            xy[0] = p0.x; xy[1] = p0.y;
            xy[2] = p1.x; xy[3] = p1.y;
            xy[4] = p2.x; xy[5] = p2.y;
            ink_curve(u, xy, 3, 6, g->inkw * 1.0f, g->inkw * 1.0f, ink);
            ui_ellipse(u, p1.x, p1.y + g->head_ry * 0.035f, g->head_rx * 0.13f,
                       g->head_ry * 0.022f, with_alpha(lip, 0.55f));
            break;
        }
        case 2: {
            p0 = hp(g, -hw, ly - 0.035f);
            p1 = hp(g, 0.0f, ly + 0.01f);
            p2 = hp(g, hw, ly + 0.03f);
            xy[0] = p0.x; xy[1] = p0.y;
            xy[2] = p1.x; xy[3] = p1.y;
            xy[4] = p2.x; xy[5] = p2.y;
            ink_curve(u, xy, 3, 6, g->inkw * 1.0f, g->inkw * 0.7f, ink);
            break;
        }
        default: {
            p0 = hp(g, -hw, ly);
            p1 = hp(g, 0.0f, ly + 0.02f);
            p2 = hp(g, hw, ly);
            xy[0] = p0.x; xy[1] = p0.y;
            xy[2] = p1.x; xy[3] = p1.y;
            xy[4] = p2.x; xy[5] = p2.y;
            ink_curve(u, xy, 3, 5, g->inkw * 0.85f, g->inkw * 0.85f, ink);
            break;
        }
    }
    if (c->mouth != 3 && c->mouth != 5) {
        V2 l = hp(g, 0.0f, ly + 0.035f);
        ui_line(u, l.x - g->head_rx * 0.10f, l.y,
                l.x + g->head_rx * 0.10f, l.y, g->inkw * 0.45f,
                with_alpha(lip, 0.7f));
    }
}

static void face_all(Ui *u, const Fig *g, uint32_t ink, uint32_t shade,
                     uint32_t lip) {
    draw_eye(u, g, -1, ink);
    draw_eye(u, g, 1, ink);
    draw_brow(u, g, -1, ink);
    draw_brow(u, g, 1, ink);
    draw_nose(u, g, ink, shade);
    draw_mouth(u, g, ink, lip);
    if (fabsf(g->c->cheek) > 0.05f) {
        float ch = g->c->cheek;
        for (int s = -1; s <= 1; s += 2) {
            V2 p = hp(g, (float)s * (0.52f + 0.05f * ch), 0.34f - 0.04f * ch);
            ui_ellipse(u, p.x, p.y, g->head_rx * 0.17f, g->head_ry * 0.10f,
                       with_alpha(shade, 0.10f + 0.10f * fabsf(ch)));
        }
    }
    if (g->c->eyes == 3 || g->c->style == ST_SHOJO) {
        uint32_t blush = with_alpha(0xD9736AFFu, 0.35f);
        for (int s = -1; s <= 1; s += 2) {
            for (int i = 0; i < 3; i++) {
                V2 a = hp(g, (float)s * (0.52f + 0.06f * (float)i), 0.30f);
                V2 b = hp(g, (float)s * (0.60f + 0.06f * (float)i), 0.37f);
                ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.45f, blush);
            }
        }
    }
}

/* --- Cabello ------------------------------------------------------------- */

/** @brief Rellena y entinta un contorno suave a partir de puntos de control. */
static void blob(Ui *u, const V2 *ctrl, int n, uint32_t fill, uint32_t ink,
                 float w, V2 *loop_out) {
    V2 loop[220];
    int m = smooth_loop(ctrl, n, loop, 6, 200);
    if (m < 3) return;
    polyfill(u, loop, m, fill);
    polyink(u, loop, m, ink, w);
    if (loop_out) memcpy(loop_out, loop, sizeof(V2) * (size_t)m);
}

static void ribbon(Ui *u, const V2 *p, const float *w, int n, uint32_t fill,
                   uint32_t ink, float weight) {
    V2 left[20], right[20];
    if (n > 16) n = 16;
    for (int i = 0; i < n; i++) {
        V2 a = p[i > 0 ? i - 1 : i], b = p[i < n - 1 ? i + 1 : i];
        float dx = b.x - a.x, dy = b.y - a.y;
        float len = sqrtf(dx * dx + dy * dy);
        if (len < 1e-4f) len = 1.0f;
        float nx = -dy / len, ny = dx / len;
        left[i] = v2(p[i].x + nx * w[i], p[i].y + ny * w[i]);
        right[i] = v2(p[i].x - nx * w[i], p[i].y - ny * w[i]);
    }
    V2 poly[40];
    int m = 0;
    for (int i = 0; i < n; i++) poly[m++] = left[i];
    for (int i = n - 1; i >= 0; i--) poly[m++] = right[i];
    polyfill(u, poly, m, fill);
    float xy[40];
    for (int i = 0; i < n; i++) {
        xy[i * 2] = left[i].x;
        xy[i * 2 + 1] = left[i].y;
    }
    ink_taper(u, xy, n, weight, weight * 0.6f, ink);
    for (int i = 0; i < n; i++) {
        xy[i * 2] = right[i].x;
        xy[i * 2 + 1] = right[i].y;
    }
    ink_taper(u, xy, n, weight, weight * 0.6f, ink);
}

static void hair_back(Ui *u, const Fig *g, uint32_t base, uint32_t shade,
                      uint32_t hi, uint32_t ink) {
    const CharSpec *c = g->c;
    float hx = g->head_cx, hy = g->head_cy;
    float rx = g->head_rx, ry = g->head_ry;
    uint32_t dark = ui_mix(base, ink, 0.25f);
    (void)shade;
    (void)hi;
    switch (c->hair) {
        case HAIR_CORTO:
            break;
        case HAIR_MELENA:
        case HAIR_COLETA: {
            float hem = g->shoulder + g->hh * 0.55f;
            V2 ctrl[10] = {
                v2(hx - rx * 1.22f, hy - ry * 0.55f),
                v2(hx - rx * 1.38f, hy + ry * 0.55f),
                v2(hx - rx * 1.28f, hem - g->hh * 0.30f),
                v2(hx - rx * 0.78f, hem),
                v2(hx, hem + g->hh * 0.06f),
                v2(hx + rx * 0.78f, hem),
                v2(hx + rx * 1.28f, hem - g->hh * 0.30f),
                v2(hx + rx * 1.38f, hy + ry * 0.55f),
                v2(hx + rx * 1.22f, hy - ry * 0.55f),
            };
            blob(u, ctrl, 9, dark, ink, g->inkw * 0.8f, NULL);
            for (int i = -2; i <= 2; i++) {
                float x = hx + (float)i * rx * 0.45f;
                float xy[6] = {x, hy + ry * 0.2f, x + rx * 0.08f,
                               hy + ry * 1.1f, x + rx * 0.02f, hem - 2.0f};
                ink_curve(u, xy, 3, 4, g->inkw * 0.7f, 0.4f,
                          with_alpha(shade, 0.9f));
            }
            break;
        }
        case HAIR_LARGO: {
            float hem = g->hip + g->hh * 1.05f;
            V2 ctrl[12] = {
                v2(hx - rx * 1.24f, hy - ry * 0.60f),
                v2(hx - rx * 1.50f, hy + ry * 0.80f),
                v2(hx - rx * 1.44f, hem - g->hh * 0.9f),
                v2(hx - rx * 1.12f, hem),
                v2(hx - rx * 0.55f, hem - g->hh * 0.18f),
                v2(hx, hem + g->hh * 0.10f),
                v2(hx + rx * 0.55f, hem - g->hh * 0.18f),
                v2(hx + rx * 1.12f, hem),
                v2(hx + rx * 1.44f, hem - g->hh * 0.9f),
                v2(hx + rx * 1.50f, hy + ry * 0.80f),
                v2(hx + rx * 1.24f, hy - ry * 0.60f),
            };
            blob(u, ctrl, 11, dark, ink, g->inkw * 0.85f, NULL);
            for (int i = -2; i <= 2; i++) {
                float x = hx + (float)i * rx * 0.50f;
                float xy[6] = {x, hy + ry * 0.4f, x + rx * 0.12f,
                               hy + ry * 2.2f, x + rx * 0.04f, hem - 4.0f};
                ink_curve(u, xy, 3, 4, g->inkw * 0.65f, 0.4f,
                          with_alpha(shade, 0.85f));
            }
            break;
        }
        case HAIR_PUNTAS: {
            ui_ellipse(u, hx, hy + ry * 0.30f, rx * 1.10f, ry * 0.92f, dark);
            for (int k = 0; k < 9; k++) {
                float a = -PI * 0.95f + (float)k * (PI * 0.90f / 8.0f);
                float len = (k & 1) ? rx * 1.75f : rx * 1.35f;
                V2 tip = v2(hx + cosf(a) * len, hy + sinf(a) * len * 0.95f);
                V2 b0 = v2(hx + cosf(a - 0.22f) * rx * 0.6f,
                           hy + sinf(a - 0.22f) * ry * 0.75f);
                V2 b1 = v2(hx + cosf(a + 0.22f) * rx * 0.6f,
                           hy + sinf(a + 0.22f) * ry * 0.75f);
                V2 tri[3] = {b0, tip, b1};
                polyfill(u, tri, 3, base);
                ui_line(u, b0.x, b0.y, tip.x, tip.y, g->inkw * 0.75f, ink);
                ui_line(u, b1.x, b1.y, tip.x, tip.y, g->inkw * 0.75f, ink);
            }
            break;
        }
        case HAIR_RIZADO: {
            for (int k = 0; k < 9; k++) {
                float a = -PI * 1.05f + (float)k * (PI * 1.05f / 8.0f);
                float rr = rx * (0.42f + 0.10f * (float)(k & 1));
                V2 p = v2(hx + cosf(a) * rx * 0.95f,
                          hy + sinf(a) * ry * 0.85f + ry * 0.15f);
                ui_circle(u, p.x, p.y, rr, base);
                ui_ring(u, p.x, p.y, rr, g->inkw * 0.7f, 0.0f, 6.283f,
                        with_alpha(ink, 0.55f));
            }
            break;
        }
        case HAIR_MONO: {
            ui_ellipse(u, hx, hy + ry * 0.35f, rx * 1.04f, ry * 0.75f, dark);
            V2 bun = v2(hx + rx * 0.82f, hy - ry * 0.92f);
            ui_circle(u, bun.x, bun.y, rx * 0.44f, base);
            ui_circle(u, bun.x, bun.y, rx * 0.44f, with_alpha(shade, 0.35f));
            ui_ring(u, bun.x, bun.y, rx * 0.44f, g->inkw * 0.9f, 0.0f, 6.283f,
                    ink);
            ui_line(u, bun.x - rx * 0.5f, bun.y + rx * 0.15f,
                    bun.x + rx * 0.2f, bun.y - rx * 0.8f, g->inkw * 0.8f, ink);
            break;
        }
        case HAIR_UNDERCUT: {
            V2 ctrl[6] = {v2(hx - rx * 0.2f, hy - ry * 0.9f),
                          v2(hx + rx * 0.9f, hy - ry * 0.85f),
                          v2(hx + rx * 1.25f, hy + ry * 0.4f),
                          v2(hx + rx * 0.95f, hy + ry * 0.95f),
                          v2(hx + rx * 0.2f, hy + ry * 0.75f),
                          v2(hx - rx * 0.2f, hy + ry * 0.1f)};
            blob(u, ctrl, 6, dark, ink, g->inkw * 0.7f, NULL);
            break;
        }
        default:
            break;
    }
    /* Coleta: tubo que sale de la nuca. */
    if (c->hair == HAIR_COLETA) {
        V2 p[5] = {v2(hx + rx * 0.95f, hy - ry * 0.15f),
                   v2(hx + rx * 1.55f, hy + ry * 0.55f),
                   v2(hx + rx * 1.70f, hy + ry * 1.35f),
                   v2(hx + rx * 1.45f, hy + ry * 2.05f),
                   v2(hx + rx * 1.15f, hy + ry * 2.15f)};
        float w[5] = {rx * 0.30f, rx * 0.30f, rx * 0.22f, rx * 0.12f,
                      rx * 0.03f};
        ribbon(u, p, w, 5, base, ink, g->inkw * 0.8f);
        ui_line(u, p[0].x - rx * 0.22f, p[0].y - rx * 0.16f,
                p[0].x + rx * 0.22f, p[0].y + rx * 0.16f, g->inkw * 1.6f,
                ui_mix(base, ink, 0.4f));
    }
}

static void hair_front(Ui *u, const Fig *g, uint32_t base, uint32_t shade,
                       uint32_t hi, uint32_t ink) {
    const CharSpec *c = g->c;
    float rx = g->head_rx;
    uint32_t dark = ui_mix(base, ink, 0.18f);
    (void)shade;

    /* Gorro superior: cubre el cráneo hasta la línea de nacimiento. */
    V2 cap[9];
    int n = 0;
    cap[n++] = hp(g, -1.02f, 0.04f);
    cap[n++] = hp(g, -0.99f, -0.55f);
    cap[n++] = hp(g, -0.62f, -0.95f);
    cap[n++] = hp(g, 0.0f, -1.05f);
    cap[n++] = hp(g, 0.62f, -0.95f);
    cap[n++] = hp(g, 0.99f, -0.55f);
    cap[n++] = hp(g, 1.02f, 0.04f);
    cap[n++] = hp(g, 0.55f, -0.40f);
    cap[n++] = hp(g, -0.55f, -0.40f);
    polyfill(u, cap, n, base);
    /* Sombra en la raíz del flequillo. */
    V2 root[4] = {hp(g, -0.62f, -0.62f), hp(g, 0.62f, -0.62f),
                  hp(g, 0.55f, -0.26f), hp(g, -0.55f, -0.26f)};
    polyfill(u, root, 4, with_alpha(dark, 0.55f));

    /* Mechones del flequillo con puntas afiladas. */
    int locks = 6;
    float depth = 0.10f, sweep = 0.0f;
    switch (c->hair) {
        case HAIR_CORTO: locks = 5; depth = 0.03f; break;
        case HAIR_PUNTAS: locks = 7; depth = 0.19f; break;
        case HAIR_MELENA: locks = 6; depth = 0.12f; break;
        case HAIR_MONO: locks = 5; depth = 0.08f; break;
        case HAIR_UNDERCUT: locks = 6; depth = 0.15f; sweep = 0.42f; break;
        case HAIR_LARGO: locks = 7; depth = 0.15f; break;
        case HAIR_RIZADO: locks = 7; depth = 0.08f; break;
        default: break;
    }
    for (int i = 0; i < locks; i++) {
        float t = (float)i / (float)(locks - 1);
        float cx = -0.82f + 1.64f * t;
        float hw = 1.64f / (float)locks * 0.72f;
        float tipy = -0.09f - depth * (0.55f + 0.45f * (float)((i * 7) % 3) / 2.0f);
        V2 a = hp(g, cx - hw, -0.42f);
        V2 b = hp(g, cx + hw, -0.42f);
        V2 tip = hp(g, cx + sweep * (t - 0.5f) * 1.6f, tipy);
        V2 tri[3] = {a, b, tip};
        polyfill(u, tri, 3, (i & 1) ? dark : base);
        ui_line(u, a.x, a.y, tip.x, tip.y, g->inkw * (i & 1 ? 0.65f : 0.9f), ink);
        ui_line(u, b.x, b.y, tip.x, tip.y, g->inkw * 0.55f, ink);
    }
    /* Puntas que sobresalen por encima del cráneo. */
    if (c->hair == HAIR_PUNTAS || c->hair == HAIR_RIZADO) {
        for (int i = -1; i <= 1; i += 2) {
            V2 a = hp(g, (float)i * 0.55f, -1.00f);
            V2 tip = hp(g, (float)i * 0.95f, -1.48f);
            V2 b = hp(g, (float)i * 0.10f, -1.02f);
            V2 tri[3] = {a, tip, b};
            polyfill(u, tri, 3, base);
            ui_line(u, a.x, a.y, tip.x, tip.y, g->inkw * 0.8f, ink);
            ui_line(u, b.x, b.y, tip.x, tip.y, g->inkw * 0.6f, ink);
        }
    }

    /* Brillo: banda quebrada, no un degradado. */
    for (int k = 0; k < 4; k++) {
        float x0 = -0.55f + (float)k * 0.34f;
        V2 a = hp(g, x0, -0.60f);
        V2 b = hp(g, x0 + 0.22f, -0.52f);
        ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 1.3f, with_alpha(hi, 0.75f));
    }
    /* Líneas de mechón. */
    for (int k = -2; k <= 2; k++) {
        V2 a = hp(g, (float)k * 0.18f, -0.95f);
        V2 b = hp(g, (float)k * 0.26f + 0.05f, -0.42f);
        ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.5f,
                with_alpha(ink, 0.5f));
    }

    /* Mechones laterales largos. */
    if (c->hair == HAIR_MELENA || c->hair == HAIR_LARGO ||
        c->hair == HAIR_COLETA || c->hair == HAIR_MONO) {
        for (int s = -1; s <= 1; s += 2) {
            float hem = (c->hair == HAIR_LARGO) ? g->shoulder + g->hh * 1.2f
                                                : g->chin + g->hh * 0.34f;
            V2 q[4] = {hp(g, (float)s * 1.02f, -0.28f),
                       hp(g, (float)s * 1.30f, 0.10f),
                       v2(g->head_cx + (float)s * (rx * 1.26f), hem),
                       v2(g->head_cx + (float)s * (rx * 1.02f), hem + g->hh * 0.06f)};
            polyfill(u, q, 4, base);
            ui_line(u, q[0].x, q[0].y, q[2].x, q[2].y, g->inkw * 0.8f, ink);
            ui_line(u, q[1].x, q[1].y, q[3].x, q[3].y, g->inkw * 0.9f, ink);
            ui_line(u, q[2].x, q[2].y, q[3].x, q[3].y, g->inkw * 0.8f, ink);
        }
    }
    /* La raya y el borde del gorro. */
    V2 top = hp(g, 0.0f, -1.05f);
    V2 part = hp(g, 0.0f, -0.55f);
    ui_line(u, top.x, top.y, part.x, part.y, g->inkw * 0.6f,
            with_alpha(ink, 0.55f));
}

/* --- Piernas ------------------------------------------------------------- */

static void shoe(Ui *u, const Fig *g, V2 ank, int side, uint32_t base,
                 uint32_t ink, int boot) {
    float w = g->hh * 0.085f;
    float toe = g->hh * 0.17f;
    float lift = boot ? g->hh * 0.72f : g->hh * 0.10f;
    V2 p[6];
    p[0] = v2(ank.x - (float)side * w, ank.y - lift);
    p[1] = v2(ank.x + (float)side * w * 0.9f, ank.y - lift);
    p[2] = v2(ank.x + (float)side * (w + toe), ank.y + g->hh * 0.12f);
    p[3] = v2(ank.x + (float)side * (w + toe * 0.9f), g->sole);
    p[4] = v2(ank.x - (float)side * w * 1.0f, g->sole);
    p[5] = v2(ank.x - (float)side * w * 1.1f, ank.y + g->hh * 0.18f);
    polyfill(u, p, 6, base);
    /* Suela. */
    V2 s[4] = {p[3], p[4], v2(p[4].x, g->sole - g->hh * 0.035f),
               v2(p[3].x, g->sole - g->hh * 0.035f)};
    polyfill(u, s, 4, ui_mix(base, ink, 0.55f));
    polyink(u, p, 6, ink, g->inkw * 0.9f);
    ui_line(u, p[0].x, p[0].y, p[1].x, p[1].y, g->inkw * 0.8f,
            with_alpha(ink, 0.7f));
    if (boot) {
        ui_line(u, p[0].x + (float)side * w * 0.3f, p[0].y + g->hh * 0.22f,
                p[2].x - (float)side * toe * 0.2f, p[0].y + g->hh * 0.30f,
                g->inkw * 0.5f, with_alpha(ink, 0.6f));
    }
}

static void draw_legs(Ui *u, const Fig *g, uint32_t skin, uint32_t shade,
                      uint32_t ink) {
    int mode = g->c->shading;
    float tm = 1.0f + 0.30f * g->c->thigh + 0.12f * (g->c->muscle - 0.30f);
    float cm = 1.0f + 0.30f * g->c->calf + 0.10f * (g->c->muscle - 0.30f);
    if (tm < 0.55f) tm = 0.55f;
    if (cm < 0.55f) cm = 0.55f;
    for (int s = 0; s < 2; s++) {
        V2 hip = s ? g->hip_r : g->hip_l;
        V2 knee = s ? g->knee_r : g->knee_l;
        V2 ank = s ? g->ank_r : g->ank_l;
        limb_shape(u, hip, knee, g->hh * 0.165f * tm, g->hh * 0.185f * tm,
                   g->hh * 0.105f * tm, g->hh * 0.018f, skin, shade, ink, g->inkw,
                   mode);
        limb_shape(u, knee, ank, g->hh * 0.105f * cm, g->hh * 0.138f * cm,
                   g->hh * 0.062f * cm, g->hh * 0.014f, skin, shade, ink,
                   g->inkw, mode);
        if (mode != SHADE_FLAT) {
            uint32_t hi = skin_hi(skin);
            limb_glow(u, hip, knee, g->hh * 0.165f, hi);
            limb_glow(u, knee, ank, g->hh * 0.105f, hi);
            /* Cuádriceps y gemelo: dos masas, no un tubo. */
            ui_ellipse(u, lerpf(hip.x, knee.x, 0.38f) - g->hh * 0.045f,
                       lerpf(hip.y, knee.y, 0.38f) - g->hh * 0.02f,
                       g->hh * 0.062f, g->hh * 0.105f,
                       with_alpha(hi, 0.16f));
            ui_ellipse(u, lerpf(knee.x, ank.x, 0.30f) - g->hh * 0.03f,
                       lerpf(knee.y, ank.y, 0.30f),
                       g->hh * 0.042f, g->hh * 0.070f,
                       with_alpha(hi, 0.15f));
            /* Línea del vasto externo y del gemelo. */
            V2 dt = v2(knee.x - hip.x, knee.y - hip.y);
            float lt = sqrtf(dt.x * dt.x + dt.y * dt.y);
            if (lt > 1.0f) {
                V2 nt = v2(-dt.y / lt, dt.x / lt);
                V2 q0 = add(hip, mul(nt, g->hh * 0.145f));
                V2 q1 = add(knee, mul(nt, g->hh * 0.085f));
                ui_line(u, q0.x, q0.y, q1.x, q1.y, g->inkw * 0.45f,
                        with_alpha(shade, 0.40f));
                V2 r0 = add(hip, mul(nt, -g->hh * 0.115f));
                V2 r1 = add(knee, mul(nt, -g->hh * 0.070f));
                ui_line(u, r0.x, r0.y, r1.x, r1.y, g->inkw * 0.38f,
                        with_alpha(shade, 0.30f));
            }
            V2 dc = v2(ank.x - knee.x, ank.y - knee.y);
            float lc = sqrtf(dc.x * dc.x + dc.y * dc.y);
            if (lc > 1.0f) {
                V2 nc = v2(-dc.y / lc, dc.x / lc);
                V2 c0 = add(knee, mul(nc, g->hh * 0.085f));
                V2 c1 = add(ank, mul(nc, g->hh * 0.045f));
                ui_line(u, c0.x, c0.y, c1.x, c1.y, g->inkw * 0.38f,
                        with_alpha(shade, 0.30f));
            }
        }
        ui_circle(u, knee.x, knee.y, g->hh * 0.062f, skin);
        ui_ring(u, knee.x, knee.y, g->hh * 0.062f, g->inkw * 0.55f, 0.0f,
                6.283f, with_alpha(ink, 0.45f));
        ui_line(u, knee.x - g->hh * 0.06f, knee.y + g->hh * 0.01f,
                knee.x + g->hh * 0.06f, knee.y + g->hh * 0.01f,
                g->inkw * 0.45f, with_alpha(ink, 0.5f));
        if (mode == SHADE_HATCH) {
            for (int k = 0; k < 4; k++) {
                float t = 0.12f + 0.2f * (float)k;
                V2 a = v2(lerpf(hip.x, knee.x, t) + g->hh * 0.05f,
                          lerpf(hip.y, knee.y, t));
                ui_line(u, a.x, a.y, a.x + g->hh * 0.05f, a.y - g->hh * 0.035f,
                        g->inkw * 0.45f, with_alpha(shade, 0.7f));
            }
        }
    }
}

static void draw_pants(Ui *u, const Fig *g, uint32_t base, uint32_t shade,
                       uint32_t ink, int length, int baggy) {
    int mode = g->c->shading;
    for (int s = 0; s < 2; s++) {
        V2 hip = s ? g->hip_r : g->hip_l;
        V2 knee = s ? g->knee_r : g->knee_l;
        V2 ank = s ? g->ank_r : g->ank_l;
        float k = baggy ? 1.18f : 1.06f;
        limb_shape(u, hip, knee, g->hh * 0.170f * k, g->hh * 0.150f * k,
                   g->hh * 0.108f * k, g->hh * 0.004f, base, shade, ink,
                   g->inkw, mode);
        if (length != 1)
            limb_shape(u, knee, ank, g->hh * 0.108f * k, g->hh * 0.112f * k,
                       g->hh * 0.080f * k, g->hh * 0.004f, base, shade, ink,
                       g->inkw, mode);
        else
            ui_line(u, hip.x - g->hh * 0.10f,
                    lerpf(hip.y, knee.y, 0.46f), hip.x + g->hh * 0.10f,
                    lerpf(hip.y, knee.y, 0.46f), g->inkw * 0.9f, ink);
        /* Costura interior y pliegues. */
        V2 mid = v2(lerpf(hip.x, knee.x, 0.5f), lerpf(hip.y, knee.y, 0.5f));
        ui_line(u, hip.x + (float)(s ? 1 : -1) * g->hh * 0.02f, hip.y,
                mid.x, mid.y, g->inkw * 0.45f, with_alpha(ink, 0.5f));
        for (int f = 0; f < 2; f++) {
            float t = 0.55f + 0.18f * (float)f;
            V2 a = v2(lerpf(hip.x, knee.x, t), lerpf(hip.y, knee.y, t));
            ui_line(u, a.x - g->hh * 0.06f, a.y, a.x + g->hh * 0.04f,
                    a.y + g->hh * 0.04f, g->inkw * 0.45f,
                    with_alpha(ink, 0.45f));
        }
    }
    /* Tiro y cintura. */
    ui_line(u, g->hip_cx - g->hw * 0.30f, g->hip - g->hh * 0.02f,
            g->hip_cx + g->hw * 0.30f, g->hip - g->hh * 0.02f, g->inkw * 0.8f,
            ink);
}

static void draw_boots(Ui *u, const Fig *g, uint32_t base, uint32_t ink) {
    for (int s = 0; s < 2; s++) {
        V2 ank = s ? g->ank_r : g->ank_l;
        int side = s ? 1 : -1;
        shoe(u, g, ank, side, base, ink, 1);
    }
}

/* --- Brazos -------------------------------------------------------------- */

static void draw_hand(Ui *u, const Fig *g, V2 wr, V2 el, uint32_t skin,
                      uint32_t ink) {
    float dx = wr.x - el.x, dy = wr.y - el.y;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 1e-3f) len = 1.0f;
    V2 d = v2(dx / len, dy / len);
    V2 q = v2(-d.y, d.x);
    uint32_t shade = ui_mix(skin, ink, 0.22f);
    V2 tip = add(wr, mul(d, g->hh * 0.155f));
    limb_shape(u, wr, tip, g->hh * 0.058f, g->hh * 0.065f, g->hh * 0.048f,
               0.0f, skin, shade, ink, g->inkw * 0.85f, g->c->shading);
    /* Separaciones de dedos: tres muescas cortas, no cinco trazos sueltos. */
    for (int i = -1; i <= 1; i++) {
        V2 a = add(tip, mul(q, (float)i * g->hh * 0.026f));
        a = add(a, mul(d, -g->hh * 0.008f));
        V2 b = add(a, mul(d, -g->hh * 0.038f));
        ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.55f,
                with_alpha(ink, 0.55f));
    }
    /* Pulgar: sale del costado de la palma, no del centro. */
    V2 t0 = add(wr, mul(q, g->hh * 0.045f));
    V2 t1 = add(add(t0, mul(q, g->hh * 0.032f)), mul(d, g->hh * 0.070f));
    ui_line(u, t0.x, t0.y, t1.x, t1.y, g->hh * 0.030f, skin);
    ui_line(u, t0.x, t0.y, t1.x, t1.y, g->inkw * 0.7f, ink);
}

static void draw_arms(Ui *u, const Fig *g, uint32_t skin, uint32_t shade,
                      uint32_t cloth, uint32_t cloth_shade, uint32_t ink) {
    const CharSpec *c = g->c;
    int sleeve = 2; /* 0 = tirantes, 1 = manga corta, 2 = manga larga. */
    int baggy = 0;
    switch (c->outfit) {
        case OUTFIT_TUNICA: sleeve = 2; baggy = 1; break;
        case OUTFIT_ARMADURA: sleeve = 1; break;
        case OUTFIT_ABRIGO: sleeve = 2; baggy = 1; break;
        case OUTFIT_HOODIE:
            sleeve = 2;
            baggy = 1;
            break;
        case OUTFIT_PARKA:
            sleeve = 2;
            baggy = 1;
            break;
        case OUTFIT_VESTIDO: sleeve = 0; break;
        case OUTFIT_GI: sleeve = 0; break;
        default: sleeve = 2; break;
    }
    if (c->base_only && c->base == BASE_NONE) sleeve = 0;
    if (c->base_only && c->base > BASE_NONE) sleeve = 0;
    float am = 1.0f + 0.28f * c->arm_w + 0.15f * (c->muscle - 0.30f);
    if (am < 0.60f) am = 0.60f;
    for (int s = 0; s < 2; s++) {
        V2 sh = s ? g->sh_r : g->sh_l;
        V2 el = s ? g->el_r : g->el_l;
        V2 wr = s ? g->wr_r : g->wr_l;
        float up = g->hh * 0.115f * (baggy ? 1.20f : 1.0f) * am;
        float lo = g->hh * 0.085f * (baggy ? 1.15f : 1.0f) * am;
        int has_upper = sleeve >= 1;
        int has_fore = sleeve >= 2;
        int mode = c->shading;
        uint32_t up_fill = has_upper ? cloth : skin;
        uint32_t up_shade = has_upper ? cloth_shade : shade;
        uint32_t fore_fill = has_fore ? cloth : skin;
        uint32_t fore_shade = has_fore ? cloth_shade : shade;
        ui_circle(u, sh.x, sh.y, up * 1.02f, up_fill);
        limb_shape(u, sh, el, up, up * 1.16f, g->hh * 0.082f,
                   g->hh * 0.014f, up_fill, up_shade, ink, g->inkw, mode);
        if (mode != SHADE_FLAT) {
            uint32_t hi = has_upper ? ui_mix(cloth, 0xFFFFFFFFu, 0.18f)
                                    : skin_hi(skin);
            ui_ellipse(u, sh.x - up * 0.28f, sh.y - up * 0.25f, up * 0.38f,
                       up * 0.30f, with_alpha(hi, 0.25f));
            limb_glow(u, sh, el, up, hi);
        }
        limb_shape(u, el, wr, lo, lo * 1.08f, g->hh * 0.052f,
                   g->hh * 0.007f, fore_fill, fore_shade, ink, g->inkw, mode);
        if (mode != SHADE_FLAT) {
            uint32_t hi = has_fore ? ui_mix(cloth, 0xFFFFFFFFu, 0.18f)
                                   : skin_hi(skin);
            limb_glow(u, el, wr, lo, hi);
            /* Cabeza del antebrazo y tendón del codo. */
            ui_ellipse(u, el.x - lo * 0.18f, el.y - lo * 0.10f, lo * 0.30f,
                       lo * 0.22f, with_alpha(hi, 0.18f));
            /* Contornos musculares: bíceps, tríceps y flexores. */
            V2 du = v2(el.x - sh.x, el.y - sh.y);
            float lu = sqrtf(du.x * du.x + du.y * du.y);
            if (lu > 1.0f) {
                V2 nu = v2(-du.y / lu, du.x / lu);
                V2 u0 = add(sh, mul(nu, up * 0.72f));
                V2 u1 = add(el, mul(nu, up * 0.50f));
                ui_line(u, u0.x, u0.y, u1.x, u1.y, g->inkw * 0.45f,
                        with_alpha(shade, 0.42f));
                V2 t0 = add(sh, mul(nu, -up * 0.62f));
                V2 t1 = add(el, mul(nu, -up * 0.38f));
                ui_line(u, t0.x, t0.y, t1.x, t1.y, g->inkw * 0.38f,
                        with_alpha(shade, 0.34f));
                V2 b0 = add(sh, mul(nu, up * 0.25f));
                V2 b1 = add(el, mul(nu, up * 0.18f));
                b0 = v2(lerpf(b0.x, b1.x, 0.22f), lerpf(b0.y, b1.y, 0.22f));
                b1 = v2(lerpf(sh.x, el.x, 0.80f), lerpf(sh.y, el.y, 0.80f));
                ui_circle(u, b1.x, b1.y, up * 0.16f, with_alpha(shade, 0.22f));
            }
            V2 df = v2(wr.x - el.x, wr.y - el.y);
            float lf = sqrtf(df.x * df.x + df.y * df.y);
            if (lf > 1.0f) {
                V2 nf = v2(-df.y / lf, df.x / lf);
                V2 f0 = add(el, mul(nf, lo * 0.55f));
                V2 f1 = add(wr, mul(nf, lo * 0.30f));
                ui_line(u, f0.x, f0.y, f1.x, f1.y, g->inkw * 0.40f,
                        with_alpha(shade, 0.32f));
            }
        }
        /* Una sola insinuación de codo, sin anillo: el corte de la manga ya
           separa los planos. */
        ui_line(u, el.x - g->hh * 0.02f, el.y + g->hh * 0.01f,
                el.x + g->hh * 0.03f, el.y + g->hh * 0.025f, g->inkw * 0.45f,
                with_alpha(ink, 0.35f));
        if (has_fore) {
            V2 cd = v2(wr.x - el.x, wr.y - el.y);
            float cl = sqrtf(cd.x * cd.x + cd.y * cd.y);
            if (cl > 0.01f) {
                V2 q = v2(-cd.y / cl, cd.x / cl);
                V2 a = add(wr, mul(q, g->hh * 0.06f));
                V2 b = add(wr, mul(q, -g->hh * 0.06f));
                ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 1.1f, ink);
            }
        }
        if (c->outfit == OUTFIT_GI && !has_fore) {
            /* Vendas de antebrazo. */
            for (int k = 0; k < 3; k++) {
                float t = 0.25f + 0.22f * (float)k;
                V2 p0 = v2(lerpf(el.x, wr.x, t), lerpf(el.y, wr.y, t));
                ui_line(u, p0.x - g->hh * 0.05f, p0.y + g->hh * 0.01f,
                        p0.x + g->hh * 0.05f, p0.y - g->hh * 0.01f,
                        g->inkw * 0.8f, ui_mix(cloth, ink, 0.35f));
            }
        }
        draw_hand(u, g, wr, el, skin, ink);
    }
    (void)sleeve;
}

/* --- Torso --------------------------------------------------------------- */

static uint32_t skin_hi(uint32_t skin) {
    return ui_mix(skin, 0xFFFFFFFFu, 0.20f);
}

/** @brief Reflejo suave a lo largo de un miembro (volumen, no mancha). */
static void limb_glow(Ui *u, V2 a, V2 b, float w, uint32_t hi) {
    float dx = b.x - a.x, dy = b.y - a.y;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 1.0f) return;
    for (int k = 1; k <= 4; k++) {
        float t = 0.16f + 0.15f * (float)k;
        float px = lerpf(a.x, b.x, t) - w * 0.30f;
        float py = lerpf(a.y, b.y, t) - w * 0.22f;
        ui_circle(u, px, py, w * (0.30f - 0.035f * (float)k),
                  with_alpha(hi, 0.22f));
    }
}

static void draw_torso(Ui *u, const Fig *g, uint32_t skin, uint32_t shade,
                       uint32_t ink) {
    int mode = g->c->shading;
    band(u, g, g->neck_y, g->hip, -1.0f, 1.0f, skin);
    if (mode != SHADE_FLAT) {
        /* Plano general, luz desde arriba a la izquierda. */
        band(u, g, g->neck_y, g->hip, 0.38f, 1.0f,
             mode == SHADE_CEL ? shade : with_alpha(shade, 0.42f));
        band(u, g, g->neck_y, g->hip, 0.78f, 1.0f,
             with_alpha(shade, mode == SHADE_CEL ? 0.38f : 0.30f));
        band(u, g, g->neck_y, g->hip, -1.0f, -0.76f,
             with_alpha(skin_hi(skin), 0.34f));
    }
    torso_outline(u, g, g->neck_y, g->hip, ink, g->inkw);

    /* Caja torácica: el plano pectoral no es una línea plana. */
    float chest_y = g->bust + g->hh * 0.02f;
    float rib_y = g->waist - (g->waist - g->bust) * 0.18f;
    float rhs = hw_at(g, rib_y) * (mode == SHADE_FLAT ? 1.0f : 0.62f);
    ui_ellipse(u, g->shoulder_cx, rib_y, rhs, g->hh * 0.155f,
               with_alpha(shade, 0.16f));
    ui_ellipse(u, g->shoulder_cx - rhs * 0.28f, chest_y + g->hh * 0.015f,
               rhs * 0.46f, g->hh * 0.085f,
               with_alpha(skin_hi(skin), 0.22f));

    /* Clavículas: dos curvas desde el esternón a los hombros. */
    float clav_y = g->neck_y + g->hh * 0.075f;
    for (int s = -1; s <= 1; s += 2) {
        V2 c0 = v2(g->shoulder_cx + (float)s * g->hh * 0.025f,
                   clav_y + g->hh * 0.02f);
        V2 c1 = v2(g->shoulder_cx + (float)s * g->bw * 0.24f,
                   clav_y - g->hh * 0.005f);
        V2 c2 = v2(g->shoulder_cx + (float)s * g->bw * 0.44f,
                   clav_y + g->hh * 0.015f);
        float xy[4] = {c0.x, c0.y, c1.x, c1.y};
        ink_taper(u, xy, 2, g->inkw * 0.55f, g->inkw * 0.8f,
                  with_alpha(ink, 0.42f));
        float xy2[6] = {c1.x, c1.y, c2.x, c2.y, c2.x, c2.y};
        ink_taper(u, xy2, 2, g->inkw * 0.5f, g->inkw * 0.65f,
                  with_alpha(ink, 0.34f));
        ui_circle(u, g->shoulder_cx + (float)s * g->bw * 0.30f,
                  clav_y + g->hh * 0.005f, g->hh * 0.018f,
                  with_alpha(ink, 0.22f));
    }
    /* Esternón y línea media abdominal. */
    ui_line(u, g->shoulder_cx, clav_y + g->hh * 0.015f, g->shoulder_cx,
            g->bust + g->hh * 0.10f, g->inkw * 0.35f,
            with_alpha(shade, 0.55f));

    /* Volumen del pecho: seno femenino controlado por bust; en masculino,
       volumen pectoral por chest/muscle. */
    float bf = g->c->body == BODY_FEM ? 0.72f + 0.80f * g->c->bust
                                      : 0.72f + 0.55f * g->c->chest;
    if (bf < 0.45f) bf = 0.45f;
    if (g->c->body != BODY_MASC || g->c->chest > 0.35f) {
        for (int s = -1; s <= 1; s += 2) {
            V2 p = v2(g->shoulder_cx + (float)s * g->bw * 0.38f,
                      g->bust + g->hh * 0.025f * (bf - 0.72f));
            ui_ellipse(u, p.x, p.y, g->hh * 0.19f * bf, g->hh * 0.20f * bf,
                       skin);
            ui_ellipse(u, p.x - g->hh * 0.045f, p.y - g->hh * 0.045f,
                       g->hh * 0.095f * bf, g->hh * 0.085f * bf,
                       with_alpha(skin_hi(skin), 0.26f));
            ui_ellipse(u, p.x, p.y + g->hh * 0.10f * bf, g->hh * 0.17f * bf,
                       g->hh * 0.06f * bf, with_alpha(shade, 0.65f));
            ui_line(u, p.x - g->hh * 0.16f * bf, p.y + g->hh * 0.17f * bf,
                    p.x + g->hh * 0.16f * bf, p.y + g->hh * 0.17f * bf,
                    g->inkw * 0.55f, with_alpha(ink, 0.45f));
        }
    } else {
        for (int s = -1; s <= 1; s += 2) {
            V2 p = v2(g->shoulder_cx + (float)s * g->bw * 0.40f,
                      g->bust + g->hh * 0.06f);
            ui_ellipse(u, p.x, p.y, g->hh * 0.155f, g->hh * 0.09f, skin);
            ui_ellipse(u, p.x - g->hh * 0.035f, p.y - g->hh * 0.03f,
                       g->hh * 0.075f, g->hh * 0.035f,
                       with_alpha(skin_hi(skin), 0.22f));
            ui_line(u, p.x - g->hh * 0.15f, p.y + g->hh * 0.025f,
                    p.x + g->hh * 0.15f, p.y + g->hh * 0.025f,
                    g->inkw * 0.55f, with_alpha(ink, 0.42f));
        }
    }
    /* Ombligo y línea abdominal. */
    V2 nav = v2(cx_at(g, g->waist), g->waist + (g->hip - g->waist) * 0.45f);
    ui_ellipse(u, nav.x, nav.y + g->hh * 0.012f, g->hh * 0.035f,
               g->hh * 0.022f, with_alpha(shade, 0.45f));
    ui_circle(u, nav.x, nav.y, g->inkw * 0.50f, with_alpha(ink, 0.55f));
    /* Abdomen: tres pares de inserciones sutiles. */
    for (int row = 0; row < 3; row++) {
        float yy = g->bust + g->hh * (0.22f + 0.11f * (float)row);
        float ww = hw_at(g, yy) * 0.22f;
        ui_line(u, g->shoulder_cx - ww, yy, g->shoulder_cx + ww, yy,
                g->inkw * 0.34f, with_alpha(ink, 0.22f));
    }
    /* Crestas ilíacas: el torso termina en hueso, no en un corte. */
    for (int s = -1; s <= 1; s += 2) {
        V2 h0 = v2(g->hip_cx + (float)s * g->hw * 0.28f,
                   g->hip - g->hh * 0.015f);
        V2 h1 = v2(g->hip_cx + (float)s * g->hw * 0.80f,
                   g->hip - g->hh * 0.055f);
        float xy[4] = {h0.x, h0.y, h1.x, h1.y};
        ink_taper(u, xy, 2, g->inkw * 0.5f, g->inkw * 0.7f,
                  with_alpha(ink, 0.35f));
    }
    if (g->c->outfit == OUTFIT_GI || g->c->outfit == OUTFIT_TUNICA) {
        ui_line(u, g->shoulder_cx, g->bust + g->hh * 0.12f, nav.x,
                nav.y - g->hh * 0.08f, g->inkw * 0.4f,
                with_alpha(ink, 0.35f));
    }
}

/** @brief Pelvis de estudio anatómico: silueta neutra, sin detalle genital. */
static void draw_study_pelvis(Ui *u, const Fig *g, uint32_t skin,
                              uint32_t shade, uint32_t ink) {
    float y0 = g->hip - g->hh * 0.10f;
    band(u, g, y0, g->crotch, -1.0f, 1.0f, skin);
    if (g->c->shading != SHADE_FLAT) {
        band(u, g, y0, g->crotch, 0.40f, 1.0f, with_alpha(shade, 0.34f));
        band(u, g, y0, g->crotch, -1.0f, -0.66f,
             with_alpha(skin_hi(skin), 0.22f));
    }
    ui_line(u, cx_at(g, y0) - hw_at(g, y0), y0,
            g->hip_cx - g->hw * 0.50f, g->crotch, g->inkw * 0.7f,
            with_alpha(ink, 0.70f));
    ui_line(u, cx_at(g, y0) + hw_at(g, y0), y0,
            g->hip_cx + g->hw * 0.50f, g->crotch, g->inkw * 0.7f,
            with_alpha(ink, 0.70f));
}

/* --- Ropa ---------------------------------------------------------------- */

typedef struct {
    uint32_t skin, skin_shade, ink;
    uint32_t cloth, cloth_shade, cloth_hi, accent;
} Palette;

/** @brief Banda entre un borde exterior y un borde interior que se abre. */
static void draw_lower(Ui *u, const Fig *g, const Palette *p) {
    const CharSpec *c = g->c;
    uint32_t denim = ui_mix(0x2E3748FFu, p->cloth_shade, 0.20f);
    uint32_t leather = 0x2A2320FFu;
    /* Piernas desnudas: la ropa las cubre cuando corresponde. */
    draw_legs(u, g, p->skin, p->skin_shade, p->ink);
    switch (c->outfit) {
        case OUTFIT_CHAQUETA:
            draw_pants(u, g, denim, ui_mix(denim, p->ink, 0.30f), p->ink, 0, 0);
            draw_boots(u, g, leather, p->ink);
            break;
        case OUTFIT_TUNICA: {
            draw_pants(u, g, ui_mix(0x23262EFFu, p->cloth_shade, 0.2f),
                       ui_mix(0x15171CFFu, p->ink, 0.4f), p->ink, 0, 0);
            draw_boots(u, g, leather, p->ink);
            break;
        }
        case OUTFIT_ARMADURA: {
            draw_pants(u, g, ui_mix(0x23262EFFu, p->ink, 0.25f),
                       ui_mix(0x15171CFFu, p->ink, 0.5f), p->ink, 0, 0);
            for (int s = 0; s < 2; s++) {
                V2 knee = s ? g->knee_r : g->knee_l;
                V2 ank = s ? g->ank_r : g->ank_l;
                capsule(u, knee, ank, g->hh * 0.125f, g->hh * 0.080f,
                        p->cloth_hi);
                capsule(u, v2(knee.x, knee.y), v2(ank.x, ank.y - g->hh * 0.02f),
                        g->hh * 0.135f, g->hh * 0.090f, p->cloth);
                capsule_outline(u, knee, ank, g->hh * 0.135f, g->hh * 0.090f,
                                p->ink, g->inkw);
                ui_circle(u, knee.x, knee.y, g->hh * 0.065f, p->cloth_hi);
                ui_ring(u, knee.x, knee.y, g->hh * 0.065f, g->inkw * 0.8f, 0,
                        6.283f, p->ink);
                ui_circle(u, knee.x + g->hh * 0.04f, knee.y - g->hh * 0.03f,
                          g->inkw * 0.7f, with_alpha(p->ink, 0.7f));
            }
            draw_boots(u, g, ui_mix(p->cloth, p->ink, 0.30f), p->ink);
            break;
        }
        case OUTFIT_ABRIGO: {
            draw_pants(u, g, ui_mix(0x262A34FFu, p->cloth_shade, 0.25f),
                       ui_mix(0x16181EFFu, p->ink, 0.4f), p->ink, 0, 0);
            draw_boots(u, g, leather, p->ink);
            break;
        }
        case OUTFIT_HOODIE:
            draw_pants(u, g, p->cloth, p->cloth_shade, p->ink, 0, 1);
            draw_boots(u, g, 0xE8E2D6FFu, p->ink);
            break;
        case OUTFIT_VESTIDO: {
            shoe(u, g, g->ank_l, -1, p->accent, p->ink, 0);
            shoe(u, g, g->ank_r, 1, p->accent, p->ink, 0);
            break;
        }
        case OUTFIT_TRAJE:
            draw_pants(u, g, p->cloth_shade, ui_mix(p->cloth_shade, p->ink, 0.3f),
                       p->ink, 0, 0);
            shoe(u, g, g->ank_l, -1, 0x1B1714FFu, p->ink, 0);
            shoe(u, g, g->ank_r, 1, 0x1B1714FFu, p->ink, 0);
            break;
        case OUTFIT_GI:
            draw_pants(u, g, p->cloth, p->cloth_shade, p->ink, 0, 1);
            for (int s = 0; s < 2; s++) {
                V2 ank = s ? g->ank_r : g->ank_l;
                for (int k = 0; k < 3; k++) {
                    V2 a = v2(ank.x - g->hh * 0.07f,
                              ank.y + g->hh * 0.02f + (float)k * g->hh * 0.045f);
                    V2 b = v2(ank.x + g->hh * 0.07f,
                              a.y + g->hh * 0.012f);
                    ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 1.1f,
                            ui_mix(0xE8E2D6FFu, p->ink, 0.35f));
                }
            }
            break;
        case OUTFIT_CAMISA:
            draw_pants(u, g, p->cloth_shade,
                       ui_mix(p->cloth_shade, p->ink, 0.3f), p->ink, 0, 0);
            shoe(u, g, g->ank_l, -1, 0x1B1714FFu, p->ink, 0);
            shoe(u, g, g->ank_r, 1, 0x1B1714FFu, p->ink, 0);
            break;
        case OUTFIT_CHALECO:
            draw_pants(u, g, ui_mix(p->cloth_shade, 0x2A2E38FFu, 0.35f),
                       ui_mix(p->cloth_shade, p->ink, 0.35f), p->ink, 0, 0);
            shoe(u, g, g->ank_l, -1, 0x1B1714FFu, p->ink, 0);
            shoe(u, g, g->ank_r, 1, 0x1B1714FFu, p->ink, 0);
            break;
        case OUTFIT_MONO:
            draw_pants(u, g, p->cloth, p->cloth_shade, p->ink, 0, 0);
            draw_boots(u, g, ui_mix(p->cloth_shade, p->ink, 0.45f), p->ink);
            break;
        case OUTFIT_PARKA:
            draw_pants(u, g, ui_mix(0x2A2E36FFu, p->cloth_shade, 0.25f),
                       ui_mix(0x181A20FFu, p->ink, 0.4f), p->ink, 0, 0);
            draw_boots(u, g, leather, p->ink);
            break;
        default:
            break;
    }
}

/** @brief Pelvis vestida: cubre el triángulo entre las piernas. */
static void draw_pelvis(Ui *u, const Fig *g, const Palette *p) {
    const CharSpec *c = g->c;
    uint32_t col;
    switch (c->outfit) {
        case OUTFIT_CHAQUETA:
            col = ui_mix(0x2E3748FFu, p->cloth_shade, 0.20f);
            break;
        case OUTFIT_TRAJE:
            col = p->cloth_shade;
            break;
        case OUTFIT_ABRIGO:
        case OUTFIT_ARMADURA:
            col = ui_mix(0x262A34FFu, p->cloth_shade, 0.25f);
            break;
        case OUTFIT_HOODIE:
            col = p->cloth;
            break;
        case OUTFIT_VESTIDO:
            col = p->cloth;
            break;
        case OUTFIT_GI:
            col = p->cloth;
            break;
        case OUTFIT_CAMISA:
        case OUTFIT_CHALECO:
            col = ui_mix(p->cloth_shade, 0x2A2E38FFu, 0.25f);
            break;
        case OUTFIT_MONO:
            col = p->cloth;
            break;
        case OUTFIT_PARKA:
            col = ui_mix(0x2A2E36FFu, p->cloth_shade, 0.25f);
            break;
        default:
            col = ui_mix(0x23262EFFu, p->cloth_shade, 0.2f);
            break;
    }
    float y0 = g->hip - g->hh * 0.10f;
    band(u, g, y0, g->crotch, -1, 1, col);
    if (c->shading != SHADE_FLAT)
        band(u, g, y0, g->crotch, 0.45f, 1.0f,
             c->shading == SHADE_CEL ? ui_mix(col, p->ink, 0.18f)
                                     : with_alpha(ui_mix(col, p->ink, 0.18f),
                                                  0.55f));
    float yl = y0, yb = g->crotch;
    ui_line(u, cx_at(g, yl) - hw_at(g, yl), yl, g->hip_cx - g->hw * 0.50f, yb,
            g->inkw * 0.7f, p->ink);
    ui_line(u, cx_at(g, yl) + hw_at(g, yl), yl, g->hip_cx + g->hw * 0.50f, yb,
            g->inkw * 0.7f, p->ink);
    ui_line(u, g->hip_cx, yb, g->hip_cx, yb + g->hh * 0.10f, g->inkw * 0.6f,
            p->ink);
}

/** @brief Faldas y faldones que se dibujan por delante del torso. */
static void draw_skirt(Ui *u, const Fig *g, const Palette *p) {
    const CharSpec *c = g->c;
    float ytop = g->waist;
    if (c->outfit == OUTFIT_TUNICA || c->outfit == OUTFIT_VESTIDO) {
        float ybot = c->outfit == OUTFIT_TUNICA ? g->knee + g->hh * 0.30f
                                                : g->knee + g->hh * 0.12f;
        float topw = hw_at(g, ytop) * 1.08f;
        float botw = g->hw * (c->outfit == OUTFIT_TUNICA ? 1.55f : 1.62f);
        V2 q[6] = {v2(cx_at(g, ytop) - topw, ytop),
                   v2(cx_at(g, ytop) + topw, ytop),
                   v2(g->hip_cx + botw, ybot),
                   v2(g->hip_cx + botw * 0.52f, ybot + g->hh * 0.015f),
                   v2(g->hip_cx - botw * 0.52f, ybot + g->hh * 0.015f),
                   v2(g->hip_cx - botw, ybot)};
        polyfill(u, q, 6, p->cloth);
        V2 qs[4] = {v2(cx_at(g, ytop) + topw * 0.22f, ytop),
                    v2(cx_at(g, ytop) + topw, ytop),
                    v2(g->hip_cx + botw, ybot),
                    v2(g->hip_cx + botw * 0.24f, ybot)};
        polyfill(u, qs, 4, with_alpha(p->cloth_shade, 0.9f));
        polyink(u, q, 6, p->ink, g->inkw * 0.9f);
        for (int i = -2; i <= 2; i++) {
            V2 a = v2(g->hip_cx + (float)i * topw * 0.36f, ytop + 3);
            V2 b = v2(g->hip_cx + (float)i * botw * 0.44f, ybot);
            ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.5f,
                    with_alpha(p->ink, 0.42f));
        }
    } else if (c->outfit == OUTFIT_ABRIGO) {
        float ybot = g->ankle - g->hh * 0.28f;
        V2 l[4] = {v2(cx_at(g, ytop) - hw_at(g, ytop) * 1.02f, ytop),
                   v2(cx_at(g, ytop) + hw_at(g, ytop) * 1.02f, ytop),
                   v2(g->hip_cx + g->hw * 1.32f, ybot),
                   v2(g->hip_cx - g->hw * 1.32f, ybot)};
        polyfill(u, l, 4, p->cloth);
        V2 gap[4] = {v2(g->hip_cx - g->hw * 0.22f, ytop + 2),
                     v2(g->hip_cx + g->hw * 0.22f, ytop + 2),
                     v2(g->hip_cx + g->hw * 0.46f, ybot),
                     v2(g->hip_cx - g->hw * 0.46f, ybot)};
        polyfill(u, gap, 4, ui_mix(p->cloth_shade, p->ink, 0.35f));
        polyink(u, l, 4, p->ink, g->inkw);
        ui_line(u, gap[0].x, gap[0].y, gap[3].x, gap[3].y, g->inkw * 0.9f,
                p->ink);
        ui_line(u, gap[1].x, gap[1].y, gap[2].x, gap[2].y, g->inkw * 0.9f,
                p->ink);
        for (int i = 0; i < 3; i++) {
            float y = lerpf(ytop + g->hh * 0.4f, ybot - g->hh * 0.2f,
                            (float)i / 2.0f);
            ui_line(u, g->hip_cx - g->hw * 1.2f, y, g->hip_cx - g->hw * 0.4f,
                    y + g->hh * 0.06f, g->inkw * 0.5f,
                    with_alpha(p->ink, 0.45f));
            ui_line(u, g->hip_cx + g->hw * 1.2f, y + g->hh * 0.04f,
                    g->hip_cx + g->hw * 0.42f, y + g->hh * 0.10f,
                    g->inkw * 0.5f, with_alpha(p->ink, 0.4f));
        }
        /* Bajo del abrigo: una curva, no una línea rígida. */
        float hem[12];
        int hn = 0;
        for (int i = 0; i <= 5; i++) {
            float t = (float)i / 5.0f;
            hem[hn++] = lerpf(g->hip_cx - g->hw * 1.32f,
                              g->hip_cx + g->hw * 1.32f, t);
            hem[hn++] = ybot + g->hh * 0.025f * sinf(t * PI);
        }
        ink_curve(u, hem, 6, 4, g->inkw, g->inkw, p->ink);
    }
}

static void draw_upper(Ui *u, const Fig *g, const Palette *p) {
    const CharSpec *c = g->c;
    float sc = g->shoulder_cx, hh = g->hh;
    uint32_t shirt = 0xEDE6D8FFu;

    switch (c->outfit) {
        case OUTFIT_CHAQUETA: {
            band(u, g, g->neck_y, g->hip, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip, 0.42f, 1.0f, p->cloth_shade);
            /* Camiseta en el escote. */
            V2 v[3] = {v2(sc - g->bw * 0.42f, g->shoulder + hh * 0.02f),
                       v2(sc + g->bw * 0.42f, g->shoulder + hh * 0.02f),
                       v2(sc, g->bust + hh * 0.16f)};
            polyfill(u, v, 3, shirt);
            ui_line(u, v[0].x, v[0].y, v[2].x, v[2].y, g->inkw * 0.9f, p->ink);
            ui_line(u, v[1].x, v[1].y, v[2].x, v[2].y, g->inkw * 0.9f, p->ink);
            /* Cuello. */
            V2 col[4] = {v2(sc - g->nw * 1.65f, g->neck_y + hh * 0.01f),
                         v2(sc - g->bw * 0.44f, g->shoulder + hh * 0.05f),
                         v2(sc + g->bw * 0.44f, g->shoulder + hh * 0.05f),
                         v2(sc + g->nw * 1.65f, g->neck_y + hh * 0.01f)};
            polyfill(u, col, 4, p->cloth_shade);
            polyink(u, col, 4, p->ink, g->inkw * 0.7f);
            /* Solapas. */
            V2 lap[4] = {v2(sc - g->sw * 0.72f, g->shoulder + 2),
                         v2(sc - g->bw * 0.24f, g->bust + hh * 0.12f),
                         v2(sc - g->bw * 0.05f, g->bust + hh * 0.20f),
                         v2(sc - g->bw * 0.62f, g->shoulder + hh * 0.06f)};
            polyfill(u, lap, 4, p->cloth_shade);
            polyink(u, lap, 4, p->ink, g->inkw * 0.8f);
            V2 lap2[4] = {v2(sc + g->sw * 0.72f, g->shoulder + 2),
                          v2(sc + g->bw * 0.24f, g->bust + hh * 0.12f),
                          v2(sc + g->bw * 0.05f, g->bust + hh * 0.20f),
                          v2(sc + g->bw * 0.62f, g->shoulder + hh * 0.06f)};
            polyfill(u, lap2, 4, p->cloth_shade);
            polyink(u, lap2, 4, p->ink, g->inkw * 0.8f);
            /* Cremallera y bolsillos. */
            ui_line(u, sc, g->bust + hh * 0.18f, sc, g->hip, g->inkw * 0.9f,
                    p->ink);
            ui_circle(u, sc, g->bust + hh * 0.22f, g->inkw * 1.1f, p->accent);
            for (int s = -1; s <= 1; s += 2)
                ui_line(u, sc + (float)s * g->bw * 0.86f, g->waist,
                        sc + (float)s * g->bw * 0.52f, g->waist + hh * 0.12f,
                        g->inkw * 0.6f, with_alpha(p->ink, 0.6f));
            band(u, g, g->hip - hh * 0.05f, g->hip + hh * 0.01f, -1, 1,
                 p->cloth_shade);
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_TUNICA: {
            band(u, g, g->neck_y, g->hip, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip, 1.0f, 0.42f, p->cloth_shade);
            /* Escote cruzado. */
            V2 v[3] = {v2(sc - g->sw * 0.55f, g->shoulder + 2),
                       v2(sc + g->sw * 0.55f, g->shoulder + 2),
                       v2(sc, g->bust + hh * 0.12f)};
            polyfill(u, v, 3, p->skin);
            ui_line(u, v[0].x, v[0].y, v[2].x, v[2].y, g->inkw * 1.1f, p->ink);
            ui_line(u, v[1].x, v[1].y, v[2].x, v[2].y, g->inkw * 1.1f, p->ink);
            ui_line(u, v[0].x, v[0].y, sc + g->bw * 0.5f, g->hip,
                    g->inkw * 0.9f, with_alpha(p->ink, 0.8f));
            ui_line(u, v[1].x, v[1].y, sc - g->bw * 0.5f, g->hip,
                    g->inkw * 0.9f, with_alpha(p->ink, 0.8f));
            /* Fajín. */
            band(u, g, g->waist - hh * 0.08f, g->waist + hh * 0.07f, -1, 1,
                 p->accent);
            ui_circle(u, sc + g->ww * 0.55f, g->waist, hh * 0.075f,
                      ui_mix(p->accent, p->ink, 0.2f));
            ui_ring(u, sc + g->ww * 0.55f, g->waist, hh * 0.075f, g->inkw,
                    0.0f, 6.283f, p->ink);
            V2 r0 = v2(sc + g->ww * 0.5f, g->waist + hh * 0.06f);
            V2 r1 = v2(sc + g->ww * 0.75f, g->waist + hh * 0.38f);
            ui_line(u, r0.x, r0.y, r1.x, r1.y, g->inkw * 1.4f, p->accent);
            ui_line(u, r0.x, r0.y, r1.x - g->ww * 0.2f, r1.y - hh * 0.04f,
                    g->inkw * 1.1f, with_alpha(p->accent, 0.8f));
            band(u, g, g->hip - hh * 0.03f, g->hip + hh * 0.01f, -1, 1,
                 ui_mix(p->cloth, p->ink, 0.18f));
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_ARMADURA: {
            band(u, g, g->neck_y, g->crotch, -1, 1,
                 ui_mix(0x23262EFFu, p->ink, 0.2f));
            V2 pl[7] = {v2(sc - g->sw * 0.96f, g->shoulder),
                        v2(sc + g->sw * 0.96f, g->shoulder),
                        v2(sc + g->bw * 1.0f, g->bust + hh * 0.10f),
                        v2(sc + g->ww * 0.80f, g->waist),
                        v2(sc, g->waist + hh * 0.18f),
                        v2(sc - g->ww * 0.80f, g->waist),
                        v2(sc - g->bw * 1.0f, g->bust + hh * 0.10f)};
            polyfill(u, pl, 7, p->cloth);
            V2 ps[5] = {v2(sc + g->sw * 0.10f, g->shoulder),
                        v2(sc + g->sw * 0.96f, g->shoulder),
                        v2(sc + g->bw * 1.0f, g->bust + hh * 0.10f),
                        v2(sc + g->ww * 0.80f, g->waist),
                        v2(sc + g->ww * 0.12f, g->waist + hh * 0.05f)};
            polyfill(u, ps, 5, with_alpha(p->cloth_shade, 0.85f));
            polyink(u, pl, 7, p->ink, g->inkw * 1.1f);
            ui_line(u, sc, g->shoulder + hh * 0.04f, sc, g->waist + hh * 0.10f,
                    g->inkw * 1.2f, p->ink);
            ui_line(u, sc - g->sw * 0.55f, g->bust + hh * 0.04f,
                    sc + g->sw * 0.55f, g->bust + hh * 0.04f, g->inkw * 0.7f,
                    with_alpha(p->ink, 0.7f));
            for (int s = -1; s <= 1; s += 2) {
                ui_line(u, sc + (float)s * g->sw * 0.70f, g->shoulder + hh * 0.05f,
                        sc + (float)s * g->bw * 0.80f, g->bust + hh * 0.05f,
                        g->inkw * 0.6f, with_alpha(p->ink, 0.6f));
                ui_circle(u, sc + (float)s * g->bw * 0.62f,
                          g->bust + hh * 0.16f, g->inkw * 0.9f, p->cloth_hi);
            }
            /* Collar. */
            ui_ring(u, sc, g->neck_y + hh * 0.02f, g->nw * 1.8f, hh * 0.055f,
                    -PI * 0.95f, PI * 0.95f, p->cloth_hi);
            ui_ring(u, sc, g->neck_y + hh * 0.02f, g->nw * 1.8f, g->inkw * 0.6f,
                    -PI * 0.95f, PI * 0.95f, p->ink);
            band(u, g, g->waist - hh * 0.02f, g->waist + hh * 0.08f, -1, 1,
                 ui_mix(p->cloth_shade, p->ink, 0.25f));
            ui_circle(u, sc, g->waist + hh * 0.03f, hh * 0.06f, p->accent);
            ui_ring(u, sc, g->waist + hh * 0.03f, hh * 0.06f, g->inkw * 0.8f,
                    0, 6.283f, p->ink);
            break;
        }
        case OUTFIT_ABRIGO: {
            band(u, g, g->neck_y, g->hip + hh * 0.02f, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip + hh * 0.02f, 0.46f, 1.0f,
                 p->cloth_shade);
            V2 v[3] = {v2(sc - g->bw * 0.36f, g->shoulder + hh * 0.02f),
                       v2(sc + g->bw * 0.36f, g->shoulder + hh * 0.02f),
                       v2(sc, g->bust + hh * 0.20f)};
            polyfill(u, v, 3, shirt);
            ui_line(u, v[0].x, v[0].y, v[2].x, v[2].y, g->inkw * 0.9f, p->ink);
            ui_line(u, v[1].x, v[1].y, v[2].x, v[2].y, g->inkw * 0.9f, p->ink);
            /* Cuello alto y bufanda. */
            ui_rrect(u, ui_rect(sc - g->nw * 2.0f, g->neck_y - hh * 0.02f,
                                g->nw * 4.0f, hh * 0.26f),
                     6.0f, p->cloth_shade);
            ui_rrect_outline(u, ui_rect(sc - g->nw * 2.0f,
                                        g->neck_y - hh * 0.02f, g->nw * 4.0f,
                                        hh * 0.26f),
                             6.0f, g->inkw * 0.8f, p->ink);
            band(u, g, g->shoulder - hh * 0.02f, g->shoulder + hh * 0.08f, -1, 1,
                 p->accent);
            /* Solapas y botones. */
            for (int s = -1; s <= 1; s += 2) {
                V2 lap[4] = {v2(sc + (float)s * g->sw * 0.62f, g->shoulder + 2),
                             v2(sc + (float)s * g->bw * 0.18f,
                                g->bust + hh * 0.10f),
                             v2(sc + (float)s * g->bw * 0.06f, g->hip),
                             v2(sc + (float)s * g->bw * 0.70f,
                                g->shoulder + hh * 0.06f)};
                polyfill(u, lap, 4, p->cloth_shade);
                polyink(u, lap, 4, p->ink, g->inkw * 0.7f);
            }
            for (int i = 0; i < 3; i++)
                ui_circle(u, sc + g->bw * 0.30f,
                          g->bust + hh * (0.15f + 0.20f * (float)i), hh * 0.024f,
                          p->accent);
            band(u, g, g->waist - hh * 0.04f, g->waist + hh * 0.04f, -1, 1,
                 ui_mix(p->cloth_shade, p->ink, 0.30f));
            ui_rrect(u, ui_rect(sc - g->ww * 0.35f, g->waist - hh * 0.045f,
                                g->ww * 0.70f, hh * 0.09f),
                     3.0f, p->accent);
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_HOODIE: {
            /* Capucha detrás de la cabeza. */
            ui_ellipse(u, sc, g->shoulder - hh * 0.06f, g->sw * 0.80f,
                       hh * 0.34f, p->cloth_shade);
            ui_ellipse(u, sc, g->shoulder - hh * 0.02f, g->sw * 0.55f,
                       hh * 0.22f, ui_mix(p->cloth_shade, p->ink, 0.35f));
            band(u, g, g->neck_y, g->hip, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip, 1.0f, 0.40f, p->cloth_shade);
            /* Bolsillo canguro. */
            ui_rrect(u, ui_rect(sc - g->bw * 0.66f, g->waist - hh * 0.02f,
                                g->bw * 1.32f, hh * 0.34f),
                     8.0f, with_alpha(p->cloth_shade, 0.9f));
            ui_rrect_outline(u, ui_rect(sc - g->bw * 0.66f,
                                        g->waist - hh * 0.02f, g->bw * 1.32f,
                                        hh * 0.34f),
                             8.0f, g->inkw * 0.7f, with_alpha(p->ink, 0.7f));
            /* Cordones. */
            for (int s = -1; s <= 1; s += 2) {
                ui_line(u, sc + (float)s * g->nw * 0.8f, g->shoulder - hh * 0.02f,
                        sc + (float)s * g->nw * 1.5f, g->bust - hh * 0.02f,
                        g->inkw * 0.8f, p->accent);
                ui_circle(u, sc + (float)s * g->nw * 1.5f,
                          g->bust - hh * 0.02f, g->inkw * 0.8f, p->accent);
            }
            band(u, g, g->hip - hh * 0.06f, g->hip, -1, 1, p->cloth_shade);
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_VESTIDO: {
            band(u, g, g->neck_y, g->waist, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->waist, 1.0f, 0.42f, p->cloth_shade);
            /* Escote corazón. */
            V2 neck[5] = {v2(sc - g->bw * 0.58f, g->shoulder + hh * 0.02f),
                          v2(sc - g->bw * 0.22f, g->bust - hh * 0.02f),
                          v2(sc, g->bust + hh * 0.10f),
                          v2(sc + g->bw * 0.22f, g->bust - hh * 0.02f),
                          v2(sc + g->bw * 0.58f, g->shoulder + hh * 0.02f)};
            polyfill(u, neck, 5, p->skin);
            for (int i = 0; i < 4; i++)
                ui_line(u, neck[i].x, neck[i].y, neck[i + 1].x, neck[i + 1].y,
                        g->inkw * 0.9f, p->ink);
            /* Tirantes. */
            for (int s = -1; s <= 1; s += 2) {
                V2 a = v2(sc + (float)s * g->bw * 0.52f, g->bust);
                V2 b = v2(sc + (float)s * g->sw * 0.55f, g->shoulder);
                ui_line(u, a.x, a.y, b.x, b.y, hh * 0.045f, p->cloth_shade);
                ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.6f, p->ink);
            }
            band(u, g, g->waist - hh * 0.06f, g->waist + hh * 0.02f, -1, 1,
                 p->accent);
            torso_outline(u, g, g->shoulder, g->waist, p->ink, g->inkw);
            break;
        }
        case OUTFIT_TRAJE: {
            band(u, g, g->neck_y, g->hip, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip, 0.44f, 1.0f, p->cloth_shade);
            /* Camisa y corbata. */
            V2 sh[3] = {v2(sc - g->bw * 0.34f, g->shoulder + hh * 0.02f),
                        v2(sc + g->bw * 0.34f, g->shoulder + hh * 0.02f),
                        v2(sc, g->bust + hh * 0.08f)};
            polyfill(u, sh, 3, shirt);
            ui_line(u, sh[0].x, sh[0].y, sh[2].x, sh[2].y, g->inkw * 0.8f,
                    p->ink);
            ui_line(u, sh[1].x, sh[1].y, sh[2].x, sh[2].y, g->inkw * 0.8f,
                    p->ink);
            V2 tie[4] = {v2(sc, g->shoulder + hh * 0.02f),
                         v2(sc + g->nw * 0.55f, g->shoulder + hh * 0.14f),
                         v2(sc, g->bust + hh * 0.34f),
                         v2(sc - g->nw * 0.55f, g->shoulder + hh * 0.14f)};
            polyfill(u, tie, 4, p->accent);
            polyink(u, tie, 4, p->ink, g->inkw * 0.7f);
            for (int s = -1; s <= 1; s += 2) {
                V2 lap[4] = {v2(sc + (float)s * g->sw * 0.60f, g->shoulder + 2),
                             v2(sc + (float)s * g->bw * 0.10f, g->bust),
                             v2(sc + (float)s * g->bw * 0.04f, g->hip),
                             v2(sc + (float)s * g->bw * 0.72f,
                                g->shoulder + hh * 0.05f)};
                polyfill(u, lap, 4, p->cloth_shade);
                polyink(u, lap, 4, p->ink, g->inkw * 0.7f);
            }
            for (int i = 0; i < 2; i++)
                ui_circle(u, sc + g->bw * 0.22f,
                          g->bust + hh * (0.20f + 0.20f * (float)i),
                          hh * 0.022f, p->accent);
            for (int s = -1; s <= 1; s += 2)
                ui_line(u, sc + (float)s * g->bw * 0.75f, g->bust + hh * 0.18f,
                        sc + (float)s * g->bw * 0.95f, g->bust + hh * 0.18f,
                        g->inkw * 0.6f, with_alpha(p->ink, 0.6f));
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_GI: {
            band(u, g, g->neck_y, g->hip, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip, 1.0f, 0.45f, p->cloth_shade);
            V2 v[3] = {v2(sc - g->sw * 0.52f, g->shoulder + 2),
                       v2(sc + g->sw * 0.52f, g->shoulder + 2),
                       v2(sc, g->bust + hh * 0.16f)};
            polyfill(u, v, 3, p->skin);
            ui_line(u, v[0].x, v[0].y, v[2].x, v[2].y, g->inkw * 1.2f, p->ink);
            ui_line(u, v[1].x, v[1].y, v[2].x, v[2].y, g->inkw * 1.2f, p->ink);
            ui_line(u, v[0].x, g->shoulder + hh * 0.14f, sc + g->ww * 0.7f,
                    g->waist, g->inkw * 0.9f, p->ink);
            band(u, g, g->waist - hh * 0.07f, g->waist + hh * 0.02f, -1, 1,
                 p->accent);
            ui_circle(u, sc, g->waist - hh * 0.02f, hh * 0.055f,
                      ui_mix(p->accent, p->ink, 0.2f));
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_CAMISA: {
            band(u, g, g->neck_y, g->hip, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip, 1.0f, 0.48f, p->cloth_shade);
            V2 v[3] = {v2(sc - g->nw * 2.2f, g->neck_y),
                       v2(sc + g->nw * 2.2f, g->neck_y),
                       v2(sc, g->bust + hh * 0.08f)};
            polyfill(u, v, 3, shirt);
            ui_line(u, v[0].x, v[0].y, v[2].x, v[2].y, g->inkw * 0.9f, p->ink);
            ui_line(u, v[1].x, v[1].y, v[2].x, v[2].y, g->inkw * 0.9f, p->ink);
            for (int s = -1; s <= 1; s += 2) {
                V2 col[3] = {v2(sc + (float)s * g->nw * 2.3f, g->neck_y),
                             v2(sc + (float)s * g->bw * 0.34f,
                                g->shoulder + hh * 0.02f),
                             v2(sc + (float)s * g->nw * 0.2f,
                                g->shoulder + hh * 0.10f)};
                polyfill(u, col, 3, shirt);
                polyink(u, col, 3, p->ink, g->inkw * 0.6f);
            }
            ui_line(u, sc, g->bust + hh * 0.06f, sc, g->hip, g->inkw * 0.8f,
                    p->ink);
            for (int i = 0; i < 4; i++)
                ui_circle(u, sc, g->bust + hh * (0.12f + 0.18f * (float)i),
                          hh * 0.022f, p->accent);
            for (int s = -1; s <= 1; s += 2)
                ui_line(u, sc + (float)s * g->bw * 0.62f,
                        g->bust + hh * 0.12f, sc + (float)s * g->bw * 0.46f,
                        g->bust + hh * 0.12f, g->inkw * 0.6f,
                        with_alpha(p->ink, 0.6f));
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_CHALECO: {
            band(u, g, g->neck_y, g->hip, -1, 1, shirt);
            band(u, g, g->neck_y, g->hip, 1.0f, 0.42f,
                 ui_mix(shirt, p->ink, 0.10f));
            for (int s = -1; s <= 1; s += 2) {
                V2 v[5] = {v2(sc + (float)s * g->sw * 0.72f, g->shoulder),
                           v2(sc + (float)s * g->bw * 0.92f,
                              g->bust + hh * 0.10f),
                           v2(sc + (float)s * g->ww * 0.86f, g->hip),
                           v2(sc + (float)s * g->bw * 0.18f, g->hip),
                           v2(sc + (float)s * g->bw * 0.10f,
                              g->bust + hh * 0.08f)};
                polyfill(u, v, 5, p->cloth);
                polyink(u, v, 5, p->ink, g->inkw * 0.8f);
            }
            V2 nv[3] = {v2(sc - g->nw * 1.5f, g->neck_y),
                        v2(sc + g->nw * 1.5f, g->neck_y),
                        v2(sc, g->bust + hh * 0.06f)};
            polyfill(u, nv, 3, p->skin);
            ui_line(u, nv[0].x, nv[0].y, nv[2].x, nv[2].y, g->inkw * 0.9f,
                    p->ink);
            ui_line(u, nv[1].x, nv[1].y, nv[2].x, nv[2].y, g->inkw * 0.9f,
                    p->ink);
            for (int i = 0; i < 3; i++)
                ui_circle(u, sc, g->bust + hh * (0.20f + 0.18f * (float)i),
                          hh * 0.022f, p->accent);
            torso_outline(u, g, g->shoulder, g->hip, p->ink, g->inkw);
            break;
        }
        case OUTFIT_MONO: {
            band(u, g, g->neck_y, g->crotch, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->crotch, 1.0f, 0.44f, p->cloth_shade);
            V2 mv[3] = {v2(sc - g->nw * 1.6f, g->neck_y),
                        v2(sc + g->nw * 1.6f, g->neck_y),
                        v2(sc, g->bust + hh * 0.10f)};
            polyfill(u, mv, 3, shirt);
            ui_line(u, mv[0].x, mv[0].y, mv[2].x, mv[2].y, g->inkw * 0.8f,
                    p->ink);
            ui_line(u, mv[1].x, mv[1].y, mv[2].x, mv[2].y, g->inkw * 0.8f,
                    p->ink);
            ui_line(u, sc, g->neck_y, sc, g->crotch, g->inkw * 0.9f, p->ink);
            band(u, g, g->waist - hh * 0.05f, g->waist + hh * 0.03f, -1, 1,
                 p->accent);
            for (int s = -1; s <= 1; s += 2)
                ui_rrect(u, ui_rect(sc + (float)s * g->bw * 0.42f - hh * 0.12f,
                                    g->bust + hh * 0.18f, hh * 0.24f,
                                    hh * 0.16f),
                         3.0f, with_alpha(p->cloth_shade, 0.9f));
            torso_outline(u, g, g->shoulder, g->crotch, p->ink, g->inkw);
            break;
        }
        case OUTFIT_PARKA: {
            ui_ellipse(u, sc, g->shoulder - hh * 0.05f, g->sw * 0.86f,
                       hh * 0.36f, p->cloth_shade);
            band(u, g, g->neck_y, g->hip + hh * 0.16f, -1, 1, p->cloth);
            band(u, g, g->neck_y, g->hip + hh * 0.16f, 1.0f, 0.42f,
                 p->cloth_shade);
            ui_rrect(u, ui_rect(sc - g->nw * 1.8f, g->neck_y - hh * 0.03f,
                                g->nw * 3.6f, hh * 0.20f),
                     6.0f, p->cloth_shade);
            ui_line(u, sc, g->neck_y, sc, g->hip + hh * 0.14f, g->inkw * 1.0f,
                    p->ink);
            ui_circle(u, sc, g->bust + hh * 0.12f, g->inkw * 1.0f, p->accent);
            for (int s = -1; s <= 1; s += 2) {
                ui_rrect(u, ui_rect(sc + (float)s * g->bw * 0.62f - hh * 0.13f,
                                    g->waist + hh * 0.02f, hh * 0.26f,
                                    hh * 0.22f),
                         4.0f, with_alpha(p->cloth_shade, 0.9f));
                ui_line(u, sc + (float)s * g->nw * 0.9f,
                        g->shoulder - hh * 0.02f, sc + (float)s * g->nw * 1.4f,
                        g->bust, g->inkw * 0.8f, p->accent);
            }
            band(u, g, g->waist - hh * 0.04f, g->waist + hh * 0.03f, -1, 1,
                 ui_mix(p->cloth_shade, p->ink, 0.25f));
            torso_outline(u, g, g->shoulder, g->hip + hh * 0.14f, p->ink,
                          g->inkw);
            break;
        }
        default:
            break;
    }
}

static void draw_extras(Ui *u, const Fig *g, const Palette *p) {
    const CharSpec *c = g->c;
    if (c->outfit == OUTFIT_ARMADURA) {
        for (int s = 0; s < 2; s++) {
            V2 sh = s ? g->sh_r : g->sh_l;
            V2 el = s ? g->el_r : g->el_l;
            V2 wr = s ? g->wr_r : g->wr_l;
            ui_ellipse(u, sh.x, sh.y - g->hh * 0.02f, g->hh * 0.24f,
                       g->hh * 0.17f, p->cloth);
            ui_ellipse(u, sh.x, sh.y - g->hh * 0.02f, g->hh * 0.24f,
                       g->hh * 0.17f, with_alpha(p->cloth_shade, 0.55f));
            ui_ring(u, sh.x, sh.y - g->hh * 0.02f, g->hh * 0.17f, g->inkw,
                    0, 6.283f, p->ink);
            ui_circle(u, sh.x, sh.y - g->hh * 0.05f, g->inkw, p->cloth_hi);
            /* Brazal. */
            capsule(u, el, wr, g->hh * 0.092f, g->hh * 0.075f,
                    ui_mix(p->cloth, p->ink, 0.12f));
            capsule_outline(u, el, wr, g->hh * 0.092f, g->hh * 0.075f, p->ink,
                            g->inkw);
            ui_line(u, el.x, el.y + g->hh * 0.03f, wr.x, wr.y - g->hh * 0.01f,
                    g->inkw * 0.6f, with_alpha(p->ink, 0.6f));
        }
    }
    if (c->outfit == OUTFIT_VESTIDO) {
        for (int s = 0; s < 2; s++) {
            V2 sh = s ? g->sh_r : g->sh_l;
            ui_ellipse(u, sh.x, sh.y + g->hh * 0.02f, g->hh * 0.15f,
                       g->hh * 0.11f, p->cloth_shade);
            ui_ring(u, sh.x, sh.y + g->hh * 0.02f, g->hh * 0.11f, g->inkw * 0.7f,
                    0, 6.283f, with_alpha(p->ink, 0.6f));
        }
    }
}

/* --- Prendas base de estudio -------------------------------------------- */

typedef struct {
    uint32_t fabric, shade, trim;
} BaseMat;

static BaseMat base_mat(int style) {
    BaseMat m;
    switch (style) {
        case BASE_1800:
            m.fabric = 0xF2E7D5FFu;
            m.shade = 0xD6C3A8FFu;
            m.trim = 0xFFFFF8FFu;
            break;
        case BASE_1900:
            m.fabric = 0xEEE2D0FFu;
            m.shade = 0xCDB79CFFu;
            m.trim = 0xF8F0E2FFu;
            break;
        case BASE_1920:
            m.fabric = 0xE8D5C4FFu;
            m.shade = 0xC9AE97FFu;
            m.trim = 0xF7E8DAFFu;
            break;
        case BASE_1950:
            m.fabric = 0xF3DFCEFFu;
            m.shade = 0xD4B69FFFu;
            m.trim = 0xD9A08FFFu;
            break;
        case BASE_1980:
            m.fabric = 0x333941FFu;
            m.shade = 0x20252BFFu;
            m.trim = 0xE8E2D6FFu;
            break;
        default:
            m.fabric = 0x2B2932FFu;
            m.shade = 0x1A181EFFu;
            m.trim = 0xC9A6A0FFu;
            break;
    }
    return m;
}

static void base_skirt(Ui *u, const Fig *g, float ytop, float ybot,
                       float flare, uint32_t fabric, uint32_t shade,
                       uint32_t ink) {
    float topw = hw_at(g, ytop) * 1.06f;
    float botw = g->hw * flare;
    V2 q[6] = {v2(cx_at(g, ytop) - topw, ytop),
               v2(cx_at(g, ytop) + topw, ytop),
               v2(g->hip_cx + botw, ybot),
               v2(g->hip_cx + botw * 0.5f, ybot + g->hh * 0.015f),
               v2(g->hip_cx - botw * 0.5f, ybot + g->hh * 0.015f),
               v2(g->hip_cx - botw, ybot)};
    polyfill(u, q, 6, fabric);
    V2 qs[4] = {v2(cx_at(g, ytop) + topw * 0.2f, ytop),
                v2(cx_at(g, ytop) + topw, ytop),
                v2(g->hip_cx + botw, ybot),
                v2(g->hip_cx + botw * 0.22f, ybot)};
    polyfill(u, qs, 4, with_alpha(shade, 0.9f));
    polyink(u, q, 6, ink, g->inkw * 0.9f);
    for (int i = -2; i <= 2; i++) {
        V2 a = v2(g->hip_cx + (float)i * topw * 0.34f, ytop + 3);
        V2 b = v2(g->hip_cx + (float)i * botw * 0.42f, ybot);
        ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.45f,
                with_alpha(ink, 0.4f));
    }
}

/**
 * @brief Dibuja la figura base de estudio (ropa interior histórica opaca).
 *
 * Es una capa de referencia para leer la anatomía bajo la ropa: cobertura
 * completa, sin transparencias y sin contenido explícito. No sustituye al
 * vestuario; se activa desde «Ropa».
 */
static void draw_base(Ui *u, const Fig *g, int style, uint32_t skin) {
    if (style <= BASE_NONE || style >= BASE_COUNT) return;
    BaseMat m = base_mat(style);
    uint32_t ink = 0x2A211CFFu;
    int mode = SHADE_CEL;

    /* Medias: 1800–1950. */
    if (style <= BASE_1950) {
        for (int s = 0; s < 2; s++) {
            V2 knee = s ? g->knee_r : g->knee_l;
            V2 ank = s ? g->ank_r : g->ank_l;
            limb_shape(u, knee, ank, g->hh * 0.140f, g->hh * 0.128f,
                       g->hh * 0.070f, 0, m.fabric, m.shade, ink, g->inkw,
                       mode);
            ui_line(u, knee.x - g->hh * 0.07f, knee.y + g->hh * 0.02f,
                    knee.x + g->hh * 0.07f, knee.y + g->hh * 0.02f,
                    g->inkw * 0.9f, m.trim);
            ui_line(u, knee.x - g->hh * 0.07f, knee.y + g->hh * 0.03f,
                    knee.x + g->hh * 0.07f, knee.y + g->hh * 0.03f,
                    g->inkw * 0.6f, ink);
        }
    }

    /* Piernas: drawers, knickers, leggings. */
    for (int s = 0; s < 2; s++) {
        V2 hip = s ? g->hip_r : g->hip_l;
        V2 knee = s ? g->knee_r : g->knee_l;
        V2 ank = s ? g->ank_r : g->ank_l;
        V2 end = knee;
        float w0 = g->hh * 0.185f, w1 = g->hh * 0.125f;
        uint32_t fabric = m.fabric;
        if (style == BASE_1800 || style == BASE_1900) {
            end = v2(lerpf(hip.x, knee.x, 0.94f), lerpf(hip.y, knee.y, 0.94f));
        } else if (style == BASE_1920) {
            end = v2(lerpf(hip.x, knee.x, 0.45f), lerpf(hip.y, knee.y, 0.45f));
        } else if (style == BASE_1950) {
            end = v2(lerpf(hip.x, knee.x, 0.38f), lerpf(hip.y, knee.y, 0.38f));
            w0 = g->hh * 0.195f;
            w1 = g->hh * 0.150f;
        } else if (style == BASE_1980) {
            end = ank;
            w0 = g->hh * 0.160f;
            w1 = g->hh * 0.070f;
        } else {
            end = v2(lerpf(hip.x, knee.x, 0.22f), lerpf(hip.y, knee.y, 0.22f));
            w0 = g->hh * 0.180f;
            w1 = g->hh * 0.160f;
        }
        limb_shape(u, hip, end, w0, w1, w1 * 0.82f, 0, fabric, m.shade, ink,
                   g->inkw, mode);
        if (style == BASE_1800 || style == BASE_1900) {
            ui_line(u, end.x - g->hh * 0.085f, end.y - g->hh * 0.01f,
                    end.x + g->hh * 0.085f, end.y - g->hh * 0.01f,
                    g->inkw * 0.8f, m.trim);
            ui_line(u, end.x - g->hh * 0.075f, end.y + g->hh * 0.015f,
                    end.x + g->hh * 0.075f, end.y + g->hh * 0.015f,
                    g->inkw * 0.6f, ink);
        }
    }

    /* Pelvis cubierta. */
    band(u, g, g->hip - g->hh * 0.09f, g->crotch, -1, 1, m.fabric);
    band(u, g, g->hip - g->hh * 0.09f, g->crotch, 0.45f, 1.0f,
         with_alpha(m.shade, 0.9f));
    float yy = g->hip - g->hh * 0.09f;
    ui_line(u, cx_at(g, yy) - hw_at(g, yy), yy, g->hip_cx - g->hw * 0.50f,
            g->crotch, g->inkw * 0.7f, ink);
    ui_line(u, cx_at(g, yy) + hw_at(g, yy), yy, g->hip_cx + g->hw * 0.50f,
            g->crotch, g->inkw * 0.7f, ink);

    /* Braguita moderna / 1980: abertura de pierna. */
    if (style == BASE_1980 || style == BASE_MODERN) {
        for (int s = -1; s <= 1; s += 2)
            ui_line(u, g->hip_cx + (float)s * g->hw * 0.92f,
                    g->hip - g->hh * 0.02f, g->hip_cx,
                    g->crotch + g->hh * 0.01f, g->inkw * 0.6f,
                    with_alpha(ink, 0.7f));
    }

    /* Pies: media si hay medias, piel si no. */
    for (int s = 0; s < 2; s++) {
        V2 ank = s ? g->ank_r : g->ank_l;
        uint32_t foot = (style <= BASE_1950 || style == BASE_1980) ? m.fabric
                                                                  : skin;
        shoe(u, g, ank, s ? 1 : -1, foot, ink, 0);
    }

    /* Slip / camisa / combinación. */
    if (style == BASE_1800 || style == BASE_1900) {
        base_skirt(u, g, g->waist - g->hh * 0.02f, g->knee - g->hh * 0.02f,
                   1.30f, m.fabric, m.shade, ink);
    } else if (style == BASE_1920 || style == BASE_1950) {
        base_skirt(u, g, g->waist, g->knee + g->hh * 0.06f, 1.14f, m.fabric,
                   m.shade, ink);
    } else if (style == BASE_MODERN) {
        base_skirt(u, g, g->waist, g->knee - g->hh * 0.18f, 1.10f, m.fabric,
                   m.shade, ink);
    }

    /* Torso: camisa, combinación, camisola, corsé o sujetador. */
    float ytop = (style == BASE_1800 || style == BASE_1900)
                     ? g->neck_y
                     : g->bust - g->hh * 0.06f;
    if (style == BASE_1920 || style == BASE_MODERN) {
        band(u, g, ytop, g->hip, -1, 1, m.fabric);
        band(u, g, ytop, g->hip, 0.45f, 1.0f, with_alpha(m.shade, 0.9f));
        torso_outline(u, g, ytop, g->hip, ink, g->inkw * 0.9f);
        band(u, g, g->hip - g->hh * 0.03f, g->hip, -1, 1, m.trim);
        for (int s = -1; s <= 1; s += 2) {
            V2 a = v2(g->shoulder_cx + (float)s * g->bw * 0.52f, ytop + 2);
            V2 b = v2(g->shoulder_cx + (float)s * g->sw * 0.55f,
                      g->shoulder + g->hh * 0.02f);
            ui_line(u, a.x, a.y, b.x, b.y, g->hh * 0.035f, m.fabric);
            ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.5f, ink);
        }
    } else if (style == BASE_1980) {
        band(u, g, g->bust - g->hh * 0.05f, g->bust + g->hh * 0.14f, -1, 1,
             m.fabric);
        band(u, g, g->bust - g->hh * 0.05f, g->bust + g->hh * 0.14f, 0.45f,
             1.0f, with_alpha(m.shade, 0.9f));
        band(u, g, g->bust + g->hh * 0.10f, g->bust + g->hh * 0.14f, -1, 1,
             m.trim);
        torso_outline(u, g, g->bust - g->hh * 0.05f,
                      g->bust + g->hh * 0.14f, ink, g->inkw * 0.8f);
        ui_line(u, g->shoulder_cx, g->bust - g->hh * 0.04f, g->shoulder_cx,
                g->bust + g->hh * 0.13f, g->inkw * 0.7f, ink);
        for (int s = -1; s <= 1; s += 2) {
            V2 a = v2(g->shoulder_cx + (float)s * g->bw * 0.48f,
                      g->bust - g->hh * 0.02f);
            V2 b = v2(g->shoulder_cx + (float)s * g->sw * 0.55f,
                      g->shoulder + g->hh * 0.02f);
            ui_line(u, a.x, a.y, b.x, b.y, g->hh * 0.030f, m.fabric);
            ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.45f, ink);
        }
    }

    /* Camisa 1800/1900: mangas cortas y cuello. */
    if (style == BASE_1800 || style == BASE_1900) {
        for (int s = -1; s <= 1; s += 2) {
            V2 sh = v2(g->shoulder_cx + (float)s * g->sw * 0.80f,
                       g->shoulder + g->hh * 0.02f);
            ui_ellipse(u, sh.x, sh.y, g->hh * 0.14f, g->hh * 0.10f, m.fabric);
            ui_ring(u, sh.x, sh.y, g->hh * 0.10f, g->inkw * 0.6f, 0, 6.283f,
                    ink);
        }
    }

    /* Corsé / stays 1800–1900. */
    if (style == BASE_1800 || style == BASE_1900) {
        float y0 = g->bust - g->hh * 0.02f;
        float y1 = g->waist + g->hh * 0.04f;
        band(u, g, y0, y1, -1, 1, with_alpha(m.trim, 0.9f));
        band(u, g, y0, y1, 0.48f, 1.0f, with_alpha(m.shade, 0.8f));
        torso_outline(u, g, y0, y1, ink, g->inkw);
        for (int k = -3; k <= 3; k++) {
            float xx = g->shoulder_cx + (float)k * g->ww * 0.16f;
            ui_line(u, xx, y0 + g->hh * 0.03f, xx, y1 - g->hh * 0.02f,
                    g->inkw * 0.7f, with_alpha(ink, 0.7f));
        }
        ui_line(u, g->shoulder_cx, y0 + g->hh * 0.02f, g->shoulder_cx,
                y1 - g->hh * 0.02f, g->inkw * 1.1f, ink);
        ui_line(u, g->shoulder_cx - g->ww * 0.75f, g->waist,
                g->shoulder_cx + g->ww * 0.75f, g->waist, g->inkw * 0.7f,
                ink);
    }

    /* Sujetador 1950. */
    if (style == BASE_1950) {
        float y0 = g->bust - g->hh * 0.03f;
        float y1 = g->bust + g->hh * 0.13f;
        band(u, g, y0, y1, -1, 1, m.fabric);
        band(u, g, y0, y1, 0.45f, 1.0f, with_alpha(m.shade, 0.9f));
        torso_outline(u, g, y0, y1, ink, g->inkw * 0.8f);
        ui_line(u, g->shoulder_cx, y0 + 2, g->shoulder_cx, y1,
                g->inkw * 0.8f, with_alpha(ink, 0.7f));
        band(u, g, y1 - g->hh * 0.025f, y1, -1, 1, m.trim);
        for (int s = -1; s <= 1; s += 2) {
            V2 a = v2(g->shoulder_cx + (float)s * g->bw * 0.50f, y0 + 2);
            V2 b = v2(g->shoulder_cx + (float)s * g->sw * 0.55f,
                      g->shoulder + g->hh * 0.02f);
            ui_line(u, a.x, a.y, b.x, b.y, g->hh * 0.028f, m.fabric);
            ui_line(u, a.x, a.y, b.x, b.y, g->inkw * 0.45f, ink);
        }
    }

    /* Faja 1950 sobre la cadera. */
    if (style == BASE_1950) {
        float y0 = g->waist - g->hh * 0.05f;
        float y1 = g->hip + g->hh * 0.10f;
        band(u, g, y0, y1, -1, 1, m.fabric);
        band(u, g, y0, y1, 0.45f, 1.0f, with_alpha(m.shade, 0.9f));
        torso_outline(u, g, y0, y1, ink, g->inkw * 0.9f);
        ui_line(u, g->shoulder_cx - g->ww * 0.7f, y0 + g->hh * 0.02f,
                g->shoulder_cx + g->ww * 0.7f, y0 + g->hh * 0.02f,
                g->inkw * 0.8f, ink);
    }

    (void)yy;
}

static void draw_neck(Ui *u, const Fig *g, const Palette *p) {    V2 chin = g->chin_pt;
    float nw = g->hh * 0.135f;
    V2 q[4] = {v2(chin.x - nw, chin.y - g->hh * 0.01f),
               v2(chin.x + nw, chin.y - g->hh * 0.01f),
               v2(g->shoulder_cx + nw * 1.25f, g->shoulder + g->hh * 0.03f),
               v2(g->shoulder_cx - nw * 1.25f, g->shoulder + g->hh * 0.03f)};
    polyfill(u, q, 4, p->skin);
    V2 sh[4] = {v2(chin.x + nw * 0.1f, chin.y), v2(chin.x + nw, chin.y),
                v2(g->shoulder_cx + nw * 1.25f, g->shoulder + g->hh * 0.03f),
                v2(g->shoulder_cx + nw * 0.1f, g->shoulder + g->hh * 0.03f)};
    polyfill(u, sh, 4, with_alpha(p->skin_shade, 0.55f));
    /* Volumen del cuello: luz a la izquierda y trapecio hacia el hombro. */
    ui_ellipse(u, chin.x - nw * 0.42f, chin.y + g->hh * 0.045f, nw * 0.30f,
               g->hh * 0.055f, with_alpha(skin_hi(p->skin), 0.28f));
    for (int s = -1; s <= 1; s += 2) {
        V2 t0 = v2(g->shoulder_cx + (float)s * nw * 0.55f,
                   chin.y + g->hh * 0.02f);
        V2 t1 = v2(g->shoulder_cx + (float)s * g->bw * 0.30f,
                   g->shoulder + g->hh * 0.015f);
        float xy[4] = {t0.x, t0.y, t1.x, t1.y};
        ink_taper(u, xy, 2, g->inkw * 0.45f, g->inkw * 0.65f,
                  with_alpha(p->skin_shade, 0.55f));
    }
    /* Sombra bajo la barbilla. */
    ui_ellipse(u, chin.x, chin.y + g->hh * 0.025f, nw * 1.1f, g->hh * 0.035f,
               with_alpha(p->skin_shade, 0.55f));
    polyink(u, q, 4, p->ink, g->inkw * 0.9f);
}

/* --- Fondo --------------------------------------------------------------- */

static uint32_t hash32(uint32_t x) {
    x ^= x >> 16;
    x *= 0x7FEB352Du;
    x ^= x >> 15;
    x *= 0x846CA68Bu;
    x ^= x >> 16;
    return x;
}

static void draw_background(Ui *u, const Fig *g, const CharSpec *c) {
    UiRect a = g->area;
    ui_rect_fill(u, a, C_PAPER);
    /* Grano de papel: motas escasas y deterministas. */
    for (int i = 0; i < 150; i++) {
        uint32_t h = hash32((uint32_t)(i * 2654435761u));
        float x = a.x + (float)(h & 0xFFFFu) / 65535.0f * a.w;
        float y = a.y + (float)((h >> 16) & 0xFFFFu) / 65535.0f * a.h;
        ui_circle(u, x, y, 0.7f + (float)(h % 3) * 0.3f, 0x9C8B6E12u);
    }
    /* Sombra de apoyo. */
    ui_ellipse(u, g->hip_cx, g->sole - g->hh * 0.015f, g->hw * 1.55f,
               g->hh * 0.10f, 0x3A2C2214u);
    switch (c->bg) {
        case BG_HALFTONE: {
            for (int y = 0; y < 26; y++) {
                for (int x = 0; x < 34; x++) {
                    float px = a.x + a.w - (float)x * 14.0f - 8.0f;
                    float py = a.y + (float)y * 14.0f + 8.0f;
                    float d = 1.0f - (float)(x + y) / 34.0f;
                    if (d <= 0.0f) continue;
                    float r = 0.8f + 3.0f * d;
                    ui_circle(u, px, py, r, 0x2A211C18u);
                }
            }
            break;
        }
        case BG_SPEED: {
            V2 o = v2(g->shoulder_cx, g->shoulder + g->hh * 0.6f);
            for (int i = 0; i < 64; i++) {
                float ang = (float)i / 64.0f * 6.2831853f + 0.11f;
                float r0 = a.w * (0.28f + 0.18f * (float)(i % 3) / 2.0f);
                float x0 = o.x + cosf(ang) * r0, y0 = o.y + sinf(ang) * r0;
                float x1 = o.x + cosf(ang) * a.w;
                float y1 = o.y + sinf(ang) * a.w;
                ui_line(u, x0, y0, x1, y1, (i % 4 == 0) ? 2.4f : 1.0f,
                        0x2A211C0Fu);
            }
            break;
        }
        case BG_VIGNETTE: {
            for (int i = 0; i < 7; i++) {
                float t = (float)i * 6.0f;
                ui_rect_fill(u, ui_rect(a.x + t, a.y + t, a.w - t * 2, 6.0f),
                             0x1A120C08u);
                ui_rect_fill(u, ui_rect(a.x + t, a.y + a.h - t - 6.0f,
                                        a.w - t * 2, 6.0f),
                             0x1A120C10u);
                ui_rect_fill(u, ui_rect(a.x + t, a.y + t, 6.0f, a.h - t * 2),
                             0x1A120C08u);
                ui_rect_fill(u, ui_rect(a.x + a.w - t - 6.0f, a.y + t, 6.0f,
                                        a.h - t * 2),
                             0x1A120C08u);
            }
            break;
        }
        default:
            break;
    }
}

static void draw_frame(Ui *u, UiRect a, uint32_t ink, int weight) {
    float in = 5.0f;
    ui_rect_fill(u, ui_rect(a.x, a.y, a.w, 1.4f), ink);
    ui_rect_fill(u, ui_rect(a.x, a.y + a.h - 1.4f, a.w, 1.4f), ink);
    ui_rect_fill(u, ui_rect(a.x, a.y, 1.4f, a.h), ink);
    ui_rect_fill(u, ui_rect(a.x + a.w - 1.4f, a.y, 1.4f, a.h), ink);
    if (weight > 0) {
        ui_rrect_outline(u, ui_rect(a.x + in, a.y + in, a.w - in * 2,
                                    a.h - in * 2),
                         4.0f, 1.0f, with_alpha(ink, 0.35f));
    }
}

/* --- Lápiz de construcción ----------------------------------------------- */

static void draw_gesture(Ui *u, const Fig *g, float t) {
    uint32_t col = ui_alpha(C_PENCIL, 0.80f);
    float w = g->hh * 0.045f;
    float sway = sinf(t * 0.7f) * g->hh * 0.02f;
    V2 spine[6] = {v2(g->head_cx + sway, g->head_cy),
                   v2(g->chin_pt.x, g->chin_pt.y),
                   v2(cx_at(g, g->bust), g->bust),
                   v2(g->hip_cx, g->hip),
                   v2(lerpf(g->hip_l.x, g->knee_l.x, 0.6f), g->knee),
                   v2(g->ank_l.x, g->ankle)};
    float xy[12];
    for (int i = 0; i < 6; i++) {
        xy[i * 2] = spine[i].x;
        xy[i * 2 + 1] = spine[i].y;
    }
    ink_curve(u, xy, 6, 6, w, w * 0.5f, col);
    /* Eje de hombros y cadera. */
    ink_taper(u, (float[]){g->sh_l.x, g->sh_l.y, g->sh_r.x, g->sh_r.y}, 2, w, w,
              ui_alpha(C_PENCIL, 0.55f));
    ink_taper(u, (float[]){g->hip_l.x, g->hip_l.y, g->hip_r.x, g->hip_r.y}, 2,
              w, w, ui_alpha(C_PENCIL, 0.55f));
    /* Flujo de los brazos. */
    for (int s = 0; s < 2; s++) {
        V2 sh = s ? g->sh_r : g->sh_l;
        V2 el = s ? g->el_r : g->el_l;
        V2 wr = s ? g->wr_r : g->wr_l;
        float arm[8] = {sh.x, sh.y, el.x, el.y, wr.x, wr.y,
                        wr.x + (wr.x - el.x) * 0.2f,
                        wr.y + (wr.y - el.y) * 0.2f};
        ink_curve(u, arm, 4, 5, w * 0.9f, w * 0.4f,
                  ui_alpha(C_PENCIL, 0.65f));
    }
    ui_ring(u, g->head_cx, g->head_cy, g->head_ry * 0.95f, w * 0.8f, 0,
            6.283f, ui_alpha(C_PENCIL, 0.55f));
    ui_circle(u, cx_at(g, g->bust), g->bust, g->hh * 0.03f,
              ui_alpha(C_PENCIL, 0.7f));
}

static void draw_mannequin(Ui *u, const Fig *g, int with_grid) {
    uint32_t col = ui_alpha(C_PENCIL, 0.82f);
    uint32_t soft = ui_alpha(C_PENCIL, 0.45f);
    float w = g->hh * 0.022f;
    /* Cabeza y cruz. */
    ui_ring(u, g->head_cx, g->head_cy, g->head_rx, w * 1.4f, 0, 6.283f, col);
    ui_line(u, g->head_cx - g->head_rx, g->head_cy, g->head_cx + g->head_rx,
            g->head_cy, w, soft);
    ui_line(u, g->head_cx, g->head_cy - g->head_ry, g->head_cx,
            g->head_cy + g->head_ry, w, soft);
    ui_ellipse(u, g->head_cx, g->head_cy + g->head_ry * 0.55f, g->head_rx * 0.7f,
               g->head_ry * 0.55f, soft);
    /* Caja torácica y pelvis. */
    float ch = (g->bust + g->waist) * 0.5f;
    ui_ellipse(u, cx_at(g, ch), ch, g->bw * 0.98f, (g->waist - g->bust) * 0.62f,
               soft);
    V2 pel[4] = {v2(g->hip_cx - g->hw * 0.85f, g->hip - g->hh * 0.04f),
                 v2(g->hip_cx + g->hw * 0.85f, g->hip - g->hh * 0.04f),
                 v2(g->hip_cx + g->hw * 0.60f, g->crotch - g->hh * 0.02f),
                 v2(g->hip_cx - g->hw * 0.60f, g->crotch - g->hh * 0.02f)};
    polyfill(u, pel, 4, soft);
    ui_line(u, g->shoulder_cx, g->shoulder, g->hip_cx, g->hip, w, col);
    /* Articulaciones. */
    V2 joints[10] = {g->sh_l,  g->sh_r,  g->el_l,  g->el_r,  g->wr_l,
                     g->wr_r,  g->hip_l, g->hip_r, g->knee_l, g->knee_r};
    for (int i = 0; i < 10; i++)
        ui_ring(u, joints[i].x, joints[i].y, g->hh * 0.045f, w, 0, 6.283f, col);
    ui_ring(u, g->ank_l.x, g->ank_l.y, g->hh * 0.035f, w, 0, 6.283f, col);
    ui_ring(u, g->ank_r.x, g->ank_r.y, g->hh * 0.035f, w, 0, 6.283f, col);
    /* Ejes de los miembros. */
    V2 bones[14][2] = {
        {g->sh_l, g->el_l}, {g->el_l, g->wr_l}, {g->sh_r, g->el_r},
        {g->el_r, g->wr_r}, {g->hip_l, g->knee_l}, {g->knee_l, g->ank_l},
        {g->hip_r, g->knee_r}, {g->knee_r, g->ank_r},
    };
    for (int i = 0; i < 8; i++)
        ui_line(u, bones[i][0].x, bones[i][0].y, bones[i][1].x,
                bones[i][1].y, w, with_alpha(col, 0.75f));
    /* Manos y pies como bloques. */
    for (int s = 0; s < 2; s++) {
        V2 wr = s ? g->wr_r : g->wr_l;
        ui_ellipse(u, wr.x, wr.y + g->hh * 0.09f, g->hh * 0.07f, g->hh * 0.10f,
                   soft);
        V2 ank = s ? g->ank_r : g->ank_l;
        ui_line(u, ank.x, ank.y, ank.x + (float)(s ? 1 : -1) * g->hh * 0.14f,
                g->sole, w * 1.5f, soft);
    }
    if (with_grid) {
        float x = g->area.x + 16.0f;
        ui_line(u, x, g->top, x, g->sole, 1.2f, ui_alpha(C_PENCIL2, 0.65f));
        for (int i = 0; i <= (int)g->c->heads; i++) {
            float y = g->top + g->hh * (float)i;
            ui_line(u, x - 7.0f, y, x + 7.0f, y, 1.4f,
                    ui_alpha(C_PENCIL2, 0.8f));
            if (i > 0)
                ui_text(u, x - 18.0f, y - 6.0f, 9.0f, FONT_SEMIBOLD,
                        ui_alpha(C_PENCIL2, 0.9f), "%d", i);
        }
        ui_text(u, x - 18.0f, g->top - 16.0f, 9.0f, FONT_SEMIBOLD,
                ui_alpha(C_PENCIL2, 0.9f), "H");
    }
}

/** @brief Regla de cabezas al margen (capa independiente). */
static void draw_ruler(Ui *u, const Fig *g) {
    float x = g->area.x + 16.0f;
    ui_line(u, x, g->top, x, g->sole, 1.2f, ui_alpha(C_PENCIL2, 0.65f));
    for (int i = 0; i <= (int)g->c->heads; i++) {
        float y = g->top + g->hh * (float)i;
        ui_line(u, x - 7.0f, y, x + 7.0f, y, 1.4f,
                ui_alpha(C_PENCIL2, 0.8f));
        if (i > 0)
            ui_text(u, x - 18.0f, y - 6.0f, 9.0f, FONT_SEMIBOLD,
                    ui_alpha(C_PENCIL2, 0.9f), "%d", i);
    }
    ui_text(u, x - 18.0f, g->top - 16.0f, 9.0f, FONT_SEMIBOLD,
            ui_alpha(C_PENCIL2, 0.9f), "H");
}

static void draw_struct(Ui *u, const Fig *g, int with_face) {
    uint32_t col = ui_alpha(C_PENCIL2, 0.62f);
    uint32_t soft = ui_alpha(C_PENCIL2, 0.34f);
    float w = g->hh * 0.017f;
    if (with_face) {
        /* Círculo de Loomis, ejes de ojos, nariz y boca. */
        ui_ring(u, g->head_cx, g->head_cy - g->head_ry * 0.12f,
                g->head_ry * 0.88f, w * 1.2f, 0, 6.283f, col);
        ui_line(u, g->head_cx, g->head_cy - g->head_ry * 1.05f, g->head_cx,
                g->chin_pt.y, w, col);
        V2 e0 = hp(g, -0.95f, 0.06f), e1 = hp(g, 0.95f, 0.06f);
        ui_line(u, e0.x, e0.y, e1.x, e1.y, w, soft);
        V2 n0 = hp(g, -0.5f, 0.44f), n1 = hp(g, 0.5f, 0.44f);
        ui_line(u, n0.x, n0.y, n1.x, n1.y, w, soft);
        V2 m0 = hp(g, -0.45f, 0.64f), m1 = hp(g, 0.45f, 0.64f);
        ui_line(u, m0.x, m0.y, m1.x, m1.y, w, soft);
        V2 j0 = hp(g, -0.70f, 0.62f), j1 = hp(g, 0.70f, 0.62f);
        ui_line(u, j0.x, j0.y, j1.x, j1.y, w, soft);
        V2 c0 = hp(g, 0.0f, 0.0f), c1 = hp(g, 0.0f, 1.02f);
        ui_line(u, c0.x, c0.y, c1.x, c1.y, w, soft);
    }
    /* Clavículas, esternón y crestas ilíacas. */
    ui_line(u, g->shoulder_cx, g->neck_y + g->hh * 0.10f, g->sh_l.x, g->sh_l.y,
            w, soft);
    ui_line(u, g->shoulder_cx, g->neck_y + g->hh * 0.10f, g->sh_r.x, g->sh_r.y,
            w, soft);
    ui_line(u, cx_at(g, g->bust), g->bust, g->hip_cx, g->hip, w, soft);
    for (int s = -1; s <= 1; s += 2) {
        V2 a = v2(g->hip_cx + (float)s * g->hw * 0.55f, g->hip - g->hh * 0.04f);
        V2 b = v2(g->hip_cx + (float)s * g->hw * 0.95f, g->hip + g->hh * 0.05f);
        ui_line(u, a.x, a.y, b.x, b.y, w * 1.2f, col);
        V2 k = s < 0 ? g->knee_l : g->knee_r;
        ui_line(u, k.x - g->hh * 0.06f, k.y, k.x + g->hh * 0.06f, k.y, w * 1.4f,
                col);
        ui_line(u, k.x, k.y - g->hh * 0.03f, k.x, k.y + g->hh * 0.03f, w * 1.4f,
                col);
    }
    ui_circle(u, cx_at(g, g->bust), g->bust, g->hh * 0.025f, col);
}

/* --- API ----------------------------------------------------------------- */

void figure_draw(Ui *u, UiRect area, const CharSpec *c, unsigned layers,
                 float t) {
    if (!u || !c) return;
    CharSpec cc = *c;
    char_validate(&cc);
    if (area.w < 10.0f || area.h < 10.0f) return;
    Fig g = fig_build(area, &cc);

    draw_background(u, &g, &cc);

    Palette p;
    p.skin = char_skin_color(cc.skin, 0);
    p.skin_shade = char_skin_color(cc.skin, 1);
    p.ink = cc.skin == 3 ? 0x201009FFu : C_PAPER_INK;
    p.cloth = char_cloth_color(cc.palette, 0);
    p.cloth_shade = char_cloth_color(cc.palette, 1);
    p.cloth_hi = char_cloth_color(cc.palette, 2);
    p.accent = char_cloth_color(cc.palette, 3);

    if (layers & FIG_FINAL) {
        if (cc.base_only && cc.base == BASE_NONE) {
            /* Estudio anatómico para validar proporciones antes de vestir:
               maniquí adulto sin ropa y sin detalle genital. */
            draw_legs(u, &g, p.skin, p.skin_shade, p.ink);
            shoe(u, &g, g.ank_l, -1, p.skin, p.ink, 0);
            shoe(u, &g, g.ank_r, 1, p.skin, p.ink, 0);
            hair_back(u, &g, char_hair_color(cc.hair_color, 0),
                      char_hair_color(cc.hair_color, 1),
                      char_hair_color(cc.hair_color, 2), p.ink);
            draw_study_pelvis(u, &g, p.skin, p.skin_shade, p.ink);
            draw_torso(u, &g, p.skin, p.skin_shade, p.ink);
            draw_arms(u, &g, p.skin, p.skin_shade, p.skin, p.skin_shade,
                      p.ink);
            draw_neck(u, &g, &p);
            draw_head_shape(u, &g, p.skin, p.skin_shade, p.ink, 1);
            face_all(u, &g, p.ink, p.skin_shade,
                     ui_mix(p.skin_shade, 0xA04848FFu, 0.55f));
            hair_front(u, &g, char_hair_color(cc.hair_color, 0),
                       char_hair_color(cc.hair_color, 1),
                       char_hair_color(cc.hair_color, 2), p.ink);
        } else if (cc.base_only && cc.base > BASE_NONE) {
            draw_legs(u, &g, p.skin, p.skin_shade, p.ink);
            hair_back(u, &g, char_hair_color(cc.hair_color, 0),
                      char_hair_color(cc.hair_color, 1),
                      char_hair_color(cc.hair_color, 2), p.ink);
            draw_torso(u, &g, p.skin, p.skin_shade, p.ink);
            draw_base(u, &g, cc.base, p.skin);
            draw_arms(u, &g, p.skin, p.skin_shade, p.cloth, p.cloth_shade,
                      p.ink);
            draw_neck(u, &g, &p);
            draw_head_shape(u, &g, p.skin, p.skin_shade, p.ink, 1);
            face_all(u, &g, p.ink, p.skin_shade,
                     ui_mix(p.skin_shade, 0xA04848FFu, 0.55f));
            hair_front(u, &g, char_hair_color(cc.hair_color, 0),
                       char_hair_color(cc.hair_color, 1),
                       char_hair_color(cc.hair_color, 2), p.ink);
        } else {
            draw_lower(u, &g, &p);
            hair_back(u, &g, char_hair_color(cc.hair_color, 0),
                      char_hair_color(cc.hair_color, 1),
                      char_hair_color(cc.hair_color, 2), p.ink);
            draw_torso(u, &g, p.skin, p.skin_shade, p.ink);
            draw_pelvis(u, &g, &p);
            draw_skirt(u, &g, &p);
            draw_upper(u, &g, &p);
            draw_arms(u, &g, p.skin, p.skin_shade, p.cloth, p.cloth_shade,
                      p.ink);
            draw_extras(u, &g, &p);
            draw_neck(u, &g, &p);
            draw_head_shape(u, &g, p.skin, p.skin_shade, p.ink, 1);
            face_all(u, &g, p.ink, p.skin_shade,
                     ui_mix(p.skin_shade, 0xA04848FFu, 0.55f));
            hair_front(u, &g, char_hair_color(cc.hair_color, 0),
                       char_hair_color(cc.hair_color, 1),
                       char_hair_color(cc.hair_color, 2), p.ink);
        }
    }
    if (layers & FIG_GESTURE) draw_gesture(u, &g, t);
    if (layers & FIG_MANNEQUIN) draw_mannequin(u, &g, 0);
    if (layers & FIG_STRUCT) draw_struct(u, &g, 1);
    if (layers & FIG_GRID) draw_ruler(u, &g);
    draw_frame(u, area, with_alpha(C_PAPER_INK, 0.45f),
               (layers & FIG_FRAME) != 0);
}

void figure_proportions(const CharSpec *c, FigureProportions *out) {
    if (!c || !out) return;
    CharSpec cc = *c;
    char_validate(&cc);
    float bmul = cc.body == BODY_FEM ? 0.94f
                 : cc.body == BODY_MASC ? 1.08f
                                        : 1.0f;
    float fmul = cc.body == BODY_FEM ? 1.05f
                 : cc.body == BODY_MASC ? 0.97f
                                        : 1.0f;
    float sw = (0.76f + 0.18f * cc.build + 0.10f * cc.shoulder) * bmul;
    float ww = (0.55f + 0.06f * cc.build + 0.10f * cc.waist) *
               (cc.body == BODY_FEM ? 0.94f : 1.02f);
    float hw = (0.72f + 0.08f * cc.build + 0.12f * cc.hip) * fmul;
    if (hw < 0.01f) hw = 0.01f;
    out->shoulder_hip = sw / hw;
    out->waist_hip = ww / hw;
    float crotch = cc.heads * 0.5f;
    float torso = crotch - 1.30f;
    if (torso < 0.25f) torso = 0.25f;
    out->leg_torso = crotch / torso;
}

void figure_portrait(Ui *u, UiRect area, const CharSpec *c, float t) {
    if (!u || !c) return;
    CharSpec cc = *c;
    char_validate(&cc);
    if (area.w < 20.0f || area.h < 20.0f) return;
    float hh_want = area.h * 0.44f;
    if (hh_want > area.w * 0.50f) hh_want = area.w * 0.50f;
    float H = hh_want * cc.heads;
    UiRect big = area;
    big.h = H / cc.fill;
    float head_cy_want = area.y + area.h * 0.36f;
    float top = 0.0f;
    big.y = area.y;
    Fig g = fig_build(big, &cc);
    /* Desplaza para que la cabeza caiga donde se quiere. */
    float dy = head_cy_want - g.head_cy;
    big.y += dy;
    g = fig_build(big, &cc);

    gfx_scissor(area.x * u->dens, area.y * u->dens, area.w * u->dens,
                area.h * u->dens);
    ui_flush();
    draw_background(u, &g, &cc);
    Palette p;
    p.skin = char_skin_color(cc.skin, 0);
    p.skin_shade = char_skin_color(cc.skin, 1);
    p.ink = cc.skin == 3 ? 0x201009FFu : C_PAPER_INK;
    p.cloth = char_cloth_color(cc.palette, 0);
    p.cloth_shade = char_cloth_color(cc.palette, 1);
    p.cloth_hi = char_cloth_color(cc.palette, 2);
    p.accent = char_cloth_color(cc.palette, 3);
    draw_torso(u, &g, p.skin, p.skin_shade, p.ink);
    if (cc.base_only && cc.base > BASE_NONE) {
        draw_base(u, &g, cc.base, p.skin);
    } else {
        draw_pelvis(u, &g, &p);
        draw_skirt(u, &g, &p);
        draw_upper(u, &g, &p);
    }
    draw_arms(u, &g, p.skin, p.skin_shade, p.cloth, p.cloth_shade, p.ink);
    draw_extras(u, &g, &p);
    hair_back(u, &g, char_hair_color(cc.hair_color, 0),
              char_hair_color(cc.hair_color, 1),
              char_hair_color(cc.hair_color, 2), p.ink);
    draw_neck(u, &g, &p);
    draw_head_shape(u, &g, p.skin, p.skin_shade, p.ink, 1);
    face_all(u, &g, p.ink, p.skin_shade,
             ui_mix(p.skin_shade, 0xA04848FFu, 0.55f));
    hair_front(u, &g, char_hair_color(cc.hair_color, 0),
               char_hair_color(cc.hair_color, 1),
               char_hair_color(cc.hair_color, 2), p.ink);
    ui_flush();
    gfx_scissor_off();
    (void)top;
    (void)t;
}

/* --- Láminas del método -------------------------------------------------- */

static Fig head_fig(UiRect r, const CharSpec *c) {
    Fig g;
    memset(&g, 0, sizeof(g));
    g.c = c;
    g.area = r;
    g.hh = r.w * 1.28f;
    if (g.hh > r.h * 0.62f) g.hh = r.h * 0.62f;
    g.H = g.hh * c->heads;
    g.head_ry = g.hh * 0.50f;
    g.head_rx = g.hh * 0.36f;
    g.head_cx = r.x + r.w * 0.5f;
    g.head_cy = r.y + r.h * 0.44f;
    g.head_rot = 0.0f;
    g.inkw = g.hh * 0.030f;
    g.chin = g.head_cy + g.head_ry;
    g.shoulder = g.chin + g.hh * 0.55f;
    g.bust = g.shoulder + g.hh * 0.5f;
    g.waist = g.bust + g.hh * 0.7f;
    g.hip = g.waist + g.hh * 0.8f;
    g.shoulder_cx = g.head_cx;
    g.chin_pt = v2(g.head_cx, g.chin);
    g.nw = g.hh * 0.15f;
    return g;
}

static void diagram_paper(Ui *u, UiRect a) {
    ui_rect_fill(u, a, C_PAPER);
    for (float y = a.y + 14.0f; y < a.y + a.h; y += 22.0f)
        ui_line(u, a.x, y, a.x + a.w, y, 1.0f, 0xB9A88A14u);
    for (float x = a.x + 14.0f; x < a.x + a.w; x += 22.0f)
        ui_line(u, x, a.y, x, a.y + a.h, 1.0f, 0xB9A88A10u);
}

static void diagram_head_stage(Ui *u, UiRect r, const CharSpec *c, int stage) {
    Fig g = head_fig(r, c);
    uint32_t ink = C_PAPER_INK;
    uint32_t pencil = ui_alpha(C_PENCIL, 0.75f);
    uint32_t red = ui_alpha(C_PENCIL2, 0.6f);
    if (stage == 0) {
        ui_ring(u, g.head_cx, g.head_cy - g.head_ry * 0.10f, g.head_ry * 0.92f,
                g.inkw * 1.2f, 0, 6.283f, pencil);
        ui_line(u, g.head_cx, g.head_cy - g.head_ry * 1.05f, g.head_cx,
                g.head_cy + g.head_ry * 0.95f, g.inkw, pencil);
        ui_line(u, g.head_cx - g.head_rx, g.head_cy, g.head_cx + g.head_rx,
                g.head_cy, g.inkw, pencil);
        V2 a = v2(g.head_cx - g.head_rx * 0.95f, g.head_cy + g.head_ry * 0.30f);
        V2 b = v2(g.head_cx - g.head_rx * 0.35f, g.head_cy + g.head_ry * 0.92f);
        V2 d = v2(g.head_cx + g.head_rx * 0.35f, g.head_cy + g.head_ry * 0.92f);
        V2 e = v2(g.head_cx + g.head_rx * 0.95f, g.head_cy + g.head_ry * 0.30f);
        ui_line(u, a.x, a.y, b.x, b.y, g.inkw, red);
        ui_line(u, e.x, e.y, d.x, d.y, g.inkw, red);
        ui_line(u, b.x, b.y, d.x, d.y, g.inkw, red);
        ui_text(u, r.x, r.y + r.h - 4.0f, 10.0f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.7f), "1 · círculo y ejes");
        return;
    }
    draw_head_shape(u, &g, char_skin_color(c->skin, 0),
                    char_skin_color(c->skin, 1), ink, 1);
    if (stage == 1) {
        ui_ring(u, g.head_cx, g.head_cy - g.head_ry * 0.12f, g.head_ry * 0.88f,
                g.inkw, 0, 6.283f, red);
        ui_line(u, g.head_cx, g.head_cy - g.head_ry, g.head_cx, g.chin,
                g.inkw * 0.8f, red);
        V2 e0 = hp(&g, -0.95f, 0.06f), e1 = hp(&g, 0.95f, 0.06f);
        ui_line(u, e0.x, e0.y, e1.x, e1.y, g.inkw * 0.8f, red);
        V2 m0 = hp(&g, -0.45f, 0.64f), m1 = hp(&g, 0.45f, 0.64f);
        ui_line(u, m0.x, m0.y, m1.x, m1.y, g.inkw * 0.8f, red);
        ui_text(u, r.x, r.y + r.h - 4.0f, 10.0f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.7f), "2 · planos de la mandíbula");
        return;
    }
    face_all(u, &g, ink, char_skin_color(c->skin, 1),
             ui_mix(char_skin_color(c->skin, 1), 0xA04848FFu, 0.55f));
    CharSpec hair_spec = *c;
    hair_spec.hair = HAIR_CORTO;
    hair_spec.hair_color = 1;
    Fig gh = g;
    gh.c = &hair_spec;
    hair_front(u, &gh, char_hair_color(hair_spec.hair_color, 0),
               char_hair_color(hair_spec.hair_color, 1),
               char_hair_color(hair_spec.hair_color, 2), ink);
    ui_text(u, r.x, r.y + r.h - 4.0f, 10.0f, FONT_SEMIBOLD,
            ui_alpha(ink, 0.7f), "3 · rasgos y pelo");
}

static void diagram_eye_icon(Ui *u, UiRect r, int stage) {
    float cx = r.x + r.w * 0.5f, cy = r.y + r.h * 0.52f;
    float w = r.w * 0.34f, h = r.h * 0.19f;
    uint32_t ink = C_PAPER_INK;
    V2 p[6] = {v2(cx - w, cy), v2(cx - w * 0.40f, cy - h),
               v2(cx + w * 0.45f, cy - h * 0.82f), v2(cx + w, cy),
               v2(cx + w * 0.45f, cy + h * 0.82f),
               v2(cx - w * 0.40f, cy + h)};
    if (stage == 0) {
        for (int i = 0; i < 6; i++)
            ui_line(u, p[i].x, p[i].y, p[(i + 1) % 6].x, p[(i + 1) % 6].y,
                    1.4f, ui_alpha(C_PENCIL, 0.8f));
        ui_line(u, cx - w * 1.2f, cy, cx + w * 1.2f, cy, 1.2f,
                ui_alpha(C_PENCIL2, 0.6f));
        ui_line(u, cx, cy - h * 1.4f, cx, cy + h * 1.4f, 1.2f,
                ui_alpha(C_PENCIL2, 0.6f));
        ui_text(u, r.x, r.y + r.h - 2.0f, 9.5f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.65f), "1 · eje y almendra");
        return;
    }
    polyfill(u, p, 6, 0xFCF8F0FFu);
    float ir = h * 0.92f;
    ui_circle(u, cx, cy + h * 0.05f, ir, 0x6B4A2AFFu);
    ui_circle(u, cx, cy + h * 0.10f, ir * 0.9f, 0x3A2A20FFu);
    ui_circle(u, cx, cy, ir * 0.44f, 0x16100CFFu);
    ui_circle(u, cx - ir * 0.35f, cy - ir * 0.38f, ir * 0.22f, 0xFFFFFFFFu);
    if (stage == 2) {
        float top[8] = {p[0].x, p[0].y, p[1].x, p[1].y,
                        p[2].x, p[2].y, p[3].x, p[3].y};
        ink_curve(u, top, 4, 5, 5.0f, 2.0f, ink);
        ui_line(u, p[3].x, p[3].y, p[3].x + w * 0.18f, p[3].y - h * 0.30f, 2.4f,
                ink);
        ui_line(u, p[1].x, p[1].y, p[1].x - w * 0.14f, p[1].y - h * 0.44f, 1.6f,
                ink);
        ui_line(u, p[4].x, p[4].y, p[5].x, p[5].y, 1.3f,
                with_alpha(ink, 0.65f));
        ui_line(u, cx - w * 1.15f, cy - h * 1.35f, cx + w * 1.1f,
                cy - h * 1.10f, 3.0f, ink);
        ui_text(u, r.x, r.y + r.h - 2.0f, 9.5f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.65f), "3 · tinta y pestaña");
    } else {
        ui_text(u, r.x, r.y + r.h - 2.0f, 9.5f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.65f), "2 · iris y párpado");
    }
    (void)ink;
}

static void diagram_hand(Ui *u, UiRect r, int stage) {
    float cx = r.x + r.w * 0.5f, cy = r.y + r.h * 0.55f;
    float s = r.w * 0.30f;
    uint32_t ink = C_PAPER_INK;
    uint32_t pencil = ui_alpha(C_PENCIL, 0.8f);
    /* Palma. */
    ui_rrect(u, ui_rect(cx - s * 0.62f, cy - s * 0.55f, s * 1.24f, s * 0.95f),
             6.0f, stage == 2 ? char_skin_color(1, 0) : 0x00000000u);
    ui_rrect_outline(u, ui_rect(cx - s * 0.62f, cy - s * 0.55f, s * 1.24f,
                                s * 0.95f),
                     6.0f, stage == 2 ? 2.0f : 1.2f,
                     stage == 2 ? ink : pencil);    for (int i = 0; i < 4; i++) {
        float fx = cx - s * 0.48f + (float)i * s * 0.30f;
        float len = s * (0.75f - 0.10f * fabsf((float)i - 1.5f));
        V2 a = v2(fx, cy - s * 0.48f);
        V2 b = v2(fx + (float)(i - 1) * s * 0.04f, cy - s * 0.48f - len);
        ui_line(u, a.x, a.y, b.x, b.y, s * 0.16f,
                stage == 2 ? char_skin_color(1, 0) : 0x00000000u);
        ui_line(u, a.x, a.y, b.x, b.y, stage == 2 ? 2.0f : 1.2f,
                stage == 2 ? ink : pencil);
        if (stage == 1) {
            ui_circle(u, lerpf(a.x, b.x, 0.45f), lerpf(a.y, b.y, 0.45f), 2.4f,
                      ui_alpha(C_PENCIL2, 0.8f));
            ui_circle(u, lerpf(a.x, b.x, 0.75f), lerpf(a.y, b.y, 0.75f), 2.0f,
                      ui_alpha(C_PENCIL2, 0.8f));
        }
    }
    /* Pulgar. */
    V2 t0 = v2(cx - s * 0.60f, cy - s * 0.10f);
    V2 t1 = v2(cx - s * 1.02f, cy - s * 0.55f);
    ui_line(u, t0.x, t0.y, t1.x, t1.y, s * 0.20f,
            stage == 2 ? char_skin_color(1, 0) : 0x00000000u);
    ui_line(u, t0.x, t0.y, t1.x, t1.y, stage == 2 ? 2.0f : 1.2f,
            stage == 2 ? ink : pencil);
    if (stage == 0) {
        ui_text(u, r.x, r.y + r.h - 2.0f, 9.5f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.65f), "1 · caja y cilindros");
    } else if (stage == 1) {
        ui_text(u, r.x, r.y + r.h - 2.0f, 9.5f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.65f), "2 · nudillos y falanges");
    } else {
        ui_text(u, r.x, r.y + r.h - 2.0f, 9.5f, FONT_SEMIBOLD,
                ui_alpha(ink, 0.65f), "3 · contorno entintado");
    }
}

static void diagram_panel(Ui *u, UiRect a) {
    float g = 7.0f;
    UiRect p1 = ui_rect(a.x + g, a.y + g, (a.w - g * 3) * 0.54f,
                        (a.h - g * 3) * 0.46f);
    UiRect p2 = ui_rect(p1.x + p1.w + g, a.y + g, (a.w - g * 3) * 0.46f, p1.h);
    UiRect p3 = ui_rect(a.x + g, p1.y + p1.h + g, a.w - g * 2,
                        (a.h - g * 3) * 0.54f);
    UiRect ps[3] = {p1, p2, p3};
    uint32_t ink = C_PAPER_INK;
    CharSpec cc = char_default();
    for (int i = 0; i < 3; i++) {
        ui_rect_fill(u, ps[i], C_PAPER);
        if (i == 0) {
            figure_portrait(u, ps[i], &cc, 0);
            /* Globo de diálogo. */
            UiRect b = ui_rect(ps[i].x + ps[i].w * 0.52f, ps[i].y + ps[i].h * 0.10f,
                               ps[i].w * 0.42f, ps[i].h * 0.24f);
            ui_rrect(u, b, b.h * 0.5f, 0xFDFAF2FFu);
            ui_rrect_outline(u, b, b.h * 0.5f, 1.4f, ink);
            ui_line(u, b.x + b.w * 0.2f, b.y + b.h, b.x + b.w * 0.1f,
                    b.y + b.h * 1.35f, 1.4f, ink);
            ui_line(u, b.x + b.w * 0.2f, b.y + b.h, b.x + b.w * 0.28f,
                    b.y + b.h * 1.3f, 1.4f, ink);
            for (int k = 0; k < 3; k++)
                ui_circle(u, b.x + b.w * (0.35f + 0.15f * (float)k),
                          b.y + b.h * 0.5f, 1.8f, ink);
        } else if (i == 1) {
            figure_draw(u, ps[i], &cc, FIG_FINAL, 0);
            for (int k = 0; k < 5; k++)
                ui_line(u, ps[i].x + 6.0f, ps[i].y + ps[i].h * 0.2f +
                                              (float)k * 4.0f,
                        ps[i].x + ps[i].w * 0.30f,
                        ps[i].y + ps[i].h * 0.2f + (float)k * 4.0f, 1.0f,
                        with_alpha(ink, 0.25f));
        } else {
            figure_portrait(u, ps[i], &cc, 0);
            UiRect b = ui_rect(ps[i].x + ps[i].w * 0.06f,
                               ps[i].y + ps[i].h * 0.08f, ps[i].w * 0.40f,
                               ps[i].h * 0.20f);
            ui_rrect(u, b, b.h * 0.45f, 0xFDFAF2FFu);
            ui_rrect_outline(u, b, b.h * 0.45f, 1.3f, ink);
            ui_line(u, b.x + b.w * 0.7f, b.y + b.h, b.x + b.w * 0.9f,
                    b.y + b.h * 1.28f, 1.3f, ink);
            ui_line(u, b.x + b.w * 0.7f, b.y + b.h, b.x + b.w * 0.62f,
                    b.y + b.h * 1.3f, 1.3f, ink);
        }
        ui_rect_fill(u, ui_rect(ps[i].x, ps[i].y, ps[i].w, 2.2f), ink);
        ui_rect_fill(u, ui_rect(ps[i].x, ps[i].y + ps[i].h - 2.2f, ps[i].w,
                               2.2f), ink);
        ui_rect_fill(u, ui_rect(ps[i].x, ps[i].y, 2.2f, ps[i].h), ink);
        ui_rect_fill(u, ui_rect(ps[i].x + ps[i].w - 2.2f, ps[i].y, 2.2f,
                               ps[i].h), ink);
    }
    ui_text(u, a.x + 4.0f, a.y + a.h - 14.0f, 9.5f, FONT_SEMIBOLD,
            ui_alpha(ink, 0.65f), "plano general · detalle · reacción");
}

static void diagram_expr(Ui *u, UiRect a) {
    static const int brows[4] = {0, 1, 2, 3};
    static const int mouth[4] = {1, 5, 3, 4};
    static const char *labels[4] = {"alegría", "enfado", "sorpresa",
                                    "tristeza"};
    float cw = a.w / 4.0f;
    for (int i = 0; i < 4; i++) {
        UiRect r = ui_rect(a.x + cw * (float)i, a.y, cw - 4.0f, a.h - 18.0f);
        CharSpec cc = char_default();
        cc.jaw = 0;
        cc.eyes = 2;
        cc.brows = brows[i];
        cc.mouth = mouth[i];
        cc.hair = HAIR_CORTO;
        cc.skin = 1;
        Fig g = head_fig(r, &cc);
        draw_head_shape(u, &g, char_skin_color(cc.skin, 0),
                        char_skin_color(cc.skin, 1), C_PAPER_INK, 1);
        face_all(u, &g, C_PAPER_INK, char_skin_color(cc.skin, 1),
                 ui_mix(char_skin_color(cc.skin, 1), 0xA04848FFu, 0.55f));
        hair_front(u, &g, char_hair_color(1, 0), char_hair_color(1, 1),
                   char_hair_color(1, 2), C_PAPER_INK);
        ui_text_w(u, r.x, a.y + a.h - 14.0f, r.w, 9.5f, FONT_SEMIBOLD,
                  ui_alpha(C_PAPER_INK, 0.7f), 1, labels[i]);
    }
}

void figure_diagram(Ui *u, UiRect area, int kind, const CharSpec *c, float t) {
    if (!u || !c || area.w < 20.0f || area.h < 20.0f) return;
    diagram_paper(u, area);
    switch (kind) {
        case FIGD_HEAD: {
            float pad = area.w * 0.03f;
            UiRect r = ui_rect(area.x + pad, area.y + pad, area.w - pad * 2,
                               area.h - pad * 2);
            float cw = r.w / 3.0f;
            for (int i = 0; i < 3; i++)
                diagram_head_stage(
                    u, ui_rect(r.x + cw * (float)i, r.y, cw - 6.0f, r.h), c, i);
            break;
        }
        case FIGD_EYE: {
            float cw = area.w / 3.0f;
            for (int i = 0; i < 3; i++)
                diagram_eye_icon(u, ui_rect(area.x + cw * (float)i, area.y,
                                            cw - 8.0f, area.h),
                                 i);
            break;
        }
        case FIGD_EXPR:
            diagram_expr(u, area);
            break;
        case FIGD_HAND: {
            float cw = area.w / 3.0f;
            for (int i = 0; i < 3; i++)
                diagram_hand(u, ui_rect(area.x + cw * (float)i, area.y,
                                        cw - 8.0f, area.h),
                             i);
            break;
        }
        case FIGD_PANEL:
            diagram_panel(u, area);
            break;
        case FIGD_PROPORTION:
            diagram_paper(u, area);
            figure_draw(u, area, c, FIG_MANNEQUIN | FIG_GRID, t);
            break;
        case FIGD_GESTURE:
            diagram_paper(u, area);
            figure_draw(u, area, c, FIG_GESTURE | FIG_MANNEQUIN, t);
            break;
        case FIGD_INK:
        case FIGD_TONE:
        case FIGD_PROCESS:
        case FIGD_BASE:
        case FIGD_FOLDS: {
            int n = kind == FIGD_PROCESS ? 4 : 3;
            float gap = 8.0f;
            float cw = (area.w - gap * (float)(n - 1)) / (float)n;
            static const char *ink_names[3] = {"limpio", "áspero", "pesado"};
            static const char *tone_names[3] = {"cel", "hachura", "trama"};
            static const char *proc_names[4] = {"gesto", "maniquí", "tinta",
                                                "color"};
            static const char *base_names[3] = {"1900 · corsé",
                                                "1950 · faja",
                                                "actual · básica"};
            static const int base_ids[3] = {BASE_1900, BASE_1950,
                                            BASE_MODERN};
            static const char *fold_names[3] = {"abrigo", "túnica", "vestido"};
            static const int fold_outfits[3] = {OUTFIT_ABRIGO,
                                                OUTFIT_TUNICA,
                                                OUTFIT_VESTIDO};
            for (int i = 0; i < n; i++) {
                CharSpec cc = *c;
                unsigned layers = FIG_FINAL;
                if (kind == FIGD_INK) cc.ink = i;
                if (kind == FIGD_TONE) cc.shading = i;
                if (kind == FIGD_BASE) {
                    cc.base = base_ids[i];
                    cc.base_only = 1;
                }
                if (kind == FIGD_FOLDS) {
                    cc.outfit = fold_outfits[i];
                    cc.base_only = 0;
                }
                if (kind == FIGD_PROCESS) {
                    if (i == 0) layers = FIG_GESTURE;
                    else if (i == 1) layers = FIG_MANNEQUIN;
                    else if (i == 2) cc.shading = SHADE_FLAT;
                }
                UiRect r = ui_rect(area.x + (float)i * (cw + gap), area.y, cw,
                                   area.h - 18.0f);
                figure_draw(u, r, &cc, layers, t);
                const char *label = kind == FIGD_INK    ? ink_names[i]
                                    : kind == FIGD_TONE ? tone_names[i]
                                    : kind == FIGD_BASE ? base_names[i]
                                    : kind == FIGD_FOLDS ? fold_names[i]
                                                        : proc_names[i];
                ui_text_w(u, r.x, area.y + area.h - 14.0f, r.w, 10.0f,
                          FONT_SEMIBOLD, ui_alpha(C_PAPER_INK, 0.7f), 1,
                          label);
            }
            break;
        }
        default:
            break;
    }
}
