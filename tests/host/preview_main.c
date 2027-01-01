/**
 * @file preview_main.c
 * @brief Renderiza pantallas a BMP sin ventana (capturas y revisión).
 */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "app.h"
#include "gfx.h"
#include "menu.h"
#include "platform.h"
#include "screens.h"
#include "ui.h"

void ui_frame_begin(Ui *u, float mx, float my, bool down, float wheel,
                    double time);

static void write_bmp(const char *path, const uint32_t *px, int w, int h) {
    FILE *f = fopen(path, "wb");
    if (!f) return;
    uint32_t img = (uint32_t)(w * h * 4);
    uint8_t hdr[54] = {0};
    hdr[0] = 'B';
    hdr[1] = 'M';
    memcpy(hdr + 2, &(uint32_t){54 + img}, 4);
    memcpy(hdr + 10, &(uint32_t){54}, 4);
    memcpy(hdr + 14, &(uint32_t){40}, 4);
    memcpy(hdr + 18, &w, 4);
    memcpy(hdr + 22, &h, 4);
    memcpy(hdr + 26, &(uint16_t){1}, 2);
    memcpy(hdr + 28, &(uint16_t){32}, 2);
    memcpy(hdr + 34, &img, 4);
    fwrite(hdr, 1, 54, f);
    for (int y = h - 1; y >= 0; y--)
        fwrite(px + (size_t)y * (size_t)w, 4, (size_t)w, f);
    fclose(f);
}

