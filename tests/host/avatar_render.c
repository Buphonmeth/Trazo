/**
 * @file avatar_render.c
 * @brief Renderiza el avatar procedural a BMP para pasarlo por ONNX.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "char.h"
#include "fastgen.h"
#include "figure.h"
#include "gfx.h"
#include "ui.h"

static void write_bmp(const char *path, const uint32_t *px, int w, int h) {
    FILE *f = fopen(path, "wb");
    if (!f) return;
    uint32_t img = (uint32_t)(w * h * 4);
    uint8_t hdr[54] = {0};
    hdr[0] = 'B'; hdr[1] = 'M';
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
    const char *text = "";
    const char *out = "build/avatar_base.bmp";
    const char *labels = NULL;
    int seed = -1;
    bool anatomy = false, female = false;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--text") && i + 1 < argc) text = argv[++i];
        else if (!strcmp(argv[i], "--out") && i + 1 < argc) out = argv[++i];
        else if (!strcmp(argv[i], "--labels") && i + 1 < argc)
            labels = argv[++i];
        else if (!strcmp(argv[i], "--seed") && i + 1 < argc)
            seed = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--anatomy")) anatomy = true;
        else if (!strcmp(argv[i], "--female")) female = true;
    }
    const int W = 512, H = 768;
    CharSpec c = char_default();
    if (seed >= 0) {
        uint32_t s = (uint32_t)seed * 2654435761u + 12345u;
        char_random(&c, &s);
        if (female) c.body = BODY_FEM;
    } else {
        char_apply_pose(&c, POSE_MODELO);
        fastgen_apply(text, &c);
    }
    if (anatomy) {
        /* Vista de estudio: silueta despejada para etiquetar anatomía. */
        c.bg = BG_PAPER;
        c.shading = SHADE_FLAT;
        c.hair = HAIR_CORTO;
        c.base_only = 1;
        c.base = BASE_1920;
        c.arm_l = c.arm_r = 0.35f;
        c.lean = 0.0f;
        c.head_tilt = 0.0f;
        c.stance = 0.45f;
    }
    if (labels && labels[0]) {
        FILE *lj = fopen(labels, "wb");
        if (lj) {
            fprintf(lj,
                    "{\"seed\":%d,\"heads\":%.3f,\"build\":%.3f,"
                    "\"shoulder\":%.3f,\"waist\":%.3f,\"hip\":%.3f,"
                    "\"chest\":%.3f,\"bust\":%.3f,\"muscle\":%.3f,"
                    "\"arm_w\":%.3f,\"thigh\":%.3f,\"calf\":%.3f,"
                    "\"neck\":%.3f,\"body\":%d,\"style\":%d}\n",
                    seed, (double)c.heads, (double)c.build,
                    (double)c.shoulder, (double)c.waist, (double)c.hip,
                    (double)c.chest, (double)c.bust, (double)c.muscle,
                    (double)c.arm_w, (double)c.thigh, (double)c.calf,
                    (double)c.neck, c.body, c.style);
            fclose(lj);
        }
    }
    gfx_set_clear_color(0xFFFFFFFFu);
    gfx_begin(W, H);
    Ui u;
    memset(&u, 0, sizeof(u));
    u.dens = 1.0f;
    u.w = (float)W;
    u.h = (float)H;
    u.mx = -1;
    u.my = -1;
    ui_rect_fill(&u, ui_rect(0, 0, W, H), 0xFFFFFFFFu);
    figure_draw(&u, ui_rect(8, 8, W - 16, H - 16), &c, FIG_FINAL, 0.0f);
    ui_flush();
    gfx_end();
    int pw = 0, ph = 0;
    const uint32_t *px = gfx_soft_pixels(&pw, &ph);
    write_bmp(out, px, pw, ph);
    printf("avatar -> %s (%dx%d)\n", out, pw, ph);
    return 0;
}
