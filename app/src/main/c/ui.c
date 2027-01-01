/**
 * @file ui.c
 * @brief Implementación del kit de UI sobre @ref gfx.
 *
 * Las formas se emiten como triángulos con el bloque blanco del atlas; el
 * texto usa `font_draw`. Los vértices se acumulan en un búfer estático y se
 * vuelcan al superar un umbral, así una pantalla cuesta pocas llamadas a gfx.
 */
#include "ui.h"

#include <math.h>
#include <stdarg.h>
#include <string.h>
#include <stdio.h>
#include <string.h>

#include "gfx.h"

#define VMAX 8192

static GfxVertex g_v[VMAX];
static int g_nv;
static Ui *g_u;

static void flush(void) {
    if (g_nv > 0) {
        gfx_triangles(g_v, g_nv);
        g_nv = 0;
    }
}

static void push(float x, float y, float u, float v, uint32_t c) {
    if (g_nv + 3 > VMAX) flush();
    GfxVertex *p = &g_v[g_nv++];
    p->x = x;
    p->y = y;
    p->u = u;
    p->v = v;
    p->rgba = c;
}

/** @brief UV del bloque blanco (4x4) del atlas: color plano. */
static void white_uv(float *u, float *v) {
    const Font *f = g_u ? g_u->font : NULL;
    *u = f ? f->white_u : 0.0f;
    *v = f ? f->white_v : 0.0f;
}

static void tri(float x0, float y0, float x1, float y1, float x2, float y2,
                uint32_t c) {
    float u, v;
    white_uv(&u, &v);
    push(x0, y0, u, v, c);
    push(x1, y1, u, v, c);
    push(x2, y2, u, v, c);
}

static uint32_t col(uint32_t rgba) { return rgba; }

uint32_t ui_alpha(uint32_t rgba, float a) {
    if (a < 0.0f) a = 0.0f;
    if (a > 1.0f) a = 1.0f;
    uint32_t al = rgba & 0xFFu;
    uint32_t na = (uint32_t)((float)al * a + 0.5f);
    return (rgba & 0xFFFFFF00u) | na;
}

uint32_t ui_mix(uint32_t a, uint32_t b, float t) {
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    uint32_t out = 0;
    for (int i = 0; i < 4; i++) {
        uint32_t sh = (uint32_t)(24 - i * 8);
        float ca = (float)((a >> sh) & 0xFFu), cb = (float)((b >> sh) & 0xFFu);
        uint32_t c = (uint32_t)(ca + (cb - ca) * t + 0.5f);
        out |= (c & 0xFFu) << sh;
    }
    return out;
}

/* --- Rectángulos --------------------------------------------------------- */

UiRect ui_rect(float x, float y, float w, float h) {
    UiRect r = {x, y, w, h};
    return r;
}

UiRect ui_inset(UiRect r, float dx, float dy) {
    return ui_rect(r.x + dx, r.y + dy, r.w - 2 * dx, r.h - 2 * dy);
}

UiRect ui_pad(UiRect r, float l, float t, float rr, float b) {
    return ui_rect(r.x + l, r.y + t, r.w - l - rr, r.h - t - b);
}

bool ui_hit(Ui *u, UiRect r) {
    return u->mx >= r.x && u->mx < r.x + r.w && u->my >= r.y &&
           u->my < r.y + r.h;
}

/* --- Formas -------------------------------------------------------------- */

void ui_rect_fill(Ui *u, UiRect r, uint32_t rgba) {
    g_u = u;
    float d = u->dens;
    tri(r.x * d, r.y * d, (r.x + r.w) * d, r.y * d, (r.x + r.w) * d,
        (r.y + r.h) * d, col(rgba));
    tri(r.x * d, r.y * d, (r.x + r.w) * d, (r.y + r.h) * d, r.x * d,
        (r.y + r.h) * d, col(rgba));
}

void ui_grad_v(Ui *u, UiRect r, uint32_t top, uint32_t bottom) {
    g_u = u;
    float d = u->dens;
    float uu, vv;
    white_uv(&uu, &vv);
    push(r.x * d, r.y * d, uu, vv, top);
    push((r.x + r.w) * d, r.y * d, uu, vv, top);
    push((r.x + r.w) * d, (r.y + r.h) * d, uu, vv, bottom);
    push(r.x * d, r.y * d, uu, vv, top);
    push((r.x + r.w) * d, (r.y + r.h) * d, uu, vv, bottom);
    push(r.x * d, (r.y + r.h) * d, uu, vv, bottom);
}

/**
 * @brief Sector circular relleno entre dos ángulos (radianes, 0 = derecha,
 *        sentido horario porque la y crece hacia abajo).
 */
