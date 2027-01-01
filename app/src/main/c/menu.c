/**
 * @file menu.c
 * @brief Barra de menús pull-down, barra de opciones y barra de estado.
 */
#include "menu.h"

#include <stdio.h>
#include <string.h>

#include "brand.h"
#include "palette.h"
#include "platform.h"
#include "screens.h"

enum {
    M_NONE = 0,
    M_FILE_SAVE, M_FILE_VARIANT, M_FILE_VARIANTS, M_FILE_SHEET,
    M_FILE_TURN, M_FILE_ALPHA, M_FILE_3D, M_FILE_QUIT,
    M_EDIT_UNDO, M_EDIT_REDO, M_EDIT_RANDOM, M_EDIT_RESET,
    M_EDIT_MODEL, M_EDIT_AESTHETIC,
    M_VIEW_STUDIO, M_VIEW_PRO, M_VIEW_3D, M_VIEW_GALLERY, M_VIEW_DIVERSITY,
    M_VIEW_VARIANTS, M_VIEW_METHOD, M_VIEW_ABOUT,
    M_CH_BODY, M_CH_FACE, M_CH_HAIR, M_CH_OUTFIT, M_CH_STYLE,
    M_CH_RANDOM, M_CH_SAVE,
    M_2D_PHOTO, M_2D_LIBRARY, M_2D_SEARCH, M_2D_POSES, M_2D_AI, M_2D_GALLERY,
    M_2D_AVATAR2D, M_2D_ATELIER, M_2D_REVIEW, M_2D_CATALOG, M_2D_MEASURE, M_2D_COMPARE,
    M_3D_RECON, M_3D_BUST, M_3D_EXPORT, M_3D_OBJ, M_3D_CHAR,
    M_HELP_METHOD, M_HELP_ABOUT, M_VIEW_HOME, M_VIEW_MODULES, M_OPEN_REVIEW,
};

typedef struct {
    const char *label;
    const char *key;
    int action;
} MenuItem;

#define SEP { NULL, NULL, 0 }

static const MenuItem FILE_ITEMS[] = {
    { "Guardar personaje", "Ctrl+S", M_FILE_SAVE },
    { "Guardar variante", "Ctrl+Shift+S", M_FILE_VARIANT },
    { "Cargar variantes...", "", M_FILE_VARIANTS },
    SEP,
    { "Exportar ficha PNG", "Ctrl+E", M_FILE_SHEET },
    { "Exportar turnaround", "", M_FILE_TURN },
    { "Exportar ficha transparente", "", M_FILE_ALPHA },
    SEP,
    { "Salir", "Alt+F4", M_FILE_QUIT },
};

static const MenuItem EDIT_ITEMS[] = {
    { "Deshacer", "Ctrl+Z", M_EDIT_UNDO },
    { "Rehacer", "Ctrl+Y", M_EDIT_REDO },
    SEP,
    { "Aleatorizar personaje", "R", M_EDIT_RANDOM },
    { "Restablecer personaje", "", M_EDIT_RESET },
    SEP,
    { "Aplicar modelo aprendido", "", M_EDIT_MODEL },
    { "Aplicar estética del lote", "", M_EDIT_AESTHETIC },
};

static const MenuItem VIEW_ITEMS[] = {
    { "Estudio", "1", M_VIEW_STUDIO },
    { "Estudio Pro", "P", M_VIEW_PRO },
    SEP,
    { "Galería", "G", M_VIEW_GALLERY },
    { "Variedad", "V", M_VIEW_DIVERSITY },
    { "Variantes guardadas", "L", M_VIEW_VARIANTS },
    SEP,
    { "Método y lecciones", "M", M_VIEW_METHOD },
    { "Acerca de", "", M_VIEW_ABOUT },
};

static const MenuItem CHAR_ITEMS[] = {
    { "Cuerpo y proporción", "1", M_CH_BODY },
    { "Rostro y expresión", "2", M_CH_FACE },
    { "Pelo", "3", M_CH_HAIR },
    { "Ropa y paleta", "4", M_CH_OUTFIT },
    { "Estilo y acabado", "5", M_CH_STYLE },
    SEP,
    { "Personaje aleatorio", "R", M_CH_RANDOM },
    { "Guardar personaje", "Ctrl+S", M_CH_SAVE },
};

