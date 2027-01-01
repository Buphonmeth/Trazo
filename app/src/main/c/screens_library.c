/**
 * @file screens_library.c
 * @brief Repositorio visual: elegir qué fotos entrenan al avatar.
 */
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "library.h"
#include "palette.h"
#include "photo.h"
#include "screens.h"
#include "widgets.h"

#define LIB_DIR                                                               \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"     \
    "refs_privadas\\imagenes"
#define DISCARD_DIR                                                           \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"     \
    "refs_privadas\\descartadas"

static const char *file_name(const char *p) {
    const char *a = strrchr(p, '\\');
    const char *b = strrchr(p, '/');
    if (a && b) return (a > b ? a : b) + 1;
    if (a) return a + 1;
    if (b) return b + 1;
    return p;
}

void scr_library(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    library_scan(&a->lib, LIB_DIR);
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Biblioteca");
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0,
              "Marca la casilla de cada foto que quieras usar para entrenar; "
              "el resto se ignora.");
    ui_text_w(u, x, y + 50, w, 9.8f, FONT_REGULAR, C_DIM, 0,
              ui_fmt("%d fotos · %d marcadas para entrenar", a->lib.count,
                     library_selected_count(&a->lib)));

    float by = y + 76;
    if (ui_button(u, ui_rect(x, by, 104, 32), UI_ID, "Todas", BTN_SOFT)) {
        library_set_all(&a->lib, true);
        a->lib_confirm = false;
    }
    if (ui_button(u, ui_rect(x + 112, by, 104, 32), UI_ID, "Ninguna",
                  BTN_SOFT)) {
        library_set_all(&a->lib, false);
        a->lib_confirm = false;
    }
    if (ui_button(u, ui_rect(x + 224, by, 176, 32), UI_ID,
                  "Entrenar marcadas", BTN_PRIMARY)) {
        int selected = library_selected_count(&a->lib);
        if (selected == 0) {
            app_toast(a, "Marca al menos una foto");
        } else if (!a->lib_confirm) {
            a->lib_confirm = true;
            char msg[128];
            snprintf(msg, sizeof(msg),
                     "Confirma: se descartarán %d no marcadas",
                     a->lib.count - selected);
            app_toast(a, msg);
        } else {
            a->lib_confirm = false;
            int moved = library_discard_unselected(&a->lib, DISCARD_DIR);
            PhotoTraining tr;
            if (library_train(&a->lib, &tr)) {
                a->training = tr;
                a->training_ok = true;
                /* Etapa 1: ajustar el cuerpo sobre la capa base (sin ropa). */
                int outfit = a->ch.outfit;
                int palette = a->ch.palette;
                int base = a->ch.base;
                int base_only = a->ch.base_only;
                a->ch.base = BASE_MODERN;
                a->ch.base_only = 1;
                photo_apply_training(&tr, &a->ch);
                /* Etapa 2: volver a vestir con la ropa elegida. */
                a->ch.outfit = outfit;
                a->ch.palette = palette;
                a->ch.base = base;
                a->ch.base_only = base_only;
                char_validate(&a->ch);
                library_rescan(&a->lib, LIB_DIR);
                char msg[160];
                snprintf(msg, sizeof(msg),
                         "Entrenadas %d · %d descartadas", tr.count, moved);
                app_toast(a, msg);
                app_go(a, SC_STUDIO);
            } else {
                library_rescan(&a->lib, LIB_DIR);
                app_toast(a, "No se pudo medir; revisa las fotos marcadas");
            }
        }
    }
    if (ui_button(u, ui_rect(x + w - 108, by, 108, 32), UI_ID, "Volver",
                  BTN_SOFT))
        app_back(a);
    if (ui_button(u, ui_rect(x + w - 216, by, 100, 32), UI_ID, "Actualizar",
                  BTN_SOFT))
        library_rescan(&a->lib, LIB_DIR);
    if (ui_button(u, ui_rect(x + w - 312, by, 88, 32), UI_ID, "Look",
                  BTN_PRIMARY)) {
        const char *pick = NULL;
        for (int i = 0; i < a->lib.count; i++) {
            if (a->lib.selected[i]) { pick = a->lib.paths[i]; break; }
        }
        if (pick) app_apply_ref_style(a, pick);
        else app_toast(a, "Marca una foto para aplicar su look");
    }

    float top = by + 46;
    int cols = w >= 880 ? 4 : (w >= 620 ? 3 : 2);
    float gap = 12.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 208.0f;
    int rows = (a->lib.count + cols - 1) / cols;
    float content_h = (float)rows * (chh + gap);
    ui_flush();
    gfx_scissor(x * u->dens, top * u->dens, w * u->dens,
                (h - (top - y)) * u->dens);
    for (int i = 0; i < a->lib.count; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(x + (float)cx * (cw + gap),
                              top + (float)cy * (chh + gap) - a->scroll, cw,
                              chh);
        if (card.y + card.h < top || card.y > y + h) continue;
        bool over = ui_hit(u, card);
        bool sel = a->lib.selected[i] != 0;
        ui_rrect(u, card, 12.0f, over ? C_SURF2 : C_SURF);
        ui_rrect_outline(u, card, 12.0f, sel ? 1.8f : 1.0f,
                         sel ? C_ACCENT : C_LINE);
        UiRect art = ui_rect(card.x + 8, card.y + 8, card.w - 16, 142);
        const GfxImage *thumb = library_thumb(&a->lib, i);
        if (thumb && thumb->rgba && thumb->w > 0)
            ui_image(u, thumb, art.x, art.y, art.w, art.h);
        else {
            ui_rect_fill(u, art, C_SURF3);
            ui_text_w(u, art.x, art.y + art.h * 0.45f, art.w, 10.0f,
                      FONT_REGULAR, C_DIM, 1, "sin vista previa");
        }
        ui_text_w(u, card.x + 8, card.y + 152, card.w - 16, 9.3f, FONT_REGULAR,
                  C_DIM, 0, file_name(a->lib.paths[i]));
        UiRect cb = ui_rect(card.x + 8, card.y + 166, 34, 34);
        bool cb_over = ui_hit(u, cb);
        ui_rrect(u, cb, 8.0f, sel ? C_ACCENT : (cb_over ? C_SURF2 : C_SURF3));
        ui_rrect_outline(u, cb, 8.0f, 1.5f,
                         sel ? C_ACCENT : ui_alpha(C_PAPER_INK, 0.45f));
        if (sel) {
            ui_line(u, cb.x + 8, cb.y + 17, cb.x + 14, cb.y + 24, 3.4f,
                    C_BG);
            ui_line(u, cb.x + 14, cb.y + 24, cb.x + 26, cb.y + 9, 3.4f,
                    C_BG);
        }
        ui_text(u, card.x + 50, card.y + 174, 10.2f, FONT_SEMIBOLD,
                sel ? C_ACCENT : C_MUTED, "Entrenar");
        /* Alterna al pulsar: evita que el clic se pierda al soltar fuera. */
        if (over && u->just_down) library_toggle(&a->lib, i);
    }
    ui_flush();
    gfx_scissor_off();
    a->scroll_max = content_h - (h - (top - y));
    if (a->scroll_max < 0) a->scroll_max = 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
}
