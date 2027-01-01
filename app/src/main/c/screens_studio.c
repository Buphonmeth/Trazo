/**
 * @file screens_studio.c
 * @brief Estudio: lienzo con capas de construcción e inspector de personaje.
 */
#include <stdio.h>

#include "palette.h"
#include "figure.h"
#include "screens.h"
#include "widgets.h"

static const char *TABS[5] = {"Cuerpo", "Rostro", "Pelo", "Ropa", "Estilo"};

static void studio_canvas(App *a, UiRect c) {
    Ui *u = &a->ui;
    ui_rrect(u, ui_rect(c.x + 3, c.y + 5, c.w, c.h), 14.0f, 0x00000030u);
    ui_rrect(u, c, 14.0f, C_SURF);
    UiRect art = ui_rect(c.x + 7, c.y + 7, c.w - 14, c.h - 14);
    figure_draw(u, art, &a->ch, FIG_FINAL | a->layers, (float)a->now);

    /* Etiqueta de estilo. */
    char label[96];
    snprintf(label, sizeof(label), "%s · %.1f cabezas%s",
             char_style_name(a->ch.style), (double)a->ch.heads,
             (a->ch.base_only && a->ch.base > 0) ? " · base" : "");
    float lw = ui_measure(u, 10.5f, FONT_SEMIBOLD, label) + 20.0f;
    ui_rrect(u, ui_rect(art.x + 12, art.y + 12, lw, 24.0f), 12.0f,
             ui_alpha(C_PAPER_INK, 0.82f));
    ui_text(u, art.x + 22, art.y + 18, 10.5f, FONT_SEMIBOLD, C_PAPER, "%s",
            label);

    /* Capas de construcción. */
    static const char *names[4] = {"Gesto", "Maniquí", "Ejes", "Regla"};
    static const unsigned bits[4] = {FIG_GESTURE, FIG_MANNEQUIN, FIG_STRUCT,
                                     FIG_GRID};
    float bw = 76.0f, gap = 6.0f;
    float bx = art.x + 12;
    float by = art.y + art.h - 38.0f;
    for (int i = 0; i < 4; i++) {
        UiRect r = ui_rect(bx + (float)i * (bw + gap), by, bw, 26.0f);
        bool active = (a->layers & bits[i]) != 0;
        if (wg_chip(u, r, UI_ID + i, names[i], active))
            a->layers ^= bits[i];
    }
    if (a->layers)
        ui_text(u, bx, by - 16, 9.5f, FONT_REGULAR,
                ui_alpha(C_PAPER_INK, 0.55f),
                "lápiz de construcción · se superpone al dibujo final");
}

static void row_gap(float *y, float h) { *y += h; }