static const MenuItem TWO_D_ITEMS[] = {
    { "Referencia fotográfica", "F", M_2D_PHOTO },
    { "Biblioteca de fotos", "", M_2D_LIBRARY },
    { "Buscar referencias", "", M_2D_SEARCH },
    { "Editor de poses", "", M_2D_POSES },
    SEP,
    { "Generar con IA", "", M_2D_AI },
    { "Avatar 2D animado", "", M_2D_AVATAR2D },
    { "Crítica Atelier", "", M_2D_ATELIER },
    { "Validacion anatomica", "", M_2D_REVIEW },
    { "Medir referencia (ONNX nativo)", "", M_2D_MEASURE },
    { "Comparar vistas: modelo vs referencia", "", M_2D_COMPARE },
    { "Catalogo de moda", "", M_2D_CATALOG },
    { "Galería de resultados", "", M_2D_GALLERY },
};

static const MenuItem THREE_D_ITEMS[] = {
    { "Personaje 3D (desarrollo aproximado)", "", M_3D_CHAR },
};

static const MenuItem HELP_ITEMS[] = {
    { "Acerca de Avatar Training Suite", "", M_HELP_ABOUT },
};

static const MenuItem HOME_ITEMS[] = {
    { "Inicio", "", M_VIEW_HOME },
    SEP,
    { "Salir", "Alt+F4", M_FILE_QUIT },
};

static const MenuItem MODULES_ITEMS[] = {
    { "Centro de módulos", "", M_VIEW_MODULES },
};

static const MenuItem TOOLS_ITEMS[] = {
    { "Abrir revisión local (TrazoReview)", "", M_OPEN_REVIEW },
    SEP,
    { "Procesar referencia local (IA local, sin Internet)", "", M_2D_MEASURE },
    { "Comparar vistas (local, sin Internet)", "", M_2D_COMPARE },
};

typedef struct {
    const char *title;
    const char *short_title;
    const MenuItem *items;
    int count;
} MenuDef;

static const MenuDef MENUS[] = {
    { "Inicio", "Inicio", HOME_ITEMS, (int)(sizeof(HOME_ITEMS) / sizeof(HOME_ITEMS[0])) },
    { "Módulos", "Módulos", MODULES_ITEMS, (int)(sizeof(MODULES_ITEMS) / sizeof(MODULES_ITEMS[0])) },
    { "Ayuda", "Ayuda", HELP_ITEMS, (int)(sizeof(HELP_ITEMS) / sizeof(HELP_ITEMS[0])) },
};
#define MENU_COUNT ((int)(sizeof(MENUS) / sizeof(MENUS[0])))

static const float ITEM_H = 27.0f;
static const float SEP_H = 9.0f;
static const float PAD_Y = 6.0f;

/* --- Estado -------------------------------------------------------------- */

static bool enabled(App *a, int action) {
    if (action == M_EDIT_UNDO) return a->hist_pos > 0;
    if (action == M_EDIT_REDO) return a->hist_pos + 1 < a->hist_n;
    if (action == M_3D_OBJ) return a->mesh3d_ok;
    return true;
}