static void arc_fill(Ui *u, float cx, float cy, float radius, float a0,
                     float a1, int seg, uint32_t rgba) {
    float d = u->dens;
    for (int i = 0; i < seg; i++) {
        float t0 = a0 + (a1 - a0) * (float)i / (float)seg;
        float t1 = a0 + (a1 - a0) * (float)(i + 1) / (float)seg;
        tri(cx * d, cy * d, (cx + cosf(t0) * radius) * d,
            (cy + sinf(t0) * radius) * d, (cx + cosf(t1) * radius) * d,
            (cy + sinf(t1) * radius) * d, rgba);
    }
}

/** @brief Banda circular (borde) entre dos ángulos. */
static void arc_band(Ui *u, float cx, float cy, float radius, float thick,
                     float a0, float a1, int seg, uint32_t rgba) {
    float d = u->dens;
    for (int i = 0; i < seg; i++) {
        float t0 = a0 + (a1 - a0) * (float)i / (float)seg;
        float t1 = a0 + (a1 - a0) * (float)(i + 1) / (float)seg;
        float c0 = cosf(t0), s0 = sinf(t0), c1 = cosf(t1), s1 = sinf(t1);
        float ro = radius, ri = radius - thick;
        tri((cx + c0 * ro) * d, (cy + s0 * ro) * d, (cx + c1 * ro) * d,
            (cy + s1 * ro) * d, (cx + c1 * ri) * d, (cy + s1 * ri) * d, rgba);
        tri((cx + c0 * ro) * d, (cy + s0 * ro) * d, (cx + c1 * ri) * d,
            (cy + s1 * ri) * d, (cx + c0 * ri) * d, (cy + s0 * ri) * d, rgba);
    }
}

#define A90 1.5707963f
#define A180 3.1415927f
#define A270 4.7123890f
#define A360 6.2831853f

void ui_rrect(Ui *u, UiRect r, float radius, uint32_t rgba) {
    g_u = u;
    if (radius <= 0.5f) {
        ui_rect_fill(u, r, rgba);
        return;
    }
    if (radius > r.w * 0.5f) radius = r.w * 0.5f;
    if (radius > r.h * 0.5f) radius = r.h * 0.5f;
    ui_rect_fill(u, ui_rect(r.x + radius, r.y, r.w - 2 * radius, r.h), rgba);
    ui_rect_fill(u, ui_rect(r.x, r.y + radius, radius, r.h - 2 * radius), rgba);
    ui_rect_fill(u, ui_rect(r.x + r.w - radius, r.y + radius, radius,
                            r.h - 2 * radius),
                 rgba);
    arc_fill(u, r.x + radius, r.y + radius, radius, A180, A270, 7, rgba);
    arc_fill(u, r.x + r.w - radius, r.y + radius, radius, A270, A360, 7, rgba);
    arc_fill(u, r.x + r.w - radius, r.y + r.h - radius, radius, 0.0f, A90, 7,
             rgba);
    arc_fill(u, r.x + radius, r.y + r.h - radius, radius, A90, A180, 7, rgba);
}

void ui_rrect_top(Ui *u, UiRect r, float radius, uint32_t rgba) {
    if (radius <= 0.5f) {
        ui_rect_fill(u, r, rgba);
        return;
    }
    if (radius > r.w * 0.5f) radius = r.w * 0.5f;
    if (radius > r.h) radius = r.h;
    g_u = u;
    ui_rect_fill(u, ui_rect(r.x + radius, r.y, r.w - 2 * radius, r.h), rgba);
    ui_rect_fill(u, ui_rect(r.x, r.y + radius, radius, r.h - radius), rgba);
    ui_rect_fill(u, ui_rect(r.x + r.w - radius, r.y + radius, radius,
                            r.h - radius),
                 rgba);
    arc_fill(u, r.x + radius, r.y + radius, radius, A180, A270, 7, rgba);
    arc_fill(u, r.x + r.w - radius, r.y + radius, radius, A270, A360, 7, rgba);
}

