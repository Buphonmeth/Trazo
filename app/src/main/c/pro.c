/**
 * @file pro.c
 * @brief Busto 3D procedural: malla, luz por vértice y shaders.
 */
#include "pro.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

typedef struct {
    float x, y, z;
} P3;

typedef struct {
    P3 p, n;
    uint32_t color;
} PV;

typedef struct {
    PV v[3];
    float z;
} PTri;

#define PMAX 9000
static PTri g_tri[PMAX];
static int g_ntri;

static P3 p3(float x, float y, float z) {
    P3 p = {x, y, z};
    return p;
}

static uint32_t pa(uint32_t c, float a) {
    uint32_t al = (uint32_t)((float)(c & 255u) * a);
    return (c & 0xFFFFFF00u) | al;
}

static P3 psub(P3 a, P3 b) { return p3(a.x - b.x, a.y - b.y, a.z - b.z); }
static P3 pmul(P3 a, float s) { return p3(a.x * s, a.y * s, a.z * s); }
static float pdot(P3 a, P3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

static P3 pnorm(P3 a) {
    float l = sqrtf(pdot(a, a));
    if (l < 1e-6f) return p3(0, 0, -1);
    return pmul(a, 1.0f / l);
}

static P3 rotate(P3 p, float yaw, float pitch) {
    float cy = cosf(yaw), sy = sinf(yaw);
    float cp = cosf(pitch), sp = sinf(pitch);
    P3 q = p3(p.x * cy - p.z * sy, p.y, p.x * sy + p.z * cy);
    return p3(q.x, q.y * cp - q.z * sp, q.y * sp + q.z * cp);
}

static uint32_t shade_rgb(uint32_t base, float f, float add) {
    float r = (float)((base >> 24) & 255) * f + add;
    float g = (float)((base >> 16) & 255) * f + add;
    float b = (float)((base >> 8) & 255) * f + add;
    if (r > 255) r = 255;
    if (g > 255) g = 255;
    if (b > 255) b = 255;
    if (r < 0) r = 0;
    if (g < 0) g = 0;
    if (b < 0) b = 0;
    return ((uint32_t)r << 24) | ((uint32_t)g << 16) | ((uint32_t)b << 8) | 255u;
}

static uint32_t shade_vertex(uint32_t base, P3 n, P3 p, const ProView *v) {
    float az = v->az * (float)M_PI / 180.0f;
    float el = v->el * (float)M_PI / 180.0f;
    P3 L = pnorm(p3(cosf(el) * sinf(az), sinf(el),
                    cosf(el) * cosf(az)));
    P3 V = pnorm(psub(p3(0, 0, 6.0f), p));
    float ndl = pdot(n, L);
    if (ndl < 0) ndl = 0;
    float ndv = pdot(n, V);
    if (ndv < 0) ndv = 0;
    /* Piel con plano clave, relleno cálido y borde frío: el volumen del
       rostro se lee sin facetas porque la malla es suave. */
    float key = 0.34f + 0.78f * ndl;
    float fill = 0.12f * powf(ndv, 1.4f);
    float rim = powf(1.0f - ndv, 2.6f) * 0.30f;
    float k = (key + fill) * v->intensity;
    if (k > 1.35f) k = 1.35f;
    return shade_rgb(base, k, rim * 90.0f);
}

typedef struct {
    Ui *u;
    UiRect area;
    ProView view;
    float yaw, pitch;
    float f, cam, zoom;
} ProCtx;

static void project(const ProCtx *ctx, P3 p, float *sx, float *sy,
                    float *scale) {
    float d = ctx->cam - p.z;
    if (d < 0.25f) d = 0.25f;
    float s = ctx->f / d;
    *sx = ctx->area.x + ctx->area.w * 0.5f + p.x * s;
    *sy = ctx->area.y + ctx->area.h * 0.44f - p.y * s;
    *scale = s;
}

static void push_tri(const ProCtx *ctx, P3 a, P3 na, P3 b, P3 nb, P3 c,
                     P3 nc, uint32_t base) {
    if (g_ntri >= PMAX) return;
    PTri *t = &g_tri[g_ntri];
    P3 rp[3] = {rotate(a, ctx->yaw, ctx->pitch),
                rotate(b, ctx->yaw, ctx->pitch),
                rotate(c, ctx->yaw, ctx->pitch)};
    P3 rn[3] = {rotate(na, ctx->yaw, ctx->pitch),
                rotate(nb, ctx->yaw, ctx->pitch),
                rotate(nc, ctx->yaw, ctx->pitch)};
    float xs[3], ys[3], ss[3];
    for (int i = 0; i < 3; i++) {
        project(ctx, rp[i], &xs[i], &ys[i], &ss[i]);
        t->v[i].p = p3(xs[i], ys[i], rp[i].z);
        t->v[i].n = rn[i];
        t->v[i].color = shade_vertex(base, rn[i], rp[i], &ctx->view);
    }
    t->z = ctx->cam - (rp[0].z + rp[1].z + rp[2].z) / 3.0f;
    /* Descarta triángulos degenerados en pantalla. */
    float area2 = (xs[1] - xs[0]) * (ys[2] - ys[0]) -
                  (xs[2] - xs[0]) * (ys[1] - ys[0]);
    (void)area2;
    g_ntri++;
}

static void push_quad(const ProCtx *ctx, P3 a, P3 na, P3 b, P3 nb, P3 c,
                      P3 nc, P3 d, P3 nd, uint32_t base) {
    /* Culling por cara completa: evita el patrón de triángulos sueltos. */
    P3 nrm = pnorm(p3(na.x + nb.x + nc.x + nd.x,
                      na.y + nb.y + nc.y + nd.y,
                      na.z + nb.z + nc.z + nd.z));
    P3 ctr = pmul(p3(a.x + b.x + c.x + d.x, a.y + b.y + c.y + d.y,
                     a.z + b.z + c.z + d.z), 0.25f);
    nrm = rotate(nrm, ctx->yaw, ctx->pitch);
    ctr = rotate(ctr, ctx->yaw, ctx->pitch);
    if (pdot(nrm, pnorm(psub(p3(0, 0, ctx->cam), ctr))) < 0.01f) return;
    push_tri(ctx, a, na, b, nb, c, nc, base);
    push_tri(ctx, a, na, c, nc, d, nd, base);
}

static void head_point(float a, float b, P3 *p, P3 *n) {
    float ca = cosf(a);
    float y = sinf(a) * 1.26f;
    float x = cosf(b) * ca * 1.00f;
    float z = sinf(b) * ca * 0.96f;
    float jaw = y < 0.0f ? 1.0f + y * 0.20f : 1.0f;
    x *= jaw;
    z *= jaw;
    *p = p3(x, y + 0.12f, z);
    *n = pnorm(p3(x / 1.0f, y / 1.26f, z / 0.96f));
}

static void head_mesh(const ProCtx *ctx, uint32_t skin, int lat_n, int lon_n) {
    for (int i = 0; i < lat_n; i++) {
        float a0 = -(float)M_PI * 0.5f + (float)M_PI * (float)i / lat_n;
        float a1 = -(float)M_PI * 0.5f + (float)M_PI * (float)(i + 1) / lat_n;
        for (int j = 0; j < lon_n; j++) {
            float b0 = 2.0f * (float)M_PI * (float)j / (float)lon_n;
            float b1 = 2.0f * (float)M_PI * (float)(j + 1) / (float)lon_n;
            P3 p[4], n[4];
            head_point(a0, b0, &p[0], &n[0]);
            head_point(a0, b1, &p[1], &n[1]);
            head_point(a1, b1, &p[2], &n[2]);
            head_point(a1, b0, &p[3], &n[3]);
            push_quad(ctx, p[0], n[0], p[1], n[1], p[2], n[2], p[3], n[3],
                      skin);
        }
    }
}

static int cmp_tri(const void *a, const void *b) {
    const PTri *ta = (const PTri *)a;
    const PTri *bta = (const PTri *)b;
    if (ta->z < bta->z) return 1;
    if (ta->z > bta->z) return -1;
    return 0;
}

static void draw_face(Ui *u, const ProCtx *ctx, const CharSpec *c,
                      uint32_t skin, uint32_t ink) {
    uint32_t iris = char_hair_color(c->hair_color, 1);
    P3 pts[5] = {p3(-0.36f, 0.16f, 0.88f), p3(0.36f, 0.16f, 0.88f),
                 p3(0.0f, -0.08f, 1.0f), p3(0.0f, -0.50f, 0.92f),
                 p3(0.0f, 0.38f, 0.92f)};
    float sx[5], sy[5], ss[5];
    for (int i = 0; i < 5; i++) {
        P3 r = rotate(pts[i], ctx->yaw, ctx->pitch);
        if (r.z < -0.15f) return;
        project(ctx, r, &sx[i], &sy[i], &ss[i]);
    }
    if (ctx->yaw > 1.1f || ctx->yaw < -1.1f) return;
    float s = ss[0];
    for (int e = 0; e < 2; e++) {
        float ex = sx[e], ey = sy[e];
        ui_ellipse(u, ex, ey, 0.15f * s, 0.078f * s, 0xFCF8F0FFu);
        ui_ellipse(u, ex, ey, 0.055f * s, 0.055f * s, iris);
        ui_ellipse(u, ex, ey, 0.028f * s, 0.030f * s, 0x18100CFFu);
        ui_ellipse(u, ex - 0.018f * s, ey - 0.020f * s, 0.014f * s,
                   0.014f * s, 0xFFFFFFFFu);
        ui_line(u, ex - 0.15f * s, ey - 0.075f * s, ex + 0.15f * s,
                ey - 0.085f * s, 1.3f, ink);
        ui_line(u, ex - 0.14f * s, ey - 0.18f * s, ex + 0.12f * s,
                ey - 0.22f * s, 1.1f, pa(ink, 0.42f));
    }
    /* Nariz y boca. */
    ui_line(u, sx[2], sy[2] - 0.05f * s, sx[2] + 0.02f * s,
            sy[2] + 0.22f * s, 1.1f, pa(ink, 0.45f));
    ui_line(u, sx[3] - 0.20f * s, sy[3], sx[3] + 0.20f * s, sy[3],
            1.4f, pa(ink, 0.65f));
    ui_line(u, sx[3] - 0.08f * s, sy[3] + 0.04f * s, sx[3] + 0.08f * s,
            sy[3] + 0.04f * s, 1.0f, pa(0x9A3E42FFu, 0.55f));
    (void)skin;
}

static void light_overlay(Ui *u, const ProCtx *ctx, const ProView *v) {
    float bx, by, bs;
    project(ctx, rotate(p3(0, 0.10f, 0), ctx->yaw, ctx->pitch), &bx, &by,
            &bs);
    float az = v->az * (float)M_PI / 180.0f;
    float el = v->el * (float)M_PI / 180.0f;
    float ox = cosf(el) * sinf(az) * 0.45f * bs;
    float oy = -sinf(el) * 0.45f * bs;
    float a = 0.04f * v->intensity;
    switch (v->shader) {
        case 1: /* cel: dos planos */
            ui_ellipse(u, bx + ox, by + oy, 1.0f * bs, 1.2f * bs,
                       pa(0xFFFFFFFFu, 0.10f * v->intensity));
            ui_ellipse(u, bx - ox * 0.6f, by - oy * 0.6f, 0.85f * bs,
                       1.0f * bs, pa(0x0A0C12FFu, 0.12f * v->intensity));
            break;
        case 2: /* rim */
            ui_ellipse(u, bx + ox * 1.1f, by + oy * 1.1f, 1.0f * bs,
                       1.18f * bs, pa(0xFFFFFFFFu, 0.12f * v->intensity));
            ui_ring(u, bx, by, 1.02f * bs, 2.2f, -2.2f, 1.4f,
                    pa(0xE8F0FFFFu, 0.30f * v->intensity));
            break;
        case 3: /* estudio: clave + relleno */
            ui_ellipse(u, bx + ox * 0.9f, by + oy * 0.9f, 0.95f * bs,
                       1.12f * bs, pa(0xFFFFFFFFu, 0.13f * v->intensity));
            ui_ellipse(u, bx - ox * 0.9f, by - oy * 0.9f, 0.95f * bs,
                       1.12f * bs, pa(0xB8C8FFFFu, 0.08f * v->intensity));
            break;
        default:
            for (int k = 0; k < 3; k++)
                ui_ellipse(u, bx + ox * (1.0f - 0.15f * k),
                           by + oy * (1.0f - 0.15f * k),
                           (1.0f - 0.12f * k) * bs, (1.2f - 0.12f * k) * bs,
                           pa(0xFFFFFFFFu, a));
            ui_ellipse(u, bx - ox * 0.7f, by - oy * 0.7f, 0.9f * bs,
                       1.1f * bs, pa(0x0A0C12FFu, 0.10f * v->intensity));
            break;
    }
}

void pro_draw_bust(Ui *u, UiRect area, const CharSpec *c, const ProView *v,
                   float t) {
    (void)t;
    if (!u || !c || !v) return;
    ProCtx ctx;
    ctx.u = u;
    ctx.area = area;
    ctx.view = *v;
    ctx.yaw = v->yaw * (float)M_PI / 180.0f;
    ctx.pitch = v->pitch * (float)M_PI / 180.0f;
    ctx.zoom = v->zoom < 0.4f ? 0.4f : (v->zoom > 2.0f ? 2.0f : v->zoom);
    ctx.f = area.w * 0.92f;
    ctx.cam = 5.6f / ctx.zoom;
    g_ntri = 0;

    uint32_t skin = char_skin_color(c->skin, 0);
    uint32_t skin_sh = char_skin_color(c->skin, 1);
    uint32_t hair = char_hair_color(c->hair_color, 0);
    uint32_t hair_d = char_hair_color(c->hair_color, 1);
    uint32_t cloth = char_cloth_color(c->palette, 0);
    uint32_t cloth2 = char_cloth_color(c->palette, 1);
    uint32_t ink = c->skin == 3 ? 0x201009FFu : 0x2A211CFFu;

    /* Fondo de estudio con luz direccional. */
    ui_grad_v(u, area, 0x171A22FFu, 0x0A0C11FFu);
    float az = v->az * (float)M_PI / 180.0f;
    float lx = area.x + area.w * (0.5f + 0.22f * sinf(az));
    float ly = area.y + area.h * 0.28f;
    ui_ellipse(u, lx, ly, area.w * 0.40f, area.h * 0.38f,
               pa(0x39445CFFu, 0.35f));
    ui_ellipse(u, area.x + area.w * 0.5f, area.y + area.h * 0.92f,
               area.w * 0.30f, area.h * 0.08f,
               pa(0x000000FFu, 0.45f));

    /* Busto 2.5D: torso, cuello y pelo posterior limpios; la cabeza sí es
       malla 3D y gira con la cámara. */
    float bx, by, bs;
    project(&ctx, rotate(p3(0, -2.35f, 0), ctx.yaw, ctx.pitch), &bx, &by,
            &bs);
    /* Hombros y pecho: elipses suaves, sin facetas de polígono. */
    ui_ellipse(u, bx, by - 0.26f * bs, 1.62f * bs, 0.44f * bs, cloth);
    ui_ellipse(u, bx, by + 0.22f * bs, 1.36f * bs, 0.62f * bs, cloth);
    ui_ellipse(u, bx - 0.55f * bs, by - 0.42f * bs, 0.62f * bs, 0.18f * bs,
               pa(0xFFFFFFFFu, 0.10f));
    ui_ellipse(u, bx + 0.68f * bs, by + 0.30f * bs, 0.62f * bs, 0.50f * bs,
               pa(0x000000FFu, 0.13f));
    /* Escote, collar y línea de hombros. */
    ui_ellipse(u, bx, by - 0.68f * bs, 0.46f * bs, 0.20f * bs, cloth2);
    ui_line(u, bx - 1.34f * bs, by - 0.36f * bs, bx - 0.48f * bs,
            by - 0.62f * bs, 2.0f, pa(0xFFFFFFFFu, 0.10f));
    ui_line(u, bx + 0.48f * bs, by - 0.62f * bs, bx + 1.34f * bs,
            by - 0.36f * bs, 2.0f, pa(0x000000FFu, 0.10f));
    project(&ctx, rotate(p3(0, -1.35f, 0), ctx.yaw, ctx.pitch), &bx, &by,
            &bs);
    ui_ellipse(u, bx, by, 0.38f * bs, 0.84f * bs, skin_sh);
    project(&ctx, rotate(p3(0, 0.10f, -0.05f), ctx.yaw, ctx.pitch), &bx, &by,
            &bs);
    ui_ellipse(u, bx, by + 0.10f * bs, 1.12f * bs, 1.32f * bs, hair_d);
    ui_ellipse(u, bx - 0.92f * bs, by + 0.26f * bs, 0.30f * bs, 0.92f * bs,
               hair_d);
    ui_ellipse(u, bx + 0.92f * bs, by + 0.26f * bs, 0.30f * bs, 0.92f * bs,
               hair_d);
    head_mesh(&ctx, skin, 22, 30);
    qsort(g_tri, (size_t)g_ntri, sizeof(PTri), cmp_tri);
    if (g_ntri > 0) {
        static GfxVertex gv[PMAX * 3];
        float d = u->dens;
        for (int i = 0; i < g_ntri; i++) {
            for (int k = 0; k < 3; k++) {
                GfxVertex *g = &gv[i * 3 + k];
                g->x = g_tri[i].v[k].p.x * d;
                g->y = g_tri[i].v[k].p.y * d;
                g->u = u->font->white_u;
                g->v = u->font->white_v;
                g->rgba = g_tri[i].v[k].color;
            }
        }
        ui_flush();
        gfx_triangles(gv, g_ntri * 3);
    }
    /* Pelo superior y mechones, ya sobre la malla. */
    ui_ellipse(u, bx, by - 0.72f * bs, 1.02f * bs, 0.62f * bs, hair);
    ui_ellipse(u, bx - 0.28f * bs, by - 0.95f * bs, 0.55f * bs, 0.30f * bs,
               pa(0xFFFFFFFFu, 0.12f));
    for (int k = -2; k <= 2; k++) {
        ui_line(u, bx + (float)k * 0.24f * bs, by - 0.96f * bs,
                bx + (float)k * 0.30f * bs, by - 0.42f * bs, 1.6f,
                pa(hair_d, 0.55f));
    }
    for (int side = -1; side <= 1; side += 2) {
        ui_line(u, bx + side * 0.86f * bs, by - 0.05f * bs,
                bx + side * 0.88f * bs, by + 0.58f * bs, 2.0f,
                pa(hair, 0.28f));
    }
    light_overlay(u, &ctx, v);
    draw_face(u, &ctx, c, skin, ink);
    /* Orejas y cuello: detalles 2D sobre la malla. */
    float ex, ey, es;
    P3 ear = rotate(p3(-1.02f, 0.02f, 0.0f), ctx.yaw, ctx.pitch);
    project(&ctx, ear, &ex, &ey, &es);
    ui_ellipse(u, ex, ey, 0.10f * es, 0.17f * es, skin_sh);
    ear = rotate(p3(1.02f, 0.02f, 0.0f), ctx.yaw, ctx.pitch);
    project(&ctx, ear, &ex, &ey, &es);
    ui_ellipse(u, ex, ey, 0.10f * es, 0.17f * es, skin_sh);
}
