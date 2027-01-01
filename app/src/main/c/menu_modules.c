/**
 * @file menu_modules.c
 * @brief Barra de menús jerárquicos y espacios de trabajo para Módulos T3.
 *
 * La barra global del resto de pantallas sigue en menu.c. Aquí se implementa
 * un menú contextual de editor con submenús anidados, ratón y teclado.
 */
#include "menu.h"

#include <stdio.h>
#include <string.h>

#include "brand.h"
#include "palette.h"
#include "platform.h"
#include "photo.h"
#include "screens.h"

typedef enum {
    A_NONE = 0,
    A_SAVE_RENDER, A_APPLY_PROPOSAL, A_RESET_BASE,
    A_EXPORT_RESULT, A_OPEN_MANIFEST, A_OPEN_EXPORT_FOLDER,
    A_OPEN_RENDER, A_OPEN_STATE_JSON, A_QUIT,
    A_WS_RESULT, A_WS_BODY, A_WS_REFS, A_WS_MEASURE, A_WS_DIAG,
    A_PAGE_BASICOS, A_PAGE_PIERNAS, A_PAGE_TRONCO, A_PAGE_CABEZA, A_PAGE_BUSTO_GLUTEOS,
    A_TAB_RESUMEN, A_TAB_REFS, A_TAB_MALLAS, A_TAB_TEST3D, A_TAB_PERCHANCE,
    A_TAB_T3RGB, A_TAB_LAB, A_TAB_POSE, A_PERCHANCE_IA,
    A_JIGGLE_FRONT, A_JIGGLE_BACK, A_JIGGLE_EXPORT, A_JIGGLE_OPEN_EXPORT,
    A_MEDIDAS_TRADUCIR, A_MEDIDAS_ABRIR, A_MEDIDAS_APLICAR, A_MEDIDAS_VER_APLICACION,
    A_HELP_STATE, A_HELP_GUIDE, A_HELP_ABOUT
} ModAction;

typedef struct ModMenu ModMenu;
typedef struct {
    const char *label;
    int action;
    const ModMenu *sub;
} ModItem;

struct ModMenu {
    const char *title;
    const ModItem *items;
    int count;
};

#define ITEM_COUNT(a) ((int)(sizeof(a) / sizeof((a)[0])))
#define MOD_SEP { NULL, A_NONE, NULL }
#define MOD_ITEM(label, act) { label, act, NULL }
#define MOD_SUB(label, submenu) { label, A_NONE, submenu }

static const ModItem EXPORT_ITEMS[] = {
    MOD_ITEM("Exportar GLB + PNG", A_EXPORT_RESULT),
    MOD_ITEM("Abrir manifiesto de exportación", A_OPEN_MANIFEST),
    MOD_ITEM("Abrir carpeta exportada", A_OPEN_EXPORT_FOLDER),
};
static const ModMenu EXPORT_MENU = {"Exportar", EXPORT_ITEMS, ITEM_COUNT(EXPORT_ITEMS)};

static const ModItem JIGGLE_ITEMS[] = {
    MOD_ITEM("Ver muestra frontal (GIF)", A_JIGGLE_FRONT),
    MOD_ITEM("Ver muestra trasera (GIF)", A_JIGGLE_BACK),
    MOD_SEP,
    MOD_ITEM("Exportar GLB animado", A_JIGGLE_EXPORT),
    MOD_ITEM("Abrir carpeta exportada de jiggle", A_JIGGLE_OPEN_EXPORT),
};
static const ModMenu JIGGLE_MENU = {"Jiggle ligero", JIGGLE_ITEMS, ITEM_COUNT(JIGGLE_ITEMS)};

static const ModItem MEDIDAS_ITEMS[] = {
    MOD_ITEM("Elegir foto y medir · proponer cambios...", A_MEDIDAS_TRADUCIR),
    MOD_ITEM("Aplicar plan de medidas al modelo", A_MEDIDAS_APLICAR),
    MOD_ITEM("Ver última medición y propuesta", A_MEDIDAS_ABRIR),
};
static const ModMenu MEDIDAS_MENU = {"Medidas tomadas a modelo", MEDIDAS_ITEMS, ITEM_COUNT(MEDIDAS_ITEMS)};

static const ModItem PROP_ITEMS[] = {
    MOD_ITEM("Básicos (14)", A_PAGE_BASICOS),
    MOD_ITEM("Piernas y glúteos", A_PAGE_PIERNAS),
    MOD_ITEM("Tronco y busto", A_PAGE_TRONCO),
    MOD_ITEM("Brazos y cabeza", A_PAGE_CABEZA),
    MOD_ITEM("Busto y glúteos · escala + forma", A_PAGE_BUSTO_GLUTEOS),
};
static const ModMenu PROP_MENU = {"Proporciones", PROP_ITEMS, ITEM_COUNT(PROP_ITEMS)};

