/**
 * @file motor_inferencia_morfos.h
 * @brief Inferencia regularizada de dos dosis de pierna sobre shape keys (C).
 *
 * ESTADO (2026-12-31): prototipo CP4 acotado a dos claves de pierna
 * (`measure-thigh-circ-incr` y `measure-calf-incr`). Se añade un solver
 * extendido por secciones/error/IoU y un modo complexión multi-parte con
 * claves reales de tronco y piernas. Produce una PROPUESTA; apply_validate
 * puede aplicarla en memoria, reconstruir la retícula y revertir si no mejora;
 * NO guarda el blend, no exporta, no hace rerender externo ni validación CP6.
 *
 * Entrada: modelo T3 con sus valores actuales, pose/cámara y retícula observada
 * con pares de contorno T3->observado (tipo 1). El solver ajusta las dos claves
 * dentro de [0,1] minimizando el error 2D de esos vértices de contorno con
 * ridge y cajas. La evaluación es lineal en las claves antes del skinning, así
 * que el Jacobiano por diferencias finitas es local y exacto para esas claves.
 *
 * LÍMITES: una vista frontal; no infiere los 92 morphs; no resuelve la
 * profundidad de forma independiente (la impone la base de shape keys); la pose
 * debe tener calidad aceptada y RMS <= 15 px provisional. El modo complexión
 * acepta una entrada hipotética desde IoU 0,52 solo si pose.ok y cobertura
 * pasan; sigue siendo un gate provisional y no aprobado. Hay abstención si no
 * mejora.
 */
#ifndef MOTOR_INFERENCIA_MORFOS_H
#define MOTOR_INFERENCIA_MORFOS_H

#include "motor_t3.h"
#include "motor_reticula.h"

#define MINF_MAX_KEYS 32
#define MINF_POSE_RMS_LIMIT 15.0f
#define MINF_MIN_PAIRS 12
#define MINF_LAMBDA_DEFAULT 0.01f
#define MINF_LEG_SECTION_MASK ((1u << 11) | (1u << 12) | (1u << 13) | (1u << 14))
#define MINF_BODY_SECTION_MASK 0x7FFEu
#define MINF_MIN_COVERAGE MOTOR_RETICULA_MIN_COVERAGE
#define MINF_MIN_COMPLEXION_IOU 0.52f
/* Fase 4B: alpha_depth calibrado en el cierre experimental; no modifica lambda base. */
#define MINF_ALPHA_DEPTH_DEFAULT 0.5f
#define MINF_DEPTH_EPS 1e-12

enum {
    MINF_DEPTH_AXIS_X = 0,
    MINF_DEPTH_AXIS_Y = 1
};

typedef struct MotorInferenciaMorfos {
    int n_keys;
    int key_index[MINF_MAX_KEYS];
    char key_name[MINF_MAX_KEYS][64];
    float current[MINF_MAX_KEYS];
    float proposed[MINF_MAX_KEYS];
    float delta[MINF_MAX_KEYS];
    float lo[MINF_MAX_KEYS], hi[MINF_MAX_KEYS];
    int at_bound[MINF_MAX_KEYS];      /* -1 límite bajo, +1 alto, 0 interior */
    float jac_rms[MINF_MAX_KEYS];     /* norma RMS de la columna (px/unidad) */
    float diag_ratio;                 /* max(diag H)/min(diag H), diagnóstico */
    float lambda;
    uint32_t section_mask;            /* secciones de contorno usadas */
    float max_err_px;                 /* umbral máximo de error por par */
    float min_entry_iou;              /* umbral de IoU de entrada usado */
    float min_improve_pct;            /* mejora mínima exigida a la propuesta */
    int use_smooth_contour;           /* 1 = pares type 1 con objetivo Taubin */
    int n_constraints;                /* pares tipo 1 usados */
    int status;                       /* 1 propuesta, 0 abstención, -1 error */
    char reason[160];                 /* motivo de abstención/error o "propuesta" */
    float pose_rms_px;
    int pose_ok;                      /* veredicto de calidad de la pose usada */
    float pose_quality;               /* calidad provisional de la pose */
    float reticle_coverage;           /* cobertura observada de la retícula */
    float reticle_mask_iou;           /* IoU máscara observada/silueta T3 */
    float mask_iou_vis;               /* IoU observado/silueta T3 visible (diagnóstico) */
    uint8_t occluded_side;            /* 0, MRET_VIEW_IZQUIERDA o MRET_VIEW_DERECHA */
    int inferred_by_symmetry;         /* 1 si el lado oculto se apoya en simetría L/R */
    float sym_delta_max;              /* máxima |w_L - w_R| propuesta en pares simétricos */
    char pose_reject[96];             /* motivo de rechazo de la pose, si lo hay */
    float contour_rms_before_px;
    float contour_rms_after_px;
    float improvement_pct;
    float contour_rms_unweighted_before_px;
    float contour_rms_unweighted_after_px;
    float contour_rms_weighted_before_px;
    float contour_rms_weighted_after_px;
    float improvement_weighted_pct;
    int directional_weight_enabled;   /* Fase 4A: peso por dirección de error */
    float alpha_depth;                /* Fase 4B: escala del freno de profundidad */
    int depth_regularization_enabled; /* 1 si alpha_depth > 0 */
    int depth_hidden_axis;            /* MINF_DEPTH_AXIS_X o MINF_DEPTH_AXIS_Y */
    float rho_depth[MINF_MAX_KEYS];   /* relación profundidad oculta / plano visible */
    float depth_penalty_diag[MINF_MAX_KEYS]; /* lambda * alpha_depth * rho_depth */
    float d3_mean_m, d3_max_m;        /* desplazamiento 3D medio/máximo */
} MotorInferenciaMorfos;