void ui_rrect_outline(Ui *u, UiRect r, float radius, float thick,
                      uint32_t rgba) {
    g_u = u;
    if (radius <= 0.5f) {
        ui_rect_fill(u, ui_rect(r.x, r.y, r.w, thick), rgba);
        ui_rect_fill(u, ui_rect(r.x, r.y + r.h - thick, r.w, thick), rgba);
        ui_rect_fill(u, ui_rect(r.x, r.y + thick, thick, r.h - 2 * thick), rgba);
        ui_rect_fill(u, ui_rect(r.x + r.w - thick, r.y + thick, thick,
                                r.h - 2 * thick),
                     rgba);
        return;
    }
    if (radius > r.w * 0.5f) radius = r.w * 0.5f;
    if (radius > r.h * 0.5f) radius = r.h * 0.5f;
    /* Borde: dos rectángulos horizontales y dos verticales, sin solaparse. */
    ui_rect_fill(u, ui_rect(r.x + radius, r.y, r.w - 2 * radius, thick), rgba);
    ui_rect_fill(u, ui_rect(r.x + radius, r.y + r.h - thick, r.w - 2 * radius,
                            thick),
                 rgba);
    ui_rect_fill(u, ui_rect(r.x, r.y + radius, thick, r.h - 2 * radius), rgba);
    ui_rect_fill(u, ui_rect(r.x + r.w - thick, r.y + radius, thick,
                            r.h - 2 * radius),
                 rgba);
    arc_band(u, r.x + radius, r.y + radius, radius + thick * 0.5f, thick, A180,
             A270, 7, rgba);
    arc_band(u, r.x + r.w - radius, r.y + radius, radius + thick * 0.5f, thick,
             A270, A360, 7, rgba);
    arc_band(u, r.x + r.w - radius, r.y + r.h - radius, radius + thick * 0.5f,
             thick, 0.0f, A90, 7, rgba);
    arc_band(u, r.x + radius, r.y + r.h - radius, radius + thick * 0.5f, thick,
             A90, A180, 7, rgba);
}

void ui_circle(Ui *u, float cx, float cy, float radius, uint32_t rgba) {
    ui_ellipse(u, cx, cy, radius, radius, rgba);
}

void ui_ellipse(Ui *u, float cx, float cy, float rx, float ry,
                uint32_t rgba) {
    g_u = u;
    float d = u->dens;
    int seg = 36;
    for (int i = 0; i < seg; i++) {
        float a0 = (float)i / (float)seg * 6.2831853f;
        float a1 = (float)(i + 1) / (float)seg * 6.2831853f;
        tri(cx * d, cy * d, (cx + cosf(a0) * rx) * d, (cy + sinf(a0) * ry) * d,
            (cx + cosf(a1) * rx) * d, (cy + sinf(a1) * ry) * d, rgba);
    }
}

void ui_quad(Ui *u, float x0, float y0, float x1, float y1, float x2, float y2,
             float x3, float y3, uint32_t rgba) {
    g_u = u;
    float d = u->dens;
    tri(x0 * d, y0 * d, x1 * d, y1 * d, x2 * d, y2 * d, rgba);
    tri(x0 * d, y0 * d, x2 * d, y2 * d, x3 * d, y3 * d, rgba);
}

void ui_poly(Ui *u, const float *xy, int n, uint32_t rgba) {
    if (!xy || n < 3) return;
    g_u = u;
    float d = u->dens;
    float cx = 0.0f, cy = 0.0f;
    for (int i = 0; i < n; i++) {
        cx += xy[i * 2];
        cy += xy[i * 2 + 1];
    }
    cx /= (float)n;
    cy /= (float)n;
    for (int i = 0; i < n; i++) {
        int j = (i + 1) % n;
        tri(cx * d, cy * d, xy[i * 2] * d, xy[i * 2 + 1] * d, xy[j * 2] * d,
            xy[j * 2 + 1] * d, rgba);
    }
}

void ui_polyline(Ui *u, const float *xy, int n, float thick, uint32_t rgba) {
    if (!xy || n < 2) return;
    for (int i = 0; i + 1 < n; i++) {
        ui_line(u, xy[i * 2], xy[i * 2 + 1], xy[(i + 1) * 2],
                xy[(i + 1) * 2 + 1], thick, rgba);
    }
    for (int i = 1; i + 1 < n; i++) {
        ui_circle(u, xy[i * 2], xy[i * 2 + 1], thick * 0.5f, rgba);
    }
}

void ui_ring(Ui *u, float cx, float cy, float radius, float thick, float a0,
             float a1, uint32_t rgba) {
    g_u = u;
    float d = u->dens;
    float span = a1 - a0;
    int seg = (int)(fabsf(span) / 0.12f) + 2;
    for (int i = 0; i < seg; i++) {
        float t0 = a0 + span * (float)i / (float)seg;
        float t1 = a0 + span * (float)(i + 1) / (float)seg;
        float c0 = cosf(t0), s0 = sinf(t0), c1 = cosf(t1), s1 = sinf(t1);
        float ro = radius, ri = radius - thick;
        tri((cx + c0 * ro) * d, (cy + s0 * ro) * d, (cx + c1 * ro) * d,
            (cy + s1 * ro) * d, (cx + c1 * ri) * d, (cy + s1 * ri) * d, rgba);
        tri((cx + c0 * ro) * d, (cy + s0 * ro) * d, (cx + c1 * ri) * d,
            (cy + s1 * ri) * d, (cx + c0 * ri) * d, (cy + s0 * ri) * d, rgba);
    }
}

