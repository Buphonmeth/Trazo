/**
 * @file tags.c
 * @brief Etiquetas de generación: anime sexy, figura femenina y encuadre.
 */
#include "tags.h"

#include <stdio.h>
#include <string.h>

/* --- Tablas ------------------------------------------------------------- */

static const char *const style_tags[ST_COUNT] = {
    "american comic, graphic novel, bold ink lines, dynamic shading",
    "shounen manga, manga style, dynamic lineart, screentone",
    "shoujo manga, delicate lineart, sparkle eyes, soft screentone",
    "bande dessinee, european comic, clean lineart, flat colors",
    "seinen manga, detailed lineart, realistic proportions",
    "adult graphic novel, mature mood, muted palette, painterly",
    "minimal lineart, clean ink, monochrome, elegant",
    "noir comic, high contrast inking, dramatic shadows",
    "korean webtoon, manhwa style, soft cel shading, clean lines",
    "anime, ecchi, hentai art style, glossy skin, soft shading, "
    "blush, large detailed eyes, fine lineart",
};

static const char *const outfit_tags[OUTFIT_COUNT] = {
    "black leather jacket, t-shirt, jeans, boots",
    "fantasy tunic, sash, leather belt, boots",
    "plate armor, greaves, pauldrons, gauntlets",
    "long trench coat, detective outfit, fedora",
    "oversized hoodie, joggers, sneakers",
    "elegant evening dress, cocktail dress, heels",
    "tailored suit, dress shirt, tie, dress shoes",
    "martial arts gi, sleeveless, barefoot",
    "button-up shirt, trousers, belt",
    "vest over shirt, rolled sleeves, trousers",
    "form-fitting jumpsuit, workwear, zipper",
    "parka with hood, winter pants, gloves",
};

static const char *const hair_tags[HAIR_COUNT] = {
    "short hair, cropped bob",
    "medium hair, shoulder length",
    "ponytail, tied hair",
    "layered hair, long hair, side bangs",
    "curly hair, voluminous curls",
    "hair bun, updo, slicked back",
    "undercut, shaved side, short hair",
    "very long hair, straight hair",
};

static const char *const skin_tags[8] = {
    "porcelain skin, fair skin",
    "pale skin, light skin",
    "fair skin, natural tone",
    "light tan skin, sun-kissed",
    "tan skin, warm tone",
    "olive skin, warm undertone",
    "brown skin, deep tone",
    "dark skin, rich deep tone",
};

static const char *const level_tags[TAG_LEVEL_COUNT - 1] = {
    /* TAG_SEXY */
    "sexy, alluring, seductive woman, curvy figure, narrow waist, "
    "wide hips, thick thighs, soft skin, glossy lips, sultry expression, "
    "half-lidded eyes, looking at viewer, confident",
    /* TAG_BOUDOIR */
    "lingerie, lace, garter belt, stockings, high heels, sheer fabric, "
    "boudoir photography, bare shoulders, collarbone, cleavage, "
    "arched back, parted lips, intimate lighting, soft shadows",
};

static const char *const pose_tags[POSE_COUNT] = {
    "standing, arms at sides, neutral expression",
    "contrapposto, hip sway, relaxed pose, weight on one leg",
    "walking, mid-stride, dynamic pose",
    "action pose, dynamic movement, motion",
    "hand on hip, cocked hip, confident pose",
    "arched back, chest out, standing pose",
    "looking over shoulder, from behind, glance back",
    "runway pose, fashion model, one leg forward",
    "fight stance, combat pose, ready to strike",
    "pin-up pose, one leg bent, playful",
    "seductive pose, shoulders back, hip pushed forward",
    "stretching, arms up, long torso",
    "dancing, swaying hips, dynamic pose",
    "reclining, lying down, relaxed pose",
};

static const char *const quality_tags =
    "masterpiece, best quality, highly detailed, absurdres, highres, "
    "sharp focus, detailed face, beautiful detailed eyes, detailed skin";

static const char *const camera_tags =
    "solo, full body shot, standing, from front, looking at viewer, "
    "plain background, centered composition, soft studio lighting, "
    "rim light, subtle shadows";

static const char *const negative_tags =
    "lowres, worst quality, low quality, normal quality, blurry, "
    "jpeg artifacts, bad anatomy, bad hands, missing fingers, "
    "extra digits, extra limbs, fused fingers, long neck, deformed, "
    "mutated, ugly, duplicate, cropped, out of frame, watermark, "
    "signature, username, text, logo, child, loli, minor, shota";

/* --- Utilidades --------------------------------------------------------- */

static void push(char *buf, size_t cap, const char *tag) {
    if (!buf || !tag || !tag[0]) return;
    size_t n = strlen(buf);
    if (n + 1 >= cap) return;
    if (n > 0) {
        if (n + 2 >= cap) return;
        buf[n++] = ',';
        buf[n++] = ' ';
        buf[n] = 0;
    }
    size_t room = cap - n - 1;
    size_t add = strlen(tag);
    if (add > room) add = room;
    memcpy(buf + n, tag, add);
    buf[n + add] = 0;
}

static void push_if(char *buf, size_t cap, int cond, const char *tag) {
    if (cond) push(buf, cap, tag);
}

static int clamp_level(int level) {
    if (level < 0) return 0;
    if (level >= TAG_LEVEL_COUNT) return TAG_LEVEL_COUNT - 1;
    return level;
}

