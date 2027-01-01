/**
 * @file library.h
 * @brief Repositorio visible de fotos: miniaturas, selección y entrenamiento.
 */
#ifndef LIBRARY_H
#define LIBRARY_H

#include <stdbool.h>
#include <stdint.h>

#include "gfx.h"
#include "photo.h"

#define LIB_MAX 96

typedef struct {
    char paths[LIB_MAX][512];
    uint8_t selected[LIB_MAX];
    uint8_t thumb_state[LIB_MAX]; /**< 0 sin cargar, 1 cargada, 2 falló. */
    GfxImage thumb[LIB_MAX];
    int count;
    bool loaded;
} Library;

void library_init(Library *l);
void library_free(Library *l);
/** @brief Lee la carpeta, carga miniaturas y recupera la selección guardada. */
void library_scan(Library *l, const char *dir);
/** @brief Reescanea aunque ya estuviera cargada. */
void library_rescan(Library *l, const char *dir);

/** @brief Carga la miniatura de una tarjeta solo cuando hace falta. */
const GfxImage *library_thumb(Library *l, int index);

int library_selected_count(const Library *l);
void library_toggle(Library *l, int index);
void library_set_all(Library *l, bool selected);
/** @brief Entrena solo con las fotos marcadas. */
bool library_train(const Library *l, PhotoTraining *out);

/** @brief Mueve las no marcadas a `dest_dir`; devuelve cuántas movió. */
int library_discard_unselected(Library *l, const char *dest_dir);

#endif /* LIBRARY_H */
