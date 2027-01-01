/**
 * @file screens_sheet.c
 * @brief Ficha de personaje que se exporta a PNG.
 *
 * Se dibuja a pantalla completa y sale del mismo motor que el estudio: el PNG
 * no es una captura de la interfaz, sino una lámina compuesta.
 */
#include <stdio.h>

#include "palette.h"
#include "figure.h"
#include "screens.h"

static void sheet_row(Ui *u, float x, float *y, float w, const char *k,
                      const char *v) {
    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_DIM, "%s", k);
    ui_text(u, x + w * 0.44f, *y, 11.5f, FONT_SEMIBOLD, C_PAPER_INK, "%s", v);
    ui_line(u, x, *y + 15.0f, x + w, *y + 15.0f, 1.0f, 0x2A211C12u);
    *y += 23.0f;
}

static void sheet_aesthetic(App *a, Ui *u, float x, float y, float w) {
    if (!a->aesthetic_ok) return;
    ui_text(u, x, y, 9.0f, FONT_SEMIBOLD, 0x6B5B4AFFu,
            "ESTÉTICA DEL LOTE · %d imágenes", a->aesthetic.count);
    float sw = (w - 5.0f * 4.0f) / 6.0f;
    for (int i = 0; i < a->aesthetic.n_palette && i < 6; i++) {
        UiRect r = ui_rect(x + (sw + 4.0f) * (float)i, y + 8.0f, sw, 18.0f);
        ui_rrect(u, r, 4.0f, aesthetic_color(&a->aesthetic, i));
        ui_rrect_outline(u, r, 4.0f, 1.0f, 0x2A211C55u);
    }
    ui_text(u, x, y + 40.0f, 8.8f, FONT_REGULAR, 0x6B5B4AFFu,
            "%s · %s · %s · %s · luz %s", a->aesthetic.temperatura,
            a->aesthetic.contraste, a->aesthetic.textura,
            a->aesthetic.fondo, a->aesthetic.encuadre);
}