int main(int argc, char **argv) {
    const char *arg = argc > 1 ? argv[1] : "studio";
    int w = 1280, h = 860;
    float dens = 1.0f;
    bool desk = true;
    const char *which = arg;
    const char *out_name = arg;
    if (strncmp(arg, "phone:", 6) == 0) {
        desk = false;
        which = arg + 6;
        out_name = which;
        w = 430;
        h = 880;
        dens = 2.0f;
    }

    App *app = app_new();
    if (!app) return 1;
    if (!app_load(app)) {
        fprintf(stderr, "no se pudo cargar la app\n");
        return 1;
    }
    app_resize(app, (int)(w * dens), (int)(h * dens), dens);
    Ui *u = app_ui(app);
    u->w = (float)w;
    u->h = (float)h;
    u->dens = dens;
    app->now = 1.0;
    if (!strcmp(which, "photo_result")) {
        photo_load_demo(&app->ref);
        photo_apply(&app->ref, &app->ch);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "photo_base")) {
        photo_load_demo(&app->ref);
        app->ref.show_base = 1;
        which = "photo";
    } else if (!strcmp(which, "base")) {
        app->ch.base = BASE_1950;
        app->ch.base_only = 1;
        app->tab = 3;
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "style_linea")) {
        char_apply_style(&app->ch, ST_LINEA);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "style_noir")) {
        char_apply_style(&app->ch, ST_NOIR);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "style_webtoon")) {
        char_apply_style(&app->ch, ST_WEBTOON);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "silhouette_curva")) {
        char_apply_silhouette(&app->ch, SIL_CURVA);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "figura_fem_shonen")) {
        char_apply_style(&app->ch, ST_SHONEN);
        char_apply_figure(&app->ch, FIGURE_FEMENINA);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "figura_masc_shojo")) {
        char_apply_style(&app->ch, ST_SHOJO);
        char_apply_figure(&app->ch, FIGURE_MASCULINA);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "rostro")) {
        app->tab = 1;
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "ropa")) {
        app->tab = 3;
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "outfit_parka")) {
        app->ch.outfit = OUTFIT_PARKA;
        app->tab = 3;
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "venus")) {
        char_apply_style(&app->ch, ST_ADULTO);
        char_apply_figure(&app->ch, FIGURE_FEMENINA);
        char_apply_silhouette(&app->ch, SIL_VENUS);
        char_apply_pose(&app->ch, POSE_ARQUEADA);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "hentai")) {
        char_apply_style(&app->ch, ST_HENTAI);
        app->screen = SC_STUDIO;
        which = "studio";
    } else if (!strcmp(which, "brunet")) {
        photo_load_demo(&app->ref);
        app->ref.brunet = 1;
        which = "photo";
    } else if (!strcmp(which, "pose_pinup")) {
        char_apply_figure(&app->ch, FIGURE_FEMENINA);
        char_apply_silhouette(&app->ch, SIL_ECCHI);
        char_apply_pose(&app->ch, POSE_PINUP);
        app->screen = SC_STUDIO;
        which = "studio";
    }


    if (!strcmp(which, "home")) {
        app->screen = SC_HOME;
        which = "home";
    } else if (!strcmp(which, "char3d")) {
        app->screen = SC_CHAR3D;
        which = "char3d";
    } else if (!strcmp(which, "character")) {
        app->screen = SC_CHAR3D;
        which = "char3d";
    } else if (!strcmp(which, "modules_resultado")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(3);
        which = "modules_resultado";
    } else if (!strcmp(which, "modules_menu_archivo")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(3);
        which = "modules_resultado";
        menu_modules_preview_open(app, 0, 1, 1, 0);
    } else if (!strcmp(which, "modules_menu_cuerpo")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(3);
        which = "modules_resultado";
        menu_modules_preview_open(app, 2, 0, 0, 1);
    } else if (!strcmp(which, "modules_menu_diagnostico")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(3);
        which = "modules_resultado";
        menu_modules_preview_open(app, 4, 5, 5, 0);
    } else if (!strcmp(which, "modules_menu_jiggle")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(3);
        which = "modules_resultado";
        menu_modules_preview_open(app, 3, 7, 7, 0);
    } else if (!strcmp(which, "modules_menu_medidas")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(3);
        which = "modules_resultado";
        menu_modules_preview_open(app, 2, 1, 1, 0);
    } else if (!strcmp(which, "modules_t3rgb")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(6);
        which = "modules_t3rgb";
    } else if (!strcmp(which, "modules_tamano")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        which = "modules_tamano";
    } else if (!strcmp(which, "modules_tamano_piernas")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        scr_modules_tamano_set_page(1);
        which = "modules_tamano";
    } else if (!strcmp(which, "modules_tamano_tronco")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        scr_modules_tamano_set_page(2);
        which = "modules_tamano";
    } else if (!strcmp(which, "modules_tamano_cabeza")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        scr_modules_tamano_set_page(3);
        which = "modules_tamano";
    } else if (!strcmp(which, "modules_tamano_busto_gluteos")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        scr_modules_tamano_set_page(4);
        which = "modules_tamano";
    } else if (!strcmp(which, "modules_lab")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(8);
        which = "modules_lab";
    } else if (!strcmp(which, "modules_pose")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(9);
        which = "modules_pose";
    } else if (!strcmp(which, "modules_tamano_s0b_save")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        scr_modules_tamano_s0b();
        scr_modules_tamano_save();
        which = "modules_tamano";
    } else if (!strcmp(which, "modules_tamano_escalas_save")) {
        app->screen = SC_MODULES;
        scr_modules_set_tab(7);
        scr_modules_tamano_set_independent_scales(-0.60f, 0.75f);
        scr_modules_tamano_save();
        scr_modules_tamano_set_page(4);
        which = "modules_tamano";
    }
    gfx_set_clear_color(0x0C0E13FFu);
    gfx_begin((int)(w * dens), (int)(h * dens));
    ui_frame_begin(u, -1, -1, false, 0.0f, 0.0);
    app_render_screen(app, which);
    ui_frame_end(u);
    gfx_end();
    int pw, ph;
    const uint32_t *px = gfx_soft_pixels(&pw, &ph);
    char path[256];
    snprintf(path, sizeof(path), "build/preview/%s%s.bmp",
             desk ? "" : "phone_", out_name);
    write_bmp(path, px, pw, ph);
    printf("preview %s -> %s (%dx%d)\n", which, path, pw, ph);
    fflush(stdout);
    app_free(app);
    fflush(stdout);
    _Exit(0);
}
