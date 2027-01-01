/**
 * @file fastgen.c
 * @brief Generador ligero: intérprete de descripción/tags sin modelo externo.
 */
#include "fastgen.h"

#include <ctype.h>
#include <stdio.h>
#include <string.h>

#include "photo.h"

static bool has(const char *s, const char *key) {
    return s && strstr(s, key) != NULL;
}

int fastgen_apply(const char *text, CharSpec *c) {
    if (!c) return 0;
    char low[1024];
    size_t n = 0;
    if (text) {
        for (; text[n] && n < sizeof(low) - 1; n++)
            low[n] = (char)tolower((unsigned char)text[n]);
    }
    low[n] = 0;
    const char *s = low;
    int signals = 0;
    char keep[32];
    snprintf(keep, sizeof(keep), "%s", c->name);

    if (has(s, "hentai") || has(s, "ecchi")) {
        char_apply_style(c, ST_HENTAI); signals++;
    } else if (has(s, "shonen") || has(s, "shounen")) {
        char_apply_style(c, ST_SHONEN); signals++;
    } else if (has(s, "seinen")) {
        char_apply_style(c, ST_SEINEN); signals++;
    } else if (has(s, "webtoon")) {
        char_apply_style(c, ST_WEBTOON); signals++;
    } else if (has(s, "noir")) {
        char_apply_style(c, ST_NOIR); signals++;
    } else if (has(s, "realista") || has(s, "realistic")) {
        char_apply_style(c, ST_NOVELA); signals++;
    } else {
        char_apply_style(c, ST_SHOJO);
    }
    c->heads = 7.4f;

    if (has(s, "hombre") || has(s, "chico") || has(s, "male") ||
        has(s, "boy")) {
        c->body = BODY_MASC; signals++;
    } else if (has(s, "mujer") || has(s, "chica") || has(s, "girl") ||
               has(s, "female") || has(s, "woman")) {
        c->body = BODY_FEM; signals++;
    }

    if (has(s, "coleta") || has(s, "ponytail") || has(s, "twintail") ||
        has(s, "twin tail")) {
        c->hair = HAIR_COLETA; signals++;
    } else if (has(s, "moño") || has(s, "bun")) {
        c->hair = HAIR_MONO; signals++;
    } else if (has(s, "pelo largo") || has(s, "long hair") ||
               has(s, "melena")) {
        c->hair = HAIR_LARGO; signals++;
    } else if (has(s, "pelo corto") || has(s, "short hair")) {
        c->hair = HAIR_CORTO; signals++;
    } else if (has(s, "rizado") || has(s, "curly")) {
        c->hair = HAIR_RIZADO; signals++;
    } else if (has(s, "puntas") || has(s, "spiky")) {
        c->hair = HAIR_PUNTAS; signals++;
    }

    char hs[40] = {0};
    const char *hp = strstr(s, "pelo");
    if (!hp) hp = strstr(s, "cabello");
    if (!hp) hp = strstr(s, "hair");
    if (hp) {
        size_t hn = strlen(hp);
        if (hn > sizeof(hs) - 1) hn = sizeof(hs) - 1;
        memcpy(hs, hp, hn);
        hs[hn] = 0;
        if (hn > 22) hs[22] = 0;
    }
    if (has(s, "rubio") || has(s, "rubia") || has(s, "blonde")) {
        c->hair_color = 2; signals++;
    } else if (has(hs, "negro") || has(hs, "negra") ||
               has(s, "black hair")) {
        c->hair_color = 0; signals++;
    } else if (has(s, "castaño") || has(s, "brown hair") ||
               has(s, "marrón") || has(s, "marron")) {
        c->hair_color = 1; signals++;
    } else if (has(hs, "rojo") || has(hs, "roja") || has(hs, "red") ||
               has(s, "red hair")) {
        c->hair_color = 3; signals++;
    } else if (has(hs, "blanco") || has(hs, "blanca") ||
               has(hs, "white") || has(s, "white hair") ||
               has(s, "plateado") || has(s, "silver")) {
        c->hair_color = 4; signals++;
    } else if (has(hs, "azul") || has(hs, "blue") || has(hs, "rosa") ||
               has(hs, "pink") || has(hs, "morado") || has(hs, "purple") ||
               has(hs, "verde") || has(s, "blue hair") ||
               has(s, "pink hair")) {
        c->hair_color = 5; signals++;
    }

    if (has(s, "morena") || has(s, "bronceada") || has(s, "tan") ||
        has(s, "trigueña") || has(s, "triguena")) {
        c->skin = 4; signals++;
    } else if (has(s, "piel oscura") || has(s, "dark skin")) {
        c->skin = 5; signals++;
    } else if (has(s, "pálida") || has(s, "palida") || has(s, "pale")) {
        c->skin = 0; signals++;
    }

    if (has(s, "bikini") || has(s, "baño") || has(s, "bano") ||
        has(s, "swimsuit") || has(s, "lencería") || has(s, "lenceria") ||
        has(s, "lingerie") || has(s, "ropa interior")) {
        c->outfit = OUTFIT_TUNICA; signals++;
    } else if (has(s, "vestido") || has(s, "dress") || has(s, "falda")) {
        c->outfit = OUTFIT_VESTIDO; signals++;
    } else if (has(s, "armadura") || has(s, "armor")) {
        c->outfit = OUTFIT_ARMADURA; signals++;
    } else if (has(s, "abrigo") || has(s, "coat")) {
        c->outfit = OUTFIT_ABRIGO; signals++;
    } else if (has(s, "chaqueta") || has(s, "jacket") ||
               has(s, "cuero") || has(s, "leather")) {
        c->outfit = OUTFIT_CHAQUETA; signals++;
    } else if (has(s, "sudadera") || has(s, "hoodie")) {
        c->outfit = OUTFIT_HOODIE; signals++;
    } else if (has(s, "traje") || has(s, "suit")) {
        c->outfit = OUTFIT_TRAJE; signals++;
    } else if (has(s, "kimono") || has(s, "túnica") || has(s, "tunica")) {
        c->outfit = OUTFIT_TUNICA; signals++;
    } else if (has(s, "parka")) {
        c->outfit = OUTFIT_PARKA; signals++;
    } else if (has(s, "mono")) {
        c->outfit = OUTFIT_MONO; signals++;
    } else if (has(s, "camisa") || has(s, "shirt")) {
        c->outfit = OUTFIT_CAMISA; signals++;
    }

    if (has(s, "sentada") || has(s, "sitting") || has(s, "recostada") ||
        has(s, "lying")) {
        char_apply_pose(c, POSE_RECLINADA); signals++;
    } else if (has(s, "brazos arriba") || has(s, "arms up") ||
               has(s, "estirándose") || has(s, "stretching")) {
        char_apply_pose(c, POSE_ESTIRAMIENTO); signals++;
    } else if (has(s, "mirando atrás") || has(s, "mirando atras") ||
               has(s, "looking back")) {
        char_apply_pose(c, POSE_MIRADA); signals++;
    } else if (has(s, "caminando") || has(s, "walking")) {
        char_apply_pose(c, POSE_CAMINAR); signals++;
    } else if (has(s, "baile") || has(s, "bailando") || has(s, "dance")) {
        char_apply_pose(c, POSE_BAILE); signals++;
    } else if (has(s, "pin-up") || has(s, "pinup")) {
        char_apply_pose(c, POSE_PINUP); signals++;
    } else if (has(s, "pelea") || has(s, "lucha") || has(s, "fight")) {
        char_apply_pose(c, POSE_LUCHA); signals++;
    }

    if (has(s, "curva") || has(s, "curvy") || has(s, "voluptuosa") ||
        has(s, "thick") || has(s, "busty")) {
        char_apply_silhouette(c, SIL_CURVA); signals++;
    } else if (has(s, "atlética") || has(s, "atletica") ||
               has(s, "athletic") || has(s, "fit") || has(s, "musculosa")) {
        char_apply_silhouette(c, SIL_ATLETICA); signals++;
    } else if (has(s, "esbelta") || has(s, "slim") || has(s, "delgada")) {
        char_apply_silhouette(c, SIL_ESBELTA); signals++;
    } else if (has(s, "robusta") || has(s, "plus")) {
        char_apply_silhouette(c, SIL_ROBUSTA); signals++;
    }

    if (has(s, "ojos grandes") || has(s, "big eyes")) {
        c->eyes = 3; c->eye_size = 1.18f; signals++;
    }
    if (has(s, "sonrisa") || has(s, "sonriente") || has(s, "smile") ||
        has(s, "feliz") || has(s, "happy")) {
        c->mouth = 1; signals++;
    } else if (has(s, "triste") || has(s, "sad")) {
        c->mouth = 4; signals++;
    } else if (has(s, "enfadada") || has(s, "angry") || has(s, "seria")) {
        c->brows = 1; c->mouth = 2; signals++;
    } else if (has(s, "sorprendida") || has(s, "surprised")) {
        c->mouth = 3; signals++;
    }

    if (has(s, "rojo") || has(s, "roja") || has(s, "red")) {
        c->palette = 0; signals++;
    } else if (has(s, "azul") || has(s, "blue")) {
        c->palette = 1; signals++;
    } else if (has(s, "verde") || has(s, "green")) {
        c->palette = 7; signals++;
    } else if (has(s, "blanco") || has(s, "blanca") || has(s, "white")) {
        c->palette = 3; signals++;
    } else if (has(s, "negro") || has(s, "negra") || has(s, "black")) {
        c->palette = 11; signals++;
    } else if (has(s, "rosa") || has(s, "pink")) {
        c->palette = 8; signals++;
    } else if (has(s, "dorado") || has(s, "gold") || has(s, "amarillo")) {
        c->palette = 9; signals++;
    } else if (has(s, "morado") || has(s, "purple") || has(s, "lavanda")) {
        c->palette = 10; signals++;
    }

    c->shading = has(s, "línea") || has(s, "linea") || has(s, "lineart")
                     ? SHADE_FLAT : SHADE_CEL;
    c->ink = INK_CLEAN;
    snprintf(c->name, sizeof(c->name), "%s", keep);
    char_validate(c);
    return signals;
}
