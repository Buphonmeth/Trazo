/**
 * @file anatomy.h
 * @brief Maniquí anatómico de estudio para validar proporciones antes de vestir.
 */
#ifndef ANATOMY_H
#define ANATOMY_H

#include "char.h"
#include "ui.h"

/** Dibuja un maniquí adulto de líneas con construcción anatómica visible. */
void anatomy_draw(Ui *u, UiRect area, const CharSpec *c, int guides);

#endif
