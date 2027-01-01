/**
 * @file screens_atelier.c
 * @brief Crítica AtelierSight adaptada: canon, valores, rejilla y feedback.
 */
#include <math.h>
#include <stdio.h>

#include "atelier.h"
#include "palette.h"
#include "photo.h"
#include "screens.h"
#include "widgets.h"

static void refresh_critique(App *a) {
    if (a->ref.img.rgba && !a->ref.analyzed) photo_analyze(&a->ref);
    if (a->ref.img.rgba && (!a->atelier_ok || a->atelier_done != a->atelier_value)) {
        Image tmp;
        if (atelier_transform(&a->ref.img, &tmp, (AtelierValue)a->atelier_value)) {
            if (a->atelier_img.rgba) image_free(&a->atelier_img);
            a->atelier_img = tmp;
            a->atelier_ok = true;
            a->atelier_done = a->atelier_value;
        }
    }
}

void scr_atelier(App *a) {
    refresh_critique(a);
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Crítica Atelier");
    ui_text(u, x, y + 34, 12.0f, FONT_REGULAR, C_MUTED,
            "Mide la referencia contra un canon, estudia sus valores y corrige "
            "el avatar.");

    bool wide = w >= 980.0f;
    float panel_w = wide ? 340.0f : 0.0f;
    float art_w = wide ? w - panel_w - 18.0f : w;
    float art_h = wide ? h - 84.0f : (h - 84.0f) * 0.52f;
    UiRect art = ui_rect(x, y + 70.0f, art_w, art_h);
    ui_rrect(u, art, 12.0f, 0x10141CFFu);
    ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);

    if (a->ref.img.rgba && a->atelier_img.rgba) {
        float iw = (float)a->atelier_img.w, ih = (float)a->atelier_img.h;
        float sc = art.w / iw < art.h / ih ? art.w / iw : art.h / ih;
        sc *= 0.94f;
        UiRect pic = ui_rect(art.x + (art.w - iw * sc) * 0.5f,
                             art.y + (art.h - ih * sc) * 0.5f, iw * sc,
                             ih * sc);
        GfxImage gi = { a->atelier_img.w, a->atelier_img.h,
                        a->atelier_img.rgba };
        ui_image(u, &gi, pic.x, pic.y, pic.w, pic.h);
        atelier_draw_grid(u, pic, (AtelierGrid)a->atelier_grid,
                          ui_alpha(C_ACCENT, 0.70f));
    } else {
        ui_text_w(u, art.x, art.y + art.h * 0.40f, art.w, 15.0f,
                  FONT_SEMIBOLD, C_MUTED, 1, "Sin referencia cargada");
        ui_text_w(u, art.x, art.y + art.h * 0.40f + 24.0f, art.w, 11.0f,
                  FONT_REGULAR, C_DIM, 1,
                  "Carga una foto en Foto o usa el ejemplo.");
    }

    float px = wide ? art.x + art.w + 18.0f : x;
    float py = wide ? y + 70.0f : art.y + art.h + 10.0f;
    float pw = wide ? panel_w : w;
    float ph = wide ? art_h : h - art_h - 90.0f;
    ui_rrect(u, ui_rect(px, py, pw, ph), 12.0f, C_SURF);

    if (ui_button(u, ui_rect(px + 14, py + 12, 132, 32), UI_ID + 20,
                  "Cargar ejemplo", BTN_SOFT)) {
        if (photo_load_demo(&a->ref)) {
            photo_analyze(&a->ref);
            a->atelier_ok = false;
            app_toast(a, "Referencia de ejemplo cargada");
        }
    }
    if (ui_button(u, ui_rect(px + 154, py + 12, 128, 32), UI_ID + 21,
                  "Analizar", BTN_PRIMARY)) {
        photo_analyze(&a->ref);
        app_toast(a, "Referencia analizada");
    }
    float sy = py + 56.0f;

    wg_section(u, px + 14, sy, pw - 28, "CANON");
    sy += 22;
    static const char *canons[] = {"Sin canon", "8H Heroico", "7.5H Natural",
                                   "7.5H Curva", "7H Seinen", "6.5H Anime",
                                   "2.5H Chibi"};
    int nc = wg_options(u, ui_rect(px + 14, sy, pw - 28, 112), UI_ID + 1,
                        canons, AT_CANON_COUNT, a->atelier_canon, 2);
    if (nc >= 0) a->atelier_canon = nc;
    sy += 120;

    wg_section(u, px + 14, sy, pw - 28, "VALORES");
    sy += 22;
    static const char *vals[] = {"Color", "Gris", "Notan", "3 valores",
                                 "5 valores"};
    int nv = wg_options(u, ui_rect(px + 14, sy, pw - 28, 72), UI_ID + 2,
                        vals, AT_VALUE_COUNT, a->atelier_value, 3);
    if (nv >= 0) a->atelier_value = nv;
    sy += 80;

    wg_section(u, px + 14, sy, pw - 28, "REJILLA");
    sy += 22;
    static const char *grids[] = {"Ninguna", "Tercios", "Phi", "Centro"};
    int ng = wg_options(u, ui_rect(px + 14, sy, pw - 28, 68), UI_ID + 3,
                        grids, AT_GRID_COUNT, a->atelier_grid, 4);
    if (ng >= 0) a->atelier_grid = ng;
    sy += 76;

    AtelierReport report;
    atelier_evaluate(&a->ref.an, (AtelierCanon)a->atelier_canon, &report);
    ui_text_w(u, px + 14, sy, pw - 28, 10.0f, FONT_SEMIBOLD, C_ACCENT, 0,
              report.headline);
    sy += 22;
    for (int i = 0; i < report.n_notes; i++) {
        float th = ui_text_wrap(u, ui_rect(px + 14, sy, pw - 28, 80), 9.6f,
                                FONT_REGULAR, C_MUTED, 2.0f, report.notes[i]);
        sy += th + 4.0f;
    }
    sy += 4;
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 34), UI_ID + 4,
                  "Aplicar canon al avatar", BTN_PRIMARY)) {
        if (!a->ref.img.rgba) {
            app_toast(a, "Carga una referencia primero");
        } else {
            atelier_apply_canon(&a->ch, (AtelierCanon)a->atelier_canon);
            a->figure_pref = a->ch.body == BODY_FEM ? FIGURE_FEMENINA
                             : a->ch.body == BODY_MASC ? FIGURE_MASCULINA
                                                       : FIGURE_NEUTRA;
            a->autosave_dirty = true;
            app_go(a, SC_STUDIO);
            app_toast(a, "Canon aplicado al avatar");
        }
    }
    sy += 42;
    char timer[64];
    int sec = (int)(a->atelier_timer + 0.5f);
    snprintf(timer, sizeof(timer), "Gesto: %02d:%02d",
             sec / 60, sec % 60);
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 32), UI_ID + 5, timer,
                  a->atelier_timer_run ? BTN_PRIMARY : BTN_SOFT)) {
        if (a->atelier_timer <= 0.0f) a->atelier_timer = 120.0f;
        a->atelier_timer_run = !a->atelier_timer_run;
    }
    sy += 38;
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 30), UI_ID + 6,
                  "Ir a Foto", BTN_GHOST))
        app_go(a, SC_PHOTO);
}