static bool checked(App *a, int action) {
    switch (action) {
        case M_VIEW_HOME: return a->screen == SC_HOME;
        case M_VIEW_MODULES: return a->screen == SC_MODULES;
        case M_VIEW_STUDIO: return a->screen == SC_STUDIO;
        case M_VIEW_PRO: return a->screen == SC_PRO && a->pro_mode != 2;
        case M_VIEW_3D: return a->screen == SC_CHAR3D;
        case M_VIEW_GALLERY: return a->screen == SC_GALLERY;
        case M_VIEW_DIVERSITY: return a->screen == SC_DIVERSITY;
        case M_VIEW_VARIANTS: return a->screen == SC_VARIANTS;
        case M_VIEW_METHOD: return a->screen == SC_METHOD || a->screen == SC_LESSON;
        case M_VIEW_ABOUT: return a->screen == SC_ABOUT;
        case M_CH_BODY: return a->screen == SC_STUDIO && a->tab == 0;
        case M_CH_FACE: return a->screen == SC_STUDIO && a->tab == 1;
        case M_CH_HAIR: return a->screen == SC_STUDIO && a->tab == 2;
        case M_CH_OUTFIT: return a->screen == SC_STUDIO && a->tab == 3;
        case M_CH_STYLE: return a->screen == SC_STUDIO && a->tab == 4;
        case M_2D_PHOTO: return a->screen == SC_PHOTO;
        case M_2D_AI: return a->screen == SC_AI || a->screen == SC_AVATAR2D;
        case M_2D_AVATAR2D: return a->screen == SC_AVATAR2D;
        case M_2D_ATELIER: return a->screen == SC_ATELIER;
        case M_2D_REVIEW: return a->screen == SC_REVIEW;
        case M_2D_CATALOG: return a->screen == SC_CATALOG;
        case M_3D_RECON: return a->screen == SC_3D;
        case M_3D_CHAR: return a->screen == SC_CHAR3D;
        default: return false;
    }
}

static void execute(App *a, int action) {
    switch (action) {
        case M_FILE_SAVE: case M_CH_SAVE:
            app_save_character(a);
            break;
        case M_FILE_VARIANT:
            app_slot_save(a, a->slot_cur);
            break;
        case M_FILE_VARIANTS:
            app_go(a, SC_VARIANTS);
            break;
        case M_FILE_SHEET:
            a->turnaround = false;
            a->transparent_sheet = false;
            app_request_sheet(a);
            break;
        case M_FILE_TURN:
            a->turnaround = true;
            a->transparent_sheet = false;
            a->export_now = true;
            break;
        case M_FILE_ALPHA:
            a->turnaround = false;
            a->transparent_sheet = true;
            a->export_now = true;
            break;
        case M_FILE_3D:
            if (app_export_3d(a)) app_toast(a, "Paquete 3D exportado");
            else app_toast(a, "No se pudo exportar el paquete 3D");
            break;
        case M_FILE_QUIT:
            app_quit(a);
            break;
        case M_EDIT_UNDO: app_undo(a); break;
        case M_EDIT_REDO: app_redo(a); break;
        case M_EDIT_RANDOM: case M_CH_RANDOM: app_randomize(a); break;
        case M_EDIT_RESET:
            a->ch = char_default();
            char_apply_style(&a->ch, ST_NOVELA);
            app_toast(a, "Personaje restablecido");
            break;
        case M_EDIT_MODEL:
            app_apply_global(a, &a->ch);
            app_toast(a, "Modelo aprendido aplicado");
            break;
        case M_EDIT_AESTHETIC:
            app_apply_aesthetic(a);
            break;
        case M_VIEW_STUDIO: app_go(a, SC_STUDIO); break;
        case M_VIEW_HOME: app_go(a, SC_HOME); break;
        case M_VIEW_MODULES: app_go(a, SC_MODULES); break;
        case M_OPEN_REVIEW: if (!plat_open_project_doc("docs\\review\\index.html")) app_toast(a, "No se pudo abrir la revisión local. Ejecuta tools/trazo_review.py."); break;
        case M_VIEW_PRO:
            a->pro_mode = 0;
            app_go(a, SC_PRO);
            break;
        case M_VIEW_3D: app_toast(a, "Personaje 3D en desarrollo: resultado aproximado disponible en los módulos T3-RGB; revisa la confianza y la aprobación final."); break;
        case M_VIEW_GALLERY: app_go(a, SC_GALLERY); break;
        case M_VIEW_DIVERSITY: app_go(a, SC_DIVERSITY); break;
        case M_VIEW_VARIANTS: app_go(a, SC_VARIANTS); break;
        case M_VIEW_METHOD: app_go(a, SC_METHOD); break;
        case M_VIEW_ABOUT: app_go(a, SC_ABOUT); break;
        case M_CH_BODY: a->tab = 0; app_go(a, SC_STUDIO); break;
        case M_CH_FACE: a->tab = 1; app_go(a, SC_STUDIO); break;
        case M_CH_HAIR: a->tab = 2; app_go(a, SC_STUDIO); break;
        case M_CH_OUTFIT: a->tab = 3; app_go(a, SC_STUDIO); break;
        case M_CH_STYLE: a->tab = 4; app_go(a, SC_STUDIO); break;
        case M_2D_PHOTO: app_go(a, SC_PHOTO); break;
        case M_2D_LIBRARY: app_go(a, SC_LIBRARY); break;
        case M_2D_SEARCH: app_go(a, SC_SEARCH); break;
        case M_2D_POSES: app_go(a, SC_POSES); break;
        case M_2D_AI: app_go(a, SC_AI); break;
        case M_2D_AVATAR2D: app_go(a, SC_AVATAR2D); break;
        case M_2D_ATELIER: app_go(a, SC_ATELIER); break;
        case M_2D_REVIEW: app_go(a, SC_REVIEW); break;
        case M_2D_MEASURE:
            if (plat_measure_reference_local()) app_toast(a, "Referencia admitida: imagen, máscara y medidas guardadas en local_intake");
            else app_toast(a, "Admisión local cancelada o fallida (requiere modelo ONNX local; no usa Internet)");
            break;
        case M_2D_COMPARE:
            if (plat_compare_views()) app_toast(a, "Comparacion de vistas terminada en compare_output");
            else app_toast(a, "Comparacion de vistas cancelada o fallida");
            break;
        case M_2D_CATALOG: app_go(a, SC_CATALOG); break;
        case M_2D_GALLERY: app_go(a, SC_GALLERY); break;
        case M_3D_RECON: app_go(a, SC_3D); break;
        case M_3D_CHAR: app_toast(a, "Personaje 3D en desarrollo: la base aproximada se evalúa con confianza graduada; R1–R6/R7 aún no tienen aprobación final."); break;
        case M_3D_BUST:
            a->pro_mode = 2;
            app_go(a, SC_PRO);
            break;
        case M_3D_EXPORT:
            if (app_export_3d(a)) app_toast(a, "Paquete 3D exportado");
            else app_toast(a, "No se pudo exportar el paquete 3D");
            break;
        case M_3D_OBJ:
            if (app_export_mesh3d(a)) app_toast(a, "Malla exportada: ATS_mesh.obj");
            else app_toast(a, "Carga una foto y reconstruye la malla");
            break;
        case M_HELP_METHOD: app_go(a, SC_METHOD); break;
        case M_HELP_ABOUT: app_go(a, SC_ABOUT); break;
        default: break;
    }
}

