/**
 * @file screens_modules.c
 * @brief Hub nativo de módulos de la base: referencias, mallas, calibración,
 *        prueba 3D y consultas Perchance en cuarentena.
 *
 * Inicio conserva su botón único. Esta pantalla no aprobaba la base ni el
 * personaje 3D: muestra los módulos y la calidad graduada real (sin veto por perfección).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <ctype.h>
#include <sys/stat.h>
#include <windows.h>

#include "palette.h"
#include "menu.h"
#include "platform.h"
#include "screens.h"
#include "widgets.h"

static char g_status[32768];
static int g_loaded = 0;
static int g_tab = 3;
static int g_qsel = 0;
static int g_qlast = -1;
static char g_qedit[768];

#define MOD_TAB_COUNT 11
static const char *MOD_TABS[MOD_TAB_COUNT] = {"Resumen", "Referencias", "Mallas", "Resultado", "Prueba 3D", "Buscar fotos", "T3-RGB", "Tamaño", "Laboratorio", "Pose", "Perchance IA"};

void scr_modules_set_tab(int tab) {
    if (tab < 0 || tab >= MOD_TAB_COUNT) tab = 0;
    g_tab = tab; g_qlast = -1;
}
int scr_modules_get_tab(void) { return g_tab; }

static int mod_read(void) {
    /* Ruta anclada al ejecutable, no al CWD. Los diálogos nativos pueden
     * cambiar el directorio de trabajo y antes eso hacía que la UI quedara
     * congelada en el último estado leído. */
    char exe[MAX_PATH] = "", primary[MAX_PATH * 2] = "", fallback[MAX_PATH * 2] = "";
    GetModuleFileNameA(NULL, exe, (DWORD)sizeof(exe));
    char *slash = strrchr(exe, '\\'); if (slash) *slash = 0;
    snprintf(primary, sizeof(primary), "%s\\..\\docs\\references\\UI_MODULES_STATUS.txt", exe);
    snprintf(fallback, sizeof(fallback), "%s\\..\\..\\docs\\references\\UI_MODULES_STATUS.txt", exe);
    const char *paths[] = {primary, fallback, "docs\\references\\UI_MODULES_STATUS.txt", "..\\docs\\references\\UI_MODULES_STATUS.txt", "dist\\..\\docs\\references\\UI_MODULES_STATUS.txt", "app\\src\\main\\assets\\UI_MODULES_STATUS.txt", NULL};
    FILE *f = NULL;
    for (int i = 0; paths[i] && !f; ++i) f = fopen(paths[i], "rb");
    if (!f) return g_loaded;
    /* Nunca pintar un archivo vacío/a medio reemplazar: la UI se muestra
     * continuamente mientras el pipeline publica su estado. Leer en un búfer
     * aparte y aceptar sólo un documento completo con sello final. Si el
     * lector coincide con un instante de reemplazo, conserva el último estado
     * válido y vuelve a intentarlo en el siguiente fotograma. */
    char next[32768];
    size_t n = fread(next, 1, sizeof(next) - 1, f);
    int failed = ferror(f); fclose(f); next[n] = 0;
    if (failed || n == 0 || next[n - 1] != '\n' || !strstr(next, "\ngenerated_at=")) return g_loaded;
    memcpy(g_status, next, n + 1); g_loaded = 1; return 1;
}

/** Copia el valor de una línea key=value del resumen. */
static int mget(const char *key, char *out, int cap) {
    if (cap > 0) out[0] = 0;
    int kl = (int)strlen(key); const char *p = g_status;
    while (*p) {
        const char *e = strchr(p, '\n'); int len = e ? (int)(e - p) : (int)strlen(p);
        if (len > kl && !strncmp(p, key, kl) && p[kl] == '=') {
            int n = len - kl - 1; if (n >= cap) n = cap - 1; if (n < 0) n = 0;
            memcpy(out, p + kl + 1, (size_t)n); out[n] = 0;
            while (n > 0 && (out[n - 1] == '\r' || out[n - 1] == '\n')) out[--n] = 0;
            return 1;
        }
        if (!e) break;
        p = e + 1;
    }
    return 0;
}
static int mint(const char *key, int def) { char b[48]; return mget(key, b, sizeof(b)) && b[0] ? atoi(b) : def; }
static float mflt(const char *key, float def) { char b[48]; return mget(key, b, sizeof(b)) && b[0] ? (float)atof(b) : def; }

static int open_doc(App *a, const char *rel) {
    if (plat_open_project_doc(rel)) return 1;
    app_toast(a, "No se pudo abrir el archivo; revisa que exista.");
    return 0;
}
static void open_folder(App *a, const char *rel) {
    if (!plat_open_project_doc(rel)) app_toast(a, "No se pudo abrir la carpeta.");
}
static void tab_resultado(App *a, float x, float y, float w, float h);

static void card_title(Ui *u, UiRect r, const char *title, uint32_t color) {
    ui_rrect(u, r, 12.0f, C_SURF); ui_rrect_outline(u, r, 12.0f, 1.0f, C_LINE);
    ui_text(u, r.x + 18, r.y + 14, 16.0f, FONT_SEMIBOLD, color, "%s", title);
}

static float draw_tabs(App *a, float x, float y, float w) {
    Ui *u = &a->ui; int cols = w < 800.0f ? 4 : MOD_TAB_COUNT; float gap = 8.0f;
    float tw = (w - gap * (float)(cols - 1)) / (float)cols;
    for (int i = 0; i < MOD_TAB_COUNT; ++i) {
        int col = i % cols, row = i / cols;
        UiRect r = ui_rect(x + (float)col * (tw + gap), y + (float)row * 39.0f, tw, 32.0f);
        if (ui_button(u, r, UI_ID + 7000 + i, MOD_TABS[i], i == g_tab ? BTN_PRIMARY : BTN_GHOST)) {
            g_tab = i; g_qlast = -1; u->focus = 0;
        }
    }
    return y + (float)((MOD_TAB_COUNT + cols - 1) / cols) * 39.0f + 8.0f;
}

/* --- Resumen ------------------------------------------------------------- */
static void tab_summary(App *a, float x, float y, float w, float h) {
    static const char *SUM_TITLES[6] = {"Referencias", "Medición y wireframe", "Malla topológica y anotaciones", "Resultado del personaje T3", "Modelo prueba 3D", "Buscar fotos reales"};
    static const int SUM_TARGET[6] = {1, 2, 2, 3, 4, 5};
    Ui *u = &a->ui; char a1[64], a2[64], a3[64]; char sv[96] = ""; mget("constrained_solver_status", sv, sizeof(sv));
    { char cal[300]; snprintf(cal, sizeof(cal), "Desarrollo aproximado · éxito útil %.1f%% (%d/%d) · observado directo %.1f%% · confianza ponderada %.1f%% · aprobación final pendiente", mflt("t3rgb_forma_exito_util_pct", 0), mint("t3rgb_forma_objetivos_usables", 0), mint("t3rgb_forma_objetivos_total", 0), mflt("t3rgb_forma_observado_directo_pct", 0), mflt("t3rgb_forma_confianza_ponderada_pct", 0));
      ui_text_w(u, x, y, w, 11.0f, FONT_SEMIBOLD, C_WARN, 0, cal); }
    float top = y + 38.0f; int cols = w >= 900.0f ? 3 : (w >= 560.0f ? 2 : 1); float gap = 12.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols, ch = 130.0f;
    for (int i = 0; i < 6; ++i) {
        UiRect r = ui_rect(x + (float)(i % cols) * (cw + gap), top + (float)(i / cols) * (ch + gap), cw, ch);
        card_title(u, r, SUM_TITLES[i], C_TEXT);
        char l1[160] = "", l2[160] = "";
        if (i == 0) { snprintf(l1, sizeof(l1), "%d/%d imágenes · %d paneles", mint("db_admitted",0), mint("db_images_total",0), mint("db_panels",0)); snprintf(l2, sizeof(l2), "%d candidatos evaluados · base local", mint("db_candidates",0)); }
        else if (i == 1) { snprintf(l1, sizeof(l1), "Wireframe %d/%d · consenso %d/%d paneles", mint("wire_valid",0), mint("wire_total",0), mint("consensus_valid",0), mint("consensus_panels",0)); snprintf(l2, sizeof(l2), "Exactitud sintética %.4f%% -> %.4f%% · %d filas a revisar", mflt("consensus_baseline_accuracy",0), mflt("consensus_improved_accuracy",0), mint("consensus_flagged",0)); }
        else if (i == 2) { snprintf(l1, sizeof(l1), "%d vértices · %d triángulos", mint("topo_vertices",0), mint("topo_triangles",0)); snprintf(l2, sizeof(l2), "%d CSV · val %s · solver %s", mint("topo_annotations",0), mint("topo_annotations_valid",0) ? "PASS" : "PENDIENTE", strstr(sv,"NO_PASA") ? "NO PASA" : (strstr(sv,"CANDIDATO") ? "PASA" : (sv[0] ? "REGISTRADO" : "PENDIENTE"))); }
        else if (i == 3) { snprintf(l1, sizeof(l1), "Render visible · %d cambio(s) aplicado(s)", mint("t3rgb_result_changed_count",0)); snprintf(l2, sizeof(l2), "GLB reimportado: %s · exportado: %s", mint("t3rgb_result_glb_ok",0) ? "OK" : "pendiente", mint("t3rgb_result_exported",0) ? "sí" : "no"); }
        else if (i == 4) { char fst[64] = ""; mget("fit_status", fst, sizeof(fst)); snprintf(l1, sizeof(l1), "Hull prueba: %d triángulos", mint("test_triangles",0)); snprintf(l2, sizeof(l2), "Ajuste geométrico: %s", strstr(fst, "INVALIDADO") ? "INVALIDADO por movimiento" : (mint("fit_accepted",0) ? "ACEPTADO APROX." : "RECHAZADO")); }
        else { snprintf(l1, sizeof(l1), "%d consultas · %d activas", mint("perch_queries",0), mint("perch_enabled",0)); snprintf(l2, sizeof(l2), "%d candidatos en cuarentena · no canónicos", mint("perch_candidates",0)); }
        ui_text_w(u, r.x + 18, r.y + 42, r.w - 36, 11.5f, FONT_SEMIBOLD, C_TEXT, 0, l1);
        ui_text_w(u, r.x + 18, r.y + 64, r.w - 36, 9.8f, FONT_REGULAR, C_MUTED, 0, l2);
        if (ui_button(u, ui_rect(r.x + 18, r.y + 88, r.w - 36, 28), UI_ID + 7100 + i, "Abrir módulo", BTN_SOFT)) { g_tab = SUM_TARGET[i]; g_qlast = -1; u->focus = 0; }
    }
    (void)a1; (void)a2; (void)a3;
}

/* --- Referencias ---------------------------------------------------------- */
static void tab_refs(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; UiRect r = ui_rect(x, y, w, 336.0f); card_title(u, r, "Base de referencias local", C_ACCENT);
    char msg[380] = ""; mget("db_message", msg, sizeof(msg));
    ui_text_w(u, r.x + 20, r.y + 52, r.w - 40, 11.5f, FONT_REGULAR, C_TEXT, 0, msg[0] ? msg : "La base aún no se ha generado. Usa el botón de Inicio.");
    char l1[200], l2[200], l3[200];
    snprintf(l1, sizeof(l1), "%d/%d imágenes admitidas · %d paneles · %d candidatos evaluados", mint("db_admitted",0), mint("db_images_total",0), mint("db_panels",0), mint("db_candidates",0));
    snprintf(l2, sizeof(l2), "IA local en CPU, sin Internet · estado: %s", mint("db_completed",0) ? "completado" : "pendiente/en curso");
    snprintf(l3, sizeof(l3), "Calidad en desarrollo · R1–R6 pendientes de revisión · R7 0/368233 · aprobación final pendiente");
    ui_text_w(u, r.x + 20, r.y + 88, r.w - 40, 11.5f, FONT_SEMIBOLD, C_TEXT, 0, l1);
    ui_text_w(u, r.x + 20, r.y + 118, r.w - 40, 10.5f, FONT_REGULAR, C_MUTED, 0, l2);
    ui_text_w(u, r.x + 20, r.y + 142, r.w - 40, 10.5f, FONT_SEMIBOLD, C_WARN, 0, l3);
    { char cl[220]; snprintf(cl, sizeof(cl), "Consenso cruzado %d/%d paneles · exactitud sintética %.4f%% -> %.4f%% (LOO) · %d filas a revisar", mint("consensus_valid",0), mint("consensus_panels",0), mflt("consensus_baseline_accuracy",0), mflt("consensus_improved_accuracy",0), mint("consensus_flagged",0)); ui_text_w(u, r.x + 20, r.y + 214, r.w - 40, 10.4f, FONT_SEMIBOLD, C_GOOD, 0, cl); }
    ui_text_wrap(u, ui_rect(r.x + 20, r.y + 240, r.w - 40, 42), 10.2f, FONT_REGULAR, C_MUTED, 1.5f,
              "Proceso: imágenes locales -> TrazoIntake adaptativo (BiRefNet ONNX local + GrabCut) -> REFERENCE_DB.json/SQLite -> TrazoWire -> TrazoWireDense -> TrazoWireMesh -> TrazoReview. Un solo botón en Inicio inicia todo; esta pantalla presenta los resultados y enlaces.");
    float gap = 10.0f, bw = (r.w - 40 - gap * 2) / 3.0f;
    if (ui_button(u, ui_rect(r.x + 20, r.y + 286, bw, 36), UI_ID + 7201, "Abrir TrazoReview", BTN_PRIMARY)) open_doc(a, "docs\\review\\index.html");
    if (ui_button(u, ui_rect(r.x + 20 + bw + gap, r.y + 286, bw, 36), UI_ID + 7202, "Abrir REFERENCE_DB.json", BTN_SOFT)) open_doc(a, "docs\\references\\reference_database\\REFERENCE_DB.json");
    if (ui_button(u, ui_rect(r.x + 20 + 2 * (bw + gap), r.y + 286, bw, 36), UI_ID + 7203, "Abrir carpeta de revisión", BTN_SOFT)) open_folder(a, "docs\\review");
    (void)h;
}

