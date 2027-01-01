/**
 * @file char.h
 * @brief Modelo de personaje de Trazo, presets de estilo y persistencia.
 *
 * El personaje es un conjunto de parámetros interpretables: proporciones,
 * complexión, pose, rasgos faciales, cabello, vestuario y acabado. No guarda
 * geometría: el motor de figura reconstruye el dibujo en cada fotograma, de
 * modo que cualquier cambio se refleja al instante y la ficha exportada sale
 * del mismo código que la pantalla.
 */
#ifndef CHAR_H
#define CHAR_H

#include <stdbool.h>
#include <stdint.h>

/** @brief Tipo de cuerpo base (afecta hombros, cadera y mandíbula). */
typedef enum {
    BODY_FEM = 0,
    BODY_MASC,
    BODY_NEUTRO,
} BodyKind;

/** @brief Conjunto de ropa. */
typedef enum {
    OUTFIT_CHAQUETA = 0, /**< Chaqueta de cuero, camiseta y vaqueros. */
    OUTFIT_TUNICA,       /**< Túnica de fantasía con fajín. */
    OUTFIT_ARMADURA,     /**< Placas y grebas. */
    OUTFIT_ABRIGO,       /**< Abrigo largo de detective. */
    OUTFIT_HOODIE,       /**< Sudadera y joggers. */
    OUTFIT_VESTIDO,      /**< Vestido de corte. */
    OUTFIT_TRAJE,        /**< Traje, camisa y corbata. */
    OUTFIT_GI,           /**< Gi de combate sin mangas. */
    OUTFIT_CAMISA,       /**< Camisa de botones y pantalón. */
    OUTFIT_CHALECO,      /**< Chaleco sobre camisa. */
    OUTFIT_MONO,         /**< Mono de trabajo. */
    OUTFIT_PARKA,        /**< Parka con capucha y pantalón. */
    OUTFIT_COUNT,
} Outfit;

/** @brief Peinado. */
typedef enum {
    HAIR_CORTO = 0,
    HAIR_MELENA,
    HAIR_COLETA,
    HAIR_PUNTAS,
    HAIR_RIZADO,
    HAIR_MONO,
    HAIR_UNDERCUT,
    HAIR_LARGO,
    HAIR_COUNT,
} HairStyle;

/** @brief Acabado de sombra. */
typedef enum {
    SHADE_CEL = 0, /**< Dos tonos planos con borde duro. */
    SHADE_HATCH,   /**< Hachura a pluma. */
    SHADE_TONE,    /**< Trama de puntos. */
    SHADE_FLAT,    /**< Sin sombra: solo línea. */
} ShadeMode;

/** @brief Fondo del lienzo. */
typedef enum {
    BG_PAPER = 0,
    BG_HALFTONE,
    BG_SPEED,
    BG_VIGNETTE,
} BgMode;

/** @brief Peso de línea. */
typedef enum {
    INK_CLEAN = 0,
    INK_ROUGH,
    INK_HEAVY,
} InkWeight;

/** @brief Estilo de dibujo de referencia (metodología, no copia de autor). */
typedef enum {
    ST_AMERICANO = 0,
    ST_SHONEN,
    ST_SHOJO,
    ST_NOVELA,
    ST_SEINEN,
    ST_ADULTO,
    ST_LINEA,
    ST_NOIR,
    ST_WEBTOON,
    ST_HENTAI, /**< Anime erótico: brillo, rubor, ojos grandes y línea fina. */
    ST_COUNT,
} StyleId;

/** @brief Prenda base de estudio (figura para leer la anatomía bajo la ropa). */
typedef enum {
    BASE_NONE = 0,
    BASE_1800, /**< Camisa, stays, drawers y medias. */
    BASE_1900, /**< Combinación, corsé y medias. */
    BASE_1920, /**< Brassiere, knickers y slip. */
    BASE_1950, /**< Sujetador, faja y combinación. */
    BASE_1980, /**< Deportivo: top, braguita y leggings. */
    BASE_MODERN, /**< Lencería básica: camisola, braguita y slip. */
    BASE_COUNT,
} BaseLayer;

