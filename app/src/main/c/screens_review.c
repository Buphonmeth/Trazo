/**
 * @file screens_review.c
 * @brief Validación anatómica previa al vestido (figura adulta de estudio).
 */
#include <stdio.h>
#include <time.h>

#include "anatomy.h"
#include "figure.h"
#include "palette.h"
#include "platform.h"
#include "screens.h"
#include "widgets.h"

static const char *yn(bool ok) { return ok ? "OK" : "REVISAR"; }

static GfxImage g_render[48];
static GfxImage g_custom;
static int g_custom_loaded, g_custom_ok;

static void ensure_custom(void) {
    if (g_custom_loaded) return;
    g_custom_loaded = 1;
    g_custom_ok = plat_asset_image("anatomia/morph_custom.bmp", &g_custom.w,
                                   &g_custom.h, &g_custom.rgba) ? 1 : 0;
}
static GfxImage g_vrm[4][4][2];
static GfxImage g_vrm_dressed[2];
static int g_vrm_loaded;
static void ensure_vrm(void) {
    if (g_vrm_loaded) return;
    g_vrm_loaded = 1;
    for (int sh = 0; sh < 4; sh++) {
        for (int wa = 0; wa < 4; wa++) {
            char path[96];
            for (int vi = 0; vi < 2; vi++) {
                if (wa == 0)
                    snprintf(path, sizeof(path), "anatomia/vrm_%s_shape%d.bmp",
                             vi == 0 ? "anime" : "comic", sh + 1);
                else
                    snprintf(path, sizeof(path), "anatomia/vrm_%s_shape%d_waist%d.bmp",
                             vi == 0 ? "anime" : "comic", sh + 1, wa + 1);
                plat_asset_image(path, &g_vrm[sh][wa][vi].w, &g_vrm[sh][wa][vi].h, &g_vrm[sh][wa][vi].rgba);
            }
        }
    }
    plat_asset_image("anatomia/vrm_anime.bmp", &g_vrm_dressed[0].w, &g_vrm_dressed[0].h, &g_vrm_dressed[0].rgba);
    plat_asset_image("anatomia/vrm_comic.bmp", &g_vrm_dressed[1].w, &g_vrm_dressed[1].h, &g_vrm_dressed[1].rgba);
}
static int g_render_tried[48];

static const char *VAR_FILE[4] = {"anime_esbelta", "anime_natural",
                                  "anime_curva", "anime_muy_curva"};
static const char *VAR_NAME[4] = {"Esbelta", "Natural",
                                  "Curva", "Muy Curva"};

static void ensure_render(int variant, int style, int hair) {
    if (variant < 0 || variant > 3) variant = 1;
    if (style < 0 || style > 2) style = 0;
    if (hair < 0 || hair > 3) hair = 0;
    static const char *suffix[4] = {"_anime", "_anime_cortina", "_anime_capas", "_anime_ondas"};
    int idx = variant + style * 4 + (style == 1 ? hair * 12 : 0);
    if (g_render_tried[idx]) return;
    g_render_tried[idx] = 1;
    char name[120];
    const char *tail = style == 0 ? "" : (style == 1 ? suffix[hair] : "_comic");
    snprintf(name, sizeof(name), "anatomia/humano_%s%s.bmp", VAR_FILE[variant], tail);
    if (!plat_asset_image(name, &g_render[idx].w, &g_render[idx].h, &g_render[idx].rgba)) {
        g_render[idx].w = g_render[idx].h = 0;
        g_render[idx].rgba = NULL;
    }
}

