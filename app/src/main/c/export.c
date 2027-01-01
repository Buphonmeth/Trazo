/**
 * @file export.c
 * @brief Codificador PNG mínimo (deflate en bloques almacenados).
 *
 * No usa zlib: escribe bloques «stored» del formato deflate, suficientes para
 * una ficha de 1–2 MB. El PNG resultante es válido y se abre en cualquier
 * visor; el tamaño es mayor que con compresión, algo aceptable para un archivo
 * que se comparte a mano.
 */
#include "export.h"

#include <stdlib.h>
#include <string.h>

#include "platform.h"

static uint32_t crc_table[256];
static int crc_ready;

static void crc_init(void) {
    for (uint32_t n = 0; n < 256; n++) {
        uint32_t c = n;
        for (int k = 0; k < 8; k++)
            c = (c & 1u) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        crc_table[n] = c;
    }
    crc_ready = 1;
}

static uint32_t crc32_of(const uint8_t *p, size_t n) {
    if (!crc_ready) crc_init();
    uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < n; i++) c = crc_table[(c ^ p[i]) & 0xFFu] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

static uint32_t adler32_of(const uint8_t *p, size_t n) {
    uint32_t a = 1, b = 0;
    for (size_t i = 0; i < n; i++) {
        a = (a + p[i]) % 65521u;
        b = (b + a) % 65521u;
    }
    return (b << 16) | a;
}

static void put_be(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)(v >> 24);
    p[1] = (uint8_t)(v >> 16);
    p[2] = (uint8_t)(v >> 8);
    p[3] = (uint8_t)v;
}

bool export_png(const char *name, const uint32_t *bgra, int w, int h) {
    if (!bgra || w <= 0 || h <= 0) return false;
    size_t row = 1 + (size_t)w * 4;
    size_t raw = row * (size_t)h;
    uint8_t *rawbuf = (uint8_t *)malloc(raw);
    if (!rawbuf) return false;
    for (int y = 0; y < h; y++) {
        uint8_t *dst = rawbuf + (size_t)y * row;
        dst[0] = 0;
        for (int x = 0; x < w; x++) {
            uint32_t c = bgra[(size_t)y * (size_t)w + (size_t)x];
            dst[1 + x * 4 + 0] = (uint8_t)((c >> 16) & 0xFFu);
            dst[1 + x * 4 + 1] = (uint8_t)((c >> 8) & 0xFFu);
            dst[1 + x * 4 + 2] = (uint8_t)(c & 0xFFu);
            dst[1 + x * 4 + 3] = (uint8_t)((c >> 24) & 0xFFu);
        }
    }
    size_t blocks = raw / 65535 + 2;
    size_t zcap = 2 + raw + blocks * 5 + 4;
    size_t cap = 8 + 25 + (12 + zcap) + 12 + 64;
    uint8_t *out = (uint8_t *)malloc(cap);
    if (!out) {
        free(rawbuf);
        return false;
    }
    uint8_t *p = out;
    memcpy(p, "\x89PNG\r\n\x1a\n", 8);
    p += 8;

    /* IHDR */
    put_be(p, 13);
    memcpy(p + 4, "IHDR", 4);
    put_be(p + 8, (uint32_t)w);
    put_be(p + 12, (uint32_t)h);
    p[16] = 8;  /* bits por canal */
    p[17] = 6;  /* RGBA */
    p[18] = 0;  /* deflate */
    p[19] = 0;  /* filtro adaptativo */
    p[20] = 0;  /* sin entrelazado */
    put_be(p + 21, crc32_of(p + 4, 17));
    p += 25;

    /* IDAT: zlib con bloques almacenados. */
    uint8_t *idat_len = p;
    p += 8;
    uint8_t *z = p;
    z[0] = 0x78;
    z[1] = 0x01;
    size_t zn = 2;
    size_t off = 0;
    while (off < raw) {
        size_t n = raw - off;
        if (n > 65535) n = 65535;
        int final = (off + n >= raw);
        z[zn++] = (uint8_t)(final ? 1 : 0);
        z[zn++] = (uint8_t)(n & 0xFFu);
        z[zn++] = (uint8_t)((n >> 8) & 0xFFu);
        z[zn++] = (uint8_t)(~n & 0xFFu);
        z[zn++] = (uint8_t)((~n >> 8) & 0xFFu);
        memcpy(z + zn, rawbuf + off, n);
        zn += n;
        off += n;
    }
    uint32_t ad = adler32_of(rawbuf, raw);
    z[zn++] = (uint8_t)(ad >> 24);
    z[zn++] = (uint8_t)(ad >> 16);
    z[zn++] = (uint8_t)(ad >> 8);
    z[zn++] = (uint8_t)ad;
    put_be(idat_len, (uint32_t)zn);
    memcpy(idat_len + 4, "IDAT", 4);
    put_be(idat_len + 8 + zn, crc32_of(idat_len + 4, 4 + zn));
    p = idat_len + 8 + zn + 4;

    /* IEND */
    put_be(p, 0);
    memcpy(p + 4, "IEND", 4);
    put_be(p + 8, crc32_of(p + 4, 4));
    p += 12;

    size_t total = (size_t)(p - out);
    bool ok = plat_export_file(name, out, total);
    free(rawbuf);
    free(out);
    return ok;
}

static int color_near(uint32_t a, uint32_t b, int tol) {
    int dr = (int)((a >> 16) & 255) - (int)((b >> 16) & 255);
    int dg = (int)((a >> 8) & 255) - (int)((b >> 8) & 255);
    int db = (int)(a & 255) - (int)(b & 255);
    return dr * dr + dg * dg + db * db <= tol * tol;
}

bool export_png_keyed(const char *name, const uint32_t *bgra, int w, int h,
                      uint32_t key, int tolerance) {
    if (!bgra || w <= 0 || h <= 0) return false;
    size_t n = (size_t)w * (size_t)h;
    uint32_t *copy = (uint32_t *)malloc(n * 4);
    int *stack = (int *)malloc(n * sizeof(int));
    if (!copy || !stack) {
        free(copy);
        free(stack);
        return false;
    }
    memcpy(copy, bgra, n * 4);
    int sp = 0;
    for (int x = 0; x < w; x++) {
        int idx[2] = {x, (h - 1) * w + x};
        for (int k = 0; k < 2; k++) {
            uint32_t c = copy[idx[k]];
            if ((c >> 24) != 0 && color_near(c, key, tolerance)) {
                copy[idx[k]] = c & 0x00FFFFFFu;
                stack[sp++] = idx[k];
            }
        }
    }
    for (int y = 0; y < h; y++) {
        int idx[2] = {y * w, y * w + w - 1};
        for (int k = 0; k < 2; k++) {
            uint32_t c = copy[idx[k]];
            if ((c >> 24) != 0 && color_near(c, key, tolerance)) {
                copy[idx[k]] = c & 0x00FFFFFFu;
                stack[sp++] = idx[k];
            }
        }
    }
    while (sp > 0) {
        int p = stack[--sp];
        int x = p % w, y = p / w;
        const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
        for (int k = 0; k < 4; k++) {
            int nx = x + dx[k], ny = y + dy[k];
            if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
            int q = ny * w + nx;
            uint32_t c = copy[q];
            if ((c >> 24) != 0 && color_near(c, key, tolerance)) {
                copy[q] = c & 0x00FFFFFFu;
                stack[sp++] = q;
            }
        }
    }
    bool ok = export_png(name, copy, w, h);
    free(copy);
    free(stack);
    return ok;
}