/* --- Mallas --------------------------------------------------------------- */
static void tab_meshes(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; float gap = 12.0f; float cw = w >= 880.0f ? (w - gap) / 2.0f : w;
    float ch = 268.0f;
    UiRect d = ui_rect(x, y, cw, ch); card_title(u, d, "Malla densa v2 · anchos y contornos", C_ACCENT);
    char l1[200], l2[200], l3[200];
    { char ver[24] = ""; mget("dense_version", ver, sizeof(ver)); snprintf(l1, sizeof(l1), "Plan v%s · 401 filas × 9 columnas por tramo", ver); }
    snprintf(l2, sizeof(l2), "%d/%d paneles · %d puntos de grid · %d de contorno", mint("dense_valid",0), mint("dense_total",0), mint("dense_grid",0), mint("dense_contour",0));
    snprintf(l3, sizeof(l3), "%d aristas longitudinales · todos los contornos cada 2 px", mint("dense_edges",0));
    ui_text_w(u, d.x + 18, d.y + 46, d.w - 36, 11.0f, FONT_SEMIBOLD, C_TEXT, 0, l1);
    ui_text_w(u, d.x + 18, d.y + 70, d.w - 36, 10.0f, FONT_REGULAR, C_MUTED, 0, l2);
    ui_text_w(u, d.x + 18, d.y + 92, d.w - 36, 10.0f, FONT_REGULAR, C_MUTED, 0, l3);
    ui_text_wrap(u, ui_rect(d.x + 18, d.y + 118, d.w - 36, 58), 9.6f, FONT_REGULAR, C_WARN, 1.5f, "Es una malla 2D de la silueta observada (ropa/pelo/pose); no es anatomía interna ni validación R1–R6/R7.");
    float bw = (d.w - 36 - gap * 2) / 3.0f;
    if (ui_button(u, ui_rect(d.x + 18, d.y + 212, bw, 34), UI_ID + 7301, "Overlay", BTN_SOFT)) open_doc(a, "docs\\references\\wireframe_dense\\referencia_azul_vestido_e79bff80c5_panel_1.png");
    if (ui_button(u, ui_rect(d.x + 18 + bw + gap, d.y + 212, bw, 34), UI_ID + 7302, "Plan v2", BTN_SOFT)) open_doc(a, "docs\\references\\WIREFRAME_DENSE_PLAN.json");
    if (ui_button(u, ui_rect(d.x + 18 + 2 * (bw + gap), d.y + 212, bw, 34), UI_ID + 7303, "Carpeta", BTN_SOFT)) open_folder(a, "docs\\references\\wireframe_dense");
    UiRect t = ui_rect(x + (w >= 880.0f ? cw + gap : 0.0f), y + (w >= 880.0f ? 0.0f : ch + gap), cw, ch); card_title(u, t, "Malla topológica v3.1 · anotaciones", C_GOOD);
    { char ver[24] = ""; mget("topo_version", ver, sizeof(ver)); snprintf(l1, sizeof(l1), "Plan v%s · %d/%d paneles", ver, mint("topo_valid",0), mint("topo_total",0)); }
    snprintf(l2, sizeof(l2), "%d vértices · %d triángulos · %d aristas", mint("topo_vertices",0), mint("topo_triangles",0), mint("topo_edges",0));
    snprintf(l3, sizeof(l3), "%d aristas de borde · %d no-manifold · checks %s", mint("topo_boundary",0), mint("topo_nonmanifold",0), mint("topo_checks",0) ? "PASS" : "pendiente");
    ui_text_w(u, t.x + 18, t.y + 46, t.w - 36, 11.0f, FONT_SEMIBOLD, C_TEXT, 0, l1);
    ui_text_w(u, t.x + 18, t.y + 70, t.w - 36, 10.0f, FONT_REGULAR, C_MUTED, 0, l2);
    ui_text_w(u, t.x + 18, t.y + 92, t.w - 36, 10.0f, FONT_REGULAR, C_MUTED, 0, l3);
    snprintf(l2, sizeof(l2), "%d filas de anotación CSV == vértices · validación %s", mint("topo_annotations",0), mint("topo_annotations_valid",0) ? "PASS" : "PENDIENTE");
    ui_text_w(u, t.x + 18, t.y + 116, t.w - 36, 10.0f, FONT_SEMIBOLD, C_GOOD, 0, l2);
    ui_text_wrap(u, ui_rect(t.x + 18, t.y + 140, t.w - 36, 40), 9.6f, FONT_REGULAR, C_WARN, 1.5f, "Triangulación 2D de silueta, no anatomía interna ni malla 3D; IDs V/E/T por panel, no mezclar versiones.");
    float bw4 = (t.w - 36 - gap * 3) / 4.0f;
    if (ui_button(u, ui_rect(t.x + 18, t.y + 212, bw4, 34), UI_ID + 7311, "Overlay", BTN_SOFT)) open_doc(a, "docs\\references\\wireframe_mesh\\referencia_azul_vestido_e79bff80c5_panel_1.png");
    if (ui_button(u, ui_rect(t.x + 18 + (bw4 + gap), t.y + 212, bw4, 34), UI_ID + 7312, "Plan v3.1", BTN_SOFT)) open_doc(a, "docs\\references\\WIREFRAME_MESH_PLAN.json");
    if (ui_button(u, ui_rect(t.x + 18 + 2 * (bw4 + gap), t.y + 212, bw4, 34), UI_ID + 7313, "Anotaciones", BTN_SOFT)) open_doc(a, "docs\\references\\wireframe_mesh\\referencia_azul_vestido_e79bff80c5_panel_1_vertex_annotations.csv");
    if (ui_button(u, ui_rect(t.x + 18 + 3 * (bw4 + gap), t.y + 212, bw4, 34), UI_ID + 7314, "Carpeta", BTN_SOFT)) open_folder(a, "docs\\references\\wireframe_mesh");
    float wy = y + (w >= 880.0f ? ch + gap : 2.0f * (ch + gap));
    UiRect wc = ui_rect(x, wy, w, 148.0f); card_title(u, wc, "Wireframe v1 · landmarks, segmentos y bandas", C_ACCENT);
    { char ver[24] = ""; mget("wire_version", ver, sizeof(ver)); snprintf(l1, sizeof(l1), "Plan v%s · %d/%d paneles · %d–%d landmarks válidos · %d–%d/12 segmentos válidos · %d bandas · escala fija", ver, mint("wire_valid",0), mint("wire_total",0), mint("wire_landmarks_min",0), mint("wire_landmarks_max",0), mint("wire_segments_min",0), mint("wire_segments_max",0), mint("wire_bands",0)); }
    ui_text_w(u, wc.x + 18, wc.y + 44, wc.w - 36, 10.4f, FONT_SEMIBOLD, C_TEXT, 0, l1);
    ui_text_w(u, wc.x + 18, wc.y + 66, wc.w - 36, 9.6f, FONT_REGULAR, C_WARN, 0, "Esqueleto/medida 2D: ausente = null/motivo (no cero inventado); no sustituye la malla topológica ni valida R1–R6/R7.");
    float bwv = (wc.w - 36 - gap * 3) / 4.0f;
    if (ui_button(u, ui_rect(wc.x + 18, wc.y + 102, bwv, 32), UI_ID + 7321, "Overlay v1", BTN_SOFT)) open_doc(a, "docs\\references\\wireframe\\referencia_azul_vestido_e79bff80c5_panel_1.png");
    if (ui_button(u, ui_rect(wc.x + 18 + (bwv + gap), wc.y + 102, bwv, 32), UI_ID + 7322, "Plan v1", BTN_SOFT)) open_doc(a, "docs\\references\\WIREFRAME_MEASUREMENT_PLAN.json");
    if (ui_button(u, ui_rect(wc.x + 18 + 2 * (bwv + gap), wc.y + 102, bwv, 32), UI_ID + 7323, "Medidas JSON", BTN_SOFT)) open_doc(a, "docs\\references\\wireframe\\WIREFRAME_MEASUREMENTS.json");
    if (ui_button(u, ui_rect(wc.x + 18 + 3 * (bwv + gap), wc.y + 102, bwv, 32), UI_ID + 7324, "Carpeta", BTN_SOFT)) open_folder(a, "docs\\references\\wireframe");
    (void)h;
}

/* --- Resultado: el render real y el control de proporción viven en la app.
 * El diagnóstico de calibración quedó como evidencia CLI; esta pestaña muestra
 * el cuerpo editable, no métricas. */

/* --- Prueba 3D ------------------------------------------------------------ */
static void tab_test3d(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; UiRect r = ui_rect(x, y, w, 315.0f); card_title(u, r, "Modelo prueba · hull visual frame 0", C_ACCENT);
    char st[160] = ""; mget("test_status", st, sizeof(st));
    char l1[200], l2[200], l3[200];
    snprintf(l1, sizeof(l1), "Estado: %s · NO es producto ni base anatómica aprobada", st[0] ? st : "SIN_MODELO");
    snprintf(l2, sizeof(l2), "%d vértices · %d triángulos · %d componente(s) · borde %d · no-manifold %d", mint("test_vertices",0), mint("test_triangles",0), mint("test_components",0), mint("test_boundary",0), mint("test_nonmanifold",0));
    { char sha[32] = ""; mget("test_glb_sha", sha, sizeof(sha)); snprintf(l3, sizeof(l3), "Silueta .9825/.9848/.9802 · GLB SHA %s… · sin anatomía fina, textura, rig ni R7", sha); }
    ui_text_w(u, r.x + 20, r.y + 52, r.w - 40, 11.2f, FONT_SEMIBOLD, C_WARN, 0, l1);
    ui_text_w(u, r.x + 20, r.y + 84, r.w - 40, 11.0f, FONT_SEMIBOLD, C_TEXT, 0, l2);
    ui_text_w(u, r.x + 20, r.y + 112, r.w - 40, 10.0f, FONT_REGULAR, C_MUTED, 0, l3);
    ui_text_wrap(u, ui_rect(r.x + 20, r.y + 142, r.w - 40, 58), 10.0f, FONT_REGULAR, C_MUTED, 1.6f, "Mejor set para 3D: frame0 del video original y sus tres vistas/máscaras. La retícula Gemini no es verdad 3D; MPFB es una base de desarrollo con confianza por graduar. Es un envoltorio de silueta, no un personaje aprobado.");
    { char fb[240], fst[64] = ""; mget("fit_status", fst, sizeof(fst)); snprintf(fb, sizeof(fb), "Ajuste geométrico: %s · frente %.4f -> %.4f · perfil %.4f -> %.4f", strstr(fst, "INVALIDADO") ? "INVALIDADO por movimiento no modelado" : (mint("fit_accepted",0) ? "ACEPTADO_APROX" : "RECHAZADO"), mflt("fit_front_iou_before",0), mflt("fit_front_iou_after",0), mflt("fit_side_iou_before",0), mflt("fit_side_iou_after",0)); ui_text_w(u, r.x + 20, r.y + 220, r.w - 40, 9.4f, FONT_SEMIBOLD, C_WARN, 0, fb); }
    float gap = 10.0f, bw = (r.w - 40 - gap * 3) / 4.0f; float by = r.y + 260.0f;
    if (ui_button(u, ui_rect(r.x + 20, by, bw, 36), UI_ID + 7501, "Vista previa", BTN_SOFT)) open_doc(a, "assets\\models\\test_hull_frame0\\test_model_preview.png");
    if (ui_button(u, ui_rect(r.x + 20 + bw + gap, by, bw, 36), UI_ID + 7502, "Abrir GLB", BTN_SOFT)) open_doc(a, "assets\\models\\test_hull_frame0\\trazo_test_hull_frame0.glb");
    if (ui_button(u, ui_rect(r.x + 20 + 2 * (bw + gap), by, bw, 36), UI_ID + 7503, "Manifiesto", BTN_SOFT)) open_doc(a, "assets\\models\\test_hull_frame0\\TEST_MODEL_MANIFEST.json");
    if (ui_button(u, ui_rect(r.x + 20 + 3 * (bw + gap), by, bw, 36), UI_ID + 7504, "Informe", BTN_SOFT)) open_doc(a, "docs\\INFORME_MODELO_PRUEBA.md");
    (void)h;
}

/* --- Perchance ------------------------------------------------------------ */
typedef struct { char id[16]; char text[768]; int enabled; } ModQuery;

static int mod_queries(ModQuery *q, int max) {
    int n = 0;
    for (int i = 1; i <= max; ++i) {
        char key[32], val[1200]; snprintf(key, sizeof(key), "perch_q%03d", i);
        if (!mget(key, val, sizeof(val))) break;
        char *p1 = strchr(val, '|'); if (!p1) continue; *p1 = 0;
        char *p2 = strchr(p1 + 1, '|'); if (!p2) continue; *p2 = 0;
        snprintf(q[n].id, sizeof(q[n].id), "%s", val); snprintf(q[n].text, sizeof(q[n].text), "%s", p1 + 1); q[n].enabled = atoi(p2 + 1); n++;
    }
    return n;
}

static void mod_clean_arg(const char *in, char *out, int cap) {
    int j = 0;
    for (int i = 0; in[i] && j < cap - 1; ++i) {
        char c = in[i]; if (c == '"' || c == '\\' || c == '\r' || c == '\n') c = '\''; out[j++] = c;
    }
    out[j] = 0;
}
static int mod_tool(const char *script, const char *args) {
    char cmd[1400]; snprintf(cmd, sizeof(cmd), "trazo\\tools\\%s %s", script, args ? args : "");
    return plat_run_tool(cmd);
}
static void mod_refresh(void) { char none[1] = ""; plat_run_tool("trazo\\tools\\trazo_ui_status.py"); mod_read(); (void)none; }
void scr_modules_refresh_status(void) { mod_refresh(); }