/* --- Geometría ----------------------------------------------------------- */

static const char *menu_label(App *a, int i) {
    return a->wdp < 760.0f ? MENUS[i].short_title : MENUS[i].title;
}

static float title_w(App *a, int i) {
    float fs = a->wdp < 760.0f ? 10.5f : 12.5f;
    return ui_measure(&a->ui, fs, FONT_SEMIBOLD, menu_label(a, i)) +
           (a->wdp < 760.0f ? 12.0f : 20.0f);
}

static UiRect title_rect(App *a, int i) {
    float x = a->wdp < 760.0f ? 68.0f : 86.0f;
    for (int k = 0; k < i; ++k) x += title_w(a, k) + 2.0f;
    return ui_rect(x, 0, title_w(a, i), MENU_BAR_H);
}

static int title_at(App *a, float mx, float my) {
    if (my < 0 || my >= MENU_BAR_H) return -1;
    for (int i = 0; i < MENU_COUNT; ++i) {
        UiRect r = title_rect(a, i);
        if (mx >= r.x && mx < r.x + r.w) return i;
    }
    return -1;
}

static float dropdown_w(Ui *u, int menu) {
    float w = 230.0f;
    const MenuDef *m = &MENUS[menu];
    for (int i = 0; i < m->count; ++i) {
        if (!m->items[i].label) continue;
        float lw = ui_measure(u, 12.5f, FONT_REGULAR, m->items[i].label);
        float kw = ui_measure(u, 10.5f, FONT_REGULAR, m->items[i].key);
        float need = lw + kw + 58.0f;
        if (need > w) w = need;
    }
    return w > 330.0f ? 330.0f : w;
}

