/**
 * @file photo.h
 * @brief Análisis de una fotografía de referencia: pose, proporción y ropa.
 *
 * El módulo no adivina la anatomía: el usuario coloca un esqueleto de 15 puntos
 * sobre la foto y el análisis deriva de ahí el canon, la inclinación, los
 * brazos y la postura. El color y la silueta del vestuario se miden sobre la
 * zona del torso. Todo ocurre en el equipo y sin modelos externos.
 */
#ifndef PHOTO_H
#define PHOTO_H

#include <stdbool.h>
#include <stdint.h>

#include "char.h"
#include "image.h"

/** @brief Puntos del esqueleto que se arrastran sobre la foto. */
typedef enum {
    PH_HEAD = 0,
    PH_CHIN,
    PH_NECK,
    PH_SH_L,
    PH_SH_R,
    PH_EL_L,
    PH_EL_R,
    PH_WR_L,
    PH_WR_R,
    PH_HIP_L,
    PH_HIP_R,
    PH_KNEE_L,
    PH_KNEE_R,
    PH_ANK_L,
    PH_ANK_R,
    PH_COUNT,
} PhotoJoint;

/** @brief Resultado del análisis. */
typedef struct {
    float heads;
    float lean;
    float head_tilt;
    float arm_l;
    float arm_r;
    float stance;
    float shoulder_tilt;
    float hip_tilt;
    float shoulder_hip;
    float waist_hip;
    float torso_leg;
    float looseness;
    float garment_len;
    float confidence;
    float roi[4]; /**< x, y, w, h normalizados. */
    uint32_t palette[6];
    int n_palette;
    int palette_guess;
    int outfit_guess;
    int skin_guess;
} PhotoAnalysis;

#define PHOTO_MAX_PEOPLE 4

/** @brief Persona detectada dentro de una foto grupal. */
typedef struct {
    float joint[PH_COUNT][2];
    float auto_joint[PH_COUNT][2]; /**< Puntos sin corregir, para aprender. */
    float bbox[4]; /**< x, y, w, h normalizados. */
    float confidence;
    bool valid;
    bool reviewed; /**< El usuario ya corrigió/confirmó esta persona. */
    PhotoAnalysis an;
} PhotoPerson;

/** @brief Tipo de encuadre de la referencia. */
typedef enum {
    PHOTO_FRAME_FULL = 0,
    PHOTO_FRAME_MEDIUM,
    PHOTO_FRAME_PORTRAIT,
} PhotoFrame;

/** @brief Foto, esqueleto y análisis. */
typedef struct {
    Image img;
    char path[512];
    float joint[PH_COUNT][2]; /**< Normalizados 0..1. */
    int frame; /**< PhotoFrame. */
    int drag;
    int outfit_choice; /**< -1 = usar la sugerencia. */
    int palette_choice;
    int show_base; /**< Superpone la figura base al esqueleto. */
    int brunet;    /**< Esquema de volumen de Marc Brunet. */
    int apply_shape; /**< Aplica la silueta medida (hombro/cintura/cadera). */
    PhotoAnalysis an;
    bool analyzed;
    PhotoPerson people[PHOTO_MAX_PEOPLE];
    int npeople;
    int person;
} PhotoRef;

void photo_init(PhotoRef *p);
void photo_free(PhotoRef *p);

/** @brief Carga una foto (JPEG/PNG/BMP) y coloca el esqueleto inicial. */
bool photo_load(PhotoRef *p, const char *path);
/** @brief Recarga la imagen de `path` conservando el esqueleto. */
bool photo_reload(PhotoRef *p);
/** @brief Carga la foto de ejemplo empaquetada. */
bool photo_load_demo(PhotoRef *p);

/** @brief Esqueleto inicial para una figura de cuerpo entero. */
void photo_default_joints(PhotoRef *p);

/** @brief Cambia el encuadre y coloca puntos adecuados a él. */
void photo_set_frame(PhotoRef *p, int frame);

/**
 * @brief Coloca el esqueleto solo, midiendo la silueta de la foto.
 *
 * Funciona con cualquier imagen que la plataforma sepa decodificar: separa la
 * figura del fondo por el color de los bordes de cada fila y ajusta cabeza,
 * hombros, cadera, rodillas y tobillos. Devuelve false si no encuentra una
 * figura vertical clara, en cuyo caso se conserva el esqueleto anterior.
 */
