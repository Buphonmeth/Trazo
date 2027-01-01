/**
 * @file font.c
 * @brief Parser del atlas binario, UTF-8 y emisión de quads de texto.
 *
 * El atlas se genera en `tools/gen_font.py` y se valida aquí antes de usar
 * ningún offset: magic/version, rangos de caras, offsets de glifos y longitud
 * descomprimida. Un fallo de asset es fatal pero controlado (`font_load`
 * devuelve false).
 *
 * El dibujo emite 6 vértices por glifo con las UV del tile completo (incluye
 * padding transparente) para que el filtrado lineal no sangre entre glifos
 * vecinos. `font_draw` no hace layout de párrafo; solo avanza el cursor.
 */
#include "font.h"

#include <stdlib.h>
#include <string.h>

#include "gfx.h"
#include "platform.h"

static uint16_t rd16(const uint8_t *p) {
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}
static int16_t rdi16(const uint8_t *p) {
    return (int16_t)rd16(p);
}
static uint32_t rd32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) |
           ((uint32_t)p[3] << 24);
}

/**
 * @brief Decodifica un codepoint UTF-8 y avanza el puntero.
 *
 * Tolera UTF-8 inválido devolviendo U+FFFD y avanzando un byte, de modo que un
 * asset corrupto no bloquee el render.
 */
static uint32_t utf8_next(const char **s) {
    const unsigned char *p = (const unsigned char *)*s;
    uint32_t cp;
    if (p[0] < 0x80) {
        cp = p[0];
        *s += 1;
    } else if ((p[0] & 0xE0) == 0xC0 && p[1]) {
        cp = ((uint32_t)(p[0] & 0x1F) << 6) | (p[1] & 0x3F);
        *s += 2;
    } else if ((p[0] & 0xF0) == 0xE0 && p[1] && p[2]) {
        cp = ((uint32_t)(p[0] & 0x0F) << 12) | ((uint32_t)(p[1] & 0x3F) << 6) |
             (p[2] & 0x3F);
        *s += 3;
    } else if ((p[0] & 0xF8) == 0xF0 && p[1] && p[2] && p[3]) {
        cp = ((uint32_t)(p[0] & 0x07) << 18) | ((uint32_t)(p[1] & 0x3F) << 12) |
             ((uint32_t)(p[2] & 0x3F) << 6) | (p[3] & 0x3F);
        *s += 4;
    } else {
        cp = 0xFFFD;
        *s += 1;
    }
    return cp;
}

/**
 * @brief Carga `font.bin`, descomprime el atlas y sube la textura.
 *
 * La textura se sube aquí (no en el primer render) porque el contexto GL ya
 * existe cuando `app_load` llama a esta función. Tras un TERM_WINDOW,
 * `main.c` vuelve a subir `f->alpha` sin reparsear el asset.
 */
bool font_load(Font *f, const char *asset_name) {
    memset(f, 0, sizeof(*f));
    void *raw = NULL;
    size_t size = 0;
    if (!plat_asset(asset_name, &raw, &size)) {
        plat_log("font: cannot open asset %s", asset_name);
        return false;
    }
    const uint8_t *p = (const uint8_t *)raw;
    bool ok = false;
    if (size < 28 || memcmp(p, "FNT1", 4) != 0) {
        plat_log("font: bad magic");
        goto done;
    }
    uint16_t version = rd16(p + 4);
    uint16_t n_fonts = rd16(p + 6);
    uint16_t aw = rd16(p + 8);
    uint16_t ah = rd16(p + 10);
    uint32_t nglyphs = rd32(p + 12);
    uint32_t rle_off = rd32(p + 16);
    uint32_t rle_len = rd32(p + 20);
    uint32_t total = rd32(p + 24);
    if (version != 1 || n_fonts != 2 || total != size || aw == 0 || ah == 0 ||
        nglyphs == 0 || nglyphs > 1000000u) {
        plat_log("font: bad header");
        goto done;
    }
    uint64_t glyph_off = 28 + (uint64_t)n_fonts * 16;
    if (glyph_off + (uint64_t)nglyphs * 24 > rle_off ||
        (uint64_t)rle_off + rle_len > size) {
        plat_log("font: bad offsets");
        goto done;
    }
    f->w = aw;
    f->h = ah;
    f->nglyphs = (int)nglyphs;
    f->glyphs = (FontGlyph *)calloc(nglyphs ? nglyphs : 1, sizeof(FontGlyph));
    f->alpha = (uint8_t *)malloc((size_t)aw * ah);
    if (!f->glyphs || !f->alpha) goto done;

    for (int i = 0; i < 2; i++) {
        const uint8_t *r = p + 28 + i * 16;
        f->faces[i].ascent = rdi16(r);
        f->faces[i].descent = rdi16(r + 2);
        f->faces[i].line_gap = rdi16(r + 4);
        f->faces[i].px_size = rd16(r + 6);
        f->faces[i].first = rd32(r + 8);
        f->faces[i].count = rd32(r + 12);
        if (f->faces[i].px_size == 0 ||
            f->faces[i].first > nglyphs ||
            f->faces[i].count > nglyphs - f->faces[i].first) {
            plat_log("font: face range out of bounds");
            goto done;
        }
    }
    for (uint32_t i = 0; i < nglyphs; i++) {
        const uint8_t *r = p + glyph_off + (uint64_t)i * 24;
        f->glyphs[i].cp = rd32(r);
        f->glyphs[i].adv = rdi16(r + 4);
        f->glyphs[i].x0 = rdi16(r + 6);
        f->glyphs[i].y0 = rdi16(r + 8);
        f->glyphs[i].x1 = rdi16(r + 10);
        f->glyphs[i].y1 = rdi16(r + 12);
        f->glyphs[i].u = rd16(r + 14);
        f->glyphs[i].v = rd16(r + 16);
        f->glyphs[i].w = rd16(r + 18);
        f->glyphs[i].h = rd16(r + 20);
    }

    /* Decode the PackBits-like RLE alpha atlas. */
    size_t out = 0, cap = (size_t)aw * ah;
    const uint8_t *rle = p + rle_off;
    size_t i = 0;
    while (i < rle_len) {
        uint8_t c = rle[i++];
        size_t n = (size_t)(c & 0x7F) + 1;
        if (c & 0x80) {
            if (out + n > cap) goto done;
            memset(f->alpha + out, 0, n);
            out += n;
        } else {
            if (i + n > rle_len || out + n > cap) goto done;
            memcpy(f->alpha + out, rle + i, n);
            out += n;
            i += n;
        }
    }
    if (out != cap) {
        plat_log("font: decoded %u of %u bytes", (unsigned)out, (unsigned)cap);
        goto done;
    }
    f->white_u = 2.0f / (float)aw;
    f->white_v = 2.0f / (float)ah;
    gfx_set_font_texture(f->alpha, aw, ah);
    ok = true;

done:
    if (!ok) {
        font_free(f);
    }
    free(raw);
    return ok;
}

