/**
 * @file screens_search.c
 * @brief Parámetros de búsqueda y sitios manuales, editables en la app.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "palette.h"
#include "platform.h"
#include "screens.h"
#include "widgets.h"

#define CFG_FILE                                                              \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"     \
    "refs_privadas\\busqueda.txt"
#define MAX_SITES 8
#define MAX_TAGS 32

typedef struct {
    char sites[MAX_SITES][256];
    int nsites;
    char tags[MAX_TAGS][64];
    int ntags;
    char limit[16], workers[8], dmin[8], dmax[8], timeout[8], maxs[8];
    int opaque, quiet;
} SearchCfg;

static SearchCfg g_cfg;
static int g_loaded;

static void cfg_defaults(void) {
    memset(&g_cfg, 0, sizeof(g_cfg));
    g_cfg.nsites = 1;
    g_cfg.ntags = 3;
    snprintf(g_cfg.tags[0], 64, "%s", "lingerie");
    snprintf(g_cfg.tags[1], 64, "%s", "boudoir");
    snprintf(g_cfg.tags[2], 64, "%s", "model");
    snprintf(g_cfg.limit, sizeof(g_cfg.limit), "8");
    snprintf(g_cfg.workers, sizeof(g_cfg.workers), "1");
    snprintf(g_cfg.dmin, sizeof(g_cfg.dmin), "6");
    snprintf(g_cfg.dmax, sizeof(g_cfg.dmax), "12");
    snprintf(g_cfg.timeout, sizeof(g_cfg.timeout), "150");
    snprintf(g_cfg.maxs, sizeof(g_cfg.maxs), "120");
    g_cfg.opaque = 1;
    g_cfg.quiet = 1;
}

static void cfg_load(void) {
    if (g_loaded) return;
    g_loaded = 1;
    cfg_defaults();
    FILE *f = fopen(CFG_FILE, "rb");
    if (!f) return;
    /* El archivo manda: evita duplicar los valores por defecto. */
    g_cfg.nsites = 0;
    g_cfg.ntags = 0;
    char line[512];
    while (fgets(line, sizeof(line), f)) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        /* Windows guarda busqueda.txt con CRLF. Sin quitar el CR final, el
         * editor mostraba un espacio y al añadir texto partía el sitio en dos
         * líneas al guardar. */
        char *cr = strchr(line, '\r');
        if (cr) *cr = 0;
        char *eq = strchr(line, '=');
        if (!eq) continue;
        *eq = 0;
        const char *k = line, *v = eq + 1;
        while (*v == ' ' || *v == '\t') ++v;
        if (!strcmp(k, "limite")) snprintf(g_cfg.limit, sizeof(g_cfg.limit), "%s", v);
        else if (!strcmp(k, "hilos")) snprintf(g_cfg.workers, sizeof(g_cfg.workers), "%s", v);
        else if (!strcmp(k, "espera_min")) snprintf(g_cfg.dmin, sizeof(g_cfg.dmin), "%s", v);
        else if (!strcmp(k, "espera_max")) snprintf(g_cfg.dmax, sizeof(g_cfg.dmax), "%s", v);
        else if (!strcmp(k, "timeout")) snprintf(g_cfg.timeout, sizeof(g_cfg.timeout), "%s", v);
        else if (!strcmp(k, "max_segundos")) snprintf(g_cfg.maxs, sizeof(g_cfg.maxs), "%s", v);
        else if (!strcmp(k, "opaco")) g_cfg.opaque = atoi(v) ? 1 : 0;
        else if (!strcmp(k, "silencio")) g_cfg.quiet = atoi(v) ? 1 : 0;
        else if (!strcmp(k, "sitio") && g_cfg.nsites < MAX_SITES)
            snprintf(g_cfg.sites[g_cfg.nsites++], 256, "%s", v);
        else if (!strcmp(k, "tag") && g_cfg.ntags < MAX_TAGS)
            snprintf(g_cfg.tags[g_cfg.ntags++], 64, "%s", v);
    }
    fclose(f);
    if (g_cfg.nsites == 0) {
        memset(g_cfg.sites[0], 0, 256);
        g_cfg.nsites = 1;
    }
    if (g_cfg.ntags == 0) {
        memset(g_cfg.tags[0], 0, 64);
        g_cfg.ntags = 1;
    }
    int to = atoi(g_cfg.timeout);
    if (to < 5) to = 5;
    if (to > 60) to = 60;
    snprintf(g_cfg.timeout, sizeof(g_cfg.timeout), "%d", to);
    int ms = atoi(g_cfg.maxs);
    if (ms < 20) ms = 20;
    if (ms > 600) ms = 600;
    snprintf(g_cfg.maxs, sizeof(g_cfg.maxs), "%d", ms);
}

