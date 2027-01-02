/**
 * @file motor_t3.h
 * @brief Primera pieza del motor T3 en C: modelo, shape keys, skinning y proyección.
 *
 * Carga el binario que exporta `tools/blender_motor_t3_export.py` (solo datos) y
 * evalúa en C: p = Basis + suma(valor_k * delta_k), luego skinning lineal con las
 * matrices de hueso de la pose guardada y la máscara del grupo `body`.
 * No llama a Python.
 *
 * ESTADO (2026-12-30): modelo, shape keys, skinning, proyección y pose/cámara
 * 2D/3D. El binario v2 lleva esqueleto para la pieza de pose. La calidad de
 * pose es una heurística provisional, no un gate CP2 aprobado.
 *
 * PENDIENTE: perspectiva/distorsión, confianza calibrada por punto, rechazo
 * validado por ambigüedad de profundidad y validación en foto/vídeo real. La
 * deformación guiada por medidas (morphs/dosis) vive en piezas posteriores.
 */
#ifndef MOTOR_T3_H
#define MOTOR_T3_H

#include <stdint.h>

#define MOTOR_T3_NJOINTS 15
#define MOTOR_T3_NCONSTR 10

/* Umbrales provisionales de calidad de pose. No están validados en lote ni
 * constituyen un gate CP2 aprobado: separan casos sintéticos y una foto de
 * prueba; deben recalibrarse con varias poses/vistas reales. */
#define MOTOR_T3_MAX_RMS_2D_PX   28.0f
#define MOTOR_T3_MAX_RMS_3D_PX   18.0f
#define MOTOR_T3_MIN_TORSO_PX    24.0f
#define MOTOR_T3_MAX_DEPTH_TILT  0.75f

typedef struct MotorT3 {
    uint32_t version;
    uint32_t n_verts, n_tris, n_keys, n_bones, n_kept, n_ref;
    uint32_t dose_key, skin_k, flags, cam_w, cam_h;
    float dose_value, px_per_m;
    float cam_pos[3], cam_right[3], cam_up[3];
    float *rest;              /**< [n_verts*3] Basis en espacio del objeto (m) */
    int32_t *tris;            /**< [n_tris*3] malla completa */
    float *key_deltas;        /**< [n_keys*n_verts*3] delta respecto a Basis */
    float *key_values;        /**< [n_keys] valores actuales */
    unsigned char (*key_names)[64]; /**< [n_keys][64] */
    float *mesh_mw;           /**< [16] fila-mayor, objeto a mundo */
    float *bone_mats;         /**< [n_bones*16] deformación de la pose (mundo) */
    uint16_t *skin_idx;       /**< [n_verts*skin_k] índice de hueso */
    float *skin_w;            /**< [n_verts*skin_k] peso */
    uint8_t *keep;            /**< [n_verts] 1 = lo conserva el modificador Hide helpers */
    float *ref_actual;        /**< [n_kept*3] evaluación actual de Blender (verificación) */
    float *ref_dose;          /**< [n_kept*3] evaluación de Blender con la dosis conocida */
    float *ref_px;            /**< [n_kept*2] px/py de Blender cámara órbita 0 (verificación) */
    /** Evaluación compacta del cuerpo visible (n_kept = 13.380), construida al cargar.
     *  Evita evaluar los 5.778 vértices auxiliares que oculta el modificador Hide helpers. */
    uint32_t n_body;
    float *body_rest;         /**< [n_kept*3] */
    float *body_key_deltas;   /**< [n_keys*n_kept*3] layout [k][body][3] */
    uint16_t *body_skin_idx;  /**< [n_kept*skin_k] */
    float *body_skin_w;       /**< [n_kept*skin_k] */
    float *vert_offsets;      /**< [n_kept*3] residual opcional en espacio de
                                *  reposo (m), sumado tras las shape keys y
                                *  antes de la matriz de malla/skinning. No se
                                *  guarda en el .bin; lo libera motor_t3_free. */
    /** Esqueleto y definiciones para la pieza de pose/cámara (formato v2). */
    int32_t *bone_parent;     /**< [n_bones], -1 en la raíz */
    float *bone_rest_head;    /**< [n_bones*3] cabeza en reposo (mundo) */
    float *joint_rest;        /**< [15*3] 15 articulaciones en reposo (mundo) */
    uint16_t *joint_bone;     /**< [15] hueso que porta cada articulación */
    uint16_t *c_target;       /**< [10] índice de articulación objetivo */
    int16_t *c_parent;        /**< [10] articulación padre observada; -1 = cabeza del hueso */
    uint16_t *c_bone;         /**< [10] hueso que se rota en cada restricción */
    int32_t *body_index;      /**< [n_verts] índice compacto de cuerpo o -1 */
    /** Precalculado al cargar: 1 si la columna es descendiente de la fila.
     *  Evita recorrer la cadena de padres en cada rotación de hueso. */
    uint8_t *desc_mask;       /**< [n_bones * n_bones] */
} MotorT3;