static const ModItem WORKSPACE_ITEMS[] = {
    MOD_ITEM("Resultado", A_WS_RESULT),
    MOD_ITEM("Cuerpo", A_WS_BODY),
    MOD_ITEM("Referencias", A_WS_REFS),
    MOD_ITEM("Medición", A_WS_MEASURE),
    MOD_ITEM("Diagnóstico", A_WS_DIAG),
};
static const ModMenu WORKSPACE_MENU = {"Espacios de trabajo", WORKSPACE_ITEMS, ITEM_COUNT(WORKSPACE_ITEMS)};

static const ModItem EVIDENCE_ITEMS[] = {
    MOD_ITEM("Resumen general", A_TAB_RESUMEN),
    MOD_ITEM("Mallas y anotaciones", A_TAB_MALLAS),
    MOD_ITEM("Prueba 3D", A_TAB_TEST3D),
};
static const ModMenu EVIDENCE_MENU = {"Medición y mallas", EVIDENCE_ITEMS, ITEM_COUNT(EVIDENCE_ITEMS)};

static const ModItem DIAG_ITEMS[] = {
    MOD_ITEM("T3-RGB", A_TAB_T3RGB),
    MOD_ITEM("Laboratorio", A_TAB_LAB),
    MOD_ITEM("Pose 07", A_TAB_POSE),
};
static const ModMenu DIAG_MENU = {"Diagnóstico", DIAG_ITEMS, ITEM_COUNT(DIAG_ITEMS)};

static const ModItem FILE_ITEMS_M[] = {
    MOD_ITEM("Guardar cambio y renderizar", A_SAVE_RENDER),
    MOD_SUB("Exportar", &EXPORT_MENU),
    MOD_SEP,
    MOD_ITEM("Abrir estado editable JSON", A_OPEN_STATE_JSON),
    MOD_SUB("Jiggle ligero · ver / exportar", &JIGGLE_MENU),
    MOD_ITEM("Salir", A_QUIT),
};
static const ModItem EDIT_ITEMS_M[] = {
    MOD_ITEM("Aplicar propuesta de imagen", A_APPLY_PROPOSAL),
    MOD_ITEM("Restablecer proporciones a base T3", A_RESET_BASE),
    MOD_SEP,
    MOD_ITEM("Guardar cambio y renderizar", A_SAVE_RENDER),
};
static const ModItem BODY_ITEMS_M[] = {
    MOD_SUB("Proporciones", &PROP_MENU),
    MOD_SUB("Medidas tomadas · traducir / aplicar", &MEDIDAS_MENU),
    MOD_SEP,
    MOD_ITEM("Aplicar propuesta de imagen", A_APPLY_PROPOSAL),
    MOD_ITEM("Restablecer base T3", A_RESET_BASE),
};
static const ModItem RESULT_ITEMS_M[] = {
    MOD_ITEM("Ver Resultado", A_WS_RESULT),
    MOD_ITEM("Ver render PNG", A_OPEN_RENDER),
    MOD_SEP,
    MOD_ITEM("Guardar y renderizar", A_SAVE_RENDER),
    MOD_SUB("Exportar", &EXPORT_MENU),
    MOD_SEP,
    MOD_ITEM("Abrir estado editable JSON", A_OPEN_STATE_JSON),
    MOD_SUB("Medidas tomadas · traducir / aplicar", &MEDIDAS_MENU),
    MOD_SUB("Jiggle ligero · ver / exportar", &JIGGLE_MENU),
};
static const ModItem MODULES_ITEMS_M[] = {
    MOD_ITEM("Resumen general", A_TAB_RESUMEN),
    MOD_ITEM("Referencias", A_TAB_REFS),
    MOD_SUB("Medición y mallas", &EVIDENCE_MENU),
    MOD_ITEM("Buscar fotos reales (multi-fuente y sitios)", A_TAB_PERCHANCE),
    MOD_ITEM("Generar fotos IA · Perchance (cuarentena)", A_PERCHANCE_IA),
    MOD_SEP,
    MOD_SUB("Diagnóstico", &DIAG_MENU),
};
static const ModItem VIEW_ITEMS_M[] = {
    MOD_SUB("Espacios de trabajo", &WORKSPACE_MENU),
    MOD_SEP,
    MOD_ITEM("Ver render PNG", A_OPEN_RENDER),
    MOD_ITEM("Abrir carpeta exportada", A_OPEN_EXPORT_FOLDER),
    MOD_SUB("Jiggle ligero · ver / exportar", &JIGGLE_MENU),
};
static const ModItem HELP_ITEMS_M[] = {
    MOD_ITEM("Estado actual del proyecto", A_HELP_STATE),
    MOD_ITEM("Guía del resultado", A_HELP_GUIDE),
    MOD_SEP,
    MOD_ITEM("Acerca de", A_HELP_ABOUT),
};

