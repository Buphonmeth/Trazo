/**
 * @file fastgen.h
 * @brief Motor ligero: descripción + etiquetas → CharSpec en milisegundos.
 */
#ifndef FASTGEN_H
#define FASTGEN_H

#include <stdbool.h>
#include "char.h"

/** @brief Interpreta la descripción y aplica estilo, pelo, ropa y pose. */
int fastgen_apply(const char *text, CharSpec *c);

#endif
