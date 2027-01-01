/**
 * @file screens_ai.c
 * @brief Generación de avatares con ComfyUI y galería de resultados.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "char.h"
#include "figure.h"
#include "image.h"
#include "platform.h"
#include "screens.h"
#include "tags.h"
#include "widgets.h"

#define GEN_DIR                                                               \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"       \
    "refs_privadas\\generado"

static char g_paths[8][512];
static GfxImage g_thumbs[8];
static int g_count = -1;

static void free_gallery(void) {
    for (int i = 0; i < 8; i++) {
        free(g_thumbs[i].rgba);
        g_thumbs[i].rgba = NULL;
        g_thumbs[i].w = g_thumbs[i].h = 0;
    }
}

static void refresh_gallery(void) {
    int n = plat_list_images(GEN_DIR, g_paths, 8);
    if (n == g_count) return;
    free_gallery();
    g_count = n;
    for (int i = 0; i < n; i++) {
        Image img;
        memset(&img, 0, sizeof(img));
        if (!plat_load_image(g_paths[i], &img.w, &img.h, &img.rgba))
            continue;
        image_downscale(&img, 240);
        g_thumbs[i].w = img.w;
        g_thumbs[i].h = img.h;
        g_thumbs[i].rgba = img.rgba;
    }
}

static void gallery(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui;
    wg_section(u, x, y, w, "AVATARES GENERADOS");
    if (ui_button(u, ui_rect(x + w - 104, y + 4, 104, 26), UI_ID + 300,
                  "Refrescar", BTN_SOFT))
        g_count = -1;
    refresh_gallery();
    if (g_count <= 0) {
        ui_text_w(u, x, y + 34, w, 11.0f, FONT_REGULAR, C_DIM, 0,
                  "Sin avatares todavía. Genera uno o revisa la carpeta.");
        return;
    }
    int cols = w > 380 ? 2 : 1;
    float gap = 10.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 220.0f;
    int shown = g_count < 6 ? g_count : 6;
    for (int i = 0; i < shown; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(x + (float)cx * (cw + gap),
                              y + 30 + (float)cy * (chh + gap), cw, chh);
        if (card.y + card.h > y + h) break;
        ui_rrect(u, card, 10.0f, C_SURF2);
        UiRect art = ui_rect(card.x + 6, card.y + 6, card.w - 12, 158);
        if (g_thumbs[i].rgba)
            ui_image(u, &g_thumbs[i], art.x, art.y, art.w, art.h);
        else
            ui_rect_fill(u, art, C_SURF3);
        const char *name = strrchr(g_paths[i], '\\');
        if (!name) name = g_paths[i];
        else name++;
        char nm[48];
        snprintf(nm, sizeof(nm), "%.40s", name);
        ui_text_w(u, card.x + 8, card.y + 168, card.w - 16, 8.6f,
                  FONT_REGULAR, C_DIM, 0, nm);
        float bw = (card.w - 18.0f) * 0.5f;
        if (ui_button(u, ui_rect(card.x + 6, card.y + 184, bw, 26),
                      UI_ID + 400 + i * 2, "Usar", BTN_SOFT))
            app_use_generated(a, g_paths[i], false);
        if (ui_button(u, ui_rect(card.x + 12 + bw, card.y + 184, bw, 26),
                      UI_ID + 401 + i * 2, "Aplicar", BTN_PRIMARY))
            app_use_generated(a, g_paths[i], true);
    }
}

static void fast_preview(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui;
    wg_section(u, x, y, w, a->gen_engine == 2 ? "VISTA ONNX (AnimeGANv2)"
                                              : "VISTA DEL MOTOR LIGERO");
    UiRect art = ui_rect(x, y + 26, w, h - 90);
    ui_rrect(u, art, 12, 0x10141CFFu);
    ui_rrect_outline(u, art, 12, 1.0f, C_LINE);
    figure_draw(u, ui_inset(art, 8, 8), &a->ch, FIG_FINAL, (float)a->now);
    if (ui_button(u, ui_rect(x, art.y + art.h + 8, w, 32), UI_ID + 800,
                  "Abrir en el Estudio", BTN_SOFT))
        app_go(a, SC_STUDIO);
}

void scr_ai(App *a) {    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w;
    float col = w > 900.0f ? w * 0.56f : w;
    float rx = x + col + 18.0f, rw = w - col - 18.0f;

    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Generar avatar");
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0,
              "Motor ligero instantáneo, ComfyUI pesado o ONNX AnimeGANv2.");
    char summary[220];
    snprintf(summary, sizeof(summary), "%s · %s · %s · %s",
             char_style_name(a->ch.style), char_body_name(a->ch.body),
             char_outfit_name(a->ch.outfit), char_skin_name(a->ch.skin));
    ui_text_w(u, x, y + 50, w - 230, 9.5f, FONT_REGULAR, C_DIM, 0, summary);
    if (ui_button(u, ui_rect(x + w - 190, y + 4, 86, 30), UI_ID + 5,
                  "Editar", BTN_SOFT))
        app_go(a, SC_STUDIO);
    if (ui_button(u, ui_rect(x + w - 96, y + 4, 96, 30), UI_ID, "Volver",
                  BTN_SOFT))
        app_back(a);

    float yy = y + 76;
    wg_section(u, x, yy, w, "MOTOR");
    yy += 18;
    static const char *engines[] = {"Ligero", "ComfyUI", "ONNX"};
    int eng = wg_options(u, ui_rect(x, yy, 360, 34), UI_ID + 7, engines, 3,
                         a->gen_engine, 3);
    if (eng >= 0) a->gen_engine = eng;
    yy += 46;

    if (a->gen_engine != 1) {
        ui_text(u, x, yy, 9.0f, FONT_REGULAR, C_DIM,
                "Descripción + etiquetas (pelo, ropa, pose, color, estilo...)");
        ui_text_field(u, ui_rect(x, yy + 12, col, 34), a->gen_extra,
                      (int)sizeof(a->gen_extra), UI_ID + 50);
        yy += 56;
        if (a->gen_engine == 0) {
            if (ui_button(u, ui_rect(x, yy, col, 42), UI_ID + 80,
                          "Generar avatar ligero", BTN_PRIMARY))
                app_generate_fast(a);
        } else if (a->onnx_waiting) {
            ui_text(u, x, yy + 12, 11.0f, FONT_SEMIBOLD, C_ACCENT,
                    "ONNX trabajando: avatar + AnimeGANv2…");
        } else if (ui_button(u, ui_rect(x, yy, col, 42), UI_ID + 81,
                             "Generar con ONNX (AnimeGANv2)", BTN_PRIMARY)) {
            app_generate_onnx(a);
        }
        yy += 50;
        if (a->ai_log[0])
            yy += ui_text_wrap(u, ui_rect(x, yy, col, 80), 9.5f, FONT_REGULAR,
                               C_MUTED, 2.0f, a->ai_log);
        if (rw > 260.0f)
            fast_preview(a, rx, yy + 4, rw, a->content.h - (yy - y) - 20);
    } else {
        yy += 4;
    wg_section(u, x, yy, col, "POSE");
    yy += 20;
    const char *poses[POSE_COUNT];
    for (int i = 0; i < POSE_COUNT; i++) poses[i] = char_pose_name(i);
    int p = wg_options(u, ui_rect(x, yy, col, 110), UI_ID + 10, poses,
                       POSE_COUNT, a->gen_pose, 5);
    if (p >= 0) {
        a->gen_pose = p;
        char_apply_pose(&a->ch, p);
    }
    yy += 118;

    wg_section(u, x, yy, col, "NIVEL");
    yy += 18;
    static const char *levels[3] = {"Neutro", "Sexy", "Boudoir"};
    int lv = wg_options(u, ui_rect(x, yy, col, 34), UI_ID + 30, levels, 3,
                        a->gen_level, 3);
    if (lv >= 0) a->gen_level = lv;
    yy += 42;

    wg_section(u, x, yy, col, "TAMAÑO");
    yy += 18;
    static const char *sizes[3] = {"512×768", "768×1152", "832×1216"};
    int sz = wg_options(u, ui_rect(x, yy, col, 34), UI_ID + 40, sizes, 3,
                        a->gen_size, 3);
    if (sz >= 0) a->gen_size = sz;
    yy += 42;

    ui_text(u, x, yy, 9.0f, FONT_REGULAR, C_DIM,
            "Descripción (se une a las etiquetas)");
    ui_text_field(u, ui_rect(x, yy + 12, col, 32), a->gen_extra,
                  (int)sizeof(a->gen_extra), UI_ID + 50);
    yy += 50;
    ui_text(u, x, yy, 9.0f, FONT_REGULAR, C_DIM, "Negativo extra");
    ui_text_field(u, ui_rect(x, yy + 12, col, 32), a->gen_negative,
                  (int)sizeof(a->gen_negative), UI_ID + 51);
    yy += 50;
    ui_text(u, x, yy, 9.0f, FONT_REGULAR, C_DIM,
            "Checkpoint (vacío = automático)");
    ui_text_field(u, ui_rect(x, yy + 12, col, 32), a->gen_checkpoint,
                  (int)sizeof(a->gen_checkpoint), UI_ID + 52);
    yy += 50;

    wg_slider(u, ui_rect(x, yy, col, 40), UI_ID + 60, "Pasos", &a->gen_steps,
              4.0f, 30.0f, "%.0f", 1.0f);
    yy += 40;
    wg_slider(u, ui_rect(x, yy, col, 40), UI_ID + 61, "CFG", &a->gen_cfg,
              3.0f, 9.0f, "%.1f", 0.1f);
    yy += 44;

    ui_text(u, x, yy, 9.0f, FONT_REGULAR, C_DIM, "Semilla (-1 = aleatoria)");
    ui_text_field(u, ui_rect(x + 170, yy - 8, 110, 28), a->gen_seed_text,
                  (int)sizeof(a->gen_seed_text), UI_ID + 70);
    yy += 34;

    if (a->ai_waiting) {
        ui_text(u, x, yy, 11.0f, FONT_SEMIBOLD, C_ACCENT,
                "Generando en ComfyUI…");
    } else if (ui_button(u, ui_rect(x, yy, col, 40), UI_ID + 80,
                         "Generar avatar con ComfyUI", BTN_PRIMARY)) {
        app_generate_2d(a);
    }
    yy += 46;

    if (a->ai_log[0])
        yy += ui_text_wrap(u, ui_rect(x, yy, col, 60), 9.5f, FONT_REGULAR,
                           C_MUTED, 2.0f, a->ai_log);

    if (rw > 260.0f) {
        gallery(a, rx, y + 82, rw, a->content.h - 90.0f);
    }
    }

    if (ui_button(u, ui_rect(x, a->content.y + a->content.h - 36, 210, 30),
                  UI_ID + 90, "Exportar avatar 3D", BTN_SOFT))
        app_export_3d(a);
}