static const ModMenu MODULE_MENUS[] = {
    {"Archivo", FILE_ITEMS_M, ITEM_COUNT(FILE_ITEMS_M)},
    {"Editar", EDIT_ITEMS_M, ITEM_COUNT(EDIT_ITEMS_M)},
    {"Cuerpo", BODY_ITEMS_M, ITEM_COUNT(BODY_ITEMS_M)},
    {"Resultado", RESULT_ITEMS_M, ITEM_COUNT(RESULT_ITEMS_M)},
    {"Módulos", MODULES_ITEMS_M, ITEM_COUNT(MODULES_ITEMS_M)},
    {"Ver", VIEW_ITEMS_M, ITEM_COUNT(VIEW_ITEMS_M)},
    {"Ayuda", HELP_ITEMS_M, ITEM_COUNT(HELP_ITEMS_M)},
};
#define MODULE_MENU_COUNT ITEM_COUNT(MODULE_MENUS)

static const float ITEM_H = 27.0f;
static const float SEP_H = 9.0f;
static const float PAD_Y = 6.0f;
static int g_sub_open = -1;
static int g_sub_hover = -1;
static int g_sub_press = A_NONE;

static const char *WS_LABELS[] = {"Resultado", "Cuerpo", "Referencias", "Medición", "Diagnóstico"};
static const int WS_ACTIONS[] = {A_WS_RESULT, A_WS_BODY, A_WS_REFS, A_WS_MEASURE, A_WS_DIAG};
#define WS_COUNT ITEM_COUNT(WS_LABELS)

/* --- Acciones ------------------------------------------------------------- */

static void open_project_toast(App *a, const char *rel, const char *okmsg) {
    if (plat_open_project_doc(rel)) { if (okmsg) app_toast(a, okmsg); }
    else app_toast(a, "No se encontró el archivo; revisa el resultado generado.");
}

