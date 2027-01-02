/**
 * @file screens_photo.c
 * @brief Referencia fotográfica: esqueleto, pose, canon y ropa.
 *
 * ESTADO (2027-01-01): pantalla de foto con UNA acción principal tras elegir
 * la imagen: «Medir esta foto» ejecuta pose 3D, retícula, medida de triángulos
 * y propuesta de morfos. El panel muestra el resultado o la abstención; la
 * propuesta solo se aplica con una confirmación explícita en memoria. El
 * esqueleto de 15 puntos se puede arrastrar, pero no es obligatorio. En
 * «Opciones avanzadas» hay una vista previa de morfos aislada (no toca
 * g_motor.key_values ni g_reticula) con promoción explícita por archivo. La
 * ruta manual antigua y el diagnóstico quedan plegados allí.
 * La pose tiene calidad/rechazo provisional; no es un gate CP2 aprobado.
 *
 * MAPA:
 *   motor_pose_app / draw_pose_t3           pose y cámara 2D frontal.
 *   motor_pose_app con g_pose_modo_3d=1     refinamiento 3D ortográfico (LM).
 *   motor_refina_app                        refina pose con contorno de la retícula.
 *   motor_reticula_app / draw_reticula_c    retícula observada y correspondencias.
 *   motor_medida_app / draw_medida_triangulos_c  medida por triángulo (solo lectura).
 *   motor_inferencia_app                    CP4: propuesta de dos dosis de pierna.
 *   motor_inferencia_apply_app              aplica/valida en memoria con rollback.
 *   photo_measure_all                       botón único: pose -> retícula ->
 *                                            medida -> propuesta, reutilizando
 *                                            la retícula ya construida.
 *   photo_preview_panel / g_preview_keys     vista previa aislada de morfos;
 *                                            el overlay usa claves explícitas.
 *   photo_guardar_vista_previa_t3            promoción a la propuesta JSON;
 *                                            no copia valores a g_motor.
 *   photo_panel_flow                       pasos, estados y opciones avanzadas.
 *
 * PENDIENTE:
 *   - «Medir con el método manual anterior», en Opciones avanzadas, sigue
 *     lanzando tools/trazo_trabajador_foto_manual.py (GrabCut + anchos +
 *     cotejador + traductor Python); el motor C aún no mide anchos ni aplica
 *     dosis como producto;
 *   - la medida por triángulo (C) no infiere desplazamientos 3D, no hace
 *     rerender, validación ni rollback;
 *   - la inferencia de morfos (C) solo propone dos dosis de pierna (muslo y
 *     pantorrilla) con restricción a secciones 11–14 y pose RMS <= 15 px
 *     provisional; puede aplicarlas/validarlas en memoria con rollback, pero
 *     no guarda el blend ni hace CP6;
 *   - la ruta 2D es frontal ortográfica con giros en el plano; la 3D añade
 *     rotación libre de cámara y huesos, pero es ortográfica. Una pose
 *     rechazada no se usa para retícula/inferencia; los umbrales son
 *     provisionales y no se han validado con un lote de fotos reales;
 *   - la pose 3D es ortográfica con rotación libre en 3 ejes, refinada desde la
 *     2D con LM; faltan perspectiva, confianza calibrada por punto, datos de
 *     profundidad y validación en foto real;
 *   - la retícula debe tener cobertura >=75 % y IoU de silueta >=0,91, ambos
 *     calibrados en el banco sintético; no son umbrales validados en foto real
 *     ni sustituyen CP2;
 *   - el refinador puede mejorar IoU/cobertura sin cruzar el 75 %; su peso de
 *     contorno 18 y seis rondas se probaron en un caso sintético, faltan
 *     holdout y foto real;
 *   - no hay clic real verificado en los botones nuevos de C.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <direct.h>
#else
#include <sys/stat.h>
#endif

#include "palette.h"
#include "figure.h"
#include "photo.h"
#include "platform.h"
#include "screens.h"
#include "widgets.h"
#include "motor_t3.h"
#include "motor_reticula.h"
#include "motor_medida_triangulos.h"
#include "motor_inferencia_morfos.h"
#include "motor_ajuste_silueta.h"
#include "motor_refina_pose.h"
#include "motor_registro_reticula.h"
#include "motor_blender_sync.h"
#include "trazo_relieve_anatomico.h"

#define PHOTO_REF_DIR                                                         \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"     \
    "refs_privadas\\imagenes"

static const char *joint_names[PH_COUNT] = {
    "cabeza", "barbilla", "cuello", "hombro izq", "hombro der", "codo izq",
    "codo der", "muñeca izq", "muñeca der", "cadera izq", "cadera der",
    "rodilla izq", "rodilla der", "tobillo izq", "tobillo der"};

/* Diagnóstico de solo lectura del ajuste de pose (se implementa al final del
 * archivo, después de photo_json_escape). */
static void photo_write_pose_diag(App *a);

static int path_equals(const char *a, const char *b) {
    while (*a && *b) {
        char ca = (*a == '\\') ? '/' : *a;
        char cb = (*b == '\\') ? '/' : *b;
        if (ca != cb) return 0;
        ++a;
        ++b;
    }
    return *a == *b;
}

/* Guarda el esqueleto manual de 15 puntos para que el trabajador T3 mida la
 * foto sin IA (GrabCut + anchos perpendiculares) en cualquier pose. */
static int photo_save_t3_manual(const PhotoRef *p) {
    if (!p || !p->path[0] || !p->img.rgba) return 0;
    char path[1024];
    snprintf(path, sizeof(path), "%s\\..\\build\\foto_manual_t3.json", plat_exe_dir());
    FILE *f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "{\n  \"schema\": \"trazo.foto.manual_t3/1\",\n  \"path\": \"");
    for (const char *s = p->path; *s; ++s) fputc(*s == '\\' ? '/' : *s, f);
    fprintf(f, "\",\n  \"width\": %d,\n  \"height\": %d,\n  \"joints\": [\n", p->img.w, p->img.h);
    for (int i = 0; i < PH_COUNT; ++i)
        fprintf(f, "    [%.6f, %.6f]%s\n", (double)p->joint[i][0], (double)p->joint[i][1], i + 1 < PH_COUNT ? "," : "");
    fprintf(f, "  ]\n}\n");
    fclose(f);
    return 1;
}

static inline void line2(Ui *u, float x0, float y0, float x1, float y1,
                         uint32_t col, float w) {
    ui_line(u, x0, y0, x1, y1, w + 2.0f, 0x10131890u);
    ui_line(u, x0, y0, x1, y1, w, col);
}

static inline void joint_pt(Ui *u, float x, float y, float r, bool hot) {
    ui_circle(u, x, y, r + 2.0f, 0x101318C0u);
    ui_circle(u, x, y, r, hot ? 0xFFFFFFFFu : C_ACCENT);
    ui_circle(u, x, y, r * 0.45f, 0x101318FFu);
}

/* --- Retícula 2D -------------------------------------------------------- */
#define RET_MAX_V 20000
#define RET_MAX_T 20000
#define RET_MAX_D 4096
static float g_ret_obs_v[RET_MAX_V][2];
static int g_ret_obs_vn = 0;
static int g_ret_obs_t[RET_MAX_T][3];
static int g_ret_obs_tn = 0;
static float g_ret_t3_v[RET_MAX_V][2];
static int g_ret_t3_vn = 0;
static int g_ret_t3_t[RET_MAX_T][3];
static int g_ret_t3_tn = 0;
static float g_ret_disp[RET_MAX_D][4];
static int g_ret_disp_n = 0;
static char g_ret_photo[1024];
static bool g_ret_on = false;

static bool ret_load(App *a) {
    char path[1024];
    snprintf(path, sizeof(path), "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\cotejo_reticula_R1\\ultima_foto\\reticula_2d_app.txt", plat_exe_dir());
    FILE *f = fopen(path, "rb");
    if (!f) return false;
    g_ret_obs_vn = g_ret_obs_tn = g_ret_t3_vn = g_ret_t3_tn = g_ret_disp_n = 0;
    g_ret_photo[0] = 0;
    char line[1200];
    while (fgets(line, sizeof(line), f)) {
        float x0, y0, x1, y1;
        int i0, i1, i2, sw, sh;
        if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
        if (sscanf(line, "SIZE %d %d", &sw, &sh) == 2) { (void)sw; (void)sh; }
        else if (sscanf(line, "OBSV %f %f", &x0, &y0) == 2) {
            if (g_ret_obs_vn < RET_MAX_V) { g_ret_obs_v[g_ret_obs_vn][0] = x0; g_ret_obs_v[g_ret_obs_vn][1] = y0; g_ret_obs_vn++; }
        } else if (sscanf(line, "OBST %d %d %d", &i0, &i1, &i2) == 3) {
            if (g_ret_obs_tn < RET_MAX_T) { g_ret_obs_t[g_ret_obs_tn][0] = i0; g_ret_obs_t[g_ret_obs_tn][1] = i1; g_ret_obs_t[g_ret_obs_tn][2] = i2; g_ret_obs_tn++; }
        } else if (sscanf(line, "T3V %f %f", &x0, &y0) == 2) {
            if (g_ret_t3_vn < RET_MAX_V) { g_ret_t3_v[g_ret_t3_vn][0] = x0; g_ret_t3_v[g_ret_t3_vn][1] = y0; g_ret_t3_vn++; }
        } else if (sscanf(line, "T3T %d %d %d", &i0, &i1, &i2) == 3) {
            if (g_ret_t3_tn < RET_MAX_T) { g_ret_t3_t[g_ret_t3_tn][0] = i0; g_ret_t3_t[g_ret_t3_tn][1] = i1; g_ret_t3_t[g_ret_t3_tn][2] = i2; g_ret_t3_tn++; }
        } else if (sscanf(line, "DISP %f %f %f %f", &x0, &y0, &x1, &y1) == 4) {
            if (g_ret_disp_n < RET_MAX_D) { g_ret_disp[g_ret_disp_n][0] = x0; g_ret_disp[g_ret_disp_n][1] = y0; g_ret_disp[g_ret_disp_n][2] = x1; g_ret_disp[g_ret_disp_n][3] = y1; g_ret_disp_n++; }
        } else if (strncmp(line, "PHOTO ", 6) == 0) {
            snprintf(g_ret_photo, sizeof(g_ret_photo), "%s", line + 6);
            size_t n = strlen(g_ret_photo);
            while (n > 0 && (g_ret_photo[n - 1] == '\n' || g_ret_photo[n - 1] == '\r')) g_ret_photo[--n] = 0;
        }
    }
    fclose(f);
    if (g_ret_obs_vn == 0 || g_ret_t3_vn == 0) return false;
    if (g_ret_photo[0] && a->ref.path[0] && !path_equals(g_ret_photo, a->ref.path)) return false;
    return true;
}

static void draw_reticula2d(App *a, float ox, float oy, float dw, float dh) {
    Ui *u = &a->ui;
    float tri[8];

    for (int i = 0; i < g_ret_obs_tn; i++) {
        int p0 = g_ret_obs_t[i][0], p1 = g_ret_obs_t[i][1], p2 = g_ret_obs_t[i][2];
        if ((unsigned)p0 >= (unsigned)g_ret_obs_vn ||
            (unsigned)p1 >= (unsigned)g_ret_obs_vn ||
            (unsigned)p2 >= (unsigned)g_ret_obs_vn) continue;
        tri[0] = tri[6] = ox + g_ret_obs_v[p0][0] * dw;
        tri[1] = tri[7] = oy + g_ret_obs_v[p0][1] * dh;
        tri[2] = ox + g_ret_obs_v[p1][0] * dw;
        tri[3] = oy + g_ret_obs_v[p1][1] * dh;
        tri[4] = ox + g_ret_obs_v[p2][0] * dw;
        tri[5] = oy + g_ret_obs_v[p2][1] * dh;
        ui_polyline(u, tri, 4, 1.0f, 0x00C8FF70u);
    }
    for (int i = 0; i < g_ret_obs_vn; i++)
        ui_circle(u, ox + g_ret_obs_v[i][0] * dw, oy + g_ret_obs_v[i][1] * dh, 1.7f, 0x00C8FFD0u);

    for (int i = 0; i < g_ret_t3_tn; i++) {
        int p0 = g_ret_t3_t[i][0], p1 = g_ret_t3_t[i][1], p2 = g_ret_t3_t[i][2];
        if ((unsigned)p0 >= (unsigned)g_ret_t3_vn ||
            (unsigned)p1 >= (unsigned)g_ret_t3_vn ||
            (unsigned)p2 >= (unsigned)g_ret_t3_vn) continue;
        tri[0] = tri[6] = ox + g_ret_t3_v[p0][0] * dw;
        tri[1] = tri[7] = oy + g_ret_t3_v[p0][1] * dh;
        tri[2] = ox + g_ret_t3_v[p1][0] * dw;
        tri[3] = oy + g_ret_t3_v[p1][1] * dh;
        tri[4] = ox + g_ret_t3_v[p2][0] * dw;
        tri[5] = oy + g_ret_t3_v[p2][1] * dh;
        ui_polyline(u, tri, 4, 1.0f, 0xFF3CC848u);
    }
    for (int i = 0; i < g_ret_t3_vn; i++)
        ui_circle(u, ox + g_ret_t3_v[i][0] * dw, oy + g_ret_t3_v[i][1] * dh, 1.1f, 0xFF3CC890u);

    for (int i = 0; i < g_ret_disp_n; i++) {
        float x0 = ox + g_ret_disp[i][0] * dw, y0 = oy + g_ret_disp[i][1] * dh;
        float x1 = ox + g_ret_disp[i][2] * dw, y1 = oy + g_ret_disp[i][3] * dh;
        line2(u, x0, y0, x1, y1, 0xFFD200F0u, 1.8f);
        ui_circle(u, x1, y1, 2.0f, 0xFFD200FFu);
    }
}

/* Precalcula los 15 puntos del esqueleto en coordenadas de pantalla */
static inline void project_joints_screen(const PhotoRef *p, float ox, float oy,
                                         float dw, float dh, float j[PH_COUNT][2]) {
    for (int i = 0; i < PH_COUNT; i++) {
        j[i][0] = ox + p->joint[i][0] * dw;
        j[i][1] = oy + p->joint[i][1] * dh;
    }
}

static void draw_photo_base(Ui *u, const PhotoRef *p, const float j[PH_COUNT][2], float dh) {
    float d = p->joint[PH_CHIN][1] - p->joint[PH_HEAD][1];
    if (d < 0.005f) d = 0.05f;
    float Hpx = 2.0f * d * dh;
    const uint32_t fill = 0x8FB4FF38u;
    const uint32_t line = 0x8FB4FFB0u;

    ui_ellipse(u, j[PH_HEAD][0], j[PH_HEAD][1], Hpx * 0.33f, Hpx * 0.47f, fill);
    ui_ring(u, j[PH_HEAD][0], j[PH_HEAD][1], Hpx * 0.47f, 1.2f, 0, 6.283f, line);

    float oxy[12] = {
        j[PH_NECK][0], j[PH_NECK][1],
        j[PH_SH_L][0], j[PH_SH_L][1],
        j[PH_HIP_L][0], j[PH_HIP_L][1],
        j[PH_HIP_R][0], j[PH_HIP_R][1],
        j[PH_SH_R][0], j[PH_SH_R][1],
        j[PH_NECK][0], j[PH_NECK][1]
    };
    ui_poly(u, oxy, 5, fill);
    float mcx = (j[PH_HIP_L][0] + j[PH_HIP_R][0]) * 0.5f;
    float mcy = (j[PH_HIP_L][1] + j[PH_HIP_R][1]) * 0.5f;
    ui_ellipse(u, mcx, mcy + Hpx * 0.10f,
               fabsf(j[PH_HIP_R][0] - j[PH_HIP_L][0]) * 0.55f, Hpx * 0.16f, fill);
    ui_polyline(u, oxy, 6, 1.4f, line);

    static const int limbs[2][6] = {
        {PH_SH_L, PH_EL_L, PH_WR_L, PH_HIP_L, PH_KNEE_L, PH_ANK_L},
        {PH_SH_R, PH_EL_R, PH_WR_R, PH_HIP_R, PH_KNEE_R, PH_ANK_R}
    };
    for (int s = 0; s < 2; s++) {
        const int *idx = limbs[s];
        ui_line(u, j[idx[0]][0], j[idx[0]][1], j[idx[1]][0], j[idx[1]][1], Hpx * 0.12f, fill);
        ui_line(u, j[idx[1]][0], j[idx[1]][1], j[idx[2]][0], j[idx[2]][1], Hpx * 0.10f, fill);
        ui_line(u, j[idx[3]][0], j[idx[3]][1], j[idx[4]][0], j[idx[4]][1], Hpx * 0.17f, fill);
        ui_line(u, j[idx[4]][0], j[idx[4]][1], j[idx[5]][0], j[idx[5]][1], Hpx * 0.13f, fill);
        for (int i = 0; i < 3; i++)
            ui_circle(u, j[idx[i]][0], j[idx[i]][1], Hpx * 0.055f, fill);
        for (int i = 3; i < 6; i++)
            ui_circle(u, j[idx[i]][0], j[idx[i]][1], Hpx * 0.065f, fill);
    }
}

static void draw_brunet(Ui *u, const float j[PH_COUNT][2]) {
    const uint32_t blue = 0x3D6BFFFFu;
    const uint32_t red = 0xE2483DFFu;
    const uint32_t green = 0x57B85AFFu;
    const uint32_t yellow = 0xF2C94CFFu;

    float hx = j[PH_HEAD][0], hy = j[PH_HEAD][1], cy = j[PH_CHIN][1];
    float hh = fabsf(cy - hy) * 2.0f;
    if (hh < 8.0f) hh = 8.0f;
    float r = hh * 0.46f;

    /* Cabeza Loomis */
    ui_circle(u, hx, hy, r, 0xF2C94C22u);
    ui_ring(u, hx, hy, r, 2.0f, 0.0f, 6.283f, yellow);
    ui_line(u, hx, hy - r * 1.05f, hx, cy, 1.6f, yellow);
    ui_line(u, hx - r, hy, hx + r, hy, 1.6f, yellow);
    ui_line(u, hx - r * 0.55f, hy + r * 0.45f, hx, cy, 1.4f, yellow);
    ui_line(u, hx + r * 0.55f, hy + r * 0.45f, hx, cy, 1.4f, yellow);
    ui_line(u, hx - r, hy, hx - r * 0.55f, hy + r * 0.45f, 1.4f, yellow);
    ui_line(u, hx + r, hy, hx + r * 0.55f, hy + r * 0.45f, 1.4f, yellow);

    /* Torso y pelvis en azul */
    float torso[12] = {
        j[PH_NECK][0], j[PH_NECK][1],
        j[PH_SH_L][0], j[PH_SH_L][1],
        j[PH_HIP_L][0], j[PH_HIP_L][1],
        j[PH_HIP_R][0], j[PH_HIP_R][1],
        j[PH_SH_R][0], j[PH_SH_R][1],
        j[PH_NECK][0], j[PH_NECK][1]
    };
    ui_poly(u, torso, 5, 0x3D6BFF26u);
    ui_polyline(u, torso, 6, 1.8f, blue);
    ui_line(u, j[PH_SH_L][0], j[PH_SH_L][1], j[PH_SH_R][0], j[PH_SH_R][1], 1.5f, blue);

    float pelvis[10] = {
        j[PH_HIP_L][0], j[PH_HIP_L][1],
        j[PH_HIP_R][0], j[PH_HIP_R][1],
        j[PH_HIP_R][0] + 6.0f, j[PH_HIP_R][1] + hh * 0.20f,
        j[PH_HIP_L][0] - 6.0f, j[PH_HIP_L][1] + hh * 0.20f,
        j[PH_HIP_L][0], j[PH_HIP_L][1]
    };
    ui_poly(u, pelvis, 4, 0x3D6BFF33u);
    ui_polyline(u, pelvis, 5, 1.8f, blue);

    for (int s = 0; s < 2; s++) {
        int idx = s ? PH_ANK_R : PH_ANK_L;
        float ax = j[idx][0], ay = j[idx][1];
        float toe = s ? 1.0f : -1.0f;
        ui_line(u, ax, ay, ax + toe * hh * 0.16f, ay + hh * 0.10f, 3.0f, blue);
        ui_line(u, ax, ay + hh * 0.10f, ax + toe * hh * 0.16f, ay + hh * 0.10f, 2.0f, blue);
    }

    /* Columna y articulaciones en rojo */
    float spine[8] = {
        hx, hy,
        j[PH_NECK][0], j[PH_NECK][1],
        (j[PH_SH_L][0] + j[PH_SH_R][0]) * 0.5f, (j[PH_SH_L][1] + j[PH_SH_R][1]) * 0.5f,
        (j[PH_HIP_L][0] + j[PH_HIP_R][0]) * 0.5f, (j[PH_HIP_L][1] + j[PH_HIP_R][1]) * 0.5f
    };
    ui_polyline(u, spine, 4, 2.2f, red);
    for (int i = 0; i < PH_COUNT; i++) {
        float jx = j[i][0], jy = j[i][1];
        ui_circle(u, jx, jy, 3.2f, red);
        ui_line(u, jx - 3.5f, jy - 3.5f, jx + 3.5f, jy + 3.5f, 1.0f, red);
        ui_line(u, jx - 3.5f, jy + 3.5f, jx + 3.5f, jy - 3.5f, 1.0f, red);
    }

    /* Extremidades en verde */
    static const int limbs[2][6] = {
        {PH_SH_L, PH_EL_L, PH_WR_L, PH_HIP_L, PH_KNEE_L, PH_ANK_L},
        {PH_SH_R, PH_EL_R, PH_WR_R, PH_HIP_R, PH_KNEE_R, PH_ANK_R}
    };
    for (int s = 0; s < 2; s++) {
        const int *idx = limbs[s];
        ui_line(u, j[idx[0]][0], j[idx[0]][1], j[idx[1]][0], j[idx[1]][1], hh * 0.13f, 0x57B85A44u);
        ui_line(u, j[idx[1]][0], j[idx[1]][1], j[idx[2]][0], j[idx[2]][1], hh * 0.11f, 0x57B85A44u);
        ui_line(u, j[idx[3]][0], j[idx[3]][1], j[idx[4]][0], j[idx[4]][1], hh * 0.19f, 0x57B85A44u);
        ui_line(u, j[idx[4]][0], j[idx[4]][1], j[idx[5]][0], j[idx[5]][1], hh * 0.14f, 0x57B85A44u);
        for (int i = 0; i < 6; i++) ui_circle(u, j[idx[i]][0], j[idx[i]][1], 2.2f, green);
    }
}