static void apply_variant(App *a, int v) {
    static const float K[4][12] = {
        /* build sh waist hip chest bust muscle arm thigh calf neck  (fijo) */
        {-0.35f, -0.15f, -0.22f, -0.15f, -0.10f, 0.30f, 0.28f, -0.22f, -0.28f, -0.20f, -0.10f, 0.0f},
        { 0.00f,  0.00f, -0.10f,  0.05f,  0.00f, 0.45f, 0.38f,  0.00f,  0.00f,  0.00f,  0.00f, 0.0f},
        { 0.08f, -0.08f, -0.42f,  0.48f,  0.25f, 0.80f, 0.32f, -0.05f,  0.42f,  0.25f,  0.00f, 0.0f},
        { 0.12f, -0.12f, -0.52f,  0.68f,  0.30f, 0.95f, 0.34f,  0.00f,  0.55f,  0.30f,  0.00f, 0.0f},
    };
    if (v < 0 || v > 3) v = 1;
    a->ch.build = K[v][0];
    a->ch.shoulder = K[v][1];
    a->ch.waist = K[v][2];
    a->ch.hip = K[v][3];
    a->ch.chest = K[v][4];
    a->ch.bust = K[v][5];
    a->ch.muscle = K[v][6];
    a->ch.arm_w = K[v][7];
    a->ch.thigh = K[v][8];
    a->ch.calf = K[v][9];
    a->ch.neck = K[v][10];
    a->review_variant = v;
    a->review_dressed = false;
    a->review_custom = false;
    char_validate(&a->ch);
    app_toast(a, VAR_NAME[v]);
}

static int standard_rows(Ui *u, float x, float *y, float w, App *a) {
    FigureProportions fp;
    figure_proportions(&a->ch, &fp);
    struct Row {
        const char *label;
        float value;
        float lo, hi;
        const char *value_text;
    } rows[4];
    rows[0] = (struct Row){ "Canon (cabezas)", a->ch.heads, 6.5f, 8.8f, NULL };
    rows[1] = (struct Row){ "Hombro / cadera", fp.shoulder_hip, 0.85f, 1.45f, NULL };
    rows[2] = (struct Row){ "Cintura / cadera", fp.waist_hip, 0.55f, 0.95f, NULL };
    rows[3] = (struct Row){ "Pierna / torso", fp.leg_torso, 1.05f, 1.75f, NULL };
    int passed = 0;
    for (int i = 0; i < 4; i++) {
        bool ok = rows[i].value >= rows[i].lo && rows[i].value <= rows[i].hi;
        if (ok) passed++;
        ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_MUTED, rows[i].label);
        char value[48];
        snprintf(value, sizeof(value), "%.2f  [%.2f–%.2f]  %s",
                 (double)rows[i].value, (double)rows[i].lo,
                 (double)rows[i].hi, yn(ok));
        ui_text_w(u, x + w - 190, *y, 190, 10.5f, FONT_SEMIBOLD,
                  ok ? C_GOOD : C_BAD, 0, value);
        *y += 24.0f;
    }
    /* Parámetros de dibujo: siempre numéricos y visibles para el equipo. */
    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_MUTED,
            "Musculatura / seno / brazos / muslos / pantorrillas / cuello");
    *y += 22.0f;
    ui_text_w(u, x, *y, w, 10.0f, FONT_REGULAR, C_TEXT, 0,
              ui_fmt("%.2f / %.2f / %+.2f / %+.2f / %+.2f / %+.2f",
                     (double)a->ch.muscle, (double)a->ch.bust,
                     (double)a->ch.arm_w, (double)a->ch.thigh,
                     (double)a->ch.calf, (double)a->ch.neck));
    *y += 26.0f;
    return passed;
}