/** @brief Presets de silueta adulta (diversidad corporal, no género). */
typedef enum {
    SIL_NATURAL = 0,
    SIL_CURVA,
    SIL_ATLETICA,
    SIL_ESBELTA,
    SIL_ROBUSTA,
    SIL_VENUS, /**< Figura adulta estilizada: cintura, cadera y pecho. */
    SIL_ECCHI, /**< Curva marcada de anime erótico, adulta y estilizada. */
    SIL_COUNT,
} SilhouettePreset;

/** @brief Biblioteca de poses (parámetros de postura, incl. sensuales). */
typedef enum {
    POSE_NEUTRAL = 0,
    POSE_CONTRAPPOSTO,
    POSE_CAMINAR,
    POSE_ACCION,
    POSE_CADERA,   /**< Manos en la cadera, cadera marcada. */
    POSE_ARQUEADA, /**< Espalda arqueada. */
    POSE_MIRADA,   /**< Mirada por encima del hombro. */
    POSE_MODELO,   /**< Pasarela: piernas juntas, actitud. */
    POSE_LUCHA,
    POSE_PINUP,      /**< Pin-up: cadera lateral, brazos abiertos. */
    POSE_SEDUCCION,  /**< Hombros atrás, cadera adelantada. */
    POSE_ESTIRAMIENTO, /**< Estiramiento: brazos altos, torso largo. */
    POSE_BAILE,      /**< Baile: contoneo y brazos en curva. */
    POSE_RECLINADA,  /**< Reclinada: torso atrás y piernas abiertas. */
    POSE_COUNT,
} PoseId;

/** @brief Variante de figura aplicable a cualquier estilo. */
typedef enum {
    FIGURE_NEUTRA = 0,
    FIGURE_FEMENINA,
    FIGURE_MASCULINA,
    FIGURE_COUNT,
} FigureKind;

/** @brief Todos los parámetros de un personaje. */
typedef struct {
    char name[32];
    int style; /**< StyleId de referencia. */

    /* Proporción y cuerpo. */
    float heads;    /**< 6.0 – 9.0 cabezas de altura. */
    float fill;     /**< 0.72 – 0.98 del alto del lienzo. */
    float build;    /**< -1 esbelto … +1 corpulento. */
    float shoulder; /**< -1 … +1. */
    float waist;
    float hip;
    float chest;

    /* Anatomía fina (parámetros de dibujo; seno solo en figuras femeninas). */
    float bust;   /**< 0 … 1 volumen de seno (adulto, BODY_FEM). */
    float muscle; /**< 0 … 1 definición/volumen muscular. */
    float arm_w;  /**< -1 … +1 grosor del brazo. */
    float thigh;  /**< -1 … +1 grosor del muslo. */
    float calf;   /**< -1 … +1 grosor de pantorrilla. */
    float neck;   /**< -1 … +1 ancho del cuello. */
    int body; /**< BodyKind. */

    /* Pose. */
    float lean;      /**< Inclinación de la columna. */
    float head_tilt; /**< -1 … +1. */
    float arm_l;     /**< Apertura del brazo izquierdo. */
    float arm_r;
    float stance; /**< Separación de piernas 0 … 1. */

    /* Rostro. */
    int jaw;       /**< 0 suave, 1 definida, 2 cuadrada. */
    int eyes;      /**< 0 almendra, 1 redondos, 2 rasgados, 3 grandes,
                        4 hooded, 5 rasgados hacia arriba. */
    float eye_size; /**< 0.75 – 1.35. */
    float eye_tilt; /**< -1 … +1. */
    int brows;     /**< 0 neutras, 1 enojo, 2 alzadas, 3 tristeza. */
    int nose;      /**< 0 pequeña, 1 recta, 2 ancha, 3 chata, 4 aguileña. */
    int mouth;     /**< 0 neutra, 1 sonrisa, 2 sonrisa torcida, 3 abierta,
                        4 tristeza, 5 dientes. */
    float lip;     /**< 0.6 labios finos … 1.4 labios llenos. */
    float cheek;   /**< -1 pómulos bajos … +1 pómulos altos. */
    int skin;      /**< 0 … 7. */

    /* Cabello y ropa. */
    int hair;       /**< HairStyle. */
    int hair_color; /**< 0 … 5. */
    int outfit;     /**< Outfit. */
    int palette;    /**< 0 … 5. */
    int base;       /**< BaseLayer de estudio. */
    int base_only;  /**< 1 = dibujar solo la prenda base. */

    /* Acabado. */
    int shading; /**< ShadeMode. */
    int bg;      /**< BgMode. */
    int ink;     /**< InkWeight. */
} CharSpec;