static void tab_perchance(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; ModQuery qs[40]; int n = mod_queries(qs, 40); if (n < 1) { ui_text_w(u, x, y, w, 11.0f, FONT_REGULAR, C_MUTED, 0, "No hay consultas Perchance en el estado. Abre la app desde la raíz del proyecto; el estado se actualiza automáticamente."); return; }
    if (g_qsel >= n) g_qsel = n - 1;
    if (g_qsel < 0) g_qsel = 0;
    if (g_qlast != g_qsel) { snprintf(g_qedit, sizeof(g_qedit), "%s", qs[g_qsel].text); g_qlast = g_qsel; }
    ui_text_w(u, x, y, w, 11.0f, FONT_SEMIBOLD, C_WARN, 0, "Candidatos SINTÉTICOS en cuarentena: IA por Internet. No son referencias canónicas, no se miden y no son verdad R1–R6/R7.");
    float top = y + 32.0f; float lw = w >= 900.0f ? w * 0.44f : w; float rx = w >= 900.0f ? x + lw + 16.0f : x; float rw = w >= 900.0f ? w - lw - 16.0f : w;
    int shown = n < 18 ? n : 18; float card_h = 62.0f + (float)shown * 28.0f; if (card_h < 310.0f) card_h = 310.0f; if (card_h > 566.0f) card_h = 566.0f;
    float ry = top;
    UiRect left = ui_rect(x, top, lw, card_h); ui_rrect(u, left, 12.0f, C_SURF); ui_rrect_outline(u, left, 12.0f, 1.0f, C_LINE);
    ui_text(u, left.x + 16, left.y + 12, 13.0f, FONT_SEMIBOLD, C_TEXT, "Consultas · haz clic para seleccionar");
    for (int i = 0; i < n && i < 18; ++i) {
        char lab[230]; snprintf(lab, sizeof(lab), "%s  %s  %s", qs[i].enabled ? "[ON]" : "[OFF]", qs[i].id, qs[i].text);
        if (ui_button(u, ui_rect(left.x + 12, left.y + 42 + (float)i * 28.0f, left.w - 24, 25.0f), UI_ID + 7600 + i, lab, i == g_qsel ? BTN_SOFT : BTN_GHOST)) { g_qsel = i; g_qlast = -1; u->focus = 0; }
    }
    if (w < 900.0f) ry = top + 320.0f;
    UiRect right = ui_rect(rx, ry, rw, card_h); ui_rrect(u, right, 12.0f, C_SURF); ui_rrect_outline(u, right, 12.0f, 1.0f, C_LINE);
    char ttl[200]; snprintf(ttl, sizeof(ttl), "Editar consulta %s · %s", qs[g_qsel].id, qs[g_qsel].enabled ? "activa" : "desactivada");
    ui_text(u, right.x + 16, right.y + 12, 13.0f, FONT_SEMIBOLD, C_ACCENT, "%s", ttl);
    ui_text_field(u, ui_rect(right.x + 16, right.y + 40, right.w - 32, 34), g_qedit, sizeof(g_qedit), UI_ID + 7650);
    ui_text_wrap(u, ui_rect(right.x + 16, right.y + 78, right.w - 32, 30), 9.5f, FONT_REGULAR, C_MUTED, 1.0f, "Edita el texto y guarda. Añadir nueva usa este texto; Quitar elimina la consulta seleccionada.");
    float gap = 8.0f, bw = (right.w - 32 - gap * 2) / 3.0f; float by = right.y + 112.0f;
    if (ui_button(u, ui_rect(right.x + 16, by, bw, 30), UI_ID + 7651, "Guardar cambio", BTN_PRIMARY)) {
        char safe[768], args[1100]; mod_clean_arg(g_qedit, safe, sizeof(safe)); snprintf(args, sizeof(args), "edit %s \"%s\"", qs[g_qsel].id, safe);
        if (mod_tool("trazo_perchance.py", args)) { mod_refresh(); app_toast(a, "Consulta modificada"); g_qlast = -1; } else app_toast(a, "No se pudo modificar la consulta");
    }
    if (ui_button(u, ui_rect(right.x + 16 + bw + gap, by, bw, 30), UI_ID + 7652, "Añadir nueva", BTN_SOFT)) {
        char safe[768], args[1100]; mod_clean_arg(g_qedit, safe, sizeof(safe)); snprintf(args, sizeof(args), "add \"%s\"", safe);
        if (mod_tool("trazo_perchance.py", args)) { mod_refresh(); app_toast(a, "Consulta añadida"); g_qlast = -1; } else app_toast(a, "No se pudo añadir la consulta");
    }
    if (ui_button(u, ui_rect(right.x + 16 + 2 * (bw + gap), by, bw, 30), UI_ID + 7653, "Quitar seleccionada", BTN_SOFT)) {
        char args[128]; snprintf(args, sizeof(args), "remove %s", qs[g_qsel].id);
        if (mod_tool("trazo_perchance.py", args)) { mod_refresh(); app_toast(a, "Consulta eliminada"); g_qlast = -1; } else app_toast(a, "No se pudo quitar la consulta");
    }
    by += 38.0f;
    if (ui_button(u, ui_rect(right.x + 16, by, bw, 30), UI_ID + 7654, qs[g_qsel].enabled ? "Desactivar" : "Activar", BTN_SOFT)) {
        char args[128]; snprintf(args, sizeof(args), "%s %s", qs[g_qsel].enabled ? "disable" : "enable", qs[g_qsel].id);
        if (mod_tool("trazo_perchance.py", args)) { mod_refresh(); app_toast(a, "Estado de consulta cambiado"); g_qlast = -1; } else app_toast(a, "No se pudo cambiar el estado");
    }
    if (ui_button(u, ui_rect(right.x + 16 + bw + gap, by, bw, 30), UI_ID + 7655, "Generar en cuarentena", BTN_SOFT)) {
        if (!qs[g_qsel].enabled) app_toast(a, "Consulta desactivada: actívala antes de generar");
        else { char gcmd[320]; snprintf(gcmd, sizeof(gcmd), "trazo\\tools\\trazo_perchance.py run %s", qs[g_qsel].id); if (plat_start_tool(gcmd)) app_toast(a, "Generación Perchance iniciada en cuarentena; el estado se actualizará automáticamente"); else app_toast(a, "No se pudo iniciar la generación Perchance"); }
    }
    if (ui_button(u, ui_rect(right.x + 16 + 2 * (bw + gap), by, bw, 30), UI_ID + 7656, "Abrir Perchance", BTN_SOFT)) { if (!plat_open_file("https://perchance.org/ai-text-to-image-generator")) app_toast(a, "No se pudo abrir Perchance"); }
    by += 38.0f;
    if (ui_button(u, ui_rect(right.x + 16, by, bw, 30), UI_ID + 7657, "Abrir JSON", BTN_SOFT)) open_doc(a, "..\\refs_privadas\\perchance_consultas.json");
    if (ui_button(u, ui_rect(right.x + 16 + bw + gap, by, bw, 30), UI_ID + 7658, "Abrir carpeta", BTN_SOFT)) open_folder(a, "..\\refs_privadas\\perchance");
    char info[240]; snprintf(info, sizeof(info), "%d consultas · %d activas · %d candidatos en cuarentena · %d canónicos", n, mint("perch_enabled",0), mint("perch_candidates",0), mint("perch_canonical",0));
    ui_text_wrap(u, ui_rect(x, top + card_h + 10.0f, w, 22), 10.0f, FONT_REGULAR, C_MUTED, 1.0f, info);
    ui_text_wrap(u, ui_rect(x, top + card_h + 32.0f, w, 46), 9.8f, FONT_REGULAR, C_DIM, 1.4f, "Fuente IA: https://perchance.org/ai-text-to-image-generator · Chrome normal con perfil temporal; no se saltan verificaciones. El resultado es sintético y sólo queda en cuarentena, no se mide ni es referencia real.");
    (void)h;
}

