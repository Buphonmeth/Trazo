/**
 * @file screens_avatar2d.c
 * @brief Avatar 2D procedural: pose, expresión y perfil serializable.
 */
#include <stdio.h>

#include "avatar2d.h"
#include "palette.h"
#include "screens.h"
#include "widgets.h"

static const char *HAIR_NAMES[] = {"Corto", "Puntas", "Largo", "Moño",
                                   "Calvo"};
static const char *ACC_NAMES[] = {"Nada", "Gafas", "Gorra", "Bufanda"};
static const char *EXPR_NAMES[] = {"Neutral", "Feliz", "Sorprendido",
                                   "Enfadado", "Triste"};

void scr_avatar2d(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Avatar 2D");
    ui_text(u, x, y + 34, 12.0f, FONT_REGULAR, C_MUTED,
            "Motor procedural con locomoción, IK, expresiones y física de "
            "pelo/bufanda.");

    bool wide = w >= 860.0f;
    float panel_w = wide ? 300.0f : 0.0f;
    float stage_w = wide ? w - panel_w - 16.0f : w;
    float stage_h = wide ? h - 78.0f : (h - 78.0f) * 0.56f;
    UiRect stage = ui_rect(x, y + 66.0f, stage_w, stage_h);
    ui_rrect(u, stage, 14.0f, 0x10141CFFu);
    ui_rrect_outline(u, stage, 14.0f, 1.0f, C_LINE);
    float ground = stage.y + stage.h - 34.0f;
    ui_line(u, stage.x + 20, ground, stage.x + stage.w - 20, ground, 1.5f,
            C_LINE);
    float scale = 2.25f;
    if (stage.h < 360.0f) scale = 1.55f;
    avatar2d_draw_ui(u, &a->av2d, stage.x + stage.w * 0.5f, ground, scale);

    char code[192];
    avatar2d_encode_profile(&a->av2d.profile, code, sizeof(code));
    ui_text_w(u, stage.x + 14, stage.y + stage.h - 22.0f, stage.w - 28,
              9.0f, FONT_REGULAR, C_DIM, 0, code);

    float px = wide ? stage.x + stage.w + 16.0f : x;
    float py = wide ? y + 66.0f : stage.y + stage.h + 10.0f;
    float pw = wide ? panel_w : w;
    float ph = wide ? stage.h : h - stage_h - 88.0f;
    ui_rrect(u, ui_rect(px, py, pw, ph), 12.0f, C_SURF);
    float sy = py + 14.0f;

    wg_section(u, px + 14, sy, pw - 28, "ANIMACIÓN");
    sy += 22;
    static const char *modes[] = {"Idle", "Caminar", "Correr", "Saludar",
                                  "Hablar"};
    int md = wg_options(u, ui_rect(px + 14, sy, pw - 28, 62), UI_ID + 1,
                        modes, 5, a->av2d_mode, 3);
    if (md >= 0) a->av2d_mode = md;
    sy += 70;

    wg_section(u, px + 14, sy, pw - 28, "PERFIL");
    sy += 22;
    char label[64];
    snprintf(label, sizeof(label), "Pelo: %s",
             HAIR_NAMES[a->av2d.profile.hair_style]);
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 30), UI_ID + 2, label,
                  BTN_SOFT))
        a->av2d.profile.hair_style =
            (A2D_HairStyle)((a->av2d.profile.hair_style + 1) %
                            A2D_HAIR_COUNT);
    sy += 36;
    snprintf(label, sizeof(label), "Accesorio: %s",
             ACC_NAMES[a->av2d.profile.accessory]);
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 30), UI_ID + 3, label,
                  BTN_SOFT))
        a->av2d.profile.accessory =
            (A2D_Accessory)((a->av2d.profile.accessory + 1) %
                            A2D_ACC_COUNT);
    sy += 36;
    snprintf(label, sizeof(label), "Expresión: %s",
             EXPR_NAMES[a->av2d.profile.expression]);
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 30), UI_ID + 4, label,
                  BTN_SOFT))
        a->av2d.profile.expression =
            (A2D_Expression)((a->av2d.profile.expression + 1) %
                             A2D_EXPR_COUNT);
    sy += 40;

    wg_section(u, px + 14, sy, pw - 28, "PROPORCIÓN");
    sy += 22;
    wg_slider(u, ui_rect(px + 14, sy, pw - 28, 32), UI_ID + 5, "Cabeza",
              &a->av2d.profile.head_scale, 0.80f, 1.30f, "%.2f", 0.01f);
    sy += 36;
    wg_slider(u, ui_rect(px + 14, sy, pw - 28, 32), UI_ID + 6, "Hombros",
              &a->av2d.profile.torso_width, 0.80f, 1.30f, "%.2f", 0.01f);
    sy += 36;
    wg_slider(u, ui_rect(px + 14, sy, pw - 28, 32), UI_ID + 7, "Tamaño",
              &a->av2d.profile.scale, 0.80f, 1.50f, "%.2f", 0.01f);
    sy += 42;

    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 34), UI_ID + 8,
                  "Aleatorio", BTN_PRIMARY)) {
        a->rng = a->rng * 1664525u + 1013904223u;
        a->av2d.profile = avatar2d_randomize_profile(a->rng);
    }
    sy += 42;
    if (ui_button(u, ui_rect(px + 14, sy, pw - 28, 32), UI_ID + 9,
                  "Enviar al Estudio", BTN_SOFT)) {
        a->ch.skin = a->av2d.profile.skin_color.r > 190 ? 0
                     : a->av2d.profile.skin_color.r > 150 ? 3
                                                         : 5;
        a->ch.hair_color = a->av2d.profile.hair_color.r > 120 ? 2 : 0;
        app_go(a, SC_STUDIO);
        app_toast(a, "Perfil 2D enviado al Estudio");
    }
}
