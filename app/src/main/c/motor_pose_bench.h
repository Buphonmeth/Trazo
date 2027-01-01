/**
 * @file motor_pose_bench.h
 * @brief Banco sintético de pose/cámara con verdad conocida para el motor C.
 *
 * ESTADO (2026-12-30): instrumento de validación, no una capacidad de usuario.
 * Genera casos desde el mismo binario T3, con cámara 3D, rotaciones de huesos,
 * 15 articulaciones, ruido, corrupción y máscara de verdad. Sirve para calibrar
 * la puerta y comparar solvers; no valida una foto real ni sustituye CP2.
 *
 * El banco ya se usó para fijar provisionalmente el IoU de silueta 0,91.
 * PENDIENTE: validar más poses/cámaras, añadir el término de silueta al
 * refinamiento de pose y comprobar con fotos reales positivas.
 */
#ifndef MOTOR_POSE_BENCH_H
#define MOTOR_POSE_BENCH_H

/** Ejecuta el banco de 48 casos y escribe la evidencia en
 *  docs/references/motor_proporciones/t3_rgb_v2/pose_bench_R1.
 *  Devuelve 1 si se cumplen las comprobaciones de integridad. */
int motor_pose_bench_autotest(const char *model_path);

#endif /* MOTOR_POSE_BENCH_H */