void ui_line(Ui *u, float x0, float y0, float x1, float y1, float thick,
             uint32_t rgba) {
    g_u = u;
    float dx = x1 - x0, dy = y1 - y0;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 1e-4f) return;
    float nx = -dy / len * thick * 0.5f, ny = dx / len * thick * 0.5f;
    float d = u->dens;
    tri((x0 + nx) * d, (y0 + ny) * d, (x1 + nx) * d, (y1 + ny) * d,
        (x1 - nx) * d, (y1 - ny) * d, rgba);
    tri((x0 + nx) * d, (y0 + ny) * d, (x1 - nx) * d, (y1 - ny) * d,
        (x0 - nx) * d, (y0 - ny) * d, rgba);
}

/* --- Texto --------------------------------------------------------------- */

const char *ui_fmt(const char *fmt, ...) {
    static char bufs[8][256];
    static int idx;
    char *b = bufs[idx];
    idx = (idx + 1) & 7;
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(b, sizeof(bufs[0]), fmt, ap);
    va_end(ap);
    return b;
}

const char *ui_num(float v, int decimals) {
    if (decimals <= 0) return ui_fmt("%.0f", v);
    if (decimals == 1) return ui_fmt("%.1f", v);
    return ui_fmt("%.2f", v);
}

float ui_measure(Ui *u, float size, int face, const char *text) {
    if (!u->font) return 0.0f;
    return font_measure(u->font, face, size * u->dens, text) / u->dens;
}

void ui_text_at(Ui *u, float x, float baseline, float size, int face,
                uint32_t rgba, const char *text) {
    if (!u->font || !text) return;
    g_u = u;
    flush();
    font_draw(u->font, face, size * u->dens, x * u->dens, baseline * u->dens,
              rgba, text);
}

void ui_text(Ui *u, float x, float y, float size, int face, uint32_t rgba,
             const char *fmt, ...) {
    char buf[512];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);
    ui_text_at(u, x, y + size * 0.80f, size, face, rgba, buf);
}

/**
 * @brief Recorta `text` a `maxw` por límite de palabra y añade puntos suspensivos.
 *
 * Se usa en los textos de una línea (títulos, subtítulos, filas) para que
 * nunca desborden su caja; los párrafos usan `ui_text_wrap`.
 */
static void ellipsize(Ui *u, float size, int face, float maxw, const char *text,
                      char *out, size_t cap) {
    if (!text || cap < 4) return;
    snprintf(out, cap, "%s", text);
    float w = ui_measure(u, size, face, out);
    if (w <= maxw) return;
    float ell_w = ui_measure(u, size, face, "…");
    size_t n = strlen(out);
    /* Quita caracteres UTF-8 completos hasta que quepa con la elipsis. */
    while (n > 0 && ui_measure(u, size, face, out) > maxw - ell_w) {
        do {
            n--;
        } while (n > 0 && ((unsigned char)out[n] & 0xC0) == 0x80);
        out[n] = 0;
    }
    char *sp = strrchr(out, ' ');
    if (sp && sp > out && (size_t)(sp - out) > 6) *sp = 0;
    size_t len = strlen(out);
    if (len + 4 < cap) snprintf(out + len, cap - len, "…");
}

void ui_text_w(Ui *u, float x, float y, float w, float size, int face,
               uint32_t rgba, int align, const char *text) {
    char buf[512];
    ellipsize(u, size, face, w, text, buf, sizeof(buf));
    float tw = ui_measure(u, size, face, buf);
    float px = x;
    if (align == 1) px = x + (w - tw) * 0.5f;
    if (align == 2) px = x + w - tw;
    ui_text_at(u, px, y + size * 0.80f, size, face, rgba, buf);
}

void ui_image(Ui *u, const GfxImage *img, float x, float y, float w, float h) {
    if (!img || img->w <= 0 || img->h <= 0) return;
    /* La imagen se dibuja directamente en el framebuffer: hay que volcar antes
       los tri?ngulos pendientes para que no la tapen. */
    flush();
    gfx_draw_image(img, x * u->dens, y * u->dens, w * u->dens, h * u->dens);
}

void ui_flush(void) { flush(); }