static void tab_cuerpo(App *a, float x, float *y, float w) {
    Ui *u = &a->ui;
    static const char *styles[10] = {
        "Americano", "Shonen", "Shojo",  "Novela",  "Seinen",
        "Adulto",    "Línea",  "Noir",   "Webtoon", "Hentai"};
    wg_section(u, x, *y, w, "ESTILO DE REFERENCIA");
    row_gap(y, 18.0f);
    int s = wg_options(u, ui_rect(x, *y, w, 146.0f), UI_ID, styles, ST_COUNT,
                       a->ch.style, 3);
    if (s >= 0) {
        char_apply_style(&a->ch, s);
        char_validate(&a->ch);
        if (a->figure_pref >= 0) char_apply_figure(&a->ch, a->figure_pref);
        app_toast(a, char_style_name(s));
    }
    row_gap(y, 150.0f);

    wg_section(u, x, *y, w, "FIGURA");
    row_gap(y, 18.0f);
    static const char *figs[3] = {"Neutra", "Femenina", "Masculina"};
    int curfig = a->figure_pref >= 0
                     ? a->figure_pref
                     : (a->ch.body == BODY_FEM
                            ? FIGURE_FEMENINA
                            : (a->ch.body == BODY_MASC ? FIGURE_MASCULINA
                                                       : FIGURE_NEUTRA));
    int fi = wg_options(u, ui_rect(x, *y, w, 32.0f), UI_ID, figs,
                        FIGURE_COUNT, curfig, 3);
    if (fi >= 0) {
        a->figure_pref = fi;
        char_apply_figure(&a->ch, fi);
        app_toast(a, char_figure_name(fi));
    }
    row_gap(y, 40.0f);
    ui_text(u, x, *y, 9.8f, FONT_REGULAR, C_DIM,
            "Cada estilo se dibuja en figura femenina, masculina o neutra.");
    row_gap(y, 24.0f);

    wg_section(u, x, *y, w, "SILUETA BASE");
    row_gap(y, 18.0f);
    static const char *sils[7] = {"Natural", "Curva", "Atlética", "Esbelta",
                                  "Robusta", "Venus", "Ecchi"};
    int si = wg_options(u, ui_rect(x, *y, w, 146.0f), UI_ID, sils, SIL_COUNT,
                        -1, 3);
    if (si >= 0) {
        char_apply_silhouette(&a->ch, si);
        app_toast(a, char_silhouette_name(si));
    }
    row_gap(y, 154.0f);
    FigureProportions fp;
    figure_proportions(&a->ch, &fp);
    ui_text_w(u, x, *y, w, 9.8f, FONT_REGULAR, C_DIM, 0,
              ui_fmt("hombro/cadera %.2f · cintura/cadera %.2f · pierna/torso "
                     "%.2f",
                     (double)fp.shoulder_hip, (double)fp.waist_hip,
                     (double)fp.leg_torso));
    row_gap(y, 22.0f);

    if (a->training_ok) {
        wg_section(u, x, *y, w, "MODELO APRENDIDO");
        row_gap(y, 18.0f);
        ui_text_w(u, x, *y, w, 9.8f, FONT_REGULAR, C_DIM, 0,
                  ui_fmt("%d fotos · %.1f cabezas medias", a->training.count,
                         (double)a->training.heads));
        row_gap(y, 18.0f);
        if (ui_button(u, ui_rect(x, *y, w, 34), UI_ID,
                      "Aplicar modelo aprendido", BTN_SOFT)) {
            photo_apply_training(&a->training, &a->ch);
            app_toast(a, "Modelo aprendido aplicado");
        }
        row_gap(y, 44.0f);
    }

    wg_section(u, x, *y, w, "PROPORCIÓN");
    row_gap(y, 18.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Cabezas de alto", &a->ch.heads,
              6.0f, 9.0f, "%.1f", 0.1f);
    row_gap(y, 40.0f);
    float pct = a->ch.fill * 100.0f;
    if (wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Uso del lienzo", &pct,
                  72.0f, 98.0f, "%.0f%%", 1.0f))
        a->ch.fill = pct / 100.0f;
    row_gap(y, 44.0f);

    wg_section(u, x, *y, w, "SILUETA");
    row_gap(y, 18.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Complexión", &a->ch.build, -1,
              1, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Hombros", &a->ch.shoulder, -1,
              1, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Cintura", &a->ch.waist, -1, 1,
              "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Cadera", &a->ch.hip, -1, 1,
              "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Pecho", &a->ch.chest, -1, 1,
              "%+.2f", 0.05f);
    row_gap(y, 44.0f);

    wg_section(u, x, *y, w, "ANATOMÍA");
    row_gap(y, 18.0f);
    if (a->ch.body == BODY_FEM) {
        wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Seno (volumen)",
                  &a->ch.bust, 0.0f, 1.0f, "%.2f", 0.05f);
        row_gap(y, 40.0f);
    }
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Musculatura",
              &a->ch.muscle, 0.0f, 1.0f, "%.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Grosor de brazos",
              &a->ch.arm_w, -1.0f, 1.0f, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Muslos",
              &a->ch.thigh, -1.0f, 1.0f, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Pantorrillas",
              &a->ch.calf, -1.0f, 1.0f, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Cuello",
              &a->ch.neck, -1.0f, 1.0f, "%+.2f", 0.05f);
    row_gap(y, 44.0f);

    wg_section(u, x, *y, w, "POSE");
    row_gap(y, 18.0f);
    static const char *poses[14] = {
        "Neutra",  "Contrapposto", "Caminar", "Acción",  "Cadera",
        "Arqueada", "Mirada",      "Modelo",  "Lucha",   "Pin-up",
        "Seducción", "Estirar",    "Baile",   "Reclinada"};
    int po = wg_options(u, ui_rect(x, *y, w, 200.0f), UI_ID, poses, POSE_COUNT,
                        -1, 3);
    if (po >= 0) {
        char_apply_pose(&a->ch, po);
        app_toast(a, char_pose_name(po));
    }
    row_gap(y, 208.0f);
    /* Poses medidas que se han ido guardando desde Foto. */
    int pn = photo_pose_count("poses.txt");
    if (pn > 0) {
        wg_section(u, x, *y, w, "POSES DE FOTO");
        row_gap(y, 18.0f);
        if (pn > 6) pn = 6;
        for (int i = 0; i < pn; i++) {
            CharSpec pc;
            if (!photo_pose_get(i, "poses.txt", &pc)) continue;
            UiRect r = ui_rect(x + (float)(i % 2) * (w * 0.5f + 4.0f),
                               *y + (float)(i / 2) * 30.0f, w * 0.5f - 4.0f,
                               26.0f);
            if (wg_chip(u, r, UI_ID + 300 + i, pc.name, false)) {
                char_apply_pose(&a->ch, POSE_NEUTRAL);
                a->ch.heads = pc.heads;
                a->ch.lean = pc.lean;
                a->ch.head_tilt = pc.head_tilt;
                a->ch.arm_l = pc.arm_l;
                a->ch.arm_r = pc.arm_r;
                a->ch.stance = pc.stance;
                char_validate(&a->ch);
                app_toast(a, "Pose de foto aplicada");
            }
        }
        row_gap(y, 30.0f * (float)((pn + 1) / 2) + 14.0f);
    }
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Inclinación", &a->ch.lean, -1,
              1, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Cabeza", &a->ch.head_tilt, -1,
              1, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Brazo izquierdo", &a->ch.arm_l,
              -1, 1, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Brazo derecho", &a->ch.arm_r,
              -1, 1, "%+.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Apertura de piernas",
              &a->ch.stance, 0, 1, "%.2f", 0.05f);
    row_gap(y, 44.0f);

    row_gap(y, 8.0f);
}

