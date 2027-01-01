/**
 * @file method.h
 * @brief Lecciones del taller: metodología de cómic, manga y novela gráfica.
 *
 * Cada lección enlaza una lámina dibujada por el mismo motor con un texto
 * breve: por qué importa, tres o cuatro pasos, el error típico y un ejercicio.
 */
#ifndef METHOD_H
#define METHOD_H

/** @brief Una lección o nota de referencia. */
typedef struct {
    const char *title;
    const char *kicker;
    const char *summary;
    const char *why;
    const char *steps[4];
    const char *error;
    const char *exercise;
    int diagram; /**< FigureDiagram, o -1 si no lleva lámina. */
    int style;   /**< Preset sugerido para practicar. */
} Lesson;

int method_count(void);
const Lesson *method_at(int index);

#endif /* METHOD_H */
