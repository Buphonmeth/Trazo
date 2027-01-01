/**
 * @file ref_style.c
 * @brief Puente entre una referencia Nekos y el avatar procedural.
 */
#include "ref_style.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "palette.h"

static bool has_tag(const char *tags, const char *tag) {
    size_t n = strlen(tag);
    const char *p = tags;
    while (p && *p) {
        const char *hit = strstr(p, tag);
        if (!hit) break;
        bool left = hit == tags || hit[-1] == ',';
        bool right = hit[n] == 0 || hit[n] == ',';
        if (left && right) return true;
        p = hit + n;
    }
    return false;
}

static uint32_t parse_hex(const char *s) {
    if (!s) return 0;
    while (*s == ' ' || *s == '#') s++;
    char *end = NULL;
    unsigned long v = strtoul(s, &end, 16);
    if (end == s) return 0;
    return (uint32_t)(v & 0xFFFFFFu) << 8 | 0xFFu;
}

static int dist_rgb(uint32_t a, uint32_t b) {
    int ar = (int)((a >> 24) & 255), ag = (int)((a >> 16) & 255),
        ab = (int)((a >> 8) & 255);
    int br = (int)((b >> 24) & 255), bg = (int)((b >> 16) & 255),
        bb = (int)((b >> 8) & 255);
    return (ar - br) * (ar - br) + (ag - bg) * (ag - bg) +
           (ab - bb) * (ab - bb);
}

bool ref_style_load(const char *image_path, RefStyle *out) {
    if (!image_path || !out) return false;
    memset(out, 0, sizeof(*out));
    char path[600];
    snprintf(path, sizeof(path), "%s.style", image_path);
    FILE *f = fopen(path, "rb");
    if (!f) return false;
    char line[1024];
    while (fgets(line, sizeof(line), f)) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        char *cr = strchr(line, '\r');
        if (cr) *cr = 0;
        char *eq = strchr(line, '=');
        if (!eq) continue;
        *eq = 0;
        const char *k = line, *v = eq + 1;
        if (!strcmp(k, "tags")) {
            snprintf(out->tags, sizeof(out->tags), "%s", v);
        } else if (!strcmp(k, "artist")) {
            snprintf(out->artist, sizeof(out->artist), "%s", v);
        } else if (!strcmp(k, "primary")) {
            out->primary = parse_hex(v);
        } else if (!strcmp(k, "hair")) {
            out->hair = parse_hex(v);
        } else if (!strcmp(k, "skin")) {
            out->skin = parse_hex(v);
        } else if (!strcmp(k, "outfit")) {
            out->outfit = parse_hex(v);
        } else if (!strcmp(k, "eye")) {
            out->eye = parse_hex(v);
        } else if (!strcmp(k, "palette")) {
            char *p = (char *)v;
            while (p && *p && out->n_palette < 8) {
                char *comma = strchr(p, ',');
                if (comma) *comma = 0;
                out->palette[out->n_palette++] = parse_hex(p);
                p = comma ? comma + 1 : NULL;
            }
        }
    }
    fclose(f);
    return out->tags[0] || out->primary;
}

static int nearest_palette(uint32_t target) {
    int best = 0, bestd = 1 << 30;
    for (int i = 0; i < 6; i++) {
        int d = dist_rgb(target, char_cloth_color(i, 0));
        if (d < bestd) { bestd = d; best = i; }
    }
    return best;
}

static int nearest_hair(uint32_t target) {
    int best = 0, bestd = 1 << 30;
    for (int i = 0; i < 6; i++) {
        int d = dist_rgb(target, char_hair_color(i, 0));
        if (d < bestd) { bestd = d; best = i; }
    }
    return best;
}

static int nearest_skin(uint32_t target) {
    int best = 0, bestd = 1 << 30;
    for (int i = 0; i < 8; i++) {
        int d = dist_rgb(target, char_skin_color(i, 0));
        if (d < bestd) { bestd = d; best = i; }
    }
    return best;
}

static uint32_t most_saturated(const RefStyle *st) {
    uint32_t best = st->primary;
    int bests = -1;
    for (int i = 0; i < st->n_palette; i++) {
        uint32_t c = st->palette[i];
        int r = (int)((c >> 24) & 255), g = (int)((c >> 16) & 255),
            b = (int)((c >> 8) & 255);
        int mx = r > g ? (r > b ? r : b) : (g > b ? g : b);
        int mn = r < g ? (r < b ? r : b) : (g < b ? g : b);
        if (mx - mn > bests) { bests = mx - mn; best = c; }
    }
    return best;
}

