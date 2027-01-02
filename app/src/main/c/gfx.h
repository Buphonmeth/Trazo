/**
 * @file gfx.h
 * @brief Dibujo mínimo en triángulos con una única textura (atlas de fuente).
 *
 * Dos implementaciones del mismo contrato:
 *  - `gfx_gl.c`     → OpenGL ES 2.0 (Android).
 *  - `gfx_soft.c`   → rasterizador software (Windows y capturas de pruebas).
 *
 * ## Modelo
 * Todo son triángulos con color por vértice (0xRRGGBBAA) y UV del atlas. Los
 * colores planos usan el bloque blanco 4x4 de la esquina del atlas (ver
 * `Font::white_u`), igual que en el resto del proyecto.
 *
 * Las coordenadas están en **píxeles de la superficie**, origen arriba a la
 * izquierda. La capa de UI trabaja en dp y multiplica por la densidad.
 *
 * ## Ciclo
 * @code
 * gfx_begin(w, h);   // limpia la superficie completa
 * app_render(app);   // emite triángulos
 * gfx_end();
 * @endcode
 */
#ifndef GFX_H
#define GFX_H

#include <stdbool.h>
#include <stdint.h>

/** @brief Vértice: posición, UV del atlas y color. */
typedef struct {
    float x, y;
    float u, v;
    uint32_t rgba; /**< 0xRRGGBBAA. */
} GfxVertex;

/** @brief Imagen RGBA decodificada (retrato del personaje). */
typedef struct {
    int w, h;
    uint8_t *rgba;
} GfxImage;

/** @brief Carga un asset "IMG1" (cabecera + RGBA). */
bool gfx_image_load(GfxImage *img, const char *asset);
/** @brief Libera la imagen. */
void gfx_image_free(GfxImage *img);
/** @brief Dibuja la imagen escalada en el rectángulo indicado (píxeles). */
void gfx_draw_image(const GfxImage *img, float x, float y, float w, float h);
void gfx_draw_image_ex(const GfxImage *img, float cx, float cy, float w, float h, float angle_deg, float opacity);

/**
 * @brief Compila shaders y prepara el estado GL (solo backend Android).
 * @return false si el shader no compila.
 */
bool gfx_init_gl(void);

/** @brief Prepara el fotograma y limpia con el color activo. */
void gfx_begin(int w, int h);

/** @brief Cierra el fotograma (desactiva scissor). */
void gfx_end(void);

/** @brief Dibuja `n` vértices (múltiplo de 3) con el atlas actual. */
void gfx_triangles(const GfxVertex *v, int n);

/**
 * @brief Fija el atlas alfa de la fuente.
 *
 * El backend GL copia los datos a una textura; el software conserva el puntero,
 * así que el atlas debe seguir vivo mientras la app esté cargada.
 */
void gfx_set_font_texture(const uint8_t *alpha, int w, int h);

/** @brief Color de limpieza en 0xRRGGBBAA. */
void gfx_set_clear_color(uint32_t rgba);
uint32_t gfx_get_clear_color(void);

/** @brief Activa el recorte rectangular (píxeles de superficie). */
void gfx_scissor(float x, float y, float w, float h);

/** @brief Desactiva el recorte. */
void gfx_scissor_off(void);

/**
 * @brief Puntero al b?fer BGRA (solo el backend software).
 *
 * Lo usa el host de Windows para presentar y el de pruebas para volcar a BMP.
 * Devuelve NULL si el backend no es software.
 */
const uint32_t *gfx_soft_pixels(int *w, int *h);

/** @brief Ancho/alto de la superficie del fotograma actual. */
int gfx_width(void);
int gfx_height(void);

#endif /* GFX_H */
