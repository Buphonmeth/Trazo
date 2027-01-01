/**
 * @file widgets.h
 * @brief Controles propios del taller: deslizadores, opciones y muestras.
 *
 * La UI base (`ui.h`) no trae deslizador ni rejilla de opciones; el estudio los
 * necesita para ajustar proporciones y rasgos sin salir del lienzo.
 */
#ifndef WIDGETS_H
#define WIDGETS_H

#include <stdint.h>

#include "ui.h"

/**
 * @brief Fila con etiqueta, valor y deslizador.
 * @return true si el valor cambió este fotograma.
 */
bool wg_slider(Ui *u, UiRect r, int id, const char *label, float *v, float lo,
                float hi, const char *fmt, float step);
bool wg_slider_fine(Ui *u, UiRect r, int id, const char *label, float *v, float lo,
                    float hi, const char *fmt, float step, float sensitivity);

/** @brief Rejilla de opciones; devuelve el índice pulsado o -1. */
int wg_options(Ui *u, UiRect r, int id, const char **labels, int n, int sel,
               int cols);

/** @brief Fila de muestras de color; devuelve el índice o -1. */
int wg_swatches(Ui *u, UiRect r, int id, const uint32_t *cols, int n, int sel);

/** @brief Chip con estado (para capas y filtros). */
bool wg_chip(Ui *u, UiRect r, int id, const char *label, bool active);

/** @brief Pestañas con subrayado; devuelve la nueva o -1. */
int wg_tabs(Ui *u, UiRect r, int id, const char **labels, int n, int sel);

/** @brief Cabecera de sección con línea. */
void wg_section(Ui *u, float x, float y, float w, const char *label);

#endif /* WIDGETS_H */