void ref_style_apply(const RefStyle *st, CharSpec *c) {
    if (!st || !c) return;
    const char *t = st->tags;
    bool fem = has_tag(t, "girl") || has_tag(t, "woman") ||
               has_tag(t, "female");
    bool masc = has_tag(t, "boy") || has_tag(t, "man") ||
                has_tag(t, "male");

    if (has_tag(t, "hentai") || has_tag(t, "ecchi") ||
        has_tag(t, "nsfw"))
        char_apply_style(c, ST_HENTAI);
    else if (has_tag(t, "shoujo") || has_tag(t, "shojo") || fem)
        char_apply_style(c, ST_SHOJO);
    else if (has_tag(t, "shounen") || has_tag(t, "shonen") || masc)
        char_apply_style(c, ST_SHONEN);
    else
        char_apply_style(c, ST_ADULTO);

    c->body = fem ? BODY_FEM : (masc ? BODY_MASC : BODY_NEUTRO);

    if (has_tag(t, "sitting") || has_tag(t, "lying"))
        char_apply_pose(c, POSE_RECLINADA);
    else if (has_tag(t, "arms_up") || has_tag(t, "stretching"))
        char_apply_pose(c, POSE_ESTIRAMIENTO);
    else if (has_tag(t, "looking_back") || has_tag(t, "from_behind"))
        char_apply_pose(c, POSE_MIRADA);
    else if (has_tag(t, "walking"))
        char_apply_pose(c, POSE_CAMINAR);
    else
        char_apply_pose(c, POSE_MODELO);

    if (has_tag(t, "long_hair") || has_tag(t, "very_long_hair") ||
        has_tag(t, "twin_tails") || has_tag(t, "ponytail"))
        c->hair = has_tag(t, "ponytail") || has_tag(t, "twin_tails")
                      ? HAIR_COLETA : HAIR_LARGO;
    else if (has_tag(t, "short_hair"))
        c->hair = HAIR_CORTO;
    else if (has_tag(t, "bun"))
        c->hair = HAIR_MONO;
    else if (has_tag(t, "spiky_hair"))
        c->hair = HAIR_PUNTAS;

    if (has_tag(t, "blonde_hair")) c->hair_color = 2;
    else if (has_tag(t, "black_hair")) c->hair_color = 0;
    else if (has_tag(t, "brown_hair")) c->hair_color = 1;
    else if (has_tag(t, "red_hair")) c->hair_color = 3;
    else if (has_tag(t, "white_hair") || has_tag(t, "grey_hair"))
        c->hair_color = 4;
    else if (has_tag(t, "blue_hair") || has_tag(t, "purple_hair") ||
             has_tag(t, "pink_hair"))
        c->hair_color = 5;
    else if (st->primary)
        c->hair_color = nearest_hair(st->primary);
    if (st->hair) c->hair_color = nearest_hair(st->hair);

    if (has_tag(t, "dark_skin")) c->skin = 5;
    else if (has_tag(t, "tan") || has_tag(t, "tanlines")) c->skin = 4;
    else if (has_tag(t, "pale")) c->skin = 0;
    else c->skin = 2;
    if (st->skin) c->skin = nearest_skin(st->skin);

    if (has_tag(t, "bikini") || has_tag(t, "swimsuit") ||
        has_tag(t, "lingerie") || has_tag(t, "underwear"))
        c->outfit = OUTFIT_TUNICA;
    else if (has_tag(t, "dress") || has_tag(t, "skirt"))
        c->outfit = OUTFIT_VESTIDO;
    else if (has_tag(t, "suit") || has_tag(t, "necktie"))
        c->outfit = OUTFIT_TRAJE;
    else if (has_tag(t, "jacket") || has_tag(t, "coat"))
        c->outfit = OUTFIT_CHAQUETA;
    else if (has_tag(t, "hoodie"))
        c->outfit = OUTFIT_HOODIE;
    else if (has_tag(t, "armor"))
        c->outfit = OUTFIT_ARMADURA;
    else if (has_tag(t, "kimono") || has_tag(t, "yukata"))
        c->outfit = OUTFIT_TUNICA;
    else
        c->outfit = OUTFIT_CAMISA;

    if (has_tag(t, "curvy") || has_tag(t, "thick_thighs") ||
        has_tag(t, "large_breasts") || has_tag(t, "wide_hips"))
        char_apply_silhouette(c, SIL_CURVA);
    else if (has_tag(t, "slim") || has_tag(t, "slender"))
        char_apply_silhouette(c, SIL_ESBELTA);
    else if (has_tag(t, "muscular") || has_tag(t, "abs"))
        char_apply_silhouette(c, SIL_ATLETICA);
    else
        char_apply_silhouette(c, SIL_NATURAL);

    c->bust = 0.30f;
    if (has_tag(t, "large_breasts") || has_tag(t, "huge_breasts"))
        c->bust = 0.90f;
    else if (has_tag(t, "medium_breasts") || has_tag(t, "cleavage"))
        c->bust = 0.55f;
    else if (has_tag(t, "small_breasts"))
        c->bust = 0.22f;
    else if (has_tag(t, "flat_chest"))
        c->bust = 0.06f;
    c->muscle = 0.30f;
    if (has_tag(t, "muscular") || has_tag(t, "muscle") ||
        has_tag(t, "abs") || has_tag(t, "toned") || has_tag(t, "athletic"))
        c->muscle = 0.85f;
    c->thigh = has_tag(t, "thick_thighs") ? 0.60f : 0.0f;
    c->calf = has_tag(t, "thick_calves") ? 0.45f : 0.0f;
    c->arm_w = has_tag(t, "muscular") || has_tag(t, "athletic") ? 0.35f : 0.0f;

    c->heads = 7.2f;
    c->eyes = 3; /* ojos grandes de anime */
    c->eye_size = 1.15f;
    c->eye_tilt = 0.10f;
    c->lip = 1.05f;
    c->shading = SHADE_CEL;
    c->ink = INK_CLEAN;
    if (has_tag(t, "smile") || has_tag(t, "happy"))
        c->mouth = 1;

    if (st->primary) c->palette = nearest_palette(st->primary);
    if (st->outfit) c->palette = nearest_palette(st->outfit);
    else if (st->n_palette > 0)
        c->palette = nearest_palette(most_saturated(st));
    if (st->n_palette > 0) {
        /* El segundo color suele ser el del traje/pelo, no el fondo. */
        int p = nearest_palette(st->palette[0]);
        if (st->n_palette > 1 &&
            dist_rgb(st->palette[0], st->primary) < 300)
            p = nearest_palette(st->palette[1]);
        c->palette = p;
    }
    char_validate(c);
}

