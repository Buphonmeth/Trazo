/**
 * @file screens_3d.c
 * @brief Reconstrucción 3D desde la foto: malla, esqueleto y exportación.
 */
#include <math.h>
#include <stdio.h>

#include "palette.h"
#include "screens.h"
#include "widgets.h"

static void project(App *a, const float *p, float cx, float cy, float scale,
                    float *sx, float *sy, float *depth) {
    float c = cosf(a->mesh_rot), s = sinf(a->mesh_rot);
    float x = p[0] * c + p[2] * s;
    float z = -p[0] * s + p[2] * c;
    *sx = cx + x * scale;
    *sy = cy - p[1] * scale;
    *depth = z;
}

void scr_3d(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Reconstrucción 3D (experimental)");
    ui_text(u, x, y + 34, 12.0f, FONT_REGULAR, C_MUTED,
            "Experimental: malla desde foto (no es el editor de personaje/armario). Silueta, esqueleto y skinning.");

    float top = y + 62.0f;
    bool wide = w >= 880.0f;
    float panel_w = wide ? 300.0f : 0.0f;
    float preview_w = wide ? w - panel_w - 16.0f : w;
    float preview_h = wide ? h - 74.0f : (h - 74.0f) * 0.58f;
    UiRect art = ui_rect(x, top, preview_w, preview_h);
    ui_rrect(u, art, 12.0f, 0x10141CFFu);
    ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);

    if (!a->mesh3d_ok) {
        ui_text_w(u, art.x, art.y + art.h * 0.40f, art.w, 15.0f,
                  FONT_SEMIBOLD, C_MUTED, 1, "Sin malla todavía");
        ui_text_w(u, art.x, art.y + art.h * 0.40f + 24.0f, art.w, 11.0f,
                  FONT_REGULAR, C_DIM, 1,
                  "Carga una referencia en Foto y pulsa Reconstruir.");
    } else {
        float cx = art.x + art.w * 0.5f, cy = art.y + art.h * 0.54f;
        float maxe = 0.05f;
        for (int i = 0; i < a->mesh3d.vertex_count; ++i) {
            float *p = &a->mesh3d.positions[i * 3];
            float e = fabsf(p[0]) > fabsf(p[1]) ? fabsf(p[0]) : fabsf(p[1]);
            if (e > maxe) maxe = e;
        }
        float scale = (art.h * 0.44f) / maxe;
        int step = a->mesh3d.vertex_count / 7000;
        if (step < 1) step = 1;
        for (int i = 0; i < a->mesh3d.vertex_count; i += step) {
            float *p = &a->mesh3d.positions[i * 3];
            float sx, sy, d;
            project(a, p, cx, cy, scale, &sx, &sy, &d);
            float sh = 0.35f + 0.65f * (d * 2.0f + 0.5f);
            if (sh < 0.15f) sh = 0.15f;
            if (sh > 1.0f) sh = 1.0f;
            uint32_t col = ui_mix(0x233044FFu, C_ACCENT, sh);
            ui_rect_fill(u, ui_rect(sx - 1.0f, sy - 1.0f, 2.0f, 2.0f), col);
        }
        /* Esqueleto proyectado sobre la malla. */
        for (int j = 0; j < H3D_JOINT_COUNT; ++j) {
            float sx, sy, d;
            project(a, a->mesh3d.skeleton.pos[j], cx, cy, scale, &sx, &sy, &d);
            ui_circle(u, sx, sy, 3.2f, 0xE8735AFFu);
            int par = a->mesh3d.skeleton.parent[j];
            if (par >= 0) {
                float px, py, pd;
                project(a, a->mesh3d.skeleton.pos[par], cx, cy, scale, &px,
                        &py, &pd);
                ui_line(u, px, py, sx, sy, 1.3f, ui_alpha(C_ACCENT2, 0.65f));
            }
        }
        char info[96];
        snprintf(info, sizeof(info), "%d vértices · %d triángulos",
                 a->mesh3d.vertex_count, a->mesh3d.triangle_count);
        ui_text(u, art.x + 14, art.y + art.h - 24.0f, 10.5f, FONT_REGULAR,
                C_DIM, "%s", info);
    }

    float px = wide ? art.x + art.w + 16.0f : x;
    float py = wide ? top : top + preview_h + 12.0f;
    float pw = wide ? panel_w : w;
    ui_rrect(u, ui_rect(px, py, pw, wide ? preview_h : h - preview_h - 104.0f),
             12.0f, C_SURF);
    float sy = py + 16.0f;

    wg_section(u, px + 16, sy, pw - 32, "MALLA");
    sy += 24;
    char line[96];
    snprintf(line, sizeof(line), "Vértices: %d",
             a->mesh3d_ok ? a->mesh3d.vertex_count : 0);
    ui_text(u, px + 16, sy, 11.5f, FONT_REGULAR, C_TEXT, "%s", line);
    sy += 18;
    snprintf(line, sizeof(line), "Triángulos: %d",
             a->mesh3d_ok ? a->mesh3d.triangle_count : 0);
    ui_text(u, px + 16, sy, 11.5f, FONT_REGULAR, C_TEXT, "%s", line);
    sy += 18;
    ui_text(u, px + 16, sy, 11.5f, FONT_REGULAR, C_TEXT,
            "Articulaciones: 16");
    sy += 26;

    float deg = a->mesh_rot * 180.0f / 3.14159265f;
    if (wg_slider(u, ui_rect(px + 16, sy, pw - 32, 34), UI_ID + 1, "Giro",
                  &deg, 0.0f, 360.0f, "%.0f°", 1.0f)) {
        a->mesh_rot = deg * 3.14159265f / 180.0f;
    }
    sy += 40;
    if (wg_chip(u, ui_rect(px + 16, sy, 120, 28), UI_ID + 2, "Girar solo",
                a->mesh_spin)) {
        a->mesh_spin = !a->mesh_spin;
    }
    sy += 42;

    if (ui_button(u, ui_rect(px + 16, sy, pw - 32, 36), UI_ID + 3,
                  "Reconstruir desde foto", BTN_PRIMARY)) {
        app_build_3d(a);
    }
    sy += 44;
    if (ui_button(u, ui_rect(px + 16, sy, pw - 32, 34), UI_ID + 4,
                  "Exportar malla OBJ", BTN_SOFT)) {
        app_export_mesh3d(a);
    }
    sy += 42;
    if (ui_button(u, ui_rect(px + 16, sy, pw - 32, 34), UI_ID + 5,
                  "Ir a Referencia", BTN_GHOST)) {
        app_go(a, SC_PHOTO);
    }
    if (a->mesh_spin) a->mesh_rot += 0.012f;
    if (a->mesh_rot > 6.2831853f) a->mesh_rot -= 6.2831853f;
}