static int build_report(App *a, char *buf, size_t cap) {
    FigureProportions fp;
    figure_proportions(&a->ch, &fp);
    bool c_ok = a->ch.heads >= 6.5f && a->ch.heads <= 8.8f;
    bool s_ok = fp.shoulder_hip >= 0.85f && fp.shoulder_hip <= 1.45f;
    bool w_ok = fp.waist_hip >= 0.55f && fp.waist_hip <= 0.95f;
    bool l_ok = fp.leg_torso >= 1.05f && fp.leg_torso <= 1.75f;
    return snprintf(
        buf, cap,
        "VALIDACION ANATOMICA - Avatar Training Suite\r\n"
        "Actor: %s\r\n"
        "Vista: %s\r\n"
        "Canon: %.2f cabezas [6.50-8.80] %s\r\n"
        "Hombro/cadera: %.3f [0.85-1.45] %s\r\n"
        "Cintura/cadera: %.3f [0.55-0.95] %s\r\n"
        "Pierna/torso: %.3f [1.05-1.75] %s\r\n"
        "Musculatura: %.2f  Seno: %.2f  Brazos: %+.2f\r\n"
        "Muslos: %+.2f  Pantorrillas: %+.2f  Cuello: %+.2f\r\n"
        "Cintura: %+.2f  Cadera: %+.2f  Pecho: %+.2f  Complexion: %+.2f\r\n"
        "RESULTADO: %s\r\n",
        a->ch.name, "modelo adulto con detalles naturales y calzon de patron; sin genitales dibujados", (double)a->ch.heads, c_ok ? "OK" : "REVISAR",
        (double)fp.shoulder_hip, s_ok ? "OK" : "REVISAR",
        (double)fp.waist_hip, w_ok ? "OK" : "REVISAR",
        (double)fp.leg_torso, l_ok ? "OK" : "REVISAR",
        (double)a->ch.muscle, (double)a->ch.bust, (double)a->ch.arm_w,
        (double)a->ch.thigh, (double)a->ch.calf, (double)a->ch.neck,
        (double)a->ch.waist, (double)a->ch.hip, (double)a->ch.chest,
        (double)a->ch.build, (c_ok && s_ok && w_ok && l_ok) ? "APTO" : "REVISAR");
}