static void draw_people_boxes(App *a, float ox, float oy, float dw, float dh) {
    PhotoRef *p = &a->ref;
    if (p->npeople <= 0) return;
    for (int i = 0; i < p->npeople; i++) {
        PhotoPerson *q = &p->people[i];
        if (!q->valid || q->bbox[2] <= 0) continue;
        UiRect r = ui_rect(ox + q->bbox[0] * dw, oy + q->bbox[1] * dh,
                           q->bbox[2] * dw, q->bbox[3] * dh);
        bool sel = (i == p->person);
        ui_rrect_outline(&a->ui, r, 6.0f, sel ? 2.2f : 1.2f,
                         sel ? C_ACCENT : ui_alpha(C_PAPER, 0.55f));
        char tag[16];
        snprintf(tag, sizeof(tag), "P%d", i + 1);
        ui_rrect(&a->ui, ui_rect(r.x + 4, r.y + 4, 28, 18), 6.0f,
                 sel ? C_ACCENT : C_SURF3);
        ui_text(&a->ui, r.x + 8, r.y + 17, 10.0f, FONT_SEMIBOLD,
                sel ? C_BG : C_TEXT, "%s", tag);
        if (!sel) {
            uint32_t dot_col = ui_alpha(C_ACCENT, 0.65f);
            for (int k = 0; k < PH_COUNT; k++)
                ui_circle(&a->ui, ox + q->joint[k][0] * dw,
                          oy + q->joint[k][1] * dh, 2.4f, dot_col);
        }
    }
}

static void draw_skeleton(App *a, UiRect art, float ox, float oy, float dw, float dh) {
    Ui *u = &a->ui;
    PhotoRef *p = &a->ref;
    const PhotoAnalysis *an = &p->an;
    bool hot_drag = p->drag >= 0;

    float j[PH_COUNT][2];
    project_joints_screen(p, ox, oy, dw, dh, j);

    if (p->show_base) {
        draw_photo_base(u, p, j, dh);
        ui_text_w(u, art.x + art.w - 116, art.y + 12, 104, 9.5f, FONT_SEMIBOLD,
                  0xB8CCFFFFu, 2, "FIGURA BASE");
    }
    if (p->brunet) {
        draw_brunet(u, j);
    }

    if (p->analyzed) {
        UiRect roi = ui_rect(ox + an->roi[0] * dw, oy + an->roi[1] * dh,
                             an->roi[2] * dw, an->roi[3] * dh);
        ui_rrect(u, roi, 4.0f, ui_alpha(C_ACCENT, 0.10f));
        ui_rrect_outline(u, roi, 4.0f, 1.2f, ui_alpha(C_ACCENT, 0.55f));
        ui_text(u, roi.x + 6, roi.y + 4, 9.0f, FONT_SEMIBOLD,
                ui_alpha(C_ACCENT, 0.9f), "ROPA");
    }

    if (!p->brunet) {
        const uint32_t col = 0xF2C14EFFu;
        line2(u, j[PH_NECK][0], j[PH_NECK][1], j[PH_SH_L][0], j[PH_SH_L][1], col, 1.8f);
        line2(u, j[PH_NECK][0], j[PH_NECK][1], j[PH_SH_R][0], j[PH_SH_R][1], col, 1.8f);
        line2(u, j[PH_SH_L][0], j[PH_SH_L][1], j[PH_SH_R][0], j[PH_SH_R][1], col, 2.0f);
        line2(u, j[PH_HIP_L][0], j[PH_HIP_L][1], j[PH_HIP_R][0], j[PH_HIP_R][1], col, 2.0f);
        line2(u, j[PH_NECK][0], j[PH_NECK][1],
              (j[PH_HIP_L][0] + j[PH_HIP_R][0]) * 0.5f,
              (j[PH_HIP_L][1] + j[PH_HIP_R][1]) * 0.5f, col, 1.8f);
        line2(u, j[PH_HEAD][0], j[PH_HEAD][1], j[PH_CHIN][0], j[PH_CHIN][1], col, 1.4f);

        static const int segs[8][2] = {
            {PH_SH_L, PH_EL_L}, {PH_EL_L, PH_WR_L},
            {PH_HIP_L, PH_KNEE_L}, {PH_KNEE_L, PH_ANK_L},
            {PH_SH_R, PH_EL_R}, {PH_EL_R, PH_WR_R},
            {PH_HIP_R, PH_KNEE_R}, {PH_KNEE_R, PH_ANK_R}
        };
        for (int s = 0; s < 8; s++) {
            int a0 = segs[s][0], a1 = segs[s][1];
            line2(u, j[a0][0], j[a0][1], j[a1][0], j[a1][1], col, 1.7f);
        }
        for (int i = 0; i < PH_COUNT; i++) {
            float r = (i == PH_HEAD) ? 7.0f : (i == PH_CHIN ? 5.0f : 4.2f);
            joint_pt(u, j[i][0], j[i][1], r, hot_drag && p->drag == i);
        }
    }

    if (p->analyzed) {
        float hh = 2.0f * (p->joint[PH_CHIN][1] - p->joint[PH_HEAD][1]);
        float top = p->joint[PH_HEAD][1] - (p->joint[PH_CHIN][1] - p->joint[PH_HEAD][1]);
        float rb = oy + (p->joint[PH_ANK_L][1] + p->joint[PH_ANK_R][1]) * 0.5f * dh;
        if (hh > 0.02f) {
            int n = (int)((p->joint[PH_ANK_L][1] - top) / hh + 0.5f);
            if (n > 12) n = 12;
            uint32_t c_line = ui_alpha(C_ACCENT, 0.55f);
            uint32_t c_tick = ui_alpha(C_ACCENT, 0.7f);
            uint32_t c_txt = ui_alpha(C_ACCENT, 0.85f);
            ui_line(u, ox + 10, oy + top * dh, ox + 10, rb, 1.2f, c_line);
            for (int i = 0; i <= n; i++) {
                float y = oy + (top + (float)i * hh) * dh;
                ui_line(u, ox + 4, y, ox + 16, y, 1.2f, c_tick);
                if (i > 0)
                    ui_text(u, ox + 18, y - 5, 8.5f, FONT_SEMIBOLD, c_txt, "%d", i);
            }
        }
    }
}

/* --- Pose y cámara en C (sin Python) ------------------------------------ */
#define POSE_MAX_V 20000
#define POSE_MAX_T 20000
static MotorT3 g_motor;
static int g_motor_ready = 0;
/* Bloque compartido Local\\TrazoBlenderSync: la vista previa (o el modelo
 * oficial) se publica aqui para que Blender la lea por mmap. El mapeo queda
 * abierto mientras viva la app. */
static MotorBlenderSyncMap g_blender_sync;
/* Último seq que la app ya publicó o aplicó desde Blender; evita reaplicar
 * paquetes propios y el eco entre los dos lados. */
static uint32_t g_blender_sync_last_seq = 0;
/* Registro v3 persistente para alimentar el filtro de vistas de la retícula. */
static MotorRegistroReticula g_registro_reticula;
static int g_registro_reticula_ready = 0;
/* Copia de las claves base cargadas del .bin. Los valores iniciales NO son
 * cero (p. ej. muslo 0.226, pantorrilla 0.128, busto 1.0), así que reiniciar
 * el análisis restaura esta copia en lugar de hacer memset a cero. */
static float *g_motor_base_keys = NULL;
static MotorT3Pose g_pose;
static int g_pose_ready = 0;
static int g_pose_on = 0;
static float g_body_buf[POSE_MAX_V * 3]; /* Búfer estático: evita malloc/free */
static float g_pose_v[POSE_MAX_V][2];
static int g_pose_vn = 0;
static int g_pose_t[POSE_MAX_T][3];
static int g_pose_tn = 0;
static float g_pose_j[MOTOR_T3_NJOINTS][2];
static float g_pose_rms = 0.0f, g_pose_max = 0.0f;
static char g_pose_photo[1024];
static int g_pose_modo_3d = 0;
static int g_pose_is_3d = 0;
static int g_pose_ok = 0;
static float g_pose_quality = 0.0f, g_pose_depth = 0.0f;
static char g_pose_reject[96];
static MotorReticula g_reticula;
static int g_rc_ready = 0;
static int g_rc_on = 0;
static int g_rc_pairs_on = 0;
static int g_rc_quality_ok = 0;
static char g_rc_quality_reason[96];
static char g_rc_photo[1024];
static MotorMedidaTriangulos g_medida;
static int g_medida_ready = 0;
static int g_medida_on = 0;
static char g_medida_photo[1024];
static MotorT3Pose g_pose_rc;
static int g_pose_rc_valid = 0;
static MotorInferenciaMorfos g_inf;
static int g_inf_ready = 0;
static char g_inf_photo[1024];
/* Secuencia de propuestas: permite que, tras aplicar una propuesta y encadenar
 * una nueva (reticula -> medida -> repropuesta), el botón de aplicar siga
 * disponible para la propuesta nueva aunque ya se haya aplicado una antes. */
static uint32_t g_inf_seq = 0;
static uint32_t g_apply_inf_seq = 0;
static uint8_t *g_rc_img = NULL;
static int g_rc_w = 0, g_rc_h = 0;
static int g_rc_img_ready = 0;
static float g_rc_joints[MOTOR_T3_NJOINTS][2];
static MotorInferenciaApplyResult g_apply;
static int g_apply_ready = 0;
static char g_apply_photo[1024];
static uint32_t g_t3_saved_seq = 0;
static char g_t3_saved_photo[1024];
/* Ajuste residual de silueta (posterior a complexion_fine). Propuesta y
 * resultado son independientes de los morfos; ambos viven solo en memoria. */
static MotorAjusteSilueta g_silueta;
static int g_silueta_ready = 0;
static char g_silueta_photo[1024];
static uint32_t g_silueta_seq = 0;
static uint32_t g_apply_silueta_seq = 0;
static MotorAjusteSiluetaApplyResult g_apply_silueta;
static int g_apply_silueta_ready = 0;
static char g_apply_silueta_photo[1024];
static MotorRefinaPoseResultado g_refina;
static int g_refina_ready = 0;
static char g_refina_photo[1024];
static bool g_photo_advanced = false;

/* Vista previa aislada de morfos. Ningún slider escribe g_motor.key_values ni
 * g_reticula: el overlay de abajo recibe este buffer de forma explícita. */
#define PHOTO_MAX_PREVIEW_KEYS 128
#define PHOTO_PREVIEW_ROWS 6
static float g_preview_keys[PHOTO_MAX_PREVIEW_KEYS];
static float g_preview_undo[PHOTO_MAX_PREVIEW_KEYS];
static int g_preview_ready = 0;
static int g_preview_dirty = 0;
static int g_preview_only_measure = 1;
static int g_preview_page = 0;
static char g_preview_msg[192] = "";
static int g_preview_msg_kind = 0;

/* Publica el vector que ve Blender en Local\\TrazoBlenderSync. Si el mapeo no
 * existe se crea una vez; si falla, la app sigue funcionando sin Blender. */
static void photo_blender_sync_publish(const float *values) {
    if (!g_motor_ready || !g_motor.key_names || !values || g_motor.n_keys == 0) return;
    if (!g_blender_sync.view) {
        if (!motor_blender_sync_open(&g_blender_sync, MOTOR_BLENDER_SYNC_NAME)) return;
    }
    MotorBlenderSyncBlock *block = motor_blender_sync_block(&g_blender_sync);
    if (!block) return;
    motor_blender_sync_write_values(block, &g_motor, values, MOTOR_BLENDER_SYNC_ORIGIN_APP);
    g_blender_sync_last_seq = block->seq;
}

/* Lee lo que haya movido el usuario en Blender y lo deja solo en out_values
 * (g_preview_keys). No toca g_motor.key_values ni la retícula observada. */
static int photo_blender_sync_pull(float *out_values) {
    if (!g_motor_ready || !g_motor.key_names || !out_values || g_motor.n_keys == 0) return 0;
    if (!g_blender_sync.view) {
        if (!motor_blender_sync_open(&g_blender_sync, MOTOR_BLENDER_SYNC_NAME)) return 0;
    }
    MotorBlenderSyncBlock *block = motor_blender_sync_block(&g_blender_sync);
    if (!block) return 0;
    return motor_blender_sync_pull(block, &g_motor, out_values, &g_blender_sync_last_seq);
}

static const char *photo_preview_key_name(uint32_t i) {
    if (!g_motor.key_names || i >= g_motor.n_keys) return "";
    return (const char *)g_motor.key_names[i];
}

static int photo_preview_key_allowed(const char *name) {
    if (!name || !name[0] || strcmp(name, "Basis") == 0) return 0;
    if (g_preview_only_measure && strncmp(name, "measure-", 8) != 0) return 0;
    return 1;
}

static int photo_preview_count_keys(void) {
    int n = 0;
    for (uint32_t i = 0; i < g_motor.n_keys && i < PHOTO_MAX_PREVIEW_KEYS; ++i)
        if (photo_preview_key_allowed(photo_preview_key_name(i))) n++;
    return n;
}

static int photo_preview_changed_count(void) {
    int n = 0;
    if (!g_motor_base_keys || !g_preview_ready) return 0;
    for (uint32_t i = 0; i < g_motor.n_keys && i < PHOTO_MAX_PREVIEW_KEYS; ++i) {
        if (strcmp(photo_preview_key_name(i), "Basis") == 0) continue;
        if (!isfinite(g_preview_keys[i])) continue;
        if (fabsf(g_preview_keys[i] - g_motor_base_keys[i]) > 1e-6f) n++;
    }
    return n;
}

static int photo_preview_sync_from_motor(void) {
    if (!g_motor_ready || !g_motor.key_values || !g_motor.key_names ||
        g_motor.n_keys == 0 || g_motor.n_keys > PHOTO_MAX_PREVIEW_KEYS) {
        g_preview_ready = 0;
        g_preview_dirty = 0;
        return 0;
    }
    for (uint32_t i = 0; i < g_motor.n_keys; ++i) {
        float v = g_motor.key_values[i];
        if (strcmp(photo_preview_key_name(i), "Basis") == 0) v = 0.0f;
        if (!isfinite(v)) {
            g_preview_ready = 0;
            g_preview_dirty = 0;
            return 0;
        }
        g_preview_keys[i] = v;
        g_preview_undo[i] = v;
    }
    g_preview_ready = 1;
    g_preview_dirty = 0;
    g_preview_page = 0;
    g_preview_msg[0] = '\0';
    g_preview_msg_kind = 0;
    photo_blender_sync_publish(g_preview_keys);
    return 1;
}

static void photo_preview_restore_undo(void) {
    if (!g_preview_ready || !g_motor.key_values || g_motor.n_keys == 0) return;
    uint32_t n = g_motor.n_keys < PHOTO_MAX_PREVIEW_KEYS ? g_motor.n_keys : PHOTO_MAX_PREVIEW_KEYS;
    memcpy(g_preview_keys, g_preview_undo, (size_t)n * sizeof(float));
    g_preview_dirty = 0;
    photo_blender_sync_publish(g_preview_keys);
    snprintf(g_preview_msg, sizeof(g_preview_msg), "Vista previa restaurada al valor del modelo oficial");
    g_preview_msg_kind = 1;
}

static const float *photo_preview_overlay_keys(void) {
    return g_preview_ready ? g_preview_keys : NULL;
}

/* Extrae el relieve local de la foto sobre los vértices visibles y deja los
 * dos binarios que consume tools/trazo_relieve_bridge.dll:
 *   build/trazo_relieve_foto_deltas.bin  float deltas[n_kept*3]
 *   build/trazo_relieve_foto_kept.bin    uint32 n_kept + int32 índices originales
 * No modifica g_motor.key_values ni la malla; el relieve llega a Blender como
 * Shape Key trazo_relieve_foto mediante el wrapper/DLL. */
static int photo_relieve_export_bin(void) {
    if (!g_motor_ready || !g_rc_img_ready || !g_pose_rc_valid || !g_rc_img ||
        g_motor.n_kept == 0 || g_motor.n_verts == 0 || !g_motor.body_index) return 0;
    size_t nb = (size_t)g_motor.n_kept;
    float *deltas = (float *)calloc(nb * 3, sizeof(float));
    int32_t *kept_idx = (int32_t *)malloc(nb * sizeof(int32_t));
    if (!deltas || !kept_idx) { free(deltas); free(kept_idx); return 0; }
    for (size_t i = 0; i < nb; ++i) kept_idx[i] = -1;
    int ok = trazo_extraer_relieve_malla(&g_motor, &g_pose_rc,
                                         g_registro_reticula_ready ? &g_registro_reticula : NULL,
                                         photo_preview_overlay_keys(),
                                         g_rc_img, g_rc_w, g_rc_h, g_rc_w * 4,
                                         g_reticula.mask, 0.0045f, deltas);
    if (ok) {
        for (uint32_t u = 0; u < g_motor.n_verts; ++u) {
            int32_t k = g_motor.body_index[u];
            if (k >= 0 && (uint32_t)k < g_motor.n_kept) kept_idx[k] = (int32_t)u;
        }
        for (size_t i = 0; i < nb; ++i) if (kept_idx[i] < 0) { ok = 0; break; }
    }
    if (ok) {
        char dir[1024], path[1200];
        snprintf(dir, sizeof(dir), "%s\\..\\build", plat_exe_dir());
        snprintf(path, sizeof(path), "%s\\trazo_relieve_foto_deltas.bin", dir);
        FILE *f = fopen(path, "wb");
        if (!f) ok = 0;
        else {
            if (fwrite(deltas, sizeof(float), nb * 3, f) != nb * 3) ok = 0;
            fclose(f);
        }
        if (ok) {
            snprintf(path, sizeof(path), "%s\\trazo_relieve_foto_kept.bin", dir);
            f = fopen(path, "wb");
            if (!f) ok = 0;
            else {
                uint32_t nk = (uint32_t)nb;
                if (fwrite(&nk, sizeof(uint32_t), 1, f) != 1 ||
                    fwrite(kept_idx, sizeof(int32_t), nb, f) != nb) ok = 0;
                fclose(f);
            }
        }
        if (ok) {
            long nz = 0;
            for (size_t i = 0; i < nb; ++i)
                if (fabsf(deltas[i * 3]) + fabsf(deltas[i * 3 + 1]) +
                    fabsf(deltas[i * 3 + 2]) > 1e-9f) nz++;
            snprintf(path, sizeof(path), "%s\\trazo_relieve_foto_meta.json", dir);
            f = fopen(path, "wb");
            if (f) {
                fprintf(f, "{\n  \"schema\": \"trazo.relieve_foto/1\",\n"
                           "  \"n_kept\": %zu, \"n_verts\": %u, \"n_deltas_nonzero\": %ld,\n"
                           "  \"max_depth_m\": %.6f, \"ring_px\": %.3f, \"gain\": %.3f,\n"
                           "  \"pose_rms_px\": %.6f, \"pose_quality\": %.6f, "
                           "\"reticle_mask_iou\": %.6f,\n"
                           "  \"note\": \"Relieve local por contraste de luminancia; "
                           "no sustituye textura UV, R7 ni las puertas de medicion.\"\n}\n",
                        nb, (unsigned)g_motor.n_verts, nz, 0.0045,
                        (double)TRAZO_RELIEVE_RING_PX, (double)TRAZO_RELIEVE_GAIN,
                        (double)g_pose_rc.rms_px, (double)g_pose_rc.quality,
                        (double)g_reticula.mask_iou);
                fclose(f);
            }
        }
    }
    free(deltas);
    free(kept_idx);
    return ok;
}