/** Estado de pose/cámara (copia mutable de las matrices de hueso). */
typedef struct MotorT3Pose {
    float *bone_mats;         /**< [n_bones*16] deformación en la pose resuelta */
    float joints[MOTOR_T3_NJOINTS][3]; /**< posición 3D de las 15 articulaciones */
    double cam_c[2];          /**< similitud 2D: p = c·(X - iZ) + t; c=(cr,ci) */
    double cam_t[2];          /**< traslación en píxeles */
    float reproj_px[MOTOR_T3_NJOINTS]; /**< error por articulación (px) */
    float rms_px, max_px;     /**< error de reproyección */
    float angles[MOTOR_T3_NCONSTR]; /**< giros aplicados por restricción (rad) */
    int cam_3d;               /**< 0 = similitud 2D; 1 = cámara 3D ortográfica */
    double cam_right[3];      /**< eje right de la cámara 3D en mundo */
    double cam_up[3];         /**< eje up de la cámara 3D en mundo */
    double cam_forward[3];    /**< eje de profundidad de la cámara 3D */
    double cam_scale;         /**< escala px/m de la cámara 3D */
    double cam_tx, cam_ty;    /**< traslación de la cámara 3D */
    double cam_rot[3];        /**< rotación 3D total aplicada sobre la base 2D */
    double pose_rot[MOTOR_T3_NCONSTR][3]; /**< rotación 3D total por restricción (rad) */
    float joint_conf[MOTOR_T3_NJOINTS]; /**< confianza [0..1] provisional por articulación */
    float quality;            /**< calidad global [0..1] provisional del ajuste */
    float depth_ambiguity;    /**< máximo giro fuera del plano (rad) en cámara/huesos */
    int ok;                   /**< veredicto de calidad: 1 aceptado, 0 rechazado */
    char reject_reason[96];   /**< motivo del rechazo; vacío si ok == 1 */
} MotorT3Pose;

/** Correspondencia de un vértice del cuerpo T3 con un punto observado en px.
 *  Es la entrada del refinamiento por contorno de la retícula. */
typedef struct {
    int32_t t3_idx;           /**< índice en el cuerpo compacto (n_kept) */
    float ox, oy;             /**< punto observado en píxeles de trabajo */
    float weight;             /**< peso >=0; 0 ignora la correspondencia */
} MotorT3Correspondencia;

int motor_t3_load(MotorT3 *m, const char *path);
void motor_t3_free(MotorT3 *m);

/** Evalúa todos los vértices en mundo. values==NULL usa los valores actuales. */
int motor_t3_eval(const MotorT3 *m, const float *values, float *out_world);

/** Evalúa y aplica la máscara `keep` (13.380 vértices en orden original). */
int motor_t3_eval_kept(const MotorT3 *m, const float *values, float *out_kept);

/** Proyección ortográfica de un punto de mundo a píxeles de la cámara guardada. */
void motor_t3_project(const MotorT3 *m, float x, float y, float z, float *px, float *py);

/** --- Pose y cámara (pieza 2 del motor) ----------------------------------------
 *  RUTA 2D: similitud 2D ortográfica frontal y giros en el plano (eje Y).
 *  RUTA 3D: cámara ortográfica con rotación libre y huesos en 3D (LM).
 *  CALIDAD: campos heurísticos provisionales (joint_conf/quality/depth_ambiguity/
 *  reject_reason); ok es el veredicto. PENDIENTE: perspectiva, confianza
 *  calibrada por punto, validación real y gate CP2. No sustituye a la ruta 2D. */
/** Crea la pose de reposo con su cámara base. No es un ajuste aceptado:
 *  devuelve ok=0, quality=0 y reject_reason="pose_sin_ajustar" hasta que se
 *  llame a fit. Los fixtures sintéticos con cámara conocida deben marcar su
 *  verdad aceptada explícitamente. */
int motor_t3_pose_init(const MotorT3 *m, MotorT3Pose *p);
void motor_t3_pose_free(MotorT3Pose *p);
/** Ajusta cámara (similitud 2D de vista frontal) y pose con 15 puntos observados
 *  en píxeles de la foto. obs_px = [15][2]. Devuelve 1 si el solver encontró
 *  una solución numérica; el veredicto de calidad está en p->ok/quality/
 *  reject_reason. No devolver 0 por calidad permite que la ruta 3D refine una
 *  solución 2D que todavía no pasa el umbral. */
