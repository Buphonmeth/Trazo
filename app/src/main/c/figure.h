/**
 * @file figure.h
 * @brief Motor de dibujo procedural de personajes.
 *
 * Dibuja una figura completa a partir de @ref CharSpec en capas separadas:
 * gesto, maniquí, estructura, tinta, color y tono. El mismo motor alimenta el
 * estudio, la galería, las láminas del método y la ficha exportada.
 *
 * El dibujo es vectorial sobre @ref ui y no usa imágenes ni fuentes externas:
 * todo se reconstruye con proporciones, curvas y tramas.
 */
#ifndef FIGURE_H
#define FIGURE_H

#include "char.h"
#include "ui.h"

/** @brief Capas que puede dibujar el motor. */
enum {
    FIG_FINAL = 1u << 0,    /**< Color, ropa, cara y tinta final. */
    FIG_GESTURE = 1u << 1,  /**< Línea de acción en lápiz azul. */
    FIG_MANNEQUIN = 1u << 2,/**< Maniquí de 8 cabezas y articulaciones. */
    FIG_STRUCT = 1u << 3,   /**< Ejes de construcción y puntos anatómicos. */
    FIG_GRID = 1u << 4,     /**< Regla de cabezas al margen. */
    FIG_FRAME = 1u << 5,    /**< Marco de viñeta. */
};

/**
 * @brief Dibuja el personaje dentro del área.
 * @param layers combinación de bits FIG_*.
 * @param t tiempo en segundos (microanimación de la línea de acción).
 */
void figure_draw(Ui *u, UiRect area, const CharSpec *c, unsigned layers,
                 float t);

/** @brief Láminas didácticas del método. */
typedef enum {
    FIGD_HEAD = 0,   /**< Construcción de la cabeza en tres pasos. */
    FIGD_EYE,        /**< Ojo paso a paso y expresiones. */
    FIGD_EXPR,       /**< Cuadrícula de expresiones. */
    FIGD_HAND,       /**< Construcción de la mano. */
    FIGD_PROPORTION, /**< Canon y regla de cabezas. */
    FIGD_PANEL,      /**< Composición de viñeta. */
    FIGD_GESTURE,    /**< Solo línea de acción. */
    FIGD_INK,        /**< Tres pesos de línea. */
    FIGD_TONE,       /**< Tres sistemas de sombra. */
    FIGD_PROCESS,    /**< Gesto, maniquí, tinta y color. */
    FIGD_BASE,       /**< Tres prendas base de estudio. */
    FIGD_FOLDS,      /**< Pliegues según la prenda. */
    FIGD_COUNT,
} FigureDiagram;

/** @brief Dibuja una lámina didáctica. */
void figure_diagram(Ui *u, UiRect area, int kind, const CharSpec *c, float t);

/** @brief Dibuja solo un busto (para tarjetas y avatares). */
void figure_portrait(Ui *u, UiRect area, const CharSpec *c, float t);

/** @brief Relaciones de proporción del personaje (para el inspector). */
typedef struct {
    float shoulder_hip;
    float waist_hip;
    float leg_torso;
} FigureProportions;

/** @brief Calcula las relaciones sin construir la figura completa. */
void figure_proportions(const CharSpec *c, FigureProportions *out);

#endif /* FIGURE_H */