void scr_sheet(App *a) {
    Ui *u = &a->ui;
    float w = a->wdp, h = a->hdp;
    CharSpec cc = a->ch;
    if (a->aesthetic_ok)
        aesthetic_apply(&a->aesthetic, &cc, NULL, NULL, NULL);
    if (a->turnaround) {
        ui_rect_fill(u, ui_rect(0, 0, w, h), C_PAPER);
        if (a->aesthetic_ok) {
            ui_rect_fill(u, ui_rect(0, 0, w, h),
                         ui_alpha(aesthetic_color(&a->aesthetic, 0), 0.035f));
        }
        ui_text(u, 40, 48, 13.0f, FONT_SEMIBOLD, C_PAPER_INK, "AVATAR TRAINING SUITE");
        ui_text(u, 40, 68, 9.5f, FONT_REGULAR, 0x6B5B4AFFu,
                "turnaround · cuatro poses");
        ui_text(u, w - 260, 48, 10.0f, FONT_SEMIBOLD, 0x6B5B4AFFu,
                "HOJA DE POSES");
        ui_line(u, 40, 82, w - 40, 82, 1.2f, 0x2A211C55u);
        const int poses[4] = {POSE_NEUTRAL, POSE_CONTRAPPOSTO, POSE_CAMINAR,
                              POSE_ACCION};
        float gap = 16.0f;
        float cw = (w - 80.0f - gap * 3.0f) / 4.0f;
        for (int i = 0; i < 4; i++) {
            CharSpec c = cc;
            char_apply_pose(&c, poses[i]);
            char_validate(&c);
            UiRect r = ui_rect(40.0f + (cw + gap) * (float)i, 100.0f, cw,
                               h - 150.0f);
            figure_draw(u, r, &c, FIG_FINAL, 0.0f);
            char lab[64];
            snprintf(lab, sizeof(lab), "%d · %s", i + 1,
                     char_pose_name(poses[i]));
            ui_text_w(u, r.x, r.y + r.h + 8, r.w, 9.5f, FONT_SEMIBOLD,
                      0x6B5B4AFFu, 1, lab);
        }
        sheet_aesthetic(a, u, 40.0f, h - 58.0f, w - 80.0f);
        return;
    }
    ui_rect_fill(u, ui_rect(0, 0, w, h), C_PAPER);
    if (a->aesthetic_ok)
        ui_rect_fill(u, ui_rect(0, 0, w, h),
                     ui_alpha(aesthetic_color(&a->aesthetic, 0), 0.035f));
    float m = 40.0f;
    /* Marco de lámina. */
    ui_rect_fill(u, ui_rect(m * 0.55f, m * 0.55f, w - m * 1.1f, 1.2f),
                 0x2A211C40u);
    ui_rect_fill(u, ui_rect(m * 0.55f, h - m * 0.55f - 1.2f, w - m * 1.1f,
                            1.2f),
                 0x2A211C40u);

    ui_text(u, m, m + 4, 13.0f, FONT_SEMIBOLD, C_PAPER_INK, "AVATAR TRAINING SUITE");
    ui_text(u, m, m + 22, 9.5f, FONT_REGULAR, 0x6B5B4AFFu,
            "taller de personajes · cómic, manga y novela gráfica");
    ui_text(u, w - m - 220, m + 4, 10.0f, FONT_SEMIBOLD, 0x6B5B4AFFu,
            "FICHA DE PERSONAJE");
    ui_line(u, m, m + 40, w - m, m + 40, 1.4f, 0x2A211C55u);

    float colw = (w - m * 2.0f) * 0.46f;
    float left_x = m;
    float right_x = m + colw + 26;
    float fy = m + 62;

    ui_text(u, left_x, fy, 44.0f, FONT_SEMIBOLD, C_PAPER_INK, "%s", a->ch.name);
    fy += 54;
    ui_text(u, left_x, fy, 12.0f, FONT_REGULAR, 0x6B5B4AFFu,
            "%s · %.1f cabezas · %s", char_style_name(a->ch.style),
            (double)a->ch.heads, char_body_name(a->ch.body));
    fy += 26;
    ui_line(u, left_x, fy, left_x + colw, fy, 1.0f, 0x2A211C33u);
    fy += 14;

    /* Tres pasadas de construcción. */
    float mini_w = (colw - 16.0f) / 3.0f;
    float mini_h = 196.0f;
    const char *labels[3] = {"GESTO", "MANIQUÍ", "TINTA"};
    unsigned masks[3] = {FIG_GESTURE, FIG_MANNEQUIN, FIG_FINAL};
    for (int i = 0; i < 3; i++) {
        CharSpec c = cc;
        UiRect r = ui_rect(left_x + (float)i * (mini_w + 8.0f), fy, mini_w,
                           mini_h);
        if (i == 2) {
            c.shading = SHADE_FLAT;
            c.ink = INK_CLEAN;
        }
        figure_draw(u, r, &c, masks[i], 0.0f);
        ui_text_w(u, r.x, r.y + r.h + 4, r.w, 9.0f, FONT_SEMIBOLD,
                  0x6B5B4AFFu, 1, labels[i]);
    }
    fy += mini_h + 24.0f;

    /* Datos. */
    char tmp[64];
    sheet_row(u, left_x, &fy, colw, "Proporción",
              ui_fmt("%.1f cabezas", (double)a->ch.heads));
    sheet_row(u, left_x, &fy, colw, "Cuerpo",
              char_body_name(a->ch.body));
    sheet_row(u, left_x, &fy, colw, "Mandíbula",
              char_jaw_name(a->ch.jaw));
    sheet_row(u, left_x, &fy, colw, "Ojos",
              ui_fmt("%s · %.2f", char_eyes_name(a->ch.eyes),
                     (double)a->ch.eye_size));
    sheet_row(u, left_x, &fy, colw, "Boca", char_mouth_name(a->ch.mouth));
    sheet_row(u, left_x, &fy, colw, "Cabello",
              ui_fmt("%s", char_hair_name(a->ch.hair)));
    sheet_row(u, left_x, &fy, colw, "Piel", char_skin_name(a->ch.skin));
    sheet_row(u, left_x, &fy, colw, "Vestuario",
              ui_fmt("%s · %s", char_outfit_name(cc.outfit),
                     char_palette_name(cc.palette)));
    sheet_row(u, left_x, &fy, colw, "Acabado",
              ui_fmt("%s · %s · %s", char_ink_name(cc.ink),
                     char_shade_name(cc.shading),
                     char_bg_name(cc.bg)));
    (void)tmp;

    if (fy < h - 90.0f) sheet_aesthetic(a, u, left_x, fy + 10.0f, colw);

    /* Figura final. */
    float fig_w = w - right_x - m;
    UiRect fig = ui_rect(right_x, m + 58, fig_w,
                         h - (m + 58) - 66.0f);
    figure_draw(u, fig, &cc, FIG_FINAL, 0.0f);

    /* Pie. */
    ui_line(u, m, h - m - 24.0f, w - m, h - m - 24.0f, 1.2f, 0x2A211C55u);
    ui_text(u, m, h - m - 16.0f, 9.5f, FONT_REGULAR, 0x6B5B4AFFu,
            "Generado con Avatar Training Suite · el dibujo se reconstruye con geometría "
            "propia, no es un calco.");
    ui_text_w(u, w - m - 220, h - m - 16.0f, 220, 9.5f, FONT_SEMIBOLD,
              0x6B5B4AFFu, 2, "ATS · 1.0");
}
