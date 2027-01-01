/**
 * @file motor_ajuste_silueta.h
 * @brief Ajuste fino de silueta por difusión Laplaciana cotangente en C.
 *
 * Pieza experimental posterior a complexion/refiner/complexion_fine. Calcula
 * una propuesta de desplazamiento residual en espacio de reposo a partir de los
 * pares de contorno T3->observado (MotorPair type 1), difunde el desplazamiento
 * hacia el interior con pesos cotangente y valida la aplicación reconstruyendo
 * la retícula y la medida. No escribe el .bin ni el .blend: TODO es memoria.
 *
 * ESTADO: prototipo de diagnóstico. La formación de la propuesta es explícita;
 * la app no la auto-aplica. Un IoU alto en una foto no valida T3 ni R1-R6/R7.
 */
#ifndef MOTOR_AJUSTE_SILUETA_H
#define MOTOR_AJUSTE_SILUETA_H

#include <stdint.h>
#include "motor_t3.h"
#include "motor_reticula.h"

#ifdef __cplusplus
extern "C" {
#endif

#define MAS_SCHEMA_VERSION "trazo.ajuste_silueta_c/1"
#define MAS_MAX_STEP_PX 24.0f
#define MAS_LAPLACE_ITERS 28
#define MAS_ANCHOR_BETA 0.65f
#define MAS_MIN_IOU_ENTRY 0.70f

typedef struct MotorAjusteSilueta {
    int status;                   /* 1 propuesta lista, 0 abstención, -1 error */
    char reason[128];
    int n_anchors;                /* vértices de contorno T3 con objetivo válido */
    int n_pairs_used;             /* pares type 1 usados para el objetivo */
    int n_excess_anchors;         /* vértices T3 fuera de B empujados al contorno */
    int n_verts;                  /* m->n_kept */
    int include_head;             /* 1 si la sección CABEZA entra en el ajuste */
    float input_iou;              /* r->mask_iou al construir la propuesta */
    float contour_rms_before_px;  /* error de contorno de los pares usados */
    float contour_rms_est_px;     /* estimación tras aplicar (informativa) */
    float d3_mean_m;              /* desplazamiento 3D medio de la propuesta (m) */
    float d3_max_m;               /* desplazamiento 3D máximo de la propuesta (m) */
    float *proposed_offsets;      /* [n_kept * 3] delta en espacio de reposo (m) */
} MotorAjusteSilueta;

typedef struct MotorAjusteSiluetaApplyResult {
    int applied;                  /* 1 si se aceptó en memoria, 0 si rollback */
    int rolled_back;
    float iou_before;
    float iou_after;
    float coverage_before;
    float coverage_after;
    float contour_rms_before_px;
    float contour_rms_after_px;
    int n_obs_flips;              /* geometría observada tras aplicar */
    int n_bad_geom;
    int n_invalid_inputs;
    char reason[128];
} MotorAjusteSiluetaApplyResult;

/** Calcula una propuesta de deformación Laplaciana suave (cotangente) guiada
 *  por los pares de contorno type==1 de la retícula. No modifica m. */
int motor_ajuste_silueta_build(MotorAjusteSilueta *out,
                               const MotorT3 *m,
                               const MotorT3Pose *pose,
                               const MotorReticula *r,
                               int include_head);

/** Libera proposed_offsets y deja out a cero. */
void motor_ajuste_silueta_free(MotorAjusteSilueta *out);

/** Aplica proposed_offsets sobre m->vert_offsets (delta incremental),
 *  reconstruye la retícula y la medida, y exige subida de IoU, bajada de error
 *  de contorno, cobertura sin caída >0.02 y cero flips/geometría/inputs
 *  inválidos. Si falla, revierte exactamente al estado anterior. */
int motor_ajuste_silueta_apply_validate(MotorAjusteSiluetaApplyResult *res,
                                        MotorT3 *m,
                                        const MotorT3Pose *pose,
                                        const MotorAjusteSilueta *prop,
                                        const MotorReticula *r_before,
                                        const uint8_t *img, int w, int h,
                                        const float joints[MOTOR_T3_NJOINTS][2],
                                        float min_iou_gain);

/** Autotest sintético: identidad, mejora conocida y rollback. */
int motor_ajuste_silueta_autotest(const char *model_path);

#ifdef __cplusplus
}
#endif

#endif /* MOTOR_AJUSTE_SILUETA_H */
