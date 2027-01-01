/**
 * @file brand.h
 * @brief Identidad visual de Avatar Training Suite.
 */
#ifndef BRAND_H
#define BRAND_H

#include <stdint.h>

#include "ui.h"

#define BRAND_NAME "Avatar Training Suite"
#define BRAND_SHORT "ATS"
#define BRAND_VERSION "1.0"

/** @brief Insignia cuadrada con las iniciales ATS. */
void brand_logo(Ui *u, float x, float y, float size, uint32_t bg,
                uint32_t fg);

/** @brief Logo + nombre, alineados a la izquierda. */
void brand_lockup(Ui *u, float x, float y, float size, float text_size,
                  uint32_t text, uint32_t dim);

#endif
