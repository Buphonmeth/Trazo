/**
 * @file image.c
 * @brief Decodificador BMP y reducción de escala.
 */
#include "image.h"

#include <stdlib.h>
#include <string.h>

static uint32_t rd32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) |
           ((uint32_t)p[3] << 24);
}

static uint16_t rd16(const uint8_t *p) {
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}

bool image_bmp_decode(const uint8_t *data, size_t size, Image *out) {
    if (!data || !out || size < 54) return false;
    if (data[0] != 'B' || data[1] != 'M') return false;
    uint32_t off = rd32(data + 10);
    uint32_t hdr = rd32(data + 14);
    if (hdr < 40) return false;
    int32_t w = (int32_t)rd32(data + 18);
    int32_t h = (int32_t)rd32(data + 22);
    uint16_t bpp = rd16(data + 28);
    uint32_t comp = rd32(data + 30);
    if (w <= 0 || w > 8192 || h == 0 || h < -8192 || h > 8192) return false;
    if (comp != 0) return false;
    if (bpp != 24 && bpp != 32) return false;
    int top_down = h < 0;
    if (h < 0) h = -h;
    if (h > 8192) return false;
    size_t stride = ((size_t)w * (size_t)bpp + 31u) / 32u * 4u;
    size_t need = (size_t)off + stride * (size_t)h;
    if (need > size) return false;
    uint8_t *px = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
    if (!px) return false;
    int bytes = bpp / 8;
    for (int y = 0; y < h; y++) {
        int sy = top_down ? y : (h - 1 - y);
        const uint8_t *row = data + off + (size_t)sy * stride;
        uint8_t *dst = px + (size_t)y * (size_t)w * 4;
        for (int x = 0; x < w; x++) {
            const uint8_t *s = row + (size_t)x * (size_t)bytes;
            dst[x * 4 + 0] = s[2];
            dst[x * 4 + 1] = s[1];
            dst[x * 4 + 2] = s[0];
            dst[x * 4 + 3] = (bytes == 4) ? s[3] : 255;
            if (bytes == 4 && s[3] == 0) {
                dst[x * 4 + 0] = s[2];
                dst[x * 4 + 1] = s[1];
                dst[x * 4 + 2] = s[0];
                dst[x * 4 + 3] = 255;
            }
        }
    }
    out->w = w;
    out->h = h;
    out->rgba = px;
    return true;
}

void image_downscale(Image *img, int max_dim) {
    if (!img || !img->rgba || max_dim < 32) return;
    int m = img->w > img->h ? img->w : img->h;
    if (m <= max_dim) return;
    float s = (float)max_dim / (float)m;
    int nw = (int)((float)img->w * s + 0.5f);
    int nh = (int)((float)img->h * s + 0.5f);
    if (nw < 1) nw = 1;
    if (nh < 1) nh = 1;
    uint8_t *dst = (uint8_t *)malloc((size_t)nw * (size_t)nh * 4);
    if (!dst) return;
    for (int y = 0; y < nh; y++) {
        int sy0 = y * img->h / nh;
        int sy1 = (y + 1) * img->h / nh;
        if (sy1 <= sy0) sy1 = sy0 + 1;
        if (sy1 > img->h) sy1 = img->h;
        for (int x = 0; x < nw; x++) {
            int sx0 = x * img->w / nw;
            int sx1 = (x + 1) * img->w / nw;
            if (sx1 <= sx0) sx1 = sx0 + 1;
            if (sx1 > img->w) sx1 = img->w;
            uint32_t r = 0, g = 0, b = 0, a = 0, n = 0;
            for (int yy = sy0; yy < sy1; yy++) {
                const uint8_t *row = img->rgba + ((size_t)yy * (size_t)img->w +
                                                  (size_t)sx0) * 4;
                for (int xx = sx0; xx < sx1; xx++) {
                    r += row[0];
                    g += row[1];
                    b += row[2];
                    a += row[3];
                    n++;
                    row += 4;
                }
            }
            if (!n) n = 1;
            uint8_t *d = dst + ((size_t)y * (size_t)nw + (size_t)x) * 4;
            d[0] = (uint8_t)(r / n);
            d[1] = (uint8_t)(g / n);
            d[2] = (uint8_t)(b / n);
            d[3] = (uint8_t)(a / n);
        }
    }
    free(img->rgba);
    img->rgba = dst;
    img->w = nw;
    img->h = nh;
}

void image_free(Image *img) {
    if (!img) return;
    free(img->rgba);
    img->rgba = NULL;
    img->w = img->h = 0;
}
