/**
 * @file atelier.h
 * @brief Mecánicas adaptadas de AtelierSight: canon, crítica y estudio.
 */
#ifndef ATELIER_H
#define ATELIER_H

#include <stdbool.h>
#include <stdint.h>

#include "char.h"
#include "image.h"
#include "photo.h"
#include "ui.h"

typedef enum {
    AT_CANON_OFF = 0,
    AT_CANON_HEROIC_8,
    AT_CANON_NATURAL_75,
    AT_CANON_CURVY_75,
    AT_CANON_ANIME_SEINEN_7,
    AT_CANON_ANIME_65,
    AT_CANON_ANIME_CHIBI_25,
    AT_CANON_COUNT
} AtelierCanon;

typedef enum {
    AT_VALUE_NORMAL = 0,
    AT_VALUE_GRAY,
    AT_VALUE_NOTAN,
    AT_VALUE_POSTER3,
    AT_VALUE_POSTER5,
    AT_VALUE_COUNT
} AtelierValue;

typedef enum {
    AT_GRID_NONE = 0,
    AT_GRID_THIRDS,
    AT_GRID_PHI,
    AT_GRID_CENTER,
    AT_GRID_COUNT
} AtelierGrid;

typedef struct {
    float score;
    float target_heads;
    float target_ratio;
    char headline[128];
    char notes[4][192];
    int n_notes;
} AtelierReport;

const char *atelier_canon_name(AtelierCanon c);
float atelier_canon_heads(AtelierCanon c);
float atelier_canon_ratio(AtelierCanon c);

/** @brief Compara el análisis de la foto con el canon elegido. */
void atelier_evaluate(const PhotoAnalysis *an, AtelierCanon canon,
                      AtelierReport *out);

/** @brief Ajusta el personaje hacia el canon (proporción y silueta). */
void atelier_apply_canon(CharSpec *c, AtelierCanon canon);

/** @brief Convierte la referencia a gris, notan o valores posterizados. */
bool atelier_transform(const Image *src, Image *dst, AtelierValue mode);

/** @brief Dibuja rejilla de tercios, phi o centro sobre un rectángulo. */
void atelier_draw_grid(Ui *u, UiRect r, AtelierGrid grid, uint32_t rgba);

#endif
