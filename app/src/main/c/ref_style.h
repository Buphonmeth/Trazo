/**
 * @file ref_style.h
 * @brief Lee la ficha `.style` de una referencia y la aplica al avatar.
 */
#ifndef REF_STYLE_H
#define REF_STYLE_H

#include <stdbool.h>
#include <stdint.h>

#include "avatar2d.h"
#include "char.h"
#include "photo.h"

typedef struct {
    char tags[768];
    char artist[96];
    uint32_t primary;
    uint32_t palette[8];
    int n_palette;
    uint32_t hair, skin, outfit, eye;
} RefStyle;

/** @brief Carga `<imagen>.style`; false si no existe o no es válida. */
bool ref_style_load(const char *image_path, RefStyle *out);

/** @brief Aplica colores, pelo, ropa, silueta y pose al personaje. */
void ref_style_apply(const RefStyle *st, CharSpec *c);

/** @brief Aplica el mismo look al avatar 2D de la app. */
void ref_style_apply_avatar2d(const RefStyle *st, A2D_Profile *p);

/** @brief Aplica canon, inclinación, pose y musculatura medidos en la foto. */
void ref_style_apply_geometry(const PhotoAnalysis *an, CharSpec *c);

#endif
