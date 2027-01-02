/**
 * @file motor_refina_pose.h
 * @brief Refinamiento de pose/cámara usando contorno de la retícula.
 *
 * ESTADO (2026-12-31): prototipo C. Construye la retícula con la pose actual,
 * filtra correspondencias ocultas con el z-buffer T3, usa sigmas robustos
 * separados de contorno y superficie, prueba pasos con backtracking rígido y
 * repite tras reconstruir la retícula. Mantiene copia de la pose original:
 * exige pose.ok y solo admite una salida con cobertura en mejora si el único
 * fallo de la retícula es la cobertura y el IoU de silueta ya cumple.
 *
 * PENDIENTE: máscara/visibilidad reales. El peso de contorno 18 con seis
 * rondas pasó un caso sintético; ambos son provisionales y no están validados
 * en holdout ni en fotos reales. No sustituye CP2 ni la revisión del usuario.
 */
#ifndef MOTOR_REFINA_POSE_H
#define MOTOR_REFINA_POSE_H

#include "motor_t3.h"
#include "motor_reticula.h"

typedef struct {
    int rounds_requested;
    int rounds_done;
    int kept;                    /* 1 si la pose de salida es la refinada */
    int n_corr_last;             /* correspondencias T3→observado de la última ronda */
    int n_occluded_filtered;     /* correspondencias descartadas por oclusión (z-buffer) */
    int pose_ok_before, pose_ok_after;
    float iou_before, iou_after;
    float iou_best;              /* mejor IoU candidato evaluado, aunque se revierta */
    float coverage_before, coverage_after;
    float rms_before, rms_after;
    float quality_before, quality_after;
    float depth_before, depth_after;
    char reason[160];
} MotorRefinaPoseResultado;

/** Refina pose con la retícula construida desde rgba y joints_px. Si no hay
 *  mejora suficiente o la puerta de pose/retícula no pasa, deja pose intacta y
 *  devuelve kept=0. rounds<=0 usa seis rondas. Devuelve 1 si pudo evaluar el
 *  proceso (aunque haya hecho rollback), 0 si la entrada o la retícula fallan. */
int motor_refina_pose_reticula(const MotorT3 *m, MotorT3Pose *pose,
                               const uint8_t *rgba, int w, int h,
                               const float joints_px[MOTOR_T3_NJOINTS][2],
                               int rounds, MotorRefinaPoseResultado *out,
                               const MotorRegistroReticula *reg);

/** Prueba sintética: imagen T3 con cámara 3D, articulaciones corrompidas y
 *  silueta verdadera; comprueba que el refiner mejora y no rompe la puerta. */
int motor_refina_pose_autotest(const char *model_path);

#endif /* MOTOR_REFINA_POSE_H */
