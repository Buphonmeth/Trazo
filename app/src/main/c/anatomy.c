/**
 * @file anatomy.c
 * @brief Maniquí de gesto anatómico: construcción visible, volúmenes suaves.
 *
 * Sustituye el render de estudio (ropa fuera) por una figura de líneas más
 * cercana a una hoja de anatomía: cabeza de huevo, caja torácica, pelvis,
 * articulaciones, extremidades en paso y líneas de construcción.
 */
#include "anatomy.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

#include "palette.h"

#define PI2 6.2831853f

typedef struct { float x, y; } AV;

static AV av(float x, float y) { AV p = {x, y}; return p; }
static AV add(AV a, AV b) { return av(a.x + b.x, a.y + b.y); }
static AV sub(AV a, AV b) { return av(a.x - b.x, a.y - b.y); }
static AV mul(AV a, float s) { return av(a.x * s, a.y * s); }
static float clampf(float v, float a, float b) { return v < a ? a : (v > b ? b : v); }
static float lerp(float a, float b, float t) { return a + (b - a) * t; }

static uint32_t alpha(uint32_t c, float a) {
    uint32_t al = c & 255u;
    return (c & 0xFFFFFF00u) | (uint32_t)((float)al * clampf(a, 0, 1) + 0.5f);
}

static void outline(Ui *u, const AV *p, int n, float thick, uint32_t col) {
    for (int i = 0; i < n; i++) {
        AV a = p[i], b = p[(i + 1) % n];
        ui_line(u, a.x, a.y, b.x, b.y, thick, col);
    }
    for (int i = 0; i < n; i++)
        ui_circle(u, p[i].x, p[i].y, thick * 0.5f, col);
}

static void fill_outline(Ui *u, const AV *p, int n, uint32_t fill,
                         uint32_t ink, float thick) {
    float xy[96];
    int m = n > 48 ? 48 : n;
    for (int i = 0; i < m; i++) { xy[i * 2] = p[i].x; xy[i * 2 + 1] = p[i].y; }
    ui_poly(u, xy, m, fill);
    outline(u, p, m, thick, ink);
}

/* Cápsula afilada con extremos redondeados. */
static void capsule(Ui *u, AV a, AV b, float wa, float wb, uint32_t fill,
                    uint32_t ink, float thick) {
    AV d = sub(b, a);
    float l = sqrtf(d.x * d.x + d.y * d.y);
    if (l < 0.5f) return;
    AV n = av(-d.y / l, d.x / l);
    AV p[4] = { add(a, mul(n, wa * 0.5f)), add(b, mul(n, wb * 0.5f)),
                sub(b, mul(n, wb * 0.5f)), sub(a, mul(n, wa * 0.5f)) };
    float xy[8] = {p[0].x, p[0].y, p[1].x, p[1].y,
                   p[2].x, p[2].y, p[3].x, p[3].y};
    ui_poly(u, xy, 4, fill);
    ui_circle(u, a.x, a.y, wa * 0.5f, fill);
    ui_circle(u, b.x, b.y, wb * 0.5f, fill);
    /* Borde: dos flancos y una corona fina en cada extremo. */
    ui_line(u, p[0].x, p[0].y, p[1].x, p[1].y, thick, ink);
    ui_line(u, p[2].x, p[2].y, p[3].x, p[3].y, thick, ink);
    ui_ring(u, a.x, a.y, wa * 0.5f, thick, 1.5708f, 4.7124f, ink);
    ui_ring(u, b.x, b.y, wb * 0.5f, thick, -1.5708f, 1.5708f, ink);
}

static void limb3(Ui *u, AV a, AV b, AV c, float wa, float wb, float wc,
                  uint32_t fill, uint32_t ink, float thick) {
    capsule(u, a, b, wa, wb, fill, ink, thick);
    capsule(u, b, c, wb, wc, fill, ink, thick);
    ui_circle(u, b.x, b.y, wb * 0.5f, fill);
    ui_ring(u, b.x, b.y, wb * 0.5f, thick, 0, PI2, ink);
}

