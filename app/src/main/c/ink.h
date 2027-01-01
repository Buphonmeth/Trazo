/**
 * @file ink.h
 * @brief Herramientas de entintado: trazos con grosor variable y hachurado.
 *
 * La UI dibuja líneas de grosor constante; el cómic necesita que el trazo
 * nazca fino, engorde en el apoyo y muera en punta. Estas funciones construyen
 * el trazo como una cadena de cuadriláteros con extremos redondeados, de modo
 * que el resultado parece pluma y no una polilínea de ordenador.
 */
#ifndef INK_H
#define INK_H

#include <stdint.h>

#include "ui.h"

/** @brief Trazo poligonal con grosor constante y uniones redondeadas. */
void ink_stroke(Ui *u, const float *xy, int n, float w, uint32_t col);

/**
 * @brief Trazo con grosor variable entre los extremos.
 * @param w0 grosor en el primer punto, @param w1 en el último.
 */
void ink_taper(Ui *u, const float *xy, int n, float w0, float w1, uint32_t col);

/** @brief Curva Catmull-Rom suavizada y entintada con grosor variable. */
void ink_curve(Ui *u, const float *xy, int n, int steps, float w0, float w1,
               uint32_t col);

/** @brief Curva cerrada suavizada (para contornos de cara, pelo y ropa). */
void ink_curve_closed(Ui *u, const float *xy, int n, int steps, float w,
                      uint32_t col);

/** @brief Hachura de líneas paralelas dentro de un rectángulo. */
void ink_hatch(Ui *u, UiRect r, float gap, float angle, float w, uint32_t col);

/** @brief Punto de trama. */
void ink_dot(Ui *u, float x, float y, float r, uint32_t col);

/** @brief Rellena un polígono con puntos de trama (paso `step`). */
void ink_halftone(Ui *u, const float *xy, int n, float step, float r,
                  uint32_t col);

#endif /* INK_H */
