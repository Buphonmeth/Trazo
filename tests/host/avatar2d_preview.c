/**
 * @file avatar2d_preview.c
 * @brief Genera una lámina de muestra del módulo Avatar2D.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "avatar2d.h"
#include "gfx.h"
#include "ui.h"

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

static void step(A2D_Avatar *av, A2D_Inputs in, int frames) {
    for (int i = 0; i < frames; ++i) {
        avatar2d_update(av, &in, 1.0f / 60.0f);
        av->x = 0.0f;
        av->y = 0.0f;
        av->ground_y = 0.0f;
        av->on_ground = true;
    }
}

static A2D_Color rgb(int r, int g, int b) {
    A2D_Color c = { (uint8_t)r, (uint8_t)g, (uint8_t)b, 255 };
    return c;
}

static void frame_begin(Ui *u) {
    u->mx = -1;
    u->my = -1;
    u->down = false;
    u->just_down = false;
    u->just_up = false;
    u->wheel = 0.0f;
}

int main(void) {
    const int W = 2560, H = 1440;
    gfx_set_clear_color(0x10141CFFu);
    gfx_begin(W, H);
    Ui u;
    memset(&u, 0, sizeof(u));
    u.dens = 1.0f;
    u.w = (float)W;
    u.h = (float)H;
    frame_begin(&u);
    ui_rect_fill(&u, ui_rect(0, 0, W, H), 0x10141CFFu);
    ui_rect_fill(&u, ui_rect(0, 1200, W, 240), 0x1A202BFFu);
    ui_line(&u, 0, 1200, W, 1200, 4.0f, 0x2C3542FFu);

    A2D_Profile p1 = avatar2d_default_profile();
    p1.shirt_color = rgb(205, 90, 70);
    p1.pants_color = rgb(55, 62, 80);
    p1.hair_color = rgb(72, 44, 28);
    p1.skin_color = rgb(235, 185, 148);
    p1.hair_style = A2D_HAIR_LONG;
    p1.expression = A2D_EXPR_HAPPY;

    A2D_Profile p2 = avatar2d_randomize_profile(7u);
    p2.hair_style = A2D_HAIR_SPIKY;
    p2.accessory = A2D_ACC_GLASSES;
    p2.expression = A2D_EXPR_NEUTRAL;

    A2D_Profile p3 = avatar2d_randomize_profile(42u);
    p3.hair_style = A2D_HAIR_BUN;
    p3.accessory = A2D_ACC_SCARF;
    p3.shirt_color = rgb(55, 165, 105);
    p3.expression = A2D_EXPR_SURPRISED;

    A2D_Profile p4 = avatar2d_randomize_profile(99u);
    p4.hair_style = A2D_HAIR_BALD;
    p4.accessory = A2D_ACC_CAP;
    p4.expression = A2D_EXPR_ANGRY;

    A2D_Avatar av[4];
    avatar2d_init(&av[0], p1, 0, 0);
    avatar2d_init(&av[1], p2, 0, 0);
    avatar2d_init(&av[2], p3, 0, 0);
    avatar2d_init(&av[3], p4, 0, 0);

    A2D_Inputs idle = {0};
    idle.look_active = true;
    idle.look_target = (A2D_Vec2){ 30, -80 };
    step(&av[0], idle, 80);

    A2D_Inputs walk = {0};
    walk.move_x = 1.0f;
    walk.look_active = true;
    walk.look_target = (A2D_Vec2){ 30, -80 };
    step(&av[1], walk, 50);

    A2D_Inputs wave = {0};
    wave.wave_active = true;
    wave.look_active = true;
    wave.look_target = (A2D_Vec2){ 30, -80 };
    step(&av[2], wave, 45);

    A2D_Inputs run = {0};
    run.move_x = -1.0f;
    run.is_running = true;
    run.look_active = true;
    run.look_target = (A2D_Vec2){ -30, -80 };
    step(&av[3], run, 40);

    float xs[4] = { 320, 960, 1600, 2240 };
    for (int i = 0; i < 4; ++i) {
        avatar2d_draw_ui(&u, &av[i], xs[i], 1160.0f, 4.0f);
    }

    /* Etiquetas mínimas con rectángulos y marcas (sin fuente). */
    for (int i = 0; i < 4; ++i) {
        ui_rect_fill(&u, ui_rect(xs[i] - 70, 626, 140, 2),
                     0x2C3542FFu);
    }

    ui_flush();
    gfx_end();
    int pw = 0, ph = 0;
    const uint32_t *px = gfx_soft_pixels(&pw, &ph);
    write_bmp("build/preview/avatar2d.bmp", px, pw, ph);
    printf("avatar2d -> build/preview/avatar2d.bmp (%dx%d)\n", pw, ph);
    return 0;
}
