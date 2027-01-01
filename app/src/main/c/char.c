/**
 * @file char.c
 * @brief Presets, paletas y persistencia del personaje.
 *
 * Los presets describen **metodologías** de dibujo (proporción, construcción y
 * acabado), no el estilo firmado de un autor concreto. Las paletas son propias
 * y las figuras se generan desde cero en cada fotograma.
 */
#include "char.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "platform.h"

/* --- Utilidades ---------------------------------------------------------- */

static float clampf(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

static int clampi(int v, int lo, int hi) { return v < lo ? lo : (v > hi ? hi : v); }

static uint32_t rnd(uint32_t *s) {
    uint32_t x = *s ? *s : 0x9E3779B9u;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *s = x;
    return x;
}

static float rndf(uint32_t *s, float lo, float hi) {
    return lo + (hi - lo) * ((float)(rnd(s) & 0xFFFFFFu) / 16777215.0f);
}

static int rndi(uint32_t *s, int lo, int hi) {
    int n = hi - lo + 1;
    return lo + (int)(rnd(s) % (uint32_t)n);
}

static void copy_name(char *dst, const char *src) {
    if (!src) src = "Personaje";
    snprintf(dst, 32, "%s", src);
}

static const char *NAMES[] = {
    "Kira",   "Ren",   "Mara",  "Sable", "Ito",    "Nadia", "Kai",
    "Lúa",    "Bastian", "Yuki", "Sol",  "Emi",    "Dorian", "Aiko",
    "Vera",   "Nilo",  "Sana",  "Rook", "Iris",   "Tavo",  "Mina",
    "Oren",   "Zia",   "Hugo",  "Nara", "Ciro",   "Alba",  "Fen",
};
#define NAMES_N ((int)(sizeof(NAMES) / sizeof(NAMES[0])))

const char *char_random_name(uint32_t *seed) {
    uint32_t s = seed ? *seed : 1u;
    const char *n = NAMES[rnd(&s) % (uint32_t)NAMES_N];
    if (seed) *seed = s;
    return n;
}

/* --- Defaults y presets -------------------------------------------------- */

CharSpec char_default(void) {
    CharSpec c;
    memset(&c, 0, sizeof(c));
    copy_name(c.name, "Kira");
    c.style = ST_NOVELA;
    c.heads = 7.7f;
    c.fill = 0.93f;
    c.build = 0.0f;
    c.shoulder = 0.0f;
    c.waist = 0.0f;
    c.hip = 0.0f;
    c.chest = 0.0f;
    c.bust = 0.30f;
    c.muscle = 0.30f;
    c.arm_w = 0.0f;
    c.thigh = 0.0f;
    c.calf = 0.0f;
    c.neck = 0.0f;
    c.body = BODY_NEUTRO;
    c.lean = 0.0f;
    c.head_tilt = 0.0f;
    c.arm_l = 0.15f;
    c.arm_r = 0.15f;
    c.stance = 0.45f;
    c.jaw = 1;
    c.eyes = 0;
    c.eye_size = 1.0f;
    c.eye_tilt = 0.08f;
    c.brows = 0;
    c.nose = 1;
    c.mouth = 0;
    c.skin = 1;
    c.lip = 1.0f;
    c.cheek = 0.0f;
    c.hair = 1;
    c.hair_color = 1;
    c.outfit = 0;
    c.palette = 1;
    c.shading = SHADE_CEL;
    c.bg = BG_PAPER;
    c.ink = INK_CLEAN;
    return c;
}

CharSpec char_style_spec(int style, const char *name) {
    CharSpec c = char_default();
    char_apply_style(&c, style);
    if (name) copy_name(c.name, name);
    return c;
}

void char_apply_style(CharSpec *c, int style) {
    if (!c) return;
    CharSpec base = char_default();
    char keep[32];
    copy_name(keep, c->name);
    base.name[0] = 0;
    switch (style) {
        case ST_AMERICANO:
            base.heads = 8.1f;
            base.build = 0.5f;
            base.shoulder = 0.4f;
            base.waist = -0.2f;
            base.hip = -0.1f;
            base.chest = 0.35f;
            base.body = BODY_MASC;
            base.jaw = 2;
            base.eyes = 0;
            base.eye_size = 0.95f;
            base.eye_tilt = 0.12f;
            base.brows = 1;
            base.mouth = 2;
            base.hair = HAIR_CORTO;
            base.hair_color = 0;
            base.outfit = OUTFIT_CHAQUETA;
            base.palette = 0;
            base.shading = SHADE_CEL;
            base.bg = BG_VIGNETTE;
            base.ink = INK_HEAVY;
            base.arm_l = 0.25f;
            base.arm_r = 0.2f;
            base.stance = 0.55f;
            base.skin = 1;
            break;
        case ST_SHONEN:
            base.heads = 7.1f;
            base.build = 0.18f;
            base.shoulder = 0.18f;
            base.waist = -0.05f;
            base.chest = 0.1f;
            base.body = BODY_MASC;
            base.jaw = 1;
            base.eyes = 3;
            base.eye_size = 1.18f;
            base.eye_tilt = 0.25f;
            base.brows = 1;
            base.mouth = 5;
            base.hair = HAIR_PUNTAS;
            base.hair_color = 0;
            base.outfit = OUTFIT_GI;
            base.palette = 1;
            base.shading = SHADE_CEL;
            base.bg = BG_SPEED;
            base.ink = INK_CLEAN;
            base.arm_l = 0.3f;
            base.arm_r = 0.22f;
            base.stance = 0.6f;
            base.skin = 1;
            break;
        case ST_SHOJO:
            base.heads = 7.8f;
            base.build = -0.55f;
            base.shoulder = -0.3f;
            base.waist = -0.35f;
            base.hip = 0.2f;
            base.chest = -0.15f;
            base.body = BODY_FEM;
            base.jaw = 0;
            base.eyes = 3;
            base.eye_size = 1.32f;
            base.eye_tilt = 0.18f;
            base.brows = 2;
            base.mouth = 1;
            base.hair = HAIR_LARGO;
            base.hair_color = 1;
            base.outfit = OUTFIT_VESTIDO;
            base.palette = 4;
            base.shading = SHADE_TONE;
            base.bg = BG_HALFTONE;
            base.ink = INK_CLEAN;
            base.arm_l = 0.1f;
            base.arm_r = 0.1f;
            base.stance = 0.35f;
            base.skin = 0;
            break;
        case ST_NOVELA:
            base.heads = 7.9f;
            base.build = -0.1f;
            base.body = BODY_NEUTRO;
            base.jaw = 1;
            base.eyes = 2;
            base.eye_size = 0.95f;
            base.brows = 3;
            base.mouth = 4;
            base.hair = HAIR_UNDERCUT;
            base.hair_color = 1;
            base.outfit = OUTFIT_ABRIGO;
            base.palette = 2;
            base.shading = SHADE_HATCH;
            base.bg = BG_PAPER;
            base.ink = INK_ROUGH;
            base.skin = 2;
            break;
        case ST_SEINEN:
            base.heads = 8.0f;
            base.build = 0.05f;
            base.shoulder = 0.05f;
            base.body = BODY_MASC;
            base.jaw = 2;
            base.eyes = 0;
            base.eye_size = 0.9f;
            base.brows = 0;
            base.mouth = 0;
            base.hair = HAIR_UNDERCUT;
            base.hair_color = 0;
            base.outfit = OUTFIT_TRAJE;
            base.palette = 1;
            base.shading = SHADE_TONE;
            base.bg = BG_VIGNETTE;
            base.ink = INK_ROUGH;
            base.skin = 2;
            break;
        case ST_ADULTO:
        default:
            if (style == ST_LINEA) {
                base.heads = 7.8f;
                base.build = -0.25f;
                base.body = BODY_NEUTRO;
                base.jaw = 1;
                base.eyes = 2;
                base.eye_size = 0.95f;
                base.brows = 2;
                base.mouth = 1;
                base.hair = HAIR_MELENA;
                base.hair_color = 1;
                base.outfit = OUTFIT_ABRIGO;
                base.palette = 3;
                base.shading = SHADE_FLAT;
                base.bg = BG_PAPER;
                base.ink = INK_CLEAN;
                base.skin = 0;
                break;
            }
            if (style == ST_NOIR) {
                base.heads = 8.0f;
                base.build = 0.2f;
                base.shoulder = 0.2f;
                base.body = BODY_MASC;
                base.jaw = 2;
                base.eyes = 0;
                base.eye_size = 0.92f;
                base.brows = 1;
                base.mouth = 0;
                base.hair = HAIR_UNDERCUT;
                base.hair_color = 0;
                base.outfit = OUTFIT_TRAJE;
                base.palette = 3;
                base.shading = SHADE_HATCH;
                base.bg = BG_VIGNETTE;
                base.ink = INK_HEAVY;
                base.skin = 1;
                break;
            }
            if (style == ST_WEBTOON) {
                base.heads = 7.6f;
                base.build = -0.15f;
                base.body = BODY_NEUTRO;
                base.jaw = 0;
                base.eyes = 3;
                base.eye_size = 1.15f;
                base.eye_tilt = 0.12f;
                base.brows = 0;
                base.mouth = 1;
                base.hair = HAIR_MELENA;
                base.hair_color = 2;
                base.outfit = OUTFIT_HOODIE;
                base.palette = 5;
                base.shading = SHADE_CEL;
                base.bg = BG_PAPER;
                base.ink = INK_CLEAN;
                base.skin = 0;
                base.arm_l = 0.2f;
                base.arm_r = 0.2f;
                base.stance = 0.5f;
                break;
            }
            if (style == ST_HENTAI) {
                base.heads = 7.3f;
                base.build = 0.25f;
                base.shoulder = -0.20f;
                base.waist = -0.65f;
                base.hip = 0.60f;
                base.chest = 0.65f;
                base.body = BODY_FEM;
                base.jaw = 0;
                base.eyes = 3;
                base.eye_size = 1.32f;
                base.eye_tilt = 0.22f;
                base.brows = 2;
                base.mouth = 1;
                base.hair = HAIR_LARGO;
                base.hair_color = 1;
                base.outfit = OUTFIT_VESTIDO;
                base.palette = 8;
                base.shading = SHADE_CEL;
                base.bg = BG_HALFTONE;
                base.ink = INK_CLEAN;
                base.arm_l = 0.10f;
                base.arm_r = 0.05f;
                base.stance = 0.30f;
                base.skin = 0;
                break;
            }
            base.heads = 7.5f;
            base.build = 0.2f;
            base.shoulder = 0.0f;
            base.waist = -0.15f;
            base.hip = 0.15f;
            base.chest = 0.1f;
            base.body = BODY_FEM;
            base.jaw = 0;
            base.eyes = 2;
            base.eye_size = 1.05f;
            base.eye_tilt = 0.2f;
            base.brows = 2;
            base.mouth = 2;
            base.hair = HAIR_MONO;
            base.hair_color = 0;
            base.outfit = OUTFIT_VESTIDO;
            base.palette = 4;
            base.shading = SHADE_HATCH;
            base.bg = BG_VIGNETTE;
            base.ink = INK_HEAVY;
            base.skin = 0;
            break;
    }
    base.style = clampi(style, 0, ST_COUNT - 1);
    if (keep[0]) copy_name(base.name, keep);
    base.heads = clampf(base.heads, 6.0f, 9.0f);
    base.fill = clampf(base.fill, 0.72f, 0.98f);
    *c = base;
}

void char_validate(CharSpec *c) {
    if (!c) return;
    c->style = clampi(c->style, 0, ST_COUNT - 1);
    c->heads = clampf(c->heads, 6.0f, 9.0f);
    /* La capa base es una lámina de estudio adulta: canon mínimo de 7. */
    if (c->base_only && c->base > BASE_NONE && c->heads < 7.0f)
        c->heads = 7.0f;
    c->fill = clampf(c->fill, 0.72f, 0.98f);
    c->build = clampf(c->build, -1.0f, 1.0f);
    c->shoulder = clampf(c->shoulder, -1.0f, 1.0f);
    c->waist = clampf(c->waist, -1.0f, 1.0f);
    c->hip = clampf(c->hip, -1.0f, 1.0f);
    c->chest = clampf(c->chest, -1.0f, 1.0f);
    c->bust = clampf(c->bust, 0.0f, 1.0f);
    c->muscle = clampf(c->muscle, 0.0f, 1.0f);
    c->arm_w = clampf(c->arm_w, -1.0f, 1.0f);
    c->thigh = clampf(c->thigh, -1.0f, 1.0f);
    c->calf = clampf(c->calf, -1.0f, 1.0f);
    c->neck = clampf(c->neck, -1.0f, 1.0f);
    c->body = clampi(c->body, 0, 2);
    c->lean = clampf(c->lean, -1.0f, 1.0f);
    c->head_tilt = clampf(c->head_tilt, -1.0f, 1.0f);
    c->arm_l = clampf(c->arm_l, -1.0f, 1.0f);
    c->arm_r = clampf(c->arm_r, -1.0f, 1.0f);
    c->stance = clampf(c->stance, 0.0f, 1.0f);
    c->jaw = clampi(c->jaw, 0, 2);
    c->eyes = clampi(c->eyes, 0, 5);
    c->eye_size = clampf(c->eye_size, 0.75f, 1.35f);
    c->eye_tilt = clampf(c->eye_tilt, -1.0f, 1.0f);
    c->brows = clampi(c->brows, 0, 3);
    c->nose = clampi(c->nose, 0, 4);
    c->mouth = clampi(c->mouth, 0, 5);
    c->lip = clampf(c->lip, 0.6f, 1.4f);
    c->cheek = clampf(c->cheek, -1.0f, 1.0f);
    c->skin = clampi(c->skin, 0, 7);
    c->hair = clampi(c->hair, 0, HAIR_COUNT - 1);
    c->hair_color = clampi(c->hair_color, 0, 5);
    c->outfit = clampi(c->outfit, 0, OUTFIT_COUNT - 1);
    c->palette = clampi(c->palette, 0, 11);
    c->base = clampi(c->base, 0, BASE_COUNT - 1);
    c->base_only = c->base_only ? 1 : 0;
    c->shading = clampi(c->shading, 0, 3);
    c->bg = clampi(c->bg, 0, 3);
    c->ink = clampi(c->ink, 0, 2);
    c->name[sizeof(c->name) - 1] = 0;
}

void char_random(CharSpec *c, uint32_t *seed) {    if (!c) return;
    uint32_t s = seed ? *seed : 1u;
    int style = rndi(&s, 0, ST_COUNT - 1);
    char_apply_style(c, style);
    c->heads = rndf(&s, 6.6f, 8.6f);
    c->build = rndf(&s, -0.8f, 0.8f);
    c->shoulder = rndf(&s, -0.5f, 0.6f);
    c->waist = rndf(&s, -0.6f, 0.4f);
    c->hip = rndf(&s, -0.5f, 0.6f);
    c->chest = rndf(&s, -0.4f, 0.6f);
    c->bust = rndf(&s, 0.10f, 0.75f);
    c->muscle = rndf(&s, 0.10f, 0.80f);
    c->arm_w = rndf(&s, -0.4f, 0.5f);
    c->thigh = rndf(&s, -0.4f, 0.5f);
    c->calf = rndf(&s, -0.4f, 0.4f);
    c->neck = rndf(&s, -0.3f, 0.4f);
    c->lean = rndf(&s, -0.35f, 0.35f);
    c->head_tilt = rndf(&s, -0.4f, 0.4f);
    c->arm_l = rndf(&s, -0.1f, 0.5f);
    c->arm_r = rndf(&s, -0.1f, 0.5f);
    c->stance = rndf(&s, 0.2f, 0.8f);
    c->jaw = rndi(&s, 0, 2);
    c->eyes = rndi(&s, 0, 5);
    c->eye_size = rndf(&s, 0.88f, 1.25f);
    c->eye_tilt = rndf(&s, -0.3f, 0.35f);
    c->brows = rndi(&s, 0, 3);
    c->nose = rndi(&s, 0, 4);
    c->mouth = rndi(&s, 0, 5);
    c->lip = rndf(&s, 0.75f, 1.30f);
    c->cheek = rndf(&s, -0.7f, 0.8f);
    c->skin = rndi(&s, 0, 7);
    c->hair = rndi(&s, 0, HAIR_COUNT - 1);
    c->hair_color = rndi(&s, 0, 5);
    c->outfit = rndi(&s, 0, OUTFIT_COUNT - 1);
    c->palette = rndi(&s, 0, 11);
    c->base = 0;
    c->base_only = 0;
    c->shading = rndi(&s, 0, 3);
    c->bg = rndi(&s, 0, 3);
    c->ink = rndi(&s, 0, 2);
    copy_name(c->name, char_random_name(&s));
    char_validate(c);
    if (seed) *seed = s;
}

void char_variant(CharSpec *c, uint32_t seed, int index, int style,
                  int figure, int skin_group) {
    if (!c) return;
    if (style < 0) style = (int)((index * 5u + seed) % (uint32_t)ST_COUNT);
    char_apply_style(c, style);
    int fig = figure >= 0 ? figure : (int)((index * 7u + seed) % 3u);
    char_apply_figure(c, fig);
    int fc = char_face_count();
    char_apply_face(c, (int)((index * 11u + seed) % (uint32_t)fc));

    static const int light[3] = {0, 1, 6};
    static const int medium[3] = {2, 4, 7};
    static const int deep[2] = {3, 5};
    if (skin_group == 0) c->skin = light[(index + (int)seed) % 3];
    else if (skin_group == 1) c->skin = medium[(index + (int)seed) % 3];
    else if (skin_group == 2) c->skin = deep[(index + (int)seed) % 2];
    else c->skin = (int)((index * 3u + seed) % 8u);

    c->hair = (int)((index * 5u + seed) % (uint32_t)HAIR_COUNT);
    c->hair_color = (int)((index * 7u + seed) % 6u);
    c->outfit = (int)((index * 11u + seed) % (uint32_t)OUTFIT_COUNT);
    c->palette = (int)((index * 13u + seed) % 12u);
    char_apply_silhouette(c, (int)((index * 17u + seed) % (uint32_t)SIL_COUNT));
    c->shading = (int)((index * 19u + seed) % 4u);
    c->bg = (int)((index * 23u + seed) % 4u);
    c->ink = (int)((index * 29u + seed) % 3u);
    uint32_t ns = seed ^ (uint32_t)(index * 2654435761u);
    copy_name(c->name, char_random_name(&ns));
    char_validate(c);
}

/* --- Nombres ------------------------------------------------------------- */

const char *char_style_name(int style) {
    switch (style) {
        case ST_AMERICANO: return "Cómic americano";
        case ST_SHONEN: return "Manga shonen";
        case ST_SHOJO: return "Manga shojo";
        case ST_NOVELA: return "Novela gráfica";
        case ST_SEINEN: return "Seinen";
        case ST_ADULTO: return "Manga adulto";
        case ST_LINEA: return "Línea clara";
        case ST_NOIR: return "Noir";
        case ST_WEBTOON: return "Webtoon";
        case ST_HENTAI: return "Hentai";
        default: return "Cómic";
    }
}

const char *char_style_desc(int style) {
    switch (style) {
        case ST_AMERICANO:
            return "Canon heroico de 8 cabezas, hombros anchos y entintado "
                   "grueso con sombra dura.";
        case ST_SHONEN:
            return "7 cabezas, acción y líneas de velocidad; ojos grandes y "
                   "pelo en puntas.";
        case ST_SHOJO:
            return "Figura esbelta, ojos luminosos y trama suave; el gesto "
                   "manda sobre la anatomía.";
        case ST_NOVELA:
            return "Proporción naturalista, hachurado a pluma y paleta "
                   "contenida; la página como unidad.";
        case ST_SEINEN:
            return "Anatomía madura, composición sobria y trama de puntos "
                   "para el volumen.";
        case ST_ADULTO:
            return "Claroscuro denso y anatomía adulta: se estudia la técnica "
                   "de entintado y luz, nunca el contenido explícito.";
        case ST_LINEA:
            return "Contorno de grosor constante, color plano y lectura "
                   "limpia: la escuela franco-belga de la línea clara.";
        case ST_NOIR:
            return "8 cabezas, tinta pesada y claroscuro; la sombra ocupa "
                   "tanto como la línea.";
        case ST_WEBTOON:
            return "Línea fina y color digital suave, pensada para lectura "
                   "vertical en pantalla.";
        case ST_HENTAI:
            return "Anime erótico: ojos grandes, rubor, brillo en la piel y "
                   "línea fina; figura adulta de curvas marcadas.";
        default:
            return "";
    }
}

const char *char_body_name(int body) {
    switch (body) {
        case BODY_FEM: return "Femenino";
        case BODY_MASC: return "Masculino";
        default: return "Neutro";
    }
}

const char *char_jaw_name(int jaw) {
    switch (jaw) {
        case 0: return "Suave";
        case 2: return "Cuadrada";
        default: return "Definida";
    }
}

const char *char_eyes_name(int eyes) {
    switch (eyes) {
        case 1: return "Redondos";
        case 2: return "Rasgados";
        case 3: return "Grandes";
        case 4: return "Hooded";
        case 5: return "Alzados";
        default: return "Almendra";
    }
}

const char *char_brows_name(int brows) {
    switch (brows) {
        case 1: return "Enojo";
        case 2: return "Alzadas";
        case 3: return "Tristeza";
        default: return "Neutras";
    }
}

const char *char_nose_name(int nose) {
    switch (nose) {
        case 0: return "Pequeña";
        case 2: return "Ancha";
        case 3: return "Chata";
        case 4: return "Aguileña";
        default: return "Recta";
    }
}

const char *char_mouth_name(int mouth) {
    switch (mouth) {
        case 1: return "Sonrisa";
        case 2: return "Torcida";
        case 3: return "Abierta";
        case 4: return "Tristeza";
        case 5: return "Dientes";
        default: return "Neutra";
    }
}

const char *char_hair_name(int hair) {
    switch (hair) {
        case HAIR_MELENA: return "Melena";
        case HAIR_COLETA: return "Coleta";
        case HAIR_PUNTAS: return "Puntas";
        case HAIR_RIZADO: return "Rizado";
        case HAIR_MONO: return "Moño";
        case HAIR_UNDERCUT: return "Undercut";
        case HAIR_LARGO: return "Largo";
        default: return "Corto";
    }
}

const char *char_outfit_name(int outfit) {
    switch (outfit) {
        case OUTFIT_TUNICA: return "Túnica";
        case OUTFIT_ARMADURA: return "Armadura";
        case OUTFIT_ABRIGO: return "Abrigo";
        case OUTFIT_HOODIE: return "Sudadera";
        case OUTFIT_VESTIDO: return "Vestido";
        case OUTFIT_TRAJE: return "Traje";
        case OUTFIT_GI: return "Gi";
        case OUTFIT_CAMISA: return "Camisa";
        case OUTFIT_CHALECO: return "Chaleco";
        case OUTFIT_MONO: return "Mono";
        case OUTFIT_PARKA: return "Parka";
        default: return "Chaqueta";
    }
}

const char *char_palette_name(int palette) {
    switch (palette) {
        case 0: return "Óxido";
        case 1: return "Añil";
        case 2: return "Oliva";
        case 3: return "Hueso";
        case 4: return "Vino";
        case 5: return "Cian";
        case 6: return "Cobre";
        case 7: return "Bosque";
        case 8: return "Cereza";
        case 9: return "Arena";
        case 10: return "Lavanda";
        case 11: return "Grafito";
        default: return "Añil";
    }
}

const char *char_base_name(int base) {
    switch (base) {
        case BASE_1800: return "1800 · camisa y stays";
        case BASE_1900: return "1900 · combinación y corsé";
        case BASE_1920: return "1920 · brassiere y knickers";
        case BASE_1950: return "1950 · sujetador, faja y combinación";
        case BASE_1980: return "1980 · deportivo";
        case BASE_MODERN: return "Actual · lencería básica";
        default: return "Sin base";
    }
}

const char *char_silhouette_name(int preset) {
    switch (preset) {
        case SIL_CURVA: return "Curva";
        case SIL_ATLETICA: return "Atlética";
        case SIL_ESBELTA: return "Esbelta";
        case SIL_ROBUSTA: return "Robusta";
        case SIL_VENUS: return "Venus";
        case SIL_ECCHI: return "Ecchi";
        default: return "Natural";
    }
}

const char *char_figure_name(int kind) {
    switch (kind) {
        case FIGURE_FEMENINA: return "Femenina";
        case FIGURE_MASCULINA: return "Masculina";
        default: return "Neutra";
    }
}

typedef struct {
    const char *name;
    int jaw;
    int eyes;
    float eye_size;
    float eye_tilt;
    int brows;
    int nose;
    int mouth;
    float lip;
    float cheek;
} FacePreset;

static const FacePreset FACES[] = {
    {"Óvalo suave", 0, 0, 1.00f, 0.00f, 0, 1, 0, 1.00f, 0.00f},
    {"Mandíbula ancha", 2, 0, 0.95f, 0.08f, 0, 2, 0, 1.00f, 0.10f},
    {"Pómulos altos", 1, 2, 0.95f, 0.12f, 2, 1, 0, 1.00f, 0.80f},
    {"Ojos rasgados", 1, 5, 0.95f, 0.35f, 2, 1, 1, 1.00f, 0.20f},
    {"Ojos redondos", 0, 1, 1.10f, 0.00f, 2, 0, 1, 1.15f, 0.10f},
    {"Ojos hooded", 1, 4, 0.95f, 0.00f, 0, 1, 0, 1.00f, 0.00f},
    {"Nariz recta", 1, 0, 1.00f, 0.00f, 0, 1, 0, 1.00f, 0.00f},
    {"Nariz ancha", 2, 0, 0.95f, 0.00f, 0, 2, 0, 1.15f, 0.10f},
    {"Nariz aguileña", 1, 2, 0.95f, 0.15f, 1, 4, 0, 1.00f, 0.40f},
    {"Labios llenos", 0, 1, 1.00f, 0.00f, 2, 0, 1, 1.35f, 0.10f},
    {"Rostro cuadrado", 2, 0, 0.95f, 0.05f, 1, 1, 0, 0.90f, 0.20f},
    {"Rasgos finos", 0, 2, 0.95f, 0.10f, 0, 0, 0, 0.85f, -0.20f},
};

#define FACE_N ((int)(sizeof(FACES) / sizeof(FACES[0])))

int char_face_count(void) { return FACE_N; }

const char *char_face_name(int preset) {
    if (preset < 0 || preset >= FACE_N) return FACES[0].name;
    return FACES[preset].name;
}

void char_apply_face(CharSpec *c, int preset) {
    if (!c) return;
    if (preset < 0 || preset >= FACE_N) preset = 0;
    const FacePreset *f = &FACES[preset];
    c->jaw = f->jaw;
    c->eyes = f->eyes;
    c->eye_size = f->eye_size;
    c->eye_tilt = f->eye_tilt;
    c->brows = f->brows;
    c->nose = f->nose;
    c->mouth = f->mouth;
    c->lip = f->lip;
    c->cheek = f->cheek;
    char_validate(c);
}

void char_apply_pose(CharSpec *c, int pose) {
    if (!c) return;
    switch (pose) {
        case POSE_CONTRAPPOSTO:
            c->lean = 0.28f;
            c->head_tilt = -0.15f;
            c->arm_l = 0.12f;
            c->arm_r = -0.05f;
            c->stance = 0.30f;
            break;
        case POSE_CAMINAR:
            c->lean = 0.10f;
            c->head_tilt = 0.0f;
            c->arm_l = 0.35f;
            c->arm_r = -0.20f;
            c->stance = 0.55f;
            break;
        case POSE_ACCION:
            c->lean = -0.20f;
            c->head_tilt = -0.10f;
            c->arm_l = 0.55f;
            c->arm_r = 0.45f;
            c->stance = 0.70f;
            break;
        case POSE_CADERA:
            c->lean = 0.35f;
            c->head_tilt = 0.18f;
            c->arm_l = -0.35f;
            c->arm_r = -0.30f;
            c->stance = 0.28f;
            break;
        case POSE_ARQUEADA:
            c->lean = -0.30f;
            c->head_tilt = -0.30f;
            c->arm_l = 0.20f;
            c->arm_r = 0.15f;
            c->stance = 0.15f;
            break;
        case POSE_MIRADA:
            c->lean = 0.45f;
            c->head_tilt = 0.55f;
            c->arm_l = 0.10f;
            c->arm_r = -0.25f;
            c->stance = 0.22f;
            break;
        case POSE_MODELO:
            c->lean = 0.18f;
            c->head_tilt = 0.10f;
            c->arm_l = 0.05f;
            c->arm_r = 0.05f;
            c->stance = 0.08f;
            break;
        case POSE_LUCHA:
            c->lean = -0.12f;
            c->head_tilt = -0.05f;
            c->arm_l = 0.60f;
            c->arm_r = 0.30f;
            c->stance = 0.85f;
            break;
        case POSE_PINUP:
            c->lean = 0.42f;
            c->head_tilt = -0.22f;
            c->arm_l = -0.45f;
            c->arm_r = 0.55f;
            c->stance = 0.42f;
            break;
        case POSE_SEDUCCION:
            c->lean = -0.38f;
            c->head_tilt = 0.35f;
            c->arm_l = -0.25f;
            c->arm_r = -0.20f;
            c->stance = 0.12f;
            break;
        case POSE_ESTIRAMIENTO:
            c->lean = 0.0f;
            c->head_tilt = -0.25f;
            c->arm_l = 0.95f;
            c->arm_r = 0.95f;
            c->stance = 0.18f;
            break;
        case POSE_BAILE:
            c->lean = 0.50f;
            c->head_tilt = 0.30f;
            c->arm_l = 0.75f;
            c->arm_r = -0.40f;
            c->stance = 0.60f;
            break;
        case POSE_RECLINADA:
            c->lean = -0.55f;
            c->head_tilt = 0.45f;
            c->arm_l = 0.35f;
            c->arm_r = 0.20f;
            c->stance = 0.80f;
            break;
        default:
            c->lean = 0.0f;
            c->head_tilt = 0.0f;
            c->arm_l = 0.0f;
            c->arm_r = 0.0f;
            c->stance = 0.35f;
            break;
    }
    char_validate(c);
}

const char *char_pose_name(int pose) {
    switch (pose) {
        case POSE_CONTRAPPOSTO: return "Contrapposto";
        case POSE_CAMINAR: return "Caminar";
        case POSE_ACCION: return "Acción";
        case POSE_CADERA: return "Cadera";
        case POSE_ARQUEADA: return "Arqueada";
        case POSE_MIRADA: return "Mirada";
        case POSE_MODELO: return "Modelo";
        case POSE_LUCHA: return "Lucha";
        case POSE_PINUP: return "Pin-up";
        case POSE_SEDUCCION: return "Seducción";
        case POSE_ESTIRAMIENTO: return "Estiramiento";
        case POSE_BAILE: return "Baile";
        case POSE_RECLINADA: return "Reclinada";
        default: return "Neutra";
    }
}

void char_apply_figure(CharSpec *c, int kind) {
    if (!c) return;
    switch (kind) {
        case FIGURE_FEMENINA:
            c->body = BODY_FEM;
            c->build = -0.10f;
            c->shoulder = 0.0f;
            c->waist = -0.20f;
            c->hip = 0.15f;
            c->chest = 0.10f;
            c->jaw = 0;
            break;
        case FIGURE_MASCULINA:
            c->body = BODY_MASC;
            c->build = 0.30f;
            c->shoulder = 0.25f;
            c->waist = 0.10f;
            c->hip = -0.10f;
            c->chest = 0.10f;
            c->jaw = 2;
            break;
        default:
            c->body = BODY_NEUTRO;
            c->build = 0.0f;
            c->shoulder = 0.0f;
            c->waist = 0.0f;
            c->hip = 0.0f;
            c->chest = 0.0f;
            c->jaw = 1;
            break;
    }
    char_validate(c);
}

void char_apply_silhouette(CharSpec *c, int preset) {
    if (!c) return;
    switch (preset) {
        case SIL_CURVA:
            c->build = 0.15f;
            c->shoulder = -0.15f;
            c->waist = -0.45f;
            c->hip = 0.45f;
            c->chest = 0.25f;
            break;
        case SIL_ATLETICA:
            c->build = 0.55f;
            c->shoulder = 0.35f;
            c->waist = -0.15f;
            c->hip = -0.05f;
            c->chest = 0.30f;
            break;
        case SIL_ESBELTA:
            c->build = -0.55f;
            c->shoulder = -0.20f;
            c->waist = -0.10f;
            c->hip = -0.25f;
            c->chest = -0.25f;
            break;
        case SIL_ROBUSTA:
            c->build = 0.85f;
            c->shoulder = 0.45f;
            c->waist = 0.15f;
            c->hip = 0.20f;
            c->chest = 0.40f;
            break;
        case SIL_VENUS:
            /* Figura adulta estilizada, al modo del cómic: cintura marcada,
             * cadera y pecho acentuados. Sigue siendo adulta y vestida. */
            c->build = 0.18f;
            c->shoulder = -0.30f;
            c->waist = -0.70f;
            c->hip = 0.65f;
            c->chest = 0.55f;
            break;
        case SIL_ECCHI:
            /* Curva exagerada de anime erótico, dentro de lo estilizado. */
            c->build = 0.30f;
            c->shoulder = -0.45f;
            c->waist = -0.90f;
            c->hip = 0.85f;
            c->chest = 0.90f;
            break;
        default:
            c->build = 0.0f;
            c->shoulder = 0.0f;
            c->waist = 0.0f;
            c->hip = 0.0f;
            c->chest = 0.0f;
            break;
    }
    char_validate(c);
}

const char *char_shade_name(int shading) {
    switch (shading) {
        case SHADE_HATCH: return "Hachura";
        case SHADE_TONE: return "Trama";
        case SHADE_FLAT: return "Plano";
        default: return "Cel";
    }
}

const char *char_bg_name(int bg) {
    switch (bg) {
        case BG_HALFTONE: return "Trama";
        case BG_SPEED: return "Velocidad";
        case BG_VIGNETTE: return "Viñeta";
        default: return "Papel";
    }
}

const char *char_ink_name(int ink) {
    switch (ink) {
        case INK_ROUGH: return "Áspero";
        case INK_HEAVY: return "Pesado";
        default: return "Limpio";
    }
}

const char *char_skin_name(int skin) {
    switch (skin) {
        case 0: return "Porcelana";
        case 1: return "Miel";
        case 2: return "Canela";
        case 3: return "Ébano";
        case 4: return "Oliva";
        case 5: return "Cacao";
        case 6: return "Marfil";
        case 7: return "Bronce";
        default: return "Miel";
    }
}

/* --- Paletas ------------------------------------------------------------- */

uint32_t char_skin_color(int tone, int kind) {
    static const uint32_t tab[8][4] = {
        {0xF6D7BEFFu, 0xDDAE8CFFu, 0xFDE9D5FFu, 0x3A2A22FFu},
        {0xE8B98CFFu, 0xC99364FFu, 0xF4D3AEFFu, 0x3A2A22FFu},
        {0xC68A5EFFu, 0xA26A44FFu, 0xDCA57AFFu, 0x33211AFFu},
        {0x7E5438FFu, 0x5E3C27FFu, 0x9C6C4CFFu, 0x2A1A12FFu},
        {0xC99E72FFu, 0xA57A52FFu, 0xDDB78CFFu, 0x33241BFFu},
        {0x4E3020FFu, 0x382014FFu, 0x6A462EFFu, 0x1E120CFFu},
        {0xFBEAE0FFu, 0xE4C9B8FFu, 0xFFF6EEFFu, 0x3A2A22FFu},
        {0xA9714AFFu, 0x855330FFu, 0xC58F63FFu, 0x2A1A12FFu},
    };
    int t = tone < 0 ? 0 : (tone > 7 ? 7 : tone);
    int k = kind < 0 ? 0 : (kind > 3 ? 3 : kind);
    return tab[t][k];
}

uint32_t char_hair_color(int tone, int kind) {
    static const uint32_t tab[6][4] = {
        {0x1C1714FFu, 0x120E0CFFu, 0x3E3430FFu, 0x0C0908FFu},
        {0x3A271CFFu, 0x261810FFu, 0x5E4530FFu, 0x140D09FFu},
        {0xC9A15CFFu, 0x9E7A3CFFu, 0xE5C88CFFu, 0x5C4220FFu},
        {0x8E3B24FFu, 0x682716FFu, 0xB45C3AFFu, 0x3A160CFFu},
        {0xD9D2C4FFu, 0xAFA797FFu, 0xF2EDE3FFu, 0x6A6357FFu},
        {0x2A3A52FFu, 0x1A2638FFu, 0x4C6280FFu, 0x101A28FFu},
    };
    int t = tone < 0 ? 0 : (tone > 5 ? 5 : tone);
    int k = kind < 0 ? 0 : (kind > 3 ? 3 : kind);
    return tab[t][k];
}

uint32_t char_cloth_color(int palette, int kind) {
    static const uint32_t tab[12][4] = {
        {0xC0503AFFu, 0x8E3526FFu, 0xE07A5EFFu, 0xF2C14EFFu},
        {0x33507AFFu, 0x223754FFu, 0x5A7CA8FFu, 0xD9E2F0FFu},
        {0x5E6B3AFFu, 0x424C26FFu, 0x8A9A5CFFu, 0xE8D9A8FFu},
        {0xD8D2C4FFu, 0xAFA794FFu, 0xF2EDE2FFu, 0x6B5B4AFFu},
        {0x6E2A3EFFu, 0x4C1B2BFFu, 0x9A4C60FFu, 0xE0B06AFFu},
        {0x2F6E74FFu, 0x1E4A4FFFu, 0x59999EFFu, 0xF2C14EFFu},
        {0xB65A3CFFu, 0x8A3F28FFu, 0xD98A64FFu, 0xF0D8B0FFu},
        {0x3E5A3AFFu, 0x2A3E28FFu, 0x6A8A5EFFu, 0xE6D6A8FFu},
        {0xA83A52FFu, 0x7A2438FFu, 0xD06A7EFFu, 0xF3D6C0FFu},
        {0xC8A46AFFu, 0x9E7C48FFu, 0xE6C996FFu, 0x5A4630FFu},
        {0x6A5A8AFFu, 0x4A3E66FFu, 0x9A8AB8FFu, 0xE8DDF0FFu},
        {0x3A3E44FFu, 0x24272CFFu, 0x6A7078FFu, 0xE8E2D6FFu},
    };
    int p = palette < 0 ? 0 : (palette > 11 ? 11 : palette);
    int k = kind < 0 ? 0 : (kind > 3 ? 3 : kind);
    return tab[p][k];
}

/* --- Persistencia -------------------------------------------------------- */

#define SAVE_FILE "personaje.txt"

bool char_save(const CharSpec *c, const char *file) {
    if (!c) return false;
    char buf[2048];
    int n = snprintf(
        buf, sizeof(buf),
        "trazo=1\n"
        "nombre=%s\n"
        "estilo=%d\n"
        "cabezas=%.3f\n"
        "llenado=%.3f\n"
        "complexion=%.3f\n"
        "hombros=%.3f\n"
        "cintura=%.3f\n"
        "cadera=%.3f\n"
        "pecho=%.3f\n"
        "busto=%.3f\n"
        "musculo=%.3f\n"
        "brazo_grosor=%.3f\n"
        "muslo=%.3f\n"
        "pantorrilla=%.3f\n"
        "cuello=%.3f\n"
        "cuerpo=%d\n"
        "inclinacion=%.3f\n"
        "cabeza=%.3f\n"
        "brazo_i=%.3f\n"
        "brazo_d=%.3f\n"
        "postura=%.3f\n"
        "mandibula=%d\n"
        "ojos=%d\n"
        "ojo_tam=%.3f\n"
        "ojo_incl=%.3f\n"
        "cejas=%d\n"
        "nariz=%d\n"
        "boca=%d\n"
        "labios=%.3f\n"
        "pomulos=%.3f\n"
        "piel=%d\n"
        "pelo=%d\n"
        "pelo_color=%d\n"
        "ropa=%d\n"
        "paleta=%d\n"
        "sombra=%d\n"
        "fondo=%d\n"
        "tinta=%d\n"
        "base=%d\n"
        "base_solo=%d\n",
        c->name, c->style, (double)c->heads, (double)c->fill,
        (double)c->build, (double)c->shoulder, (double)c->waist,
        (double)c->hip, (double)c->chest, (double)c->bust, (double)c->muscle,
        (double)c->arm_w, (double)c->thigh, (double)c->calf, (double)c->neck,
        c->body, (double)c->lean,
        (double)c->head_tilt, (double)c->arm_l, (double)c->arm_r,
        (double)c->stance, c->jaw, c->eyes, (double)c->eye_size,
        (double)c->eye_tilt, c->brows, c->nose, c->mouth, (double)c->lip,
        (double)c->cheek, c->skin, c->hair,
        c->hair_color, c->outfit, c->palette, c->shading, c->bg, c->ink,
        c->base, c->base_only);
    if (n <= 0) return false;
    return plat_save_write(file ? file : SAVE_FILE, buf, (size_t)n);
}

bool char_load(CharSpec *c, const char *file) {
    if (!c) return false;
    void *data = NULL;
    size_t size = 0;
    if (!plat_save_read(file ? file : SAVE_FILE, &data, &size)) return false;
    char *text = (char *)data;
    CharSpec tmp = *c;
    char *line = text;
    while (line && *line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        char *eq = strchr(line, '=');
        if (eq) {
            *eq = 0;
            const char *k = line;
            const char *v = eq + 1;
            if (!strcmp(k, "nombre")) copy_name(tmp.name, v);
            else if (!strcmp(k, "estilo")) tmp.style = atoi(v);
            else if (!strcmp(k, "cuerpo")) tmp.body = atoi(v);
            else if (!strcmp(k, "mandibula")) tmp.jaw = atoi(v);
            else if (!strcmp(k, "ojos")) tmp.eyes = atoi(v);
            else if (!strcmp(k, "cejas")) tmp.brows = atoi(v);
            else if (!strcmp(k, "nariz")) tmp.nose = atoi(v);
            else if (!strcmp(k, "boca")) tmp.mouth = atoi(v);
            else if (!strcmp(k, "labios")) tmp.lip = (float)atof(v);
            else if (!strcmp(k, "pomulos")) tmp.cheek = (float)atof(v);
            else if (!strcmp(k, "piel")) tmp.skin = atoi(v);
            else if (!strcmp(k, "pelo")) tmp.hair = atoi(v);
            else if (!strcmp(k, "pelo_color")) tmp.hair_color = atoi(v);
            else if (!strcmp(k, "ropa")) tmp.outfit = atoi(v);
            else if (!strcmp(k, "paleta")) tmp.palette = atoi(v);
            else if (!strcmp(k, "sombra")) tmp.shading = atoi(v);
            else if (!strcmp(k, "fondo")) tmp.bg = atoi(v);
            else if (!strcmp(k, "tinta")) tmp.ink = atoi(v);
            else if (!strcmp(k, "base")) tmp.base = atoi(v);
            else if (!strcmp(k, "base_solo")) tmp.base_only = atoi(v);
            else if (!strcmp(k, "cabezas")) tmp.heads = (float)atof(v);
            else if (!strcmp(k, "llenado")) tmp.fill = (float)atof(v);
            else if (!strcmp(k, "complexion")) tmp.build = (float)atof(v);
            else if (!strcmp(k, "hombros")) tmp.shoulder = (float)atof(v);
            else if (!strcmp(k, "cintura")) tmp.waist = (float)atof(v);
            else if (!strcmp(k, "cadera")) tmp.hip = (float)atof(v);
            else if (!strcmp(k, "pecho")) tmp.chest = (float)atof(v);
            else if (!strcmp(k, "busto")) tmp.bust = (float)atof(v);
            else if (!strcmp(k, "musculo")) tmp.muscle = (float)atof(v);
            else if (!strcmp(k, "brazo_grosor")) tmp.arm_w = (float)atof(v);
            else if (!strcmp(k, "muslo")) tmp.thigh = (float)atof(v);
            else if (!strcmp(k, "pantorrilla")) tmp.calf = (float)atof(v);
            else if (!strcmp(k, "cuello")) tmp.neck = (float)atof(v);
            else if (!strcmp(k, "inclinacion")) tmp.lean = (float)atof(v);
            else if (!strcmp(k, "cabeza")) tmp.head_tilt = (float)atof(v);
            else if (!strcmp(k, "brazo_i")) tmp.arm_l = (float)atof(v);
            else if (!strcmp(k, "brazo_d")) tmp.arm_r = (float)atof(v);
            else if (!strcmp(k, "postura")) tmp.stance = (float)atof(v);
            else if (!strcmp(k, "ojo_tam")) tmp.eye_size = (float)atof(v);
            else if (!strcmp(k, "ojo_incl")) tmp.eye_tilt = (float)atof(v);
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
    char_validate(&tmp);
    *c = tmp;
    return true;
}