static UiRect dropdown_rect(App *a) {
    Ui *u = &a->ui;
    int m = a->menu_open;
    UiRect t = title_rect(a, m);
    float w = dropdown_w(u, m);
    float h = PAD_Y * 2.0f;
    for (int i = 0; i < MENUS[m].count; ++i)
        h += MENUS[m].items[i].label ? ITEM_H : SEP_H;
    float x = t.x;
    if (x + w > a->wdp - 8.0f) x = a->wdp - 8.0f - w;
    if (x < 8.0f) x = 8.0f;
    return ui_rect(x, MENU_BAR_H + 1.0f, w, h);
}

static int item_at(App *a, float mx, float my) {
    if (a->menu_open < 0) return -1;
    UiRect d = dropdown_rect(a);
    if (mx < d.x || mx >= d.x + d.w || my < d.y || my >= d.y + d.h)
        return -1;
    float y = d.y + PAD_Y;
    for (int i = 0; i < MENUS[a->menu_open].count; ++i) {
        float h = MENUS[a->menu_open].items[i].label ? ITEM_H : SEP_H;
        if (my >= y && my < y + h) {
            return MENUS[a->menu_open].items[i].label ? i : -1;
        }
        y += h;
    }
    return -1;
}

static bool in_dropdown(App *a, float mx, float my) {
    if (a->menu_open < 0) return false;
    UiRect d = dropdown_rect(a);
    return mx >= d.x && mx < d.x + d.w && my >= d.y && my < d.y + d.h;
}

/* --- Entrada ------------------------------------------------------------- */

static void handle_input(App *a) {
    Ui *u = &a->ui;
    if (!a->splash_done) return;
    float mx = u->mx, my = u->my;

    if (u->just_down) {
        int t = title_at(a, mx, my);
        if (t >= 0) {
            a->menu_open = (a->menu_open == t) ? -1 : t;
            a->menu_hover = -1;
            a->menu_press = 0;
            u->focus = 0;
            u->just_down = false;
            u->just_up = false;
            return;
        }
        if (a->menu_open >= 0) {
            int it = item_at(a, mx, my);
            if (it >= 0) {
                int act = MENUS[a->menu_open].items[it].action;
                if (enabled(a, act)) a->menu_press = act;
                u->just_down = false;
                u->just_up = false;
                return;
            }
            if (!in_dropdown(a, mx, my)) {
                a->menu_open = -1;
                a->menu_press = 0;
                if (my < MENU_BAR_H) {
                    u->just_down = false;
                    u->just_up = false;
                }
            }
        }
    }

    if (u->just_up && a->menu_press) {
        int it = item_at(a, mx, my);
        int act = it >= 0 ? MENUS[a->menu_open].items[it].action : M_NONE;
        if (act == a->menu_press) execute(a, act);
        a->menu_press = 0;
        a->menu_open = -1;
        u->just_up = false;
        return;
    }

    if (a->menu_open >= 0) {
        if (my < MENU_BAR_H) {
            int t = title_at(a, mx, my);
            if (t >= 0 && t != a->menu_open) {
                a->menu_open = t;
                a->menu_hover = -1;
            }
        } else {
            int it = item_at(a, mx, my);
            a->menu_hover = (it >= 0 && enabled(a, MENUS[a->menu_open].items[it].action))
                                ? it : -1;
        }
        if (my < MENU_BAR_H || in_dropdown(a, mx, my)) {
            u->just_down = false;
            u->just_up = false;
        }
    }
}