static float clamp01(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

void ref_style_apply_geometry(const PhotoAnalysis *an, CharSpec *c) {
    if (!an || !c) return;
    if (an->heads > 4.0f) {
        float h = 0.55f * an->heads + 0.45f * 7.2f;
        if (h < 6.5f) h = 6.5f;
        if (h > 8.8f) h = 8.8f;
        c->heads = h;
    }
    c->lean = clamp01(an->lean, -1.0f, 1.0f);
    c->head_tilt = clamp01(an->head_tilt, -1.0f, 1.0f);
    c->arm_l = clamp01(an->arm_l, -1.0f, 1.0f);
    c->arm_r = clamp01(an->arm_r, -1.0f, 1.0f);
    c->stance = clamp01(an->stance, 0.0f, 1.0f);

    float sr = an->shoulder_hip > 0.1f ? an->shoulder_hip : 1.2f;
    float wr = an->waist_hip > 0.1f ? an->waist_hip : 0.75f;
    float tl = an->torso_leg > 0.1f ? an->torso_leg : 1.25f;
    tl = 1.25f + (tl - 1.25f) * 0.5f;
    c->shoulder = clamp01((sr - 1.05f) * 1.10f, -0.75f, 0.80f);
    c->hip = clamp01((0.80f - wr) * 1.10f, -0.55f, 0.70f);
    c->waist = clamp01((0.75f - wr) * 1.20f, -0.80f, 0.45f);
    c->build = clamp01((tl - 1.25f) * 0.9f, -0.70f, 0.85f);
    c->chest = clamp01((sr - 1.10f) * 0.9f + (0.78f - wr) * 0.8f,
                       -0.65f, 0.85f);
    /* Musculatura: hombros anchos + cintura estrecha = deltoides/abdomen. */
    float muscle = (sr - 1.15f) * 1.5f + (0.80f - wr) * 1.2f +
                   (tl - 1.20f) * 0.35f;
    c->muscle = clamp01(0.15f + muscle * 0.65f, 0.10f, 0.95f);
    c->thigh = clamp01((0.78f - wr) * 1.2f + (1.35f - sr) * 0.4f, -0.5f,
                       0.75f);
    c->arm_w = clamp01((sr - 1.15f) * 1.3f + muscle * 0.25f, -0.5f, 0.8f);

    if (muscle > 0.50f)
        char_apply_silhouette(c, SIL_ATLETICA);
    else if (wr < 0.66f && sr < 1.22f)
        char_apply_silhouette(c, SIL_CURVA);
    else if (muscle < -0.20f && tl > 1.35f)
        char_apply_silhouette(c, SIL_ESBELTA);
    else
        char_apply_silhouette(c, SIL_NATURAL);

    /* La silueta acaba de tocar build/shoulder; reaplica lo medido para que
     * la referencia mande sobre el preset. */
    c->shoulder = clamp01((sr - 1.05f) * 1.10f, -0.75f, 0.80f);
    c->hip = clamp01((0.80f - wr) * 1.10f, -0.55f, 0.70f);
    c->waist = clamp01((0.75f - wr) * 1.20f, -0.80f, 0.45f);
    c->build = clamp01((tl - 1.25f) * 0.9f, -0.70f, 0.85f);
    c->chest = clamp01((sr - 1.10f) * 0.9f + (0.78f - wr) * 0.8f,
                       -0.65f, 0.85f);
    char_validate(c);
}

void ref_style_apply_avatar2d(const RefStyle *st, A2D_Profile *p) {
    if (!st || !p) return;
    const char *t = st->tags;
    if (st->outfit) {
        p->shirt_color = (A2D_Color){ (uint8_t)(st->outfit >> 24),
                                      (uint8_t)(st->outfit >> 16),
                                      (uint8_t)(st->outfit >> 8), 255 };
    } else if (st->n_palette > 0) {
        uint32_t c = most_saturated(st);
        p->shirt_color = (A2D_Color){ (uint8_t)(c >> 24),
                                      (uint8_t)(c >> 16),
                                      (uint8_t)(c >> 8), 255 };
    } else if (st->primary) {
        p->shirt_color = (A2D_Color){ (uint8_t)(st->primary >> 24),
                                      (uint8_t)(st->primary >> 16),
                                      (uint8_t)(st->primary >> 8), 255 };
    }
    if (st->primary) {
        uint32_t c = st->primary;
        p->pants_color = (A2D_Color){ (uint8_t)(c >> 24),
                                      (uint8_t)(c >> 16),
                                      (uint8_t)(c >> 8), 255 };
    }
    if (st->eye) {
        uint32_t c = st->eye;
        p->eye_color = (A2D_Color){ (uint8_t)(c >> 24),
                                    (uint8_t)(c >> 16),
                                    (uint8_t)(c >> 8), 255 };
    }
    if (has_tag(t, "long_hair") || has_tag(t, "very_long_hair"))
        p->hair_style = A2D_HAIR_LONG;
    else if (has_tag(t, "ponytail") || has_tag(t, "twin_tails"))
        p->hair_style = A2D_HAIR_LONG;
    else if (has_tag(t, "short_hair"))
        p->hair_style = A2D_HAIR_SHORT;
    else if (has_tag(t, "bun"))
        p->hair_style = A2D_HAIR_BUN;
    else if (has_tag(t, "spiky_hair"))
        p->hair_style = A2D_HAIR_SPIKY;

    if (has_tag(t, "blonde_hair"))
        p->hair_color = (A2D_Color){ 210, 180, 90, 255 };
    else if (has_tag(t, "white_hair") || has_tag(t, "grey_hair"))
        p->hair_color = (A2D_Color){ 220, 220, 226, 255 };
    else if (has_tag(t, "red_hair"))
        p->hair_color = (A2D_Color){ 165, 55, 35, 255 };
    else if (has_tag(t, "blue_hair") || has_tag(t, "purple_hair") ||
             has_tag(t, "pink_hair"))
        p->hair_color = (A2D_Color){ 80, 90, 170, 255 };
    else if (has_tag(t, "brown_hair"))
        p->hair_color = (A2D_Color){ 72, 44, 28, 255 };
    if (st->hair) {
        p->hair_color = (A2D_Color){ (uint8_t)(st->hair >> 24),
                                     (uint8_t)(st->hair >> 16),
                                     (uint8_t)(st->hair >> 8), 255 };
    }

    if (has_tag(t, "dark_skin"))
        p->skin_color = (A2D_Color){ 120, 80, 58, 255 };
    else if (has_tag(t, "tan") || has_tag(t, "tanlines"))
        p->skin_color = (A2D_Color){ 205, 152, 112, 255 };
    else
        p->skin_color = (A2D_Color){ 246, 214, 192, 255 };
    if (st->skin) {
        p->skin_color = (A2D_Color){ (uint8_t)(st->skin >> 24),
                                     (uint8_t)(st->skin >> 16),
                                     (uint8_t)(st->skin >> 8), 255 };
    }

    if (has_tag(t, "bikini") || has_tag(t, "swimsuit") ||
        has_tag(t, "lingerie"))
        p->expression = A2D_EXPR_HAPPY;
    if (has_tag(t, "smile") || has_tag(t, "happy"))
        p->expression = A2D_EXPR_HAPPY;
}
