/**
 * @file screens_pro.c
 * @brief Estudio Pro: acabado de alta calidad y busto 3D opcional.
 */
#include <stdio.h>
#include <math.h>

#include "figure.h"
#include "palette.h"
#include "photo.h"
#include "pro.h"
#include "screens.h"
#include "widgets.h"

static int shade_for_pro(int shader) {
    switch (shader) {
        case 0: return SHADE_CEL;
        case 1: return SHADE_HATCH;
        case 2: return SHADE_TONE;
        default: return SHADE_FLAT;
    }
}

static void sync_pro_shade(App *a) {
    if (a->pro_cascade && a->pro_mode != 2)
        a->ch.shading = shade_for_pro(a->pro_shader);
}

void scr_pro(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Estudio Pro");
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0,
              "Acabado, iluminación y busto 3D opcional con los datos del "
              "personaje.");

    int wide = w >= 900.0f;
    float top = y + 62.0f;
    float gap = 16.0f;
    float art_w = wide ? w * 0.57f : w;
    float art_h = wide ? h - 74.0f : (h - 74.0f) * 0.52f;
    UiRect art = ui_rect(x, top, art_w, art_h);

    if (a->pro_diff && a->hist_pos > 0 && a->pro_mode != 2) {
        CharSpec before = a->history[a->hist_pos - 1];
        CharSpec after = a->ch;
        before.shading = shade_for_pro(a->pro_shader);
        after.shading = shade_for_pro(a->pro_shader);
        float half = art.w * 0.5f;
        UiRect la = ui_rect(art.x, art.y, half, art.h);
        UiRect ra = ui_rect(art.x + half, art.y, half, art.h);
        for (int k = 0; k < 2; k++) {
            UiRect r = k ? ra : la;
            CharSpec *c = k ? &after : &before;
            ui_flush();
            gfx_scissor(r.x * u->dens, r.y * u->dens, r.w * u->dens,
                        r.h * u->dens);
            ui_grad_v(u, r, 0x171B24FFu, 0x090B10FFu);
            if (a->pro_mode == 1)
                figure_portrait(u, ui_inset(r, 6, 6), c, u->time);
            else
                figure_draw(u, ui_inset(r, 6, 6), c, FIG_FINAL, u->time);
            ui_flush();
            gfx_scissor_off();
            ui_text(u, r.x + 10, r.y + 16, 10.0f, FONT_SEMIBOLD, C_ACCENT,
                    k ? "DESPUÉS" : "ANTES");
        }
    } else if (a->pro_mode == 0) {
        CharSpec cc = a->ch;
        cc.shading = shade_for_pro(a->pro_shader);
        ui_rect_fill(u, art, C_BG);
        ui_grad_v(u, art, 0x141821FFu, 0x0A0C11FFu);
        ui_ellipse(u, art.x + art.w * 0.50f, art.y + art.h * 0.30f,
                   art.w * 0.42f, art.h * 0.40f,
                   ui_alpha(0x3A4660FFu, 0.22f));
        figure_draw(u, ui_inset(art, 8, 8), &cc, FIG_FINAL, u->time);
        /* Luz de estudio sobre el papel: responde a azimut e intensidad. */
        float az = a->pro_az * 3.14159265f / 180.0f;
        float lx = art.x + art.w * (0.5f + 0.26f * sinf(az));
        float ly = art.y + art.h * 0.30f;
        float li = a->pro_int;
        ui_ellipse(u, lx, ly, art.w * 0.44f, art.h * 0.38f,
                   ui_alpha(0xFFFFFFFFu, 0.035f * li));
        ui_ellipse(u, art.x + art.w - lx, art.y + art.h - ly,
                   art.w * 0.40f, art.h * 0.34f,
                   ui_alpha(0x000000FFu, 0.045f * li));
        /* Viñeta de estudio sobre el papel. */
        ui_grad_v(u, ui_rect(art.x, art.y, art.w, art.h * 0.10f),
                  ui_alpha(0x000000FFu, 0.18f), 0x00000000u);
        ui_grad_v(u, ui_rect(art.x, art.y + art.h * 0.90f, art.w,
                             art.h * 0.10f),
                  0x00000000u, ui_alpha(0x000000FFu, 0.22f));
    } else if (a->pro_mode == 1) {
        CharSpec cc = a->ch;
        cc.shading = shade_for_pro(a->pro_shader);
        ui_rect_fill(u, art, C_BG);
        ui_grad_v(u, art, 0x171B24FFu, 0x090B10FFu);
        ui_ellipse(u, art.x + art.w * 0.50f, art.y + art.h * 0.34f,
                   art.w * 0.40f, art.h * 0.42f,
                   ui_alpha(0x4A5870FFu, 0.20f));
        figure_portrait(u, ui_inset(art, 8, 8), &cc, u->time);
        ui_grad_v(u, ui_rect(art.x, art.y, art.w, art.h * 0.10f),
                  ui_alpha(0x000000FFu, 0.12f), 0x00000000u);
        ui_grad_v(u, ui_rect(art.x, art.y + art.h * 0.90f, art.w,
                             art.h * 0.10f),
                  0x00000000u, ui_alpha(0x000000FFu, 0.16f));
    } else {
        ProView pv;
        pv.shader = a->pro_shader;
        pv.az = a->pro_az;
        pv.el = a->pro_el;
        pv.intensity = a->pro_int;
        pv.yaw = a->pro_yaw;
        pv.pitch = a->pro_pitch;
        pv.zoom = a->pro_zoom;
        pro_draw_bust(u, art, &a->ch, &pv, u->time);
        ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);
    }

    static const char *shader_names[4] = {"Suave", "Cel", "Rim", "Estudio"};
    static const char *shader2d[4] = {"Cel", "Hatch", "Tono", "Plano"};
    const char *badge = (a->pro_mode == 2) ? shader_names[a->pro_shader]
                                           : shader2d[a->pro_shader];
    ui_text(u, art.x + 12, art.y + 12, 10.0f, FONT_REGULAR,
            ui_alpha(C_TEXT, 0.80f), "%s · %s",
            a->pro_mode == 0 ? "2D" : (a->pro_mode == 1 ? "Busto" : "3D"),
            badge);

    float px = wide ? art.x + art.w + gap : x;
    float py = wide ? top : top + art_h + 18.0f;
    float pw = wide ? w - art.w - gap : w;
    wg_section(u, px, py, pw, "MOTOR");
    py += 20;
    static const char *modes[3] = {"2D Pro", "Busto Pro", "3D Busto"};
    int m = wg_options(u, ui_rect(px, py, pw, 34), UI_ID + 10, modes, 3,
                       a->pro_mode, 3);
    if (m >= 0 && m != a->pro_mode) {
        a->pro_mode = m;
        a->pro_shader = 0;
        sync_pro_shade(a);
    }
    py += 42;
    if (wg_chip(u, ui_rect(px, py, pw, 32), UI_ID + 12,
                "Cascada a todos los módulos", a->pro_cascade)) {
        a->pro_cascade = a->pro_cascade ? false : true;
        if (a->pro_cascade) sync_pro_shade(a);
    }
    py += 38;
    if (wg_chip(u, ui_rect(px, py, pw, 30), UI_ID + 14,
                "Comparar antes / después", a->pro_diff))
        a->pro_diff = a->pro_diff ? false : true;
    py += 36;

    if (a->aesthetic_ok) {
        wg_section(u, px, py, pw, "ESTÉTICA DEL LOTE");
        py += 20;
        float sw = (pw - 5.0f * 4.0f) / 6.0f;
        for (int i = 0; i < a->aesthetic.n_palette && i < 6; i++) {
            UiRect r = ui_rect(px + (sw + 4.0f) * (float)i, py, sw, 18);
            ui_rrect(u, r, 4.0f, aesthetic_color(&a->aesthetic, i));
            ui_rrect_outline(u, r, 4.0f, 1.0f, ui_alpha(C_PAPER_INK, 0.35f));
        }
        py += 22;
        ui_text(u, px, py + 8, 9.2f, FONT_REGULAR, C_DIM,
                "%s · %s · %s · %s", a->aesthetic.temperatura,
                a->aesthetic.contraste, a->aesthetic.textura,
                a->aesthetic.encuadre);
        py += 20;
        if (ui_button(u, ui_rect(px, py, pw, 28), UI_ID + 15,
                      "Aplicar estética del lote", BTN_SOFT))
            app_apply_aesthetic(a);
        py += 34;
    }

    wg_section(u, px, py, pw, "SHADER");
    py += 20;
    int sh = wg_options(u, ui_rect(px, py, pw, 34), UI_ID + 11,
                        a->pro_mode == 2 ? shader_names : shader2d, 4,
                        a->pro_shader, 2);
    if (sh >= 0) {
        a->pro_shader = sh;
        sync_pro_shade(a);
    }
    py += 44;

    wg_section(u, px, py, pw, "ILUMINACIÓN");
    py += 20;
    wg_slider(u, ui_rect(px, py, pw, 28), UI_ID + 20, "Azimut", &a->pro_az,
              0.0f, 360.0f, "%.0f°", 1.0f);
    py += 34;
    wg_slider(u, ui_rect(px, py, pw, 28), UI_ID + 21, "Elevación", &a->pro_el,
              -30.0f, 70.0f, "%.0f°", 1.0f);
    py += 34;
    wg_slider(u, ui_rect(px, py, pw, 28), UI_ID + 22, "Intensidad",
              &a->pro_int, 0.4f, 1.8f, "%.2f", 0.02f);
    py += 42;

    if (a->pro_mode == 2) {
        wg_section(u, px, py, pw, "CÁMARA 3D");
        py += 20;
        wg_slider(u, ui_rect(px, py, pw, 28), UI_ID + 30, "Giro",
                  &a->pro_yaw, -60.0f, 60.0f, "%.0f°", 1.0f);
        py += 34;
        wg_slider(u, ui_rect(px, py, pw, 28), UI_ID + 31, "Inclinación",
                  &a->pro_pitch, -25.0f, 25.0f, "%.0f°", 1.0f);
        py += 34;
        wg_slider(u, ui_rect(px, py, pw, 28), UI_ID + 32, "Zoom",
                  &a->pro_zoom, 0.6f, 1.6f, "%.2f", 0.02f);
        py += 42;
    }

    if (a->training_ok &&
        ui_button(u, ui_rect(px, py, pw, 32), UI_ID + 40,
                  "Aplicar entrenamiento al cuerpo", BTN_SOFT)) {
        photo_apply_training(&a->training, &a->ch);
        char_validate(&a->ch);
        app_toast(a, "Medidas aprendidas aplicadas");
    }
    if (a->training_ok) py += 38;
    if (ui_button(u, ui_rect(px, py, pw, 32), UI_ID + 41, "Aleatorio",
                  BTN_SOFT))
        app_randomize(a);
    py += 38;
    if (ui_button(u, ui_rect(px, py, pw, 32), UI_ID + 42, "Volver al Estudio",
                  BTN_PRIMARY))
        app_back(a);
    py += 42;
    ui_text_w(u, px, py, pw, 9.2f, FONT_REGULAR, C_DIM, 0,
              "El busto 3D usa malla procedural, luz por vértice y sombreado "
              "suave/cel/rim. El modo 2D reutiliza la figura, la ropa y la "
              "paleta del Estudio.");
    a->scroll_max = py + 30 - (wide ? h : h);
    if (a->scroll_max < 0) a->scroll_max = 0;
}
