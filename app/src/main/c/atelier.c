/**
 * @file atelier.c
 * @brief Canon, crítica y filtros de valor inspirados en AtelierSight.
 */
#include "atelier.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "palette.h"

static const struct {
    const char *name;
    float heads;
    float ratio;
    float waist;
    float muscle;
    int silhouette;
    int style;
} CANONS[AT_CANON_COUNT] = {
    { "Sin canon", 7.5f, 1.25f, 0.75f, 0.45f, SIL_NATURAL, ST_NOVELA },
    { "8H Heroico", 8.0f, 1.42f, 0.80f, 0.85f, SIL_ATLETICA, ST_AMERICANO },
    { "7.5H Natural", 7.5f, 1.25f, 0.75f, 0.45f, SIL_NATURAL, ST_NOVELA },
    { "7.5H Curva", 7.5f, 1.02f, 0.68f, 0.35f, SIL_CURVA, ST_SHOJO },
    { "7H Seinen", 7.0f, 1.30f, 0.75f, 0.55f, SIL_ESBELTA, ST_SEINEN },
    { "6.5H Anime", 6.5f, 1.20f, 0.72f, 0.40f, SIL_NATURAL, ST_SHOJO },
    { "2.5H Chibi", 2.5f, 1.04f, 0.85f, 0.20f, SIL_NATURAL, ST_SHOJO },
};

const char *atelier_canon_name(AtelierCanon c) {
    if (c < 0 || c >= AT_CANON_COUNT) return "Sin canon";
    return CANONS[c].name;
}

float atelier_canon_heads(AtelierCanon c) {
    if (c < 0 || c >= AT_CANON_COUNT) return 7.5f;
    return CANONS[c].heads;
}

float atelier_canon_ratio(AtelierCanon c) {
    if (c < 0 || c >= AT_CANON_COUNT) return 1.25f;
    return CANONS[c].ratio;
}

void atelier_evaluate(const PhotoAnalysis *an, AtelierCanon canon,
                      AtelierReport *out) {
    if (!out) return;
    memset(out, 0, sizeof(*out));
    if (canon <= AT_CANON_OFF) canon = AT_CANON_NATURAL_75;
    float th = CANONS[canon].heads, tr = CANONS[canon].ratio;
    float tw = CANONS[canon].waist;
    out->target_heads = th;
    out->target_ratio = tr;
    if (!an) {
        out->score = 0;
        snprintf(out->headline, sizeof(out->headline),
                 "Carga una referencia en Foto para analizar.");
        return;
    }
    float mh = an->heads > 0.1f ? an->heads : th;
    float sr = an->shoulder_hip > 0.1f ? an->shoulder_hip : tr;
    float wr = an->waist_hip > 0.1f ? an->waist_hip : tw;
    float eh = fabsf(mh - th) / th;
    float er = fabsf(sr - tr) / tr;
    float ew = fabsf(wr - tw) / tw;
    float conf = an->confidence > 0.05f ? an->confidence : 0.5f;
    float score = 100.0f - eh * 48.0f - er * 28.0f - ew * 14.0f -
                  (1.0f - conf) * 10.0f;
    if (score < 0) score = 0;
    if (score > 100) score = 100;
    out->score = score;
    snprintf(out->headline, sizeof(out->headline),
             "%s: %.0f%% de ajuste · %.1fH frente a %.1fH",
             CANONS[canon].name, (double)score, (double)mh, (double)th);

    int n = 0;
    if (eh > 0.08f) {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Cabeza: %.1fH medidos frente a %.1fH. %s",
                 (double)mh, (double)th,
                 mh > th ? "Reduce el cráneo o alarga el cuerpo."
                         : "Aumenta el cráneo o acorta las piernas.");
    } else {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Cabeza: %.1fH, dentro del canon %s.", (double)mh,
                 CANONS[canon].name);
    }
    if (er > 0.06f) {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Hombro/cadera: %.2f frente a %.2f. %s",
                 (double)sr, (double)tr,
                 sr > tr ? "Estrecha hombros o ensancha cadera."
                         : "Ensancha hombros o reduce cadera.");
    } else {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Hombro/cadera: %.2f, equilibrado.", (double)sr);
    }
    if (ew > 0.08f) {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Cintura/cadera: %.2f frente a %.2f. Ajusta cintura y cadera.",
                 (double)wr, (double)tw);
    } else {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Cintura/cadera: %.2f, correcta.", (double)wr);
    }
    if (an->shoulder_tilt > 2.0f || an->hip_tilt > 2.0f) {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Inclinación: hombros %.1f°, cadera %.1f°. Revisa el contraposto.",
                 (double)an->shoulder_tilt, (double)an->hip_tilt);
    } else {
        snprintf(out->notes[n++], sizeof(out->notes[0]),
                 "Inclinación de hombros y cadera equilibrada.");
    }
    out->n_notes = n;
}

