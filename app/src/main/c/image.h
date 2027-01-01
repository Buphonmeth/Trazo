/**
 * @file image.h
 * @brief Imagen RGBA en memoria y decodificador BMP (24/32 bits).
 *
 * El módulo de referencias necesita leer fotos. En Windows la decodificación
 * de JPEG/PNG la hace WIC; el BMP se decodifica aquí para que el host de
 * pruebas y el modo de ejemplo funcionen sin dependencias.
 */
#ifndef IMAGE_H
#define IMAGE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    int w, h;
    uint8_t *rgba;
} Image;

/** @brief Decodifica un BMP BI_RGB de 24 o 32 bits. */
bool image_bmp_decode(const uint8_t *data, size_t size, Image *out);

/** @brief Reduce la imagen para que su lado mayor no pase de `max_dim`. */
void image_downscale(Image *img, int max_dim);

/** @brief Libera los píxeles. */
void image_free(Image *img);

#endif /* IMAGE_H */
