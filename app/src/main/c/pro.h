/**
 * @file pro.h
 * @brief Módulo Pro: busto 3D opcional con iluminación y shaders.
 */
#ifndef PRO_H
#define PRO_H

#include "char.h"
#include "ui.h"

typedef struct {
    int shader;      /**< 0 suave, 1 cel, 2 rim, 3 estudio. */
    float az, el;    /**< Luz en grados. */
    float intensity; /**< 0.4–1.8. */
    float yaw, pitch;/**< Giro del busto en grados. */
    float zoom;      /**< 0.6–1.6. */
} ProView;

/** @brief Dibuja un busto 3D procedural con sombreado por vértice. */
void pro_draw_bust(Ui *u, UiRect area, const CharSpec *c, const ProView *v,
                   float t);

#endif