int motor_t3_pose_fit(const MotorT3 *m, MotorT3Pose *p, const float *obs_px);
/** Ajuste 3D: cámara ortográfica con rotación libre en 3 ejes y rotaciones 3D
 *  de huesos, refinando el ajuste 2D con Levenberg-Marquardt. Conserva el
 *  resultado 2D si el 3D no mejora. Evalúa la calidad resultante en p->ok.
 *  PENDIENTE: perspectiva, confianza calibrada, ambigüedad de profundidad de
 *  una sola vista y validación real del gate. */
int motor_t3_pose_fit_3d(const MotorT3 *m, MotorT3Pose *p, const float *obs_px);
/** Como motor_t3_pose_fit_3d pero parte de las rotaciones totales ya cargadas
 *  en p->pose_rot (semilla), reconstruye p->bone_mats desde reposo y reajusta
 *  la cámara 2D; no reinicia a la pose neutra. Conserva la semilla si el LM no
 *  la mejora y evalúa la calidad final con los mismos gates en p->ok. */
int motor_t3_pose_fit_3d_from_seed(const MotorT3 *m, MotorT3Pose *p, const float *obs_px);
/** Refina una pose 3D existente añadiendo correspondencias de contorno.
 *  Vuelve a construir la base 2D desde obs_px, parte de las rotaciones totales
 *  guardadas en p y optimiza cámara + huesos con articulaciones, contorno y el
 *  prior anisotrópico. Solo actualiza p si baja el coste total; conserva
 *  cam_rot/pose_rot como rotaciones totales respecto de la base 2D.
 *  PENDIENTE: pesos y máscara/visibilidad sin calibrar en lote real. */
int motor_t3_pose_refina_3d(const MotorT3 *m, MotorT3Pose *p, const float *obs_px,
                            const MotorT3Correspondencia *corr, int n_corr,
                            float w_joint, float w_corr);
/** Recalcula articulaciones, reproyección, ambigüedad de profundidad y calidad
 *  de una pose ya construida, por ejemplo tras interpolar matrices o ejes.
 *  No optimiza ni modifica la cámara/matrices; el veredicto queda en p->ok. */
int motor_t3_pose_refresh_quality(const MotorT3 *m, MotorT3Pose *p,
                                  const float *obs_px);
/** Evalúa el cuerpo con las matrices de hueso de la pose resuelta. Si
 *  m->vert_offsets existe, su residual [n_kept*3] se suma en espacio de
 *  reposo antes de la matriz de malla y del skinning. */
int motor_t3_eval_kept_pose(const MotorT3 *m, const MotorT3Pose *p,
                            const float *values, float *out_kept);
/** Evalúa solo los vértices compactos indicados (índices en n_kept) con la
 *  misma pose, shape keys, matriz de malla y skinning que eval_kept_pose.
 *  Optimización del Jacobiano; salida [n_indices*3] en mundo (m). */
int motor_t3_eval_kept_subset_pose(const MotorT3 *m, const MotorT3Pose *p,
                                   const float *values, const int32_t *indices,
                                   int n_indices, float *out_xyz);
/** Proyecta con la cámara estimada en p. */
void motor_t3_pose_project(const MotorT3Pose *p, float x, float y, float z,
                           float *px, float *py);

/** Rasteriza la silueta del cuerpo visible con z-buffer en la cámara de p.
 *  La máscara resultante es 0/1; el depth es opcional. Usa la cámara 3D de p
 *  o, si cam_3d==0, la similitud 2D. No modifica el modelo ni la pose.
 *  PENDIENTE: es una silueta geométrica del T3; no resuelve la máscara real de
 *  una foto ni sustituye al gate de silueta. */
int motor_t3_render_silhouette(const MotorT3 *m, const MotorT3Pose *p,
                               int w, int h, uint8_t *mask, float *depth);
/** Igual que motor_t3_render_silhouette, pero omite los triángulos con
 *  skip_tri[ti] != 0 (p. ej. el lado oculto por la cámara). skip_tri puede
 *  ser NULL; si no lo es, debe tener m->n_tris entradas. */
int motor_t3_render_silhouette_ex(const MotorT3 *m, const MotorT3Pose *p,
                                  int w, int h, uint8_t *mask, float *depth,
                                  const uint8_t *skip_tri);

/** Carga el binario, evalúa estado actual y una dosis, compara con Blender. Devuelve 1 si OK. */
int motor_t3_autotest(const char *path);

#endif /* MOTOR_T3_H */