bool menu_key(App *a, int key) {
    if (!a) return false;
    if (a->screen == SC_MODULES) return menu_modules_key(a, key);
    if (key == 18 || key == 112) { /* Alt o F10 */
        a->menu_open = a->menu_open >= 0 ? -1 : 0;
        a->menu_hover = -1;
        a->menu_keyboard = true;
        a->ui.focus = 0;
        return true;
    }
    if (a->menu_open < 0) return false;
    if (key == 27) {
        a->menu_open = -1;
        return true;
    }
    if (key == 37 || key == 39) {
        int d = key == 39 ? 1 : -1;
        a->menu_open = (a->menu_open + d + MENU_COUNT) % MENU_COUNT;
        a->menu_hover = -1;
        return true;
    }
    if (key == 38 || key == 40) {
        int n = MENUS[a->menu_open].count;
        int h = a->menu_hover;
        int d = key == 40 ? 1 : -1;
        for (int k = 0; k < n; ++k) {
            h = (h + d + n) % n;
            if (MENUS[a->menu_open].items[h].label) break;
        }
        a->menu_hover = h;
        a->menu_keyboard = true;
        return true;
    }
    if (key == 13 || key == 32) {
        if (a->menu_hover >= 0) {
            int act = MENUS[a->menu_open].items[a->menu_hover].action;
            if (enabled(a, act)) {
                execute(a, act);
                a->menu_open = -1;
            }
        }
        return true;
    }
    if (key >= 1 && key <= 9) return true; /* bloquea atajos mientras hay menú */
    return true;
}

void menu_close(App *a) {
    if (!a) return;
    if (a->screen == SC_MODULES) { menu_modules_close(a); return; }
    a->menu_open = -1;
    a->menu_hover = -1;
    a->menu_press = 0;
}

/* --- Dibujo -------------------------------------------------------------- */

static void draw_bar(App *a) {
    Ui *u = &a->ui;
    ui_rect_fill(u, ui_rect(0, 0, a->wdp, MENU_BAR_H), C_SURF);
    ui_rect_fill(u, ui_rect(0, MENU_BAR_H - 1, a->wdp, 1), C_LINE);
    brand_logo(u, 10, 7, 20, C_ACCENT, 0x15120AFFu);
    ui_text(u, 36, 11, 12.5f, FONT_SEMIBOLD, C_TEXT, BRAND_SHORT);

    for (int i = 0; i < MENU_COUNT; ++i) {
        UiRect r = title_rect(a, i);
        bool over = u->mx >= r.x && u->mx < r.x + r.w &&
                    u->my >= r.y && u->my < r.y + r.h;
        if (a->menu_open == i)
            ui_rrect(u, ui_rect(r.x + 2, 4, r.w - 4, r.h - 8), 7, C_SURF3);
        else if (over)
            ui_rrect(u, ui_rect(r.x + 2, 4, r.w - 4, r.h - 8), 7, C_SURF2);
        ui_text_w(u, r.x, 10, r.w, a->wdp < 760.0f ? 10.5f : 12.5f,
                  FONT_SEMIBOLD, a->menu_open == i ? C_ACCENT : C_MUTED, 1,
                  menu_label(a, i));
    }

    if (a->wdp >= 760.0f) {
        char who[96];
        if (a->screen == SC_HOME) snprintf(who, sizeof(who), "Trazo · base anatómica en construcción");
        else if (a->screen == SC_MODULES) snprintf(who, sizeof(who), "Trazo · módulos de revisión local");
        else snprintf(who, sizeof(who), "%s · %s", a->ch.name, char_style_name(a->ch.style));
        ui_text_w(u, a->wdp - 300, 10, 286, 10.5f, FONT_REGULAR, C_DIM, 2, who);
    }
}