/* --- API ---------------------------------------------------------------- */

const char *tags_style(int style) {
    if (style < 0 || style >= ST_COUNT) style = 0;
    return style_tags[style];
}

const char *tags_outfit(int outfit) {
    if (outfit < 0 || outfit >= OUTFIT_COUNT) outfit = 0;
    return outfit_tags[outfit];
}

const char *tags_hair(int hair) {
    if (hair < 0 || hair >= HAIR_COUNT) hair = 0;
    return hair_tags[hair];
}

const char *tags_skin(int skin) {
    if (skin < 0 || skin > 7) skin = 2;
    return skin_tags[skin];
}

const char *tags_pose(int pose) {
    if (pose < 0 || pose >= POSE_COUNT) pose = POSE_NEUTRAL;
    return pose_tags[pose];
}

int tags_suggest_level(const CharSpec *c) {
    if (!c) return TAG_NEUTRO;
    if (c->style == ST_HENTAI) return TAG_BOUDOIR;
    if (c->hip > 0.25f || c->chest > 0.25f) return TAG_SEXY;
    return TAG_NEUTRO;
}

void tags_build(const CharSpec *c, int level, int pose, TagPrompt *out) {
    if (!out) return;
    memset(out, 0, sizeof(*out));
    if (!c) {
        snprintf(out->positive, sizeof(out->positive), "%s", quality_tags);
        snprintf(out->negative, sizeof(out->negative), "%s", negative_tags);
        return;
    }
    level = clamp_level(level);
    out->level = level;

    /* 1. Calidad y sujeto. */
    push(out->positive, sizeof(out->positive), quality_tags);
    bool male = c->body == BODY_MASC || (c->shoulder > 0.30f &&
                                         c->chest < 0.05f &&
                                         c->hip < 0.10f);
    push(out->positive, sizeof(out->positive),
         male ? "1boy, solo, adult male, handsome face"
              : "1girl, solo, adult woman, beautiful face");
    push_if(out->positive, sizeof(out->positive), c->build > 0.35f,
            "muscular build");
    push_if(out->positive, sizeof(out->positive), c->build < -0.30f,
            "slender build, slim");

    /* 2. Estilo. */
    push(out->positive, sizeof(out->positive), tags_style(c->style));

    /* 3. Silueta femenina derivada de medidas, no de etiquetas étnicas. */
    if (!male) {
        push_if(out->positive, sizeof(out->positive), c->waist < -0.15f,
                "narrow waist, slim waist");
        push_if(out->positive, sizeof(out->positive), c->hip > 0.15f,
                "wide hips, curvy figure, thick thighs");
        push_if(out->positive, sizeof(out->positive), c->chest > 0.15f,
                "full bust, cleavage, prominent curves");
        push_if(out->positive, sizeof(out->positive), c->hip > 0.40f,
                "hourglass figure");
    } else {
        push_if(out->positive, sizeof(out->positive), c->shoulder > 0.20f,
                "broad shoulders, athletic build");
    }

    /* 4. Ropa y piel. */
    push(out->positive, sizeof(out->positive), tags_outfit(c->outfit));
    push(out->positive, sizeof(out->positive), tags_skin(c->skin));

    /* 5. Cabello y rostro. */
    push(out->positive, sizeof(out->positive), tags_hair(c->hair));
    push_if(out->positive, sizeof(out->positive), c->eyes >= 3,
            "large detailed eyes, expressive eyes");
    push_if(out->positive, sizeof(out->positive), c->lip > 1.0f,
            "full lips, glossy lips");
    push_if(out->positive, sizeof(out->positive), c->jaw == 0,
            "soft jawline, delicate face");

    /* 6. Pose elegida por el usuario. */
    push(out->positive, sizeof(out->positive), tags_pose(pose));
    push_if(out->positive, sizeof(out->positive), c->lean > 0.25f,
            "contrapposto, hip sway");
    push_if(out->positive, sizeof(out->positive), c->stance > 0.45f,
            "wide stance, legs apart");
    push_if(out->positive, sizeof(out->positive), c->arm_r > 0.40f ||
                c->arm_l > 0.40f, "hand on hip, arm raised");
    push_if(out->positive, sizeof(out->positive), c->head_tilt > 0.30f,
            "head tilt, looking over shoulder");
    push_if(out->positive, sizeof(out->positive), c->head_tilt < -0.30f,
            "chin down, glance upward");

    /* 7. Nivel sensual. */
    if (level >= TAG_SEXY) {
        push(out->positive, sizeof(out->positive), level_tags[level - 1]);
        push_if(out->positive, sizeof(out->positive),
                c->style == ST_HENTAI,
                "ecchi, seductive, glossy skin, blush, sweaty skin");
    }
    if (level >= TAG_BOUDOIR) {
        push_if(out->positive, sizeof(out->positive), male == 0,
                "lingerie set, see-through fabric, thigh-highs");
    }

    /* 8. Cámara. */
    push(out->positive, sizeof(out->positive), camera_tags);

    /* 9. Negativo. */
    snprintf(out->negative, sizeof(out->negative), "%s", negative_tags);
    if (level >= TAG_SEXY)
        push(out->negative, sizeof(out->negative),
             "extra clothing layers, bulky clothing, flat chest");
    if (level >= TAG_BOUDOIR)
        push(out->negative, sizeof(out->negative),
             "fully clothed, winter coat, armor");
}