static void silueta_clear_proposal(void) {
    motor_ajuste_silueta_free(&g_silueta);
    g_silueta_ready = 0;
    g_silueta_photo[0] = '\0';
}

static void silueta_clear_result(void) {
    memset(&g_apply_silueta, 0, sizeof(g_apply_silueta));
    g_apply_silueta_ready = 0;
    g_apply_silueta_photo[0] = '\0';
    g_apply_silueta_seq = 0;
}

/* Devuelve la pantalla al estado base cuando cambia la foto o se piden de
 * nuevo los 15 puntos. No recarga el motor ni toca el modelo canónico. */
static void photo_reset_analysis(void) {
    /* Restaura los morfos base del modelo para no heredar los aplicados en
     * memoria de la foto anterior. */
    if (g_motor_ready && g_motor_base_keys && g_motor.key_values && g_motor.n_keys > 0)
        memcpy(g_motor.key_values, g_motor_base_keys,
               (size_t)g_motor.n_keys * sizeof(float));
    if (g_motor_ready && g_motor.vert_offsets) {
        free(g_motor.vert_offsets);
        g_motor.vert_offsets = NULL;
    }
    (void)photo_preview_sync_from_motor();
    silueta_clear_proposal();
    silueta_clear_result();
    g_silueta_seq = 0;
    g_ret_on = false;
    g_ret_photo[0] = '\0';
    g_pose_on = 0;
    g_pose_modo_3d = 0;
    g_pose_is_3d = 0;
    g_pose_ok = 0;
    g_pose_quality = 0.0f;
    g_pose_depth = 0.0f;
    g_pose_reject[0] = '\0';
    g_pose_photo[0] = '\0';
    g_pose_rc_valid = 0;
    g_rc_on = 0;
    g_rc_pairs_on = 0;
    g_rc_quality_ok = 0;
    g_rc_quality_reason[0] = '\0';
    g_rc_photo[0] = '\0';
    g_medida_on = 0;
    g_medida_photo[0] = '\0';
    g_inf_ready = 0;
    g_inf_photo[0] = '\0';
    g_inf_seq = 0;
    g_apply_inf_seq = 0;
    g_apply_ready = 0;
    g_apply_photo[0] = '\0';
    g_t3_saved_seq = 0;
    g_t3_saved_photo[0] = '\0';
    g_refina_ready = 0;
    g_refina_photo[0] = '\0';
    free(g_rc_img);
    g_rc_img = NULL;
    g_rc_img_ready = 0;
    g_rc_w = g_rc_h = 0;
    if (g_medida_ready) {
        motor_medida_triangulos_free(&g_medida);
        g_medida_ready = 0;
    }
    if (g_rc_ready) {
        motor_reticula_free(&g_reticula);
        g_rc_ready = 0;
    }
    if (g_pose_ready) {
        motor_t3_pose_free(&g_pose);
        g_pose_ready = 0;
    }
}

/* Única entrada para abrir una foto del usuario. */
static int photo_choose(App *a) {
    char path[512];
    if (!plat_pick_image(path, sizeof(path))) return 0;
    if (!photo_load(&a->ref, path)) {
        app_toast(a, "No se pudo leer la imagen");
        return 0;
    }
    int auto_ok = (a->ref.frame == PHOTO_FRAME_FULL) ? photo_auto_joints(&a->ref) : 0;
    if (auto_ok) photo_analyze(&a->ref);
    photo_reset_analysis();
    a->scroll = 0;
    app_toast(a, auto_ok
                     ? "Foto cargada; 15 puntos colocados automáticamente; revísalos y sigue los pasos"
                     : "Foto cargada; ajusta los puntos y sigue los pasos");
    return 1;
}

static int photo_choose_demo(App *a) {
    if (!photo_load_demo(&a->ref)) {
        app_toast(a, "No se pudo abrir la foto de ejemplo");
        return 0;
    }
    photo_reset_analysis();
    a->scroll = 0;
    app_toast(a, "Foto de ejemplo cargada; no es tu foto");
    return 1;
}

static const char *photo_name(const char *path) {
    const char *name = path;
    for (const char *s = path; s && *s; ++s)
        if (*s == '\\' || *s == '/') name = s + 1;
    return name;
}

/* Carga una vez el registro v3. Cada build recibe su puntero explícitamente. */
static int photo_registro_reticula_ensure(void) {
    if (g_registro_reticula_ready) return 1;
    if (!g_motor_ready) return 0;
    memset(&g_registro_reticula, 0, sizeof(g_registro_reticula));
    char regpath[1024];
    snprintf(regpath, sizeof(regpath),
             "%s\\..\\assets\\models\\motor\\reticula_modelo_registro.bin", plat_exe_dir());
    float geom_err = -1.0f;
    if (!motor_registro_reticula_load(&g_registro_reticula, regpath) ||
        !motor_registro_reticula_verificar_modelo(&g_registro_reticula, &g_motor, &geom_err)) {
        motor_registro_reticula_free(&g_registro_reticula);
        return 0;
    }
    g_registro_reticula_ready = 1;
    return 1;
}

static int motor_pose_load(void) {
    if (g_motor_ready) return 1;
    char path[1024];
    snprintf(path, sizeof(path), "%s\\..\\assets\\models\\motor\\t3_modelo_motor_v1.bin", plat_exe_dir());
    if (!motor_t3_load(&g_motor, path)) return 0;
    if (g_motor.key_values && g_motor.n_keys > 0) {
        g_motor_base_keys = (float *)malloc((size_t)g_motor.n_keys * sizeof(float));
        if (g_motor_base_keys)
            memcpy(g_motor_base_keys, g_motor.key_values,
                   (size_t)g_motor.n_keys * sizeof(float));
    }
    g_motor_ready = 1;
    (void)photo_registro_reticula_ensure();
    (void)photo_preview_sync_from_motor();
    return 1;
}

/* Recalcula el overlay de la pose ya cargada en g_pose sin volver a ajustarla.
 * keys_override != NULL evalúa la geometría con esas claves (vista previa)
 * sin modificar g_motor.key_values; NULL usa el modelo oficial. */
static int motor_pose_update_overlay(App *a, const float *keys_override) {
    PhotoRef *p = &a->ref;
    if (!g_pose_ready || !p->img.rgba || !g_motor.body_index) return 0;
    float w = (float)p->img.w, h = (float)p->img.h;
    float inv_w = 1.0f / w, inv_h = 1.0f / h;
    int nv = (int)g_motor.n_kept;
    if (nv > POSE_MAX_V) nv = POSE_MAX_V;
    if (!motor_t3_eval_kept_pose(&g_motor, &g_pose, keys_override, g_body_buf)) return 0;
    for (int i = 0; i < nv; ++i) {
        float px, py;
        motor_t3_pose_project(&g_pose, g_body_buf[i * 3], g_body_buf[i * 3 + 1],
                              g_body_buf[i * 3 + 2], &px, &py);
        g_pose_v[i][0] = px * inv_w;
        g_pose_v[i][1] = py * inv_h;
    }
    g_pose_vn = nv;
    g_pose_tn = 0;
    const int32_t *bidx = g_motor.body_index;
    const int32_t *tris = g_motor.tris;
    for (uint32_t ti = 0; ti < g_motor.n_tris && g_pose_tn < POSE_MAX_T; ++ti) {
        int32_t a0 = bidx[tris[ti * 3 + 0]];
        int32_t a1 = bidx[tris[ti * 3 + 1]];
        int32_t a2 = bidx[tris[ti * 3 + 2]];
        if ((uint32_t)a0 >= (uint32_t)nv || (uint32_t)a1 >= (uint32_t)nv ||
            (uint32_t)a2 >= (uint32_t)nv) continue;
        float x0 = g_pose_v[a0][0], y0 = g_pose_v[a0][1];
        float x1 = g_pose_v[a1][0], y1 = g_pose_v[a1][1];
        float x2 = g_pose_v[a2][0], y2 = g_pose_v[a2][1];
        float cross2d = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0);
        if (cross2d >= 0.0f) continue;
        g_pose_t[g_pose_tn][0] = a0;
        g_pose_t[g_pose_tn][1] = a1;
        g_pose_t[g_pose_tn][2] = a2;
        ++g_pose_tn;
    }
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px, py;
        motor_t3_pose_project(&g_pose, g_pose.joints[j][0], g_pose.joints[j][1],
                              g_pose.joints[j][2], &px, &py);
        g_pose_j[j][0] = px * inv_w;
        g_pose_j[j][1] = py * inv_h;
    }
    g_pose_rms = g_pose.rms_px;
    g_pose_max = g_pose.max_px;
    g_pose_is_3d = g_pose.cam_3d;
    g_pose_ok = g_pose.ok;
    g_pose_quality = g_pose.quality;
    g_pose_depth = g_pose.depth_ambiguity;
    snprintf(g_pose_reject, sizeof(g_pose_reject), "%s", g_pose.reject_reason);
    snprintf(g_pose_photo, sizeof(g_pose_photo), "%s", p->path);
    g_pose_on = 1;
    return 1;
}

static int motor_pose_app(App *a) {
    PhotoRef *p = &a->ref;
    if (!p->img.rgba || !p->path[0]) { app_toast(a, "Elige una foto primero"); return 0; }
    if (!motor_pose_load()) { app_toast(a, "No se pudo cargar el modelo T3 para C"); return 0; }
    g_pose_on = 0;
    g_pose_ok = 0;
    g_pose_quality = 0.0f;
    g_pose_depth = 0.0f;
    g_pose_reject[0] = '\0';
    if (g_pose_ready) { motor_t3_pose_free(&g_pose); g_pose_ready = 0; }
    g_pose_rc_valid = 0;
    g_inf_ready = 0;
    free(g_rc_img); g_rc_img = NULL; g_rc_img_ready = 0; g_rc_w = g_rc_h = 0;
    g_apply_ready = 0;
    silueta_clear_proposal();
    silueta_clear_result();
    g_refina_ready = 0;
    if (g_medida_ready) {
        motor_medida_triangulos_free(&g_medida);
        g_medida_ready = 0; g_medida_on = 0;
    }
    if (g_rc_ready) {
        motor_reticula_free(&g_reticula);
        g_rc_ready = 0; g_rc_on = 0;
    }
    if (!motor_t3_pose_init(&g_motor, &g_pose)) { app_toast(a, "No se pudo iniciar la pose en C"); return 0; }
    g_pose_ready = 1;

    float w = (float)p->img.w;
    float h = (float)p->img.h;

    float obs[MOTOR_T3_NJOINTS * 2];
    for (int i = 0; i < MOTOR_T3_NJOINTS; ++i) {
        obs[i * 2 + 0] = p->joint[i][0] * w;
        obs[i * 2 + 1] = p->joint[i][1] * h;
    }
    int fit_ok = g_pose_modo_3d
        ? motor_t3_pose_fit_3d(&g_motor, &g_pose, obs)
        : motor_t3_pose_fit(&g_motor, &g_pose, obs);
    if (!fit_ok) { app_toast(a, "No se pudo ajustar pose y cámara"); return 0; }
    photo_write_pose_diag(a);

    if (!motor_pose_update_overlay(a, photo_preview_overlay_keys())) {
        app_toast(a, "No se pudo evaluar el cuerpo en C");
        return 0;
    }
    if (g_pose_ok)
        app_toast(a, "T3 alineado en C con pose y cámara");
    else {
        char msg[256];
        snprintf(msg, sizeof(msg), "Pose C rechazada: %s",
                 g_pose_reject[0] ? g_pose_reject : "calidad insuficiente");
        app_toast(a, msg);
    }
    return 1;
}

/* Refina la pose ya ajustada usando las correspondencias de la retícula. La
 * pose solo se sustituye si el módulo C la acepta; nunca se guarda el blend. */
static int motor_refina_app(App *a) {
    PhotoRef *p = &a->ref;
    if (!p->img.rgba || !p->path[0]) { app_toast(a, "Elige una foto primero"); return 0; }
    if (!motor_pose_load()) { app_toast(a, "No se pudo cargar el modelo T3 para C"); return 0; }
    if (!g_pose_ready || !path_equals(g_pose_photo, p->path)) {
        if (!motor_pose_app(a)) return 0;
    }
    if (!g_pose_ready) { app_toast(a, "No hay pose C para refinar"); return 0; }
    int w = p->img.w, h = p->img.h;
    float joints[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        joints[j][0] = p->joint[j][0] * (float)w;
        joints[j][1] = p->joint[j][1] * (float)h;
    }
    MotorRefinaPoseResultado rr;
    memset(&rr, 0, sizeof(rr));
    if (!motor_refina_pose_reticula(&g_motor, &g_pose, p->img.rgba, w, h, joints,
                                    6, &rr, g_registro_reticula_ready ? &g_registro_reticula : NULL)) {
        app_toast(a, "No se pudo ejecutar el refinador de pose C");
        return 0;
    }
    g_refina = rr;
    g_refina_ready = 1;
    snprintf(g_refina_photo, sizeof(g_refina_photo), "%s", p->path);
    if (rr.kept) {
        g_pose_modo_3d = 1;
        g_pose_rc_valid = 0;
        g_inf_ready = 0;
        g_apply_ready = 0;
        silueta_clear_proposal();
        silueta_clear_result();
        g_refina_ready = 0;
        g_refina_photo[0] = '\0';
        g_rc_quality_ok = 0;
        g_rc_quality_reason[0] = '\0';
        free(g_rc_img); g_rc_img = NULL; g_rc_img_ready = 0; g_rc_w = g_rc_h = 0;
        if (g_medida_ready) {
            motor_medida_triangulos_free(&g_medida);
            g_medida_ready = 0; g_medida_on = 0;
        }
        if (g_rc_ready) {
            motor_reticula_free(&g_reticula);
            g_rc_ready = 0; g_rc_on = 0;
        }
        if (!motor_pose_update_overlay(a, photo_preview_overlay_keys())) {
            app_toast(a, "Pose refinada, pero no se pudo redibujar en C");
            return 0;
        }
        char msg[300];
        snprintf(msg, sizeof(msg),
                 "Pose refinada y validada en memoria: IoU %.3f→%.3f, cobertura %.1f→%.1f %%.",
                 (double)rr.iou_before, (double)rr.iou_after,
                 100.0 * (double)rr.coverage_before, 100.0 * (double)rr.coverage_after);
        app_toast(a, msg);
    } else {
        char msg[360];
        snprintf(msg, sizeof(msg),
                 "Pose no refinada: %s. Mejor IoU candidato %.3f; se conserva la anterior.",
                 rr.reason, (double)rr.iou_best);
        app_toast(a, msg);
    }
    return 1;
}

static void draw_pose_t3(App *a, float ox, float oy, float dw, float dh) {
    Ui *u = &a->ui;
    float tri[8];
    /* g_pose.ok es el veredicto de la pose que se dibuja. g_pose_rc.ok no
     * sirve aquí: g_pose_rc es la copia escalada para la retícula y puede
     * quedar obsoleta tras la ruta 2D. */
    uint32_t line_col = !g_pose.ok ? C_BAD :
                        ((g_preview_ready && g_preview_dirty) ? C_ACCENT : 0xFF3CC850u);
    for (int i = 0; i < g_pose_tn; ++i) {
        int p0 = g_pose_t[i][0], p1 = g_pose_t[i][1], p2 = g_pose_t[i][2];
        tri[0] = tri[6] = ox + g_pose_v[p0][0] * dw;
        tri[1] = tri[7] = oy + g_pose_v[p0][1] * dh;
        tri[2] = ox + g_pose_v[p1][0] * dw;
        tri[3] = oy + g_pose_v[p1][1] * dh;
        tri[4] = ox + g_pose_v[p2][0] * dw;
        tri[5] = oy + g_pose_v[p2][1] * dh;
        ui_polyline(u, tri, 4, 1.0f, line_col);
    }
    for (int i = 0; i < g_pose_vn; ++i)
        ui_circle(u, ox + g_pose_v[i][0] * dw, oy + g_pose_v[i][1] * dh, 1.0f, line_col);
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float x = ox + g_pose_j[j][0] * dw, y = oy + g_pose_j[j][1] * dh;
        ui_circle(u, x, y, 2.6f, 0xFFFFFFE0u);
        ui_circle(u, x, y, 1.1f, 0xFF3CC8FFu);
    }
}

/* --- Retícula observada y correspondencias (C) --------------------------- */

/* Puerta diferenciada de estimación para FOTO REAL. El estándar estricto del
 * motor y de los autotests sintéticos sigue siendo 0.91; una foto real puede
 * estimarse desde 0.72 si la pose es válida (pose.ok) y la cobertura observada
 * alcanza el mínimo de 0.75. No se relaja ningún umbral del núcleo. */
#define PHOTO_REAL_MIN_IOU 0.72f

static int photo_reticle_estimable(const MotorReticula *r, int pose_ok,
                                   char *reason, int reason_sz) {
    if (motor_reticula_quality_ok(r, reason, reason_sz)) return 1;
    if (pose_ok && r &&
        r->mask_iou >= PHOTO_REAL_MIN_IOU &&
        r->obs_covered_ratio >= MOTOR_RETICULA_MIN_COVERAGE &&
        reason && reason_sz > 0 &&
        strncmp(reason, "iou_silueta_bajo", 16) == 0) {
        snprintf(reason, (size_t)reason_sz,
                 "apta_foto_real (IoU %.3f >= %.2f)",
                 (double)r->mask_iou, (double)PHOTO_REAL_MIN_IOU);
        return 1;
    }
    return 0;
}

static int motor_reticula_app(App *a) {
    PhotoRef *p = &a->ref;
    if (!p->img.rgba || !p->path[0]) { app_toast(a, "Elige una foto primero"); return 0; }
    if (!g_pose_ready || !path_equals(g_pose_photo, p->path)) {
        if (!motor_pose_app(a)) return 0;
    }
    if (!g_pose_ok) {
        char msg[256];
        snprintf(msg, sizeof(msg), "Pose C rechazada: %s",
                 g_pose_reject[0] ? g_pose_reject : "calidad insuficiente");
        app_toast(a, msg);
        return 0;
    }
    g_rc_pairs_on = 0;
    int ow = p->img.w, oh = p->img.h;
    float sc = 1.0f;
    int mdim = ow > oh ? ow : oh;
    if (mdim > 900) sc = 900.0f / (float)mdim;
    int W = (int)(ow * sc + 0.5f), H = (int)(oh * sc + 0.5f);
    if (W < 32 || H < 32) { app_toast(a, "Foto demasiado pequeña para la retícula"); return 0; }
    uint8_t *work = (uint8_t *)malloc((size_t)W * H * 4);
    if (!work) return 0;
    for (int y = 0; y < H; ++y) {
        int sy = (int)((size_t)y * (size_t)oh / (size_t)H);
        if (sy >= oh) sy = oh - 1;
        for (int x = 0; x < W; ++x) {
            int sx = (int)((size_t)x * (size_t)ow / (size_t)W);
            if (sx >= ow) sx = ow - 1;
            const uint8_t *s = p->img.rgba + ((size_t)sy * ow + sx) * 4;
            uint8_t *d = work + ((size_t)y * W + x) * 4;
            d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; d[3] = s[3];
        }
    }
    float jw[MOTOR_T3_NJOINTS][2];
    for (int i = 0; i < MOTOR_T3_NJOINTS; ++i) {
        jw[i][0] = p->joint[i][0] * (float)W;
        jw[i][1] = p->joint[i][1] * (float)H;
    }
    MotorT3Pose pwork = g_pose;
    double sxp = (double)W / (double)ow;
    pwork.cam_c[0] *= sxp; pwork.cam_c[1] *= sxp;
    pwork.cam_t[0] *= sxp; pwork.cam_t[1] *= sxp;
    if (pwork.cam_3d) {
        pwork.cam_scale *= sxp;
        pwork.cam_tx *= sxp;
        pwork.cam_ty *= sxp;
    }
    if (g_medida_ready) {
        motor_medida_triangulos_free(&g_medida);
        g_medida_ready = 0; g_medida_on = 0;
    }
    if (g_rc_ready) { motor_reticula_free(&g_reticula); g_rc_ready = 0; }
    g_rc_quality_ok = 0;
    g_rc_quality_reason[0] = '\0';
    g_pose_rc_valid = 0;
    g_inf_ready = 0;
    silueta_clear_proposal();
    silueta_clear_result();
    free(g_rc_img); g_rc_img = NULL; g_rc_img_ready = 0; g_rc_w = g_rc_h = 0;
    g_apply_ready = 0;
    int ok = motor_reticula_build(&g_reticula, work, W, H, jw, &g_motor, &pwork,
                                  g_registro_reticula_ready ? &g_registro_reticula : NULL);
    if (!ok) {
        free(work);
        app_toast(a, "No se pudo construir la retícula observada en C");
        return 0;
    }
    g_rc_img = work;
    g_rc_w = W; g_rc_h = H;
    memcpy(g_rc_joints, jw, sizeof(jw));
    g_rc_img_ready = 1;
    g_rc_ready = 1;
    g_rc_quality_ok = photo_reticle_estimable(&g_reticula, g_pose_ok,
                                              g_rc_quality_reason,
                                              (int)sizeof(g_rc_quality_reason));
    g_pose_rc = pwork;
    g_pose_rc_valid = 1;
    (void)photo_relieve_export_bin();
    char dir[1024];
    snprintf(dir, sizeof(dir), "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\reticula_c_R1", plat_exe_dir());
    (void)motor_reticula_write(&g_reticula, dir);
    snprintf(g_rc_photo, sizeof(g_rc_photo), "%s", p->path);
    g_rc_on = 1;
    if (g_rc_quality_ok)
        app_toast(a, "Retícula observada y correspondencias en C");
    else {
        char msg[256];
        snprintf(msg, sizeof(msg), "Retícula C no apta para inferir: %s",
                 g_rc_quality_reason);
        app_toast(a, msg);
    }
    return 1;
}