void ui_metric(Ui *u, float x, float baseline, float size, uint32_t color,
               const char *value, const char *unit) {
    ui_text_at(u, x, baseline, size, FONT_SEMIBOLD, color, value);
    if (unit && *unit) {
        float vw = ui_measure(u, size, FONT_SEMIBOLD, value);
        ui_text_at(u, x + vw + size * 0.18f, baseline - size * 0.05f,
                   size * 0.42f, FONT_REGULAR, ui_alpha(color, 0.75f), unit);
    }
}

/**
 * @brief Extrae la siguiente línea que cabe en `maxw`, sin partir palabras.
 *
 * Devuelve el puntero al resto del texto, o NULL al terminar. `out` recibe la
 * línea (puede quedar vacía si el texto trae un salto explícito).
 */
static const char *next_line(Ui *u, float size, int face, float maxw,
                             const char *p, char *out, size_t cap) {
    out[0] = 0;
    while (*p == ' ') p++;
    if (!*p) return NULL;
    if (*p == '\n') {
        p++;
        return p;
    }
    size_t n = 0;
    while (*p && *p != '\n') {
        const char *ws = p;
        while (*p && *p != ' ' && *p != '\n') p++;
        size_t wlen = (size_t)(p - ws);
        if (n + wlen + 2 >= cap) break;
        char tmp[640];
        size_t tn = 0;
        if (n > 0) {
            memcpy(tmp, out, n);
            tn = n;
            tmp[tn++] = ' ';
        }
        memcpy(tmp + tn, ws, wlen);
        tn += wlen;
        tmp[tn] = 0;
        float wdt = ui_measure(u, size, face, tmp);
        if (wdt > maxw && n > 0) {
            p = ws; /* la palabra no cabe: queda para la línea siguiente */
            break;
        }
        memcpy(out, tmp, tn + 1);
        n = tn;
        while (*p == ' ') p++;
    }
    return p;
}

bool ui_text_field(Ui *u, UiRect r, char *buf, int cap, int id) {
    if (!buf || cap <= 1) return false;
    bool over = ui_hit(u, r);
    if (over && u->just_down) {
        if (u->focus != id) {
            u->focus = id;
            u->edit_cursor = (int)strlen(buf);
            u->edit_off = 0;
        }
    }
    bool focused = u->focus == id;
    bool changed = false;
    if (focused) {
        int len = (int)strlen(buf);
        int cur = u->edit_cursor;
        if (cur < 0) cur = 0;
        if (cur > len) cur = len;
        for (int q = 0; q < u->edit_len; q++) {
            int ch = u->edit_buf[q];
            if (ch == 13 || ch == 27) {
                u->focus = 0;
                break;
            } else if (ch == 8 || ch == -8) { /* retroceso */
                if (cur > 0) {
                    memmove(buf + cur - 1, buf + cur, (size_t)(len - cur) + 1);
                    cur--;
                    len--;
                    changed = true;
                }
            } else if (ch == -46) { /* Supr */
                if (cur < len) {
                    memmove(buf + cur, buf + cur + 1, (size_t)(len - cur));
                    len--;
                    changed = true;
                }
            } else if (ch == -37) { /* Izquierda */
                if (cur > 0) cur--;
            } else if (ch == -39) { /* Derecha */
                if (cur < len) cur++;
            } else if (ch == -36) { /* Inicio */
                cur = 0;
            } else if (ch == -35) { /* Fin */
                cur = len;
            } else if (ch >= 32 && ch < 127) {
                if (len + 1 < cap) {
                    memmove(buf + cur + 1, buf + cur, (size_t)(len - cur) + 1);
                    buf[cur] = (char)ch;
                    cur++;
                    len++;
                    changed = true;
                }
            }
        }
        u->edit_len = 0;
        if (cur < 0) cur = 0;
        if (cur > len) cur = len;
        u->edit_cursor = cur;

        /* Mantén el cursor visible dentro de la caja. */
        float avail = r.w - 20.0f;
        int off = u->edit_off;
        if (off < 0) off = 0;
        if (off > len) off = len;
        if (cur < off) off = cur;
        for (int guard = 0; guard < cap + 1; guard++) {
            if (cur <= off) break;
            char tmp[512];
            int n = cur - off;
            if (n >= (int)sizeof(tmp)) n = (int)sizeof(tmp) - 1;
            memcpy(tmp, buf + off, (size_t)n);
            tmp[n] = 0;
            if (ui_measure(u, 12.0f, FONT_REGULAR, tmp) <= avail) break;
            off++;
        }
        u->edit_off = off;
    }

    ui_rrect(u, r, 8.0f, focused ? C_SURF3 : C_SURF2);
    ui_rrect_outline(u, r, 8.0f, focused ? 1.6f : 1.0f,
                     focused ? C_ACCENT : C_LINE);
    char view[512];
    int off = focused ? u->edit_off : 0;
    if (off < 0) off = 0;
    int remain = (int)strlen(buf) - off;
    if (remain < 0) remain = 0;
    if (remain >= (int)sizeof(view)) remain = (int)sizeof(view) - 1;
    memcpy(view, buf + off, (size_t)remain);
    view[remain] = 0;
    ui_text_at(u, r.x + 10, r.y + (r.h - 12.0f) * 0.5f + 10.0f, 12.0f,
               FONT_REGULAR, C_TEXT, remain ? view : " ");
    if (focused) {
        char pre[512];
        int n = u->edit_cursor - off;
        if (n < 0) n = 0;
        if (n >= (int)sizeof(pre)) n = (int)sizeof(pre) - 1;
        memcpy(pre, buf + off, (size_t)n);
        pre[n] = 0;
        float cx = r.x + 10.0f + ui_measure(u, 12.0f, FONT_REGULAR, pre);
        float blink = (float)((int)(u->time * 2.0) % 2);
        if (blink < 0.5f)
            ui_rect_fill(u, ui_rect(cx + 1, r.y + 8, 1.5f, r.h - 16), C_ACCENT);
    }
    return changed;
}

