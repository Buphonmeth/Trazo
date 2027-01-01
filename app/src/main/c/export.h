/**
 * @file export.h
 * @brief Exportación de la ficha de personaje a PNG.
 */
#ifndef EXPORT_H
#define EXPORT_H

#include <stdbool.h>
#include <stdint.h>

/**
 * @brief Escribe un PNG RGBA a partir del framebuffer BGRA del backend suave.
 * @param name nombre del archivo (p. ej. "Trazo_ficha.png").
 * @return true si se escribió; la ruta queda en `plat_export_path()`.
 */
bool export_png(const char *name, const uint32_t *bgra, int w, int h);

/**
 * @brief PNG con el fondo de papel recortado desde los bordes.
 * @param key color de fondo 0xRRGGBBAA; se hace transparente si está conectado
 *            al borde de la lámina.
 */
bool export_png_keyed(const char *name, const uint32_t *bgra, int w, int h,
                      uint32_t key, int tolerance);

#endif /* EXPORT_H */