static void draw_reticula_c(App *a, float ox, float oy, float dw, float dh) {
    Ui *u = &a->ui;
    if (!g_rc_ready || g_reticula.w <= 0 || g_reticula.h <= 0) return;
    float iw = 1.0f / (float)g_reticula.w, ih = 1.0f / (float)g_reticula.h;
    float tri[8];
    for (int t = 0; t < g_reticula.n_obs_tris; ++t) {
        int p0 = g_reticula.obs_tris[t * 3 + 0], p1 = g_reticula.obs_tris[t * 3 + 1], p2 = g_reticula.obs_tris[t * 3 + 2];
        tri[0] = tri[6] = ox + g_reticula.obs_vx[p0] * iw * dw;
        tri[1] = tri[7] = oy + g_reticula.obs_vy[p0] * ih * dh;
        tri[2] = ox + g_reticula.obs_vx[p1] * iw * dw;
        tri[3] = oy + g_reticula.obs_vy[p1] * ih * dh;
        tri[4] = ox + g_reticula.obs_vx[p2] * iw * dw;
        tri[5] = oy + g_reticula.obs_vy[p2] * ih * dh;
        ui_polyline(u, tri, 4, 1.0f, 0x00C8FF70u);
    }
    for (int i = 0; i < g_reticula.n_obs_verts; ++i)
        ui_circle(u, ox + g_reticula.obs_vx[i] * iw * dw, oy + g_reticula.obs_vy[i] * ih * dh, 1.7f, 0x00C8FFD0u);
    if (g_rc_pairs_on) {
        for (int i = 0; i < g_reticula.n_pairs; ++i) {
            const MotorPair *q = &g_reticula.pairs[i];
            if (q->type != 2) continue;
            line2(u, ox + q->ox * iw * dw, oy + q->oy * ih * dh,
                  ox + q->tx * iw * dw, oy + q->ty * ih * dh, 0xFFD200F0u, 1.2f);
        }
    }
}

/* --- Medida por triángulo en C -------------------------------------------
 * Solo mide y pinta. PENDIENTE: conectar la salida con la inferencia de
 * desplazamientos 3D y la dosis; aquí no se modifica el modelo. */
static int motor_medida_app(App *a) {
    PhotoRef *p = &a->ref;
    if (!p->img.rgba || !p->path[0]) { app_toast(a, "Elige una foto primero"); return 0; }
    if (!g_pose_ready || !path_equals(g_pose_photo, p->path)) {
        if (!motor_pose_app(a)) return 0;
    }
    /* Reutiliza la retícula de esta misma foto si ya existe: así medir después
     * de crear la retícula (o pulsar el botón único) no la reconstruye ni
     * borra la medida ya calculada. */
    if (!(g_rc_ready && g_pose_rc_valid && path_equals(g_rc_photo, p->path))) {
        if (!motor_reticula_app(a)) return 0;
    }
    if (!g_rc_ready || !g_pose_rc_valid) {
        app_toast(a, "No hay pose/retícula C válida para medir triángulos");
        return 0;
    }
    if (g_medida_ready) {
        motor_medida_triangulos_free(&g_medida);
        g_medida_ready = 0;
    }
    if (!motor_medida_triangulos_build(&g_medida, &g_reticula, &g_motor, &g_pose_rc)) {
        app_toast(a, "No se pudo medir por triángulo en C");
        return 0;
    }
    g_medida_ready = 1;
    g_medida_on = 1;
    snprintf(g_medida_photo, sizeof(g_medida_photo), "%s", p->path);
    char dir[1024];
    snprintf(dir, sizeof(dir),
             "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\medida_triangulos_c_R1",
             plat_exe_dir());
    (void)motor_medida_triangulos_write(&g_medida, dir);
    app_toast(a, "Medida por triángulo en C");
    return 1;
}

/* CP4 acotado: propone dosis de muslo/pantorrilla; no aplica al modelo. */
static int motor_inferencia_app(App *a) {
    PhotoRef *p = &a->ref;
    if (!p->img.rgba || !p->path[0]) { app_toast(a, "Elige una foto primero"); return 0; }
    if (!g_pose_ready || !path_equals(g_pose_photo, p->path)) {
        if (!motor_pose_app(a)) return 0;
    }
    /* Misma regla que la medida: la propuesta usa la retícula ya construida
     * para esta foto, sin reconstruirla ni perder la medición previa. */
    if (!(g_rc_ready && g_pose_rc_valid && path_equals(g_rc_photo, p->path))) {
        if (!motor_reticula_app(a)) return 0;
    }
    if (!g_rc_ready || !g_pose_rc_valid) {
        app_toast(a, "No hay pose/retícula C válida para inferir morfos");
        return 0;
    }
    /* Usa el registro v3 persistente cargado con el modelo. */
    if (!photo_registro_reticula_ensure()) {
        app_toast(a, "El registro de retícula no coincide con el modelo actual");
        return 0;
    }
    int reg_overrides = motor_registro_reticula_aplicar_secciones(
        &g_reticula, &g_registro_reticula);
    if (reg_overrides <= 0) {
        app_toast(a, "El registro de retícula no coincide con el modelo actual");
        return 0;
    }
    memset(&g_inf, 0, sizeof(g_inf));
    g_apply_ready = 0;
    silueta_clear_proposal();
    /* Silueta lejos del maniquí base (< 0.70): complexión multi-parte (5 %).
     * Entre 0.70 y 0.91 (p. ej. tras aplicar la primera pasada y correr el
     * refiner posterior): segunda pasada FINA de complexión (lambda 0.015,
     * mejora mínima 2 %, max_err 45 px); si la fina ya converge, se prueba el
     * ajuste CP4 de piernas. A partir de 0.91: default. En todos los casos solo
     * se genera propuesta en g_inf; no se toca g_motor.key_values. */
    int inf_ok = 0;
    if (g_reticula.mask_iou >= MOTOR_RETICULA_MIN_IOU) {
        inf_ok = motor_inferencia_morfos_default(&g_inf, &g_motor, &g_pose_rc, &g_reticula);
    } else if (g_reticula.mask_iou >= 0.70f) {
        inf_ok = motor_inferencia_morfos_complexion_fine(&g_inf, &g_motor, &g_pose_rc, &g_reticula);
        if (inf_ok && g_inf.status != 1) {
            MotorInferenciaMorfos inf_leg;
            if (motor_inferencia_morfos_default(&inf_leg, &g_motor, &g_pose_rc, &g_reticula) &&
                inf_leg.status == 1) {
                g_inf = inf_leg;
            }
        }
    } else {
        inf_ok = motor_inferencia_morfos_complexion(&g_inf, &g_motor, &g_pose_rc, &g_reticula);
    }
    if (!inf_ok) {
        app_toast(a, "No se pudo inferir la propuesta de morfos en C");
        return 0;
    }
    {
        MotorRegistroMedidas med;
        if (motor_registro_reticula_medidas(&g_registro_reticula, &med)) {
            char rdir[1024], rpath[1200];
            snprintf(rdir, sizeof(rdir),
                     "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\reticula_modelo_R1",
                     plat_exe_dir());
            snprintf(rpath, sizeof(rpath), "%s\\RETICULA_MODELO_MEDIDAS.json", rdir);
            (void)motor_registro_reticula_write_json(&g_registro_reticula, &med, rpath, reg_overrides);
        }
    }
    g_inf_ready = 1;
    g_inf_seq++;
    snprintf(g_inf_photo, sizeof(g_inf_photo), "%s", p->path);
    char dir[1024];
    snprintf(dir, sizeof(dir),
             "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\inferencia_morfos_c_R1",
             plat_exe_dir());
    (void)motor_inferencia_morfos_write(&g_inf, dir);
    /* La deformación Laplaciana es el último recurso: solo cuando la pasada
     * paramétrica (complexión/fina) ya no tiene propuesta que aplicar y el
     * IoU sigue en la ventana fina. No toca claves ni el .bin. */
    if (g_inf.status != 1 &&
        g_reticula.mask_iou >= MAS_MIN_IOU_ENTRY &&
        g_reticula.mask_iou < MOTOR_RETICULA_MIN_IOU &&
        g_pose_rc.ok) {
        if (motor_ajuste_silueta_build(&g_silueta, &g_motor, &g_pose_rc,
                                       &g_reticula, 0) &&
            g_silueta.status == 1) {
            g_silueta_ready = 1;
            g_silueta_seq++;
            snprintf(g_silueta_photo, sizeof(g_silueta_photo), "%s", p->path);
        }
    }
    if (g_inf.status == 1)
        app_toast(a, g_inf.min_entry_iou >= 0.70f
                         ? "Propuesta fina de complexión lista; no aplicada al T3"
                         : (g_inf.min_entry_iou > 0.0f
                                ? "Propuesta de complexión lista; no aplicada al T3"
                                : "Propuesta de morfos C lista; no aplicada al T3"));
    else if (g_silueta_ready)
        app_toast(a, "Ajuste de silueta listo; no aplicado al T3");
    else
        app_toast(a, "Inferencia C se abstiene; ver el motivo en el panel");
    return 1;
}

/* Aplica la propuesta en g_motor (memoria) y valida reconstruyendo la retícula;
 * rollback automático si no mejora. No guarda el blend ni el estado. */
static int motor_inferencia_apply_app(App *a) {
    if (g_preview_ready && g_preview_dirty) {
        app_toast(a, "Hay una vista previa de sliders sin promover; deshazla o promuévela antes de aplicar la propuesta de foto");
        return 0;
    }
    if (!g_inf_ready || g_inf.status != 1 || !g_rc_img_ready) {
        app_toast(a, "No hay propuesta aplicable o falta la imagen de trabajo");
        return 0;
    }
    MotorInferenciaApplyResult res;
    memset(&res, 0, sizeof(res));
    /* La pasada fina (min_entry_iou >= 0.70) valida desde 1.2 %: una ganancia
     * real de ~2 % tras el refiner posterior debe poder aceptarse. Las demás
     * pasadas conservan el 2.0 % de siempre. */
    float min_net = (g_inf.min_entry_iou >= 0.70f) ? 1.2f : 2.0f;
    int ok = motor_inferencia_morfos_apply_validate(
        &res, &g_motor, &g_pose_rc, &g_inf, &g_reticula,
        g_rc_img, g_rc_w, g_rc_h, g_rc_joints, min_net,
        g_registro_reticula_ready ? &g_registro_reticula : NULL);
    if (!ok) { app_toast(a, "Falló la aplicación/validación de la propuesta"); return 0; }
    if (res.applied) {
        uint32_t applied_seq = g_inf_seq;
        /* Reconstruir con la malla ya deformada, re-medir y volver a proponer:
         * tras acercar la complexión puede quedar una segunda propuesta. Si el
         * IoU sigue bajo el estándar 0.91, reintentar el refiner de pose con la
         * malla ya deformada antes de medir y reproponer. */
        if (motor_reticula_app(a)) {
            if (g_reticula.mask_iou < MOTOR_RETICULA_MIN_IOU) {
                if (motor_refina_app(a) && g_refina.kept) {
                    (void)motor_reticula_app(a);
                }
            }
            (void)motor_medida_app(a);
            (void)motor_inferencia_app(a);
        }
        g_apply = res;
        g_apply_ready = 1;
        g_apply_inf_seq = applied_seq;
        snprintf(g_apply_photo, sizeof(g_apply_photo), "%s", a->ref.path);
        app_toast(a, "Aplicado y validado en memoria; pulsa Guardar en T3 para persistir");
    } else {
        g_apply = res;
        g_apply_ready = 1;
        g_apply_inf_seq = g_inf_seq;
        snprintf(g_apply_photo, sizeof(g_apply_photo), "%s", a->ref.path);
        if (res.rolled_back)
            app_toast(a, "Rollback: la propuesta no mejora el contorno; valores restaurados");
        else
            app_toast(a, "Propuesta no aplicada");
    }
    (void)photo_preview_sync_from_motor();
    return 1;
}

static void photo_json_escape(const char *in, char *out, size_t cap) {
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

static int photo_mask_at(const uint8_t *mask, int w, int h, float x, float y) {
    if (!mask || w <= 0 || h <= 0) return 0;
    int ix = (int)floorf(x), iy = (int)floorf(y);
    if (ix < 0 || ix >= w || iy < 0 || iy >= h) return 0;
    return mask[(size_t)iy * (size_t)w + (size_t)ix] ? 1 : 0;
}

static float photo_mask_distance(const uint8_t *mask, int w, int h,
                                 float x, float y, int max_radius) {
    if (photo_mask_at(mask, w, h, x, y)) return 0.0f;
    float best = (float)max_radius + 1.0f;
    int cx = (int)floorf(x), cy = (int)floorf(y);
    for (int dy = -max_radius; dy <= max_radius; ++dy) {
        for (int dx = -max_radius; dx <= max_radius; ++dx) {
            int ix = cx + dx, iy = cy + dy;
            if (ix < 0 || ix >= w || iy < 0 || iy >= h) continue;
            if (!mask[(size_t)iy * (size_t)w + (size_t)ix]) continue;
            float d = hypotf((float)(ix + 0.5f) - x, (float)(iy + 0.5f) - y);
            if (d < best) best = d;
        }
    }
    return best;
}

/* Comprueba si las 15 articulaciones caen dentro de la máscara observada real
 * y de la silueta T3. No usa la triangulación observada (puede dejar huecos). */
static void photo_write_articulaciones_mascara(const char *dir) {
    if (!dir || !g_rc_ready || !g_pose_rc_valid || !g_motor_ready ||
        !g_reticula.mask) return;
    int w = g_reticula.w, h = g_reticula.h;
    uint8_t *t3sil = (uint8_t *)calloc((size_t)w * (size_t)h, 1);
    int t3ok = t3sil && motor_t3_render_silhouette(&g_motor, &g_pose_rc, w, h,
                                                   t3sil, NULL);
    char path[1400];
    snprintf(path, sizeof(path), "%s\\ARTICULACIONES_MASCARA.json", dir);
    FILE *f = fopen(path, "wb");
    if (!f) { free(t3sil); return; }
    char esc[2048];
    photo_json_escape(g_rc_photo, esc, sizeof(esc));
    fprintf(f, "{\n  \"schema\": \"trazo.articulaciones_mascara/1\",\n");
    fprintf(f, "  \"image\": \"%s\", \"width\": %d, \"height\": %d,\n",
            esc, w, h);
    fprintf(f, "  \"t3_silhouette_available\": %d, \"arm_joint_indices\": "
               "[3, 4, 5, 6, 7, 8],\n", t3ok ? 1 : 0);
    fprintf(f, "  \"joints\": [\n");
    int arm_obs_out_obs = 0, arm_obs_out_t3 = 0;
    int arm_t3_out_obs = 0, arm_t3_out_t3 = 0;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float ox = g_rc_joints[j][0], oy = g_rc_joints[j][1];
        float tx = 0.0f, ty = 0.0f;
        motor_t3_pose_project(&g_pose_rc, g_pose_rc.joints[j][0],
                              g_pose_rc.joints[j][1], g_pose_rc.joints[j][2],
                              &tx, &ty);
        int oo = photo_mask_at(g_reticula.mask, w, h, ox, oy);
        int ot = t3ok ? photo_mask_at(t3sil, w, h, ox, oy) : -1;
        int to = photo_mask_at(g_reticula.mask, w, h, tx, ty);
        int tt = t3ok ? photo_mask_at(t3sil, w, h, tx, ty) : -1;
        if (j >= 3 && j <= 8) {
            if (!oo) arm_obs_out_obs++;
            if (ot == 0) arm_obs_out_t3++;
            if (!to) arm_t3_out_obs++;
            if (tt == 0) arm_t3_out_t3++;
        }
        float obs_mask_d = photo_mask_distance(g_reticula.mask, w, h, ox, oy, 32);
        float t3_obs_mask_d = photo_mask_distance(g_reticula.mask, w, h, tx, ty, 32);
        float obs_t3_d = t3ok ? photo_mask_distance(t3sil, w, h, ox, oy, 32) : -1.0f;
        float t3_t3_d = t3ok ? photo_mask_distance(t3sil, w, h, tx, ty, 32) : -1.0f;
        fprintf(f, "    {\"index\": %d, \"name\": \"%s\", "
                   "\"observed\": [%.3f, %.3f], \"t3\": [%.3f, %.3f], "
                   "\"error_px\": %.3f, "
                   "\"inside_observed_mask\": %d, "
                   "\"observed_point_inside_t3\": %d, "
                   "\"t3_point_inside_observed\": %d, "
                   "\"t3_point_inside_t3\": %d, "
                   "\"observed_mask_distance_px\": %.3f, "
                   "\"observed_point_t3_distance_px\": %.3f, "
                   "\"t3_point_observed_mask_distance_px\": %.3f, "
                   "\"t3_point_t3_distance_px\": %.3f}%s\n",
                j, joint_names[j], (double)ox, (double)oy, (double)tx, (double)ty,
                (double)hypotf(tx - ox, ty - oy), oo, ot, to, tt,
                (double)obs_mask_d, (double)obs_t3_d,
                (double)t3_obs_mask_d, (double)t3_t3_d,
                j + 1 < MOTOR_T3_NJOINTS ? "," : "");
    }
    fprintf(f, "  ],\n  \"arm_observed_points_outside_observed_mask\": %d,\n"
               "  \"arm_observed_points_outside_t3_silhouette\": %d,\n"
               "  \"arm_t3_points_outside_observed_mask\": %d,\n"
               "  \"arm_t3_points_outside_t3_silhouette\": %d\n}\n",
            arm_obs_out_obs, arm_obs_out_t3, arm_t3_out_obs, arm_t3_out_t3);
    fclose(f);

    snprintf(path, sizeof(path), "%s\\ARTICULACIONES_MASCARA.csv", dir);
    f = fopen(path, "wb");
    if (f) {
        fprintf(f, "index,name,observed_x,observed_y,t3_x,t3_y,error_px,"
                   "inside_observed_mask,observed_point_inside_t3,"
                   "t3_point_inside_observed,t3_point_inside_t3,"
                   "observed_mask_distance_px,observed_point_t3_distance_px,"
                   "t3_point_observed_mask_distance_px,t3_point_t3_distance_px\n");
        for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
            float ox = g_rc_joints[j][0], oy = g_rc_joints[j][1];
            float tx = 0.0f, ty = 0.0f;
            motor_t3_pose_project(&g_pose_rc, g_pose_rc.joints[j][0],
                                  g_pose_rc.joints[j][1], g_pose_rc.joints[j][2],
                                  &tx, &ty);
            int oo = photo_mask_at(g_reticula.mask, w, h, ox, oy);
            int ot = t3ok ? photo_mask_at(t3sil, w, h, ox, oy) : -1;
            int to = photo_mask_at(g_reticula.mask, w, h, tx, ty);
            int tt = t3ok ? photo_mask_at(t3sil, w, h, tx, ty) : -1;
            float obs_mask_d = photo_mask_distance(g_reticula.mask, w, h, ox, oy, 32);
            float t3_obs_mask_d = photo_mask_distance(g_reticula.mask, w, h, tx, ty, 32);
            float obs_t3_d = t3ok ? photo_mask_distance(t3sil, w, h, ox, oy, 32) : -1.0f;
            float t3_t3_d = t3ok ? photo_mask_distance(t3sil, w, h, tx, ty, 32) : -1.0f;
            fprintf(f, "%d,%s,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f\n",
                    j, joint_names[j], (double)ox, (double)oy, (double)tx, (double)ty,
                    (double)hypotf(tx - ox, ty - oy), oo, ot, to, tt,
                    (double)obs_mask_d, (double)obs_t3_d,
                    (double)t3_obs_mask_d, (double)t3_t3_d);
        }
        fclose(f);
    }
    printf("ARTICULACIONES_MASCARA_OK obs_out_obs=%d obs_out_t3=%d "
           "t3_out_obs=%d t3_out_t3=%d t3_silhouette=%d\n",
           arm_obs_out_obs, arm_obs_out_t3, arm_t3_out_obs, arm_t3_out_t3,
           t3ok ? 1 : 0);
    free(t3sil);
}