static void tab_rostro(App *a, float x, float *y, float w) {
    Ui *u = &a->ui;
    wg_section(u, x, *y, w, "FISIONOMÍA");
    row_gap(y, 18.0f);
    static const char *faces[12] = {
        "Óvalo",     "Mandíbula", "Pómulos",  "Rasgados", "Redondos", "Hooded",
        "Nariz recta", "Nariz ancha", "Aguileña", "Labios", "Cuadrado", "Finos"};
    int fc = char_face_count();
    int fp = wg_options(u, ui_rect(x, *y, w, 146.0f), UI_ID, faces, fc, -1, 3);
    if (fp >= 0) {
        char_apply_face(&a->ch, fp);
        app_toast(a, char_face_name(fp));
    }
    row_gap(y, 154.0f);

    wg_section(u, x, *y, w, "MANDÍBULA");
    row_gap(y, 18.0f);
    static const char *jaws[3] = {"Suave", "Definida", "Cuadrada"};
    int j = wg_options(u, ui_rect(x, *y, w, 32), UI_ID, jaws, 3, a->ch.jaw, 3);
    if (j >= 0) a->ch.jaw = j;
    row_gap(y, 42.0f);

    wg_section(u, x, *y, w, "OJOS");
    row_gap(y, 18.0f);
    static const char *eyes[6] = {"Almendra", "Redondos", "Rasgados",
                                  "Grandes",  "Hooded",  "Alzados"};
    int e = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, eyes, 6, a->ch.eyes, 3);
    if (e >= 0) a->ch.eyes = e;
    row_gap(y, 76.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Tamaño", &a->ch.eye_size, 0.75f,
              1.35f, "%.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Inclinación", &a->ch.eye_tilt,
              -1, 1, "%+.2f", 0.05f);
    row_gap(y, 44.0f);

    wg_section(u, x, *y, w, "CEJAS");
    row_gap(y, 18.0f);
    static const char *brows[4] = {"Neutras", "Enojo", "Alzadas", "Tristeza"};
    int br = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, brows, 4, a->ch.brows,
                        2);
    if (br >= 0) a->ch.brows = br;
    row_gap(y, 76.0f);

    wg_section(u, x, *y, w, "NARIZ");
    row_gap(y, 18.0f);
    static const char *noses[5] = {"Pequeña", "Recta", "Ancha", "Chata",
                                   "Aguileña"};
    int n = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, noses, 5, a->ch.nose, 3);
    if (n >= 0) a->ch.nose = n;
    row_gap(y, 76.0f);

    wg_section(u, x, *y, w, "BOCA");
    row_gap(y, 18.0f);
    static const char *mouths[6] = {"Neutra", "Sonrisa", "Torcida",
                                    "Abierta", "Tristeza", "Dientes"};
    int m = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, mouths, 6, a->ch.mouth,
                       2);
    if (m >= 0) a->ch.mouth = m;
    row_gap(y, 76.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Labios", &a->ch.lip, 0.6f, 1.4f,
              "%.2f", 0.05f);
    row_gap(y, 40.0f);
    wg_slider(u, ui_rect(x, *y, w, 36), UI_ID, "Pómulos", &a->ch.cheek, -1, 1,
              "%+.2f", 0.05f);
    row_gap(y, 44.0f);

    wg_section(u, x, *y, w, "PIEL");
    row_gap(y, 18.0f);
    uint32_t sw[8];
    for (int i = 0; i < 8; i++) sw[i] = char_skin_color(i, 0);
    int sk = wg_swatches(u, ui_rect(x, *y, w, 34), UI_ID, sw, 8, a->ch.skin);
    if (sk >= 0) a->ch.skin = sk;
    row_gap(y, 44.0f);
}