static void foot(Ui *u, AV ank, float s, float side, uint32_t fill,
                 uint32_t ink, float thick) {
    AV p[6] = {
        av(ank.x - s * 0.06f, ank.y - s * 0.04f),
        av(ank.x + side * s * 0.05f, ank.y + s * 0.10f),
        av(ank.x + side * s * 0.34f, ank.y + s * 0.13f),
        av(ank.x + side * s * 0.42f, ank.y + s * 0.06f),
        av(ank.x + side * s * 0.15f, ank.y + s * 0.02f),
        av(ank.x - side * s * 0.05f, ank.y + s * 0.01f)
    };
    float xy[12];
    for (int i = 0; i < 6; i++) { xy[i * 2] = p[i].x; xy[i * 2 + 1] = p[i].y; }
    ui_poly(u, xy, 6, fill);
    outline(u, p, 6, thick, ink);
}

static void hand(Ui *u, AV wrist, AV elbow, float s, float side, uint32_t fill,
                 uint32_t ink, float thick) {
    AV d = sub(wrist, elbow);
    float l = sqrtf(d.x * d.x + d.y * d.y);
    if (l < 0.5f) return;
    AV dir = av(d.x / l, d.y / l);
    AV n = av(-dir.y, dir.x);
    AV palm0 = add(wrist, mul(dir, s * 0.02f));
    AV palm1 = add(wrist, mul(dir, s * 0.22f));
    /* Palma alargada. */
    AV p[4] = { add(palm0, mul(n, s * 0.065f)), add(palm1, mul(n, s * 0.075f)),
                sub(palm1, mul(n, s * 0.075f)), sub(palm0, mul(n, s * 0.065f)) };
    float xy[8] = {p[0].x, p[0].y, p[1].x, p[1].y,
                   p[2].x, p[2].y, p[3].x, p[3].y};
    ui_poly(u, xy, 4, fill);
    outline(u, p, 4, thick, ink);
    /* Cuatro dedos estilizados, sin detalle excesivo. */
    for (int i = -2; i <= 2; i += 2) {
        AV root = add(wrist, add(mul(dir, s * 0.21f), mul(n, (float)i * s * 0.032f)));
        AV tip = add(root, add(mul(dir, s * (i == 0 ? 0.15f : 0.12f)),
                               mul(n, (float)i * s * 0.040f)));
        capsule(u, root, tip, s * 0.045f, s * 0.028f, fill, ink, thick * 0.8f);
        (void)side;
    }
}

/** Curva de Bézier cuadrática muestreada en 8 puntos. */
static void guide_curve(Ui *u, AV a, AV c, AV b, float thick, uint32_t col) {
    float xy[18];
    for (int i = 0; i < 9; i++) {
        float t = (float)i / 8.0f;
        float q = 1.0f - t;
        xy[i * 2] = q * q * a.x + 2 * q * t * c.x + t * t * b.x;
        xy[i * 2 + 1] = q * q * a.y + 2 * q * t * c.y + t * t * b.y;
    }
    ui_polyline(u, xy, 9, thick, col);
}

