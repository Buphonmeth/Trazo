/**
 * @file aesthetic.c
 * @brief Lee el perfil estético del lote y lo vuelca en CharSpec.
 */
#include "aesthetic.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "palette.h"

#define AESTHETIC_FILE                                                         \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"       \
    "refs_privadas\\estetica_perfil.txt"

static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static uint32_t parse_hex(const char *s) {
    while (*s == '#' || *s == ' ') s++;
    int v[6];
    for (int i = 0; i < 6; i++) {
        v[i] = hex_val(s[i]);
        if (v[i] < 0) return 0;
    }
    return ((uint32_t)(v[0] * 16 + v[1]) << 24) |
           ((uint32_t)(v[2] * 16 + v[3]) << 16) |
           ((uint32_t)(v[4] * 16 + v[5]) << 8) | 0xFFu;
}

static int parse_shading(const char *v) {
    if (!strcmp(v, "cel")) return SHADE_CEL;
    if (!strcmp(v, "hatch")) return SHADE_HATCH;
    if (!strcmp(v, "tone")) return SHADE_TONE;
    if (!strcmp(v, "flat")) return SHADE_FLAT;
    return SHADE_TONE;
}

static int parse_bg(const char *v) {
    if (!strcmp(v, "papel") || !strcmp(v, "paper")) return BG_PAPER;
    if (!strcmp(v, "semitono") || !strcmp(v, "halftone")) return BG_HALFTONE;
    if (!strcmp(v, "degradado") || !strcmp(v, "speed")) return BG_SPEED;
    if (!strcmp(v, "ambiente") || !strcmp(v, "vineta") ||
        !strcmp(v, "vignette"))
        return BG_VIGNETTE;
    return BG_VIGNETTE;
}

static int parse_ink(const char *v) {
    if (!strcmp(v, "rough")) return INK_ROUGH;
    if (!strcmp(v, "heavy")) return INK_HEAVY;
    return INK_CLEAN;
}

bool aesthetic_load(Aesthetic *a, const char *file) {
    if (!a) return false;
    memset(a, 0, sizeof(*a));
    const char *path = file && file[0] ? file : AESTHETIC_FILE;
    FILE *f = fopen(path, "rb");
    if (!f) f = fopen("refs_privadas/estetica_perfil.txt", "rb");
    if (!f) f = fopen("assets/estetica_perfil.txt", "rb");
    if (!f) return false;
    char line[1024];
    while (fgets(line, sizeof(line), f)) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        char *eq = strchr(line, '=');
        if (!eq) continue;
        *eq = 0;
        const char *k = line, *v = eq + 1;
        if (!strcmp(k, "count")) a->count = atoi(v);
        else if (!strcmp(k, "paleta")) {
            char tmp[1024];
            snprintf(tmp, sizeof(tmp), "%s", v);
            char *p = tmp;
            while (p && *p && a->n_palette < AESTHETIC_MAX) {
                char *comma = strchr(p, ',');
                if (comma) *comma = 0;
                uint32_t c = parse_hex(p);
                if (c) a->palette[a->n_palette++] = c;
                p = comma ? comma + 1 : NULL;
            }
        } else if (!strcmp(k, "shading")) a->shading = parse_shading(v);
        else if (!strcmp(k, "fondo")) {
            a->bg = parse_bg(v);
            snprintf(a->fondo, sizeof(a->fondo), "%s", v);
        }
        else if (!strcmp(k, "tinta")) a->ink = parse_ink(v);
        else if (!strcmp(k, "temperatura"))
            snprintf(a->temperatura, sizeof(a->temperatura), "%s", v);
        else if (!strcmp(k, "contraste"))
            snprintf(a->contraste, sizeof(a->contraste), "%s", v);
        else if (!strcmp(k, "saturacion"))
            snprintf(a->saturacion, sizeof(a->saturacion), "%s", v);
        else if (!strcmp(k, "textura"))
            snprintf(a->textura, sizeof(a->textura), "%s", v);
        else if (!strcmp(k, "encuadre"))
            snprintf(a->encuadre, sizeof(a->encuadre), "%s", v);
        else if (!strcmp(k, "luz_az")) a->az = (float)atof(v);
        else if (!strcmp(k, "luz_el")) a->el = (float)atof(v);
        else if (!strcmp(k, "luz_int")) a->intensity = (float)atof(v);
        else if (!strcmp(k, "brillo")) a->brillo = (float)atof(v);
        else if (!strcmp(k, "grano")) a->grano = (float)atof(v);
    }
    fclose(f);
    if (a->n_palette == 0) return false;
    if (a->intensity <= 0.0f) a->intensity = 1.0f;
    return true;
}

uint32_t aesthetic_color(const Aesthetic *a, int i) {
    if (!a || i < 0 || i >= a->n_palette) return C_PAPER;
    return a->palette[i];
}

static int nearest_palette(uint32_t c) {
    int r = (int)((c >> 24) & 255), g = (int)((c >> 16) & 255),
        b = (int)((c >> 8) & 255);
    int best = 0, bd = 1 << 30;
    for (int i = 0; i < 12; i++) {
        uint32_t p = char_cloth_color(i, 0);
        int pr = (int)((p >> 24) & 255), pg = (int)((p >> 16) & 255),
            pb = (int)((p >> 8) & 255);
        int d = (r - pr) * (r - pr) + (g - pg) * (g - pg) + (b - pb) * (b - pb);
        if (d < bd) {
            bd = d;
            best = i;
        }
    }
    return best;
}

void aesthetic_apply(const Aesthetic *a, CharSpec *c, float *az, float *el,
                     float *intensity) {
    if (!a || !c) return;
    /* La textura manda: película/grano grueso pide hachura y tinta áspera. */
    if (strstr(a->textura, "pelicula") || strstr(a->textura, "grueso")) {
        c->shading = SHADE_HATCH;
        c->ink = INK_ROUGH;
    } else if (strstr(a->contraste, "alto")) {
        c->shading = SHADE_CEL;
        c->ink = INK_HEAVY;
    } else if (strstr(a->contraste, "bajo")) {
        c->shading = SHADE_FLAT;
        c->ink = INK_CLEAN;
    } else {
        c->shading = SHADE_TONE;
        c->ink = INK_CLEAN;
    }
    c->bg = a->bg;
    if (a->n_palette > 0) c->palette = nearest_palette(a->palette[0]);
    if (az) *az = a->az;
    if (el) *el = a->el;
    if (intensity) *intensity = a->intensity;
    char_validate(c);
}