static void tab_pelo(App *a, float x, float *y, float w) {
    Ui *u = &a->ui;
    wg_section(u, x, *y, w, "CORTE");
    row_gap(y, 18.0f);
    static const char *hairs[8];
    for (int i = 0; i < HAIR_COUNT; i++) hairs[i] = char_hair_name(i);
    int h = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, hairs, 8, a->ch.hair, 4);
    if (h >= 0) a->ch.hair = h;
    row_gap(y, 76.0f);

    wg_section(u, x, *y, w, "COLOR");
    row_gap(y, 18.0f);
    uint32_t sw[6];
    for (int i = 0; i < 6; i++) sw[i] = char_hair_color(i, 0);
    int hc = wg_swatches(u, ui_rect(x, *y, w, 34), UI_ID, sw, 6,
                         a->ch.hair_color);
    if (hc >= 0) a->ch.hair_color = hc;
    row_gap(y, 44.0f);

    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_DIM,
            "El flequillo se dibuja por mechones y el brillo en banda");
    row_gap(y, 14.0f);
    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_DIM,
            "quebrada: nunca un degradado continuo.");
    row_gap(y, 24.0f);
}

static void tab_ropa(App *a, float x, float *y, float w) {
    Ui *u = &a->ui;
    wg_section(u, x, *y, w, "PRENDA");
    row_gap(y, 18.0f);
    static const char *outfits[12];
    for (int i = 0; i < OUTFIT_COUNT; i++) outfits[i] = char_outfit_name(i);
    int o = wg_options(u, ui_rect(x, *y, w, 104), UI_ID, outfits, OUTFIT_COUNT,
                       a->ch.outfit, 4);
    if (o >= 0) {
        a->ch.outfit = o;
        a->ch.base_only = 0;
    }
    row_gap(y, 112.0f);

    wg_section(u, x, *y, w, "PALETA");
    row_gap(y, 18.0f);
    uint32_t sw[12];
    for (int i = 0; i < 12; i++) sw[i] = char_cloth_color(i, 0);
    int p = wg_swatches(u, ui_rect(x, *y, w, 34), UI_ID, sw, 6,
                        a->ch.palette < 6 ? a->ch.palette : -1);
    int p2 = wg_swatches(u, ui_rect(x, *y + 38, w, 34), UI_ID + 2000, sw + 6, 6,
                         a->ch.palette >= 6 ? a->ch.palette - 6 : -1);
    if (p >= 0) a->ch.palette = p;
    if (p2 >= 0) a->ch.palette = 6 + p2;
    row_gap(y, 82.0f);
    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_DIM, "Color: %s",
            char_palette_name(a->ch.palette));
    row_gap(y, 16.0f);

    wg_section(u, x, *y, w, "BASE DE ESTUDIO");
    row_gap(y, 18.0f);
    static const char *bases[7] = {"Ninguna", "1800", "1900", "1920",
                                   "1950",    "1980", "Actual"};
    int b = wg_options(u, ui_rect(x, *y, w, 104.0f), UI_ID, bases,
                       BASE_COUNT, a->ch.base, 3);
    if (b >= 0) {
        a->ch.base = b;
        a->ch.base_only = b > 0 ? 1 : 0;
        if (b > 0) app_toast(a, char_base_name(b));
    }
    row_gap(y, 112.0f);
    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_TEXT, "%s",
            char_base_name(a->ch.base));
    row_gap(y, 18.0f);
    if (a->ch.base > 0) {
        UiRect r = ui_rect(x, *y, w, 28);
        if (wg_chip(u, r, UI_ID, "Ver solo la base", a->ch.base_only != 0))
            a->ch.base_only = a->ch.base_only ? 0 : 1;
        row_gap(y, 36.0f);
    }
    ui_text_wrap(u, ui_rect(x, *y, w, 42), 9.8f, FONT_REGULAR, C_DIM, 1.5f,
                 "Prendas base históricas opacas para leer la anatomía bajo la "
                 "ropa. Figuras adultas, sin contenido explícito.");
    row_gap(y, 38.0f);

    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_DIM,
            "La ropa se construye como capas: cuerpo, prenda, pliegues.");
    row_gap(y, 24.0f);
}