bool photo_auto_joints(PhotoRef *p);

/**
 * @brief Detecta varias personas y coloca un esqueleto automático en cada una.
 *
 * Separa la imagen en componentes de primer plano, descarta ruido y coloca
 * los 15 puntos de cada persona. Devuelve cuántas personas encontró (0–4).
 */
int photo_detect_people(PhotoRef *p);

/** @brief Activa una persona detectada y recalcula su análisis. */
bool photo_select_person(PhotoRef *p, int index);

/** @brief Carga la pose del lote (pose_auto.jsonl) para la foto actual. */
bool photo_pose_load_batch(PhotoRef *p, const char *file);

/** @brief Añade una caja/persona manual para corregir el detector. */
bool photo_add_person(PhotoRef *p);

/** @brief Borra una persona detectada. */
bool photo_delete_person(PhotoRef *p, int index);

/** @brief Mueve la caja y los puntos de una persona. */
bool photo_move_person(PhotoRef *p, int index, float dx, float dy);

/** @brief Guarda la corrección de la persona activa con descripción. */
bool photo_save_correction(PhotoRef *p, const char *desc);

/** @brief Número de correcciones guardadas. */
int photo_correction_count(void);

/** @brief Recalcula el modelo de offsets a partir de las correcciones. */
bool photo_rebuild_model(void);

/** @brief Poses medidas guardadas en la biblioteca (poses.txt). */
int photo_pose_count(const char *file);
bool photo_pose_get(int idx, const char *file, CharSpec *c);
bool photo_save_pose(const PhotoRef *p, const char *name, const char *file);

/** @brief Recalcula pose, canon, paleta y prenda. */
void photo_analyze(PhotoRef *p);

/** @brief Vuelca el análisis al personaje del estudio. */
void photo_apply(const PhotoRef *p, CharSpec *c);

/** @brief Guarda y recupera la ruta y el esqueleto (sin la imagen). */
bool photo_save_meta(const PhotoRef *p, const char *file);
bool photo_load_meta(PhotoRef *p, const char *file);

/** @brief Añade la medición actual a un CSV de referencias. */
bool photo_save_measures(const PhotoRef *p, const CharSpec *c,
                         const char *file);

/** @brief Media de pose y volumen aprendida de una carpeta de fotos. */
typedef struct {
    int count;
    float heads, lean, head_tilt, arm_l, arm_r, stance;
    float shoulder_hip, waist_hip, torso_leg;
    float shoulder_w, hip_w, arm_len, leg_len; /**< En cabezas. */
} PhotoTraining;

/** @brief Cuenta imágenes válidas de una carpeta (JPG/PNG/BMP). */
int photo_library_count(const char *dir);

/** @brief Carga la imagen `index` de la carpeta en el módulo de foto. */
bool photo_library_load(PhotoRef *p, const char *dir, int index,
                        char *out_path, size_t cap);

/**
 * @brief Entrena con una carpeta: detecta pose y volumen de cada foto.
 *
 * Aplica la lectura Brunet (cajas, columna, volúmenes) a cada imagen, promedia
 * canon, inclinación, brazos, postura y relaciones de volumen, y guarda una
 * pose media en la biblioteca (`poses.txt`) para el estudio. No copia píxeles:
 * solo medidas.
 */
bool photo_train_library(const char *dir, PhotoTraining *out);

/** @brief Igual que `photo_train_library` pero con rutas ya elegidas. */
bool photo_train_paths(const char *const *paths, int n, PhotoTraining *out);

/** @brief Recupera el último perfil de `entrenamiento.txt`. */
bool photo_training_load(PhotoTraining *out);

/** @brief Carga un perfil concreto (p. ej. entrenamiento_auto.txt). */
bool photo_training_load_file(PhotoTraining *out, const char *file);

/** @brief Aplica el perfil aprendido al avatar (canon y silueta). */
void photo_apply_training(const PhotoTraining *tr, CharSpec *c);

#endif /* PHOTO_H */
