/**
 * @file aesthetic.h
 * @brief Perfil visual medido del repositorio de referencias.
 */
#ifndef AESTHETIC_H
#define AESTHETIC_H

#include <stdbool.h>
#include <stdint.h>

#include "char.h"

#define AESTHETIC_MAX 8

typedef struct {
    int count;
    uint32_t palette[AESTHETIC_MAX];
    int n_palette;
    int shading;
    int bg;
    int ink;
    char temperatura[16];
    char contraste[16];
    char saturacion[16];
    char textura[16];
    char fondo[20];
    char encuadre[20];
    float az, el, intensity;
    float brillo, grano;
} Aesthetic;

/** @brief Carga refs_privadas/estetica_perfil.txt. */
bool aesthetic_load(Aesthetic *a, const char *file);

/** @brief Aplica paleta, sombra, fondo, tinta y luz al personaje. */
void aesthetic_apply(const Aesthetic *a, CharSpec *c, float *az, float *el,
                     float *intensity);

/** @brief Color dominante como RGBA (para muestras en la UI). */
uint32_t aesthetic_color(const Aesthetic *a, int i);

#endif