static void draw_status(App *a) {
    Ui *u = &a->ui;
    float y = a->hdp - MENU_STATUS_H;
    ui_rect_fill(u, ui_rect(0, y, a->wdp, MENU_STATUS_H), 0x10131AFFu);
    ui_rect_fill(u, ui_rect(0, y, a->wdp, 1), C_LINE);

    char left[160];
    if (a->screen == SC_HOME) snprintf(left, sizeof(left), "Trazo  ·  inicio y revisión local");
    else if (a->screen == SC_MODULES) snprintf(left, sizeof(left), "Trazo  ·  estudio del cuerpo T3");
    else snprintf(left, sizeof(left), "%s  ·  %s  ·  %s", a->ch.name,
                  char_style_name(a->ch.style), char_outfit_name(a->ch.outfit));
    ui_text(u, 12, y + 7, 10.5f, FONT_REGULAR, C_MUTED, "%s", left);

    const char *hint = "Listo";
    switch (a->screen) {
        case SC_STUDIO: hint = "Edita el personaje en el inspector"; break;
        case SC_PHOTO: hint = "Elige una foto y pulsa «Medir esta foto»"; break;
        case SC_AI: hint = "Describe la pose y genera el avatar"; break;
        case SC_3D: hint = "Reconstruye la malla y expórtala en OBJ"; break;
        case SC_HOME: hint = "Un solo botón prepara la base de referencias local"; break;
            case SC_MODULES: hint = "Edita proporciones, aplica la propuesta y revisa el resultado; confianza graduada"; break;
        case SC_CHAR3D: hint = "Cambia la pose, la ropa o la apariencia de tu personaje"; break;
        case SC_GALLERY: hint = "Elige un arquetipo para el estudio"; break;
        case SC_METHOD: hint = "Lecciones de construcción"; break;
        default: hint = "Menú para cambiar de área"; break;
    }
    if (a->wdp >= 760.0f) {
        ui_text_w(u, a->wdp * 0.36f, y + 7, a->wdp * 0.30f, 10.0f,
                  FONT_REGULAR, C_DIM, 1, hint);
        ui_text_w(u, a->wdp - 220, y + 7, 208, 10.0f, FONT_REGULAR, C_DIM, 2,
                  "Sin red · C11 · v1.0");
    } else {
        ui_text_w(u, a->wdp - 110, y + 7, 100, 9.5f, FONT_REGULAR, C_DIM, 2,
                  "C11 · v1.0");
    }
}

static void draw_dropdown(App *a) {
    if (a->menu_open < 0) return;
    Ui *u = &a->ui;
    UiRect d = dropdown_rect(a);
    ui_rrect(u, ui_rect(d.x + 2, d.y + 4, d.w, d.h), 9, 0x00000066u);
    ui_rrect(u, d, 9, 0x1A1F28FFu);
    ui_rrect_outline(u, d, 9, 1, C_LINE);

    const MenuDef *m = &MENUS[a->menu_open];
    float y = d.y + PAD_Y;
    for (int i = 0; i < m->count; ++i) {
        const MenuItem *it = &m->items[i];
        if (!it->label) {
            float ly = y + SEP_H * 0.5f;
            ui_rect_fill(u, ui_rect(d.x + 10, ly, d.w - 20, 1), C_LINE);
            y += SEP_H;
            continue;
        }
        UiRect r = ui_rect(d.x + 6, y, d.w - 12, ITEM_H);
        bool over = a->menu_hover == i ||
                    (u->mx >= r.x && u->mx < r.x + r.w &&
                     u->my >= r.y && u->my < r.y + r.h);
        bool on = enabled(a, it->action);
        if (a->menu_hover == i || (over && enabled(a, it->action)))
            ui_rrect(u, r, 6, C_SURF3);
        if (checked(a, it->action))
            ui_rect_fill(u, ui_rect(r.x + 5, r.y + 7, 3, 13), C_ACCENT);
        ui_text(u, r.x + 16, r.y + 7, 12.5f, FONT_REGULAR,
                on ? C_TEXT : C_DIM, "%s", it->label);
        if (it->key[0])
            ui_text_w(u, r.x + r.w - 12 - 90, r.y + 8, 90, 10.5f, FONT_REGULAR,
                      C_DIM, 2, it->key);
        y += ITEM_H;
    }
}

void menu_begin(App *a) {
    if (!a) return;
    if (a->screen == SC_MODULES) { menu_modules_begin(a); return; }
    handle_input(a);
    draw_bar(a);
}

void menu_end(App *a) {
    if (!a) return;
    if (a->screen == SC_MODULES) { menu_modules_end(a); draw_status(a); return; }
    draw_status(a);
    draw_dropdown(a);
}

float menu_top_height(void) { return MENU_BAR_H; }