typedef struct MotorInferenciaApplyResult {
    int applied;                  /* 1 si se conservaron los cambios, 0 si hubo rollback/no-op */
    int rolled_back;              /* 1 si se revirtió por regresión al re-evaluar retícula */
    float reticle_rms_before_px;  /* RMS de contorno en r_before */
    float reticle_rms_after_px;   /* RMS de contorno tras aplicar y reconstruir retícula */
    float net_improvement_pct;
    float reticle_iou_before;     /* mask_iou antes */
    float reticle_iou_after;      /* mask_iou después */
    char reason[128];
} MotorInferenciaApplyResult;

/** Busca una shape key por nombre exacto; devuelve -1 si no existe. */
int motor_inferencia_morfos_key(const MotorT3 *m, const char *name);

/** Solver general para las claves indicadas (máx. MINF_MAX_KEYS).
 *  Devuelve 1 si produjo un diagnóstico (propuesta o abstención) y 0 si la
 *  entrada es inválida. No modifica m, pose ni r. */
int motor_inferencia_morfos_build(MotorInferenciaMorfos *out,
                                  const MotorT3 *m,
                                  const MotorT3Pose *pose,
                                  const MotorReticula *r,
                                  const int *keys, int n_keys,
                                  const float *lo, const float *hi,
                                  float lambda);

/** Solver extendido: sección, error máximo y puerta de entrada configurables.
 *  min_entry_iou > 0 permite entrar cuando el único fallo de retícula es el
 *  IoU y este alcanza min_entry_iou, manteniendo pose.ok y cobertura.
 *  min_improve_pct fija la mejora mínima del contorno (<=0 usa 5.0). */
int motor_inferencia_morfos_build_ex(MotorInferenciaMorfos *out,
                                     const MotorT3 *m,
                                     const MotorT3Pose *pose,
                                     const MotorReticula *r,
                                     const int *keys, int n_keys,
                                     const float *lo, const float *hi,
                                     float lambda,
                                     uint32_t section_mask,
                                     float max_err_px,
                                     float min_entry_iou,
                                     float min_improve_pct);

/** Atajo CP4: muslo y pantorrilla, cajas [0,1], lambda 0.01. */
int motor_inferencia_morfos_default(MotorInferenciaMorfos *out,
                                    const MotorT3 *m,
                                    const MotorT3Pose *pose,
                                    const MotorReticula *r);

/** Ajuste de complexión multi-parte: busca claves reales de tronco, hombros,
 *  cadera y piernas con secciones 1..14, entrada desde IoU 0,52 y validación
 *  posterior de RMS +IoU. */
int motor_inferencia_morfos_complexion(MotorInferenciaMorfos *out,
                                       const MotorT3 *m,
                                       const MotorT3Pose *pose,
                                       const MotorReticula *r);

/** Segunda pasada fina de complexión: lambda 0.015, max_err 45 px, entrada
 *  IoU 0.70 y mejora mínima 2.0 %. Usa la misma búsqueda de claves measure-*. */
int motor_inferencia_morfos_complexion_fine(MotorInferenciaMorfos *out,
                                            const MotorT3 *m,
                                            const MotorT3Pose *pose,
                                            const MotorReticula *r);

/** Igual que complexion_fine, con alpha_depth explícito para calibración. */
int motor_inferencia_morfos_complexion_fine_alpha(MotorInferenciaMorfos *out,
                                                  const MotorT3 *m,
                                                  const MotorT3Pose *pose,
                                                  const MotorReticula *r,
                                                  float alpha_depth);

/** Escribe la propuesta/abstención en JSON y CSV dentro de dir. */
int motor_inferencia_morfos_write(const MotorInferenciaMorfos *out, const char *dir);

/** Aplica una propuesta aprobada (inf->status == 1) sobre m->key_values,
 *  reconstruye la retícula contra (img, w, h, joints) y revierte
 *  automáticamente si el error de contorno empeora o mejora menos de
 *  min_net_improvement_pct. Solo memoria: no guarda blend ni estado. */
int motor_inferencia_morfos_apply_validate(MotorInferenciaApplyResult *res,
    MotorT3 *m,
    const MotorT3Pose *pose,
    const MotorInferenciaMorfos *inf,
    const MotorReticula *r_before,
    const uint8_t *img, int w, int h,
    const float joints[MOTOR_T3_NJOINTS][2],
    float min_net_improvement_pct,
    const MotorRegistroReticula *reg);

/** Diagnóstico: jac_rms de todas las claves del modelo con el mismo conjunto
 *  de pares type 1 y pesos que usa el solver (section_mask, max_err_px,
 *  use_smooth_contour). Escribe hasta out_cap valores en out_jac (en el orden
 *  de m->key_names) y, si no es nulo, el número de pares usados en out_pairs.
 *  Devuelve el número de claves calculadas, o 0 si no hay pares suficientes. */
int motor_inferencia_morfos_key_sensitivity(const MotorT3 *m, const MotorT3Pose *pose,
                                            const MotorReticula *r,
                                            uint32_t section_mask, float max_err_px,
                                            int use_smooth_contour,
                                            float *out_jac, int out_cap,
                                            int *out_pairs);

/** Prueba sintética: identidad (deltas ~0) y dosis conocida de muslo/calf. */
int motor_inferencia_morfos_autotest(const char *model_path);

#endif /* MOTOR_INFERENCIA_MORFOS_H */