/** @brief Devuelve el personaje por defecto. */
CharSpec char_default(void);

/** @brief Aplica un preset de estilo conservando el nombre. */
void char_apply_style(CharSpec *c, int style);

/** @brief Especificación completa de un preset (para miniaturas y galería). */
CharSpec char_style_spec(int style, const char *name);

/** @brief Corrige todos los campos a rangos válidos. */
void char_validate(CharSpec *c);

/** @brief Genera un personaje aleatorio (determinista con la semilla). */
void char_random(CharSpec *c, uint32_t *seed);

/**
 * @brief Genera una variante de la matriz de diversidad.
 *
 * @param style  StyleId fijo o -1 para variar.
 * @param figure FigureKind fijo o -1 para variar.
 * @param skin_group -1 todas, 0 claras, 1 medias, 2 profundas.
 */
void char_variant(CharSpec *c, uint32_t seed, int index, int style,
                  int figure, int skin_group);

/** @brief Nombre al azar de la lista interna. */
const char *char_random_name(uint32_t *seed);

/* Nombres legibles de cada opción. */
const char *char_style_name(int style);
const char *char_style_desc(int style);
const char *char_body_name(int body);
const char *char_jaw_name(int jaw);
const char *char_eyes_name(int eyes);
const char *char_brows_name(int brows);
const char *char_nose_name(int nose);
const char *char_mouth_name(int mouth);
const char *char_hair_name(int hair);
const char *char_outfit_name(int outfit);
const char *char_palette_name(int palette);
const char *char_base_name(int base);
const char *char_silhouette_name(int preset);
const char *char_figure_name(int kind);
const char *char_face_name(int preset);
int char_face_count(void);

/** @brief Aplica una fisionomía de rasgos (sin etiqueta étnica). */
void char_apply_face(CharSpec *c, int preset);

/** @brief Aplica un preset de silueta conservando estilo, rostro y ropa. */
void char_apply_silhouette(CharSpec *c, int preset);

/** @brief Aplica una variante femenina, masculina o neutra al estilo actual. */
void char_apply_figure(CharSpec *c, int kind);

/** @brief Nombre legible de una pose de la biblioteca. */
const char *char_pose_name(int pose);

/** @brief Aplica una pose de la biblioteca (solo parámetros de postura). */
void char_apply_pose(CharSpec *c, int pose);

/** @brief Aplica un preset de silueta conservando estilo, rostro y ropa. */
void char_apply_silhouette(CharSpec *c, int preset);
const char *char_shade_name(int shading);
const char *char_bg_name(int bg);
const char *char_ink_name(int ink);
const char *char_skin_name(int skin);

/** @brief Color base / sombra / luz de la piel. */
uint32_t char_skin_color(int tone, int kind);
/** @brief Color base / sombra / luz / tinta del pelo. */
uint32_t char_hair_color(int tone, int kind);
/** @brief Color base / sombra / luz / acento de la ropa (12 paletas). */
uint32_t char_cloth_color(int palette, int kind);

/** @brief Serializa el personaje en texto plano. */
bool char_save(const CharSpec *c, const char *file);
/** @brief Carga el personaje; deja `c` intacto si el archivo no existe. */
bool char_load(CharSpec *c, const char *file);

#endif /* CHAR_H */
