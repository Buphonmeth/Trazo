/**
 * @file widgets.c
 * @brief Implementación de los controles del taller.
 */
#include "widgets.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

#include "palette.h"

static float clampf(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

bool wg_slider(Ui *u, UiRect r, int id, const char *label, float *v, float lo,
               float hi, const char *fmt, float step) {
    bool changed = false;
    float track_y = r.y + 24.0f;
    UiRect track = ui_rect(r.x, track_y, r.w - 54.0f, 6.0f);
    UiRect hit = ui_rect(r.x, r.y, r.w, 36.0f);
    bool over = ui_hit(u, hit);
    if (over && u->just_down) u->active = id;
    if (u->active == id && u->down) {
        float t = (u->mx - track.x) / track.w;
        t = clampf(t, 0.0f, 1.0f);
        float nv = lo + (hi - lo) * t;
        if (step > 0.0f) nv = floorf(nv / step + 0.5f) * step;
        if (fabsf(nv - *v) > 1e-4f) {
            *v = nv;
            changed = true;
        }
    }
    char buf[48];
    snprintf(buf, sizeof(buf), fmt, (double)*v);
    ui_text(u, r.x, r.y + 1.0f, 12.0f, FONT_SEMIBOLD,
            over ? C_TEXT : C_MUTED, "%s", label);
    ui_text_w(u, r.x, r.y + 1.0f, r.w, 12.0f, FONT_REGULAR, C_TEXT, 2, buf);
    ui_rrect(u, track, 3.0f, C_SURF3);
    float t = (*v - lo) / (hi - lo);
    t = clampf(t, 0.0f, 1.0f);
    if (t > 0.01f)
        ui_rrect(u, ui_rect(track.x, track.y, track.w * t, track.h), 3.0f,
                 C_ACCENT);
    float kx = track.x + track.w * t;
    ui_circle(u, kx, track.y + track.h * 0.5f, over || u->active == id ? 7.0f : 5.5f,
              C_TEXT);
    ui_circle(u, kx, track.y + track.h * 0.5f, 3.0f, C_ACCENT);
    return changed;
}

bool wg_slider_fine(Ui *u, UiRect r, int id, const char *label, float *v, float lo,
                    float hi, const char *fmt, float step, float sensitivity) {
    /* Arrastre RELATIVO: al pulsar no salta al punto del ratón. La dosis cambia
       con el desplazamiento desde el ancla, escalada por sensitivity. Para el
       torso, 10% de recorrido y paso .001 evita saltos de dosis excesivos. */
    bool changed = false; static int drag_id = -1; static float start_x = 0.0f, anchor = 0.0f;
    float track_y = r.y + 24.0f; UiRect track = ui_rect(r.x, track_y, r.w - 54.0f, 6.0f); UiRect hit = ui_rect(r.x, r.y, r.w, 36.0f);
    bool over = ui_hit(u, hit);
    if (over && u->just_down) { u->active = id; drag_id = id; start_x = u->mx; anchor = *v; }
    if (u->active == id && u->down && drag_id == id) {
        float nv = anchor + (u->mx - start_x) * ((hi - lo) / track.w) * sensitivity;
        nv = clampf(nv, lo, hi);
        if (step > 0.0f) nv = floorf(nv / step + 0.5f) * step;
        if (nv > hi) nv = hi; if (nv < lo) nv = lo;
        if (fabsf(nv - *v) > 1e-6f) { *v = nv; changed = true; }
    }
    if (u->active != id && drag_id == id) drag_id = -1;
    char buf[48]; snprintf(buf, sizeof(buf), fmt, (double)*v);
    ui_text(u, r.x, r.y + 1.0f, 12.0f, FONT_SEMIBOLD, over ? C_TEXT : C_MUTED, "%s", label);
    ui_text_w(u, r.x, r.y + 1.0f, r.w, 12.0f, FONT_REGULAR, C_TEXT, 2, buf);
    ui_rrect(u, track, 3.0f, C_SURF3); float t = clampf((*v - lo) / (hi - lo), 0.0f, 1.0f);
    if (t > 0.01f) ui_rrect(u, ui_rect(track.x, track.y, track.w * t, track.h), 3.0f, C_ACCENT);
    float kx = track.x + track.w * t; ui_circle(u, kx, track.y + track.h * 0.5f, over || u->active == id ? 7.0f : 5.5f, C_TEXT); ui_circle(u, kx, track.y + track.h * 0.5f, 3.0f, C_ACCENT);
    return changed;
}

int wg_options(Ui *u, UiRect r, int id, const char **labels, int n, int sel,
               int cols) {
    if (cols < 1) cols = 1;
    int rows = (n + cols - 1) / cols;
    float gap = 6.0f;
    float bh = (r.h - gap * (float)(rows - 1)) / (float)rows;
    if (bh > 32.0f) bh = 32.0f;
    float bw = (r.w - gap * (float)(cols - 1)) / (float)cols;
    int clicked = -1;
    for (int i = 0; i < n; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect b = ui_rect(r.x + (float)cx * (bw + gap),
                           r.y + (float)cy * (bh + gap), bw, bh);
        bool over = ui_hit(u, b);
        int bid = id + i;
        if (over && u->just_down) u->active = bid;
        if (u->active == bid && u->just_up) {
            if (over) clicked = i;
            u->active = 0;
        }
        bool s = i == sel;
        ui_rrect(u, b, 9.0f, s ? ui_alpha(C_ACCENT, 0.16f)
                               : (over ? C_SURF3 : C_SURF2));
        if (s) ui_rrect_outline(u, b, 9.0f, 1.0f, ui_alpha(C_ACCENT, 0.55f));
        ui_text_w(u, b.x + 4.0f, b.y + (b.h - 13.0f) * 0.5f, b.w - 8.0f, 12.5f,
                  FONT_SEMIBOLD, s ? C_ACCENT : C_MUTED, 1, labels[i]);
    }
    return clicked;
}

int wg_swatches(Ui *u, UiRect r, int id, const uint32_t *cols, int n, int sel) {
    int clicked = -1;
    int per = n > 0 ? (int)(r.w / (float)n) : 0;
    if (per > 40) per = 40;
    for (int i = 0; i < n; i++) {
        float cx = r.x + (float)per * ((float)i + 0.5f);
        float cy = r.y + r.h * 0.5f;
        bool over = ui_hit(u, ui_rect(cx - 15.0f, cy - 15.0f, 30.0f, 30.0f));
        int bid = id + i;
        if (over && u->just_down) u->active = bid;
        if (u->active == bid && u->just_up) {
            if (over) clicked = i;
            u->active = 0;
        }
        ui_circle(u, cx, cy, 13.0f, cols[i]);
        if (i == sel) {
            ui_ring(u, cx, cy, 16.0f, 2.0f, 0.0f, 6.283f, C_ACCENT);
        } else {
            ui_ring(u, cx, cy, 13.5f, 1.0f, 0.0f, 6.283f,
                    ui_alpha(C_PAPER_INK, 0.35f));
        }
    }
    return clicked;
}

bool wg_chip(Ui *u, UiRect r, int id, const char *label, bool active) {
    bool over = ui_hit(u, r);
    if (over && u->just_down) u->active = id;
    bool clicked = false;
    if (u->active == id && u->just_up) {
        if (over) clicked = true;
        u->active = 0;
    }
    uint32_t bg = active ? ui_alpha(C_ACCENT, 0.18f)
                         : (over ? C_SURF3 : ui_alpha(C_SURF2, 0.7f));
    ui_rrect(u, r, r.h * 0.5f, bg);
    if (active) ui_rrect_outline(u, r, r.h * 0.5f, 1.0f, ui_alpha(C_ACCENT, 0.5f));
    ui_text_w(u, r.x + 6.0f, r.y + (r.h - 12.0f) * 0.5f, r.w - 12.0f, 12.0f,
              FONT_SEMIBOLD, active ? C_ACCENT : C_MUTED, 1, label);
    return clicked;
}

int wg_tabs(Ui *u, UiRect r, int id, const char **labels, int n, int sel) {
    int clicked = -1;
    float tw = r.w / (float)n;
    for (int i = 0; i < n; i++) {
        UiRect b = ui_rect(r.x + tw * (float)i, r.y, tw, r.h);
        bool over = ui_hit(u, b);
        int bid = id + i;
        if (over && u->just_down) u->active = bid;
        if (u->active == bid && u->just_up) {
            if (over && i != sel) clicked = i;
            u->active = 0;
        }
        bool s = i == sel;
        ui_text_w(u, b.x, b.y + 6.0f, b.w, 12.5f, FONT_SEMIBOLD,
                  s ? C_TEXT : (over ? C_MUTED : C_DIM), 1, labels[i]);
        if (s)
            ui_rect_fill(u, ui_rect(b.x + b.w * 0.22f, b.y + b.h - 3.0f,
                                    b.w * 0.56f, 2.5f),
                         C_ACCENT);
    }
    return clicked;
}

void wg_section(Ui *u, float x, float y, float w, const char *label) {
    ui_text(u, x, y, 10.5f, FONT_SEMIBOLD, C_DIM, "%s", label);
    float tw = ui_measure(u, 10.5f, FONT_SEMIBOLD, label);
    ui_line(u, x + tw + 8.0f, y + 7.0f, x + w, y + 7.0f, 1.0f,
            ui_alpha(C_LINE, 0.9f));
}
