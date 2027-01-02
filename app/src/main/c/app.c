/**
 * @file app.c
 * @brief Estado global, diseño adaptativo, entrada y navegación de Trazo.
 *
 * El taller usa una barra lateral en escritorio y una barra superior en
 * pantallas estrechas. El estudio reparte el ancho entre lienzo e inspector;
 * las demás pantallas usan una columna centrada de 980 dp como máximo.
 */
#include "app.h"

#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include "tags.h"
#include "brand.h"
#include "menu.h"
#include "ref_style.h"
#include "atelier.h"
#include "fastgen.h"
#include <string.h>

#include "palette.h"
#include "export.h"
#include "figure.h"
#include "platform.h"
#include "screens.h"

static float clampf(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

/* Trazas opcionales de arranque; solo se activan con TRAZO_BOOT_TRACE. */
static void app_boot_mark(const char *tag) {
    if (!getenv("TRAZO_BOOT_TRACE")) return;
    fprintf(stderr, "APP_LOAD_%s\n", tag);
    fflush(stderr);
}

static void history_reset(App *a);
static void history_poll(App *a, float dt);
static bool read_image_result(char *out, size_t cap);
static bool read_onnx_result(char *out, size_t cap);

static void slot_path(int slot, char *out, size_t cap) {
    snprintf(out, cap, "variante_%d.txt", slot + 1);
}

void app_slot_save(App *a, int slot) {
    if (!a || slot < 0 || slot >= APP_SLOTS) return;
    char path[64];
    slot_path(slot, path, sizeof(path));
    if (char_save(&a->ch, path)) {
        a->slots[slot] = a->ch;
        a->slot_used[slot] = true;
        a->slot_cur = slot;
        app_toast(a, "Variante guardada");
    } else {
        app_toast(a, "No se pudo guardar la variante");
    }
}

bool app_slot_load(App *a, int slot) {
    if (!a || slot < 0 || slot >= APP_SLOTS) return false;
    char path[64];
    slot_path(slot, path, sizeof(path));
    CharSpec c = a->ch;
    if (!char_load(&c, path)) {
        app_toast(a, "Ese hueco está vacío");
        return false;
    }
    app_use_character(a, &c);
    a->slot_cur = slot;
    app_go(a, SC_STUDIO);
    app_toast(a, "Variante cargada");
    return true;
}

void app_slot_clear(App *a, int slot) {
    if (!a || slot < 0 || slot >= APP_SLOTS) return;
    char path[64];
    slot_path(slot, path, sizeof(path));
    remove(path);
    a->slot_used[slot] = false;
    memset(&a->slots[slot], 0, sizeof(CharSpec));
}

void ui_frame_begin(Ui *u, float mx, float my, bool down, float wheel,
                    double time) {
    bool prev = u->down;
    u->mx = mx;
    u->my = my;
    u->wheel = wheel;
    u->time = time;
    u->just_down = down && !prev;
    u->just_up = !down && prev;
    u->down = down;
    u->hot = 0;
}

void ui_frame_end(Ui *u) {
    if (!u->down) u->active = 0;
    u->edit_char = 0;
    u->edit_key = 0;
    u->edit_len = 0;
}

/* --- Ciclo de vida ------------------------------------------------------- */

App *app_new(void) {
    App *a = (App *)calloc(1, sizeof(App));
    if (!a) return NULL;
    a->dens = 1.0f;
    a->screen = SC_HOME;
    a->review_dressed = false;
    a->review_variant = 1;
    a->figure_pref = -1;
    a->div_figure = -1;
    a->div_skin = -1;
    a->div_seed = 0xB5297A4Du;
    a->rng = 0x12345678u;
    return a;
}

bool app_load(App *a) {
    if (!a) return false;
    app_boot_mark("ENTER");
    app_boot_mark("FONT_BEGIN");
    if (!font_load(&a->font, "font.bin")) {
        plat_log("trazo: no se pudo cargar la fuente");
        return false;
    }
    app_boot_mark("FONT_OK");
    a->ui.font = &a->font;
    a->ui.dens = 1.0f;
    app_boot_mark("CHAR_DEFAULT");
    a->ch = char_default();
    app_boot_mark("CHAR_LOAD_BEGIN");
    if (!char_load(&a->ch, NULL)) {
        char_apply_style(&a->ch, ST_NOVELA);
        snprintf(a->ch.name, sizeof(a->ch.name), "Kira");
    }
    app_boot_mark("CHAR_LOAD_OK");
    char_validate(&a->ch);
    app_boot_mark("CHAR_VALID");
    history_reset(a);
    app_boot_mark("HISTORY_OK");
    app_boot_mark("SLOTS_BEGIN");
    for (int i = 0; i < APP_SLOTS; i++) {
        char path[64];
        char tag[40];
        slot_path(i, path, sizeof(path));
        a->slots[i] = a->ch;
        snprintf(tag, sizeof(tag), "SLOT_%d_BEGIN", i);
        app_boot_mark(tag);
        a->slot_used[i] = char_load(&a->slots[i], path);
        snprintf(tag, sizeof(tag), "SLOT_%d_OK", i);
        app_boot_mark(tag);
    }
    a->slot_cur = 0;
    app_boot_mark("PHOTO_INIT_BEGIN");
    photo_init(&a->ref);
    app_boot_mark("LIBRARY_INIT_BEGIN");
    library_init(&a->lib);
    snprintf(a->photo_desc, sizeof(a->photo_desc),
             "cuerpo entero, cámara frontal, pose neutra");
    a->pro_mode = 0;
    a->gen_pose = POSE_MODELO;
    a->gen_level = TAG_SEXY;
    a->gen_size = 0;
    a->gen_seed = -1;
    a->gen_steps = 10.0f;
    a->gen_cfg = 5.5f;
    a->splash_done = false;
    a->splash_t = 0.0f;
    a->av2d_mode = 0;
    app_boot_mark("AVATAR2D_BEGIN");
    avatar2d_init(&a->av2d, avatar2d_default_profile(), 0.0f, 0.0f);
    a->menu_open = -1;
    a->menu_hover = -1;
    a->menu_press = 0;
    a->mesh_rot = 0.35f;
    a->refs_poll_t = 0.0f;
    a->atelier_canon = AT_CANON_NATURAL_75;
    a->atelier_value = AT_VALUE_NORMAL;
    a->atelier_grid = AT_GRID_THIRDS;
    a->atelier_timer = 120.0f;
    a->gen_engine = 0;
    snprintf(a->gen_seed_text, sizeof(a->gen_seed_text), "-1");
    a->pro_shader = 0;
    a->pro_cascade = true;
    a->pro_diff = false;
    a->pro_az = 35.0f;
    a->pro_el = 25.0f;
    a->pro_int = 1.0f;
    a->pro_yaw = 0.0f;
    a->pro_pitch = 0.0f;
    a->pro_zoom = 1.0f;
    app_boot_mark("TRAINING_BEGIN");
    a->training_ok = photo_training_load(&a->training);
    app_boot_mark("TRAINING_OK");
    app_boot_mark("AESTHETIC_BEGIN");
    a->aesthetic_ok = aesthetic_load(&a->aesthetic, NULL);
    app_boot_mark("AESTHETIC_OK");
    app_boot_mark("POSE_DB_BEGIN");
    pose_db_load(&a->poses, NULL);
    app_boot_mark("POSE_DB_OK");
    a->pose_drag = -1;
    a->tab = 0;
    a->now = plat_now();
    a->rng = (uint32_t)(a->now * 1000.0) ^ 0x9E3779B9u;
    app_boot_mark("DONE");
    return true;
}

void app_free(App *a) {
    if (!a) return;
    char_save(&a->ch, NULL);
    if (a->ref.path[0] && strcmp(a->ref.path, "(ejemplo)") != 0)
        photo_save_meta(&a->ref, "referencia.txt");
    photo_free(&a->ref);
    if (a->atelier_img.rgba) image_free(&a->atelier_img);
    h3d_free_mesh(&a->mesh3d);
    font_free(&a->font);
    free(a);
}

void app_resize(App *a, int w_px, int h_px, float dens) {
    if (!a) return;
    if (dens < 0.5f) dens = 1.0f;
    a->wpx = w_px;
    a->hpx = h_px;
    a->dens = dens;
    a->wdp = (float)w_px / dens;
    a->hdp = (float)h_px / dens;
    a->ui.dens = dens;
    a->ui.w = a->wdp;
    a->ui.h = a->hdp;
    a->desktop = a->wdp >= 940.0f;
}

Ui *app_ui(App *a) { return &a->ui; }
Font *app_font(App *a) { return &a->font; }

static void compute_layout(App *a) {
    float pad = a->desktop ? 20.0f : 12.0f;
    a->content.x = pad;
    /* Módulos conserva su propia fila de áreas de trabajo; el resto de
     * pantallas usa solo la barra de menús, sin la antigua fila duplicada. */
    a->content.y = menu_top_height() +
                   (a->screen == SC_MODULES ? MENU_OPT_H : 0.0f) +
                   pad * 0.7f;
    a->content.w = a->wdp - pad * 2.0f;
    a->content.h = a->hdp - a->content.y - MENU_STATUS_H - pad * 0.5f;
    if (a->content.w < 100.0f) a->content.w = 100.0f;
    if (a->content.h < 100.0f) a->content.h = 100.0f;
}

/* --- Navegación ---------------------------------------------------------- */

void app_go(App *a, Screen s) {
    if (!a) return;
    if (a->menu_open >= 0) menu_close(a);
    a->screen = s;
    if (s == SC_REVIEW) a->review_dressed = false;
    a->scroll = 0.0f;
    a->scroll_max = 0.0f;
    a->ui.focus = 0;
    a->ui.edit_char = 0;
    a->ui.edit_key = 0;
    a->ui.edit_len = 0;
}

bool app_back(App *a) {
    if (!a) return false;
    if (a->sheet_t > 0.0f) {
        a->sheet_t = 0.0f;
        return true;
    }
    if (a->screen == SC_LESSON) {
        app_go(a, SC_METHOD);
        return true;
    }
    if (a->screen == SC_PRO) {
        app_go(a, SC_STUDIO);
        return true;
    }
    if (a->screen == SC_LIBRARY) {
        app_go(a, SC_PHOTO);
        return true;
    }
    if (a->screen == SC_VARIANTS) {
        app_go(a, SC_GALLERY);
        return true;
    }
    if (a->screen == SC_POSES) {
        app_go(a, SC_PHOTO);
        return true;
    }
    if (a->screen == SC_AI) {
        app_go(a, SC_STUDIO);
        return true;
    }
    if (a->screen == SC_3D) {
        app_go(a, SC_STUDIO);
        return true;
    }
    if (a->screen == SC_SEARCH) {
        app_go(a, SC_PHOTO);
        return true;
    }
    if (a->screen == SC_MODULES) {
        app_go(a, SC_HOME);
        return true;
    }
    if (a->screen != SC_STUDIO) {
        app_go(a, SC_STUDIO);
        return true;
    }
    return false;
}

void app_toast(App *a, const char *msg) {
    if (!a || !msg) return;
    snprintf(a->toast, sizeof(a->toast), "%s", msg);
    a->toast_t = 2.8f;
}

void app_open_lesson(App *a, int index) {
    a->lesson = index;
    app_go(a, SC_LESSON);
}

void app_randomize(App *a) {
    uint32_t s = a->rng ? a->rng : 1u;
    char_random(&a->ch, &s);
    a->rng = s;
    app_toast(a, "Personaje aleatorio");
}

static uint32_t char_hash(const CharSpec *c) {
    const unsigned char *p = (const unsigned char *)c;
    uint32_t h = 2166136261u;
    for (size_t i = 0; i < sizeof(CharSpec); i++) {
        h ^= p[i];
        h *= 16777619u;
    }
    return h;
}

static void history_reset(App *a) {
    a->hist_n = 1;
    a->hist_pos = 0;
    a->history[0] = a->ch;
    a->hist_hash = char_hash(&a->ch);
    a->autosave_t = 0.0f;
    a->autosave_dirty = false;
    a->hist_t = 0.0f;
}

void app_undo(App *a) {
    if (!a || a->hist_pos <= 0) return;
    a->hist_pos--;
    a->ch = a->history[a->hist_pos];
    a->hist_hash = char_hash(&a->ch);
    a->autosave_dirty = true;
    a->autosave_t = 0.0f;
    app_toast(a, "Deshecho");
}

void app_redo(App *a) {
    if (!a || a->hist_pos + 1 >= a->hist_n) return;
    a->hist_pos++;
    a->ch = a->history[a->hist_pos];
    a->hist_hash = char_hash(&a->ch);
    a->autosave_dirty = true;
    a->autosave_t = 0.0f;
    app_toast(a, "Rehecho");
}

static void history_poll(App *a, float dt) {
    a->hist_t += dt;
    uint32_t h = char_hash(&a->ch);
    if (h != a->hist_hash && (a->hist_t > 0.18f || a->hist_n == 0)) {
        if (a->hist_pos + 1 < a->hist_n) a->hist_n = a->hist_pos + 1;
        if (a->hist_n >= APP_HISTORY) {
            memmove(&a->history[0], &a->history[1],
                    sizeof(CharSpec) * (APP_HISTORY - 1));
            a->hist_n = APP_HISTORY - 1;
        }
        a->history[a->hist_n++] = a->ch;
        a->hist_pos = a->hist_n - 1;
        a->hist_hash = h;
        a->hist_t = 0.0f;
        a->autosave_dirty = true;
        a->autosave_t = 0.0f;
    }
    a->autosave_t += dt;
    if (a->autosave_dirty && a->autosave_t > 2.0f) {
        char_save(&a->ch, NULL);
        a->autosave_dirty = false;
        a->autosave_t = 0.0f;
    }
}

void app_save_character(App *a) {
    if (char_save(&a->ch, NULL))
        app_toast(a, "Personaje guardado");
    else
        app_toast(a, "No se pudo guardar");
}

void app_request_sheet(App *a) {
    a->export_now = true;
}

void app_use_character(App *a, const CharSpec *c) {
    if (!a || !c) return;
    a->ch = *c;
    char_validate(&a->ch);
    a->figure_pref = a->ch.body == BODY_MASC ? FIGURE_MASCULINA
                     : a->ch.body == BODY_FEM ? FIGURE_FEMENINA
                                              : FIGURE_NEUTRA;
    app_go(a, SC_STUDIO);
    app_toast(a, "Personaje cargado en el estudio");
}

void app_update(App *a, float dt) {
    if (!a) return;
    if (dt < 0.0f) dt = 0.0f;
    if (dt > 0.25f) dt = 0.25f;
    a->now += (double)dt;
    if (!a->splash_done) {
        a->splash_t += dt;
        if (a->splash_t >= 1.8f) a->splash_done = true;
    }
    if (a->ai_waiting) {
        a->ai_elapsed += dt;
        char image[512];
        if (read_image_result(image, sizeof(image))) {
            a->ai_waiting = false;
            if (photo_load(&a->ref, image)) {
                app_go(a, SC_PHOTO);
                app_toast(a, "Referencia 2D lista");
            }
            snprintf(a->ai_log, sizeof(a->ai_log), "Generado: %s", image);
        } else if (a->ai_elapsed > 900.0f) {
            a->ai_waiting = false;
            snprintf(a->ai_log, sizeof(a->ai_log),
                     "Tiempo agotado; ComfyUI puede seguir en cola.");
        }
    }
    if (a->onnx_waiting) {
        a->onnx_elapsed += dt;
        char image[512];
        if (read_onnx_result(image, sizeof(image))) {
            a->onnx_waiting = false;
            if (photo_load(&a->ref, image)) {
                app_go(a, SC_PHOTO);
                app_toast(a, "Avatar ONNX listo");
            }
            snprintf(a->ai_log, sizeof(a->ai_log), "ONNX: %s", image);
        } else if (a->onnx_elapsed > 90.0f) {
            a->onnx_waiting = false;
            snprintf(a->ai_log, sizeof(a->ai_log),
                     "ONNX: tiempo agotado o error; revisa run.log");
        }
    }
    history_poll(a, dt);
    if (a->atelier_timer_run && a->atelier_timer > 0.0f) {
        a->atelier_timer -= dt;
        if (a->atelier_timer < 0.0f) a->atelier_timer = 0.0f;
    }
    if (a->screen == SC_AVATAR2D) {
        A2D_Inputs in = { 0 };
        if (a->av2d_mode == 1 || a->av2d_mode == 2) in.move_x = 1.0f;
        in.is_running = a->av2d_mode == 2;
        in.wave_active = a->av2d_mode == 3;
        if (a->av2d_mode == 4)
            in.mouth_open = 0.5f + 0.5f * sinf((float)a->now * 8.0f);
        in.look_active = true;
        in.look_target = (A2D_Vec2){ 24.0f, -90.0f };
        avatar2d_update(&a->av2d, &in, dt);
        a->av2d.x = 0.0f;
        a->av2d.y = 0.0f;
        a->av2d.ground_y = 0.0f;
        a->av2d.on_ground = true;
    }
    /* Fusión: el acabado elegido en el Estudio también manda en Pro. */
    if (a->pro_cascade && a->pro_mode != 2 && a->ch.shading >= 0 &&
        a->ch.shading <= 3)
        a->pro_shader = a->ch.shading;
    if (a->toast_t > 0.0f) a->toast_t -= dt;
    if (a->sheet_t > 0.0f) {
        a->sheet_t -= dt;
        if (a->sheet_t <= 0.0f) a->sheet_saved = false;
    }
    if (a->export_now) {
        a->export_now = false;
        a->sheet_t = 2.8f;
        a->sheet_saved = false;
    }
}

/* --- Dibujo -------------------------------------------------------------- */

static void app_draw_splash(App *a) {
    if (!a || a->splash_done) return;
    Ui *u = &a->ui;
    float cx = a->wdp * 0.5f, cy = a->hdp * 0.5f;
    ui_rect_fill(u, ui_rect(0, 0, a->wdp, a->hdp), 0x0B0D12FFu);
    brand_logo(u, cx - 48.0f, cy - 120.0f, 96.0f, C_ACCENT, 0x15120AFFu);
    ui_text_w(u, 0, cy - 8.0f, a->wdp, 26.0f, FONT_SEMIBOLD, C_TEXT, 1,
              BRAND_NAME);
    ui_text_w(u, 0, cy + 26.0f, a->wdp, 11.5f, FONT_REGULAR, C_MUTED, 1,
              "Taller de personajes · 2D y 3D");
    float progress = a->splash_t / 1.8f;
    if (progress > 1.0f) progress = 1.0f;
    UiRect bar = ui_rect(cx - 110.0f, cy + 74.0f, 220.0f, 3.0f);
    ui_rrect(u, bar, 2.0f, C_SURF3);
    ui_rrect(u, ui_rect(bar.x, bar.y, bar.w * progress, bar.h), 2.0f, C_ACCENT);
    ui_text_w(u, 0, a->hdp - 42.0f, a->wdp, 9.5f, FONT_REGULAR, C_DIM, 1,
              "sin red · sin cuentas · todo en el equipo");
}

void app_render(App *a) {
    if (!a) return;
    compute_layout(a);
    Ui *u = &a->ui;
    ui_frame_begin(u, u->mx, u->my, a->mouse_down, u->wheel, a->now);
    /* gfx_begin ya limpia con C_BG en la app; sólo hace falta cubrir el fondo
     * cuando otro renderizador (preview/tests) usa un color de limpieza
     * distinto. Así se evita pintar dos veces 1,5 M de píxeles por fotograma. */
    if (gfx_get_clear_color() != C_BG)
        ui_rect_fill(u, ui_rect(0, 0, a->wdp, a->hdp), C_BG);
    menu_begin(a);

    if (a->sheet_t > 0.0f) {
        scr_sheet(a);
        if (!a->sheet_saved) {
            ui_flush();
            int pw = 0, ph = 0;
            const uint32_t *px = gfx_soft_pixels(&pw, &ph);
            bool ok = false;
            const char *fname = a->turnaround ? "ATS_turnaround.png"
                                : a->transparent_sheet
                                    ? "ATS_ficha_alpha.png"
                                    : "ATS_ficha.png";
            if (px && a->transparent_sheet)
                ok = export_png_keyed(fname, px, pw, ph, C_PAPER, 26);
            else if (px)
                ok = export_png(fname, px, pw, ph);
            if (ok) {
                a->sheet_saved = true;
                app_toast(a, "Lámina exportada junto al programa");
            } else {
                a->sheet_saved = true;
                app_toast(a, "No se pudo exportar la lámina");
            }
            a->transparent_sheet = false;
            a->turnaround = false;
        }
    } else {
        switch (a->screen) {
            case SC_STUDIO: scr_studio(a); break;
            case SC_PRO: scr_pro(a); break;
            case SC_GALLERY: scr_gallery(a); break;
            case SC_DIVERSITY: scr_diversity(a); break;
            case SC_PHOTO: scr_photo(a); break;
            case SC_LIBRARY: scr_library(a); break;
            case SC_SEARCH: scr_search(a); break;
            case SC_VARIANTS: scr_variants(a); break;
            case SC_POSES: scr_poses(a); break;
            case SC_AI: scr_ai(a); break;
            case SC_3D: scr_3d(a); break;
            case SC_AVATAR2D: scr_avatar2d(a); break;
            case SC_ATELIER: scr_atelier(a); break;
            case SC_REVIEW: scr_review(a); break;
            case SC_CATALOG: scr_catalog(a); break;
            case SC_METHOD: scr_method(a); break;
            case SC_LESSON: scr_lesson(a); break;
            case SC_ABOUT: scr_about(a); break;
            case SC_CHAR3D: scr_char3d(a); break;
            case SC_HOME: scr_home(a); break;
            case SC_MODULES: scr_modules(a); break;
        }
    }

    if (a->toast_t > 0.0f) {
        float alpha = clampf(a->toast_t < 0.45f ? a->toast_t / 0.45f : 1.0f, 0, 1);
        float tw = ui_measure(u, 13.0f, FONT_SEMIBOLD, a->toast) + 34.0f;
        float y = a->hdp - (a->desktop ? 48.0f : 84.0f);
        UiRect r = ui_rect((a->wdp - tw) * 0.5f, y, tw, 38.0f);
        ui_rrect(u, r, 19.0f, ui_alpha(C_SURF3, 0.97f * alpha));
        ui_rrect_outline(u, r, 19.0f, 1.0f, ui_alpha(C_ACCENT, 0.35f * alpha));
        ui_text_w(u, r.x, r.y + 10.0f, r.w, 13.0f, FONT_SEMIBOLD,
                  ui_alpha(C_TEXT, alpha), 1, a->toast);
    }

    menu_end(a);
    app_draw_splash(a);

    ui_frame_end(u);
    u->wheel = 0.0f;
}

/* --- Entrada ------------------------------------------------------------- */

void app_input_down(App *a, float x_px, float y_px) {
    if (!a) return;
    if (!a->splash_done) {
        a->splash_done = true;
        return;
    }
    a->ui.mx = x_px / a->dens;
    a->ui.my = y_px / a->dens;
    a->mouse_down = true;
    a->dragging = false;
    a->drag_y = a->ui.my;
}

void app_input_move(App *a, float x_px, float y_px) {
    if (!a) return;
    a->ui.mx = x_px / a->dens;
    a->ui.my = y_px / a->dens;
    if (a->mouse_down) {
        float dy = a->ui.my - a->drag_y;
        if (!a->dragging && fabsf(dy) > 16.0f && a->ui.active == 0) {
            a->dragging = true;
            a->drag_scroll = a->scroll;
            a->drag_y = a->ui.my;
        }
        if (a->dragging) {
            a->scroll = clampf(a->drag_scroll - (a->ui.my - a->drag_y), 0.0f,
                               a->scroll_max);
        }
    }
}

void app_input_up(App *a, float x_px, float y_px) {
    if (!a) return;
    a->ui.mx = x_px / a->dens;
    a->ui.my = y_px / a->dens;
    a->mouse_down = false;
    a->dragging = false;
}

void app_input_wheel(App *a, float dy) {
    if (!a) return;
    a->scroll = clampf(a->scroll + dy * 0.7f, 0.0f, a->scroll_max);
}

void app_char(App *a, int ch) {
    if (!a || !a->ui.focus) return;
    /* Retroceso llega como WM_KEYDOWN (-8) y WM_CHAR (8). app_key ya encoló
     * el código de edición; ignorar el duplicado evita borrar dos caracteres. */
    if (ch == 8) return;
    if (a->ui.edit_len < (int)(sizeof(a->ui.edit_buf) /
                               sizeof(a->ui.edit_buf[0])))
        a->ui.edit_buf[a->ui.edit_len++] = ch;
}

static float mixf(float a, float b, float t) { return a + (b - a) * t; }

void app_apply_aesthetic(App *a) {
    if (!a || !a->aesthetic_ok) return;
    aesthetic_apply(&a->aesthetic, &a->ch, &a->pro_az, &a->pro_el,
                    &a->pro_int);
    a->pro_shader = a->ch.shading;
    app_toast(a, "Estética del lote aplicada");
}

bool app_apply_ref_style(App *a, const char *image_path) {
    if (!a || !image_path || !image_path[0]) return false;
    RefStyle st;
    if (!ref_style_load(image_path, &st)) {
        app_toast(a, "Esa imagen no tiene ficha .style de Nekos");
        return false;
    }
    ref_style_apply(&st, &a->ch);
    ref_style_apply_avatar2d(&st, &a->av2d.profile);
    PhotoRef tmp;
    photo_init(&tmp);
    if (photo_load(&tmp, image_path)) {
        if (photo_detect_people(&tmp) <= 0) photo_auto_joints(&tmp);
        photo_analyze(&tmp);
        if (tmp.an.heads > 4.5f) {
            ref_style_apply_geometry(&tmp.an, &a->ch);
            float hs = 7.5f / tmp.an.heads;
            if (hs < 0.80f) hs = 0.80f;
            if (hs > 1.30f) hs = 1.30f;
            a->av2d.profile.head_scale = hs;
            float tw = tmp.an.shoulder_hip / 1.20f;
            if (tw < 0.80f) tw = 0.80f;
            if (tw > 1.30f) tw = 1.30f;
            a->av2d.profile.torso_width = tw;
            snprintf(a->ai_log, sizeof(a->ai_log),
                     "Look %s: %.1f cabezas · hombro/cadera %.2f · cintura %.2f",
                     st.artist[0] ? st.artist : "Nekos", (double)tmp.an.heads,
                     (double)tmp.an.shoulder_hip, (double)tmp.an.waist_hip);
        }
    }
    photo_free(&tmp);
    a->figure_pref = a->ch.body == BODY_FEM ? FIGURE_FEMENINA
                     : a->ch.body == BODY_MASC ? FIGURE_MASCULINA
                                               : FIGURE_NEUTRA;
    a->autosave_dirty = true;
    a->tab = 0;
    app_go(a, SC_STUDIO);
    app_toast(a, "Look de referencia aplicado");
    return true;
}

static bool write_job(const char *path, const char *text) {
    FILE *f = fopen(path, "wb");
    if (!f) return false;
    bool ok = fwrite(text, 1, strlen(text), f) == strlen(text);
    fclose(f);
    return ok;
}

static bool read_result_file(const char *file, char *out, size_t cap) {
    FILE *f = fopen(file, "rb");
    if (!f) return false;
    char text[2048];
    size_t n = fread(text, 1, sizeof(text) - 1, f);
    text[n] = 0;
    fclose(f);
    const char *p = strstr(text, "\"image\"");
    if (!p) return false;
    p = strchr(p, ':');
    if (!p) return false;
    p = strchr(p, '"');
    if (!p) return false;
    p++;
    const char *e = strchr(p, '"');
    if (!e) return false;
    size_t len = (size_t)(e - p);
    if (len >= cap) len = cap - 1;
    memcpy(out, p, len);
    out[len] = 0;
    return len > 0;
}

static bool read_image_result(char *out, size_t cap) {
    return read_result_file(
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\jobs\\2d_result.json", out, cap);
}

static bool read_onnx_result(char *out, size_t cap) {
    return read_result_file(
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\jobs\\onnx_result.json", out, cap);
}

static void json_escape(const char *in, char *out, size_t cap) {
    if (!out || cap == 0) return;
    size_t n = 0;
    for (const unsigned char *p = (const unsigned char *)in; p && *p; p++) {
        if (n + 2 >= cap) break;
        if (*p == '"' || *p == '\\') {
            out[n++] = '\\';
            out[n++] = (char)*p;
        } else if (*p == '\n') {
            out[n++] = '\\';
            out[n++] = 'n';
        } else if (*p == '\r') {
            out[n++] = '\\';
            out[n++] = 'r';
        } else if (*p == '\t') {
            out[n++] = '\\';
            out[n++] = 't';
        } else if (*p < 0x20) {
            continue;
        } else {
            out[n++] = (char)*p;
        }
    }
    out[n] = 0;
}

bool app_generate_fast(App *a) {
    if (!a) return false;
    double t0 = plat_now();
    char_apply_pose(&a->ch, a->gen_pose);
    int n = fastgen_apply(a->gen_extra, &a->ch);
    if (n == 0 && !a->gen_extra[0]) {
        a->rng = a->rng * 1664525u + 1013904223u;
        char_random(&a->ch, &a->rng);
        snprintf(a->ai_log, sizeof(a->ai_log),
                 "Motor ligero: sin descripción; personaje aleatorio");
    } else {
        snprintf(a->ai_log, sizeof(a->ai_log),
                 "Motor ligero: %.1f ms · %d señales · %s/%s",
                 (plat_now() - t0) * 1000.0, n, char_style_name(a->ch.style),
                 char_outfit_name(a->ch.outfit));
    }
    a->autosave_dirty = true;
    app_toast(a, "Avatar generado con motor ligero");
    return true;
}

bool app_generate_onnx(App *a) {
    if (!a) return false;
    char out[1024], job[4096];
    unsigned long long tick = (unsigned long long)(plat_now() * 1000.0);
    snprintf(out, sizeof(out),
             "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
             "default-workspace\\refs_privadas\\generado\\onnx_%llu.png",
             tick);
    char esc_prompt[1200], esc_out[1400];
    json_escape(a->gen_extra, esc_prompt, sizeof(esc_prompt));
    json_escape(out, esc_out, sizeof(esc_out));
    snprintf(job, sizeof(job), "{\"prompt\":\"%s\",\"out\":\"%s\"}",
             esc_prompt, esc_out);
    const char *job_path =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\onnx_job.json";
    if (!write_job(job_path, job)) {
        app_toast(a, "No se pudo escribir el job ONNX");
        return false;
    }
    remove("C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
           "default-workspace\\refs_privadas\\jobs\\onnx_result.json");
    if (!plat_start_tool("tools\\onnx_engine.py --job refs_privadas\\onnx_job.json")) {
        app_toast(a, "No se pudo lanzar el motor ONNX");
        return false;
    }
    a->onnx_waiting = true;
    a->onnx_elapsed = 0.0f;
    snprintf(a->ai_log, sizeof(a->ai_log),
             "ONNX: renderizando base y aplicando AnimeGANv2…");
    app_toast(a, "ONNX trabajando en segundo plano");
    return true;
}

bool app_generate_2d(App *a) {
    if (!a) return false;
    TagPrompt tp;
    tags_build(&a->ch, a->gen_level, a->gen_pose, &tp);

    char positive[1600], negative[900];
    snprintf(positive, sizeof(positive), "%s%s%s", tp.positive,
             a->gen_extra[0] ? ", " : "", a->gen_extra);
    snprintf(negative, sizeof(negative), "%s%s%s", tp.negative,
             a->gen_negative[0] ? ", " : "", a->gen_negative);

    int w = 512, h = 768;
    if (a->gen_size == 1) { w = 768; h = 1152; }
    else if (a->gen_size >= 2) { w = 832; h = 1216; }
    int seed = a->gen_seed;
    if (a->gen_seed_text[0]) seed = atoi(a->gen_seed_text);

    char esc_pos[3200], esc_neg[1800], esc_ckpt[200];
    json_escape(positive, esc_pos, sizeof(esc_pos));
    json_escape(negative, esc_neg, sizeof(esc_neg));
    json_escape(a->gen_checkpoint, esc_ckpt, sizeof(esc_ckpt));

    char job[6000];
    snprintf(job, sizeof(job),
             "{\"prompt\":\"%s\",\"negative\":\"%s\",\"width\":%d,"
             "\"height\":%d,\"steps\":%d,\"cfg\":%.2f,\"seed\":%d,"
             "\"checkpoint\":\"%s\",\"timeout\":900}",
             esc_pos, esc_neg, w, h, (int)(a->gen_steps + 0.5f),
             (double)a->gen_cfg, seed, esc_ckpt);
    const char *job_path =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\2d_job.json";
    if (!write_job(job_path, job)) {
        snprintf(a->ai_log, sizeof(a->ai_log), "No se pudo escribir el job");
        return false;
    }
    remove("C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
           "default-workspace\\refs_privadas\\jobs\\2d_result.json");
    if (!plat_start_tool("tools\\comfy_bridge.py --job refs_privadas\\2d_job.json")) {
        snprintf(a->ai_log, sizeof(a->ai_log),
                 "ComfyUI no disponible en 127.0.0.1:8188");
        app_toast(a, "ComfyUI no disponible");
        return false;
    }
    a->ai_waiting = true;
    a->ai_elapsed = 0.0f;
    snprintf(a->ai_log, sizeof(a->ai_log),
             "Generando %dx%d, %d pasos, pose %s…", w, h,
             (int)(a->gen_steps + 0.5f), char_pose_name(a->gen_pose));
    app_toast(a, "Generación 2D en curso");
    return true;
}

bool app_export_3d(App *a) {
    if (!a) return false;
    char job[1024];
    snprintf(job, sizeof(job),
             "{\"name\":\"%s\",\"heads\":%.2f,\"shoulder\":%.3f,"
             "\"waist\":%.3f,\"build\":%.3f,\"style\":\"%s\",\"body\":\"%s\","
             "\"skin\":\"%s\",\"hair\":\"%s\",\"outfit\":\"%s\","
             "\"palette\":\"%s\",\"height_m\":%.2f}",
             a->ch.name, (double)a->ch.heads, (double)a->ch.shoulder,
             (double)a->ch.waist, (double)a->ch.build,
             char_style_name(a->ch.style), char_body_name(a->ch.body),
             char_skin_name(a->ch.skin), char_hair_name(a->ch.hair),
             char_outfit_name(a->ch.outfit), char_palette_name(a->ch.palette),
             (double)(0.24f * a->ch.heads));
    const char *job_path =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\3d_job.json";
    if (!write_job(job_path, job)) return false;
    bool ok = plat_run_tool(
        "tools\\makehuman_bridge.py --job refs_privadas\\3d_job.json");
    if (!ok) {
        snprintf(a->ai_log, sizeof(a->ai_log), "No se pudo exportar el 3D");
        return false;
    }
    const char *res =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
        "default-workspace\\refs_privadas\\3d\\";
    snprintf(a->ai_log, sizeof(a->ai_log),
             "Paquete 3D generado en ..\\refs_privadas\\3d\\%s", a->ch.name);
    plat_open_folder(res);
    app_toast(a, "Paquete 3D generado");
    return true;
}

bool app_build_3d(App *a) {
    if (!a || !a->ref.img.rgba || a->ref.img.w <= 0 || a->ref.img.h <= 0) {
        app_toast(a, "Carga una foto en Referencia primero");
        return false;
    }
    Image copy;
    copy.w = a->ref.img.w;
    copy.h = a->ref.img.h;
    copy.rgba = (uint8_t *)malloc((size_t)copy.w * copy.h * 4);
    if (!copy.rgba) return false;
    memcpy(copy.rgba, a->ref.img.rgba, (size_t)copy.w * copy.h * 4);
    image_downscale(&copy, 480);

    size_t n = (size_t)copy.w * copy.h;
    uint8_t *rgb = (uint8_t *)malloc(n * 3);
    if (!rgb) {
        image_free(&copy);
        return false;
    }
    unsigned long sr = 0, sg = 0, sb = 0;
    int samples = 0;
    int bw = copy.w < 12 ? copy.w : 12;
    int bh = copy.h < 12 ? copy.h : 12;
    const int ox[4] = { 0, copy.w - bw, 0, copy.w - bw };
    const int oy[4] = { 0, 0, copy.h - bh, copy.h - bh };
    for (int k = 0; k < 4; ++k) {
        for (int y = 0; y < bh; ++y) {
            for (int x = 0; x < bw; ++x) {
                size_t p = ((size_t)(oy[k] + y) * copy.w + (ox[k] + x)) * 4;
                sr += copy.rgba[p];
                sg += copy.rgba[p + 1];
                sb += copy.rgba[p + 2];
                samples++;
            }
        }
    }
    for (size_t i = 0; i < n; ++i) {
        rgb[i * 3 + 0] = copy.rgba[i * 4 + 0];
        rgb[i * 3 + 1] = copy.rgba[i * 4 + 1];
        rgb[i * 3 + 2] = copy.rgba[i * 4 + 2];
    }
    H3D_Image img = { copy.w, copy.h, rgb };
    H3D_Config cfg = h3d_default_config();
    cfg.downsample = 2;
    cfg.color_threshold = 34.0f;
    if (samples > 0) {
        cfg.bg_r = (uint8_t)(sr / (unsigned long)samples);
        cfg.bg_g = (uint8_t)(sg / (unsigned long)samples);
        cfg.bg_b = (uint8_t)(sb / (unsigned long)samples);
    }
    h3d_free_mesh(&a->mesh3d);
    int rc = h3d_reconstruct(&img, &cfg, &a->mesh3d);
    free(rgb);
    image_free(&copy);
    if (rc != 0 || a->mesh3d.vertex_count == 0) {
        a->mesh3d_ok = false;
        app_toast(a, "No se pudo reconstruir la malla");
        return false;
    }
    a->mesh3d_ok = true;
    app_toast(a, "Malla 3D reconstruida");
    return true;
}

bool app_export_mesh3d(App *a) {
    if (!a) return false;
    if (!a->mesh3d_ok && !app_build_3d(a)) return false;
    if (!h3d_export_obj(&a->mesh3d, "ATS_mesh.obj")) {
        app_toast(a, "No se pudo escribir ATS_mesh.obj");
        return false;
    }
    app_toast(a, "Malla exportada: ATS_mesh.obj");
    return true;
}

void app_quit(App *a) {
    if (a) a->quit = true;
}

bool app_use_generated(App *a, const char *path, bool apply) {
    if (!a || !path || !path[0]) return false;
    if (!photo_load(&a->ref, path)) {
        snprintf(a->ai_log, sizeof(a->ai_log),
                 "No se pudo cargar la imagen generada");
        app_toast(a, "Imagen generada inválida");
        return false;
    }
    if (apply) {
        int n = photo_detect_people(&a->ref);
        if (n <= 0) photo_auto_joints(&a->ref);
        photo_analyze(&a->ref);
        photo_apply(&a->ref, &a->ch);
        app_go(a, SC_STUDIO);
        app_toast(a, "Avatar generado aplicado");
    } else {
        app_go(a, SC_PHOTO);
        app_toast(a, "Avatar generado cargado en Foto");
    }
    snprintf(a->ai_log, sizeof(a->ai_log), "Avatar: %s", path);
    return true;
}

static void pipe_add(App *a, const char *fmt, ...) {
    size_t used = strlen(a->pipe_log);
    if (used >= sizeof(a->pipe_log) - 2) return;
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(a->pipe_log + used, sizeof(a->pipe_log) - used, fmt, ap);
    va_end(ap);
    size_t n = strlen(a->pipe_log);
    if (n + 1 < sizeof(a->pipe_log)) {
        a->pipe_log[n] = '\n';
        a->pipe_log[n + 1] = 0;
    }
}

void app_pipeline(App *a) {
    if (!a) return;
    a->pipe_log[0] = 0;
    a->pipe_done = false;
    if (!a->ref.img.rgba || !a->ref.path[0]) {
        app_toast(a, "Abre una foto antes de procesar");
        return;
    }

    /* 1. Detección. */
    int n = photo_detect_people(&a->ref);
    if (n <= 0 && photo_auto_joints(&a->ref)) {
        photo_analyze(&a->ref);
        n = a->ref.npeople;
    }
    pipe_add(a, "1/4 Detección: %d persona(s), encuadre %s", n,
             a->ref.frame == PHOTO_FRAME_FULL ? "completo" : "detalle");

    /* 2. Revisión automática. */
    int pending = 0;
    for (int i = 0; i < a->ref.npeople; i++) {
        PhotoPerson *q = &a->ref.people[i];
        q->reviewed = q->confidence >= 0.55f;
        if (!q->reviewed) pending++;
    }
    pipe_add(a, "2/4 Revisión: %d pendiente(s)", pending);

    /* 3. Entrenamiento del detector y aplicación al avatar. */
    bool saved = a->ref.npeople > 0 &&
                 photo_save_correction(&a->ref, a->photo_desc);
    int model = photo_rebuild_model();
    if (a->ref.npeople > 0) photo_apply(&a->ref, &a->ch);
    pipe_add(a, "3/4 Entrenamiento: %s, %d muestra(s)",
             saved ? "ok" : "sin muestra", model);

    /* 4. Volcado a la base de datos. */
    const char *bn = strrchr(a->ref.path, '\\');
    const char *bn2 = strrchr(a->ref.path, '/');
    if (bn2 && (!bn || bn2 > bn)) bn = bn2;
    bn = bn ? bn + 1 : a->ref.path;
    char pname[48];
    snprintf(pname, sizeof(pname), "Auto %.24s", bn);
    bool pose_ok = a->ref.npeople > 0 &&
                   pose_db_capture(&a->poses, &a->ref, a->ref.person, pname);
    if (pose_ok) pose_db_save(&a->poses, NULL);
    bool measures = photo_save_measures(&a->ref, &a->ch, "medidas.csv");
    bool meta = photo_save_meta(&a->ref, "pose_meta.txt");
    pipe_add(a, "4/4 Base: pose %s, medidas %s, meta %s",
             pose_ok ? "ok" : "no", measures ? "ok" : "no",
             meta ? "ok" : "no");

    a->pipe_done = true;
    app_toast(a, "Proceso completo");
}

void app_apply_global(App *a, CharSpec *c) {
    if (!a || !c || !a->pro_cascade || c == &a->ch) return;
    /* El acabado del Estudio Pro se comparte con galería y variedad. */
    c->shading = a->ch.shading;
    if (!a->training_ok) return;
    CharSpec learned = *c;
    photo_apply_training(&a->training, &learned);
    /* Mezcla suave: conserva la identidad del arquetipo. */
    c->heads = mixf(c->heads, learned.heads, 0.45f);
    c->build = mixf(c->build, learned.build, 0.35f);
    c->shoulder = mixf(c->shoulder, learned.shoulder, 0.35f);
    c->waist = mixf(c->waist, learned.waist, 0.35f);
    c->hip = mixf(c->hip, learned.hip, 0.35f);
    c->chest = mixf(c->chest, learned.chest, 0.35f);
    char_validate(c);
}

void app_key(App *a, int key) {
    if (!a) return;
    if (!a->splash_done) {
        a->splash_done = true;
        return;
    }
    /* Un campo de texto enfocado tiene prioridad sobre atajos y menús.
     * Antes se consultaba menu_key primero: con un menú desplegado (por
     * ejemplo Inicio tras un clic/Alt) todas las letras se consumían allí y el
     * usuario no podía escribir. Escape sale del campo; Alt/F10 no abren menús
     * mientras se edita. Sin foco, los atajos conservan su comportamiento. */
    if (a->ui.focus) {
        if (key == 27) {
            a->ui.focus = 0;
            return;
        }
        /* Teclas de edición: entran como códigos negativos al campo. */
        if (key == 8 || key == 46 || key == 37 || key == 39 || key == 36 ||
            key == 35) {
            if (a->ui.edit_len <
                (int)(sizeof(a->ui.edit_buf) / sizeof(a->ui.edit_buf[0])))
                a->ui.edit_buf[a->ui.edit_len++] = -key;
        }
        return;
    }
    if (menu_key(a, key)) return;
    if (key == 27) {
        app_back(a);
    } else if (key == 'r' || key == 'R') {
        app_randomize(a);
    } else if (key == 's' || key == 'S') {
        app_save_character(a);
    } else if (key == 'e' || key == 'E') {
        app_request_sheet(a);
    } else if (key == 'f' || key == 'F') {
        app_go(a, SC_PHOTO);
    } else if (key == 'g' || key == 'G') {
        app_go(a, SC_GALLERY);
    } else if (key == 'p' || key == 'P') {
        app_go(a, SC_PRO);
    } else if (key == 'm' || key == 'M') {
        app_go(a, SC_METHOD);
    } else if (key == 'l' || key == 'L') {
        app_go(a, SC_VARIANTS);
    } else if (key == 'v' || key == 'V') {
        app_go(a, SC_DIVERSITY);
    } else if (key == 'z' || key == 'Z') {
        app_undo(a);
    } else if (key == 'y' || key == 'Y') {
        app_redo(a);
    } else if (key >= '1' && key <= '5') {
        a->tab = key - '1';
        app_go(a, SC_STUDIO);
    }
}

/* --- Capturas ------------------------------------------------------------ */

void app_render_screen(App *a, const char *name) {
    if (!a || !name) return;
    if (!strcmp(name, "splash")) {
        a->splash_done = false;
        a->splash_t = 0.9f;
        app_draw_splash(a);
        return;
    }
    a->splash_done = true;
    if (!strcmp(name, "studio")) {
        a->screen = SC_STUDIO;
    } else if (!strcmp(name, "pro")) {
        a->screen = SC_PRO;
    } else if (!strcmp(name, "pro2d")) {
        a->screen = SC_PRO;
        a->pro_mode = 0;
    } else if (!strcmp(name, "pro3d")) {
        a->screen = SC_PRO;
        a->pro_mode = 2;
    } else if (!strcmp(name, "probust")) {
        a->screen = SC_PRO;
        a->pro_mode = 1;
    } else if (!strcmp(name, "gallery")) {
        a->screen = SC_GALLERY;
    } else if (!strcmp(name, "diversity")) {
        a->screen = SC_DIVERSITY;
    } else if (!strcmp(name, "photo")) {
        a->screen = SC_PHOTO;
    } else if (!strcmp(name, "photo_multi")) {
        a->screen = SC_PHOTO;
        if (photo_load(&a->ref, "build/multi.bmp"))
            photo_detect_people(&a->ref);
    } else if (!strcmp(name, "photo_portrait")) {
        a->screen = SC_PHOTO;
        if (photo_load_demo(&a->ref)) {
            photo_set_frame(&a->ref, PHOTO_FRAME_PORTRAIT);
            photo_detect_people(&a->ref);
        }
    } else if (!strcmp(name, "photo_lote")) {
        a->screen = SC_PHOTO;
        const char *p =
            "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
            "default-workspace\\refs_privadas\\imagenes\\4543etre.jpg";
        if (photo_load(&a->ref, p)) photo_pose_load_batch(&a->ref, NULL);
    } else if (!strcmp(name, "photo_pipeline")) {
        a->screen = SC_PHOTO;
        if (photo_load_demo(&a->ref)) app_pipeline(a);
    } else if (!strcmp(name, "library")) {
        a->screen = SC_LIBRARY;
    } else if (!strcmp(name, "search")) {
        a->screen = SC_SEARCH;
    } else if (!strcmp(name, "search_scroll")) {
        a->screen = SC_SEARCH;
        a->scroll = 520.0f;
    } else if (!strcmp(name, "variants")) {
        a->screen = SC_VARIANTS;
        a->slots[0] = a->ch;
        a->slot_used[0] = true;
        a->ch.heads = 8.4f;
        a->slots[1] = a->ch;
        a->slot_used[1] = true;
    } else if (!strcmp(name, "poses")) {
        a->screen = SC_POSES;
    } else if (!strcmp(name, "ai")) {
        a->screen = SC_AI;
    } else if (!strcmp(name, "catalog")) {
        a->screen = SC_CATALOG;
    } else if (!strcmp(name, "validacion")) {
        a->screen = SC_REVIEW;
        a->ch = char_style_spec(ST_SHOJO, "Kira");
        a->ch.body = BODY_FEM;
        a->ch.heads = 7.4f;
        a->ch.build = 0.10f;
        a->ch.shoulder = 0.20f;
        a->ch.waist = -0.20f;
        a->ch.hip = 0.15f;
        a->ch.bust = 0.60f;
        a->ch.muscle = 0.50f;
        a->ch.arm_w = 0.10f;
        a->ch.thigh = 0.15f;
        a->ch.calf = 0.10f;
    } else if (strstr(name, "validacion_anime") == name || strstr(name, "validacion_comic") == name ||
               !strcmp(name, "validacion_cortina") || !strcmp(name, "validacion_capas") ||
               !strcmp(name, "validacion_ondas")) {
        a->screen = SC_REVIEW;
        a->review_variant = 2;
        a->review_style = !strcmp(name, "validacion_comic") ? 1 : 0;
        a->review_style = (strstr(name, "validacion_comic") == name) ? 2 : 1;
        a->review_vrm_shape = strstr(name, "_2x") ? 1 : strstr(name, "_4x") ? 2 :
                              strstr(name, "_6x") ? 3 : 0;
        a->review_vrm_waist = strstr(name, "_w2") ? 1 : strstr(name, "_w3") ? 2 :
                              strstr(name, "_w4") ? 3 : 0;
        a->review_hair = 0;
    } else if (!strcmp(name, "anatomia_a") || !strcmp(name, "anatomia_b")) {
        a->screen = SC_STUDIO;
        a->tab = 0;
        a->ch = char_style_spec(ST_SHOJO, "Lúa");
        a->ch.body = BODY_FEM;
        a->ch.outfit = OUTFIT_GI;
        a->ch.base_only = 1;
        a->ch.base = BASE_1920;
        a->ch.heads = 7.4f;
        if (!strcmp(name, "anatomia_b")) {
            a->ch.bust = 0.92f;
            a->ch.muscle = 0.88f;
            a->ch.arm_w = 0.55f;
            a->ch.thigh = 0.55f;
            a->ch.calf = 0.45f;
            a->ch.neck = 0.30f;
            a->ch.shoulder = 0.15f;
            a->ch.waist = -0.10f;
            a->ch.hip = 0.10f;
        } else {
            a->ch.bust = 0.20f;
            a->ch.muscle = 0.15f;
            a->ch.arm_w = -0.20f;
            a->ch.thigh = -0.25f;
            a->ch.calf = -0.20f;
            a->ch.neck = -0.20f;
        }
    } else if (!strcmp(name, "anatomia_ui")) {
        a->screen = SC_STUDIO;
        a->tab = 0;
        a->ch = char_style_spec(ST_SHOJO, "Kira");
        a->ch.body = BODY_FEM;
        a->scroll = 760.0f;
    } else if (!strcmp(name, "ai_fast")) {
        a->screen = SC_AI;
        snprintf(a->gen_extra, sizeof(a->gen_extra),
                 "chica anime de pelo largo plateado con vestido rojo, "
                 "sonriente, brazos arriba");
        app_generate_fast(a);
    } else if (!strcmp(name, "ai_onnx")) {
        a->screen = SC_AI;
        a->gen_engine = 2;
        snprintf(a->gen_extra, sizeof(a->gen_extra),
                 "chica anime de pelo largo plateado con vestido rojo, "
                 "sonriente, brazos arriba");
    } else if (!strcmp(name, "3d")) {
        a->screen = SC_3D;
    } else if (!strcmp(name, "avatar2d")) {
        a->screen = SC_AVATAR2D;
    } else if (!strcmp(name, "atelier")) {
        a->screen = SC_ATELIER;
        if (photo_load_demo(&a->ref)) photo_analyze(&a->ref);
    } else if (!strcmp(name, "ref_look")) {
        app_apply_ref_style(
            a, "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
               "default-workspace\\refs_privadas\\imagenes\\"
               "r_764f5ec8fa.jpg");
    } else if (!strcmp(name, "ref_look_bmp")) {
        app_apply_ref_style(
            a, "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
               "default-workspace\\trazo\\build\\"
               "nekos_ref.bmp");
    } else if (!strcmp(name, "3d_mesh")) {
        a->screen = SC_3D;
        if (photo_load_demo(&a->ref)) app_build_3d(a);
    } else if (!strcmp(name, "menu_file") || !strcmp(name, "menu_edit") ||
               !strcmp(name, "menu_view") || !strcmp(name, "menu_char") ||
               !strcmp(name, "menu_2d") || !strcmp(name, "menu_3d") ||
               !strcmp(name, "menu_tools") || !strcmp(name, "menu_help")) {
        a->screen = SC_HOME;
        a->menu_open = !strcmp(name, "menu_tools") ? 1 : (!strcmp(name, "menu_help") ? 2 : 0);
        a->menu_hover = 1;
    } else if (!strcmp(name, "ai_generate")) {
        a->screen = SC_AI;
        app_generate_2d(a);
    } else if (!strcmp(name, "method")) {
        a->screen = SC_METHOD;
    } else if (!strncmp(name, "lesson", 6)) {
        a->screen = SC_LESSON;
        a->lesson = atoi(name + 6);
    } else if (!strcmp(name, "home")) {
        a->screen = SC_HOME;
    } else if (!strcmp(name, "modules")) {
        a->screen = SC_MODULES; scr_modules_set_tab(0);
    } else if (!strcmp(name, "modules_refs")) {
        a->screen = SC_MODULES; scr_modules_set_tab(1);
    } else if (!strcmp(name, "modules_mesh")) {
        a->screen = SC_MODULES; scr_modules_set_tab(2);
    } else if (!strcmp(name, "modules_resultado") || !strcmp(name, "modules_cal")) {
        a->screen = SC_MODULES; scr_modules_set_tab(3);
    } else if (!strcmp(name, "modules_3d")) {
        a->screen = SC_MODULES; scr_modules_set_tab(4);
    } else if (!strcmp(name, "modules_perchance")) {
        a->screen = SC_MODULES; scr_modules_set_tab(5);
    } else if (!strcmp(name, "modules_t3rgb")) {
        a->screen = SC_MODULES; scr_modules_set_tab(6);
    } else if (!strcmp(name, "modules_tamano")) {
        a->screen = SC_MODULES; scr_modules_set_tab(7);
    } else if (!strcmp(name, "modules_lab")) {
        a->screen = SC_MODULES; scr_modules_set_tab(8);
    } else if (!strcmp(name, "modules_pose")) {
        a->screen = SC_MODULES; scr_modules_set_tab(9);
    } else if (!strcmp(name, "char3d")) {
        a->screen = SC_CHAR3D;
    } else if (!strcmp(name, "about")) {
        a->screen = SC_ABOUT;
    } else if (!strcmp(name, "sheet")) {
        a->sheet_t = 1.0f;
        a->sheet_saved = true;
    } else if (!strcmp(name, "turnaround")) {
        a->turnaround = true;
        a->sheet_t = 1.0f;
        a->sheet_saved = true;
    } else if (!strcmp(name, "studio_const")) {
        a->screen = SC_STUDIO;
        a->layers = FIG_GESTURE | FIG_MANNEQUIN | FIG_STRUCT;
    } else if (!strcmp(name, "anatomy")) {
        a->screen = SC_STUDIO;
        a->ch.base = BASE_MODERN;
        a->ch.base_only = 1;
    } else {
        a->screen = SC_STUDIO;
    }
    app_render(a);
}
