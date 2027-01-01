/**
 * @file font.h
 * @brief Carga y dibujo del atlas de fuente binario (`assets/font.bin`).
 *
 * El atlas contiene dos pesos (regular y semibold) rasterizados a 80 px,
 * empaquetados en una textura alfa de 2048x2048 y comprimidos con RLE. El
 * formato completo y el generador están en `tools/gen_font.py`.
 *
 * ## Formato resumido (little endian)
 * @code
 * "FNT1", u16 version=1, u16 n_fonts=2, u16 atlas_w, u16 atlas_h,
 * u32 glyph_count, u32 rle_off, u32 rle_len, u32 total_len
 * FontFace[2]: i16 ascent, i16 descent, i16 line_gap, u16 px_size,
 *              u32 first_glyph, u32 glyph_count
 * Glyph[]:     u32 codepoint, i16 advance, i16 x0,y0,x1,y1 (tinta),
 *              u16 u,v,w,h (tile en el atlas), u16 reserved
 * RLE:         0x80|(n-1) => n ceros; (n-1) => n bytes literales
 * @endcode
 *
 * ## Métricas
 * Las posiciones se expresan para una línea base (baseline) y una escala
 * `px / px_size`. `draw` recibe píxeles, no dp; la UI multiplica por
 * `App::dens`.
 */
#ifndef FONT_H
#define FONT_H

#include <stdbool.h>
#include <stdint.h>

enum {
    FONT_REGULAR = 0,   /**< Noto Sans Regular. */
    FONT_SEMIBOLD = 1,  /**< Noto Sans SemiBold, para títulos y botones. */
};

/** @brief Metadatos de un glifo dentro del atlas. */
typedef struct {
    uint32_t cp;            /**< Codepoint Unicode. */
    int16_t adv;            /**< Avance horizontal en píxeles del atlas. */
    int16_t x0, y0, x1, y1; /**< Caja de tinta relativa a la línea base. */
    uint16_t u, v, w, h;    /**< Rectángulo del tile (incluye padding). */
} FontGlyph;

/** @brief Métricas de una cara (peso) de la fuente. */
typedef struct {
    int16_t ascent, descent, line_gap;
    uint16_t px_size;       /**< Tamaño de rasterizado (80). */
    uint32_t first, count;  /**< Rango de glifos en `Font::glyphs`. */
} FontFace;

/**
 * @brief Fuente cargada en memoria.
 *
 * `alpha` es el atlas descomprimido (w*h bytes, 8 bits por píxel) y debe
 * permanecer vivo: el backend software lo usa directamente. En GL se sube a
 * una textura y el atlas de CPU sigue siendo necesario para recrear el
 * contexto tras pausar la actividad.
 */
typedef struct {
    int w, h;
    uint8_t *alpha;
    FontGlyph *glyphs;
    int nglyphs;
    FontFace faces[2];
    float white_u, white_v;  /**< UV del bloque blanco para rectángulos. */
} Font;

/**
 * @brief Carga y descomprime `asset_name` (normalmente "font.bin").
 * @return false si el asset no existe, el formato no es válido o falta memoria.
 */
bool font_load(Font *f, const char *asset_name);

/** @brief Libera el atlas y la tabla de glifos. */
void font_free(Font *f);

/** @brief Busca un glifo por codepoint; NULL si no está en el atlas. */
const FontGlyph *font_glyph(const Font *f, int face, uint32_t cp);

/** @brief Ancho de un texto UTF-8 en píxeles a la escala `px`. */
float font_measure(const Font *f, int face, float px, const char *utf8);

/** @brief Ascendente (distancia línea base -> parte superior) en píxeles. */
float font_ascent(const Font *f, int face, float px);

/** @brief Altura de línea recomendada (ascendente + descendente + gap). */
float font_line_height(const Font *f, int face, float px);

/**
 * @brief Dibuja una cadena UTF-8 con la línea base indicada.
 *
 * No interpreta saltos de línea (corta en `\n`); el ajuste de párrafo lo hace
 * `ui_text_wrapped`. Los glifos ausentes se sustituyen por un avance de
 * 0.30*px para no romper la alineación.
 */
void font_draw(const Font *f, int face, float px, float x, float baseline,
               uint32_t rgba, const char *utf8);

#endif /* FONT_H */
