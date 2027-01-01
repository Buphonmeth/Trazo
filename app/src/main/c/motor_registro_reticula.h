/**
 * @file motor_registro_reticula.h
 * @brief Registro anotado de la retícula del candidato actual, conectado al .bin.
 *
 * Carga el binario compacto generado por tools/trazo_registro_reticula_bin.py
 * desde la anotación actual del candidato: 13.380 nodos TV… con mundo/px/depth,
 * 17 secciones, 40.134 aristas y 26.756 triángulos. La versión 2 añade por nodo
 * su normal exterior, dirección principal, banderas de orientación y el índice
 * del vértice kept del T3 al que queda anclado. Verifica las posiciones contra
 * el .bin y puede evaluar los nodos con la pose y los morphs del modelo, de modo
 * que la retícula se mueve exactamente con sus vértices. Aplica las secciones
 * anotadas a los pares de MotorReticula (la inferencia de morfos usa
 * p->section_t3) y calcula las medidas geométricas R1–R6 de la retícula.
 *
 * Las medidas R1–R6 de retícula son geometría del candidato; NO son los
 * proxies validados ni activan measurement_fit/R7. Todo es de solo lectura
 * sobre el modelo.
 */
#ifndef MOTOR_REGISTRO_RETICULA_H
#define MOTOR_REGISTRO_RETICULA_H

#include <stdint.h>
#include "motor_t3.h"
#include "motor_reticula.h"

#define MREG_MAGIC "TRZREG1"
#define MREG_VERSION 2
#define MREG_HEADER_BYTES 292
#define MREG_SECTIONS 17
#define MREG_DIRECTIONS 6
#define MREG_DIR_THRESHOLD 0.35f
#define MREG_TOL_GEOM_M 0.0005f

/* Direcciones del modelo (no de la vista): -Y frontal, +Y trasero, +Z superior,
 * -Z inferior, -X lateral izquierdo de la vista frontal, +X lateral derecho. */
enum {
    MREG_DIR_FRONT = 1u << 0,
    MREG_DIR_BACK  = 1u << 1,
    MREG_DIR_UP    = 1u << 2,
    MREG_DIR_DOWN  = 1u << 3,
    MREG_DIR_LEFT  = 1u << 4,
    MREG_DIR_RIGHT = 1u << 5
};

enum {
    MREG_PRIMARY_FRONT = 0,
    MREG_PRIMARY_BACK,
    MREG_PRIMARY_UP,
    MREG_PRIMARY_DOWN,
    MREG_PRIMARY_LEFT,
    MREG_PRIMARY_RIGHT
};

typedef struct MotorRegistroReticula {
    int loaded;
    uint32_t version;
    uint32_t n_nodes, n_edges, n_tris, n_sections;
    char candidate_sha[65];
    char motor_bin_sha[65];
    char npz_sha[65];
    char annotation_json_sha[65];
    float *world;        /* [n_nodes*3] xyz mundo (m) */
    float *ref;          /* [n_nodes*3] px, py, depth_camera */
    uint8_t *section;    /* [n_nodes] 0..16 */
    uint8_t *primary;    /* [n_nodes] dirección dominante 0..5 */
    uint8_t *direction;  /* [n_nodes] máscara MREG_DIR_* */
    float *normal;       /* [n_nodes*3] normal exterior en mundo de reposo */
    uint32_t *anchor;    /* [n_nodes] índice de vértice kept del T3 */
    uint32_t *edges;     /* [n_edges*2] */
    uint32_t *tris;      /* [n_tris*3] */
} MotorRegistroReticula;

typedef struct MotorRegistroMedidas {
    int ok;
    int n_nodes, n_edges, n_tris, n_sections;
    float r1_bust_width_m;
    float r1_bust_depth_m;
    float r1_bust_projection_front_m;
    float r2_hip_width_m;
    float r2_hip_depth_m;
    float r2_glute_projection_back_m;
    float r3_thigh_width_left_m;
    float r3_thigh_width_right_m;
    float r3_calf_width_left_m;
    float r3_calf_width_right_m;
    float r4_waist_width_m;
    float r4_waist_depth_m;
    float r4_waist_over_hip_width;
    float r5_hip_over_bust_width;
    float r5_hip_over_thigh_width;
    float r5_hip_over_calf_width;
    float r6_cleft_reticula_m;
    float r6_cleft_apex_z_m;
    int r6_cleft_center_nodes;
    int r6_cleft_side_nodes;
    int n_section_nodes[MREG_SECTIONS];
    int n_primary[MREG_DIRECTIONS];
    int n_direction_flags[MREG_DIRECTIONS];
    int n_anchored_nodes;
} MotorRegistroMedidas;

int motor_registro_reticula_load(MotorRegistroReticula *reg, const char *path);
void motor_registro_reticula_free(MotorRegistroReticula *reg);
const char *motor_registro_reticula_dir_code(int dir);
const char *motor_registro_reticula_dir_label_es(int dir);
/** Verifica n_kept, anclas únicas y posiciones mundo contra motor_t3_eval_kept. */
int motor_registro_reticula_verificar_modelo(const MotorRegistroReticula *reg,
                                             const MotorT3 *m, float *out_max_err_m);
/** Evalúa el T3 con pose/morphs y devuelve cada nodo desde su vértice anclado. */
int motor_registro_reticula_eval_pose(const MotorRegistroReticula *reg,
                                      const MotorT3 *m, const MotorT3Pose *pose,
                                      const float *values, float *out_world);
/** Sustituye p->section_t3 por la sección anotada del nodo (pares type 1). Devuelve pares aplicados. */
int motor_registro_reticula_aplicar_secciones(MotorReticula *r,
                                              const MotorRegistroReticula *reg);
/** Calcula R1–R6 geométrico de retícula desde las posiciones/secciones anotadas. */
int motor_registro_reticula_medidas(const MotorRegistroReticula *reg,
                                    MotorRegistroMedidas *out);
/** Escribe el JSON de medidas (crea la carpeta si falta). */
int motor_registro_reticula_write_json(const MotorRegistroReticula *reg,
                                       const MotorRegistroMedidas *med,
                                       const char *path, int section_overrides);
/** Autotest para --selftest: carga .bin+registro, verifica y mide. */
int motor_registro_reticula_autotest(const char *model_path, const char *registry_path);

#endif