void scr_review(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Validación anatómica");
    ui_text_w(u, x, y + 34, w - 350, 11.0f, FONT_REGULAR, C_MUTED, 0,
              "Modelo adulto de estudio: piel, torso con detalle natural, ojos y "
              "facciones, pelo y calzón pequeño con el patrón elegido.");
    if (ui_button(u, ui_rect(x + w - 154, y + 4, 154, 30), UI_ID + 1000,
                  "Volver al Estudio", BTN_SOFT))
        app_go(a, SC_STUDIO);

    bool wide = w >= 1000.0f;
    float art_w = wide ? w * 0.55f : w;
    float art_h = wide ? h - 96.0f : (h - 96.0f) * 0.56f;
    UiRect art = ui_rect(x, y + 76.0f, art_w, art_h);
    ui_rrect(u, art, 12.0f, 0x10141CFFu);
    ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);

    CharSpec view = a->ch;
    if (!a->review_dressed || a->review_style == 1 || a->review_style == 2) {
        int v = a->review_variant;
        if (v < 0 || v > 3) v = 1;
        const GfxImage *shown = NULL;
        ensure_vrm();
        if (a->review_style == 1 || a->review_style == 2) {
            int vi = a->review_style - 1;
            int sh = a->review_vrm_shape;
            if (sh < 0 || sh > 3) sh = 0;
            int wa = a->review_vrm_waist;
            if (wa < 0 || wa > 3) wa = 0;
            GfxImage *g = (a->review_dressed && sh == 0 && wa == 0)
                          ? &g_vrm_dressed[vi] : &g_vrm[sh][wa][vi];
            if (g->rgba) shown = g;
        } else if (a->review_custom) {
            ensure_custom();
            if (g_custom_ok && g_custom.rgba) shown = &g_custom;
        }
        if (!shown) {
            ensure_render(v, 0, 0);
            int ridx = v;
            if (g_render[ridx].rgba && g_render[ridx].w > 0 &&
                g_render[ridx].h > 0)
                shown = &g_render[ridx];
        }
        if (shown) {
            float iw = (float)shown->w;
            float ih = (float)shown->h;
            UiRect pic = ui_inset(art, 8, 8);
            float sc = pic.w / iw < pic.h / ih ? pic.w / iw : pic.h / ih;
            float dw = iw * sc, dh = ih * sc;
            ui_image(u, shown, pic.x + (pic.w - dw) * 0.5f,
                     pic.y + (pic.h - dh) * 0.5f, dw, dh);
        } else {
            view.base_only = 1;
            view.base = BASE_NONE;
            /* Respaldo si falta el render de Blender. */
            view.stance = 0.95f;
            view.arm_l = 0.60f;
            view.arm_r = -0.45f;
            view.lean = 0.12f;
            anatomy_draw(u, ui_inset(art, 8, 8), &view, 1);
        }
    } else {
        figure_draw(u, ui_inset(art, 8, 8), &view, FIG_FINAL,
                    (float)a->now);
    }
    const char *caption = a->review_dressed ? "VISTA CON ROPA" :
                          a->review_style == 1 ? "VRM 3D - ANIME" :
                          a->review_style == 2 ? "VRM 3D - COMIC" :
                          "MANIQUI TECNICO - ESTUDIO";
    ui_text(u, art.x + 16, art.y + 14, 10.0f, FONT_SEMIBOLD,
            a->review_dressed ? C_MUTED : C_ACCENT, caption);

    float px = wide ? x + art_w + 18.0f : x;
    float py = wide ? y + 76.0f : art.y + art.h + 12.0f;
    float pw = wide ? w - art_w - 18.0f : w;
    float ph = wide ? art_h : h - art_h - 100.0f;
    ui_rrect(u, ui_rect(px, py, pw, ph), 12.0f, C_SURF);
    float cx = px + 16, cw = pw - 32, cy = py + 14;
    if (a->review_style == 0) {
        wg_section(u, cx, cy, cw, "ESTÁNDAR DE REVISIÓN");
        cy += 20;
        int passed = standard_rows(u, cx, &cy, cw, a);
        cy += 4;
        bool apto = passed == 4;
        ui_text_w(u, cx, cy, cw, 16.0f, FONT_SEMIBOLD, apto ? C_GOOD : C_WARN, 0,
                  apto ? "APTO PARA VESTIR" : "REVISAR PROPORCIONES");
        cy += 28;
        ui_text_w(u, cx, cy, cw, 9.5f, FONT_REGULAR, C_DIM, 0,
                  "Estándares de ejemplo de este proyecto; el equipo puede cambiarlos "
                  "antes de aprobar. El informe guarda todos los valores.");
        cy += 34;
    } else {
        wg_section(u, cx, cy, cw, "MODELO VRM 3D - BASE ANIME");
        cy += 22;
        ui_text_w(u, cx, cy, cw - 4, 10.5f, FONT_REGULAR, C_MUTED, 0,
                  "Render 3D real con armature, ojos, pelo y texturas propios. "
                  "Elige curvas y cintura; el botón de vestir solo aplica a la base 1x.");
        cy += 38;
    }
    static const char *style_names[3] = {"Realista 3D", "Anime 3D", "Comic 3D"};
    int ns = wg_options(u, ui_rect(cx, cy, cw, 32), UI_ID + 1160, style_names, 3,
                        a->review_style, 3);
    if (ns >= 0) { a->review_style = ns; a->review_custom = false; a->review_dressed = false; }
    cy += 40;
    if (a->review_style == 0) {
        wg_section(u, cx, cy, cw, "PROPORCION REALISTA - MUJER ADULTA SANA");
        cy += 18;
        int nv = wg_options(u, ui_rect(cx, cy, cw, 72), UI_ID + 1100,
                            VAR_NAME, 4, a->review_variant, 2);
        if (nv >= 0) apply_variant(a, nv);
        cy += 78;
    } else {
        static const char *shape_names[4] = {"6x minimo", "Curvas 8x", "Curvas 10x", "Curvas 12x"};
        int nsh = wg_options(u, ui_rect(cx, cy, cw, 32), UI_ID + 1190, shape_names, 4,
                             a->review_vrm_shape, 4);
        if (nsh >= 0) { a->review_vrm_shape = nsh; a->review_dressed = false; }
        cy += 36;
        static const char *waist_names[4] = {"Cintura normal", "Cintura fina",
                                             "Cintura muy fina", "Cintura extrema"};
        int nwa = wg_options(u, ui_rect(cx, cy, cw, 32), UI_ID + 1191, waist_names, 4,
                             a->review_vrm_waist, 4);
        if (nwa >= 0) { a->review_vrm_waist = nwa; a->review_dressed = false; }
        cy += 38;
    }
    bool ch_m = wg_slider(u, ui_rect(cx, cy, cw, 28), UI_ID + 1170,
                          "Músculo (0–1)", &a->ch.muscle, 0.0f, 1.0f, "%.2f", 0.05f);
    cy += 29;
    bool ch_b = wg_slider(u, ui_rect(cx, cy, cw, 28), UI_ID + 1171,
                          "Senos (0–1)", &a->ch.bust, 0.0f, 1.0f, "%.2f", 0.05f);
    cy += 29;
    bool ch_h = wg_slider(u, ui_rect(cx, cy, cw, 28), UI_ID + 1172,
                          "Cadera (−1 a +1)", &a->ch.hip, -1.0f, 1.0f, "%+.2f", 0.05f);
    if (ch_m || ch_b || ch_h) { a->review_custom = false; char_validate(&a->ch); }
    cy += 32;
    if (ui_button(u, ui_rect(cx, cy, cw, 30), UI_ID + 1173,
                  "Generar con estas medidas (Blender)", BTN_SOFT)) {
        app_toast(a, "Generando con tus medidas…");
        if (plat_run_morph(a->ch.muscle, a->ch.bust, a->ch.hip)) {
            g_custom_loaded = 0;
            a->review_custom = true;
            app_toast(a, "Medidas aplicadas a la modelo");
        } else {
            app_toast(a, "No se pudo lanzar Blender; se muestra la variante base");
        }
    }
    cy += 38;
    const char *dress_label = (a->review_style == 1 || a->review_style == 2)
        ? ((a->review_vrm_shape > 0 || a->review_vrm_waist > 0) ? "Vestir con la base 1x"
                                   : (a->review_dressed ? "Volver a la base sin ropa" : "Vestir con la base 1x"))
        : (a->review_dressed ? "Volver al maniqui tecnico" : "Comparar con ropa");
    if (ui_button(u, ui_rect(cx, cy, cw, 32), UI_ID + 1001, dress_label, BTN_SOFT)) {
        if ((a->review_style == 1 || a->review_style == 2) && (a->review_vrm_shape > 0 || a->review_vrm_waist > 0)) {
            a->review_vrm_shape = 0; a->review_vrm_waist = 0; a->review_dressed = true;
        } else {
            a->review_dressed = !a->review_dressed;
        }
    }
    cy += 40;
    if (ui_button(u, ui_rect(cx, cy, cw, 32), UI_ID + 1002,
                  "Guardar informe para jefes", BTN_SOFT)) {
        char report[2048];
        int n = build_report(a, report, sizeof(report));
        if (n > 0 && plat_save_write("revision_anatomia.txt", report,
                                     (size_t)n))
            app_toast(a, "Informe guardado: revision_anatomia.txt");
        else
            app_toast(a, "No se pudo guardar el informe");
    }
    cy += 40;
    if (ui_button(u, ui_rect(cx, cy, cw, 36), UI_ID + 1003,
                  "Continuar a vestir", BTN_PRIMARY)) {
        a->review_dressed = true;
        app_go(a, SC_STUDIO);
        app_toast(a, "Ahora aplica ropa, pelo y color al modelo");
    }
    cy += 44;
    ui_text_w(u, cx, cy, cw, 9.5f, FONT_REGULAR, C_DIM, 0,
              "Las prendas son una capa posterior: no cambian estas medidas.");
}
