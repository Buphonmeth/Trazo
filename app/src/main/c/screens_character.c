/**
 * @file screens_character.c
 * @brief Pantalla nativa del personaje 3D: estado, apariencia, ropa y pose.
 *
 * La app controla la interaccion y el estado visible; el worker local
 * tools/trazo_app_worker.py lee/guarda character.json y renderiza la preview con
 * Blender. La pantalla expone solo acciones de usuario, sin siglas de desarrollo.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "palette.h"
#include "screens.h"
#include "widgets.h"
#include "platform.h"

static GfxImage g_char_img;
static int g_char_loaded;       /* 1 ok, -1 error, 0 pendiente */
static char g_char_status[768] = "(sin estado cargado)";

static void char_read_status(void) {
    const char *paths[] = {
        "app\\src\\main\\assets\\trazo3d\\status.txt",
        "dist\\assets\\trazo3d\\status.txt",
        "assets\\trazo3d\\status.txt",
        NULL
    };
    g_char_status[0] = 0;
    for (int i = 0; paths[i]; ++i) {
        FILE *f = fopen(paths[i], "rb");
        if (!f) continue;
        size_t n = fread(g_char_status, 1, sizeof(g_char_status) - 1, f);
        fclose(f);
        g_char_status[n] = 0;
        while (n > 0 && (g_char_status[n - 1] == '\n' || g_char_status[n - 1] == '\r'))
            g_char_status[--n] = 0;
        return;
    }
    snprintf(g_char_status, sizeof(g_char_status), "Pulsa Actualizar vista para cargar el estado");
}

static void char_ensure_loaded(void) {
    if (g_char_loaded == 1 || g_char_loaded == -1) return;
    if (g_char_img.rgba) free(g_char_img.rgba);
    memset(&g_char_img, 0, sizeof(g_char_img));
    g_char_loaded = plat_asset_image("trazo3d/preview.bmp", &g_char_img.w,
                                     &g_char_img.h, &g_char_img.rgba) ? 1 : -1;
    char_read_status();
}

static bool char_run_action(App *a, const char *action) {
    char cmd[256];
    snprintf(cmd, sizeof(cmd), "trazo\\tools\\trazo_app_worker.py --action %s", action);
    bool ok = plat_run_tool(cmd);
    g_char_loaded = 0;
    if (ok) app_toast(a, "Personaje guardado y vista actualizada");
    else app_toast(a, "No se pudo actualizar; revisa la vista o reintenta");
    return ok;
}

void scr_char3d(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w, h = a->content.h;
    char_ensure_loaded();

    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Personaje 3D — demo técnica de desarrollo");
    ui_text(u, x, y + 33, 11.0f, FONT_REGULAR, C_MUTED,
            "Calidad gradual: la base MPFB es una aproximación de desarrollo; R1–R6 están pendientes de revisión y R7 sigue sin aplicar. No es producto aprobado.");

    float top = y + 62.0f;
    bool wide = w >= 880.0f;
    float panel_w = wide ? 300.0f : 0.0f;
    float preview_w = wide ? w - panel_w - 16.0f : w;
    float preview_h = wide ? h - 74.0f : (h - 74.0f) * 0.55f;
    UiRect art = ui_rect(x, top, preview_w, preview_h);
    ui_rrect(u, art, 12.0f, 0x10141CFFu);
    ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);
    if (g_char_loaded == 1 && g_char_img.rgba && g_char_img.w > 0 && g_char_img.h > 0) {
        float sc = (art.w - 12.0f) / (float)g_char_img.w;
        float sy = (art.h - 12.0f) / (float)g_char_img.h;
        if (sy < sc) sc = sy;
        float dw = g_char_img.w * sc, dh = g_char_img.h * sc;
        ui_image(u, &g_char_img, art.x + (art.w - dw) * 0.5f,
                 art.y + (art.h - dh) * 0.5f, dw, dh);
    } else {
        ui_text_w(u, art.x, art.y + art.h * 0.42f, art.w, 15.0f, FONT_SEMIBOLD,
                  C_MUTED, 1, "Sin vista del personaje");
        ui_text_w(u, art.x, art.y + art.h * 0.42f + 24.0f, art.w, 10.5f,
                  FONT_REGULAR, C_DIM, 1, "Pulsa Actualizar vista para generar la vista actual.");
    }

    float px = wide ? art.x + art.w + 16.0f : x;
    float py = wide ? top : top + preview_h + 10.0f;
    float pw = wide ? panel_w : w;
    float ph = wide ? preview_h : (h - preview_h - 96.0f);
    ui_rrect(u, ui_rect(px, py, pw, ph), 12.0f, C_SURF);
    wg_section(u, px + 16, py + 12.0f, pw - 32, "ESTADO ACTUAL");

    char st[768];
    snprintf(st, sizeof(st), "%s", g_char_status);
    char *nl = strchr(st, '\n');
    char *line2 = NULL;
    if (nl) { *nl = 0; line2 = nl + 1; }
    ui_text_w(u, px + 16, py + 37.0f, pw - 32, 10.0f, FONT_REGULAR, C_TEXT, 0, st);
    if (line2) ui_text_w(u, px + 16, py + 54.0f, pw - 32, 10.0f, FONT_REGULAR, C_MUTED, 0, line2);

    float sy = py + 84.0f;
    float bh = 30.0f, gap = 6.0f;
#define CHAR_BTN(id, label, action, stype) \
    do { \
        if (ui_button(u, ui_rect(px + 16, sy, pw - 32, bh), UI_ID + (id), (label), (stype))) \
            char_run_action(a, (action)); \
        sy += bh + gap; \
    } while (0)
    wg_section(u, px + 16, sy, pw - 32, "POSE");
    sy += 20.0f;
    CHAR_BTN(3402, "Pose relajada", "pose_relaxed", BTN_PRIMARY);
    CHAR_BTN(3403, "Pose inicial", "pose_rest", BTN_SOFT);
    wg_section(u, px + 16, sy, pw - 32, "ROPA");
    sy += 20.0f;
    CHAR_BTN(3404, "Traje casual", "outfit_casual", BTN_SOFT);
    CHAR_BTN(3405, "Traje deportivo", "outfit_sports", BTN_SOFT);
    wg_section(u, px + 16, sy, pw - 32, "APARIENCIA");
    sy += 20.0f;
    CHAR_BTN(3406, "Piel clara y ojos verdes", "look_fair_green", BTN_SOFT);
    CHAR_BTN(3407, "Piel trigueña y ojos azules", "look_tan_blue", BTN_SOFT);
    CHAR_BTN(3401, "Actualizar vista", "refresh", BTN_GHOST);
#undef CHAR_BTN

    if (wide) {
        ui_text_w(u, art.x + 12, art.y + art.h - 24.0f, art.w - 24, 9.5f, FONT_REGULAR, C_DIM, 0,
                  "Vista del personaje actual. Ropa, pose y apariencia se aplican al estado guardado.");
    }
}