static void cfg_save(void) {
    FILE *f = fopen(CFG_FILE, "wb");
    if (!f) return;
    fprintf(f, "limite=%s\nhilos=%s\nespera_min=%s\nespera_max=%s\n"
               "timeout=%s\nmax_segundos=%s\nopaco=%d\nsilencio=%d\n",
            g_cfg.limit, g_cfg.workers, g_cfg.dmin, g_cfg.dmax, g_cfg.timeout,
            g_cfg.maxs, g_cfg.opaque, g_cfg.quiet);
    for (int i = 0; i < g_cfg.nsites; i++)
        if (g_cfg.sites[i][0]) fprintf(f, "sitio=%s\n", g_cfg.sites[i]);
    for (int i = 0; i < g_cfg.ntags; i++)
        if (g_cfg.tags[i][0]) fprintf(f, "tag=%s\n", g_cfg.tags[i]);
    fclose(f);
}

static void field_row(Ui *u, float x, float *y, float w, const char *label,
                      char *buf, int cap, int id) {
    ui_text(u, x, *y + 8, 10.5f, FONT_REGULAR, C_MUTED, "%s", label);
    ui_text_field(u, ui_rect(x + 120, *y, w - 120, 30), buf, cap, id);
    *y += 38;
}

void scr_search(App *a) {
    Ui *u = &a->ui;
    cfg_load();
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Búsqueda");
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0,
              "Parámetros y sitios del script. Se guardan en la app, no en un "
              "documento aparte.");

    float top = y + 66;
    float footer_h = 86.0f;
    float view_h = h - 66.0f - footer_h;
    if (view_h < 120.0f) view_h = 120.0f;
    float view_bottom = top + view_h;
    if (a->now >= a->refs_poll_t) {
        plat_refs_status(a->refs_status, sizeof(a->refs_status),
                         &a->refs_busy);
        a->refs_poll_t = a->now + 0.8;
    }
    float cw = (w - 20.0f) * 0.5f;
    ui_flush();
    gfx_scissor(x * u->dens, top * u->dens, w * u->dens,
                view_h * u->dens);
    float yy = top - a->scroll;
    wg_section(u, x, yy, w, "PARÁMETROS");
    yy += 20;
    field_row(u, x, &yy, cw, "Límite", g_cfg.limit, 16, UI_ID + 10);
    field_row(u, x, &yy, cw, "Hilos", g_cfg.workers, 8, UI_ID + 11);
    field_row(u, x, &yy, cw, "Espera mín.", g_cfg.dmin, 8, UI_ID + 12);
    field_row(u, x, &yy, cw, "Espera máx.", g_cfg.dmax, 8, UI_ID + 13);
    field_row(u, x, &yy, cw, "Timeout", g_cfg.timeout, 8, UI_ID + 14);
    field_row(u, x, &yy, cw, "Presupuesto", g_cfg.maxs, 8, UI_ID + 17);
    if (wg_chip(u, ui_rect(x, yy, 150, 30), UI_ID + 15, "Ocultar nombres",
                g_cfg.opaque != 0))
        g_cfg.opaque = g_cfg.opaque ? 0 : 1;
    if (wg_chip(u, ui_rect(x + 158, yy, 130, 30), UI_ID + 16, "Sin consola",
                g_cfg.quiet != 0))
        g_cfg.quiet = g_cfg.quiet ? 0 : 1;
    yy += 44;

    wg_section(u, x, yy, w, "SITIOS MANUALES");
    yy += 20;
    for (int i = 0; i < g_cfg.nsites; i++) {
        if (yy + 32 > view_bottom) { yy += 38; continue; }
        ui_text(u, x, yy + 8, 10.5f, FONT_REGULAR, C_MUTED, "%d", i + 1);
        ui_text_field(u, ui_rect(x + 26, yy, w - 96, 30), g_cfg.sites[i], 256,
                      UI_ID + 100 + i);
        if (ui_button(u, ui_rect(x + w - 60, yy, 54, 30), UI_ID + 200 + i, "X",
                      BTN_SOFT)) {
            for (int k = i; k < g_cfg.nsites - 1; k++)
                memcpy(g_cfg.sites[k], g_cfg.sites[k + 1], 256);
            g_cfg.nsites--;
            memset(g_cfg.sites[g_cfg.nsites], 0, 256);
            i--;
        }
        yy += 38;
    }
    if (g_cfg.nsites < MAX_SITES && yy + 32 <= view_bottom &&
        ui_button(u, ui_rect(x, yy, 160, 32), UI_ID + 300, "+ Añadir sitio",
                  BTN_SOFT)) {
        memset(g_cfg.sites[g_cfg.nsites], 0, 256);
        g_cfg.nsites++;
    }
    yy += 44;

    wg_section(u, x, yy, w, "TAGS DE BÚSQUEDA");
    yy += 20;
    ui_text_w(u, x, yy, w, 9.3f, FONT_REGULAR, C_DIM, 0,
              "Se suman a las categorías aprendidas y se usan en Google, Bing, "
              "Openverse, Flickr y Commons.");
    yy += 24;
    for (int i = 0; i < g_cfg.ntags; i++) {
        if (yy + 32 > view_bottom) { yy += 38; continue; }
        ui_text(u, x, yy + 8, 10.5f, FONT_REGULAR, C_MUTED, "%d", i + 1);
        ui_text_field(u, ui_rect(x + 26, yy, w - 96, 30), g_cfg.tags[i], 64,
                      UI_ID + 500 + i);
        if (ui_button(u, ui_rect(x + w - 60, yy, 54, 30), UI_ID + 600 + i, "X",
                      BTN_SOFT)) {
            for (int k = i; k < g_cfg.ntags - 1; k++)
                memcpy(g_cfg.tags[k], g_cfg.tags[k + 1], 64);
            g_cfg.ntags--;
            memset(g_cfg.tags[g_cfg.ntags], 0, 64);
            i--;
        }
        yy += 38;
    }
    if (g_cfg.ntags < MAX_TAGS && yy + 32 <= view_bottom &&
        ui_button(u, ui_rect(x, yy, 160, 32), UI_ID + 700, "+ Añadir tag",
                  BTN_SOFT)) {
        memset(g_cfg.tags[g_cfg.ntags], 0, 64);
        g_cfg.ntags++;
    }
    yy += 44;
    ui_text_w(u, x, yy, w, 9.3f, FONT_REGULAR, C_DIM, 0,
              "Cada sitio puede ser una URL de imagen, una página o un "
              "dominio. El script los lee al ejecutar la búsqueda.");
    yy += 18;
    ui_flush();
    gfx_scissor_off();
    a->scroll_max = (yy + a->scroll - top) - view_h;
    if (a->scroll_max < 0) a->scroll_max = 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;

    /* Barra de desplazamiento: siempre visible si hay más contenido. */
    if (a->scroll_max > 0.5f) {
        float track_h = view_h;
        UiRect track = ui_rect(x + w - 10, top, 10, track_h);
        int sb_id = UI_ID + 900;
        if (ui_hit(u, track) && u->just_down) u->active = sb_id;
        if (u->active == sb_id && u->down) {
            float t = (u->my - track.y) / track.h;
            if (t < 0.0f) t = 0.0f;
            if (t > 1.0f) t = 1.0f;
            a->scroll = t * a->scroll_max;
        }
        ui_rrect(u, ui_rect(x + w - 6, top, 4, track_h), 2.0f, C_SURF3);
        float content_h = view_h + a->scroll_max;
        float thumb_h = track_h * (view_h / content_h);
        if (thumb_h < 28.0f) thumb_h = 28.0f;
        float thumb_y = top + (track_h - thumb_h) *
                                  (a->scroll / a->scroll_max);
        ui_rrect(u, ui_rect(x + w - 7, thumb_y, 6, thumb_h), 3.0f, C_ACCENT);
    }

    /* Pie fijo: tapa cualquier contenido que asome y deja las acciones fijas. */
    float fy = y + h - 48.0f;
    float cut = top + view_h;
    ui_rect_fill(u, ui_rect(x - 8, cut, w + 16, y + h - cut + 8), C_BG);
    ui_line(u, x - 8, cut, x + w + 8, cut, 1.0f, C_LINE);
    char state[360];
    if (a->refs_busy)
        snprintf(state, sizeof(state), "Búsqueda en curso… %s",
                 a->refs_status[0] ? a->refs_status : "consultando fuentes");
    else if (a->refs_status[0])
        snprintf(state, sizeof(state), "Última búsqueda: %s", a->refs_status);
    else
        snprintf(state, sizeof(state),
                 "Sin búsquedas recientes. Usa «Guardar y ejecutar».");
    ui_text_w(u, x, cut + 6, w - 20, 9.5f, FONT_REGULAR,
              a->refs_busy ? C_ACCENT : C_DIM, 0, state);
    ui_rect_fill(u, ui_rect(x - 8, fy - 10, w + 16, 58), C_BG);
    ui_line(u, x - 8, fy - 10, x + w + 8, fy - 10, 1.0f, C_LINE);
    bool compact = w < 760.0f;
    if (ui_button(u, ui_rect(x, fy, compact ? 110 : 130, 34), UI_ID + 400,
                  "Guardar", BTN_PRIMARY))
        cfg_save();
    if (ui_button(u, ui_rect(x + (compact ? 118 : 138), fy,
                             compact ? 170 : 180, 34),
                  UI_ID + 401,
                  a->refs_busy ? "Búsqueda en curso" : "Guardar y ejecutar",
                  BTN_SOFT)) {
        cfg_save();
        if (a->refs_busy || plat_refs_busy()) {
            app_toast(a, "Ya hay una búsqueda en curso");
        } else if (plat_run_refs_script()) {
            a->refs_poll_t = 0.0f;
            app_toast(a, "Búsqueda lanzada en segundo plano");
        } else {
            app_toast(a, "No se encontró Python");
        }
    }
    if (!compact) {
        if (ui_button(u, ui_rect(x + 326, fy, 96, 34), UI_ID + 403,
                      "Registro", BTN_GHOST))
            plat_open_refs_log();
        if (ui_button(u, ui_rect(x + 430, fy, 92, 34), UI_ID + 404,
                      "Fotos", BTN_GHOST))
            plat_open_refs_folder();
        if (ui_button(u, ui_rect(x + 528, fy, 104, 34), UI_ID + 405,
                      "Biblioteca", BTN_GHOST))
            app_go(a, SC_LIBRARY);
        if (ui_button(u, ui_rect(x + 646, fy, 222, 34), UI_ID + 406,
                      "Generar con Perchance IA", BTN_SOFT)) {
            app_go(a, SC_MODULES);
            scr_modules_set_tab(10);
        }
    }
    if (ui_button(u, ui_rect(x + w - 100, fy, 100, 34), UI_ID + 402, "Volver",
                  BTN_SOFT))
        app_back(a);
}
