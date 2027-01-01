/**
 * @file screens_poses.c
 * @brief Base de poses: revisar, editar, guardar y aplicar a cualquier avatar.
 */
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "palette.h"
#include "pose_db.h"
#include "screens.h"
#include "widgets.h"

static void joints_px(const PoseEntry *e, UiRect area, float px[PH_COUNT],
                      float py[PH_COUNT]) {
    float s = area.w < area.h ? area.w : area.h;
    float ox = area.x + (area.w - s) * 0.5f;
    float oy = area.y + (area.h - s) * 0.5f;
    for (int i = 0; i < PH_COUNT; i++) {
        px[i] = ox + e->joint[i][0] * s;
        py[i] = oy + e->joint[i][1] * s;
    }
}

static void draw_pose(Ui *u, const PoseEntry *e, UiRect area, bool selected) {
    float px[PH_COUNT], py[PH_COUNT];
    joints_px(e, area, px, py);
    uint32_t ink = selected ? C_ACCENT : ui_alpha(C_PAPER, 0.72f);
    ui_rrect(u, area, 10.0f, C_SURF2);
    static const int bones[][2] = {
        {PH_HEAD, PH_CHIN}, {PH_CHIN, PH_NECK}, {PH_NECK, PH_SH_L},
        {PH_NECK, PH_SH_R}, {PH_SH_L, PH_EL_L}, {PH_EL_L, PH_WR_L},
        {PH_SH_R, PH_EL_R}, {PH_EL_R, PH_WR_R}, {PH_NECK, PH_HIP_L},
        {PH_NECK, PH_HIP_R}, {PH_HIP_L, PH_HIP_R}, {PH_HIP_L, PH_KNEE_L},
        {PH_KNEE_L, PH_ANK_L}, {PH_HIP_R, PH_KNEE_R}, {PH_KNEE_R, PH_ANK_R}};
    for (int i = 0; i < 15; i++)
        ui_line(u, px[bones[i][0]], py[bones[i][0]], px[bones[i][1]],
                py[bones[i][1]], 2.0f, ui_alpha(ink, 0.75f));
    for (int i = 0; i < PH_COUNT; i++)
        ui_circle(u, px[i], py[i], 3.2f, ink);
}