/* Diagnóstico de solo lectura: explica el mask_iou por las 17 secciones
 * anatómicas de la retícula. Se escribe automáticamente al medir una foto. */
static void photo_write_iou_regions(void) {
    if (!g_rc_ready || !g_pose_rc_valid || !g_motor_ready ||
        !g_reticula.mask || g_reticula.w <= 0 || g_reticula.h <= 0) return;
    MotorReticulaIouRegion reg[MRET_SECTIONS];
    int gb = 0, gt = 0, gi = 0, gu = 0;
    if (!motor_reticula_iou_regions(&g_reticula, &g_motor, &g_pose_rc,
                                    g_rc_joints, reg, &gb, &gt, &gi, &gu))
        return;
    char parent[1024], dir[1200], path[1400];
    snprintf(parent, sizeof(parent),
             "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\"
             "iou_regiones_R1", plat_exe_dir());
    snprintf(dir, sizeof(dir), "%s\\ultima_foto", parent);
    (void)_mkdir(parent);
    (void)_mkdir(dir);
    char esc[2048];
    photo_json_escape(g_rc_photo, esc, sizeof(esc));
    double g_iou = gu > 0 ? (double)gi / (double)gu : 0.0;
    int mismatch_sum = 0;
    for (int s = 0; s < MRET_SECTIONS; ++s)
        mismatch_sum += reg[s].observed_outside_t3_px + reg[s].t3_extra_px;
    int matches = fabs(g_iou - (double)g_reticula.mask_iou) < 1e-5;
    int ow = g_reticula.w, oh = g_reticula.h;
    int obx0 = ow, oby0 = oh, obx1 = -1, oby1 = -1;
    int tbx0 = ow, tby0 = oh, tbx1 = -1, tby1 = -1;
    for (int s = 0; s < MRET_SECTIONS; ++s) {
        MotorReticulaIouRegion *o = &reg[s];
        if (o->observed_px > 0) {
            if (o->observed_x0 < obx0) obx0 = o->observed_x0;
            if (o->observed_y0 < oby0) oby0 = o->observed_y0;
            if (o->observed_x1 > obx1) obx1 = o->observed_x1;
            if (o->observed_y1 > oby1) oby1 = o->observed_y1;
        }
        if (o->t3_px > 0) {
            if (o->t3_x0 < tbx0) tbx0 = o->t3_x0;
            if (o->t3_y0 < tby0) tby0 = o->t3_y0;
            if (o->t3_x1 > tbx1) tbx1 = o->t3_x1;
            if (o->t3_y1 > tby1) tby1 = o->t3_y1;
        }
    }
    int obs_valid = obx1 >= 0, t3_valid = tbx1 >= 0;

    snprintf(path, sizeof(path), "%s\\IOU_REGIONES.json", dir);
    FILE *f = fopen(path, "wb");
    if (!f) return;
    fprintf(f, "{\n  \"schema\": \"trazo.iou_regiones/2\",\n");
    fprintf(f, "  \"image\": \"%s\", \"width\": %d, \"height\": %d,\n",
            esc, g_reticula.w, g_reticula.h);
    fprintf(f, "  \"reticle_mask_iou\": %.6f, \"global_iou\": %.6f, "
               "\"global_iou_matches\": %d,\n",
            (double)g_reticula.mask_iou, g_iou, matches);
    fprintf(f, "  \"global\": {\"observed_px\": %d, \"t3_px\": %d, "
               "\"intersection_px\": %d, \"union_px\": %d, "
               "\"observed_outside_t3_px\": %d, \"t3_extra_px\": %d, "
               "\"mismatch_share\": %.6f},\n",
            gb, gt, gi, gu, gb - gi, gt - gi,
            gu > 0 ? (double)(mismatch_sum) / (double)gu : 0.0);
    fprintf(f, "  \"bounds\": {\"observed_bbox\": [%d, %d, %d, %d], "
               "\"t3_bbox\": [%d, %d, %d, %d], "
               "\"observed_touches_top\": %d, \"observed_touches_bottom\": %d, "
               "\"observed_touches_left\": %d, \"observed_touches_right\": %d, "
               "\"t3_touches_top\": %d, \"t3_touches_bottom\": %d, "
               "\"t3_touches_left\": %d, \"t3_touches_right\": %d, "
               "\"t3_clipped_to_image\": 1},\n",
            obs_valid ? obx0 : -1, obs_valid ? oby0 : -1,
            obs_valid ? obx1 : -1, obs_valid ? oby1 : -1,
            t3_valid ? tbx0 : -1, t3_valid ? tby0 : -1,
            t3_valid ? tbx1 : -1, t3_valid ? tby1 : -1,
            obs_valid && oby0 == 0, obs_valid && oby1 == oh - 1,
            obs_valid && obx0 == 0, obs_valid && obx1 == ow - 1,
            t3_valid && tby0 == 0, t3_valid && tby1 == oh - 1,
            t3_valid && tbx0 == 0, t3_valid && tbx1 == ow - 1);
    fprintf(f, "  \"regions\": [\n");
    for (int s = 0; s < MRET_SECTIONS; ++s) {
        MotorReticulaIouRegion *o = &reg[s];
        fprintf(f, "    {\"section\": %d, \"name\": \"%s\", \"observed_px\": %d, "
                   "\"t3_px\": %d, \"intersection_px\": %d, "
                   "\"observed_outside_t3_px\": %d, \"t3_extra_px\": %d, "
                   "\"iou\": %.6f, \"union_share\": %.6f, "
                   "\"mismatch_share\": %.6f, "
                   "\"observed_bbox\": [%d, %d, %d, %d], "
                   "\"t3_bbox\": [%d, %d, %d, %d], "
                   "\"observed_centroid\": [%.3f, %.3f], "
                   "\"t3_centroid\": [%.3f, %.3f], "
                   "\"centroid_dx\": %.3f, \"centroid_dy\": %.3f, "
                   "\"centroid_distance_px\": %.3f}%s\n",
                o->section, motor_reticula_section_name(o->section),
                o->observed_px, o->t3_px, o->intersection_px,
                o->observed_outside_t3_px, o->t3_extra_px, (double)o->iou,
                (double)o->union_share, (double)o->mismatch_share,
                o->observed_px ? o->observed_x0 : -1,
                o->observed_px ? o->observed_y0 : -1,
                o->observed_px ? o->observed_x1 : -1,
                o->observed_px ? o->observed_y1 : -1,
                o->t3_px ? o->t3_x0 : -1, o->t3_px ? o->t3_y0 : -1,
                o->t3_px ? o->t3_x1 : -1, o->t3_px ? o->t3_y1 : -1,
                (double)o->observed_cx, (double)o->observed_cy,
                (double)o->t3_cx, (double)o->t3_cy,
                (double)o->centroid_dx, (double)o->centroid_dy,
                (double)o->centroid_distance_px,
                s + 1 < MRET_SECTIONS ? "," : "");
    }
    fprintf(f, "  ],\n  \"macro\": [\n");
    const int macro_a[4] = { 0, 2, 5, 11 };
    const int macro_b[4] = { 2, 5, 11, 17 };
    const char *macro_n[4] = { "CABEZA_CUELLO", "TRONCO", "BRAZOS", "PIERNAS" };
    for (int m = 0; m < 4; ++m) {
        int mb = 0, mt = 0, mi = 0, mo = 0, me = 0;
        double obs_sx = 0.0, obs_sy = 0.0, t3_sx = 0.0, t3_sy = 0.0;
        for (int s = macro_a[m]; s < macro_b[m]; ++s) {
            mb += reg[s].observed_px; mt += reg[s].t3_px;
            mi += reg[s].intersection_px;
            mo += reg[s].observed_outside_t3_px;
            me += reg[s].t3_extra_px;
            obs_sx += (double)reg[s].observed_cx * (double)reg[s].observed_px;
            obs_sy += (double)reg[s].observed_cy * (double)reg[s].observed_px;
            t3_sx += (double)reg[s].t3_cx * (double)reg[s].t3_px;
            t3_sy += (double)reg[s].t3_cy * (double)reg[s].t3_px;
        }
        int mu = mb + mt - mi;
        double miou = mu > 0 ? (double)mi / (double)mu : 0.0;
        double ocx = mb > 0 ? obs_sx / (double)mb : 0.0;
        double ocy = mb > 0 ? obs_sy / (double)mb : 0.0;
        double tcx = mt > 0 ? t3_sx / (double)mt : 0.0;
        double tcy = mt > 0 ? t3_sy / (double)mt : 0.0;
        double cdx = (mb > 0 && mt > 0) ? tcx - ocx : 0.0;
        double cdy = (mb > 0 && mt > 0) ? tcy - ocy : 0.0;
        fprintf(f, "    {\"name\": \"%s\", \"observed_px\": %d, \"t3_px\": %d, "
                   "\"intersection_px\": %d, \"union_px\": %d, "
                   "\"observed_outside_t3_px\": %d, \"t3_extra_px\": %d, "
                   "\"iou\": %.6f, \"union_share\": %.6f, "
                   "\"mismatch_share\": %.6f, \"observed_centroid\": [%.3f, %.3f], "
                   "\"t3_centroid\": [%.3f, %.3f], \"centroid_dx\": %.3f, "
                   "\"centroid_dy\": %.3f, \"centroid_distance_px\": %.3f}%s\n",
                macro_n[m], mb, mt, mi, mu, mo, me, miou,
                gu > 0 ? (double)mu / (double)gu : 0.0,
                gu > 0 ? (double)(mo + me) / (double)gu : 0.0,
                ocx, ocy, tcx, tcy, cdx, cdy, (double)hypot(cdx, cdy),
                m < 3 ? "," : "");
    }
    fprintf(f, "  ],\n  \"ranking\": [\n");
    int order[MRET_SECTIONS];
    for (int s = 0; s < MRET_SECTIONS; ++s) order[s] = s;
    for (int a = 0; a < MRET_SECTIONS; ++a) {
        for (int b = a + 1; b < MRET_SECTIONS; ++b) {
            if (reg[order[b]].mismatch_share > reg[order[a]].mismatch_share) {
                int tmp = order[a]; order[a] = order[b]; order[b] = tmp;
            }
        }
    }
    for (int k = 0; k < MRET_SECTIONS; ++k) {
        MotorReticulaIouRegion *o = &reg[order[k]];
        fprintf(f, "    {\"rank\": %d, \"section\": %d, \"name\": \"%s\", "
                   "\"mismatch_share\": %.6f, \"mismatch_px\": %d, \"iou\": %.6f, "
                   "\"observed_outside_t3_px\": %d, \"t3_extra_px\": %d, "
                   "\"centroid_dx\": %.3f, \"centroid_dy\": %.3f, "
                   "\"centroid_distance_px\": %.3f}%s\n",
                k + 1, o->section, motor_reticula_section_name(o->section),
                (double)o->mismatch_share,
                o->observed_outside_t3_px + o->t3_extra_px, (double)o->iou,
                o->observed_outside_t3_px, o->t3_extra_px,
                (double)o->centroid_dx, (double)o->centroid_dy,
                (double)o->centroid_distance_px,
                k + 1 < MRET_SECTIONS ? "," : "");
    }
    fprintf(f, "  ]\n}\n");
    fclose(f);

    snprintf(path, sizeof(path), "%s\\IOU_REGIONES.csv", dir);
    f = fopen(path, "wb");
    if (f) {
        fprintf(f, "section,name,observed_px,t3_px,intersection_px,observed_outside_t3_px,"
                   "t3_extra_px,iou,union_share,mismatch_share,obs_cx,obs_cy,t3_cx,t3_cy,"
                   "centroid_dx,centroid_dy,centroid_distance_px,"
                   "obs_x0,obs_y0,obs_x1,obs_y1,t3_x0,t3_y0,t3_x1,t3_y1\n");
        for (int s = 0; s < MRET_SECTIONS; ++s) {
            MotorReticulaIouRegion *o = &reg[s];
            fprintf(f, "%d,%s,%d,%d,%d,%d,%d,%.6f,%.6f,%.6f,"
                       "%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,"
                       "%d,%d,%d,%d,%d,%d,%d,%d\n",
                    o->section, motor_reticula_section_name(o->section),
                    o->observed_px, o->t3_px, o->intersection_px,
                    o->observed_outside_t3_px, o->t3_extra_px, (double)o->iou,
                    (double)o->union_share, (double)o->mismatch_share,
                    (double)o->observed_cx, (double)o->observed_cy,
                    (double)o->t3_cx, (double)o->t3_cy,
                    (double)o->centroid_dx, (double)o->centroid_dy,
                    (double)o->centroid_distance_px,
                    o->observed_px ? o->observed_x0 : -1,
                    o->observed_px ? o->observed_y0 : -1,
                    o->observed_px ? o->observed_x1 : -1,
                    o->observed_px ? o->observed_y1 : -1,
                    o->t3_px ? o->t3_x0 : -1, o->t3_px ? o->t3_y0 : -1,
                    o->t3_px ? o->t3_x1 : -1, o->t3_px ? o->t3_y1 : -1);
        }
        fclose(f);
    }
    printf("IOU_REGIONES_OK image=%s global_iou=%.6f regions=%d "
           "mismatch_share=%.6f ranking1=%s:%.6f "
           "obs_bbox=[%d,%d,%d,%d] t3_bbox=[%d,%d,%d,%d] t3_clipped=1\n",
           esc, g_iou, MRET_SECTIONS, gu > 0 ? (double)mismatch_sum / (double)gu : 0.0,
           motor_reticula_section_name(reg[order[0]].section),
           (double)reg[order[0]].mismatch_share,
           obs_valid ? obx0 : -1, obs_valid ? oby0 : -1,
           obs_valid ? obx1 : -1, obs_valid ? oby1 : -1,
           t3_valid ? tbx0 : -1, t3_valid ? tby0 : -1,
           t3_valid ? tbx1 : -1, t3_valid ? tby1 : -1);
    photo_write_articulaciones_mascara(dir);
}

/* Escribe el resultado del último ajuste de pose, aceptado o rechazado, sin
 * modificar el motor, la pose, los umbrales ni el estado de la app. */
static void photo_write_pose_diag(App *a) {
    if (!a || !a->ref.img.rgba || a->ref.img.w <= 0 || a->ref.img.h <= 0) return;
    const PhotoRef *p = &a->ref;
    char dir[1024];
    snprintf(dir, sizeof(dir),
             "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\"
             "pose_diag_R1",
             plat_exe_dir());
#ifdef _WIN32
    (void)_mkdir(dir);
#else
    (void)mkdir(dir, 0755);
#endif
    char path[1400];
    snprintf(path, sizeof(path), "%s\\POSE_DIAGNOSTICO.json", dir);
    FILE *f = fopen(path, "wb");
    if (!f) {
        plat_log("pose diag: no se pudo escribir %s", path);
        return;
    }

    char photo_esc[2048];
    char reason_esc[512];
    photo_json_escape(p->path, photo_esc, sizeof(photo_esc));
    photo_json_escape(g_pose.reject_reason, reason_esc, sizeof(reason_esc));

    float W = (float)p->img.w, H = (float)p->img.h;
    float neck_x = p->joint[PH_NECK][0] * W;
    float neck_y = p->joint[PH_NECK][1] * H;
    float hip_obs_x = 0.5f * (p->joint[PH_HIP_L][0] + p->joint[PH_HIP_R][0]) * W;
    float hip_obs_y = 0.5f * (p->joint[PH_HIP_L][1] + p->joint[PH_HIP_R][1]) * H;
    float torso_observed = hypotf(neck_x - hip_obs_x, neck_y - hip_obs_y);

    float neck_px = 0.0f, neck_py = 0.0f, hip_px = 0.0f, hip_py = 0.0f;
    motor_t3_pose_project(&g_pose, g_pose.joints[PH_NECK][0],
                          g_pose.joints[PH_NECK][1], g_pose.joints[PH_NECK][2],
                          &neck_px, &neck_py);
    motor_t3_pose_project(
        &g_pose,
        0.5f * (g_pose.joints[PH_HIP_L][0] + g_pose.joints[PH_HIP_R][0]),
        0.5f * (g_pose.joints[PH_HIP_L][1] + g_pose.joints[PH_HIP_R][1]),
        0.5f * (g_pose.joints[PH_HIP_L][2] + g_pose.joints[PH_HIP_R][2]),
        &hip_px, &hip_py);
    float torso_model = hypotf(neck_px - hip_px, neck_py - hip_py);

    fprintf(f,
            "{\n"
            "  \"schema\": \"trazo.pose_diag/1\",\n"
            "  \"photo\": \"%s\",\n"
            "  \"route\": \"%s\",\n"
            "  \"image\": {\"w\": %d, \"h\": %d},\n"
            "  \"pose\": {\n"
            "    \"ok\": %d,\n"
            "    \"quality\": %.6f,\n"
            "    \"rms_px\": %.6f,\n"
            "    \"max_px\": %.6f,\n"
            "    \"depth_ambiguity\": %.6f,\n"
            "    \"cam_3d\": %d,\n"
            "    \"reject_reason\": \"%s\"\n"
            "  },\n"
            "  \"thresholds\": {\n"
            "    \"max_rms_2d_px\": %.1f,\n"
            "    \"max_rms_3d_px\": %.1f,\n"
            "    \"min_torso_px\": %.1f,\n"
            "    \"max_depth_tilt\": %.2f\n"
            "  },\n"
            "  \"torso_observed_px\": %.6f,\n"
            "  \"torso_model_px\": %.6f,\n"
            "  \"torso_over_image_h\": %.6f,\n"
            "  \"rms_over_torso\": %.6f,\n"
            "  \"joints\": [\n",
            photo_esc, g_pose.cam_3d ? "3d" : "2d", p->img.w, p->img.h,
            g_pose.ok, (double)g_pose.quality, (double)g_pose.rms_px,
            (double)g_pose.max_px, (double)g_pose.depth_ambiguity, g_pose.cam_3d,
            reason_esc, (double)MOTOR_T3_MAX_RMS_2D_PX,
            (double)MOTOR_T3_MAX_RMS_3D_PX, (double)MOTOR_T3_MIN_TORSO_PX,
            (double)MOTOR_T3_MAX_DEPTH_TILT, (double)torso_observed,
            (double)torso_model,
            H > 0.0f ? (double)(torso_observed / H) : 0.0,
            torso_observed > 0.0f
                ? (double)(g_pose.rms_px / torso_observed)
                : 0.0);

    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px = 0.0f, py = 0.0f;
        motor_t3_pose_project(&g_pose, g_pose.joints[j][0], g_pose.joints[j][1],
                              g_pose.joints[j][2], &px, &py);
        fprintf(f,
                "    {\"index\": %d, \"name\": \"%s\", "
                "\"observed_x\": %.6f, \"observed_y\": %.6f, "
                "\"projected_x\": %.6f, \"projected_y\": %.6f, "
                "\"err_px\": %.6f, \"confidence\": %.6f}%s\n",
                j, joint_names[j], (double)(p->joint[j][0] * W),
                (double)(p->joint[j][1] * H), (double)px, (double)py,
                (double)g_pose.reproj_px[j], (double)g_pose.joint_conf[j],
                j + 1 < MOTOR_T3_NJOINTS ? "," : "");
    }
    fprintf(f, "  ]\n}\n");
    if (fclose(f) != 0) plat_log("pose diag: no se pudo cerrar %s", path);
}

/* Escribe una propuesta para el flujo de archivos. values puede ser la
 * medición oficial (g_motor.key_values) o la vista previa aislada; en ningún
 * caso el escritor copia valores a g_motor. El puente Python actualiza el
 * estado con respaldo y lanza el aplicador/render sobre una copia T3. */