float ui_text_wrap(Ui *u, UiRect box, float size, int face, uint32_t rgba,
                   float line_gap, const char *text) {
    if (!text || !*text) return 0.0f;
    float lh = font_line_height(u->font, face, size * u->dens) / u->dens;
    float y = box.y;
    const char *p = text;
    char line[640];
    int guard = 0;
    while (p && *p && guard++ < 200) {
        const char *next = next_line(u, size, face, box.w, p, line, sizeof(line));
        if (line[0]) ui_text_at(u, box.x, y + size * 0.80f, size, face, rgba,
                                line);
        y += lh + line_gap;
        if (next == p) break;
        p = next;
        if (!p || !*p) break;
    }
    return (y - box.y) - line_gap;
}

float ui_para(Ui *u, UiRect box, float size, int face, uint32_t rgba,
              const char *text) {
    return ui_text_wrap(u, box, size, face, rgba, size * 0.36f, text);
}

/* --- Widgets ------------------------------------------------------------- */

void ui_card(Ui *u, UiRect r, uint32_t fill) {
    ui_rrect(u, r, 16.0f, fill);
    ui_rrect_outline(u, r, 16.0f, 1.0f, ui_alpha(C_LINE, 0.85f));
}

void ui_section(Ui *u, float x, float y, const char *label) {
    ui_text(u, x, y, 11.5f, FONT_SEMIBOLD, C_DIM, "%s", label);
    float w = ui_measure(u, 11.5f, FONT_SEMIBOLD, label);
    ui_line(u, x + w + 10, y + 7, x + w + 34, y + 7, 1.0f, C_LINE);
}

static float radius_of(UiRect r) {
    float rad = 13.0f;
    if (rad > r.h * 0.5f) rad = r.h * 0.5f;
    return rad;
}

bool ui_button(Ui *u, UiRect r, int id, const char *label, BtnKind kind) {
    bool over = ui_hit(u, r);
    if (over) u->hot = id;
    bool clicked = false;
    if (over && u->just_down) u->active = id;
    if (u->active == id && u->just_up) {
        if (over) clicked = true;
        u->active = 0;
    }
    bool pressed = (u->active == id) && u->down;
    float hov = over && !pressed ? 0.06f : 0.0f;
    uint32_t bg, fg;
    float rad = radius_of(r);
    switch (kind) {
        case BTN_PRIMARY:
            bg = pressed ? ui_mix(C_ACCENT, 0x000000FFu, 0.16f)
                         : ui_mix(C_ACCENT, 0xFFFFFFFFu, hov * 0.5f);
            fg = 0x08221EFFu;
            break;
        case BTN_SOFT:
            bg = pressed ? C_SURF3 : ui_mix(C_SURF2, 0xFFFFFFFFu, hov);
            fg = C_TEXT;
            break;
        case BTN_DANGER:
            bg = pressed ? ui_mix(C_BAD, 0x000000FFu, 0.2f) : C_BAD;
            fg = 0x2A0C0AFFu;
            break;
        default:
            bg = pressed ? ui_alpha(C_SURF2, 0.9f)
                         : (over ? ui_alpha(C_SURF2, 0.65f) : 0u);
            fg = over ? C_TEXT : C_MUTED;
            break;
    }
    if (bg & 0xFFu) ui_rrect(u, r, rad, bg);
    if (kind == BTN_GHOST) ui_rrect_outline(u, r, rad, 1.0f, C_LINE);
    ui_text_w(u, r.x + 12.0f, r.y + (r.h - 15.0f) * 0.5f, r.w - 24.0f, 15.0f,
              FONT_SEMIBOLD, fg, 1, label);
    return clicked;
}