void scr_poses(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    PoseDB *db = &a->poses;
    if (db->selected >= 0 && db->selected < db->count &&
        a->pose_name[0] == 0)
        snprintf(a->pose_name, sizeof(a->pose_name), "%s",
                 db->entry[db->selected].name);
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Poses");
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0,
              "Base de poses extraídas de fotos. Revisa, corrige y aplica a "
              "cualquier avatar.");
    ui_text(u, x, y + 52, 9.8f, FONT_REGULAR, C_DIM, "%d poses · selecciona "
            "una para editar", db->count);

    if (ui_button(u, ui_rect(x + w - 108, y + 4, 108, 30), UI_ID, "Volver",
                  BTN_SOFT))
        app_back(a);
    if (ui_button(u, ui_rect(x + w - 228, y + 4, 112, 30), UI_ID,
                  "Importar lote", BTN_SOFT)) {
        int n = pose_db_import_jsonl(db, NULL);
        if (n > 0) {
            pose_db_save(db, NULL);
            char msg[64];
            snprintf(msg, sizeof(msg), "%d poses importadas", n);
            app_toast(a, msg);
        } else {
            app_toast(a, "No se encontró pose_auto.jsonl");
        }
    }
    if (ui_button(u, ui_rect(x + w - 432, y + 4, 92, 30), UI_ID,
                  "Exportar", BTN_SOFT)) {
        const char *path =
            "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
            "default-workspace\\refs_privadas\\poses_export.json";
        if (pose_db_export_json(db, path))
            app_toast(a, "Exportado poses_export.json");
        else
            app_toast(a, "No se pudo exportar");
    }
    if (ui_button(u, ui_rect(x + w - 336, y + 4, 100, 30), UI_ID,
                  "Capturar", BTN_SOFT)) {        if (db->count < POSE_DB_MAX &&
            pose_db_capture(db, &a->ref, a->ref.person, "Pose de foto")) {
            pose_db_save(db, NULL);
            snprintf(a->pose_name, sizeof(a->pose_name), "%s",
                     db->entry[db->selected].name);
            app_toast(a, "Pose capturada");
        } else {
            app_toast(a, "Abre una foto y detecta una persona");
        }
    }

    float list_w = w > 900.0f ? w * 0.55f : w;
    float top = y + 78;
    UiRect list = ui_rect(x, top, list_w, h - 86);
    UiRect edit = ui_rect(x + list_w + 14, top, w - list_w - 14, h - 86);
    int cols = list_w > 620 ? 3 : 2;
    float gap = 10.0f;
    float cw = (list.w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 190.0f;
    for (int i = 0; i < db->count; i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(list.x + (float)cx * (cw + gap),
                              list.y + (float)cy * (chh + gap), cw, chh);
        if (card.y + card.h > list.y + list.h) continue;
        bool over = ui_hit(u, card);
        bool sel = i == db->selected;
        ui_rrect_outline(u, card, 10.0f, sel ? 2.0f : 1.0f,
                         sel ? C_ACCENT : (over ? C_LINE : C_SURF3));
        UiRect art = ui_rect(card.x + 6, card.y + 6, card.w - 12, 140);
        draw_pose(u, &db->entry[i], art, sel);
        ui_text_w(u, card.x + 8, card.y + 154, card.w - 16, 9.2f,
                  FONT_SEMIBOLD, C_TEXT, 0, db->entry[i].name);
        char sub[128];
        snprintf(sub, sizeof(sub), "P%d · %.0f%% · %s", i + 1,
                 (double)(db->entry[i].confidence * 100.0f),
                 db->entry[i].source);
        ui_text_w(u, card.x + 8, card.y + 168, card.w - 16, 8.5f,
                  FONT_REGULAR, C_DIM, 0, sub);
        if (over && u->just_down) {
            db->selected = i;
            snprintf(a->pose_name, sizeof(a->pose_name), "%s",
                     db->entry[i].name);
            a->pose_drag = -1;
        }
    }

    wg_section(u, edit.x, edit.y, edit.w, "EDITOR");
    if (db->selected < 0 || db->selected >= db->count) {
        ui_text_w(u, edit.x, edit.y + 40, edit.w, 12.0f, FONT_REGULAR,
                  C_MUTED, 0, "Importa pose_auto.jsonl o captura una pose.");
        return;
    }
    PoseEntry *e = &db->entry[db->selected];
    UiRect canvas = ui_rect(edit.x, edit.y + 26, edit.w,
                            edit.h > 480 ? edit.h - 210 : edit.h - 150);
    draw_pose(u, e, canvas, true);
    if (u->just_down && ui_hit(u, canvas)) {
        float px[PH_COUNT], py[PH_COUNT];
        joints_px(e, canvas, px, py);
        int best = -1;
        float bd = 22.0f * 22.0f;
        for (int i = 0; i < PH_COUNT; i++) {
            float d = (px[i] - u->mx) * (px[i] - u->mx) +
                      (py[i] - u->my) * (py[i] - u->my);
            if (d < bd) {
                bd = d;
                best = i;
            }
        }
        if (best >= 0) {
            a->pose_drag = best;
            u->active = UI_ID + 900 + best;
        }
    }
    if (a->pose_drag >= 0 && u->down && u->active == UI_ID + 900 + a->pose_drag) {
        float s = canvas.w < canvas.h ? canvas.w : canvas.h;
        float ox = canvas.x + (canvas.w - s) * 0.5f;
        float oy = canvas.y + (canvas.h - s) * 0.5f;
        float jx = (u->mx - ox) / (s > 1 ? s : 1);
        float jy = (u->my - oy) / (s > 1 ? s : 1);
        e->joint[a->pose_drag][0] = fmaxf(0.0f, fminf(1.0f, jx));
        e->joint[a->pose_drag][1] = fmaxf(0.0f, fminf(1.0f, jy));
    }
    if (!u->down) a->pose_drag = -1;

    float by = edit.y + edit.h - 150;
    ui_text(u, edit.x, by, 9.2f, FONT_REGULAR, C_DIM, "Nombre");
    ui_text_field(u, ui_rect(edit.x + 58, by - 10, edit.w - 58, 28),
                  a->pose_name, (int)sizeof(a->pose_name), UI_ID + 950);
    by += 28;
    if (ui_button(u, ui_rect(edit.x, by, edit.w, 30), UI_ID + 951,
                  "Guardar nombre y puntos", BTN_SOFT)) {
        snprintf(e->name, sizeof(e->name), "%s", a->pose_name);
        pose_db_save(db, NULL);
        app_toast(a, "Pose guardada");
    }
    by += 36;
    if (ui_button(u, ui_rect(edit.x, by, edit.w, 34), UI_ID + 952,
                  "Aplicar al avatar actual", BTN_PRIMARY)) {
        pose_db_apply(e, &a->ch);
        app_go(a, SC_STUDIO);
        app_toast(a, "Pose aplicada al avatar");
    }
    by += 40;
    if (ui_button(u, ui_rect(edit.x, by, edit.w, 30), UI_ID + 953,
                  "Borrar pose", BTN_SOFT)) {
        pose_db_delete(db, db->selected);
        pose_db_save(db, NULL);
        app_toast(a, "Pose borrada");
    }
}
