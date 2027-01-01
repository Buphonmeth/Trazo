/**
 * @file tags.h
 * @brief Construye prompts de etiquetas (estilo danbooru) para difusión 2D.
 */
#ifndef TAGS_H
#define TAGS_H

#include <stddef.h>

#include "char.h"

#define TAGS_POS_MAX 1400
#define TAGS_NEG_MAX 600

/** Niveles de sensualidad del prompt. */
typedef enum {
    TAG_NEUTRO = 0,
    TAG_SEXY,
    TAG_BOUDOIR,
    TAG_LEVEL_COUNT,
} TagLevel;

typedef struct {
    char positive[TAGS_POS_MAX];
    char negative[TAGS_NEG_MAX];
    int level;
} TagPrompt;

/**
 * @brief Construye el prompt a partir del personaje.
 * @param level TagLevel; valores fuera de rango se acotan.
 * @param pose PoseId del catálogo del Estudio.
 */
void tags_build(const CharSpec *c, int level, int pose, TagPrompt *out);

/** @brief Etiquetas de una pose concreta. */
const char *tags_pose(int pose);

/** @brief Línea de estilo en inglés para un StyleId. */
const char *tags_style(int style);

/** @brief Línea de ropa en inglés para un Outfit. */
const char *tags_outfit(int outfit);

/** @brief Línea de peinado en inglés para un HairStyle. */
const char *tags_hair(int hair);

/** @brief Línea de tono de piel en inglés (0 … 7). */
const char *tags_skin(int skin);

/** @brief Nivel sugerido según la silueta del personaje. */
int tags_suggest_level(const CharSpec *c);

#endif