void atelier_apply_canon(CharSpec *c, AtelierCanon canon) {
    if (!c) return;
    if (canon <= AT_CANON_OFF) canon = AT_CANON_NATURAL_75;
    char_apply_style(c, CANONS[canon].style);
    c->heads = CANONS[canon].heads;
    if (c->heads < 6.0f) c->heads = 6.0f; /* el motor actual no dibuja chibi */
    char_apply_silhouette(c, CANONS[canon].silhouette);
    if (canon == AT_CANON_CURVY_75) c->body = BODY_FEM;
    if (canon == AT_CANON_HEROIC_8) c->body = BODY_MASC;
    c->eyes = 3;
    c->eye_size = 1.12f;
    c->shading = SHADE_CEL;
    char_validate(c);
}

bool atelier_transform(const Image *src, Image *dst, AtelierValue mode) {
    if (!src || !dst || !src->rgba || src->w <= 0 || src->h <= 0) return false;
    memset(dst, 0, sizeof(*dst));
    size_t n = (size_t)src->w * (size_t)src->h;
    dst->rgba = (uint8_t *)malloc(n * 4);
    if (!dst->rgba) return false;
    dst->w = src->w;
    dst->h = src->h;
    for (size_t i = 0; i < n; i++) {
        uint8_t r = src->rgba[i * 4], g = src->rgba[i * 4 + 1],
                b = src->rgba[i * 4 + 2], a = src->rgba[i * 4 + 3];
        float y = (0.2126f * r + 0.7152f * g + 0.0722f * b) / 255.0f;
        if (mode == AT_VALUE_NORMAL) {
            dst->rgba[i * 4] = r;
            dst->rgba[i * 4 + 1] = g;
            dst->rgba[i * 4 + 2] = b;
        } else if (mode == AT_VALUE_NOTAN) {
            uint8_t v = y > 0.48f ? 255 : 0;
            dst->rgba[i * 4] = dst->rgba[i * 4 + 1] = dst->rgba[i * 4 + 2] = v;
        } else if (mode == AT_VALUE_POSTER3 || mode == AT_VALUE_POSTER5) {
            int levels = mode == AT_VALUE_POSTER3 ? 3 : 5;
            int q = (int)(y * (levels - 1) + 0.5f);
            uint8_t v = (uint8_t)(255 * q / (levels - 1));
            dst->rgba[i * 4] = dst->rgba[i * 4 + 1] = dst->rgba[i * 4 + 2] = v;
        } else {
            uint8_t v = (uint8_t)(y * 255.0f + 0.5f);
            dst->rgba[i * 4] = dst->rgba[i * 4 + 1] = dst->rgba[i * 4 + 2] = v;
        }
        dst->rgba[i * 4 + 3] = a;
    }
    return true;
}

void atelier_draw_grid(Ui *u, UiRect r, AtelierGrid grid, uint32_t rgba) {
    if (!u || grid == AT_GRID_NONE) return;
    float x = r.x, y = r.y, w = r.w, h = r.h;
    if (grid == AT_GRID_CENTER) {
        ui_line(u, x + w * 0.5f, y, x + w * 0.5f, y + h, 1.0f, rgba);
        ui_line(u, x, y + h * 0.5f, x + w, y + h * 0.5f, 1.0f, rgba);
        ui_rrect_outline(u, ui_inset(r, w * 0.06f, h * 0.06f), 4.0f, 1.0f,
                         rgba);
        return;
    }
    float a = grid == AT_GRID_PHI ? 0.382f : 1.0f / 3.0f;
    float b = grid == AT_GRID_PHI ? 0.618f : 2.0f / 3.0f;
    ui_line(u, x + w * a, y, x + w * a, y + h, 1.0f, rgba);
    ui_line(u, x + w * b, y, x + w * b, y + h, 1.0f, rgba);
    ui_line(u, x, y + h * a, x + w, y + h * a, 1.0f, rgba);
    ui_line(u, x, y + h * b, x + w, y + h * b, 1.0f, rgba);
}
