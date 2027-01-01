/**
 * @file screens_gallery.c
 * @brief Galería de arquetipos: personajes completos listos para editar.
 */
#include <math.h>
#include <stdio.h>

#include "palette.h"
#include "figure.h"
#include "screens.h"
#include "widgets.h"

typedef struct {
    const char *name;
    int style;
    int outfit;
    int palette;
    int hair;
    int hair_color;
    int skin;
    int body;
} Archetype;

static const Archetype ARCH[] = {
    {"Kira", ST_AMERICANO, OUTFIT_CHAQUETA, 0, HAIR_CORTO, 0, 1, BODY_FEM},
    {"Ren", ST_SHONEN, OUTFIT_GI, 1, HAIR_PUNTAS, 0, 1, BODY_MASC},
    {"Lúa", ST_SHOJO, OUTFIT_VESTIDO, 4, HAIR_LARGO, 1, 0, BODY_FEM},
    {"Sable", ST_NOVELA, OUTFIT_ABRIGO, 3, HAIR_UNDERCUT, 1, 2, BODY_NEUTRO},
    {"Ito", ST_SEINEN, OUTFIT_TRAJE, 1, HAIR_UNDERCUT, 0, 2, BODY_MASC},
    {"Mara", ST_ADULTO, OUTFIT_VESTIDO, 4, HAIR_MONO, 0, 0, BODY_FEM},
    {"Nilo", ST_AMERICANO, OUTFIT_ARMADURA, 5, HAIR_CORTO, 0, 3, BODY_MASC},
    {"Emi", ST_SHOJO, OUTFIT_HOODIE, 2, HAIR_COLETA, 2, 4, BODY_FEM},
    {"Dorian", ST_NOVELA, OUTFIT_TUNICA, 2, HAIR_MELENA, 4, 1, BODY_NEUTRO},
};
#define ARCH_N ((int)(sizeof(ARCH) / sizeof(ARCH[0])))

static CharSpec arch_spec(int i) {
    const Archetype *ar = &ARCH[i];
    CharSpec c = char_style_spec(ar->style, ar->name);
    c.outfit = ar->outfit;
    c.palette = ar->palette;
    c.hair = ar->hair;
    c.hair_color = ar->hair_color;
    c.skin = ar->skin;
    c.body = ar->body;
    char_validate(&c);
    return c;
}

void scr_gallery(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Galería");
    ui_text(u, x, y + 32, 12.0f, FONT_REGULAR, C_MUTED,
            "Nueve puntos de partida. Cárgalos y cámbialos todo en el estudio.");
    UiRect rnd = ui_rect(x + w - 128, y + 4, 128, 38);
    if (ui_button(u, rnd, UI_ID, "Sorpréndeme", BTN_PRIMARY)) {
        uint32_t s = a->rng;
        CharSpec c = char_default();
        char_random(&c, &s);
        a->rng = s;
        app_use_character(a, &c);
        return;
    }
    if (ui_button(u, ui_rect(x + w - 254, y + 4, 118, 38), UI_ID,
                  "Mis variantes", BTN_SOFT))
        app_go(a, SC_VARIANTS);

    float top = y + 66;
    int cols = w >= 840 ? 3 : (w >= 540 ? 2 : 1);
    float gap = 14.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 268.0f;
    int rows = (ARCH_N + cols - 1) / cols;
    float content_h = (float)rows * (chh + gap);
    ui_flush();
    gfx_scissor(x * u->dens, top * u->dens, w * u->dens,
                (h - 66.0f) * u->dens);
    for (int i = 0; i < ARCH_N; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(x + (float)cx * (cw + gap),
                              top + (float)cy * (chh + gap) - a->scroll, cw,
                              chh);
        if (card.y + card.h < top || card.y > y + h) continue;
        bool over = ui_hit(u, card);
        ui_rrect(u, card, 14.0f, over ? C_SURF2 : C_SURF);
        ui_rrect_outline(u, card, 14.0f, 1.0f,
                         over ? ui_alpha(C_ACCENT, 0.45f) : C_LINE);
        CharSpec c = arch_spec(i);
        app_apply_global(a, &c);
        UiRect art = ui_rect(card.x + 8, card.y + 8, card.w - 16, 184);
        figure_portrait(u, art, &c, (float)a->now);
        ui_text(u, card.x + 14, card.y + 200, 17.0f, FONT_SEMIBOLD, C_TEXT,
                "%s", c.name);
        ui_text(u, card.x + 14, card.y + 222, 10.5f, FONT_REGULAR, C_DIM,
                "%s · %s", char_style_name(c.style), char_outfit_name(c.outfit));
        ui_text(u, card.x + 14, card.y + 240, 10.0f, FONT_REGULAR,
                ui_alpha(C_ACCENT, 0.85f), "Usar en el estudio  >");
        if (over && u->just_down) u->active = UI_ID + i;
        if (u->active == UI_ID + i && u->just_up) {
            if (over) {
                app_use_character(a, &c);
                u->active = 0;
                break;
            }
            u->active = 0;
        }
    }
    ui_flush();
    gfx_scissor_off();
    a->scroll_max = content_h - (h - 66.0f);
    if (a->scroll_max < 0) a->scroll_max = 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
}