static void tab_estilo(App *a, float x, float *y, float w) {
    Ui *u = &a->ui;
    wg_section(u, x, *y, w, "ENTINTADO");
    row_gap(y, 18.0f);
    static const char *inks[3] = {"Limpio", "Áspero", "Pesado"};
    int ink = wg_options(u, ui_rect(x, *y, w, 32), UI_ID, inks, 3, a->ch.ink, 3);
    if (ink >= 0) a->ch.ink = ink;
    row_gap(y, 42.0f);

    wg_section(u, x, *y, w, "SOMBRA");
    row_gap(y, 18.0f);
    static const char *shades[4] = {"Cel", "Hachura", "Trama", "Plano"};
    int sh = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, shades, 4, a->ch.shading,
                        2);
    if (sh >= 0) a->ch.shading = sh;
    row_gap(y, 76.0f);

    wg_section(u, x, *y, w, "FONDO");
    row_gap(y, 18.0f);
    static const char *bgs[4] = {"Papel", "Trama", "Velocidad", "Viñeta"};
    int bg = wg_options(u, ui_rect(x, *y, w, 68), UI_ID, bgs, 4, a->ch.bg, 2);
    if (bg >= 0) a->ch.bg = bg;
    row_gap(y, 76.0f);

    wg_section(u, x, *y, w, "CAPAS DE CONSTRUCCIÓN");
    row_gap(y, 18.0f);
    static const char *ln[4] = {"Gesto", "Maniquí", "Estructura", "Regla"};    static const unsigned lb[4] = {FIG_GESTURE, FIG_MANNEQUIN, FIG_STRUCT,
                                   FIG_GRID};
    for (int i = 0; i < 4; i++) {
        UiRect r = ui_rect(x, *y + (float)i * 30.0f, w, 26.0f);
        if (wg_chip(u, r, UI_ID + i, ln[i], (a->layers & lb[i]) != 0))
            a->layers ^= lb[i];
    }
    row_gap(y, 4 * 30.0f + 8.0f);
    ui_text(u, x, *y, 10.5f, FONT_REGULAR, C_DIM,
            "Las capas no cambian el dibujo: lo explican.");
    row_gap(y, 24.0f);
}

