/**
 * @file screens_home.c
 * @brief Inicio lineal: un solo botón prepara la base de referencias local.
 *
 * Flujo: todas las imágenes de docs/references/imagenes → TrazoIntake adaptativo
 * (IA local ONNX, sin Internet) → base REFERENCE_DB.json/SQLite → TrazoReview.
 * El worker corre en segundo plano; esta pantalla lee su estado y lo muestra.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "palette.h"
#include "screens.h"
#include "widgets.h"
#include "platform.h"

typedef struct {
    char state[32];
    int completed, total;
    char current[160];
    char message[240];
} DbStatus;

static bool read_status(DbStatus *s) {
    memset(s, 0, sizeof(*s));
    snprintf(s->state, sizeof(s->state), "none");
    const char *paths[] = {
        "docs\\references\\reference_database\\DB_BUILD_STATUS.txt",
        "..\\docs\\references\\reference_database\\DB_BUILD_STATUS.txt",
        "dist\\..\\docs\\references\\reference_database\\DB_BUILD_STATUS.txt",
        "app\\src\\main\\assets\\reference_database\\DB_BUILD_STATUS.txt",
        NULL
    };
    FILE *f = NULL;
    for (int i = 0; paths[i] && !f; ++i) f = fopen(paths[i], "rb");
    if (!f) { snprintf(s->message, sizeof(s->message), "Base de referencias pendiente"); return false; }
    char line[512];
    while (fgets(line, sizeof(line), f)) {
        char *nl = strpbrk(line, "\r\n"); if (nl) *nl = 0;
        if (!strncmp(line, "state=", 6)) snprintf(s->state, sizeof(s->state), "%s", line + 6);
        else if (!strncmp(line, "completed=", 10)) s->completed = atoi(line + 10);
        else if (!strncmp(line, "total=", 6)) s->total = atoi(line + 6);
        else if (!strncmp(line, "current=", 8)) snprintf(s->current, sizeof(s->current), "%s", line + 8);
        else if (!strncmp(line, "message=", 8)) snprintf(s->message, sizeof(s->message), "%s", line + 8);
    }
    fclose(f);
    return true;
}

void scr_home(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w, h = a->content.h;
    DbStatus st; bool has_status = read_status(&st);
    bool running = !strcmp(st.state, "running");
    bool completed = !strcmp(st.state, "completed") || !strcmp(st.state, "completed_with_errors");

    ui_text(u, x, y + 2, 30.0f, FONT_SEMIBOLD, C_TEXT, "Trazo");
    ui_text(u, x, y + 38, 12.0f, FONT_REGULAR, C_MUTED,
            "Un solo paso: imágenes de referencia locales, medición y base de datos.");

    float top = y + 78.0f;
    float card_h = 165.0f;
    UiRect card = ui_rect(x, top, w, card_h);
    ui_rrect(u, card, 14.0f, C_SURF);
    ui_rrect_outline(u, card, 14.0f, 1.0f, C_LINE);

    if (running) {
        ui_text(u, card.x + 20, card.y + 16, 19.0f, FONT_SEMIBOLD, C_ACCENT,
                "Preparando la base de referencias...");
        char pct[128];
        if (st.total > 0) {
            float frac = (float)st.completed / (float)st.total;
            UiRect bar = ui_rect(card.x + 20, card.y + 55.0f, card.w - 40, 12.0f);
            ui_rrect(u, bar, 6.0f, 0x223247FFu);
            if (frac > 0.0f) ui_rrect(u, ui_rect(bar.x, bar.y, bar.w * frac, bar.h), 6.0f, C_ACCENT);
            snprintf(pct, sizeof(pct), "%d / %d referencias procesadas", st.completed, st.total);
            ui_text(u, bar.x, bar.y + 22.0f, 11.5f, FONT_SEMIBOLD, C_TEXT, "%s", pct);
            if (st.current[0]) {
                snprintf(pct, sizeof(pct), "Ahora: %s", st.current);
                ui_text_w(u, bar.x, bar.y + 43.0f, bar.w, 10.5f, FONT_REGULAR, C_MUTED, 0, pct);
            }
        }
        ui_text_w(u, card.x + 20, card.y + 119.0f, card.w - 40, 10.5f, FONT_REGULAR, C_DIM, 0,
                  "IA local en tu PC, sin Internet. Puedes dejar esta ventana abierta; la base y TrazoReview se actualizarán al terminar.");
    } else if (completed) {
        ui_text(u, card.x + 20, card.y + 16, 19.0f, FONT_SEMIBOLD, C_GOOD,
                "Base de referencias lista");
        char info[300];
        snprintf(info, sizeof(info), "%d / %d imágenes admitidas y medidas localmente · wireframes y medidas estándar incluidas%s",
                 st.completed, st.total, !strcmp(st.state, "completed_with_errors") ? " (con incidencias)" : "");
        ui_text_w(u, card.x + 20, card.y + 52.0f, card.w - 40, 12.0f, FONT_SEMIBOLD, C_TEXT, 0, info);
        ui_text_w(u, card.x + 20, card.y + 82.0f, card.w - 40, 11.0f, FONT_REGULAR, C_MUTED, 0,
                  "Datos guardados en docs/references/reference_database/REFERENCE_DB.json y REFERENCE_DB.sqlite. TrazoReview fue regenerado con las admisiones.");
        ui_text_w(u, card.x + 20, card.y + 116.0f, card.w - 40, 10.5f, FONT_REGULAR, C_DIM, 0,
                  "Pulsa de nuevo para actualizar la base con imágenes nuevas o cambiadas. No se duplican referencias.");
    } else if (has_status && !strcmp(st.state, "error")) {
        ui_text(u, card.x + 20, card.y + 16, 19.0f, FONT_SEMIBOLD, C_BAD,
                "La base de referencias no se pudo completar");
        ui_text_w(u, card.x + 20, card.y + 52.0f, card.w - 40, 11.5f, FONT_REGULAR, C_TEXT, 0,
                  st.message[0] ? st.message : "Error desconocido.");
        ui_text_w(u, card.x + 20, card.y + 86.0f, card.w - 40, 10.5f, FONT_REGULAR, C_MUTED, 0,
                  "Revisa docs/references/reference_database/DB_BUILD_STATUS.json. Puedes pulsar de nuevo para reintentar.");
    } else {
        ui_text(u, card.x + 20, card.y + 16, 19.0f, FONT_SEMIBOLD, C_TEXT,
                "Base de referencias pendiente");
        ui_text_w(u, card.x + 20, card.y + 52.0f, card.w - 40, 12.0f, FONT_REGULAR, C_TEXT, 0,
                  "La app procesará todas las imágenes de docs/references/imagenes en tu PC: IA local ONNX, calibración adaptativa y sin Internet.");
        ui_text_w(u, card.x + 20, card.y + 88.0f, card.w - 40, 10.5f, FONT_REGULAR, C_MUTED, 0,
                  "Resultado: máscaras, medidas por panel, perfil de calibración, REFERENCE_DB.json/SQLite y TrazoReview local.");
    }

    float by = top + card_h + 26.0f;
    if (!running) {
        const char *label = completed ? "Actualizar base de referencias" : "Preparar base de referencias";
        UiRect br = ui_rect(x, by, w < 560.0f ? w : 420.0f, 46.0f);
        if (ui_button(u, br, UI_ID + 5201, label, BTN_PRIMARY)) {
            if (plat_prepare_reference_db()) app_toast(a, "Base de referencias iniciada en segundo plano");
            else app_toast(a, "No se pudo iniciar la preparación de la base de referencias");
        }
    }

    float ny = by + 72.0f;
    if (ny < y + h - 40.0f) {
        ui_text_w(u, x, ny, w, 11.0f, FONT_SEMIBOLD, C_WARN, 0,
                  "Desarrollo aproximado: la cobertura útil cuenta las inferencias y la confianza se muestra separada. El personaje 3D aún no tiene aprobación final; la base de referencias ayuda a mejorar la certeza.");
        ui_text_w(u, x, ny + 28.0f, w, 10.5f, FONT_REGULAR, C_DIM, 0,
                  "No hay que elegir herramientas: este botón recorre las referencias, las mide y actualiza la base de datos y la revisión local.");
    }
}