void font_free(Font *f) {
    free(f->alpha);
    free(f->glyphs);
    memset(f, 0, sizeof(*f));
}

/** @brief Búsqueda binaria de un glifo dentro del rango de su cara. */
const FontGlyph *font_glyph(const Font *f, int face, uint32_t cp) {
    if (!f || !f->glyphs || f->nglyphs <= 0 || face < 0 || face > 1)
        return NULL;
    const FontFace *ff = &f->faces[face];
    uint32_t total = (uint32_t)f->nglyphs;
    if (ff->first > total || ff->count > total - ff->first) return NULL;
    uint32_t lo = ff->first, end = ff->first + ff->count, hi = end;
    while (lo < hi) {
        uint32_t mid = lo + (hi - lo) / 2;
        if (f->glyphs[mid].cp < cp) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    if (lo < end && f->glyphs[lo].cp == cp) return &f->glyphs[lo];
    return NULL;
}

/** @brief Ancho de texto sumando avances; no aplica kerning. */
float font_measure(const Font *f, int face, float px, const char *utf8) {
    if (!utf8 || !*utf8) return 0.0f;
    const FontFace *ff = &f->faces[face];
    float s = px / (float)ff->px_size;
    float x = 0.0f;
    while (*utf8) {
        uint32_t cp = utf8_next(&utf8);
        const FontGlyph *g = font_glyph(f, face, cp);
        if (g) {
            x += g->adv * s;
        } else if (cp == ' ') {
            x += 0.30f * px;
        }
    }
    return x;
}

float font_ascent(const Font *f, int face, float px) {
    return f->faces[face].ascent * (px / (float)f->faces[face].px_size);
}

float font_line_height(const Font *f, int face, float px) {
    const FontFace *ff = &f->faces[face];
    return (ff->ascent + ff->descent + ff->line_gap) * (px / (float)ff->px_size);
}

/**
 * @brief Emite un quad por glifo con la UV del tile completo.
 *
 * `padx/pady` centran el padding transparente del atlas alrededor de la tinta.
 * Se usa un buffer de pila de 1024 vértices (unos 170 glifos); los textos más
 * largos se cortan, algo aceptable para esta UI y evita asignaciones por frame.
 */
void font_draw(const Font *f, int face, float px, float x, float baseline,
               uint32_t rgba, const char *utf8) {
    if (!utf8 || !*utf8) return;
    const FontFace *ff = &f->faces[face];
    float s = px / (float)ff->px_size;
    GfxVertex vtx[1024];
    int n = 0;
    float pen = x;
    while (*utf8) {
        uint32_t cp = utf8_next(&utf8);
        if (cp == '\n') {
            break;
        }
        const FontGlyph *g = font_glyph(f, face, cp);
        if (!g) {
            pen += 0.30f * px;
            continue;
        }
        float padx = (float)((int)g->w - ((int)g->x1 - (int)g->x0)) * 0.5f;
        float pady = (float)((int)g->h - ((int)g->y1 - (int)g->y0)) * 0.5f;
        float qx = pen + (g->x0 - padx) * s;
        float qy = baseline + (g->y0 - pady) * s;
        float qw = g->w * s;
        float qh = g->h * s;
        float u0 = g->u / (float)f->w;
        float v0 = g->v / (float)f->h;
        float u1 = (g->u + g->w) / (float)f->w;
        float v1 = (g->v + g->h) / (float)f->h;
        if (n + 6 > (int)(sizeof(vtx) / sizeof(vtx[0]))) break;
        GfxVertex a = {qx, qy, u0, v0, rgba};
        GfxVertex b = {qx + qw, qy, u1, v0, rgba};
        GfxVertex c = {qx + qw, qy + qh, u1, v1, rgba};
        GfxVertex d = {qx, qy + qh, u0, v1, rgba};
        vtx[n++] = a;
        vtx[n++] = b;
        vtx[n++] = c;
        vtx[n++] = a;
        vtx[n++] = c;
        vtx[n++] = d;
        pen += g->adv * s;
    }
    if (n > 0) gfx_triangles(vtx, n);
}
