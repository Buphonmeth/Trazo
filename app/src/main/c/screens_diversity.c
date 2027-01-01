/**
 * @file screens_diversity.c
 * @brief Matriz de diversidad: doce variantes de toda la combinatoria.
 */
#include <math.h>
#include <stdio.h>

#include "palette.h"
#include "figure.h"
#include "screens.h"
#include "widgets.h"

#define DIV_N 12

static void chip_row(App *a, float x, float y, const char *label,
                     const char *const *labels, int n, int *value,
                     const int *values) {
    Ui *u = &a->ui;
    ui_text(u, x, y + 7, 9.5f, FONT_SEMIBOLD, C_DIM, "%s", label);
    int base = UI_ID + (int)(y * 4.0f);
    float cx = x + 54.0f;
    for (int i = 0; i < n; i++) {
        UiRect r = ui_rect(cx, y, 68.0f, 28.0f);
        if (wg_chip(u, r, base + i, labels[i], *value == values[i])) {
            *value = values[i];
            a->scroll = 0;
        }
        cx += 72.0f;
    }
}

void scr_diversity(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Variedad");
    if (a->div_seed == 0) a->div_seed = 0xB5297A4Du;
    ui_text(u, x, y + 32, 12.0f, FONT_REGULAR, C_MUTED,
            "Doce combinaciones de una matriz de millones. Elige y edita.");
    ui_text_w(u, x, y + 50, w, 9.8f, FONT_REGULAR, C_DIM, 0,
              "10 estilos · 3 figuras · 8 pieles · 12 fisionomías · 8 pelos · "
              "6 colores · 12 prendas · 12 paletas · 7 siluetas = 139.345.920");

    UiRect nb = ui_rect(x + w - 136, y + 4, 136, 36);
    if (ui_button(u, nb, UI_ID, "Nueva serie", BTN_SOFT)) {
        a->div_seed = a->div_seed * 1664525u + 1013904223u;
        a->scroll = 0;
    }

    static const char *figs[4] = {"Todas", "Fem.", "Masc.", "Neutra"};
    static const int figv[4] = {-1, FIGURE_FEMENINA, FIGURE_MASCULINA,
                                FIGURE_NEUTRA};
    static const char *skins[4] = {"Todas", "Claras", "Medias", "Oscuras"};
    static const int skinv[4] = {-1, 0, 1, 2};
    chip_row(a, x, y + 74, "FIGURA", figs, 4, &a->div_figure, figv);
    chip_row(a, x, y + 108, "PIEL", skins, 4, &a->div_skin, skinv);

    float top = y + 148;
    int cols = w >= 880 ? 4 : (w >= 620 ? 3 : 2);
    float gap = 14.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 264.0f;
    int rows = (DIV_N + cols - 1) / cols;
    float content_h = (float)rows * (chh + gap);
    ui_flush();
    gfx_scissor(x * u->dens, top * u->dens, w * u->dens,
                (h - 148.0f) * u->dens);
    for (int i = 0; i < DIV_N; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(x + (float)cx * (cw + gap),
                              top + (float)cy * (chh + gap) - a->scroll, cw,
                              chh);
        if (card.y + card.h < top || card.y > y + h) continue;
        bool over = ui_hit(u, card);
        ui_rrect(u, card, 14.0f, over ? C_SURF2 : C_SURF);
        ui_rrect_outline(u, card, 14.0f, 1.0f,
                         over ? ui_alpha(C_ACCENT, 0.45f) : C_LINE);
        CharSpec c = char_default();
        char_variant(&c, a->div_seed, i, -1, a->div_figure, a->div_skin);
        app_apply_global(a, &c);
        UiRect art = ui_rect(card.x + 8, card.y + 8, card.w - 16, 182);
        figure_portrait(u, art, &c, (float)a->now);
        ui_text(u, card.x + 12, card.y + 196, 16.0f, FONT_SEMIBOLD, C_TEXT,
                "%s", c.name);
        ui_text(u, card.x + 12, card.y + 218, 9.8f, FONT_REGULAR, C_DIM,
                "%s · %s", char_style_name(c.style),
                char_figure_name(c.body == BODY_FEM
                                     ? FIGURE_FEMENINA
                                     : (c.body == BODY_MASC ? FIGURE_MASCULINA
                                                            : FIGURE_NEUTRA)));
        ui_text(u, card.x + 12, card.y + 234, 9.5f, FONT_REGULAR,
                ui_alpha(C_ACCENT, 0.85f), "%s · %s", char_skin_name(c.skin),
                char_outfit_name(c.outfit));
        ui_text(u, card.x + 12, card.y + 248, 9.5f, FONT_REGULAR,
                ui_alpha(C_ACCENT, 0.85f), "Usar en el estudio  >");
        if (over && u->just_down) u->active = UI_ID + 200 + i;
        if (u->active == UI_ID + 200 + i && u->just_up) {
            if (over) {
                app_use_character(a, &c);
                u->active = 0;
                return;
            }
            u->active = 0;
        }
    }
    ui_flush();
    gfx_scissor_off();
    a->scroll_max = content_h - (h - 148.0f);
    if (a->scroll_max < 0) a->scroll_max = 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
}