static void execute_mod_action(App *a, int act) {
    switch (act) {
        case A_SAVE_RENDER: {
            int r = scr_modules_tamano_guardar_aplicar();
            if (r == 1) app_toast(a, "Cambios guardados; renderizando en segundo plano.");
            else if (r == 0) app_toast(a, "No se pudo guardar el estado editable.");
            else app_toast(a, "Guardado; no se pudo lanzar el render.");
            break;
        }
        case A_APPLY_PROPOSAL:
            if (plat_start_tool("trazo\\tools\\trazo_aplicar_propuesta_resultado.py"))
                app_toast(a, "Aplicando la propuesta de imagen; el render se actualizará al terminar.");
            else app_toast(a, "No se pudo lanzar el aplicador de la propuesta.");
            break;
        case A_RESET_BASE:
            scr_modules_tamano_reset_base();
            scr_modules_tamano_set_page(0);
            app_go(a, SC_MODULES);
            scr_modules_set_tab(7);
            app_toast(a, "Proporciones restablecidas a la base T3; pulsa Guardar cambio para aplicar.");
            break;
        case A_EXPORT_RESULT:
            if (plat_run_tool("trazo\\tools\\trazo_exportar_resultado.py"))
                app_toast(a, "Resultado exportado a exports/resultado_t3: GLB, PNG y manifiesto.");
            else app_toast(a, "No se pudo exportar; guarda y espera a que termine el render actual.");
            break;
        case A_OPEN_MANIFEST:
            open_project_toast(a, "exports\\resultado_t3\\EXPORT_RESULTADO_T3.json", NULL);
            break;
        case A_OPEN_EXPORT_FOLDER:
            open_project_toast(a, "exports\\resultado_t3", NULL);
            break;
        case A_OPEN_RENDER:
            open_project_toast(a, "docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png", NULL);
            break;
        case A_OPEN_STATE_JSON:
            open_project_toast(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\editor_tamano\\EDITOR_TAMANO_STATE.json", NULL);
            break;
        case A_QUIT: app_quit(a); break;
        case A_WS_RESULT: app_go(a, SC_MODULES); scr_modules_set_tab(3); break;
        case A_WS_BODY: app_go(a, SC_MODULES); scr_modules_set_tab(7); break;
        case A_WS_REFS: app_go(a, SC_MODULES); scr_modules_set_tab(1); break;
        case A_WS_MEASURE: app_go(a, SC_MODULES); scr_modules_set_tab(2); break;
        case A_WS_DIAG: app_go(a, SC_MODULES); scr_modules_set_tab(6); break;
        case A_PAGE_BASICOS: app_go(a, SC_MODULES); scr_modules_set_tab(7); scr_modules_tamano_set_page(0); break;
        case A_PAGE_PIERNAS: app_go(a, SC_MODULES); scr_modules_set_tab(7); scr_modules_tamano_set_page(1); break;
        case A_PAGE_TRONCO: app_go(a, SC_MODULES); scr_modules_set_tab(7); scr_modules_tamano_set_page(2); break;
        case A_PAGE_CABEZA: app_go(a, SC_MODULES); scr_modules_set_tab(7); scr_modules_tamano_set_page(3); break;
        case A_PAGE_BUSTO_GLUTEOS: app_go(a, SC_MODULES); scr_modules_set_tab(7); scr_modules_tamano_set_page(4); break;
        case A_TAB_RESUMEN: app_go(a, SC_MODULES); scr_modules_set_tab(0); break;
        case A_TAB_REFS: app_go(a, SC_MODULES); scr_modules_set_tab(1); break;
        case A_TAB_MALLAS: app_go(a, SC_MODULES); scr_modules_set_tab(2); break;
        case A_TAB_TEST3D: app_go(a, SC_MODULES); scr_modules_set_tab(4); break;
        case A_TAB_PERCHANCE: app_go(a, SC_SEARCH); break;
        case A_TAB_T3RGB: app_go(a, SC_MODULES); scr_modules_set_tab(6); break;
        case A_TAB_LAB: app_go(a, SC_MODULES); scr_modules_set_tab(8); break;
        case A_TAB_POSE: app_go(a, SC_MODULES); scr_modules_set_tab(9); break;
        case A_PERCHANCE_IA: app_go(a, SC_MODULES); scr_modules_set_tab(10); break;
        case A_JIGGLE_FRONT: open_project_toast(a, "docs\\media\\ui\\20261225_jiggle_ligero_frente.gif", NULL); break;
        case A_JIGGLE_BACK: open_project_toast(a, "docs\\media\\ui\\20261225_jiggle_ligero_espalda.gif", NULL); break;
        case A_JIGGLE_EXPORT:
            if (plat_run_tool("trazo\\tools\\trazo_exportar_jiggle.py")) {
                scr_modules_refresh_status();
                app_toast(a, "Jiggle exportado a exports/jiggle_ligero: GLB animado y GIF. Muestra experimental.");
            } else app_toast(a, "No se exportó el jiggle: aplica primero los sliders y espera a que termine la regeneración.");
            break;
        case A_JIGGLE_OPEN_EXPORT: open_project_toast(a, "exports\\jiggle_ligero", NULL); break;
        case A_MEDIDAS_TRADUCIR: menu_modules_medir_foto(a); break;
        case A_MEDIDAS_ABRIR:
            open_project_toast(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\medidas_R1\\TRADUCCION_MEDIDAS.md", NULL);
            break;
        case A_MEDIDAS_APLICAR: menu_modules_aplicar_medidas(a); break;
        case A_MEDIDAS_VER_APLICACION:
            open_project_toast(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\medidas_R1\\ULTIMA_APLICACION_MEDIDAS.json", NULL);
            break;
        case A_HELP_STATE: open_project_toast(a, "docs\\ESTADO_ACTUAL.md", NULL); break;
        case A_HELP_GUIDE: open_project_toast(a, "docs\\pasadas\\2026-12-24_t3rgb_resultado_visible_app.md", NULL); break;
        case A_HELP_ABOUT: app_go(a, SC_ABOUT); break;
        default: break;
    }
}

void menu_modules_medir_foto(App *a) {
    char inpath[1024];
    if (!plat_pick_image(inpath, sizeof(inpath))) {
        app_toast(a, "Selección de foto cancelada.");
        return;
    }
    if (!photo_load(&a->ref, inpath)) {
        app_toast(a, "No se pudo cargar la foto seleccionada.");
        return;
    }
    photo_auto_joints(&a->ref);
    photo_analyze(&a->ref);
    app_go(a, SC_PHOTO);
    app_toast(a, "Ajusta el esqueleto de 15 puntos y pulsa «Medir esta foto y aplicar a T3» (manual, sin IA, cualquier pose).");
}

void menu_modules_aplicar_medidas(App *a) {
    if (scr_modules_tamano_hay_cambios_locales()) {
        app_toast(a, "Hay sliders editados sin guardar. Guarda o restablece antes de aplicar la propuesta.");
        return;
    }
    if (plat_start_tool("trazo\\tools\\trazo_medidas_a_modelo.py aplicar"))
        app_toast(a, "Aplicando la propuesta en segundo plano; luego se actualizarán el modelo, el render y el jiggle.");
    else app_toast(a, "No se pudo iniciar la aplicación de la propuesta.");
}

/* --- Geometría ------------------------------------------------------------ */

static float title_w(App *a, int i) {
    float fs = a->wdp < 760.0f ? 10.5f : 12.5f;
    return ui_measure(&a->ui, fs, FONT_SEMIBOLD, MODULE_MENUS[i].title) + (a->wdp < 760.0f ? 12.0f : 20.0f);
}

static UiRect title_rect(App *a, int i) {
    float x = a->wdp < 760.0f ? 68.0f : 86.0f;
    for (int k = 0; k < i; ++k) x += title_w(a, k) + 2.0f;
    return ui_rect(x, 0, title_w(a, i), MENU_BAR_H);
}

static int title_at(App *a, float mx, float my) {
    if (my < 0 || my >= MENU_BAR_H) return -1;
    for (int i = 0; i < MODULE_MENU_COUNT; ++i) {
        UiRect r = title_rect(a, i);
        if (mx >= r.x && mx < r.x + r.w) return i;
    }
    return -1;
}

static float item_h(const ModItem *it) { return it->label ? ITEM_H : SEP_H; }

static float panel_width(Ui *u, const ModMenu *m) {
    float w = 236.0f;
    for (int i = 0; i < m->count; ++i) {
        if (!m->items[i].label) continue;
        float need = ui_measure(u, 12.5f, FONT_REGULAR, m->items[i].label) + (m->items[i].sub ? 82.0f : 54.0f);
        if (need > w) w = need;
    }
    return w > 360.0f ? 360.0f : w;
}

static float panel_h(const ModMenu *m) {
    float h = PAD_Y * 2.0f;
    for (int i = 0; i < m->count; ++i) h += item_h(&m->items[i]);
    return h;
}

static UiRect root_panel_rect(App *a) {
    const ModMenu *m = &MODULE_MENUS[a->menu_open];
    UiRect t = title_rect(a, a->menu_open);
    float w = panel_width(&a->ui, m), h = panel_h(m), x = t.x;
    if (x + w > a->wdp - 8.0f) x = a->wdp - 8.0f - w;
    if (x < 8.0f) x = 8.0f;
    return ui_rect(x, MENU_BAR_H + 1.0f, w, h);
}

static UiRect sub_panel_rect(App *a, int parent_idx) {
    const ModMenu *parent = &MODULE_MENUS[a->menu_open];
    if (parent_idx < 0 || parent_idx >= parent->count || !parent->items[parent_idx].sub) return ui_rect(0, 0, 0, 0);
    const ModMenu *m = parent->items[parent_idx].sub;
    UiRect d = root_panel_rect(a);
    float y = d.y + PAD_Y;
    for (int i = 0; i < parent_idx; ++i) y += item_h(&parent->items[i]);
    float w = panel_width(&a->ui, m), h = panel_h(m);
    float x = d.x + d.w - 4.0f;
    if (x + w > a->wdp - 8.0f) x = d.x - w + 4.0f;
    if (x < 8.0f) x = 8.0f;
    if (y + h > a->hdp - 28.0f) y = a->hdp - 28.0f - h;
    if (y < MENU_BAR_H + 1.0f) y = MENU_BAR_H + 1.0f;
    return ui_rect(x, y, w, h);
}

static int root_item_at(App *a, float mx, float my) {
    if (a->menu_open < 0 || a->menu_open >= MODULE_MENU_COUNT) return -1;
    UiRect d = root_panel_rect(a);
    if (mx < d.x || mx >= d.x + d.w || my < d.y || my >= d.y + d.h) return -1;
    const ModMenu *m = &MODULE_MENUS[a->menu_open];
    float y = d.y + PAD_Y;
    for (int i = 0; i < m->count; ++i) {
        float h = item_h(&m->items[i]);
        if (my >= y && my < y + h) return m->items[i].label ? i : -1;
        y += h;
    }
    return -1;
}

static int sub_item_at(App *a, float mx, float my) {
    if (a->menu_open < 0 || g_sub_open < 0) return -1;
    const ModMenu *parent = &MODULE_MENUS[a->menu_open];
    if (g_sub_open >= parent->count || !parent->items[g_sub_open].sub) return -1;
    UiRect d = sub_panel_rect(a, g_sub_open);
    if (mx < d.x || mx >= d.x + d.w || my < d.y || my >= d.y + d.h) return -1;
    const ModMenu *m = parent->items[g_sub_open].sub;
    float y = d.y + PAD_Y;
    for (int i = 0; i < m->count; ++i) {
        float h = item_h(&m->items[i]);
        if (my >= y && my < y + h) return m->items[i].label ? i : -1;
        y += h;
    }
    return -1;
}

static bool in_rect(UiRect r, float mx, float my) {
    return mx >= r.x && mx < r.x + r.w && my >= r.y && my < r.y + r.h;
}

static void close_all(App *a) {
    a->menu_open = -1;
    a->menu_hover = -1;
    a->menu_press = 0;
    g_sub_open = -1;
    g_sub_hover = -1;
    g_sub_press = A_NONE;
}

static void open_top(App *a, int t) {
    a->menu_open = t;
    a->menu_hover = -1;
    a->menu_press = 0;
    a->menu_keyboard = false;
    g_sub_open = -1;
    g_sub_hover = -1;
    g_sub_press = A_NONE;
    a->ui.focus = 0;
}

static void open_sub(App *a, int parent_idx) {
    const ModMenu *m = &MODULE_MENUS[a->menu_open];
    if (parent_idx >= 0 && parent_idx < m->count && m->items[parent_idx].sub) {
        g_sub_open = parent_idx;
        g_sub_hover = -1;
        g_sub_press = A_NONE;
    } else {
        g_sub_open = -1;
        g_sub_hover = -1;
        g_sub_press = A_NONE;
    }
}

/* --- Entrada -------------------------------------------------------------- */

static void handle_input(App *a) {
    Ui *u = &a->ui;
    if (!a->splash_done) return;
    float mx = u->mx, my = u->my;

    if (u->just_down) {
        int t = title_at(a, mx, my);
        if (t >= 0) {
            if (a->menu_open == t) close_all(a);
            else open_top(a, t);
            u->just_down = false;
            u->just_up = false;
            return;
        }
        if (a->menu_open >= 0) {
            int si = sub_item_at(a, mx, my);
            if (si >= 0) {
                const ModItem *it = &MODULE_MENUS[a->menu_open].items[g_sub_open].sub->items[si];
                if (it->action) g_sub_press = it->action;
                g_sub_hover = si;
                u->just_down = false;
                u->just_up = false;
                return;
            }
            int it = root_item_at(a, mx, my);
            if (it >= 0) {
                const ModItem *mi = &MODULE_MENUS[a->menu_open].items[it];
                if (mi->sub) { open_sub(a, it); a->menu_hover = it; }
                else if (mi->action) a->menu_press = mi->action;
                u->just_down = false;
                u->just_up = false;
                return;
            }
            UiRect rd = root_panel_rect(a);
            UiRect sd = g_sub_open >= 0 ? sub_panel_rect(a, g_sub_open) : ui_rect(0, 0, 0, 0);
            if (!in_rect(rd, mx, my) && !in_rect(sd, mx, my)) {
                close_all(a);
                u->just_down = false;
                u->just_up = false;
                return;
            }
        }
    }

    if (u->just_up && a->menu_open >= 0) {
        if (a->menu_press) {
            int it = root_item_at(a, mx, my);
            int act = it >= 0 && !MODULE_MENUS[a->menu_open].items[it].sub ? MODULE_MENUS[a->menu_open].items[it].action : A_NONE;
            int pressed = a->menu_press;
            if (act == pressed) { close_all(a); u->just_up = false; execute_mod_action(a, act); return; }
            close_all(a); u->just_up = false; return;
        }
        if (g_sub_press) {
            int si = sub_item_at(a, mx, my);
            int act = si >= 0 && g_sub_open >= 0 ? MODULE_MENUS[a->menu_open].items[g_sub_open].sub->items[si].action : A_NONE;
            int pressed = g_sub_press;
            if (act == pressed) { close_all(a); u->just_up = false; execute_mod_action(a, act); return; }
            g_sub_press = A_NONE; u->just_up = false; return;
        }
    }

    if (a->menu_open >= 0) {
        if (my < MENU_BAR_H) {
            int t = title_at(a, mx, my);
            if (t >= 0 && t != a->menu_open) open_top(a, t);
        } else {
            int si = sub_item_at(a, mx, my);
            if (si >= 0) { g_sub_hover = si; a->menu_hover = g_sub_open; }
            else {
                int it = root_item_at(a, mx, my);
                if (it >= 0) {
                    a->menu_hover = it;
                    const ModItem *mi = &MODULE_MENUS[a->menu_open].items[it];
                    if (mi->sub) { if (g_sub_open != it) open_sub(a, it); }
                    else { g_sub_open = -1; g_sub_hover = -1; g_sub_press = A_NONE; }
                } else { a->menu_hover = -1; g_sub_hover = -1; }
            }
        }
        if (my < MENU_BAR_H + 1.0f || in_rect(root_panel_rect(a), mx, my) ||
            (g_sub_open >= 0 && in_rect(sub_panel_rect(a, g_sub_open), mx, my))) {
            u->just_down = false;
            u->just_up = false;
        }
    }
}

static int next_item(const ModMenu *m, int h, int d) {
    for (int k = 0; k < m->count; ++k) {
        h = (h + d + m->count) % m->count;
        if (m->items[h].label) return h;
    }
    return -1;
}

bool menu_modules_key(App *a, int key) {
    if (!a) return false;
    if (key == 18 || key == 112) {
        if (a->menu_open >= 0) close_all(a);
        else { open_top(a, 0); a->menu_keyboard = true; }
        return true;
    }
    if (a->menu_open < 0) return false;
    if (key == 27) {
        if (g_sub_open >= 0) { g_sub_open = -1; g_sub_hover = -1; g_sub_press = A_NONE; }
        else close_all(a);
        return true;
    }
    if (key == 37 || key == 39) {
        if (key == 37 && g_sub_open >= 0) { g_sub_open = -1; g_sub_hover = -1; return true; }
        if (key == 39 && g_sub_open < 0 && a->menu_hover >= 0 && MODULE_MENUS[a->menu_open].items[a->menu_hover].sub) {
            open_sub(a, a->menu_hover);
            g_sub_hover = next_item(MODULE_MENUS[a->menu_open].items[a->menu_hover].sub, -1, 1);
            a->menu_keyboard = true;
            return true;
        }
        open_top(a, (a->menu_open + (key == 39 ? 1 : -1) + MODULE_MENU_COUNT) % MODULE_MENU_COUNT);
        a->menu_keyboard = true;
        return true;
    }
    if (key == 38 || key == 40) {
        int d = key == 40 ? 1 : -1;
        if (g_sub_open >= 0) {
            const ModMenu *sm = MODULE_MENUS[a->menu_open].items[g_sub_open].sub;
            g_sub_hover = next_item(sm, g_sub_hover, d);
        } else {
            a->menu_hover = next_item(&MODULE_MENUS[a->menu_open], a->menu_hover, d);
        }
        a->menu_keyboard = true;
        return true;
    }
    if (key == 13 || key == 32) {
        if (g_sub_open >= 0 && g_sub_hover >= 0) {
            int act = MODULE_MENUS[a->menu_open].items[g_sub_open].sub->items[g_sub_hover].action;
            close_all(a);
            if (act) execute_mod_action(a, act);
        } else if (a->menu_hover >= 0) {
            const ModItem *it = &MODULE_MENUS[a->menu_open].items[a->menu_hover];
            if (it->sub) {
                open_sub(a, a->menu_hover);
                g_sub_hover = next_item(it->sub, -1, 1);
            } else if (it->action) {
                int act = it->action;
                close_all(a);
                execute_mod_action(a, act);
            }
        }
        return true;
    }
    return key >= 1 && key <= 9;
}

/* --- Dibujo --------------------------------------------------------------- */

static int workspace_active(void) {
    int t = scr_modules_get_tab();
    if (t == 3) return 0;
    if (t == 7) return 1;
    if (t == 0 || t == 1) return 2;
    if (t == 2 || t == 4) return 3;
    return 4;
}

static void draw_topbar(App *a) {
    Ui *u = &a->ui;
    ui_rect_fill(u, ui_rect(0, 0, a->wdp, MENU_BAR_H), C_SURF);
    ui_rect_fill(u, ui_rect(0, MENU_BAR_H - 1, a->wdp, 1), C_LINE);
    brand_logo(u, 10, 7, 20, C_ACCENT, 0x15120AFFu);
    ui_text(u, 36, 11, 12.5f, FONT_SEMIBOLD, C_TEXT, BRAND_SHORT);
    for (int i = 0; i < MODULE_MENU_COUNT; ++i) {
        UiRect r = title_rect(a, i);
        bool over = in_rect(r, u->mx, u->my);
        if (a->menu_open == i) ui_rrect(u, ui_rect(r.x + 2, 4, r.w - 4, r.h - 8), 7, C_SURF3);
        else if (over) ui_rrect(u, ui_rect(r.x + 2, 4, r.w - 4, r.h - 8), 7, C_SURF2);
        ui_text_w(u, r.x, 10, r.w, a->wdp < 760.0f ? 10.5f : 12.5f, FONT_SEMIBOLD,
                  a->menu_open == i ? C_ACCENT : C_MUTED, 1, MODULE_MENUS[i].title);
    }
    if (a->wdp >= 900.0f)
        ui_text_w(u, a->wdp - 310, 10, 296, 10.5f, FONT_REGULAR, C_DIM, 2, "Trazo · cuerpo T3 editable");
}

static void draw_workspaces(App *a) {
    Ui *u = &a->ui;
    float y = MENU_BAR_H;
    ui_rect_fill(u, ui_rect(0, y, a->wdp, MENU_OPT_H), 0x10131AFFu);
    ui_rect_fill(u, ui_rect(0, y + MENU_OPT_H - 1, a->wdp, 1), C_LINE);
    float x = 16.0f;
    int active = workspace_active();
    bool narrow = a->wdp < 760.0f;
    float fs = narrow ? 9.5f : 11.5f;
    for (int i = 0; i < WS_COUNT; ++i) {
        float tw = ui_measure(u, fs, FONT_SEMIBOLD, WS_LABELS[i]) + (narrow ? 12.0f : 24.0f);
        UiRect r = ui_rect(x, y + 6, tw, 26);
        bool over = in_rect(r, u->mx, u->my);
        if (i == active) ui_rrect(u, r, 7, C_ACCENT);
        else if (over) ui_rrect(u, r, 7, C_SURF3);
        ui_text_w(u, r.x, r.y + 7, r.w, fs, FONT_SEMIBOLD, i == active ? 0x17130AFFu : C_MUTED, 1, WS_LABELS[i]);
        if (over && u->just_up && a->menu_open < 0) {
            int act = WS_ACTIONS[i];
            u->just_up = false;
            execute_mod_action(a, act);
            return;
        }
        x += tw + 4.0f;
    }
    if (!narrow)
        ui_text_w(u, x + 14, y + 11, a->wdp - x - 28, 10.0f, FONT_REGULAR, C_DIM, 2,
                  "Espacio de trabajo · usa la barra superior para todas las acciones");
}

static void draw_panel(App *a, UiRect d, const ModMenu *m, int hover, bool is_sub) {
    Ui *u = &a->ui;
    if (d.w <= 0 || d.h <= 0) return;
    ui_rrect(u, ui_rect(d.x + 2, d.y + 4, d.w, d.h), 9, 0x00000066u);
    ui_rrect(u, d, 9, 0x1A1F28FFu);
    ui_rrect_outline(u, d, 9, 1, C_LINE);
    float y = d.y + PAD_Y;
    for (int i = 0; i < m->count; ++i) {
        const ModItem *it = &m->items[i];
        if (!it->label) {
            ui_rect_fill(u, ui_rect(d.x + 10, y + SEP_H * 0.5f, d.w - 20, 1), C_LINE);
            y += SEP_H;
            continue;
        }
        UiRect r = ui_rect(d.x + 6, y, d.w - 12, ITEM_H);
        if (hover == i || in_rect(r, u->mx, u->my)) ui_rrect(u, r, 5, C_SURF3);
        if (is_sub && hover == i) ui_rrect(u, ui_rect(r.x + 2, r.y + 5, 3, ITEM_H - 10), 1, C_ACCENT);
        if (it->sub && hover == i) ui_rrect(u, ui_rect(r.x + 3, r.y + 6, r.w - 6, ITEM_H - 12), 4, C_SURF2);
        ui_text(u, r.x + 16, r.y + 7, 12.5f, FONT_REGULAR, C_TEXT, "%s", it->label);
        if (it->sub)
            ui_text_w(u, r.x + r.w - 26, r.y + 6, 16, 13.0f, FONT_SEMIBOLD, hover == i ? C_ACCENT : C_MUTED, 2, ">");
        y += ITEM_H;
    }
}

void menu_modules_begin(App *a) {
    if (!a) return;
    handle_input(a);
    draw_topbar(a);
    draw_workspaces(a);
}

void menu_modules_end(App *a) {
    if (!a) return;
    if (a->menu_open >= 0 && a->menu_open < MODULE_MENU_COUNT) {
        draw_panel(a, root_panel_rect(a), &MODULE_MENUS[a->menu_open], a->menu_hover, false);
        if (g_sub_open >= 0) {
            const ModMenu *parent = &MODULE_MENUS[a->menu_open];
            if (g_sub_open < parent->count && parent->items[g_sub_open].sub)
                draw_panel(a, sub_panel_rect(a, g_sub_open), parent->items[g_sub_open].sub, g_sub_hover, true);
        }
    }
}

void menu_modules_close(App *a) { if (a) close_all(a); }

void menu_modules_preview_open(App *a, int top, int hover, int sub_parent, int sub_hover) {
    if (!a) return;
    a->menu_open = top;
    a->menu_hover = hover;
    a->menu_press = 0;
    a->menu_keyboard = true;
    g_sub_open = sub_parent;
    g_sub_hover = sub_hover;
    g_sub_press = A_NONE;
}