bool ui_button_icon(Ui *u, UiRect r, int id, const char *glyph,
                    const char *label, BtnKind kind) {
    bool clicked = ui_button(u, r, id, "", kind);
    float gw = ui_measure(u, 18.0f, FONT_REGULAR, glyph);
    float lw = ui_measure(u, 15.0f, FONT_SEMIBOLD, label);
    float total = gw + (lw > 0 ? 8.0f + lw : 0.0f);
    float x = r.x + (r.w - total) * 0.5f;
    uint32_t fg = kind == BTN_PRIMARY ? 0x08221EFFu : C_TEXT;
    ui_text_at(u, x, r.y + r.h * 0.5f + 6.0f, 18.0f, FONT_REGULAR, fg, glyph);
    if (lw > 0)
        ui_text_w(u, x + gw + 8.0f, r.y + (r.h - 15.0f) * 0.5f, lw, 15.0f,
                  FONT_SEMIBOLD, fg, 0, label);
    return clicked;
}

int ui_segment(Ui *u, UiRect r, int id, const char **labels, int count,
               int selected) {
    int result = -1;
    float gap = 6.0f;
    float w = (r.w - gap * (float)(count - 1)) / (float)count;
    for (int i = 0; i < count; i++) {
        UiRect b = ui_rect(r.x + (float)i * (w + gap), r.y, w, r.h);
        bool over = ui_hit(u, b);
        if (over && u->just_down) u->active = id + i + 1;
        bool clicked = false;
        if (u->active == id + i + 1 && u->just_up) {
            if (over) clicked = true;
            u->active = 0;
        }
        bool sel = i == selected;
        uint32_t bg = sel ? ui_alpha(C_ACCENT, 0.16f)
                          : (over ? C_SURF3 : C_SURF2);
        ui_rrect(u, b, 10.0f, bg);
        if (sel) ui_rrect_outline(u, b, 10.0f, 1.0f, ui_alpha(C_ACCENT, 0.55f));
        ui_text_w(u, b.x, b.y + (b.h - 14.0f) * 0.5f, b.w, 14.0f, FONT_SEMIBOLD,
                  sel ? C_ACCENT : C_MUTED, 1, labels[i]);
        if (clicked) result = i;
    }
    return result;
}

bool ui_toggle(Ui *u, UiRect r, int id, bool *on) {
    bool over = ui_hit(u, r);
    if (over && u->just_down) u->active = id;
    bool changed = false;
    if (u->active == id && u->just_up) {
        if (over) {
            *on = !*on;
            changed = true;
        }
        u->active = 0;
    }
    bool v = *on;
    float h = r.h < 26.0f ? r.h : 26.0f;
    UiRect track = ui_rect(r.x + r.w - 46.0f, r.y + (r.h - h) * 0.5f, 46.0f, h);
    ui_rrect(u, track, h * 0.5f, v ? C_ACCENT : C_SURF3);
    float knob = h - 6.0f;
    float kx = v ? track.x + track.w - knob - 3.0f : track.x + 3.0f;
    ui_circle(u, kx + knob * 0.5f, track.y + h * 0.5f, knob * 0.5f,
              v ? 0x08221EFFu : C_MUTED);
    return changed;
}

void ui_progress(Ui *u, UiRect r, float t, uint32_t color) {
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    ui_rrect(u, r, r.h * 0.5f, C_SURF3);
    if (t > 0.001f)
        ui_rrect(u, ui_rect(r.x, r.y, r.w * t, r.h), r.h * 0.5f, color);
}

void ui_chip(Ui *u, float x, float y, const char *text, uint32_t color,
             bool filled) {
    float tw = ui_measure(u, 12.0f, FONT_SEMIBOLD, text);
    float w = tw + 20.0f;
    UiRect r = ui_rect(x, y, w, 24.0f);
    if (filled) {
        ui_rrect(u, r, 12.0f, ui_alpha(color, 0.16f));
        ui_rrect_outline(u, r, 12.0f, 1.0f, ui_alpha(color, 0.35f));
    } else {
        ui_rrect_outline(u, r, 12.0f, 1.0f, ui_alpha(color, 0.45f));
    }
    ui_text_at(u, x + 10.0f, y + 16.0f, 12.0f, FONT_SEMIBOLD, color, text);
}