static int photo_t3_guardar_propuesta(App *a, const float *values,
                                      const char *source_type, int only_changed) {
    if (!values || !source_type || !g_motor_ready || !g_motor.key_values ||
        !g_motor_base_keys || !g_motor.key_names || g_motor.n_keys == 0) {
        app_toast(a, "No hay un modelo T3 cargado que guardar");
        return 0;
    }
    if (g_motor.vert_offsets) {
        app_toast(a, "El ajuste residual de silueta aún no se puede guardar como estado de morfos");
        return 0;
    }
    int selected = 0;
    for (uint32_t i = 0; i < g_motor.n_keys; ++i) {
        const char *name = (const char *)g_motor.key_names[i];
        if (!name || !name[0] || !strcmp(name, "Basis")) continue;
        float v = values[i];
        if (only_changed && fabsf(v - g_motor_base_keys[i]) <= 1e-6f) continue;
        if (!isfinite(v) || fabsf(v) > 3.0f) {
            app_toast(a, "Hay un valor de morfo fuera de rango; no se guardó la propuesta");
            return 0;
        }
        selected++;
    }
    if (selected <= 0) {
        app_toast(a, only_changed
                         ? "La vista previa no tiene cambios respecto al modelo base"
                         : "No hay cambios de morfos que guardar");
        return 0;
    }
    char rel[512];
    snprintf(rel, sizeof(rel),
             "docs\\references\\motor_proporciones\\t3_rgb_v2\\editor_tamano\\"
             "MEDICION_FOTO_T3_PROPUESTA.json");
    char path[1400];
    snprintf(path, sizeof(path), "%s\\..\\%s", plat_exe_dir(), rel);
    int test_mode = 0;
#ifdef TRAZO_TESTS
    const char *test_out = getenv("TRAZO_PROPOSAL_TEST_OUT");
    if (test_out && test_out[0]) {
        snprintf(path, sizeof(path), "%s", test_out);
        test_mode = 1;
    }
#endif
    FILE *f = fopen(path, "wb");
    if (!f && !test_mode) {
        snprintf(path, sizeof(path), "trazo\\%s", rel);
        f = fopen(path, "wb");
    }
    if (!f) {
        app_toast(a, "No se pudo escribir la propuesta T3 de la foto");
        return 0;
    }
    char photo_esc[2048];
    const char *photo = (a && a->ref.path[0]) ? a->ref.path : g_apply_photo;
    photo_json_escape(photo, photo_esc, sizeof(photo_esc));
    double reticle_iou_before = 0.0, reticle_iou_after = 0.0;
    double improvement_pct = 0.0, mask_iou = 0.0, coverage = 0.0;
    int shadow_rescued = 0;
    if (g_apply_ready && g_apply.applied) {
        reticle_iou_before = (double)g_apply.reticle_iou_before;
        reticle_iou_after = (double)g_apply.reticle_iou_after;
        improvement_pct = (double)g_apply.net_improvement_pct;
        mask_iou = (double)g_reticula.mask_iou;
        coverage = (double)g_reticula.obs_covered_ratio;
        shadow_rescued = g_reticula.shadow_rescued;
    } else if (g_rc_ready) {
        reticle_iou_before = (double)g_reticula.mask_iou;
        reticle_iou_after = (double)g_reticula.mask_iou;
        mask_iou = (double)g_reticula.mask_iou;
        coverage = (double)g_reticula.obs_covered_ratio;
        shadow_rescued = g_reticula.shadow_rescued;
    }
    fprintf(f,
            "{\n  \"schema\": \"trazo.photo_t3_measurement/1\",\n"
            "  \"photo\": \"%s\",\n"
            "  \"model\": \"assets/models/motor/t3_modelo_motor_v1.bin\",\n"
            "  \"source\": {\n"
            "    \"type\": \"%s\",\n"
            "    \"reticle_iou_before\": %.6f,\n"
            "    \"reticle_iou_after\": %.6f,\n"
            "    \"improvement_pct\": %.4f,\n"
            "    \"mask_iou\": %.6f,\n"
            "    \"coverage\": %.6f,\n"
            "    \"shadow_rescued\": %d",
            photo_esc, source_type, reticle_iou_before, reticle_iou_after,
            improvement_pct, mask_iou, coverage, shadow_rescued);
    if (!strcmp(source_type, "vista_previa_sliders")) {
        fprintf(f,
                ",\n    \"preview_only\": true,\n"
                "    \"preview_filter\": \"%s\",\n"
                "    \"preview_changed_vs_model_base\": %d",
                g_preview_only_measure ? "measure-*" : "todas",
                photo_preview_changed_count());
    }
    fprintf(f, "\n  },\n  \"morphs\": {\n");
    int written = 0, first = 1;
    for (uint32_t i = 0; i < g_motor.n_keys; ++i) {
        const char *name = (const char *)g_motor.key_names[i];
        if (!name || !name[0] || !strcmp(name, "Basis")) continue;
        float v = values[i];
        if (only_changed && fabsf(v - g_motor_base_keys[i]) <= 1e-6f) continue;
        char name_esc[256];
        photo_json_escape(name, name_esc, sizeof(name_esc));
        fprintf(f, "%s    \"%s\": %.9g", first ? "" : ",\n", name_esc, (double)v);
        first = 0;
        written++;
    }
    fprintf(f, "\n  }\n}\n");
    if (fclose(f) != 0 || written <= 0) {
        remove(path);
        app_toast(a, "No hay cambios de morfos que guardar");
        return 0;
    }
#ifdef TRAZO_TESTS
    if (test_mode) {
        printf("PROPOSAL_TEST_WRITTEN %s\n", path);
        fflush(stdout);
        return 1;
    }
#endif
    if (!plat_start_tool("trazo\\tools\\trazo_aplicar_medicion_c.py")) {
        app_toast(a, "Propuesta guardada, pero no se pudo iniciar el render en segundo plano");
        return 0;
    }
    app_toast(a, !strcmp(source_type, "vista_previa_sliders")
                     ? "Vista previa enviada a T3; aplicar y render en segundo plano"
                     : "Medición enviada a T3; aplicar y render en segundo plano");
    return 1;
}

/* Convierte la medición aplicada en memoria en una propuesta persistente. */
static int photo_guardar_medicion_t3(App *a) {
    if (!g_apply_ready || !g_apply.applied) {
        app_toast(a, "No hay una medición T3 aplicada que guardar");
        return 0;
    }
    if (g_preview_ready && g_preview_dirty) {
        app_toast(a, "Hay una vista previa de sliders sin promover; deshazla o promuévela antes de guardar la medición");
        return 0;
    }
    int ok = photo_t3_guardar_propuesta(a, g_motor.key_values, "medicion_foto_c", 0);
    if (ok) {
        g_t3_saved_seq = g_apply_inf_seq;
        snprintf(g_t3_saved_photo, sizeof(g_t3_saved_photo), "%s", g_apply_photo);
    }
    return ok;
}

/* Promoción explícita de la vista previa aislada. No copia valores a g_motor:
 * escribe el JSON con los cambios frente al modelo base y lanza el mismo
 * puente de estado/aplicación con respaldo que usa la medición de foto. */
static int photo_guardar_vista_previa_t3(App *a) {
    if (!g_preview_ready) {
        app_toast(a, "La vista previa no está sincronizada con el modelo");
        return 0;
    }
    if (photo_preview_changed_count() <= 0) {
        app_toast(a, "La vista previa no tiene cambios que promover");
        return 0;
    }
    return photo_t3_guardar_propuesta(a, g_preview_keys, "vista_previa_sliders", 1);
}

/* Aplica la propuesta Laplaciana (solo memoria), valida con retícula + medida
 * y, si se acepta, reconstruye el estado visible y encadena una nueva
 * propuesta. Si no se acepta, el módulo ya restauró m->vert_offsets. */
static int motor_ajuste_silueta_apply_app(App *a) {
    if (!g_silueta_ready || g_silueta.status != 1 || !g_rc_img_ready) {
        app_toast(a, "No hay ajuste de silueta aplicable o falta la imagen de trabajo");
        return 0;
    }
    MotorAjusteSiluetaApplyResult res;
    memset(&res, 0, sizeof(res));
    int ok = motor_ajuste_silueta_apply_validate(
        &res, &g_motor, &g_pose_rc, &g_silueta, &g_reticula,
        g_rc_img, g_rc_w, g_rc_h, g_rc_joints, 0.015f,
        g_registro_reticula_ready ? &g_registro_reticula : NULL);
    if (!ok) {
        app_toast(a, "Falló la aplicación/validación del ajuste de silueta");
        return 0;
    }

    /* La propuesta queda consumida por este intento; se conserva el puntero
     * para poder revertir si la reconstrucción de la app fallara. */
    uint32_t applied_seq = g_silueta_seq;
    float *prop_off = g_silueta.proposed_offsets;
    g_silueta.proposed_offsets = NULL;
    g_silueta_ready = 0;
    g_silueta_photo[0] = '\0';

    if (res.applied) {
        (void)motor_pose_update_overlay(a, photo_preview_overlay_keys());
        if (motor_reticula_app(a)) {
            (void)motor_medida_app(a);
            (void)motor_inferencia_app(a);
        } else {
            /* La validación interna ya construyó la retícula; si el rebuild de
             * la app falla, se deshace exactamente el delta aplicado. */
            if (prop_off && g_motor.vert_offsets) {
                size_t nf = (size_t)g_motor.n_kept * 3u;
                for (size_t i = 0; i < nf; ++i)
                    g_motor.vert_offsets[i] -= prop_off[i];
            }
            res.applied = 0;
            res.rolled_back = 1;
            snprintf(res.reason, sizeof(res.reason), "rollback_reticula_app_fallida");
            (void)motor_pose_update_overlay(a, photo_preview_overlay_keys());
        }
    }
    free(prop_off);

    g_apply_silueta = res;
    g_apply_silueta_ready = 1;
    g_apply_silueta_seq = applied_seq;
    snprintf(g_apply_silueta_photo, sizeof(g_apply_silueta_photo), "%s", a->ref.path);
    if (res.applied)
        app_toast(a, "Ajuste de silueta aplicado, validado y remedido en memoria; no se guarda el blend");
    else if (res.rolled_back)
        app_toast(a, "Rollback del ajuste de silueta: no supera la puerta; offsets restaurados");
    else
        app_toast(a, "Ajuste de silueta no aplicado");
    return 1;
}

/* Un solo botón para el caso normal: ajusta la pose con los 15 puntos que
 * estén en la foto, construye la retícula, mide y estima. La medida se
 * conserva porque medida e inferencia reutilizan la retícula ya creada. */
static int photo_measure_all(App *a) {
    PhotoRef *p = &a->ref;
    if (!p->img.rgba || !p->path[0]) {
        app_toast(a, "Elige una foto primero");
        return 0;
    }
    g_pose_modo_3d = 1;
    if (!motor_pose_app(a)) return 0;
    if (!g_pose_ok) return 0;
    if (!motor_reticula_app(a)) return 0;
    /* Foto real con IoU bajo: intentar refinar la pose con las correspondencias
     * de la retícula antes de medir e inferir. La pose solo se sustituye si el
     * módulo C la acepta con su puerta vigente. */
    /* El refiner posterior sigue teniendo sentido mientras el IoU esté por
     * debajo del estándar estricto 0.91, aunque la foto real ya sea estimable
     * desde 0.72. Así se intenta acercar la retícula al 0.91 antes de la pasada
     * fina de inferencia. */
    if (g_reticula.mask_iou < MOTOR_RETICULA_MIN_IOU) {
        if (motor_refina_app(a) && g_refina.kept) {
            if (!motor_reticula_app(a)) return 0;
        }
    }
    if (!motor_medida_app(a)) return 0;
    (void)motor_inferencia_app(a);
    (void)photo_write_iou_regions();
    /* Resultado visible: la medida por triángulos y, en el panel, la
     * propuesta o el motivo de abstención. La retícula puede reencenderse
     * desde Opciones avanzadas. */
    g_pose_on = 0;
    g_rc_on = 0;
    g_medida_on = g_medida_ready ? 1 : 0;
    return 1;
}

int scr_photo_auto_medir(App *a, const char *img_path, const char *joints_txt_path) {
    if (!a || !img_path || !joints_txt_path) return 0;
    if (!photo_load(&a->ref, img_path)) return 0;
    FILE *f = fopen(joints_txt_path, "r");
    int jw = 0, jh = 0;
    if (!f || fscanf(f, "%d %d", &jw, &jh) != 2 || jw <= 0 || jh <= 0) {
        if (f) fclose(f);
        return 0;
    }
    for (int i = 0; i < PH_COUNT; ++i) {
        float px = 0, py = 0;
        if (fscanf(f, "%f %f", &px, &py) != 2) { fclose(f); return 0; }
        a->ref.joint[i][0] = px / (float)jw;
        a->ref.joint[i][1] = py / (float)jh;
    }
    fclose(f);
    a->photo_tried = true;
    a->screen = SC_PHOTO;
    a->scroll = 0.0f;
    return photo_measure_all(a);
}

static void draw_medida_triangulos_c(App *a, float ox, float oy, float dw, float dh) {
    Ui *u = &a->ui;
    if (!g_medida_ready || !g_medida.obs || g_medida.w <= 0) return;
    float iw = 1.0f / (float)g_medida.w, ih = 1.0f / (float)g_medida.h;
    float tri[8];
    for (int t = 0; t < g_medida.n_obs_tris; ++t) {
        const MotorMedidaObsTri *o = &g_medida.obs[t];
        uint32_t col = 0x90909060u; /* no evaluable */
        if (o->evaluable) {
            if (o->disp_mean <= 4.0f) col = 0x30E050D0u;
            else if (o->disp_mean <= 8.0f) col = 0xFFD200D0u;
            else if (o->disp_mean <= 16.0f) col = 0xFF8000E0u;
            else col = 0xFF3030E0u;
        }
        tri[0] = tri[6] = ox + o->ox[0] * iw * dw;
        tri[1] = tri[7] = oy + o->oy[0] * ih * dh;
        tri[2] = ox + o->ox[1] * iw * dw;
        tri[3] = oy + o->oy[1] * ih * dh;
        tri[4] = ox + o->ox[2] * iw * dw;
        tri[5] = oy + o->oy[2] * ih * dh;
        ui_polyline(u, tri, 4, 1.2f, col);
    }
}

/* Panel de edición paramétrica de la vista previa. No usa variables globales
 * del layout: se inserta en el flujo desplazable del panel lateral. */
static void photo_preview_panel(App *a, float x, float *yp, float w) {
    Ui *u = &a->ui;
    float y = *yp;
    wg_section(u, x, y, w, "VISTA PREVIA DE MORFOS (NO APLICA)");
    y += 22;
    if (!g_motor_ready || !g_motor.key_names || !g_motor.key_values) {
        y += ui_text_wrap(u, ui_rect(x, y, w, 48), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
            "Mide la foto para cargar el modelo T3. La vista previa se habilita cuando "
            "existe una pose T3 en memoria.");
        *yp = y;
        return;
    }
    if (!g_preview_ready) (void)photo_preview_sync_from_motor();
    if (!g_preview_ready) {
        char msg[220];
        snprintf(msg, sizeof(msg),
                 "No se pudo preparar la vista previa: el modelo tiene %u claves y el "
                 "búfer admite %d, o contiene un valor no finito.",
                 (unsigned)g_motor.n_keys, PHOTO_MAX_PREVIEW_KEYS);
        y += ui_text_wrap(u, ui_rect(x, y, w, 52), 9.0f, FONT_REGULAR, C_WARN, 1.4f, msg);
        *yp = y;
        return;
    }

    char msg[260];
    snprintf(msg, sizeof(msg),
             "Vista previa aislada: %u claves (Basis fija en 0). No cambia g_motor.key_values "
             "ni la retícula observada.",
             (unsigned)g_motor.n_keys);
    y += ui_text_wrap(u, ui_rect(x, y, w, 42), 9.0f, FONT_REGULAR, C_MUTED, 1.4f, msg);
    y += ui_text_wrap(u, ui_rect(x, y, w, 56), 8.8f, FONT_REGULAR, C_WARN, 1.4f,
        "Mueve un slider para ver la malla T3 de esta vista previa. Mientras haya cambios "
        "sin promover, «Aplicar propuesta» y «Guardar en T3» quedan bloqueados.");
    y += 6;

    float bw = (w - 8.0f) * 0.5f;
    if (ui_button(u, ui_rect(x, y, bw, 32), UI_ID,
                  g_preview_only_measure ? "Filtro: measure-*" : "Filtro: todas",
                  BTN_SOFT)) {
        g_preview_only_measure = !g_preview_only_measure;
        g_preview_page = 0;
        g_preview_msg[0] = '\0';
        g_preview_msg_kind = 0;
    }
    if (ui_button(u, ui_rect(x + bw + 8.0f, y, bw, 32), UI_ID,
                  "Deshacer cambios", BTN_SOFT)) {
        photo_preview_restore_undo();
        (void)motor_pose_update_overlay(a, g_preview_keys);
    }
    y += 40;

    int total = photo_preview_count_keys();
    int pages = (total + PHOTO_PREVIEW_ROWS - 1) / PHOTO_PREVIEW_ROWS;
    if (pages < 1) pages = 1;
    if (g_preview_page >= pages) g_preview_page = pages - 1;
    if (g_preview_page < 0) g_preview_page = 0;
    if (ui_button(u, ui_rect(x, y, bw, 32), UI_ID, "Anterior", BTN_GHOST) &&
        g_preview_page > 0)
        g_preview_page--;
    if (ui_button(u, ui_rect(x + bw + 8.0f, y, bw, 32), UI_ID, "Siguiente", BTN_GHOST) &&
        g_preview_page + 1 < pages)
        g_preview_page++;
    y += 36;
    snprintf(msg, sizeof(msg), "%d claves visibles · página %d/%d · filtro %s · %s",
             total, g_preview_page + 1, pages,
             g_preview_only_measure ? "measure-*" : "todas",
             g_preview_dirty ? "con cambios sin promover" : "sin cambios locales");
    y += ui_text_wrap(u, ui_rect(x, y, w, 20), 8.5f, FONT_REGULAR, C_DIM, 1.4f, msg);
    y += 4;

    int start = g_preview_page * PHOTO_PREVIEW_ROWS;
    int eligible = 0, drawn = 0;
    for (uint32_t k = 0; k < g_motor.n_keys && k < PHOTO_MAX_PREVIEW_KEYS; ++k) {
        const char *kname = photo_preview_key_name(k);
        if (!photo_preview_key_allowed(kname)) continue;
        if (eligible++ < start) continue;
        if (drawn >= PHOTO_PREVIEW_ROWS) break;
        char label[64];
        if (strlen(kname) > 34)
            snprintf(label, sizeof(label), "%.31s...", kname);
        else
            snprintf(label, sizeof(label), "%s", kname);
        float lo = g_preview_only_measure ? 0.0f : -3.0f;
        float hi = g_preview_only_measure ? 1.0f : 3.0f;
        if (wg_slider(u, ui_rect(x, y, w, 36), 24000 + (int)k, label,
                      &g_preview_keys[k], lo, hi, "%.3f", 0.001f)) {
            g_preview_dirty = 1;
            photo_blender_sync_publish(g_preview_keys);
            snprintf(g_preview_msg, sizeof(g_preview_msg),
                     "Vista previa local: %s = %.3f", kname, (double)g_preview_keys[k]);
            g_preview_msg_kind = 2;
            (void)motor_pose_update_overlay(a, g_preview_keys);
        }
        y += 38;
        drawn++;
    }
    if (drawn == 0) {
        y += ui_text_wrap(u, ui_rect(x, y, w, 24), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
                          "No hay claves para el filtro actual.");
        y += 4;
    }

    int changes = photo_preview_changed_count();
    snprintf(msg, sizeof(msg),
             "%d claves cambiadas frente al modelo base. La promoción escribe la propuesta "
             "y lanza aplicar/render con respaldo; no copia a g_motor.",
             changes);
    y += ui_text_wrap(u, ui_rect(x, y, w, 44), 8.8f, FONT_REGULAR,
                      changes > 0 ? C_MUTED : C_DIM, 1.4f, msg);
    y += 6;
    if (ui_button(u, ui_rect(x, y, w, 38), UI_ID,
                  "Promover a propuesta y aplicar", changes > 0 ? BTN_PRIMARY : BTN_SOFT)) {
        if (changes <= 0) {
            snprintf(g_preview_msg, sizeof(g_preview_msg),
                     "No hay cambios que promover");
            g_preview_msg_kind = 2;
        } else if (photo_guardar_vista_previa_t3(a)) {
            snprintf(g_preview_msg, sizeof(g_preview_msg),
                     "Vista previa encolada al flujo de aplicar; es una propuesta, no T3 aprobado");
            g_preview_msg_kind = 1;
        } else {
            g_preview_msg_kind = 2;
        }
    }
    y += 46;
    if (g_preview_msg[0]) {
        uint32_t col = g_preview_msg_kind == 1 ? C_GOOD :
                       (g_preview_msg_kind == 2 ? C_ACCENT : C_MUTED);
        y += ui_text_wrap(u, ui_rect(x, y, w, 36), 8.8f, FONT_REGULAR, col, 1.4f,
                          g_preview_msg);
    }
    *yp = y;
}