static void tab_t3rgb(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; UiRect r = ui_rect(x, y, w, 490.0f);
    card_title(u, r, "Motor T3-RGB · evidencia local (no producto aprobado)", C_ACCENT);
    char b[512], s1[24] = "", s2[24] = "", s3[24] = "", kind[48] = "", nstatus[80] = "", ntime[48] = "", nrep[220] = "", auditv[80] = "", jpsign[16] = "";
    mget("t3rgb_report_hashes_ok", s1, sizeof(s1)); mget("t3rgb_report_consistent", s2, sizeof(s2)); mget("t3rgb_report_t3_hash_ok", s3, sizeof(s3));
    snprintf(b, sizeof(b), "Informe local: %d etapas · hashes %s · consistencia %s · hash T3 %s", mint("t3rgb_report_stage_count", 0), atoi(s1) ? "OK" : "REVISAR", atoi(s2) ? "OK" : "REVISAR", atoi(s3) ? "OK" : "REVISAR");
    ui_text_w(u, r.x + 20, r.y + 50, r.w - 40, 11.5f, FONT_SEMIBOLD, C_TEXT, 0, b);
    snprintf(b, sizeof(b), "Observación unificada: %d detecciones · %d siluetas · %d emparejadas · %d sólo landmarks", mint("t3rgb_unified_detections", 0), mint("t3rgb_unified_silhouettes", 0), mint("t3rgb_unified_matched", 0), mint("t3rgb_unmatched_detections", 0));
    ui_text_w(u, r.x + 20, r.y + 78, r.w - 40, 11.0f, FONT_REGULAR, C_TEXT, 0, b);
    snprintf(b, sizeof(b), "Fusión multimodal: A dual limpia %d · B sólo landmarks %d · C dual dudosa %d (cribado heurístico, no pose validada)", mint("t3rgb_fusion_A", 0), mint("t3rgb_fusion_B", 0), mint("t3rgb_fusion_C", 0));
    ui_text_w(u, r.x + 20, r.y + 102, r.w - 40, 10.5f, FONT_REGULAR, C_MUTED, 0, b);
    snprintf(b, sizeof(b), "Solver: %.4f → %.4f IoU · landmarks %.2f → %.2f px (%d paneles) · %s", mflt("t3rgb_solver_iou_before", 0), mflt("t3rgb_solver_iou_after", 0), mflt("t3rgb_solver_landmark_before_px", 0), mflt("t3rgb_solver_landmark_after_px", 0), mint("t3rgb_solver_n", 0), mflt("t3rgb_solver_iou_after", 0) > mflt("t3rgb_solver_iou_before", 0) ? "mejora de alineación" : "sin mejora");
    ui_text_w(u, r.x + 20, r.y + 126, r.w - 40, 10.5f, FONT_SEMIBOLD, C_GOOD, 0, b);
    snprintf(b, sizeof(b), "Cuerpo sin ropa: %d/8 poses con cobertura corporal · %d anchuras calibradas (dispersión alta) · Pointmap %d poses (rango Z no es espesor)", mint("t3rgb_nude_usable_poses", 0), mint("t3rgb_body_width_valid", 0), mint("t3rgb_pointmap_poses", 0));
    ui_text_w(u, r.x + 20, r.y + 150, r.w - 40, 10.5f, FONT_REGULAR, C_MUTED, 0, b);
    snprintf(b, sizeof(b), "Simetría L/R: %d rellenos por contralateral · %d compatibles · %d asimetrías preservadas · pose07/01 %.3f/%.3f → sin espejo · apariencia %d OK / %d revisar", mint("t3rgb_sym_meas_filled", 0), mint("t3rgb_sym_meas_compatible", 0), mint("t3rgb_sym_meas_asymmetric", 0), mflt("t3rgb_sym_pose07_error", 0), mflt("t3rgb_sym_pose01_error", 0), mint("t3rgb_sym_appearance_compatible", 0), mint("t3rgb_sym_appearance_review", 0));
    ui_text_w(u, r.x + 20, r.y + 174, r.w - 40, 10.2f, FONT_SEMIBOLD, C_TEXT, 0, b);
    snprintf(b, sizeof(b), "Éxito útil de forma: %.1f%% (%d/%d) · observado directo %.1f%% (%d/%d) · confianza ponderada %.1f%% · inferidos usados %d (simetría %d, estándar %d)", mflt("t3rgb_forma_exito_util_pct", 0), mint("t3rgb_forma_objetivos_usables", 0), mint("t3rgb_forma_objetivos_total", 0), mflt("t3rgb_forma_observado_directo_pct", 0), mint("t3rgb_forma_observado_directo_n", 0), mint("t3rgb_forma_objetivos_total", 0), mflt("t3rgb_forma_confianza_ponderada_pct", 0), mint("t3rgb_forma_inferidos_total", 0), mint("t3rgb_forma_inferidos_simetria", 0), mint("t3rgb_forma_inferidos_estandar", 0));
    ui_text_w(u, r.x + 20, r.y + 198, r.w - 40, 10.2f, FONT_SEMIBOLD, C_TEXT, 0, b);
    mget("t3rgb_proxy_equivalencia_veredicto", auditv, sizeof(auditv));
    snprintf(b, sizeof(b), "BODY2 real: %d/%d muestras · señal directa verificada: %d/%d secciones (resto: confianza reducida) · proxy: %s (referencia exploratoria, no medición BODY2)", mint("t3rgb_body2_medicion_ok", 0), mint("t3rgb_body2_medicion_total", 0), mint("t3rgb_body2_auditoria_secciones_ok", 0), mint("t3rgb_body2_auditoria_secciones_total", 0), auditv[0] ? auditv : "SIN_EVALUAR");
    ui_text_w(u, r.x + 20, r.y + 222, r.w - 40, 10.0f, FONT_SEMIBOLD, C_WARN, 0, b);
    { int jp = mint("t3rgb_forward_parcial_pass_n", 0), jt = mint("t3rgb_forward_parcial_total", 0); mget("t3rgb_forward_parcial_signos_pierna_l", jpsign, sizeof(jpsign));
      snprintf(b, sizeof(b), "J parcial piernas: %d/%d salidas aptas en criba · RMSE holdout con compensación media: muslos %.4f/%.4f · pierna izq %.4f (signos %s)", jp, jt, mflt("t3rgb_forward_parcial_rmse_comp_muslo_l", 0), mflt("t3rgb_forward_parcial_rmse_comp_muslo_r", 0), mflt("t3rgb_forward_parcial_rmse_comp_pierna_l", 0), jpsign[0] ? jpsign : "—");
      ui_text_w(u, r.x + 20, r.y + 246, r.w - 40, 10.0f, FONT_SEMIBOLD, (jp > 0 && jp == jt) ? C_GOOD : C_WARN, 0, b); }
    snprintf(b, sizeof(b), "Forma E2E: %d/%d objetivos con forward · %d con peso efectivo (%d directos + %d inferidos) · %d con confianza cero (%d inferido) · pérdida −%.1f%%", mint("t3rgb_forma_e2e_conectados", 0), mint("t3rgb_forma_e2e_objetivos_total", 0), mint("t3rgb_forma_e2e_usados", 0), mint("t3rgb_forma_e2e_directos_usados", 0), mint("t3rgb_forma_e2e_inferidos_usados", 0), mint("t3rgb_forma_e2e_confianza_cero", 0), mint("t3rgb_forma_e2e_inferidos_confianza_cero", 0), mflt("t3rgb_forma_e2e_mejora_perdida_pct", 0));
    ui_text_w(u, r.x + 20, r.y + 270, r.w - 40, 10.0f, FONT_SEMIBOLD, C_TEXT, 0, b);
    mget("t3rgb_notify_kind", kind, sizeof(kind)); mget("t3rgb_notify_status", nstatus, sizeof(nstatus)); mget("t3rgb_notify_time", ntime, sizeof(ntime)); mget("t3rgb_notify_report", nrep, sizeof(nrep));
    snprintf(b, sizeof(b), "Último aviso: %s · %s · %s", kind[0] ? kind : "sin eventos", nstatus[0] ? nstatus : "—", ntime[0] ? ntime : "—");
    ui_text_w(u, r.x + 20, r.y + 294, r.w - 40, 10.5f, FONT_SEMIBOLD, C_TEXT, 0, b);
    ui_text_w(u, r.x + 20, r.y + 316, r.w - 40, 9.8f, FONT_REGULAR, C_DIM, 0, nrep[0] ? nrep : "Aún no hay informe/notificación de fin de proceso.");
    ui_text_wrap(u, ui_rect(r.x + 20, r.y + 344, r.w - 40, 44), 10.0f, FONT_REGULAR, C_WARN, 1.5f, "DESARROLLO APROXIMADO · cobertura útil con inferencias; observado directo y confianza van separados. Aprobación final pendiente; no valida forma 3D.");
    float gap = 8.0f, bw = (r.w - 40 - gap * 3) / 4.0f, by = r.y + 396.0f;
    if (ui_button(u, ui_rect(r.x + 20, by, bw, 36), UI_ID + 7702, "Ver informe", BTN_SOFT)) open_doc(a, "docs\\INFORME_LOCAL_T3_RGB.md");
    if (ui_button(u, ui_rect(r.x + 20 + bw + gap, by, bw, 36), UI_ID + 7703, "Ver índice JSON", BTN_SOFT)) open_doc(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\informe_local\\INFORME_LOCAL_T3_RGB.json");
    if (ui_button(u, ui_rect(r.x + 20 + 2 * (bw + gap), by, bw, 36), UI_ID + 7704, "Ver simetría", BTN_SOFT)) open_doc(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\simetria_R1\\RESUMEN_SIMETRIA.md");
    if (ui_button(u, ui_rect(r.x + 20 + 3 * (bw + gap), by, bw, 36), UI_ID + 7705, "Ver notificaciones", BTN_SOFT)) open_doc(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\notificaciones\\NOTIFICACIONES_T3.jsonl");
    ui_text_w(u, r.x + 20, r.y + 448, r.w - 40, 9.4f, FONT_REGULAR, C_DIM, 0, "El mantenimiento y el informe se actualizan automáticamente en segundo plano. Aquí sólo se consultan los resultados y sus hashes; no se lanza trabajo técnico desde esta pantalla.");
    (void)h;
}


/* --- Tamaño y forma: sliders nativos con estado local persistente --- */
#define SIZE_MORPH_COUNT 44
typedef struct { const char *key; const char *label; float base; } SizeParamDef;
static const SizeParamDef SIZE_PARAMS[SIZE_MORPH_COUNT] = {
    {"measure-calf-circ-incr", "Pantorrilla +", 0.143333f},
    {"measure-calf-circ-decr", "Pantorrilla -", 0.026667f},
    {"measure-thigh-circ-incr", "Muslo +", 0.350000f},
    {"measure-thigh-circ-decr", "Muslo -", 0.133333f},
    {"measure-waist-circ-incr", "Cintura +", 0.160000f},
    {"measure-waist-circ-decr", "Cintura -", 0.240000f},
    {"measure-hips-circ-incr", "Cadera +", 0.486667f},
    {"hip-scale-horiz-incr", "Cadera ancho", 0.129333f},
    {"hip-scale-depth-incr", "Cadera profundidad", 0.116667f},
    {"measure-shoulder-dist-decr", "Hombros -", 0.400000f},
    {"measure-bust-circ-incr", "Busto nativo · mezcla (legado)", 1.000000f},
    {"breast-point-decr", "Busto · proyección -", 0.400000f},
    {"breast-volume-vert-down", "Busto · volumen vert. -", 0.366667f},
    {"breast-dist-decr", "Busto · distancia -", 0.226667f},
    {"stomach-tone-incr", "Abdomen · tono", 0.560000f},
    {"torso-scale-vert-incr", "Torso · longitud vertical (abdomen/pecho)", 0.200000f},
    {"breast-trans-down", "Busto · descenso", 0.800000f},
    {"buttocks-volume-incr", "Glúteos · forma / volumen nativo", 0.700000f},
    {"measure-knee-circ-decr", "Rodillas · estrechar", 0.186667f},
    {"l-upperleg-scale-horiz-incr", "Muslo izq. · ancho", 0.169333f},
    {"l-upperleg-scale-depth-incr", "Muslo izq. · profundidad", 0.129333f},
    {"l-lowerleg-scale-horiz-incr", "Pantorrilla izq. · ancho", 0.090667f},
    {"l-lowerleg-scale-depth-incr", "Pantorrilla izq. · profundidad", 0.077333f},
    {"l-upperleg-muscle-incr", "Muslo izq. · músculo", 0.200000f},
    {"l-lowerleg-muscle-incr", "Pantorrilla izq. · músculo", 0.200000f},
    {"r-upperleg-scale-horiz-incr", "Muslo der. · ancho", 0.169333f},
    {"r-upperleg-scale-depth-incr", "Muslo der. · profundidad", 0.129333f},
    {"r-lowerleg-scale-horiz-incr", "Pantorrilla der. · ancho", 0.090667f},
    {"r-lowerleg-scale-depth-incr", "Pantorrilla der. · profundidad", 0.077333f},
    {"r-upperleg-muscle-incr", "Muslo der. · músculo", 0.200000f},
    {"r-lowerleg-muscle-incr", "Pantorrilla der. · músculo", 0.200000f},
    {"torso-muscle-pectoral-incr", "Pectoral · músculo", 0.200000f},
    {"torso-muscle-dorsi-incr", "Dorsal · músculo", 0.200000f},
    {"l-upperarm-muscle-incr", "Brazo izq. · músculo", 0.200000f},
    {"r-upperarm-muscle-incr", "Brazo der. · músculo", 0.200000f},
    {"head-scale-horiz-incr", "Cabeza · ancho", 0.440000f},
    {"head-scale-vert-incr", "Cabeza · altura", 0.440000f},
    {"mouth-lowerlip-volume-incr", "Labio inferior · volumen", 0.500000f},
    {"eyebrows-angle-up", "Cejas · elevación", 0.160000f},
    {"trazo_breast_scale_v1", "Busto · escala independiente (- / +)", 0.000000f},
    {"trazo_glute_scale_v1", "Glúteos · escala independiente (- / +)", 0.000000f},
    {"trazo_thigh_depth_sin_cadera_lateral_v1", "Muslo · profundidad sin cadera lateral", 0.000000f},
    {"trazo_muslo_forma_huso_v1", "Muslo · forma en huso (arriba+ / abajo-)", 0.000000f},
    {"trazo_mama_plenitud_lateral_v1", "Busto · plenitud lateral superior", 0.000000f},
};
#define SIZE_PRESERVE_COUNT 4
static const char *SIZE_PRESERVE_KEYS[SIZE_PRESERVE_COUNT] = {
    "trazo_mama_proyeccion_local_v1",
    "trazo_mama_apice_anterior_v1",
    "trazo_mama_retraer_polo_superior_v1",
    "trazo_mama_retraer_polo_inferior_v1",
};
static float g_size_preserve[SIZE_PRESERVE_COUNT] = {0.0f, 0.0f, 0.0f, 0.0f};
static const char *SIZE_STATE_PATHS[] = {
    "docs\\references\\motor_proporciones\\t3_rgb_v2\\editor_tamano\\EDITOR_TAMANO_STATE.json",
    "..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\editor_tamano\\EDITOR_TAMANO_STATE.json",
    "trazo\\docs\\references\\motor_proporciones\\t3_rgb_v2\\editor_tamano\\EDITOR_TAMANO_STATE.json",
    NULL
};
static float g_size_values[SIZE_MORPH_COUNT];
static float g_size_scale = 1.0f;
static int g_size_loaded = 0, g_size_dirty = 0, g_size_page = 0;
void scr_modules_tamano_set_page(int page) { if (page >= 0 && page < 5) g_size_page = page; }
/* Margen exploratorio ampliado: todos los morphs son invertibles/aumentables.
   Los valores extremos son extrapolaciones experimentales, no medidas normales. */
#define TRAZO_MORPH_UI_MIN (-3.0f)
#define TRAZO_MORPH_UI_MAX 3.0f
#define TRAZO_SCALE_UI_MIN 0.5f
#define TRAZO_SCALE_UI_MAX 2.0f
static int size_is_signed(int idx) { (void)idx; return 1; }
/* Excepción de seguridad: breast-dist-decr es un morph nativo diseñado para
   0..1. Fuera de ese dominio extrapola la distancia entre senos y puede
   producir una deformación imposible; no hereda el margen amplio. */
static int size_is_breast_distance(int idx) { return idx == 13; }
static int size_is_plenitud_lateral(int idx) { return idx == 43; }
static int size_is_unit_range(int idx) { return size_is_breast_distance(idx) || size_is_plenitud_lateral(idx); }
static float size_min(int idx) { return size_is_unit_range(idx) ? 0.0f : TRAZO_MORPH_UI_MIN; }
static float size_max(int idx) { return size_is_unit_range(idx) ? 1.0f : TRAZO_MORPH_UI_MAX; }
static char g_size_msg[180] = "Base T3; mueve un slider y pulsa Guardar cambio.";

static int size_changed_count(void) {
    int n = 0;
    if (fabsf(g_size_scale - 1.0f) > 0.0005f) n++;
    for (int i = 0; i < SIZE_MORPH_COUNT; ++i)
        if (fabsf(g_size_values[i] - SIZE_PARAMS[i].base) > 0.0005f) n++;
    for (int i = 0; i < SIZE_PRESERVE_COUNT; ++i)
        if (fabsf(g_size_preserve[i]) > 0.0005f) n++;
    return n;
}
static void size_reset_base(void) {
    g_size_scale = 1.0f;
    for (int i = 0; i < SIZE_MORPH_COUNT; ++i) g_size_values[i] = SIZE_PARAMS[i].base;
    for (int i = 0; i < SIZE_PRESERVE_COUNT; ++i) g_size_preserve[i] = 0.0f;
}
static int size_json_float(const char *json, const char *key, float *out) {
    char pat[128];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = strstr(json, pat);
    if (!p) return 0;
    p = strchr(p, ':');
    if (!p) return 0;
    char *end = NULL;
    double v = strtod(p + 1, &end);
    if (end == p + 1) return 0;
    *out = (float)v;
    return 1;
}
static int size_key_known(const char *key) {
    for (int i = 0; i < SIZE_MORPH_COUNT; ++i)
        if (!strcmp(key, SIZE_PARAMS[i].key)) return 1;
    for (int i = 0; i < SIZE_PRESERVE_COUNT; ++i)
        if (!strcmp(key, SIZE_PRESERVE_KEYS[i])) return 1;
    return 0;
}
static int size_key_safe(const char *key) {
    if (!key || !key[0]) return 0;
    for (const unsigned char *p = (const unsigned char *)key; *p; ++p)
        if (!(isalnum(*p) || *p == '_' || *p == '-' || *p == '$' || *p == '.'))
            return 0;
    return 1;
}
/* Conserva los morfos que el estado guarda pero la UI de Tamaño no edita:
 * claves de calibración, medidas extra y $md-* de la base calibrada. */
static int size_extra_morphs(char *out, size_t cap, int *count) {
    if (out && cap) out[0] = 0;
    if (count) *count = 0;
    if (!out || cap < 2) return 0;
    char buf[32768];
    FILE *f = NULL;
    for (int k = 0; SIZE_STATE_PATHS[k] && !f; ++k) f = fopen(SIZE_STATE_PATHS[k], "rb");
    if (!f) return 0;
    size_t n = fread(buf, 1, sizeof(buf) - 1, f);
    fclose(f);
    buf[n] = 0;
    char *m = strstr(buf, "\"morphs\"");
    if (!m) return 0;
    m = strchr(m, '{');
    if (!m) return 0;
    m++;
    size_t used = 0;
    int got = 0;
    while (*m) {
        while (*m && *m != '"' && *m != '}') m++;
        if (*m != '"') break;
        m++;
        char *ks = m;
        while (*m && *m != '"' && *m != '\\') m++;
        if (*m != '"') break;
        size_t kl = (size_t)(m - ks);
        m++;
        char key[128];
        key[0] = 0;
        if (kl > 0 && kl < sizeof(key)) {
            memcpy(key, ks, kl);
            key[kl] = 0;
        }
        while (*m && isspace((unsigned char)*m)) m++;
        if (*m != ':') break;
        m++;
        while (*m && isspace((unsigned char)*m)) m++;
        char *vs = m;
        while (*m && *m != ',' && *m != '}' && !isspace((unsigned char)*m)) m++;
        size_t vl = (size_t)(m - vs);
        char val[64];
        if (vl > 0 && vl < sizeof(val)) {
            memcpy(val, vs, vl);
            val[vl] = 0;
            char *end = NULL;
            double d = strtod(val, &end);
            if (end && *end == 0 && isfinite(d) && d >= -3.0 && d <= 3.0 &&
                size_key_safe(key) && !size_key_known(key)) {
                int w = snprintf(out + used, cap - used, ",\n    \"%s\": %.9g", key, d);
                if (w > 0 && (size_t)w < cap - used) {
                    used += (size_t)w;
                    got++;
                } else {
                    break;
                }
            }
        }
        while (*m && *m != ',' && *m != '}') m++;
        if (*m == ',') m++;
    }
    if (used + 2 < cap) {
        out[used++] = '\n';
        out[used] = 0;
    }
    if (count) *count = got;
    return got;
}
static void size_load_state(void) {
    size_reset_base();
    g_size_dirty = 0;
    g_size_loaded = 1;
    snprintf(g_size_msg, sizeof(g_size_msg), "Base T3 (no se encontró estado guardado).");
    char buf[16384];
    for (int k = 0; SIZE_STATE_PATHS[k]; ++k) {
        FILE *f = fopen(SIZE_STATE_PATHS[k], "rb");
        if (!f) continue;
        size_t n = fread(buf, 1, sizeof(buf) - 1, f);
        fclose(f);
        buf[n] = 0;
        float v;
        if (size_json_float(buf, "global_scale", &v) && v >= TRAZO_SCALE_UI_MIN && v <= TRAZO_SCALE_UI_MAX) g_size_scale = v;
        for (int i = 0; i < SIZE_MORPH_COUNT; ++i)
            if (size_json_float(buf, SIZE_PARAMS[i].key, &v) && v >= size_min(i) && v <= size_max(i)) g_size_values[i] = v;
        for (int i = 0; i < SIZE_PRESERVE_COUNT; ++i)
            if (size_json_float(buf, SIZE_PRESERVE_KEYS[i], &v) && v >= 0.0f && v <= 1.0f) g_size_preserve[i] = v;
        snprintf(g_size_msg, sizeof(g_size_msg), "Estado cargado: %d cambio(s) respecto a T3 base.", size_changed_count());
        return;
    }
}
static int size_save_state(void) {
    char buf[16384];
    char extra[8192];
    int n_extra = 0;
    size_extra_morphs(extra, sizeof(extra), &n_extra);
    int changed = size_changed_count();
    int n = snprintf(buf, sizeof(buf),
        "{\n  \"schema\": \"trazo.t3_rgb_v2.editor_tamano/1\",\n"
        "  \"mode\": \"%s\",\n  \"applied_to_mesh\": false,\n"
        "  \"global_scale\": %.6f,\n  \"morphs\": {\n", changed ? "personalizado" : "base", (double)g_size_scale);
    for (int i = 0; i < SIZE_MORPH_COUNT; ++i)
        n += snprintf(buf + n, sizeof(buf) - (size_t)n, "    \"%s\": %.6f,\n", SIZE_PARAMS[i].key, (double)g_size_values[i]);
    for (int i = 0; i < SIZE_PRESERVE_COUNT; ++i)
        n += snprintf(buf + n, sizeof(buf) - (size_t)n, "    \"%s\": %.6f%s\n",
                      SIZE_PRESERVE_KEYS[i], (double)g_size_preserve[i],
                      i + 1 < SIZE_PRESERVE_COUNT ? "," : "");
    if (n_extra > 0)
        n += snprintf(buf + n, sizeof(buf) - (size_t)n, "%s", extra);
    n += snprintf(buf + n, sizeof(buf) - (size_t)n,
        "  },\n  \"note\": \"Valores T3 y edición del usuario. Guardar lanza aplicación y render en segundo plano sobre una copia candidata; la T3 base no se toca.\"\n}\n");
    for (int k = 0; SIZE_STATE_PATHS[k]; ++k) {
        FILE *f = fopen(SIZE_STATE_PATHS[k], "wb");
        if (!f) continue;
        fwrite(buf, 1, (size_t)n, f);
        fclose(f);
        g_size_dirty = 0;
        snprintf(g_size_msg, sizeof(g_size_msg), "Guardado: %d cambio(s) personalizado(s). Render en segundo plano…", changed);
        return 1;
    }
    snprintf(g_size_msg, sizeof(g_size_msg), "No se pudo guardar: revisa rutas locales del proyecto.");
    return 0;
}
static int size_save_and_apply(App *a) {
    if (!size_save_state()) {
        app_toast(a, "No se pudo guardar el tamaño; revisa el aviso");
        return 0;
    }
    if (plat_start_tool("trazo\\tools\\trazo_laboratorio_acciones.py aplicar")) {
        snprintf(g_size_msg, sizeof(g_size_msg), "Guardado: %d cambio(s). Renderizando el resultado en segundo plano…", size_changed_count());
        app_toast(a, "Guardado; el resultado se está renderizando en segundo plano.");
        return 1;
    }
    snprintf(g_size_msg, sizeof(g_size_msg), "Guardado, pero no se pudo lanzar el render automático.");
    app_toast(a, "Tamaño guardado; no se pudo lanzar la aplicación/render automáticos.");
    return 0;
}
int scr_modules_tamano_guardar_aplicar(void) {
    if (!g_size_loaded) size_load_state();
    if (!size_save_state()) return 0;
    if (!plat_start_tool("trazo\\tools\\trazo_laboratorio_acciones.py aplicar")) {
        snprintf(g_size_msg, sizeof(g_size_msg), "Guardado, pero no se pudo lanzar el render automático.");
        return -1;
    }
    snprintf(g_size_msg, sizeof(g_size_msg), "Guardado: %d cambio(s). Renderizando el resultado en segundo plano…", size_changed_count());
    return 1;
}
void scr_modules_tamano_reset_base(void) {
    if (!g_size_loaded) size_load_state();
    size_reset_base();
    g_size_dirty = 1;
    snprintf(g_size_msg, sizeof(g_size_msg), "Base T3 restablecida; pulsa Guardar cambio.");
}
void scr_modules_tamano_set_independent_scales(float breast, float glute) {
    if (!g_size_loaded) size_load_state();
    if (breast < -1.0f) breast = -1.0f; if (breast > 1.0f) breast = 1.0f;
    if (glute < -1.0f) glute = -1.0f; if (glute > 1.0f) glute = 1.0f;
    g_size_values[39] = breast; g_size_values[40] = glute;
    g_size_dirty = 1;
    snprintf(g_size_msg, sizeof(g_size_msg), "Escalas independientes ajustadas; pulsa Guardar cambio.");
}
int scr_modules_tamano_hay_cambios_locales(void) { return g_size_dirty; }
void scr_modules_tamano_s0b(void) {
    size_reset_base(); g_size_values[0] = 0.70f; g_size_dirty = 1;
    snprintf(g_size_msg, sizeof(g_size_msg), "Ejemplo S0b cargado: pantorrilla incr 0.70 · sintético, no es T3 real.");
}
int scr_modules_tamano_save(void) { return size_save_state(); }

static void size_slider(Ui *u, float x, float y, float w, int idx) {
    /* Torso idx15: efecto muy fuerte (~103 mm máx por unidad). Arrastre
       relativo al 10%, paso .001 y lectura de tres decimales para dosificar
       sin saltos. El resto conserva su paso .01. */
    bool ch;
    if (idx == 15)
        ch = wg_slider_fine(u, ui_rect(x, y, w, 36), UI_ID + 7810 + idx, SIZE_PARAMS[idx].label, &g_size_values[idx], size_min(idx), size_max(idx), "%.3f", 0.001f, 0.10f);
    else
        ch = wg_slider(u, ui_rect(x, y, w, 36), UI_ID + 7810 + idx, SIZE_PARAMS[idx].label, &g_size_values[idx], size_min(idx), size_max(idx), "%.2f", 0.01f);
    if (ch) {
        g_size_dirty = 1;
        if (idx == 15) snprintf(g_size_msg, sizeof(g_size_msg), "Longitud del torso ajustada con paso fino (0.001); pulsa Guardar cambio.");
        else snprintf(g_size_msg, sizeof(g_size_msg), "Slider local editado; pulsa Guardar cambio.");
    }
}

static void tab_tamano(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui;
    if (!g_size_loaded) size_load_state();
    int changed = size_changed_count();
    ui_text(u, x, y + 2, 24.0f, FONT_SEMIBOLD, C_TEXT, "Tamaño y forma del cuerpo base");
    ui_text_w(u, x + 330, y + 5, w - 330, 11.0f, FONT_SEMIBOLD, changed ? C_WARN : C_GOOD, 2,
              changed ? "PERSONALIZADO" : "BASE T3");
    ui_text_w(u, x, y + 38, w, 11.0f, FONT_REGULAR, C_MUTED, 0,
              "44 controles · margen exploratorio: nativos y custom -3 a +3; los controles 0-1 marcados no extrapolan; escala global 0.5x a 2.0x. Guarda para ver los cambios en la copia; la T3 fuente no se toca.");
    float pgap = 8.0f, pw = (w - pgap * 4.0f) / 5.0f;
    static const char *PAGES[5] = {"Básicos (14)", "Piernas y glúteos", "Tronco y busto", "Brazos y cabeza", "Busto y muslo"};
    for (int i = 0; i < 5; ++i) {
        if (ui_button(u, ui_rect(x + (float)i * (pw + pgap), y + 66, pw, 30), UI_ID + 7960 + i, PAGES[i], i == g_size_page ? BTN_PRIMARY : BTN_GHOST)) g_size_page = i;
    }
    float top = y + 108.0f;
    int wide = w >= 850.0f;
    float gapx = 22.0f, cw = wide ? (w - gapx) * 0.5f : w;
    float lx = x, rx = wide ? x + cw + gapx : x;
    float ly = top, ry = top;
    if (g_size_page == 0) {
        wg_section(u, lx, ly, cw, "ESCALA GLOBAL · uniforme · margen amplio"); ly += 22.0f;
        if (wg_slider(u, ui_rect(lx, ly, cw, 36), UI_ID + 7800, "Escala global (altura/tamaño)", &g_size_scale, TRAZO_SCALE_UI_MIN, TRAZO_SCALE_UI_MAX, "%.2f×", 0.01f)) {
            g_size_dirty = 1; snprintf(g_size_msg, sizeof(g_size_msg), "Escala cambiada localmente; pulsa Guardar cambio.");
        }
        ly += 42.0f;
        for (int i = 0; i < 5; ++i) { size_slider(u, lx, ly, cw, i); ly += 42.0f; }
        wg_section(u, rx, ry, cw, "FORMA · morphs locales (-3 a +3)"); ry += 22.0f;
        for (int i = 5; i < 10; ++i) { size_slider(u, rx, ry, cw, i); ry += 42.0f; }
        ry += 4.0f; wg_section(u, rx, ry, cw, "BUSTO / ESCOTE · 4 claves nativas T3 · no resuelve pliegue R6"); ry += 22.0f;
        for (int i = 10; i < 14; ++i) { size_slider(u, rx, ry, cw, i); ry += 42.0f; }
    } else if (g_size_page == 1) {
        static const int left[] = {17, 18, 19, 20, 21, 22, 23, 24};
        static const int right[] = {25, 26, 27, 28, 29, 30};
        wg_section(u, lx, ly, cw, "GLÚTEOS, RODILLAS Y PIERNA IZQUIERDA"); ly += 22.0f;
        for (int i = 0; i < (int)(sizeof(left) / sizeof(left[0])); ++i) { size_slider(u, lx, ly, cw, left[i]); ly += 42.0f; }
        wg_section(u, rx, ry, cw, "PIERNA DERECHA · escala y músculo"); ry += 22.0f;
        for (int i = 0; i < (int)(sizeof(right) / sizeof(right[0])); ++i) { size_slider(u, rx, ry, cw, right[i]); ry += 42.0f; }
    } else if (g_size_page == 2) {
        static const int left[] = {14, 15, 16};
        static const int right[] = {31, 32};
        wg_section(u, lx, ly, cw, "ABDOMEN, TORSO Y BUSTO"); ly += 22.0f;
        for (int i = 0; i < 3; ++i) { size_slider(u, lx, ly, cw, left[i]); ly += 42.0f; }
        wg_section(u, rx, ry, cw, "MÚSCULO DE TRONCO"); ry += 22.0f;
        for (int i = 0; i < 2; ++i) { size_slider(u, rx, ry, cw, right[i]); ry += 42.0f; }
    } else if (g_size_page == 3) {
        static const int left[] = {33, 34};
        static const int right[] = {35, 36, 37, 38};
        wg_section(u, lx, ly, cw, "BRAZOS · músculo"); ly += 22.0f;
        for (int i = 0; i < 2; ++i) { size_slider(u, lx, ly, cw, left[i]); ly += 42.0f; }
        wg_section(u, rx, ry, cw, "CABEZA Y ROSTRO"); ry += 22.0f;
        for (int i = 0; i < 4; ++i) { size_slider(u, rx, ry, cw, right[i]); ry += 42.0f; }
    } else {
        static const int form_bust[] = {16, 11, 12, 13};
        wg_section(u, lx, ly, cw, "BUSTO · ESCALA INDEPENDIENTE · nueva clave radial local"); ly += 22.0f;
        size_slider(u, lx, ly, cw, 39); ly += 42.0f;
        ly += 6.0f;
        wg_section(u, lx, ly, cw, "BUSTO · FORMA · 4 claves nativas separadas de la escala"); ly += 22.0f;
        for (int i = 0; i < 4; ++i) { size_slider(u, lx, ly, cw, form_bust[i]); ly += 42.0f; }
        ly += 6.0f;
        wg_section(u, lx, ly, cw, "BUSTO · PLENITUD LATERAL SUPERIOR · clave local experimental 0-1"); ly += 22.0f;
        size_slider(u, lx, ly, cw, 43); ly += 42.0f;
        ui_text_wrap(u, ui_rect(lx, ly, cw, 46), 9.8f, FONT_REGULAR, C_MUTED, 1.35f,
                     "Plenitud lateral alta/media: 0 = sin efecto, 1 = máximo probado. Actúa sobre la parte superior; no cambia el perfil lateral. Experimental.");
        wg_section(u, rx, ry, cw, "GLÚTEOS · ESCALA INDEPENDIENTE · nueva clave radial local"); ry += 22.0f;
        size_slider(u, rx, ry, cw, 40); ry += 42.0f;
        ry += 6.0f;
        wg_section(u, rx, ry, cw, "GLÚTEOS · FORMA / VOLUMEN · clave nativa separada de la escala"); ry += 22.0f;
        size_slider(u, rx, ry, cw, 17); ry += 42.0f;
        ry += 6.0f;
        wg_section(u, rx, ry, cw, "MUSLO · CLAVES NUEVAS DEL CANDIDATO"); ry += 22.0f;
        size_slider(u, rx, ry, cw, 41); ry += 42.0f;
        size_slider(u, rx, ry, cw, 42); ry += 42.0f;
        ui_text_wrap(u, ui_rect(rx, ry, cw, 46), 9.8f, FONT_REGULAR, C_MUTED, 1.35f,
                     "Profundidad y forma en huso: -3 a +3, bilateral. 0 = sin ese efecto; valores extremos son extrapolaciones exploratorias. Profundidad excluye caderas laterales.");
        ry += 8.0f;
        ui_text_wrap(u, ui_rect(rx, ry, cw, 76), 10.4f, FONT_REGULAR, C_WARN, 1.5f,
                     "Los morphs nativos permiten -3 a +3; los controles 0-1 marcados no extrapolan. -1/+1 es la dosis de diseño; 0 = sin efecto en claves custom. Guarda para aplicar en la copia; no es validación anatómica.");
    }
    float by = top + 434.0f;
    ui_text_w(u, x, by, w, 11.0f, FONT_SEMIBOLD, g_size_dirty ? C_WARN : C_GOOD, 0, g_size_msg);
    by += 24.0f;
    float gap = 8.0f, bw = (w - gap * 4.0f) / 5.0f;
    if (ui_button(u, ui_rect(x, by, bw, 36), UI_ID + 7901, "Guardar cambio", BTN_PRIMARY)) size_save_and_apply(a);
    if (ui_button(u, ui_rect(x + bw + gap, by, bw, 36), UI_ID + 7902, "Base T3", BTN_SOFT)) {
        size_reset_base(); g_size_dirty = 1; snprintf(g_size_msg, sizeof(g_size_msg), "Base T3 restablecida; pulsa Guardar cambio.");
    }
    if (ui_button(u, ui_rect(x + 2.0f * (bw + gap), by, bw, 36), UI_ID + 7903, "Cargar S0b sintético", BTN_SOFT)) scr_modules_tamano_s0b();
    if (ui_button(u, ui_rect(x + 3.0f * (bw + gap), by, bw, 36), UI_ID + 7904, "Abrir estado JSON", BTN_SOFT))
        open_doc(a, "docs\\references\\motor_proporciones\\t3_rgb_v2\\editor_tamano\\EDITOR_TAMANO_STATE.json");
    if (ui_button(u, ui_rect(x + 4.0f * (bw + gap), by, bw, 36), UI_ID + 7906, "Ver render", BTN_SOFT))
        open_doc(a, "docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png");
    by += 44.0f;
    ui_text_w(u, x, by, w, 10.0f, FONT_REGULAR, C_DIM, 0,
              "Guardar aplica en segundo plano sobre una COPIA de T3 (BLEND/GLB candidato) y no modifica la fuente. Ver render abre el último resultado.");
    (void)h;
}

static GfxImage g_result_img;
static int g_result_loaded = 0;
static long long g_result_stamp = -1;
static int g_result_angle = 0;
static int g_anim_state = 0; /* 0 vista fija, 1 reproduciendo, 2 pausada */
static int g_anim_pause_frame = 0;
static double g_anim_start = 0.0;
#define TRAZO_SPIN_FRAMES 36
#define TRAZO_SPIN_FPS 12.0
static char g_result_loaded_path[256] = "";
static const int g_result_angles[8] = {0, 45, 90, 135, 180, 225, 270, 315};
static const char *g_result_angle_labels[8] = {"Vista frontal (0°)", "Giro +45°", "Perfil +90°", "Giro +135°", "Vista trasera (180°)", "Giro +225°", "Perfil +270°", "Giro +315°"};

static long long result_stamp(const char *p) {
    struct stat st;
    if (stat(p, &st) != 0) return -1;
    return (long long)st.st_mtime * 1000000000LL + (long long)st.st_size;
}

static long long result_mtime_ns(const char *p) {
    struct stat st;
    if (stat(p, &st) != 0) return -1;
    return (long long)st.st_mtime * 1000000000LL;
}

/* Resuelve una ruta del proyecto de forma independiente del directorio actual:
 * relativa al cwd (raíz, dist o padre), al ejecutable (dist\..\docs) y al
 * abuelo del ejecutable (por si se compila en app\dist). */
static long long result_mtime_project(const char *rel) {
    char p[520];
    long long best = result_mtime_ns(rel);
    long long m;
    snprintf(p, sizeof(p), "..\\%s", rel); m = result_mtime_ns(p); if (m > best) best = m;
    snprintf(p, sizeof(p), "trazo\\%s", rel); m = result_mtime_ns(p); if (m > best) best = m;
    snprintf(p, sizeof(p), "%s\\..\\%s", plat_exe_dir(), rel); m = result_mtime_ns(p); if (m > best) best = m;
    snprintf(p, sizeof(p), "%s\\..\\..\\%s", plat_exe_dir(), rel); m = result_mtime_ns(p); if (m > best) best = m;
    return best;
}

static long long result_front_mtime(void) {
    return result_mtime_project("docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png");
}

static int result_orbit_ready(void) {
    long long fm = result_front_mtime();
    long long om = result_mtime_project("docs\\media\\3d\\candidates\\t3_editor_state\\orbit\\TURNAROUND_MANIFEST.json");
    return om >= 0 && (fm < 0 || om >= fm);
}

static int result_anim_ready(void) {
    long long fm = result_front_mtime();
    long long am = result_mtime_project("docs\\media\\3d\\candidates\\t3_editor_state\\orbit\\jiggle_spin\\SPIN_JIGGLE_MANIFEST.json");
    return am >= 0 && (fm < 0 || am >= fm);
}

static int result_refresh_image(void) {
    const char *front[] = {
        "docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png",
        "..\\docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png",
        "trazo\\docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png",
        NULL
    };
    long long front_mtime = result_mtime_project("docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png");
    if (g_anim_state != 0) {
        int fi = g_anim_pause_frame;
        if (g_anim_state == 1) {
            double elapsed = plat_now() - g_anim_start; if (elapsed < 0.0) elapsed = 0.0;
            fi = ((int)(elapsed * TRAZO_SPIN_FPS)) % TRAZO_SPIN_FRAMES; g_anim_pause_frame = fi;
        }
        char ar[96], ad[300], ap[300], at[300], ae[640];
        snprintf(ar, sizeof(ar), "orbit\\jiggle_spin\\frame_%03d.png", fi);
        snprintf(ad, sizeof(ad), "docs\\media\\3d\\candidates\\t3_editor_state\\%s", ar);
        snprintf(ap, sizeof(ap), "..\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", ar);
        snprintf(at, sizeof(at), "trazo\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", ar);
        snprintf(ae, sizeof(ae), "%s\\..\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", plat_exe_dir(), ar);
        /* La secuencia sólo está lista cuando su manifiesto final fue escrito
           después de la última imagen. Un render a medias no debe mostrarse. */
        long long am = result_mtime_project("docs\\media\\3d\\candidates\\t3_editor_state\\orbit\\jiggle_spin\\SPIN_JIGGLE_MANIFEST.json");
        if (front_mtime >= 0 && am >= front_mtime) {
            const char *apaths[] = {ad, ap, at, ae, NULL};
            for (int i = 0; apaths[i]; ++i) {
                long long stamp = result_stamp(apaths[i]); if (stamp < 0) continue;
                if (g_result_loaded && stamp == g_result_stamp && !strcmp(g_result_loaded_path, apaths[i])) return 0;
                int rw = 0, rh = 0; uint8_t *rgba = NULL;
                if (plat_load_image(apaths[i], &rw, &rh, &rgba)) {
                    int had_image = g_result_loaded;
                    if (g_result_loaded && g_result_img.rgba) free(g_result_img.rgba);
                    g_result_img.w = rw; g_result_img.h = rh; g_result_img.rgba = rgba; g_result_loaded = 1; g_result_stamp = stamp;
                    strncpy(g_result_loaded_path, apaths[i], sizeof(g_result_loaded_path) - 1); g_result_loaded_path[sizeof(g_result_loaded_path) - 1] = 0;
                    return had_image;
                }
                return 0;
            }
        }
        /* Un apply nuevo volvió obsoleta la animación: detener y usar vista fija. */
        g_anim_state = 0;
    }
    char orbit_rel[256], orbit_doc[320], orbit_parent[320], orbit_trazo[320];
    snprintf(orbit_rel, sizeof(orbit_rel), "orbit\\turn_%03d.png", g_result_angles[g_result_angle]);
    snprintf(orbit_doc, sizeof(orbit_doc), "docs\\media\\3d\\candidates\\t3_editor_state\\%s", orbit_rel);
    snprintf(orbit_parent, sizeof(orbit_parent), "..\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", orbit_rel);
    snprintf(orbit_trazo, sizeof(orbit_trazo), "trazo\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", orbit_rel);
    /* Manifiesto escrito atómicamente tras las ocho vistas: marca la órbita
       completa como lista; nunca habilitar a partir de un PNG parcial. */
    long long orbit_mtime = result_mtime_project("docs\\media\\3d\\candidates\\t3_editor_state\\orbit\\TURNAROUND_MANIFEST.json");
    /* Tras un apply nuevo el frontal tiene mtime posterior: nunca mostrar una órbita vieja. */
    if (g_result_angle != 0 && front_mtime >= 0 && orbit_mtime < front_mtime) g_result_angle = 0;
    if (g_result_angle == 0) {
        snprintf(orbit_rel, sizeof(orbit_rel), "orbit\\turn_000.png");
        snprintf(orbit_doc, sizeof(orbit_doc), "docs\\media\\3d\\candidates\\t3_editor_state\\%s", orbit_rel);
        snprintf(orbit_parent, sizeof(orbit_parent), "..\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", orbit_rel);
        snprintf(orbit_trazo, sizeof(orbit_trazo), "trazo\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", orbit_rel);
    }
    char orbit_exe[640], front_exe[640];
    snprintf(orbit_exe, sizeof(orbit_exe), "%s\\..\\docs\\media\\3d\\candidates\\t3_editor_state\\%s", plat_exe_dir(), orbit_rel);
    snprintf(front_exe, sizeof(front_exe), "%s\\..\\docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png", plat_exe_dir());
    const char *paths[12];
    int np = 0;
    if (orbit_mtime >= 0 && (front_mtime < 0 || orbit_mtime >= front_mtime)) { paths[np++] = orbit_doc; paths[np++] = orbit_parent; paths[np++] = orbit_trazo; paths[np++] = orbit_exe; }
    for (int i = 0; front[i]; ++i) paths[np++] = front[i];
    paths[np++] = front_exe;
    paths[np] = NULL;
    for (int i = 0; paths[i]; ++i) {
        long long stamp = result_stamp(paths[i]);
        if (stamp < 0) continue;
        if (g_result_loaded && stamp == g_result_stamp && !strcmp(g_result_loaded_path, paths[i])) return 0;
        int rw = 0, rh = 0; uint8_t *rgba = NULL;
        if (plat_load_image(paths[i], &rw, &rh, &rgba)) {
            int had_image = g_result_loaded;
            if (g_result_loaded && g_result_img.rgba) free(g_result_img.rgba);
            g_result_img.w = rw; g_result_img.h = rh; g_result_img.rgba = rgba;
            g_result_loaded = 1; g_result_stamp = stamp;
            strncpy(g_result_loaded_path, paths[i], sizeof(g_result_loaded_path) - 1); g_result_loaded_path[sizeof(g_result_loaded_path) - 1] = 0;
            return had_image;
        }
        return 0;
    }
    return 0;
}

static void tab_resultado(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; UiRect r = ui_rect(x, y, w, 760.0f);
    card_title(u, r, "Resultado T3 · cuerpo editable en la app", C_ACCENT);
    static long long seen_state_stamp = -1;
    long long sstamp = -1;
    for (int k = 0; SIZE_STATE_PATHS[k]; ++k) { sstamp = result_stamp(SIZE_STATE_PATHS[k]); if (sstamp >= 0) break; }
    if (!g_size_loaded) { size_load_state(); seen_state_stamp = sstamp; }
    else if (!g_size_dirty && sstamp >= 0 && sstamp != seen_state_stamp) { size_load_state(); seen_state_stamp = sstamp; }
    if (result_refresh_image()) snprintf(g_size_msg, sizeof(g_size_msg), "Resultado actualizado y visible.");
    /* Vista principal más grande: mismo aspecto 3:4 que los renders 900x1200. */
    UiRect art = ui_rect(r.x + 20, r.y + 56, 460, 613);
    ui_rrect(u, art, 12.0f, C_BG); ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);
    if (g_result_loaded && g_result_img.rgba) {
        float sc = (art.w - 12.0f) / (float)g_result_img.w;
        float sy = (art.h - 12.0f) / (float)g_result_img.h;
        if (sy < sc) sc = sy;
        float dw = (float)g_result_img.w * sc, dh = (float)g_result_img.h * sc;
        ui_image(u, &g_result_img, art.x + (art.w - dw) * 0.5f, art.y + (art.h - dh) * 0.5f, dw, dh);
    } else {
        ui_text_wrap(u, ui_rect(art.x + 20, art.y + 30, art.w - 40, 90), 12.0f, FONT_SEMIBOLD, C_WARN, 1.5f,
                     "Aún no hay render. Elige una proporción y pulsa Guardar y actualizar para ver el primer resultado.");
    }
    char when[80] = "", changes[180] = "", b[420];
    mget("t3rgb_result_generated_at", when, sizeof(when));
    mget("t3rgb_result_changed_morphs", changes, sizeof(changes));
    char view_label[160];
    if (g_anim_state == 1) snprintf(view_label, sizeof(view_label), "Base giratoria + jiggle horneado · cuadro %d/%d", g_anim_pause_frame + 1, TRAZO_SPIN_FRAMES);
    else if (g_anim_state == 2) snprintf(view_label, sizeof(view_label), "Animación en pausa · cuadro %d/%d", g_anim_pause_frame + 1, TRAZO_SPIN_FRAMES);
    else snprintf(view_label, sizeof(view_label), "%s · render real del candidato editable", g_result_angle_labels[g_result_angle]);
    ui_text_w(u, r.x + 20, r.y + 682, 460, 11.0f, FONT_SEMIBOLD, C_TEXT, 2, view_label);
    snprintf(b, sizeof(b), "Último render aplicado: %s", when[0] ? when : "pendiente");
    ui_text_w(u, r.x + 20, r.y + 704, 460, 9.5f, FONT_REGULAR, C_DIM, 2, b);
    if (ui_button(u, ui_rect(r.x + 20, r.y + 719, 140, 28), UI_ID + 8220, "Girar <", BTN_SOFT)) {
        if (!result_orbit_ready()) snprintf(g_size_msg, sizeof(g_size_msg), "El giro aún se está generando; espera a que termine la cadena.");
        else {
            g_anim_state = 0;
            g_result_angle = (g_result_angle + 7) % 8;
            snprintf(g_size_msg, sizeof(g_size_msg), "Vista: %s", g_result_angle_labels[g_result_angle]);
        }
    }
    if (ui_button(u, ui_rect(r.x + 168, r.y + 719, 140, 28), UI_ID + 8221, "Girar >", BTN_SOFT)) {
        if (!result_orbit_ready()) snprintf(g_size_msg, sizeof(g_size_msg), "El giro aún se está generando; espera a que termine la cadena.");
        else {
            g_anim_state = 0;
            g_result_angle = (g_result_angle + 1) % 8;
            snprintf(g_size_msg, sizeof(g_size_msg), "Vista: %s", g_result_angle_labels[g_result_angle]);
        }
    }
    if (ui_button(u, ui_rect(r.x + 316, r.y + 719, 164, 28), UI_ID + 8222,
                  g_anim_state == 1 ? "Pausar" : "Reproducir", g_anim_state == 1 ? BTN_PRIMARY : BTN_SOFT)) {
        if (g_anim_state == 1) { g_anim_state = 2; g_result_stamp = -1; snprintf(g_size_msg, sizeof(g_size_msg), "Animación en pausa · pulsa Reproducir para continuar."); }
        else if (!result_anim_ready()) {
            g_anim_state = 0;
            snprintf(g_size_msg, sizeof(g_size_msg), "La animación aún se está generando; espera a que termine la cadena.");
        }
        else {
            double offset = g_anim_state == 2 ? (double)g_anim_pause_frame / TRAZO_SPIN_FPS : 0.0;
            g_anim_start = plat_now() - offset; g_anim_state = 1; g_result_stamp = -1; g_result_loaded_path[0] = 0;
            snprintf(g_size_msg, sizeof(g_size_msg), "Base giratoria + jiggle horneado en reproducción · 360° en 3 s.");
        }
    }

    float rx = r.x + 510.0f, rw = r.w - 530.0f, ry = r.y + 62.0f;
    ui_text(u, rx, ry, 20.0f, FONT_SEMIBOLD, C_TEXT, "Cuerpo T3 visible y editable");
    ui_text_wrap(u, ui_rect(rx, ry + 34, rw, 46), 11.0f, FONT_REGULAR, C_MUTED, 1.5f,
                 "Esta es la salida real del cuerpo base. Mueve una proporción o aplica la propuesta de imagen; guarda y observa el nuevo render aquí mismo.");
    snprintf(b, sizeof(b), "Candidato actual: Muslo + %.2f · %d cambio(s) respecto a la base T3", (double)g_size_values[2], size_changed_count());
    ui_text_w(u, rx, ry + 90, rw, 12.0f, FONT_SEMIBOLD, C_TEXT, 0, b);
    /* Controles reales del candidato: sustituyen el antiguo slider decorativo Muslo+. */
    float cgap = 8.0f, cw2 = (rw - cgap) * 0.5f;
    size_slider(u, rx, ry + 120, cw2, 41);
    size_slider(u, rx + cw2 + cgap, ry + 120, cw2, 42);
    ui_text_w(u, rx, ry + 170, rw, 11.0f, FONT_SEMIBOLD, g_size_dirty ? C_WARN : C_GOOD, 0, g_size_msg);
    float gap = 8.0f, bw = (rw - gap * 2.0f) / 3.0f, by = ry + 202.0f;
    if (ui_button(u, ui_rect(rx, by, bw, 38), UI_ID + 8202, "Guardar y actualizar", BTN_PRIMARY)) size_save_and_apply(a);
    if (ui_button(u, ui_rect(rx + bw + gap, by, bw, 38), UI_ID + 8203, "Exportar GLB + PNG", BTN_SOFT)) {
        if (plat_run_tool("trazo\\tools\\trazo_exportar_resultado.py")) { mod_refresh(); app_toast(a, "Resultado exportado a exports/resultado_t3: GLB, PNG y manifiesto."); }
        else app_toast(a, "No se pudo exportar. Guarda y espera a que termine el render actual.");
    }
    if (ui_button(u, ui_rect(rx + 2.0f * (bw + gap), by, bw, 38), UI_ID + 8204, "Aplicar propuesta de imagen", BTN_SOFT)) {
        g_size_dirty = 0;
        if (plat_start_tool("trazo\\tools\\trazo_aplicar_propuesta_resultado.py")) {
            snprintf(g_size_msg, sizeof(g_size_msg), "Aplicando automáticamente la propuesta de imagen al candidato…");
            app_toast(a, "Propuesta de imagen: escribiendo dosis absolutas y renderizando en segundo plano.");
        } else {
            snprintf(g_size_msg, sizeof(g_size_msg), "No se pudo iniciar la aplicación de la propuesta de imagen.");
            app_toast(a, "No se pudo lanzar el aplicador de la propuesta de imagen.");
        }
    }
    /* Espacio recuperado: se retiraron diagnósticos largos de render/jiggle/hashes
       de esta pantalla (siguen en evidencia e informe). Aquí van los controles
       reales de busto y glúteos, en dos columnas, editables en el candidato. */
    ui_text_w(u, rx, ry + 250, rw, 11.0f, FONT_SEMIBOLD, C_TEXT, 0, "BUSTO Y GLÚTEOS · controles reales del candidato");
    float by2 = ry + 276.0f;
    size_slider(u, rx, by2, cw2, 39);          /* busto: escala radial independiente */
    size_slider(u, rx + cw2 + cgap, by2, cw2, 40); /* glúteos: escala radial independiente */
    by2 += 42.0f;
    size_slider(u, rx, by2, cw2, 11);          /* busto: proyección - */
    size_slider(u, rx + cw2 + cgap, by2, cw2, 17); /* glúteos: forma / volumen nativo */
    by2 += 42.0f;
    size_slider(u, rx, by2, cw2, 12);          /* busto: volumen vertical - */
    size_slider(u, rx + cw2 + cgap, by2, cw2, 16); /* busto: descenso */
    by2 += 42.0f;
    size_slider(u, rx, by2, cw2, 13);          /* busto: distancia - */
    size_slider(u, rx + cw2 + cgap, by2, cw2, 15); /* torso: longitud vertical
                                                      nativa; alarga abdomen y
                                                      parte superior del torso */
    char msync[40] = "", status_line[240] = "";
    mget("t3rgb_medidas_plan_status", msync, sizeof(msync));
    int mbusy = !strcmp(msync, "MIDIENDO_FOTO") || !strcmp(msync, "APLICANDO");
    if (!strcmp(msync, "MIDIENDO_FOTO")) snprintf(status_line, sizeof(status_line), "Midiendo foto en local… espera");
    else if (!strcmp(msync, "APLICANDO")) snprintf(status_line, sizeof(status_line), "Aplicando propuesta… espera");
    else if (!strcmp(msync, "LISTA_PARA_APLICAR")) snprintf(status_line, sizeof(status_line), "Foto medida · propuesta lista para revisar y aplicar");
    else if (!strcmp(msync, "APLICADA")) snprintf(status_line, sizeof(status_line), "Última propuesta medida: aplicada al candidato");
    else if (!strcmp(msync, "DESACTUALIZADA")) snprintf(status_line, sizeof(status_line), "Propuesta anterior desactualizada · mide de nuevo");
    else if (!strcmp(msync, "FOTO_NO_APTA_POR_POSE")) snprintf(status_line, sizeof(status_line), "Foto no apta: la persona no está de pie o la imagen no muestra el cuerpo completo. Usa una foto de cuerpo entero, de pie y de frente.");
    else snprintf(status_line, sizeof(status_line), "Sin propuesta nueva pendiente · puedes editar y guardar los controles");
    ui_text_w(u, rx, ry + 452, rw, 10.2f, FONT_SEMIBOLD, (!strcmp(msync,"LISTA_PARA_APLICAR") || !strcmp(msync,"APLICADA")) ? C_GOOD : (!strcmp(msync,"FOTO_NO_APTA_POR_POSE") ? C_WARN : C_MUTED), 0, status_line);
    if (!strcmp(msync, "LISTA_PARA_APLICAR")) {
        float mg = 8.0f, mbw = (rw - mg) * 0.5f;
        if (ui_button(u, ui_rect(rx, ry + 500, mbw, 38), UI_ID + 8210, "Aplicar propuesta al modelo", BTN_PRIMARY)) menu_modules_aplicar_medidas(a);
        if (ui_button(u, ui_rect(rx + mbw + mg, ry + 500, mbw, 38), UI_ID + 8211, "Elegir otra foto", BTN_SOFT)) menu_modules_medir_foto(a);
    } else {
        const char *lab = mbusy ? (!strcmp(msync, "APLICANDO") ? "Aplicando propuesta… espera" : "Midiendo foto… espera") : (!strcmp(msync, "APLICADA") ? "Elegir nueva foto y medir" : "Elegir foto y medir");
    if (ui_button(u, ui_rect(rx, ry + 500, rw, 38), UI_ID + 8210, "Elegir foto y ajustar esqueleto (manual, sin IA)", mbusy ? BTN_SOFT : BTN_PRIMARY) && !mbusy) menu_modules_medir_foto(a);
    }
    if (ui_button(u, ui_rect(rx, ry + 548, rw, 30), UI_ID + 8212, "Retícula de triángulos 3D · malla real del candidato (5 vistas)", BTN_SOFT))
        open_folder(a, "docs\\references\\t3_triangle_annotations\\actual_candidate");
    (void)h;
}

/* --- Laboratorio local: sólo consulta de resultados automáticos --- */
static void tab_laboratorio(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; UiRect r = ui_rect(x, y, w, 410.0f); card_title(u, r, "Laboratorio local · mantenimiento automático en segundo plano · sólo resultados", C_ACCENT);
    static char lab_prev[32] = "";
    char act[48] = "", st[48] = "", msg[220] = "", when[64] = "", persp[64] = ""; mget("t3rgb_lab_last_action", act, sizeof(act)); mget("t3rgb_lab_status", st, sizeof(st)); mget("t3rgb_lab_message", msg, sizeof(msg)); mget("t3rgb_lab_updated_at", when, sizeof(when)); mget("t3rgb_persp07_status", persp, sizeof(persp));
    char b[320]; snprintf(b, sizeof(b), "Última acción: %s · estado %s · código %d · %s", act, st, mint("t3rgb_lab_returncode", -999), when); ui_text_w(u, r.x + 20, r.y + 50, r.w - 40, 11.0f, FONT_SEMIBOLD, C_TEXT, 0, b);
    snprintf(b, sizeof(b), "Evidencias disponibles: render %d · simetría %d · CP1-07 %d · CP2 %d · formas/areolas %d/%d · overlay %d · perspectiva %d", mint("t3rgb_lab_ready_render", 0), mint("t3rgb_lab_ready_medidas", 0), mint("t3rgb_lab_ready_cp1", 0), mint("t3rgb_lab_ready_cp2", 0), mint("t3rgb_lab_ready_formas", 0), mint("t3rgb_lab_ready_areolas", 0), mint("t3rgb_lab_ready_overlay", 0), mint("t3rgb_lab_ready_perspectiva", 0)); ui_text_w(u, r.x + 20, r.y + 74, r.w - 40, 10.3f, FONT_REGULAR, C_MUTED, 0, b);
    snprintf(b, sizeof(b), "Pose07: %s · perspectiva07 %s", (char*)msg, persp); ui_text_w(u, r.x + 20, r.y + 95, r.w - 40, 10.0f, FONT_REGULAR, C_DIM, 0, b);
    if (lab_prev[0] && !strcmp(lab_prev, "EJECUTANDO") && (!strcmp(st, "TERMINADO_OK") || !strcmp(st, "ERROR") || !strcmp(st, "TERMINADO_CON_ADVERTENCIAS")))
        app_toast(a, !strcmp(st, "TERMINADO_OK") ? "Laboratorio: trabajo en segundo plano finalizado correctamente." : (!strcmp(st, "TERMINADO_CON_ADVERTENCIAS") ? "Laboratorio: terminó con calidad limitada; hay resultado aproximado disponible para revisar." : "Laboratorio: el trabajo en segundo plano terminó con error."));
    strncpy(lab_prev, st, sizeof(lab_prev) - 1); lab_prev[sizeof(lab_prev) - 1] = 0;
    { int pc = mint("t3rgb_lab_progress_current", 0), pt = mint("t3rgb_lab_progress_total", 0); float frac = pt > 0 ? (float)pc / (float)pt : 0.0f; if (!strcmp(st, "EJECUTANDO") && frac <= 0.0f) frac = 0.08f; if (frac < 0.0f) frac = 0.0f; if (frac > 1.0f) frac = 1.0f;
      UiRect bar = ui_rect(r.x + 20, r.y + 113, r.w - 40, 6); ui_rrect(u, bar, 3.0f, C_LINE); if (frac > 0.0f) ui_rrect(u, ui_rect(bar.x, bar.y, bar.w * frac, bar.h), 3.0f, (!strcmp(st, "ERROR") || !strcmp(st, "TERMINADO_CON_ADVERTENCIAS")) ? C_WARN : C_ACCENT); }
    float gap = 8.0f, bw = (r.w - 40 - gap * 3) / 4.0f, by = r.y + 156.0f; int id = 8001;
    ui_text_w(u, r.x + 20, r.y + 130, r.w - 40, 10.2f, FONT_SEMIBOLD, C_TEXT, 0,
              "Mantenimiento automático: estado, simetría, progreso de forma, forwards, propuesta, informe y revisión. Ya no hay botones de mantenimiento.");
    if (ui_button(u, ui_rect(r.x + 20, by, bw, 34), UI_ID + id++, "Ver render aplicado", BTN_SOFT)) open_doc(a, "docs\\media\\3d\\candidates\\t3_editor_state\\after_custom_front.png");
    if (ui_button(u, ui_rect(r.x + 20 + (bw + gap), by, bw, 34), UI_ID + id++, "Visor de pose 07", BTN_SOFT)) { g_tab = 9; g_qlast = -1; u->focus = 0; }
    by += 42.0f; ui_text_w(u, r.x + 20, by, r.w - 40, 11.0f, FONT_SEMIBOLD, C_TEXT, 0, "Abrir evidencia y detalle real"); by += 24.0f;
    struct { const char *label; const char *path; } links[] = {
      {"Medidas L/R","docs\\references\\motor_proporciones\\t3_rgb_v2\\simetria_R1\\MEDIDAS_SIMETRIA.json"}, {"Pose simetría","docs\\references\\motor_proporciones\\t3_rgb_v2\\simetria_R1\\POSE_SIMETRIA.json"}, {"Apariencia simetría","docs\\references\\motor_proporciones\\t3_rgb_v2\\simetria_R1\\APARIENCIA_SIMETRIA.json"}, {"Resumen simetría","docs\\references\\motor_proporciones\\t3_rgb_v2\\simetria_R1\\RESUMEN_SIMETRIA.md"},
      {"CP1 observación07","docs\\references\\motor_proporciones\\t3_rgb_v2\\cp1_observacion07_R1\\CP1_OBSERVACION07.json"}, {"CP2 métricas","docs\\references\\motor_proporciones\\t3_rgb_v2\\cp2_posefit07_articulado_R1\\CP2_METRICS.json"}, {"Overlay CP2 v1","docs\\references\\motor_proporciones\\t3_rgb_v2\\cp2_posefit07_articulado_R1\\cp2_articulado07_overlay.png"}, {"Retícula T3 base","docs\\references\\motor_proporciones\\observaciones_v2\\internal_reticle\\DEMO_RETICULA_INTERNA.png"},
      {"Formas busto rescatadas","assets\\recipes\\salvado_senos_v01\\BREAST_FORM_RECIPES_V01.json"}, {"Areolas rescatadas","assets\\recipes\\salvado_senos_v01\\AREOLA_APPEARANCE_RECIPES_V01.json"}, {"Candidato BLEND","assets\\models\\candidates\\t3_editor_state\\trazo_t3_editor_custom_candidate.blend"}, {"Ruta crítica","docs\\RUTA_CRITICA_T3_RGB.md"}
    };
    for (int i = 0; i < 12; ++i) { int row = i / 4, col = i % 4; if (ui_button(u, ui_rect(r.x + 20 + col * (bw + gap), by + row * 40.0f, bw, 32), UI_ID + id++, links[i].label, BTN_GHOST)) open_doc(a, links[i].path); }
    ui_text_w(u, r.x + 20, r.y + 368, r.w - 40, 9.2f, FONT_REGULAR, C_DIM, 0, "Automático en segundo plano: estado, simetría, forma, forwards, propuesta, informe y revisión. Investigación pesada: sin botón y sin auto-arranque (CLI/legado).");
    (void)h;
}

static GfxImage g_pose_img, g_pose_ref; static int g_pose_loaded = 0, g_pose_state_loaded = 0;
static float g_pose_zoom = 1.0f, g_pose_dx = 0.0f, g_pose_dy = 0.0f, g_pose_rot = 0.0f, g_pose_opacity = 0.55f;
static int pose_state_load(void){ char buf[512]={0}; FILE*f=fopen("trazo\\docs\\references\\motor_proporciones\\t3_rgb_v2\\pose_viewer_state.json","rb"); if(!f)return 0; fread(buf,1,sizeof(buf)-1,f); fclose(f); char*p; if((p=strstr(buf,"\"zoom\"")))g_pose_zoom=(float)atof(strchr(p,':')+1); if((p=strstr(buf,"\"dx\"")))g_pose_dx=(float)atof(strchr(p,':')+1); if((p=strstr(buf,"\"dy\"")))g_pose_dy=(float)atof(strchr(p,':')+1); if((p=strstr(buf,"\"rot\"")))g_pose_rot=(float)atof(strchr(p,':')+1); if((p=strstr(buf,"\"opacity\"")))g_pose_opacity=(float)atof(strchr(p,':')+1); return 1; }
static void pose_state_save(void){ FILE*f=fopen("trazo\\docs\\references\\motor_proporciones\\t3_rgb_v2\\pose_viewer_state.json","wb"); if(f){fprintf(f,"{\"schema\":\"trazo.pose_view07_state/1\",\"zoom\":%.4f,\"dx\":%.2f,\"dy\":%.2f,\"rot\":%.2f,\"opacity\":%.3f,\"applied_to_solver\":false}",g_pose_zoom,g_pose_dx,g_pose_dy,g_pose_rot,g_pose_opacity);fclose(f);} }
static void tab_posevisor(App *a, float x, float y, float w, float h) {
    Ui *u = &a->ui; UiRect r = ui_rect(x, y, w, 590.0f);
    card_title(u, r, "Visor de pose 07 · embebido en la app · solo lectura", C_ACCENT);
    if (!g_pose_loaded) { g_pose_loaded = plat_asset_image("pose07_reticle.bmp", &g_pose_img.w, &g_pose_img.h, &g_pose_img.rgba) ? 1 : -1; if (!plat_asset_image("pose07_reference.bmp", &g_pose_ref.w, &g_pose_ref.h, &g_pose_ref.rgba)) g_pose_loaded=-1; g_pose_state_loaded = pose_state_load(); }
    UiRect art = ui_rect(r.x + 20, r.y + 52, 340, 515); ui_rrect(u, art, 12.0f, C_BG); ui_rrect_outline(u, art, 12.0f, 1.0f, C_LINE);
    if (g_pose_loaded == 1 && g_pose_img.rgba && g_pose_ref.rgba) {
        float sc = (art.w - 12) / (float)g_pose_ref.w; float sy = (art.h - 12) / (float)g_pose_ref.h; if (sy < sc) sc = sy;
        float dw0 = g_pose_ref.w * sc, dh0 = g_pose_ref.h * sc;
        ui_image(u, &g_pose_ref, art.x + (art.w - dw0) * 0.5f, art.y + (art.h - dh0) * 0.5f, dw0, dh0);
        gfx_draw_image_ex(&g_pose_img, art.x + art.w * 0.5f + g_pose_dx, art.y + art.h * 0.5f + g_pose_dy, dw0 * g_pose_zoom, dh0 * g_pose_zoom, g_pose_rot, g_pose_opacity);
    } else ui_text_w(u, art.x + 16, art.y + 24, art.w - 32, 12, FONT_REGULAR, C_WARN, 0, "No se encontró la retícula/referencia nativa 07.");
    float rx = r.x + 380, rw = r.w - 400, ty = r.y + 60;
    ui_text_w(u, rx, ty, rw, 13, FONT_SEMIBOLD, C_TEXT, 0, "Retícula T3 real + referencia 07 · alineación rígida"); ty += 30;
    ui_text_w(u, rx, ty, rw, 11, FONT_REGULAR, C_MUTED, 0, "El overlay se muestra dentro de la ventana nativa;ya no es obligatorio abrir el navegador para verlo."); ty += 42;
    ui_text_w(u, rx, ty, rw, 11, FONT_REGULAR, C_MUTED, 0, "Zoom, desplazamiento, rotación y opacidad son inspección visual; el ajuste se guarda pero aún no alimenta al solver."); ty += 50;
    if (wg_slider(u, ui_rect(rx, ty, rw, 36), UI_ID + 8101, "Zoom de inspección", &g_pose_zoom, 0.60f, 1.50f, "%.2f", 0.01f)) {}
    ty += 46;
    if (wg_slider(u, ui_rect(rx, ty, rw, 36), UI_ID + 8102, "Desplazamiento X (px)", &g_pose_dx, -120.0f, 120.0f, "%.0f", 1.0f)) {}
    ty += 46;
    if (wg_slider(u, ui_rect(rx, ty, rw, 36), UI_ID + 8103, "Desplazamiento Y (px)", &g_pose_dy, -160.0f, 160.0f, "%.0f", 1.0f)) {}
    ty += 54;
    ty += 46;
    if (wg_slider(u, ui_rect(rx, ty, rw, 36), UI_ID + 8106, "Rotación (grados)", &g_pose_rot, -45.0f, 45.0f, "%.1f", 0.5f)) {}
    ty += 46;
    if (wg_slider(u, ui_rect(rx, ty, rw, 36), UI_ID + 8107, "Opacidad del overlay", &g_pose_opacity, 0.10f, 1.0f, "%.2f", 0.01f)) {}
    ty += 50;
    if (ui_button(u, ui_rect(rx, ty, rw, 34), UI_ID + 8104, "Restablecer vista", BTN_SOFT)) { g_pose_zoom = 1.0f; g_pose_dx = 0.0f; g_pose_dy = 0.0f; g_pose_rot = 0.0f; g_pose_opacity = 0.55f; } 
    if (ui_button(u, ui_rect(rx + rw*0.5f + 4, ty, rw*0.5f - 4, 34), UI_ID + 8108, "Guardar ajuste", BTN_PRIMARY)) { pose_state_save(); app_toast(a, "Ajuste de vista guardado; no aplicado al solver."); }
    ty += 42;
    ui_text_w(u, rx, ty, rw, 11, FONT_SEMIBOLD, C_WARN, 0, "Retícula T3 de reposo · no es pose articulada válida"); ty += 24;
    ui_text_w(u, rx, ty, rw, 11, FONT_REGULAR, C_TEXT, 0, "Alineación inicial rigida; el ajuste manual aún debe validarse con CP2."); ty += 32;
    if (ui_button(u, ui_rect(rx, ty, rw, 36), UI_ID + 8105, "Visor avanzado de controles (HTML)", BTN_GHOST)) {
        if (plat_start_tool("trazo\\tools\\trazo_abrir_visor07.py")) app_toast(a, "Visor avanzado abierto aparte (rotación/opacidad/exportación JSON)."); }
    (void)h;
}

void scr_modules(App *a) {
    Ui *u = &a->ui;
    /* No abrir el estado en cada fotograma: el pipeline reemplaza el archivo
     * mientras tanto y una lectura demasiado frecuente puede fallar por
     * compartición. Cada0.2s es suficiente para una actualización percibida
     * como inmediata y deja respirar al escritor. */
    static double mod_read_poll = -1.0;
    if (mod_read_poll < 0.0 || a->now - mod_read_poll >= 0.2) { mod_read_poll = a->now; mod_read(); }
    static double mod_poll = -1.0; static int mod_auto_started = 0;
    if (mod_poll < 0.0 || a->now - mod_poll >= 1.2) {
        mod_poll = a->now;
        /* El pipeline de foto/aplicación publica él mismo su estado atómico al
         * inicio, en cada fase y al terminar. Mientras trabaja, la UI sólo
         * relee el archivo; no lanza cada1.2s otro generador que compita por
         * reemplazarlo y deje la ventana con una foto vieja. Fuera de ese
         * trabajo se conserva el refresco habitual de los demás módulos. */
        char fworking[48] = "";
        mget("t3rgb_medidas_plan_status", fworking, sizeof(fworking));
        if (!strcmp(fworking, "MIDIENDO_FOTO") || !strcmp(fworking, "APLICANDO")) mod_read();
        else mod_refresh();
    }
    if (!mod_auto_started) {
        mod_auto_started = 1;
        if (!getenv("TRAZO_SELFTEST") && !getenv("TRAZO_NO_AUTO_MAINT")) {
            if (plat_start_tool("trazo\\tools\\trazo_laboratorio_acciones.py mantenimiento"))
                app_toast(a, "Mantenimiento automático iniciado en segundo plano.");
        }
    }
    /* La búsqueda multi-fuente original vive en SC_SEARCH. La antigua pestaña
     * de esta posición era sólo el generador sintético Perchance: no buscaba
     * en los sitios del repositorio real ni permitía editarlos. */
    if (g_tab == 5) { scr_search(a); return; }
    float x = a->content.x, y = a->content.y, w = a->content.w, h = a->content.h;
    ui_text(u, x, y + 2, 30.0f, FONT_SEMIBOLD, C_TEXT, "Módulos");
    ui_text_w(u, x, y + 38, w, 11.5f, FONT_REGULAR, C_MUTED, 0,
              "Referencias, mediciones, mallas, calibración, cuarentena sintética y motor T3-RGB en un solo lugar. Inicio conserva el botón único que prepara la base.");
    ui_text_w(u, x + w - 430, y + 8, 430, 10.5f, FONT_REGULAR, C_DIM, 2, "Estado y mantenimiento: actualización automática en segundo plano");
    float ny = y + 74.0f;
    switch (g_tab) {
        case 0: tab_summary(a, x, ny, w, h); break;
        case 1: tab_refs(a, x, ny, w, h); break;
        case 2: tab_meshes(a, x, ny, w, h); break;
        case 3: tab_resultado(a, x, ny, w, h); break;
        case 4: tab_test3d(a, x, ny, w, h); break;
        /* case 5 se dibuja arriba con scr_search (búsqueda real). */
        case 6: tab_t3rgb(a, x, ny, w, h); break;
        case 7: tab_tamano(a, x, ny, w, h); break;
    case 8: tab_laboratorio(a, x, ny, w, h); break;
        case 9: tab_posevisor(a, x, ny, w, h); break;
        case 10: tab_perchance(a, x, ny, w, h); break;
        default: tab_summary(a, x, ny, w, h); break;
    }
    (void)h;
}