void ui_progress_ring(Ui *u, float cx, float cy, float radius, float thick,
                      float t, uint32_t color) {
    ui_ring(u, cx, cy, radius, thick, 0.0f, 6.2831853f, ui_alpha(C_SURF3, 0.9f));
    if (t > 0.0f) {
        if (t > 1.0f) t = 1.0f;
        ui_ring(u, cx, cy, radius, thick, -1.5707963f,
                -1.5707963f + 6.2831853f * t, color);
    }
}

/* --- Gráficas ------------------------------------------------------------ */

void ui_spark(Ui *u, UiRect r, const float *v, int n, float lo, float hi,
              uint32_t color, bool fill) {
    if (n < 2 || !v) return;
    float span = hi - lo;
    if (span < 1e-6f) span = 1.0f;
    float py[512];
    if (n > 512) n = 512;
    for (int i = 0; i < n; i++) {
        float t = (v[i] - lo) / span;
        if (t < 0.0f) t = 0.0f;
        if (t > 1.0f) t = 1.0f;
        py[i] = r.y + r.h - t * r.h;
    }
    if (fill) {
        uint32_t fc = ui_alpha(color, 0.14f);
        for (int i = 0; i + 1 < n; i++) {
            float x0 = r.x + r.w * (float)i / (float)(n - 1);
            float x1 = r.x + r.w * (float)(i + 1) / (float)(n - 1);
            tri(x0 * u->dens, py[i] * u->dens, x1 * u->dens, py[i + 1] * u->dens,
                x1 * u->dens, (r.y + r.h) * u->dens, fc);
            tri(x0 * u->dens, py[i] * u->dens, x1 * u->dens,
                (r.y + r.h) * u->dens, x0 * u->dens, (r.y + r.h) * u->dens, fc);
        }
    }
    for (int i = 0; i + 1 < n; i++) {
        float x0 = r.x + r.w * (float)i / (float)(n - 1);
        float x1 = r.x + r.w * (float)(i + 1) / (float)(n - 1);
        if (v[i] <= 0.0f || v[i + 1] <= 0.0f) continue;
        ui_line(u, x0, py[i], x1, py[i + 1], 2.0f, color);
    }
}

void ui_pitch_trace(Ui *u, UiRect r, const float *hz, const float *conf,
                    int n, float lo_hz, float hi_hz, float target_lo,
                    float target_hi, uint32_t color) {
    if (n < 1 || !hz) return;
    if (target_hi > target_lo) {
        float t0 = (target_lo - lo_hz) / (hi_hz - lo_hz);
        float t1 = (target_hi - lo_hz) / (hi_hz - lo_hz);
        UiRect band = ui_rect(r.x, r.y + r.h * (1.0f - t1), r.w,
                              r.h * (t1 - t0));
        ui_rrect(u, band, 6.0f, ui_alpha(C_GOOD, 0.10f));
        ui_line(u, band.x, band.y, band.x + band.w, band.y, 1.0f,
                ui_alpha(C_GOOD, 0.30f));
        ui_line(u, band.x, band.y + band.h, band.x + band.w, band.y + band.h,
                1.0f, ui_alpha(C_GOOD, 0.30f));
    }
    for (int i = 0; i + 1 < n; i++) {
        if (conf && (conf[i] < 0.35f || conf[i + 1] < 0.35f)) continue;
        if (hz[i] <= 0.0f || hz[i + 1] <= 0.0f) continue;
        float t0 = (hz[i] - lo_hz) / (hi_hz - lo_hz);
        float t1 = (hz[i + 1] - lo_hz) / (hi_hz - lo_hz);
        float x0 = r.x + r.w * (float)i / (float)(n - 1);
        float x1 = r.x + r.w * (float)(i + 1) / (float)(n - 1);
        float y0 = r.y + r.h * (1.0f - t0);
        float y1 = r.y + r.h * (1.0f - t1);
        ui_line(u, x0, y0, x1, y1, 2.6f, color);
    }
}

void ui_meter(Ui *u, UiRect r, float t, float zone_lo, float zone_hi,
              uint32_t color) {
    ui_rrect(u, r, r.h * 0.5f, C_SURF3);
    if (zone_hi > zone_lo) {
        ui_rrect(u,
                 ui_rect(r.x + r.w * zone_lo, r.y, r.w * (zone_hi - zone_lo),
                         r.h),
                 r.h * 0.5f, ui_alpha(C_GOOD, 0.18f));
    }
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    if (t > 0.01f) ui_rrect(u, ui_rect(r.x, r.y, r.w * t, r.h), r.h * 0.5f, color);
}