static void studio_inspector(App *a, UiRect c) {
    Ui *u = &a->ui;
    ui_rrect(u, c, 14.0f, C_SURF);
    ui_rrect_outline(u, c, 14.0f, 1.0f, ui_alpha(C_LINE, 0.9f));
    float x = c.x + 16, w = c.w - 32;
    int t = wg_tabs(u, ui_rect(x, c.y + 8, w, 34), UI_ID, TABS, 5, a->tab);
    if (t >= 0) {
        a->tab = t;
        a->scroll = 0;
    }
    float view_top = c.y + 46;
    float view_bottom = c.y + c.h - 10;
    float y = view_top - a->scroll;
    ui_flush();
    gfx_scissor((c.x + 1) * u->dens, view_top * u->dens,
                (c.w - 2) * u->dens, (view_bottom - view_top) * u->dens);
    switch (a->tab) {
        case 0: tab_cuerpo(a, x, &y, w); break;
        case 1: tab_rostro(a, x, &y, w); break;
        case 2: tab_pelo(a, x, &y, w); break;
        case 3: tab_ropa(a, x, &y, w); break;
        default: tab_estilo(a, x, &y, w); break;
    }
    ui_flush();
    gfx_scissor_off();
    float content_h = (y + a->scroll) - view_top + 8.0f;
    float maxs = content_h - (view_bottom - view_top);
    if (maxs < 0.0f) maxs = 0.0f;
    a->scroll_max = maxs;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
    if (a->scroll_max > 0.5f) {
        UiRect track = ui_rect(c.x + c.w - 8, view_top, 8,
                               view_bottom - view_top);
        int sb_id = UI_ID + 950;
        if (ui_hit(u, track) && u->just_down) u->active = sb_id;
        if (u->active == sb_id && u->down) {
            float t = (u->my - track.y) / track.h;
            if (t < 0.0f) t = 0.0f;
            if (t > 1.0f) t = 1.0f;
            a->scroll = t * a->scroll_max;
        }
        ui_rrect(u, ui_rect(c.x + c.w - 5, view_top, 3,
                            view_bottom - view_top), 2.0f, C_LINE);
        float th = (view_bottom - view_top) *
                   ((view_bottom - view_top) /
                    ((view_bottom - view_top) + a->scroll_max));
        if (th < 24.0f) th = 24.0f;
        float ty = view_top +
                   (view_bottom - view_top - th) *
                       (a->scroll / a->scroll_max);
        ui_rrect(u, ui_rect(c.x + c.w - 6, ty, 5, th), 2.5f, C_ACCENT);
    }
}

void scr_studio(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;

    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Estudio");
    if (ui_button(u, ui_rect(x + w - 164, y + 4, 164, 30), UI_ID + 1050,
                  "Validar anatomía", BTN_SOFT))
        app_go(a, SC_REVIEW);
    char sub[160];
    snprintf(sub, sizeof(sub), "%s · %s · %.1f cabezas", a->ch.name,
             char_style_name(a->ch.style), (double)a->ch.heads);
    ui_text_w(u, x, y + 32, w, 12.0f, FONT_REGULAR, C_MUTED, 0, sub);
    UiRect nameb =
        ui_rect(x + ui_measure(u, 12.0f, FONT_REGULAR, sub) + 8, y + 28, 46, 20);
    if (wg_chip(u, nameb, UI_ID, "otro", false)) {
        uint32_t s = a->rng;
        snprintf(a->ch.name, sizeof(a->ch.name), "%s", char_random_name(&s));
        a->rng = s;
    }

    bool compact = w < 720.0f;
    float body_y, body_h;
    if (compact) {
        float bw3 = (w - 16.0f) / 3.0f;
        if (ui_button(u, ui_rect(x, y + 58, bw3, 34), UI_ID, "Azar",
                      BTN_SOFT))
            app_randomize(a);
        if (ui_button(u, ui_rect(x + bw3 + 8, y + 58, bw3, 34), UI_ID,
                      "Guardar", BTN_SOFT))
            app_save_character(a);
        if (ui_button(u, ui_rect(x + (bw3 + 8) * 2.0f, y + 58, bw3, 34), UI_ID,
                      "Ficha PNG", BTN_PRIMARY))
            app_request_sheet(a);
        body_y = y + 104;
        body_h = y + h - body_y;
    } else {
        body_y = y + 66;
        body_h = h - 66;
    }
    bool wide = a->desktop && w > 820.0f;
    UiRect canvas, insp;
    if (wide) {
        float iw = 330.0f;
        canvas = ui_rect(x, body_y, w - iw - 16, body_h);
        insp = ui_rect(x + canvas.w + 16, body_y, iw, body_h);
    } else {
        float ch = body_h * 0.56f;
        canvas = ui_rect(x, body_y, w, ch);
        insp = ui_rect(x, body_y + ch + 12, w, body_h - ch - 12);
    }
    studio_canvas(a, canvas);
    studio_inspector(a, insp);
}
