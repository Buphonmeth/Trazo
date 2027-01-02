/**
 * @file motor_reticula.h
 * @brief Retícula observada, máscara C y correspondencias con T3.
 *
 * ESTADO (2026-12-30, integración de la versión entregada en escritorio):
 * pieza 3 del motor. Máscara clásica sin IA (alfa o bandas laterales +
 * componente), retícula con contorno/rejilla/articulaciones, Delaunay propia,
 * correspondencias con baricéntricas y rasterizado T3 frontal en punto fijo.
 *
 * CONVENCIONES:
 *   - t3_idx: tipo 1/4 = vértice T3; tipo 3 = triángulo T3; tipo 0 = articulación;
 *     tipo 2 = -1. w0/w1/w2 son baricéntricas del tipo 3 (1,0,0 en los demás).
 *   - 2D en px de trabajo (w x h); los errores de contorno/superficie se miden
 *     contra el vecino más cercano, no son error de forma.
 *   - Los triángulos T3 se seleccionan frontales en encuadre; no se descartan
 *     los ocluidos.
 *
 * CALIDAD (provisional): la cobertura de la superficie observada se usa como
 * mínimo de seguridad; el 85 % se probó y rechazaba una dosis sintética válida
 * (79,8 %), por eso queda 75 %. Además `mask_iou` compara la máscara observada
 * con la silueta T3 renderizada y exige 0,91. Los dos cortes son provisionales,
 * se calibraron en el banco sintético y no constituyen un gate CP2 aprobado.
 *
 * PENDIENTE: máscara robusta tipo GrabCut/fondo complejo, oclusión real,
 * calibración de cobertura con varias poses/vistas, inferencia de
 * desplazamientos 3D y dosis, rerender/validación/rollback y clic real.
 */
#ifndef MOTOR_RETICULA_H
#define MOTOR_RETICULA_H

#include <stdint.h>
#include "motor_t3.h"

#ifdef __cplusplus
extern "C" {
#endif

#define MRET_SECTIONS 17
#define MRET_VIEWS 6
#define MOTOR_RETICULA_MIN_COVERAGE 0.75f
/* Corte provisional de silueta global; se eligió sobre train del banco
 * pose_bench_R1 y se comprobó en holdout. No es un gate CP2 aprobado. */
#define MOTOR_RETICULA_MIN_IOU 0.91f
/* Vista frontal estricta: cam_forward.y (unidad) dentro de ~10° del frente. */
#define MRET_FRONT_VIEW_MIN_FY 0.9848f

/* Máscara de superficie de la retícula T3. En T3 el frente es -Y. */
enum {
    RET_FRONT  = 1u << 0,
    RET_BACK   = 1u << 1,
    RET_TOP    = 1u << 2,
    RET_BOTTOM = 1u << 3,
    RET_LEFT   = 1u << 4,
    RET_RIGHT  = 1u << 5
};
#define MRET_FRONT_ALLOWED_MASK (RET_FRONT | RET_LEFT | RET_RIGHT)

enum {
    MRET_PAIR_JOINT     = 0,  /* articulacion manual -> articulacion T3 */
    MRET_PAIR_T3_TO_OBS = 1,  /* contorno T3 -> contorno observado */
    MRET_PAIR_OBS_TO_T3 = 2,  /* contorno observado -> contorno T3 */
    MRET_PAIR_OBS_SURF  = 3,  /* vertice observado -> triangulo T3 visible */
    MRET_PAIR_OBS_VERT  = 4   /* vertice observado (fuera de T3) -> vertice T3 cercano */
};

typedef struct {
    int type;  /* 0..4 según el enum de abajo */
    int obs_idx;
    int t3_idx; /* ver convención de t3_idx en el encabezado */
    float ox, oy;
    float tx, ty;
    float err_px;
    /* Objetivo suavizado solo para los pares tipo 1 de la INFERENCIA
     * (contorno observado trazado con Moore + Taubin). ox/oy/err_px conservan
     * el píxel original para el refinador de pose, que así no cambia. */
    float sox, soy, serr_px;
    int has_smooth;
    float w0, w1, w2; /* baricentricas en triangulo T3 (tipo 3; 1,0,0 en otros) */
    int section_obs;
    int section_t3;
} MotorPair;

typedef struct {
    int w, h;
    uint8_t *mask;
    int mask_pixels;
    int shadow_rescued;       /**< píxeles añadidos por el rescate de sombra */

    int n_obs_verts;
    float *obs_vx;
    float *obs_vy;
    int *obs_v_section;
    uint8_t *obs_v_outer;
    uint8_t *obs_v_covered;
    float *obs_v_surf_err;
    float *obs_v_t3_gap;

    int n_obs_tris;
    int32_t *obs_tris;
    int *obs_t_section;

    int n_pairs;
    int cap_pairs;
    MotorPair *pairs;

    float err_joints_px;
    float err_t3_to_obs_px;
    float err_obs_to_t3_px;
    float err_obs_surf_px;
    float err_obs_vert_px;
    float obs_covered_ratio;
    float mask_iou;           /**< IoU máscara observada vs silueta T3 renderizada */

    int edt_used_contour;
    int edt_used_verts;
    int edt_ok;
    int view_filter_active;   /**< filtro frontal estricto aplicado en este build */
} MotorReticula;

const char *motor_reticula_section_name(int sec);
int motor_reticula_section_of(float px, float py, const float joints_px[MOTOR_T3_NJOINTS][2]);

int motor_reticula_build(MotorReticula *r,
                         const uint8_t *rgba, int w, int h,
                         const float joints_px[MOTOR_T3_NJOINTS][2],
                         const MotorT3 *m,
                         const MotorT3Pose *pose);

void motor_reticula_free(MotorReticula *r);

int motor_reticula_write(const MotorReticula *r, const char *dir);

/** Registra las máscaras v3 que usará motor_reticula_build. El filtro frontal
 *  actual comprueba los vértices de destino (tipos 1/4) y los tres vértices del
 *  triángulo (tipo 3); view_mask_tris queda disponible para el cotejo por
 *  triángulo. Los punteros son de solo lectura y deben seguir vivos mientras se
 *  construyan retículas. */
void motor_reticula_set_view_filter(const uint8_t *view_mask_nodes, uint32_t n_nodes,
                                    const uint8_t *view_mask_tris, uint32_t n_tris);
/** Desactiva el filtro de vistas hasta una nueva carga del registro. */
void motor_reticula_clear_view_filter(void);

/** Comprueba la cobertura provisional de la retícula. Devuelve 1 si es
 *  suficiente; si no, escribe el motivo en reason. No sustituye a CP2. */
int motor_reticula_quality_ok(const MotorReticula *r, char *reason, int reason_cap);

int motor_reticula_autotest(char *msg, int msg_cap);

#ifdef __cplusplus
}
#endif

#endif /* MOTOR_RETICULA_H */