void anatomy_draw(Ui *u, UiRect area, const CharSpec *c, int guides) {
    if (!u || !c || area.w < 20.0f || area.h < 20.0f) return;
    CharSpec cc = *c;
    char_validate(&cc);
    ui_rect_fill(u, area, 0xF5EFE2FFu);

    float H = area.h * 0.84f;
    float top = area.y + area.h * 0.085f;
    float hh = H / cc.heads;
    float cx = area.x + area.w * 0.50f;
    float lean = clampf(cc.lean, -0.85f, 0.85f);
    float sh_cx = cx + lean * hh * 0.52f;
    float hip_cx = cx - lean * hh * 0.20f;

    float neck_y = top + hh * 1.02f;
    float sh_y = top + hh * 1.34f;
    float bust_y = top + hh * 1.92f;
    float waist_y = top + hh * 2.53f;
    float hip_y = top + hh * 3.16f;
    float crotch = top + hh * 3.56f;
    float sole = top + H;

    float bodyMul = cc.body == BODY_MASC ? 1.06f : (cc.body == BODY_FEM ? 0.94f : 1.0f);
    float sw = hh * (0.90f + 0.17f * cc.shoulder + 0.13f * cc.build +
                     0.045f * (cc.muscle - 0.30f)) * bodyMul;
    float bw = hh * (0.74f + 0.10f * cc.chest + 0.09f * cc.build +
                     0.05f * (cc.muscle - 0.30f));
    if (cc.body == BODY_FEM) bw += hh * 0.035f * cc.bust;
    float ww = hh * (0.56f + 0.045f * cc.build + 0.11f * cc.waist -
                     0.035f * (cc.muscle - 0.30f)) * (cc.body == BODY_FEM ? 0.95f : 1.0f);
    float hw = hh * (0.78f + 0.085f * cc.build + 0.14f * cc.hip +
                     0.04f * cc.thigh) * (cc.body == BODY_MASC ? 0.97f : 1.05f);
    float nw = hh * (0.17f + 0.035f * cc.neck);
    if (ww < hh * 0.28f) ww = hh * 0.28f;
    if (hw < hh * 0.45f) hw = hh * 0.45f;

    #define CX_AT(y) lerp(hip_cx, sh_cx, clampf(((hip_y) - (y)) / (hip_y - sh_y), 0.0f, 1.0f))
    /* Estudio con traje técnico neutro: nada de anatomía sexual dibujada. */
    uint32_t skin = 0xE4D8C6FFu;
    uint32_t suit = 0xB8C4C9FFu;
    uint32_t suit_shade = 0x94A2ABFFu;
    uint32_t ink = 0x2A2521FFu;
    uint32_t guide = 0x3D688CFFu;
    float lw = hh * 0.020f;
    if (lw < 1.0f) lw = 1.0f;

    /* Línea de plomo y ejes de construcción. */
    if (guides) {
        ui_line(u, cx, top - hh * 0.12f, cx, sole + hh * 0.05f, 1.0f,
                alpha(guide, 0.24f));
        float tx = area.x + area.w * 0.115f;
        for (int i = 0; i <= (int)(cc.heads + 0.01f); i++) {
            float y = top + (float)i * hh;
            ui_line(u, tx - 4, y, tx + 8, y, 1.2f, alpha(ink, 0.50f));
            if (i > 0) {
                char num[8];
                snprintf(num, sizeof(num), "%d", i);
                ui_text(u, tx - 17, y - 5, 8.0f, FONT_REGULAR,
                        alpha(ink, 0.55f), num);
            }
        }
    }

    /* Piernas: primero el muslo, luego la pierna; articulaciones visibles. */
    float spread = 0.16f + cc.stance * 1.02f;
    AV hl = av(hip_cx - hw * 0.30f, hip_y + hh * 0.07f);
    AV hr = av(hip_cx + hw * 0.30f, hip_y + hh * 0.07f);
    float leglen = sole - hh * 0.17f - hip_y;
    AV kl = av(hl.x - hh * spread * 0.45f, hip_y + leglen * 0.49f);
    AV al = av(hl.x - hh * spread * 0.88f, sole - hh * 0.17f);
    AV kr = av(hr.x + hh * spread * 0.48f, hip_y + leglen * 0.45f);
    AV ar = av(hr.x + hh * spread * 0.86f, sole - hh * 0.17f);
    float thw = hh * (0.280f + 0.055f * cc.thigh + 0.030f * cc.muscle);
    float knw = hh * (0.148f + 0.028f * cc.thigh);
    float anw = hh * (0.092f + 0.020f * cc.calf);
    limb3(u, hl, kl, al, thw, knw, anw, suit, ink, lw);
    limb3(u, hr, kr, ar, thw, knw, anw, suit, ink, lw);
    foot(u, al, hh * 1.15f, -1, suit, ink, lw);
    foot(u, ar, hh * 1.15f, 1, suit, ink, lw);

    /* Pelvis y caja torácica en un solo contorno suave. */
    float ys[8] = { neck_y, sh_y - hh * 0.04f, bust_y - hh * 0.12f,
                    bust_y + hh * 0.10f, waist_y, hip_y - hh * 0.10f,
                    hip_y + hh * 0.05f, crotch };
    float ws[8] = { nw, sw * 0.98f, bw * 0.93f, bw * 0.90f, ww * 0.92f,
                    hw * 0.85f, hw * 0.92f, hw * 0.55f };
    AV torso[16];
    for (int i = 0; i < 8; i++) torso[i] = av(CX_AT(ys[i]) - ws[i], ys[i]);
    for (int i = 7; i >= 0; i--) torso[8 + (7 - i)] = av(CX_AT(ys[i]) + ws[i], ys[i]);
    fill_outline(u, torso, 16, suit, ink, lw);
    if (cc.shading != SHADE_FLAT) {
        /* Banda lateral derecha con alfa, sin duplicar el contorno. */
        for (int i = 0; i < 7; i++) {
            float ya = ys[7 - i], yb = ys[6 - i];
            AV a = av(CX_AT(ya) + ws[7 - i] * 0.45f, ya);
            AV b = av(CX_AT(ya) + ws[7 - i], ya);
            ui_quad(u, a.x, a.y, b.x, b.y,
                    CX_AT(yb) + ws[6 - i], yb,
                    CX_AT(yb) + ws[6 - i] * 0.45f, yb,
                    alpha(suit_shade, 0.45f));
        }
    }
    /* Clavículas y esternón. */
    AV clavc = av(CX_AT(neck_y + hh * 0.20f), neck_y + hh * 0.20f);
    guide_curve(u, av(clavc.x - sw * 0.40f, sh_y + hh * 0.015f),
                av(clavc.x - sw * 0.18f, sh_y - hh * 0.055f), clavc,
                lw * 0.9f, alpha(ink, 0.55f));
    guide_curve(u, clavc, av(clavc.x + sw * 0.18f, sh_y - hh * 0.055f),
                av(clavc.x + sw * 0.40f, sh_y + hh * 0.015f),
                lw * 0.9f, alpha(ink, 0.55f));
    ui_line(u, clavc.x, clavc.y, CX_AT(bust_y) + bw * 0.11f, bust_y,
            lw * 0.75f, alpha(ink, 0.48f));
    ui_line(u, CX_AT(bust_y) + bw * 0.11f, bust_y, CX_AT(waist_y), waist_y + hh * 0.10f,
            lw * 0.8f, alpha(ink, 0.50f));
    ui_circle(u, CX_AT(waist_y + hh * 0.34f), waist_y + hh * 0.34f,
              hh * 0.018f, alpha(ink, 0.55f));

    /* Traje técnico: costuras planas y ejes de construcción, sin pecho,
       pezones, genitales ni curvas sexuales. */
    {
        float by = bust_y + hh * 0.03f;
        guide_curve(u, av(CX_AT(by) - bw * 0.72f, by - hh * 0.03f),
                    av(CX_AT(by), by + hh * 0.055f),
                    av(CX_AT(by) + bw * 0.72f, by - hh * 0.03f),
                    lw * 0.55f, alpha(ink, 0.26f));
        guide_curve(u, av(CX_AT(by) - bw * 0.76f, by + hh * 0.02f),
                    av(CX_AT(by), by + hh * 0.11f),
                    av(CX_AT(by) + bw * 0.76f, by + hh * 0.02f),
                    lw * 0.45f, alpha(ink, 0.18f));
        ui_line(u, CX_AT(bust_y) - ww * 0.65f, waist_y - hh * 0.13f,
                CX_AT(bust_y) + ww * 0.65f, waist_y - hh * 0.13f,
                lw * 0.5f, alpha(ink, 0.22f));
    }
    /* Costillas/oblicuos: líneas de construcción suaves. */
    if (guides) {
        for (int i = 0; i < 3; i++) {
            float y = waist_y - hh * (0.02f + 0.14f * (float)i);
            float wv = lerp(ww * 0.28f, bw * 0.38f, (float)(i + 1) / 3.0f);
            guide_curve(u, av(CX_AT(y) - wv, y + hh * 0.055f),
                        av(CX_AT(y), y - hh * 0.045f),
                        av(CX_AT(y) + wv, y + hh * 0.055f), 1.0f,
                        alpha(guide, 0.43f));
        }
        ui_line(u, CX_AT(waist_y) - ww * 0.34f, waist_y + hh * 0.22f,
                CX_AT(hip_y) - hw * 0.36f, hip_y + hh * 0.02f, 1.0f,
                alpha(guide, 0.40f));
        ui_line(u, CX_AT(waist_y) + ww * 0.34f, waist_y + hh * 0.22f,
                CX_AT(hip_y) + hw * 0.36f, hip_y + hh * 0.02f, 1.0f,
                alpha(guide, 0.40f));
    }
    /* Caderas y muslos: articulación como referencia de construcción. */
    ui_ring(u, hl.x, hl.y, hh * 0.050f, lw * 0.8f, 0, PI2, alpha(ink, 0.40f));
    ui_ring(u, hr.x, hr.y, hh * 0.050f, lw * 0.8f, 0, PI2, alpha(ink, 0.40f));
    guide_curve(u, av(hip_cx - hw * 0.46f, hip_y + hh * 0.02f),
                av(hip_cx, hip_y - hh * 0.08f),
                av(hip_cx + hw * 0.46f, hip_y + hh * 0.02f),
                lw * 0.75f, alpha(ink, 0.50f));

    /* Cuello y cabeza tipo huevo con ejes de dibujo. */
    AV nbase = av(CX_AT(sh_y) + lean * hh * 0.02f, sh_y + hh * 0.02f);
    AV ntop = av(sh_cx + lean * hh * 0.08f, neck_y);
    capsule(u, nbase, ntop, nw * 1.25f, nw * 1.05f, suit, ink, lw);
    ui_ellipse(u, nbase.x, nbase.y + hh * 0.012f, nw * 0.95f,
               hh * 0.065f, alpha(suit_shade, 0.30f));

    float hcx = ntop.x + lean * hh * 0.12f;
    float hcy = top + hh * 0.49f;
    float hrx = hh * 0.400f, hry = hh * 0.520f;
    float ang = cc.head_tilt * 0.22f;
    AV hp[32];
    for (int i = 0; i < 32; i++) {
        float t = PI2 * (float)i / 32.0f;
        float x = cosf(t) * hrx, y = sinf(t) * hry;
        hp[i] = av(hcx + x * cosf(ang) - y * sinf(ang),
                   hcy + x * sinf(ang) + y * cosf(ang));
    }
    fill_outline(u, hp, 32, skin, ink, lw);
    /* Mentón y mandíbula: el óvalo se afila en la parte baja. */
    guide_curve(u, av(hcx - hrx * 0.48f, hcy + hry * 0.32f),
                av(hcx, hcy + hry * 1.04f),
                av(hcx + hrx * 0.48f, hcy + hry * 0.32f),
                lw * 0.85f, alpha(ink, 0.55f));
    if (guides) {
        ui_line(u, hcx, hcy - hry * 0.98f, hcx, hcy + hry * 0.98f, 1.0f,
                alpha(guide, 0.55f));
        ui_line(u, hcx - hrx * 0.85f, hcy - hry * 0.12f, hcx + hrx * 0.85f,
                hcy - hry * 0.12f, 1.0f, alpha(guide, 0.55f));
        guide_curve(u, av(hcx - hrx * 0.55f, hcy - hry * 0.45f),
                    av(hcx, hcy - hry * 0.30f),
                    av(hcx + hrx * 0.55f, hcy - hry * 0.45f), 1.0f,
                    alpha(guide, 0.38f));
        ui_circle(u, hcx - hrx * 0.20f, hcy - hry * 0.10f, 1.6f,
                  alpha(ink, 0.50f));
        ui_circle(u, hcx + hrx * 0.20f, hcy - hry * 0.10f, 1.6f,
                  alpha(ink, 0.50f));
    }

    /* Hombros y brazos en gesto. */
    AV sl = av(sh_cx - sw * 0.90f, sh_y + hh * 0.05f);
    AV sr = av(sh_cx + sw * 0.90f, sh_y + hh * 0.05f);
    float ua = hh * 1.29f, fa = hh * 1.18f;
    float aL = 0.18f + clampf(cc.arm_l, -1, 1) * 0.58f;
    float aR = 0.18f + clampf(cc.arm_r, -1, 1) * 0.58f;
    AV el = av(sl.x - sinf(aL) * ua, sl.y + cosf(aL) * ua * 0.78f);
    AV wl = av(el.x - sinf(aL * 1.12f + 0.10f) * fa,
               el.y + cosf(aL * 1.12f + 0.10f) * fa * 0.91f);
    AV er = av(sr.x + sinf(aR) * ua, sr.y + cosf(aR) * ua * 0.78f);
    AV wr = av(er.x + sinf(aR * 1.12f + 0.10f) * fa,
               er.y + cosf(aR * 1.12f + 0.10f) * fa * 0.91f);
    float uaw = hh * (0.158f + 0.040f * cc.arm_w + 0.028f * cc.muscle);
    float elw = hh * (0.128f + 0.030f * cc.arm_w + 0.022f * cc.muscle);
    float wrw = hh * (0.090f + 0.022f * cc.arm_w);
    /* Brazo izquierdo y derecho. */
    limb3(u, sl, el, wl, uaw, elw, wrw, suit, ink, lw);
    limb3(u, sr, er, wr, uaw, elw, wrw, suit, ink, lw);
    ui_circle(u, sl.x, sl.y, uaw * 0.62f, suit);
    ui_ring(u, sl.x, sl.y, uaw * 0.62f, lw, 0, PI2, ink);
    ui_circle(u, sr.x, sr.y, uaw * 0.62f, suit);
    ui_ring(u, sr.x, sr.y, uaw * 0.62f, lw, 0, PI2, ink);
    hand(u, wl, el, hh * 1.35f, -1, suit, ink, lw);
    hand(u, wr, er, hh * 1.35f, 1, suit, ink, lw);
    if (guides) {
        ui_line(u, sl.x, sl.y, sr.x, sr.y, 1.0f, alpha(guide, 0.38f));
        ui_line(u, el.x, el.y, wl.x, wl.y, 1.0f, alpha(guide, 0.30f));
        ui_line(u, er.x, er.y, wr.x, wr.y, 1.0f, alpha(guide, 0.30f));
    }

    /* Línea de tierra y marca de apoyo. */
    ui_line(u, area.x + area.w * 0.16f, sole + hh * 0.08f,
            area.x + area.w * 0.84f, sole + hh * 0.08f, 1.2f,
            alpha(ink, 0.28f));
    ui_ellipse(u, lerp(al.x, ar.x, 0.30f), sole + hh * 0.075f,
               hh * 0.95f, hh * 0.035f, alpha(suit_shade, 0.16f));
    ui_text(u, area.x + 14, area.y + 12, 9.0f, FONT_REGULAR,
            alpha(ink, 0.55f), guides ? "MANIQUÍ TÉCNICO · ESTUDIO DE ESTRUCTURA" : "ESTUDIO");
}

#undef CX_AT
