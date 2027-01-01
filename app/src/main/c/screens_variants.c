/**
 * @file screens_variants.c
 * @brief Biblioteca de variantes guardadas por el usuario.
 */
#include <stdio.h>

#include "figure.h"
#include "palette.h"
#include "screens.h"

void scr_variants(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Variantes");
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0,
              "Guarda el personaje actual, cárgalo o borra un hueco. Se "
              "conservan cuerpo, ropa, cara y acabado.");
    ui_text(u, x, y + 52, 9.8f, FONT_REGULAR, C_DIM, "%d de %d huecos usados",
            (int)(a->slot_used[0] + a->slot_used[1] + a->slot_used[2] +
                  a->slot_used[3] + a->slot_used[4] + a->slot_used[5] +
                  a->slot_used[6] + a->slot_used[7]),
            APP_SLOTS);

    if (ui_button(u, ui_rect(x + w - 108, y + 4, 108, 32), UI_ID, "Volver",
                  BTN_SOFT))
        app_back(a);

    int cols = w > 900 ? 4 : (w > 620 ? 3 : 2);
    float gap = 12.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 300.0f;
    float top = y + 78;
    for (int i = 0; i < APP_SLOTS; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(x + (float)cx * (cw + gap),
                              top + (float)cy * (chh + gap), cw, chh);
        if (card.y + card.h > y + h) continue;
        bool over = ui_hit(u, card);
        bool sel = a->slot_cur == i;
        ui_rrect(u, card, 12.0f, over || sel ? C_SURF2 : C_SURF);
        ui_rrect_outline(u, card, 12.0f, sel ? 1.8f : 1.0f,
                         sel ? C_ACCENT : C_LINE);
        UiRect art = ui_rect(card.x + 8, card.y + 8, card.w - 16, 176);
        if (a->slot_used[i]) {
            CharSpec c = a->slots[i];
            app_apply_global(a, &c);
            figure_portrait(u, art, &c, u->time);
            ui_text_w(u, card.x + 10, card.y + 190, card.w - 20, 10.0f,
                      FONT_SEMIBOLD, C_TEXT, 0, a->slots[i].name);
            char meta[80];
            snprintf(meta, sizeof(meta), "%s · %s",
                     char_style_name(a->slots[i].style),
                     char_outfit_name(a->slots[i].outfit));
            ui_text_w(u, card.x + 10, card.y + 204, card.w - 20, 9.0f,
                      FONT_REGULAR, C_DIM, 0, meta);
        } else {
            ui_rect_fill(u, art, C_SURF3);
            ui_text_w(u, art.x, art.y + art.h * 0.45f, art.w, 10.0f,
                      FONT_REGULAR, C_DIM, 1, "hueco libre");
            char lab[32];
            snprintf(lab, sizeof(lab), "Variante %d", i + 1);
            ui_text_w(u, card.x + 10, card.y + 190, card.w - 20, 10.0f,
                      FONT_REGULAR, C_DIM, 0, lab);
        }
        float bw = (card.w - 28.0f) / 3.0f;
        float by = card.y + 226;
        if (a->slot_used[i] &&
            ui_button(u, ui_rect(card.x + 10, by, bw, 28),
                      UI_ID + i * 4 + 1, "Abrir", BTN_SOFT))
            app_slot_load(a, i);
        if (ui_button(u, ui_rect(card.x + 10 + (bw + 4), by, bw, 28),
                      UI_ID + i * 4 + 2, "Poner", BTN_SOFT)) {
            app_slot_save(a, i);
        }
        if (a->slot_used[i] &&
            ui_button(u, ui_rect(card.x + 10 + (bw + 4) * 2, by, bw, 28),
                      UI_ID + i * 4 + 3, "Borrar", BTN_SOFT))
            app_slot_clear(a, i);
        if (over && u->just_down) a->slot_cur = i;
    }
}