static void photo_panel_flow(App *a, UiRect c) {
    Ui *u = &a->ui;
    PhotoRef *p = &a->ref;
    ui_rrect(u, c, 14.0f, C_SURF);
    ui_rrect_outline(u, c, 14.0f, 1.0f, C_LINE);
    float x = c.x + 16, w = c.w - 32;
    float top = c.y + 16, bottom = c.y + c.h - 14;
    ui_flush();
    gfx_scissor((c.x + 1) * u->dens, top * u->dens, (c.w - 2) * u->dens,
                (bottom - top) * u->dens);
    float y = top - a->scroll;

    bool has_photo = p->img.rgba && p->path[0];
    bool pose_done = has_photo && g_pose_ready && path_equals(g_pose_photo, p->path);
    bool pose_ok = pose_done && g_pose_ok;
    bool rc_built = pose_ok && g_rc_ready && path_equals(g_rc_photo, p->path);
    bool rc_good = rc_built && g_rc_quality_ok;
    bool med_done = rc_built && g_medida_ready && path_equals(g_medida_photo, p->path);
    bool inf_done = rc_built && g_inf_ready && path_equals(g_inf_photo, p->path);
    bool inf_proposal = inf_done && g_inf.status == 1;
    bool apply_done = rc_built && g_apply_ready && path_equals(g_apply_photo, p->path);
    bool sil_done = rc_built && g_silueta_ready && g_silueta.status == 1 &&
                    path_equals(g_silueta_photo, p->path);
    bool apply_sil_done = rc_built && g_apply_silueta_ready &&
                          path_equals(g_apply_silueta_photo, p->path);

    if (!has_photo) {
        wg_section(u, x, y, w, "EMPIEZA POR LA FOTO");
        y += 22;
        y += ui_text_wrap(u, ui_rect(x, y, w, 72), 10.0f, FONT_REGULAR, C_MUTED, 1.5f,
            "Aún no hay foto. Usa «Elegir foto» en el lienzo para abrir tu imagen. "
            "Después pulsa una sola vez «Medir esta foto»: la app hará el resto.");
        y += 12;
    } else {
        wg_section(u, x, y, w, "MEDIR LA FOTO");
        y += 22;
        char name[300];
        if (!strcmp(p->path, "(ejemplo)"))
            snprintf(name, sizeof(name), "Foto: ejemplo integrado (no es tu foto)");
        else
            snprintf(name, sizeof(name), "Foto: %s", photo_name(p->path));
        ui_text_w(u, x, y, w, 10.5f, FONT_SEMIBOLD, C_TEXT, 0, name);
        y += 20;
        y += ui_text_wrap(u, ui_rect(x, y, w, 48), 9.5f, FONT_REGULAR, C_MUTED, 1.4f,
            "Un clic ejecuta pose, retícula, medición y propuesta. Si los 15 puntos no "
            "coinciden con el cuerpo, puedes arrastrarlos antes de medir.");
        y += 10;

        /* Tras aplicar se encadena una propuesta nueva (g_inf_seq avanza). El
         * botón debe seguir disponible para esa propuesta aunque apply_done
         * siga siendo cierto. */
        bool pending_inf = inf_proposal &&
                           (!apply_done || g_apply_inf_seq != g_inf_seq);
        bool pending_sil = sil_done &&
                           (!apply_sil_done || g_apply_silueta_seq != g_silueta_seq);
        bool pending_apply = pending_inf || pending_sil;
        const char *main_label = (pose_done || rc_built || med_done || inf_done ||
                                  apply_done || sil_done || apply_sil_done)
                                     ? "Volver a medir esta foto"
                                     : "Medir esta foto";
        if (ui_button(u, ui_rect(x, y, w, 46), UI_ID, main_label,
                      pending_apply ? BTN_SOFT : BTN_PRIMARY)) {
            (void)photo_measure_all(a);
        }
        y += 54;

        if (pose_done) {
            wg_section(u, x, y, w, "RESULTADO");
            y += 22;
            char msg[512];
            if (g_pose_ok)
                snprintf(msg, sizeof(msg),
                         "T3 alineado (3D): error medio %.2f px · máximo %.2f px.",
                         g_pose_rms, g_pose_max);
            else
                snprintf(msg, sizeof(msg),
                         "Alineación rechazada: %s. Ajusta los 15 puntos y vuelve a pulsar «Medir esta foto».",
                         g_pose_reject[0] ? g_pose_reject : "calidad insuficiente");
            y += ui_text_wrap(u, ui_rect(x, y, w, 52), 9.5f, FONT_REGULAR,
                              g_pose_ok ? C_GOOD : C_WARN, 1.4f, msg);
            y += 8;

            if (pose_ok) {
                if (rc_built) {
                    snprintf(msg, sizeof(msg),
                             "Retícula: %.1f %% de cobertura · IoU de silueta %.3f · %d triángulos.",
                             100.0 * (double)g_reticula.obs_covered_ratio,
                             (double)g_reticula.mask_iou, g_reticula.n_obs_tris);
                    y += ui_text_wrap(u, ui_rect(x, y, w, 44), 9.5f, FONT_REGULAR,
                                      rc_good ? C_GOOD : C_WARN, 1.4f, msg);
                    if (!rc_good) {
                        snprintf(msg, sizeof(msg),
                                 "No es apta para estimar: %s. La medida se muestra solo como diagnóstico.",
                                 g_rc_quality_reason[0] ? g_rc_quality_reason : "calidad insuficiente");
                        y += ui_text_wrap(u, ui_rect(x, y, w, 44), 9.0f, FONT_REGULAR, C_WARN,
                                          1.4f, msg);
                    } else if (strncmp(g_rc_quality_reason, "apta_foto_real", 14) == 0) {
                        snprintf(msg, sizeof(msg),
                                 "Estimable como foto real: %s. El estándar estricto del motor (0,91) sigue sin alcanzarse.",
                                 g_rc_quality_reason);
                        y += ui_text_wrap(u, ui_rect(x, y, w, 44), 9.0f, FONT_REGULAR, C_GOOD,
                                          1.4f, msg);
                    }
                } else {
                    y += ui_text_wrap(u, ui_rect(x, y, w, 32), 9.5f, FONT_REGULAR, C_WARN, 1.4f,
                                      "Retícula: no se pudo construir. Revisa el último aviso.");
                }
                y += 8;
                if (med_done) {
                    snprintf(msg, sizeof(msg),
                             "Medición: %d/%d triángulos evaluables · contorno %.2f px · inversiones %d.",
                             g_medida.n_obs_eval, g_medida.n_obs_tris,
                             g_medida.t3_boundary_disp_mean_px, g_medida.n_obs_flips);
                    y += ui_text_wrap(u, ui_rect(x, y, w, 44), 9.5f, FONT_REGULAR, C_GOOD, 1.4f,
                                      msg);
                    y += 8;
                }
                if (inf_done) {
                    if (g_inf.status == 1) {
                        char keys_txt[256] = {0};
                        size_t pos = 0;
                        int changed = 0, shown = 0;
                        for (int i = 0; i < g_inf.n_keys; ++i) {
                            if (fabsf(g_inf.delta[i]) <= 1e-4f) continue;
                            changed++;
                            const char *nm = g_inf.key_name[i];
                            if (strncmp(nm, "measure-", 8) == 0) nm += 8;
                            if (shown < 4 && pos + 64 < sizeof(keys_txt)) {
                                int n = snprintf(keys_txt + pos, sizeof(keys_txt) - pos,
                                                 "%s%s %.3f→%.3f",
                                                 pos > 0 ? " · " : "", nm,
                                                 (double)g_inf.current[i],
                                                 (double)g_inf.proposed[i]);
                                if (n > 0 && (size_t)n < sizeof(keys_txt) - pos)
                                    pos += (size_t)n;
                                shown++;
                            }
                        }
                        if (changed > shown)
                            snprintf(keys_txt + pos, sizeof(keys_txt) - pos,
                                     "%s(+%d)", pos > 0 ? " · " : "",
                                     changed - shown);
                        snprintf(msg, sizeof(msg),
                                 "Propuesta sin aplicar (%d claves, %d con cambio): %s · mejora %.1f %%.",
                                 g_inf.n_keys, changed,
                                 keys_txt[0] ? keys_txt : "ajustes mínimos",
                                 g_inf.improvement_pct);
                        y += ui_text_wrap(u, ui_rect(x, y, w, 70), 9.5f, FONT_REGULAR, C_GOOD,
                                          1.4f, msg);
                    } else if (sil_done) {
                        snprintf(msg, sizeof(msg),
                                 "Ajuste de silueta disponible (sin aplicar): %d anclas, "
                                 "contorno %.2f px (estimado %.2f) · IoU %.3f · "
                                 "desplazamiento 3D medio %.2f mm, máximo %.2f mm.",
                                 g_silueta.n_anchors,
                                 (double)g_silueta.contour_rms_before_px,
                                 (double)g_silueta.contour_rms_est_px,
                                 (double)g_reticula.mask_iou,
                                 1000.0 * (double)g_silueta.d3_mean_m,
                                 1000.0 * (double)g_silueta.d3_max_m);
                        y += ui_text_wrap(u, ui_rect(x, y, w, 84), 9.5f, FONT_REGULAR, C_GOOD,
                                          1.4f, msg);
                    } else {
                        snprintf(msg, sizeof(msg),
                                 "Sin propuesta: %s. No se fuerza un ajuste.", g_inf.reason);
                        y += ui_text_wrap(u, ui_rect(x, y, w, 46), 9.5f, FONT_REGULAR, C_WARN,
                                          1.4f, msg);
                    }
                    y += 8;
                }
                if (apply_done) {
                    if (g_apply.applied)
                        snprintf(msg, sizeof(msg),
                                 "Aplicado y validado solo en memoria: contorno %.2f→%.2f px, IoU %.3f→%.3f, mejora %.1f %%.",
                                 g_apply.reticle_rms_before_px, g_apply.reticle_rms_after_px,
                                 (double)g_apply.reticle_iou_before, (double)g_apply.reticle_iou_after,
                                 g_apply.net_improvement_pct);
                    else if (g_apply.rolled_back)
                        snprintf(msg, sizeof(msg),
                                 "Descartado por la validación: contorno %.2f→%.2f px. Se restauraron los valores.",
                                 g_apply.reticle_rms_before_px, g_apply.reticle_rms_after_px);
                    else
                        snprintf(msg, sizeof(msg), "No aplicado: %s", g_apply.reason);
                    y += ui_text_wrap(u, ui_rect(x, y, w, 58), 9.5f, FONT_REGULAR,
                                      g_apply.applied ? C_GOOD : C_WARN, 1.4f, msg);
                    y += 8;
                    if (g_apply.applied) {
                        if (g_t3_saved_seq == g_apply_inf_seq &&
                            path_equals(g_t3_saved_photo, g_apply_photo)) {
                            y += ui_text_wrap(u, ui_rect(x, y, w, 40), 9.5f, FONT_REGULAR,
                                              C_GOOD, 1.4f,
                                              "Medición enviada a T3; el render se está actualizando en segundo plano.");
                            y += 8;
                        } else {
                            if (ui_button(u, ui_rect(x, y, w, 40), UI_ID,
                                          "Guardar en T3 y renderizar", BTN_PRIMARY)) {
                                (void)photo_guardar_medicion_t3(a);
                            }
                            y += 48;
                        }
                    }
                }
                if (apply_sil_done) {
                    if (g_apply_silueta.applied)
                        snprintf(msg, sizeof(msg),
                                 "Ajuste de silueta aplicado y validado en memoria: "
                                 "contorno %.2f→%.2f px, IoU %.3f→%.3f, "
                                 "cobertura %.1f→%.1f %%.",
                                 (double)g_apply_silueta.contour_rms_before_px,
                                 (double)g_apply_silueta.contour_rms_after_px,
                                 (double)g_apply_silueta.iou_before,
                                 (double)g_apply_silueta.iou_after,
                                 100.0 * (double)g_apply_silueta.coverage_before,
                                 100.0 * (double)g_apply_silueta.coverage_after);
                    else if (g_apply_silueta.rolled_back)
                        snprintf(msg, sizeof(msg),
                                 "Ajuste de silueta descartado por la validación: "
                                 "contorno %.2f→%.2f px, IoU %.3f→%.3f. "
                                 "Se restauraron los offsets (%s).",
                                 (double)g_apply_silueta.contour_rms_before_px,
                                 (double)g_apply_silueta.contour_rms_after_px,
                                 (double)g_apply_silueta.iou_before,
                                 (double)g_apply_silueta.iou_after,
                                 g_apply_silueta.reason);
                    else
                        snprintf(msg, sizeof(msg), "Ajuste de silueta no aplicado: %s",
                                 g_apply_silueta.reason);
                    y += ui_text_wrap(u, ui_rect(x, y, w, 70), 9.5f, FONT_REGULAR,
                                      g_apply_silueta.applied ? C_GOOD : C_WARN, 1.4f,
                                      msg);
                    y += 8;
                }
            }
            y += 8;
        }

        if (pending_apply) {
            if (ui_button(u, ui_rect(x, y, w, 42), UI_ID,
                          pending_inf
                              ? "Aplicar propuesta (solo en memoria)"
                              : "Aplicar ajuste de silueta (solo en memoria)",
                          BTN_PRIMARY)) {
                if (pending_inf) {
                    if (motor_inferencia_apply_app(a)) g_pose_on = 0;
                } else {
                    if (motor_ajuste_silueta_apply_app(a)) g_pose_on = 0;
                }
            }
            y += 50;
        }
    }

    /* Opciones no necesarias para el recorrido principal. */
    y += 4;
    ui_line(u, x, y, x + w, y, 1.0f, ui_alpha(C_LINE, 0.8f));
    y += 14;
    if (ui_button(u, ui_rect(x, y, w, 34), UI_ID,
                  g_photo_advanced ? "Ocultar opciones avanzadas" : "Opciones avanzadas",
                  BTN_GHOST)) {
        g_photo_advanced = !g_photo_advanced;
    }
    y += 42;
    if (g_photo_advanced) {
        y += ui_text_wrap(u, ui_rect(x, y, w, 44), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
            "Vista previa de morfos, investigación y método anterior. No hace falta para "
            "el flujo principal; alguna de estas rutas sigue usando Python.");
        y += 10;

        if (pose_done) {
            photo_preview_panel(a, x, &y, w);
            y += 10;
        }

        if (ui_button(u, ui_rect(x, y, w, 36), UI_ID, "Usar foto de ejemplo", BTN_SOFT)) {
            if (photo_choose_demo(a)) {
                ui_flush();
                gfx_scissor_off();
                return;
            }
        }
        y += 44;

        if (!has_photo) {
            y += ui_text_wrap(u, ui_rect(x, y, w, 44), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
                "Elige una foto (o usa el ejemplo) para acceder al diagnóstico y al método anterior.");
            y += 8;
        } else {
        /* Diagnóstico y comparación. */
        wg_section(u, x, y, w, "DIAGNÓSTICO Y COBERTURA");
        y += 22;
        if (has_photo) {
            if (ui_button(u, ui_rect(x, y, w, 36), UI_ID,
                          "Reiniciar los 15 puntos", BTN_SOFT)) {
                photo_default_joints(p);
                photo_analyze(p);
                photo_reset_analysis();
                app_toast(a, "Esqueleto restablecido; pulsa «Medir esta foto»");
            }
            y += 44;
            if (ui_button(u, ui_rect(x, y, w, 36), UI_ID,
                          "Auto-detectar los 15 puntos", BTN_SOFT)) {
                if (photo_auto_joints(p)) {
                    photo_analyze(p);
                    photo_reset_analysis();
                    app_toast(a, "15 puntos colocados automáticamente; revísalos y pulsa «Medir esta foto»");
                } else {
                    app_toast(a, "No se pudo detectar la silueta; coloca los puntos a mano");
                }
            }
            y += 44;
            if (ui_button(u, ui_rect(x, y, w, 36), UI_ID,
                          "Alinear T3 en 2D (sin profundidad)", BTN_SOFT)) {
                g_pose_modo_3d = 0;
                (void)motor_pose_app(a);
            }
            y += 44;
        }
        if (pose_done) {
            if (ui_button(u, ui_rect(x, y, w, 32), UI_ID,
                          g_pose_on ? "Ocultar T3" : "Mostrar T3",
                          BTN_GHOST)) {
                g_pose_on = !g_pose_on;
            }
            y += 40;
        }
        if (rc_built) {
            if (ui_button(u, ui_rect(x, y, w, 32), UI_ID,
                          g_rc_on ? "Ocultar retícula observada"
                                  : "Mostrar retícula observada",
                          BTN_GHOST)) {
                g_rc_on = !g_rc_on;
                if (!g_rc_on) g_rc_pairs_on = 0;
            }
            y += 40;
            if (ui_button(u, ui_rect(x, y, w, 32), UI_ID,
                          g_rc_pairs_on ? "Ocultar correspondencias de la retícula"
                                        : "Mostrar correspondencias de la retícula",
                          BTN_GHOST)) {
                g_rc_pairs_on = !g_rc_pairs_on;
                if (g_rc_pairs_on) g_rc_on = 1;
            }
            y += 40;
        }
        if (med_done) {
            if (ui_button(u, ui_rect(x, y, w, 32), UI_ID,
                          g_medida_on ? "Ocultar medición por triángulos"
                                      : "Mostrar medición por triángulos",
                          BTN_GHOST)) {
                g_medida_on = !g_medida_on;
            }
            y += 40;
        }
        if (has_photo) {
            if (ui_button(u, ui_rect(x, y, w, 36), UI_ID,
                          "Refinar pose con retícula (provisional)", BTN_SOFT)) {
                (void)motor_refina_app(a);
            }
            y += 44;
            if (g_refina_ready && g_refina_photo[0]) {
                char msg[400];
                if (g_refina.kept)
                    snprintf(msg, sizeof(msg),
                        "Refinada: IoU %.3f→%.3f · cobertura %.1f→%.1f %%. En memoria; no se guarda.",
                        (double)g_refina.iou_before, (double)g_refina.iou_after,
                        100.0 * (double)g_refina.coverage_before,
                        100.0 * (double)g_refina.coverage_after);
                else
                    snprintf(msg, sizeof(msg),
                        "No refinada: %s. Mejor IoU candidato %.3f; se conserva la pose anterior.",
                        g_refina.reason, (double)g_refina.iou_best);
                y += ui_text_wrap(u, ui_rect(x, y, w, 56), 9.0f, FONT_REGULAR,
                                  g_refina.kept ? C_GOOD : C_WARN, 1.4f, msg);
                y += 8;
            }
        }

        /* Método manual anterior, conservado para comparar resultados. */
        wg_section(u, x, y, w, "MÉTODO MANUAL ANTERIOR (PYTHON)");
        y += 22;
        if (!has_photo) {
            y += ui_text_wrap(u, ui_rect(x, y, w, 36), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
                "Elige una foto para usar este método.");
            y += 8;
        } else {
            if (ui_button(u, ui_rect(x, y, w, 38), UI_ID,
                          "Medir con el método manual anterior", BTN_SOFT)) {
                if (!photo_save_t3_manual(p)) {
                    app_toast(a, "No se pudo guardar el esqueleto para T3");
                } else if (plat_start_tool("trazo\\tools\\trazo_trabajador_foto_manual.py --json trazo\\build\\foto_manual_t3.json")) {
                    g_ret_on = false;
                    app_toast(a,
                        "Midiendo con el método manual. Cuando termine, usa «Ver retícula 2D anterior».");
                } else {
                    app_toast(a, "No se pudo iniciar el medidor manual anterior");
                }
            }
            y += 46;
            if (ui_button(u, ui_rect(x, y, w, 34), UI_ID,
                          g_ret_on ? "Ocultar retícula 2D anterior"
                                   : "Ver retícula 2D anterior",
                          BTN_SOFT)) {
                if (g_ret_on) {
                    g_ret_on = false;
                } else if (!ret_load(a)) {
                    app_toast(a,
                        "No hay retícula 2D anterior de esta foto. Ejecuta primero el método manual y espera a que termine.");
                } else {
                    g_ret_on = true;
                    app_toast(a, "Retícula 2D anterior conectada a la foto");
                }
            }
            y += 42;
            if (g_ret_on) {
                char msg[240];
                snprintf(msg, sizeof(msg),
                         "Retícula 2D anterior: %d puntos de foto · %d nodos T3 · %d vectores.",
                         g_ret_obs_vn, g_ret_t3_vn, g_ret_disp_n);
                y += ui_text_wrap(u, ui_rect(x, y, w, 40), 9.5f, FONT_REGULAR, C_GOOD, 1.4f,
                                  msg);
                y += 8;
            }
            if (ui_button(u, ui_rect(x, y, w, 34), UI_ID,
                          "Abrir overlay del cotejo (PNG)", BTN_SOFT)) {
                if (!plat_open_project_doc("docs\\references\\motor_proporciones\\t3_rgb_v2\\cotejo_reticula_R1\\ultima_foto\\cotejo_reticula_overlay.png"))
                    app_toast(a, "Ejecuta primero el método manual; después abre aquí su cotejo.");
            }
            y += 42;
            if (ui_button(u, ui_rect(x, y, w, 34), UI_ID,
                          "Guardar medidas CSV", BTN_SOFT)) {
                if (photo_save_measures(p, &a->ch, "medidas.csv"))
                    app_toast(a, "Medidas añadidas a medidas.csv");
                else
                    app_toast(a, "No se pudieron guardar las medidas");
            }
            y += 42;
        }

        /* La antigua acción «Aplicar» de la cabecera era otra cosa: el
         * personaje 2D. Se queda aquí, con su nombre completo. */
        wg_section(u, x, y, w, "PERSONAJE 2D");
        y += 22;
        if (has_photo) {
            if (ui_button(u, ui_rect(x, y, w, 36), UI_ID,
                          "Aplicar pose y ropa al personaje 2D", BTN_SOFT)) {
                photo_apply(&a->ref, &a->ch);
                app_go(a, SC_STUDIO);
                app_toast(a, "Pose y ropa aplicadas al personaje 2D");
                ui_flush();
                gfx_scissor_off();
                return;
            }
            y += 44;
        }
        y += ui_text_wrap(u, ui_rect(x, y, w, 40), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
            "«Aplicar» aquí no mueve el T3: aplica la pose y la ropa al personaje 2D.");
        y += 10;
        }
    }

    y += ui_text_wrap(u, ui_rect(x, y, w, 64), 9.0f, FONT_REGULAR, C_DIM, 1.4f,
        "T3 sigue NO APROBADO. El flujo C valida en memoria y no guarda el blend. "
        "Los botones no usan modelos de IA.");
    ui_flush();
    gfx_scissor_off();
}

void scr_photo(App *a) {
    Ui *u = &a->ui;
    if (g_preview_ready && !u->down && g_motor.n_keys <= PHOTO_MAX_PREVIEW_KEYS) {
        float incoming[PHOTO_MAX_PREVIEW_KEYS];
        if (photo_blender_sync_pull(incoming)) {
            memcpy(g_preview_keys, incoming, (size_t)g_motor.n_keys * sizeof(float));
            g_preview_dirty = 1;
            (void)motor_pose_update_overlay(a, g_preview_keys);
        }
    }
    plat_set_pick_dir(PHOTO_REF_DIR);
    if (!a->ref.img.rgba && !a->photo_tried) {
        a->photo_tried = true;
        PhotoRef meta;
        photo_init(&meta);
        bool ok = false;
        if (photo_load_meta(&meta, "referencia.txt") && meta.path[0] &&
            strcmp(meta.path, "(ejemplo)") != 0) {
            snprintf(a->ref.path, sizeof(a->ref.path), "%s", meta.path);
            memcpy(a->ref.joint, meta.joint, sizeof(a->ref.joint));
            ok = photo_reload(&a->ref);
        }
        photo_free(&meta);
        if (ok) photo_reset_analysis();
    }

    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    bool compact = w < 760.0f;
    bool has_photo = a->ref.img.rgba && a->ref.path[0];
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Foto para medir el T3");
    float sub_w = has_photo && !compact ? w - 210.0f : w;
    float sub_h = ui_text_wrap(u, ui_rect(x, y + 34, sub_w, 44), 12.0f, FONT_REGULAR,
        C_MUTED, 1.5f,
        has_photo
            ? "Elige una foto y pulsa «Medir esta foto». El ajuste de los 15 puntos es opcional."
            : "Empieza eligiendo la foto que quieres medir. Después bastará con un botón.");

    if (compact) {
        if (has_photo) {
            if (ui_button(u, ui_rect(x, y + 42 + sub_h, w, 40), UI_ID,
                          "Cambiar foto", BTN_PRIMARY)) {
                (void)photo_choose(a);
            }
        }
    } else if (has_photo) {
        if (ui_button(u, ui_rect(x + w - 190, y + 2, 190, 42), UI_ID,
                      "Cambiar foto", BTN_PRIMARY)) {
            (void)photo_choose(a);
        }
    }

    float body_y = y + 40 + sub_h + 14 + (compact && has_photo ? 50.0f : 0.0f);
    float body_h = y + h - body_y;

    float cw = compact ? w : w * 0.60f;
    UiRect canvas = ui_rect(x, body_y, cw, body_h);
    UiRect panel = compact ? ui_rect(x, body_y + body_h * 0.52f + 12, w,
                                     body_h * 0.48f - 12)
                           : ui_rect(x + cw + 14, body_y, w - cw - 14, body_h);
    if (compact) canvas.h = body_h * 0.52f;

    ui_rrect(u, canvas, 12.0f, C_SURF);
    UiRect art = ui_rect(canvas.x + 7, canvas.y + 7, canvas.w - 14,
                         canvas.h - 14);
    if (a->ref.img.rgba) {
        float sc = art.w / (float)a->ref.img.w;
        float sc2 = art.h / (float)a->ref.img.h;
        if (sc2 < sc) sc = sc2;
        float dw = (float)a->ref.img.w * sc, dh = (float)a->ref.img.h * sc;
        float ox = art.x + (art.w - dw) * 0.5f;
        float oy = art.y + (art.h - dh) * 0.5f;
        GfxImage gi;
        gi.w = a->ref.img.w;
        gi.h = a->ref.img.h;
        gi.rgba = a->ref.img.rgba;
        ui_image(u, &gi, ox, oy, dw, dh);
        ui_rrect_outline(u, ui_rect(ox, oy, dw, dh), 2.0f, 1.0f,
                         ui_alpha(C_PAPER, 0.35f));
        draw_people_boxes(a, ox, oy, dw, dh);
        if (g_ret_on && g_ret_photo[0] && !path_equals(g_ret_photo, a->ref.path)) g_ret_on = false;
        if (g_ret_on) draw_reticula2d(a, ox, oy, dw, dh);
        if (g_pose_on && g_pose_photo[0] && !path_equals(g_pose_photo, a->ref.path)) g_pose_on = false;
        if (g_pose_on) draw_pose_t3(a, ox, oy, dw, dh);
        if (g_rc_on && g_rc_photo[0] && !path_equals(g_rc_photo, a->ref.path)) g_rc_on = false;
        if (g_rc_on) draw_reticula_c(a, ox, oy, dw, dh);
        if (g_medida_on && g_medida_photo[0] && !path_equals(g_medida_photo, a->ref.path)) g_medida_on = false;
        if (g_medida_on) draw_medida_triangulos_c(a, ox, oy, dw, dh);
        if (g_inf_ready && g_inf_photo[0] && !path_equals(g_inf_photo, a->ref.path)) g_inf_ready = 0;
        if (g_apply_ready && g_apply_photo[0] && !path_equals(g_apply_photo, a->ref.path)) g_apply_ready = 0;
        if (g_refina_ready && g_refina_photo[0] && !path_equals(g_refina_photo, a->ref.path)) g_refina_ready = 0;
        draw_skeleton(a, art, ox, oy, dw, dh);
        float label_y = art.y + 10;
        if (g_ret_on) {
            ui_text(u, art.x + 12, label_y, 10.5f, FONT_SEMIBOLD, C_TEXT,
                    "Retícula 2D: %d puntos de foto · %d nodos T3 · %d vectores",
                    g_ret_obs_vn, g_ret_t3_vn, g_ret_disp_n);
            label_y += 16;
        }
        if (g_pose_on) {
            /* La pose mostrada solo se etiqueta como alineada si el solver la
             * aceptó. g_pose.ok es el veredicto real; g_pose_rc.ok no sirve
             * porque g_pose_rc queda invalidada/obsoleta tras la ruta 2D. */
            if (!g_pose.ok)
                ui_text(u, art.x + 12, label_y, 10.5f, FONT_SEMIBOLD, C_BAD,
                        "T3 NO alineado (%s): error medio %.2f px · máximo %.2f px",
                        g_pose_is_3d ? "3D" : "2D", g_pose_rms, g_pose_max);
            else if (g_preview_ready && g_preview_dirty)
                ui_text(u, art.x + 12, label_y, 10.5f, FONT_SEMIBOLD, C_ACCENT,
                        "T3 vista previa (no aplicada): error medio %.2f px · máximo %.2f px",
                        g_pose_rms, g_pose_max);
            else
                ui_text(u, art.x + 12, label_y, 10.5f, FONT_SEMIBOLD, C_TEXT,
                        "T3 alineado (%s): error medio %.2f px · máximo %.2f px",
                        g_pose_is_3d ? "3D" : "2D", g_pose_rms, g_pose_max);
            label_y += 16;
        }
        if (g_rc_on) {
            ui_text(u, art.x + 12, label_y, 10.5f, FONT_SEMIBOLD, C_TEXT,
                    "Retícula observada: %d vértices · %d triángulos · contorno %.2f px",
                    g_reticula.n_obs_verts, g_reticula.n_obs_tris, g_reticula.err_obs_to_t3_px);
            label_y += 16;
        }
        if (g_medida_on) {
            ui_text(u, art.x + 12, label_y, 10.5f, FONT_SEMIBOLD, C_TEXT,
                    "Medición: %d/%d triángulos evaluables · contorno %.2f px · inversiones %d",
                    g_medida.n_obs_eval, g_medida.n_obs_tris,
                    g_medida.t3_boundary_disp_mean_px, g_medida.n_obs_flips);
        }

        /* Arrastre de articulaciones. */
        if (u->just_down && ui_hit(u, art)) {
            int best = -1;
            float bd = 20.0f * 20.0f;
            for (int i = 0; i < PH_COUNT; i++) {
                float jx = ox + a->ref.joint[i][0] * dw;
                float jy = oy + a->ref.joint[i][1] * dh;
                float d = (jx - u->mx) * (jx - u->mx) +
                          (jy - u->my) * (jy - u->my);
                if (d < bd) {
                    bd = d;
                    best = i;
                }
            }
            if (best >= 0) {
                a->ref.drag = best;
                u->active = 22000 + best;
            }
        }
        if (a->ref.drag >= 0 && u->down && u->active == 22000 + a->ref.drag) {
            float jx = (u->mx - ox) / (dw > 1 ? dw : 1);
            float jy = (u->my - oy) / (dh > 1 ? dh : 1);
            jx = jx < 0 ? 0 : (jx > 1 ? 1 : jx);
            jy = jy < 0 ? 0 : (jy > 1 ? 1 : jy);
            a->ref.joint[a->ref.drag][0] = jx;
            a->ref.joint[a->ref.drag][1] = jy;
            if (a->ref.person >= 0 && a->ref.person < a->ref.npeople)
                memcpy(a->ref.people[a->ref.person].joint, a->ref.joint,
                       sizeof(a->ref.joint));
            photo_analyze(&a->ref);
        }
        if (!u->down) a->ref.drag = -1;

        if (a->ref.drag >= 0) {
            ui_text(u, art.x + 12, art.y + art.h - 24, 10.5f, FONT_SEMIBOLD,
                    C_ACCENT, "Moviendo: %s", joint_names[a->ref.drag]);
        } else {
            ui_text(u, art.x + 12, art.y + art.h - 24, 10.0f, FONT_REGULAR,
                    0x2A211CAAu, "Arrastra los 15 puntos · rueda para recorrer el panel");
        }
    } else {
        float block_y = art.y + (art.h - 146.0f) * 0.5f;
        if (block_y < art.y + 18.0f) block_y = art.y + 18.0f;
        ui_text_w(u, art.x, block_y, art.w, 17.0f, FONT_SEMIBOLD, C_TEXT, 1,
                  "Aún no hay foto");
        ui_text_w(u, art.x, block_y + 30, art.w, 11.5f, FONT_REGULAR, C_MUTED, 1,
                  "Elige una foto donde se vea el cuerpo para empezar.");
        float bw = 220.0f, bh = 46.0f;
        if (ui_button(u, ui_rect(art.x + (art.w - bw) * 0.5f, block_y + 64, bw, bh),
                      UI_ID, "Elegir foto", BTN_PRIMARY)) {
            (void)photo_choose(a);
        }
        ui_text_w(u, art.x, block_y + 124, art.w, 10.0f, FONT_REGULAR, C_DIM, 1,
                  "JPG, PNG o BMP · después pulsa «Medir esta foto»");
    }
    photo_panel_flow(a, panel);
}

/* Sonda de solo lectura para builds de prueba: no modifica estado. */
#ifdef TRAZO_TESTS
static uint64_t photo_test_fnv(uint64_t h, const void *p, size_t n) {
    const unsigned char *b = (const unsigned char *)p;
    for (size_t i = 0; i < n; ++i) {
        h ^= (uint64_t)b[i];
        h *= 1099511628211ULL;
    }
    return h;
}

void scr_photo_preview_test_hashes(uint64_t *motor_hash, uint64_t *ret_hash,
                                   uint64_t *prev_hash, int *ready, int *dirty,
                                   int *changed) {
    uint64_t mh = 1469598103934665603ULL;
    uint64_t rh = 1469598103934665603ULL;
    uint64_t ph = 1469598103934665603ULL;
    if (g_motor.key_values && g_motor.n_keys > 0)
        mh = photo_test_fnv(mh, g_motor.key_values,
                            (size_t)g_motor.n_keys * sizeof(float));
    if (g_rc_ready && g_reticula.obs_vx && g_reticula.obs_vy) {
        rh = photo_test_fnv(rh, &g_reticula.n_obs_verts, sizeof(int));
        rh = photo_test_fnv(rh, g_reticula.obs_vx,
                            (size_t)g_reticula.n_obs_verts * sizeof(float));
        rh = photo_test_fnv(rh, g_reticula.obs_vy,
                            (size_t)g_reticula.n_obs_verts * sizeof(float));
    }
    if (g_preview_ready)
        ph = photo_test_fnv(ph, g_preview_keys,
                            (size_t)g_motor.n_keys * sizeof(float));
    if (motor_hash) *motor_hash = mh;
    if (ret_hash) *ret_hash = rh;
    if (prev_hash) *prev_hash = ph;
    if (ready) *ready = g_preview_ready;
    if (dirty) *dirty = g_preview_dirty;
    if (changed) *changed = photo_preview_changed_count();
}
#endif

/* Diagnóstico del estado final IoU ~0.760: desglose de área B/T3 por bandas
 * de y y sensibilidad jac_rms de las 96 claves del .bin. Solo lectura:
 * no modifica g_motor, g_pose_rc ni g_reticula. */
void trazo_photo_debug_dump_076(void) {
    if (!g_motor_ready || !g_pose_rc_valid || !g_rc_ready || !g_motor.key_values) {
        fprintf(stderr, "DIAG076_UNAVAILABLE motor=%d pose_rc=%d rc=%d\n",
                g_motor_ready, g_pose_rc_valid, g_rc_ready);
        return;
    }
    int w = g_reticula.w, h = g_reticula.h;
    size_t n = (size_t)w * (size_t)h;
    uint8_t *t3sil = (uint8_t *)calloc(n, 1);
    if (!t3sil) return;
    if (!motor_t3_render_silhouette(&g_motor, &g_pose_rc, w, h, t3sil, NULL)) {
        free(t3sil);
        fprintf(stderr, "DIAG076_SIL_FAIL\n");
        return;
    }
    const int y0s[3] = { 0, 100, 500 };
    const int y1s[3] = { 100, 500, h };
    FILE *fb = fopen("build/diag_076_bandas.csv", "wb");
    if (fb) fprintf(fb, "band,y0,y1,B,T3,inter,B_out_T3,T3_extra,B_out_pct,T3_extra_pct,IoU\n");
    int gB = 0, gT = 0, gI = 0;
    for (int b = 0; b < 3; ++b) {
        int ya = y0s[b], yb = y1s[b];
        if (ya >= h) { ya = h; yb = h; }
        if (yb > h) yb = h;
        int B = 0, T = 0, I = 0, B_out = 0, T_extra = 0;
        for (int y = ya; y < yb; ++y) {
            for (int x = 0; x < w; ++x) {
                size_t i = (size_t)y * (size_t)w + (size_t)x;
                int bm = g_reticula.mask ? (g_reticula.mask[i] ? 1 : 0) : 0;
                int tm = t3sil[i] ? 1 : 0;
                B += bm; T += tm;
                if (bm && tm) I++;
                else if (bm && !tm) B_out++;
                else if (!bm && tm) T_extra++;
            }
        }
        gB += B; gT += T; gI += I;
        int uni = B + T - I;
        double iou = uni > 0 ? (double)I / (double)uni : 0.0;
        double bpct = B > 0 ? 100.0 * (double)B_out / (double)B : 0.0;
        double tpct = T > 0 ? 100.0 * (double)T_extra / (double)T : 0.0;
        printf("DIAG076_BAND y=%d..%d B=%d T3=%d inter=%d B_out_T3=%d T3_extra=%d "
               "B_out_pct=%.2f T3_extra_pct=%.2f IoU=%.4f\n",
               ya, yb, B, T, I, B_out, T_extra, bpct, tpct, iou);
        if (fb) fprintf(fb, "%d,%d,%d,%d,%d,%d,%d,%d,%.2f,%.2f,%.4f\n",
                        b, ya, yb, B, T, I, B_out, T_extra, bpct, tpct, iou);
    }
    if (fb) fclose(fb);
    {
        int uni = gB + gT - gI;
        double iou = uni > 0 ? (double)gI / (double)uni : 0.0;
        printf("DIAG076_GLOBAL B=%d T3=%d inter=%d B_out_T3=%d T3_extra=%d IoU=%.6f "
               "reticle_mask_iou=%.6f pose_rms=%.6f coverage=%.6f "
               "mask_pixels=%d shadow_rescued=%d\n",
               gB, gT, gI, gB - gI, gT - gI, iou,
               (double)g_reticula.mask_iou, (double)g_pose_rc.rms_px,
               (double)g_reticula.obs_covered_ratio,
               g_reticula.mask_pixels, g_reticula.shadow_rescued);
    }
    free(t3sil);

    float *jac = (float *)calloc(g_motor.n_keys ? (size_t)g_motor.n_keys : 1, sizeof(float));
    if (!jac) return;
    int pairs = 0;
    int nk = motor_inferencia_morfos_key_sensitivity(&g_motor, &g_pose_rc, &g_reticula,
                                                     MINF_BODY_SECTION_MASK, 45.0f, 1,
                                                     jac, (int)g_motor.n_keys, &pairs);
    printf("DIAG076_SENS nkeys=%d pairs=%d\n", nk, pairs);
    FILE *fs = fopen("build/diag_076_sensibilidad.csv", "wb");
    if (fs) fprintf(fs, "index,name,jac_rms,group,excluded\n");
    for (uint32_t i = 0; i < g_motor.n_keys; ++i) {
        const char *name = g_motor.key_names ? (const char *)g_motor.key_names[i] : "";
        int excluded = (strstr(name, "$md-$as") || strstr(name, "$md-$ca") ||
                        strstr(name, "$md-$af")) ? 1 : 0;
        const char *group = "other";
        if (i == 0) group = "basis";
        else if (strncmp(name, "measure-", 8) == 0) group = "measure";
        else if (strncmp(name, "l-", 2) == 0 || strncmp(name, "r-", 2) == 0) group = "lr";
        else if (strncmp(name, "trazo_", 6) == 0) group = "trazo";
        else if (strncmp(name, "$md-", 4) == 0) group = "md";
        if (fs) fprintf(fs, "%u,%s,%.6f,%s,%d\n", i, name,
                        i < (uint32_t)nk ? (double)jac[i] : 0.0, group, excluded);
    }
    if (fs) fclose(fs);
    free(jac);

    if (g_silueta_ready) {
        printf("DIAG_SIL_PROP status=%d reason=%s n_verts=%d n_anchors=%d "
               "n_pairs=%d n_excess=%d include_head=%d iou=%.6f rms_before=%.6f "
               "rms_est=%.6f d3_mean_m=%.8f d3_max_m=%.8f\n",
               g_silueta.status, g_silueta.reason, g_silueta.n_verts,
               g_silueta.n_anchors, g_silueta.n_pairs_used,
               g_silueta.n_excess_anchors,
               g_silueta.include_head, (double)g_silueta.input_iou,
               (double)g_silueta.contour_rms_before_px,
               (double)g_silueta.contour_rms_est_px,
               (double)g_silueta.d3_mean_m, (double)g_silueta.d3_max_m);
    }
    if (g_apply_silueta_ready) {
        printf("DIAG_SIL_APPLY applied=%d rolled_back=%d iou=%.6f->%.6f "
               "cov=%.6f->%.6f rms=%.6f->%.6f flips=%d bad=%d invalid=%d "
               "reason=%s\n",
               g_apply_silueta.applied, g_apply_silueta.rolled_back,
               (double)g_apply_silueta.iou_before,
               (double)g_apply_silueta.iou_after,
               (double)g_apply_silueta.coverage_before,
               (double)g_apply_silueta.coverage_after,
               (double)g_apply_silueta.contour_rms_before_px,
               (double)g_apply_silueta.contour_rms_after_px,
               g_apply_silueta.n_obs_flips, g_apply_silueta.n_bad_geom,
               g_apply_silueta.n_invalid_inputs, g_apply_silueta.reason);
    }
}
