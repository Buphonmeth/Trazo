/**
 * @file avatar2d.c
 * @brief Motor de avatar 2D: locomoción, overlay, IK, resortes y render.
 *
 * Basado en el módulo Avatar2D de Gemini; adaptado a C11 y a la UI propia.
 */
#include "ui.h"

#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define A2D_PI 3.14159265358979323846f

/* ============================================================================
 * PARTE 1: TIPOS Y CONFIGURACIÓN DEL AVATAR (API PÚBLICA)
 * ============================================================================ */

typedef struct { uint8_t r, g, b, a; } A2D_Color;
typedef struct { float x, y; } A2D_Vec2;

/* Opciones de personalización */
typedef enum { A2D_HAIR_SHORT = 0, A2D_HAIR_SPIKY, A2D_HAIR_LONG, A2D_HAIR_BUN, A2D_HAIR_BALD, A2D_HAIR_COUNT } A2D_HairStyle;
typedef enum { A2D_ACC_NONE = 0, A2D_ACC_GLASSES, A2D_ACC_CAP, A2D_ACC_SCARF, A2D_ACC_COUNT } A2D_Accessory;
typedef enum { A2D_EXPR_NEUTRAL = 0, A2D_EXPR_HAPPY, A2D_EXPR_SURPRISED, A2D_EXPR_ANGRY, A2D_EXPR_SAD, A2D_EXPR_COUNT } A2D_Expression;

/* Estados de animación: Track 0 (cuerpo completo) y Track 1 (brazos/cabeza) */
typedef enum { A2D_ANIM_IDLE = 0, A2D_ANIM_WALK, A2D_ANIM_RUN, A2D_ANIM_JUMP, A2D_ANIM_COUNT } A2D_AnimState;
typedef enum { A2D_OVERLAY_NONE = 0, A2D_OVERLAY_WAVE, A2D_OVERLAY_TALK, A2D_OVERLAY_COUNT } A2D_OverlayState;

/* Eventos emitidos hacia tu juego (sonido de pasos, polvo al aterrizar, etc.) */
typedef enum { A2D_EVT_NONE = 0, A2D_EVT_FOOTSTEP_L, A2D_EVT_FOOTSTEP_R, A2D_EVT_JUMP, A2D_EVT_LAND } A2D_EventType;
typedef void (*A2D_EventCallback)(A2D_EventType evt, float x, float y, void *user_data);

/* Perfil visual serializable */
typedef struct {
    A2D_Color skin_color, hair_color, eye_color;
    A2D_Color shirt_color, pants_color, shoe_color;
    A2D_HairStyle hair_style;
    A2D_Accessory accessory;
    A2D_Expression expression;
    float scale;        /* 1.0 = ~160 px de altura */
    float head_scale;   /* Proporción de cabeza [0.8 .. 1.3] */
    float torso_width;  /* Ancho de hombros [0.8 .. 1.3] */
} A2D_Profile;

/* Entradas por frame para la máquina de estados (estilo Rive) */
typedef struct {
    float move_x;           /* [-1.0 izq .. +1.0 der] */
    bool is_running;        /* true = correr, false = caminar */
    bool jump_pressed;      /* true en el frame de salto */
    bool wave_active;       /* true = saludar (Track 1, funciona incluso caminando) */
    bool look_active;       /* true = girar ojos/rostro hacia look_target */
    A2D_Vec2 look_target;
    bool ik_arm_active;     /* true = apuntar brazo delantero con IK hacia ik_arm_target */
    A2D_Vec2 ik_arm_target;
    float ik_mix;           /* [0..1] mezcla suave entre animación e IK */
    float mouth_open;       /* [0..1] apertura de boca para Lip-Sync */
} A2D_Inputs;

/* Ángulos internos interpolados del esqueleto */
typedef struct {
    float torso_lean, head_tilt, bob_y;
    float back_arm_ang, back_forearm_bend;
    float front_arm_ang, front_forearm_bend;
    float back_leg_ang, back_knee_bend;
    float front_leg_ang, front_knee_bend;
} A2D_Pose;

/* Partícula con física de resorte-amortiguador para pelo largo y bufanda */
typedef struct {
    A2D_Vec2 pos, vel;
    bool initialized;
} A2D_SpringNode;

/* Puntos 2D finales de todas las articulaciones (útil también para colisiones o sprites) */
typedef struct {
    A2D_Vec2 ground, pelvis, chest, neck, head;
    A2D_Vec2 back_shoulder, back_elbow, back_hand;
    A2D_Vec2 front_shoulder, front_elbow, front_hand;
    A2D_Vec2 back_hip, back_knee, back_foot;
    A2D_Vec2 front_hip, front_knee, front_foot;
    A2D_Vec2 hair_tail, scarf_tail;
    float head_radius, torso_w, limb_r;
    float squash_x, squash_y, look_nx, look_ny, mouth_open;
    int facing;
    bool is_blinking;
} A2D_RigPoints;

/* Instancia completa de un avatar (cero memoria dinámica) */
typedef struct {
    A2D_Profile profile;
    A2D_AnimState anim;
    A2D_OverlayState overlay;
    A2D_Pose pose;
    A2D_SpringNode hair_spring, scarf_spring;
    float x, y, vx, vy, ground_y;
    int facing;
    float anim_time, overlay_time, overlay_mix;
    float blink_timer, squash_timer;
    float look_nx, look_ny, mouth_smooth, ik_mix_smooth;
    A2D_Vec2 ik_target_smooth;
    bool on_ground;
    float prev_stride_sin;
    A2D_EventCallback on_event;
    void *event_user_data;
} A2D_Avatar;

/* Interfaz agnóstica de 6 primitivas para conectar cualquier motor gráfico 2D */
typedef struct {
    void *ctx;
    void (*fill_circle)(void *ctx, A2D_Vec2 c, float r, A2D_Color col);
    void (*fill_ellipse)(void *ctx, A2D_Vec2 c, float rx, float ry, A2D_Color col);
    void (*fill_capsule)(void *ctx, A2D_Vec2 a, A2D_Vec2 b, float r, A2D_Color col);
    void (*fill_triangle)(void *ctx, A2D_Vec2 a, A2D_Vec2 b, A2D_Vec2 c, A2D_Color col);
    void (*stroke_line)(void *ctx, A2D_Vec2 a, A2D_Vec2 b, float thickness, A2D_Color col);
    void (*stroke_circle)(void *ctx, A2D_Vec2 c, float r, float thickness, A2D_Color col);
} A2D_Renderer;

/* ============================================================================
 * PARTE 2: LÓGICA DEL MÓDULO AVATAR2D (ANIMACIÓN, IK, FÍSICA Y SERIALIZACIÓN)
 * ============================================================================ */

static float a2d_clamp(float v, float lo, float hi) { return (v < lo) ? lo : ((v > hi) ? hi : v); }
static float a2d_lerp(float a, float b, float t) { return a + (b - a) * t; }

static A2D_Color a2d_shade(A2D_Color c, float f) {
    return (A2D_Color){
        (uint8_t)a2d_clamp((float)c.r * f, 0.0f, 255.0f),
        (uint8_t)a2d_clamp((float)c.g * f, 0.0f, 255.0f),
        (uint8_t)a2d_clamp((float)c.b * f, 0.0f, 255.0f),
        c.a
    };
}

static uint32_t xorshift32(uint32_t *s) {
    uint32_t x = *s ? *s : 2463534242u;
    x ^= x << 13; x ^= x >> 17; x ^= x << 5;
    *s = x;
    return x;
}

A2D_Profile avatar2d_default_profile(void) {
    A2D_Profile p;
    p.skin_color  = (A2D_Color){ 235, 185, 148, 255 };
    p.hair_color  = (A2D_Color){ 58, 38, 28, 255 };
    p.eye_color   = (A2D_Color){ 35, 55, 85, 255 };
    p.shirt_color = (A2D_Color){ 52, 120, 210, 255 };
    p.pants_color = (A2D_Color){ 48, 56, 76, 255 };
    p.shoe_color  = (A2D_Color){ 32, 34, 40, 255 };
    p.hair_style  = A2D_HAIR_SHORT;
    p.accessory   = A2D_ACC_NONE;
    p.expression  = A2D_EXPR_NEUTRAL;
    p.scale       = 1.0f;
    p.head_scale  = 1.0f;
    p.torso_width = 1.0f;
    return p;
}

A2D_Profile avatar2d_randomize_profile(uint32_t seed) {
    static const A2D_Color skins[5]  = { {248,210,182,255}, {235,185,148,255}, {205,152,112,255}, {158,108,74,255}, {102,68,48,255} };
    static const A2D_Color hairs[6]  = { {30,26,28,255}, {72,44,28,255}, {175,125,52,255}, {165,55,35,255}, {210,210,215,255}, {70,130,190,255} };
    static const A2D_Color shirts[6] = { {52,120,210,255}, {205,68,68,255}, {55,165,105,255}, {230,155,45,255}, {135,75,185,255}, {45,48,58,255} };
    static const A2D_Color pants[4]  = { {48,56,76,255}, {35,38,44,255}, {110,92,72,255}, {65,85,110,255} };

    A2D_Profile p = avatar2d_default_profile();
    p.skin_color  = skins[xorshift32(&seed) % 5];
    p.hair_color  = hairs[xorshift32(&seed) % 6];
    p.shirt_color = shirts[xorshift32(&seed) % 6];
    p.pants_color = pants[xorshift32(&seed) % 4];
    p.hair_style  = (A2D_HairStyle)(xorshift32(&seed) % A2D_HAIR_COUNT);
    p.accessory   = (A2D_Accessory)(xorshift32(&seed) % A2D_ACC_COUNT);
    p.expression  = (A2D_Expression)(xorshift32(&seed) % A2D_EXPR_COUNT);
    p.head_scale  = 0.90f + 0.25f * ((xorshift32(&seed) % 100) / 100.0f);
    p.torso_width = 0.88f + 0.28f * ((xorshift32(&seed) % 100) / 100.0f);
    return p;
}

/* Guarda todos los rasgos del avatar en un código ASCII corto para DB o red */
int avatar2d_encode_profile(const A2D_Profile *p, char *out_buf, size_t buf_cap) {
    if (!p || !out_buf || buf_cap == 0) return -1;
    int n = snprintf(out_buf, buf_cap,
        "A2D1;%02X%02X%02X;%02X%02X%02X;%02X%02X%02X;%02X%02X%02X;%02X%02X%02X;%02X%02X%02X;%d;%d;%d;%.2f;%.2f;%.2f",
        p->skin_color.r, p->skin_color.g, p->skin_color.b,
        p->hair_color.r, p->hair_color.g, p->hair_color.b,
        p->eye_color.r, p->eye_color.g, p->eye_color.b,
        p->shirt_color.r, p->shirt_color.g, p->shirt_color.b,
        p->pants_color.r, p->pants_color.g, p->pants_color.b,
        p->shoe_color.r, p->shoe_color.g, p->shoe_color.b,
        (int)p->hair_style, (int)p->accessory, (int)p->expression,
        p->scale, p->head_scale, p->torso_width);
    return (n > 0 && (size_t)n < buf_cap) ? n : -1;
}

void avatar2d_init(A2D_Avatar *av, A2D_Profile profile, float x, float ground_y) {
    if (!av) return;
    memset(av, 0, sizeof(*av));
    av->profile = profile;
    av->anim = A2D_ANIM_IDLE;
    av->overlay = A2D_OVERLAY_NONE;
    av->x = x;
    av->y = ground_y;
    av->ground_y = ground_y;
    av->facing = 1;
    av->on_ground = true;
}

/* Evalúa los ángulos objetivo según el estado de locomoción (Track 0) */
static A2D_Pose eval_base_pose(A2D_AnimState state, float t) {
    A2D_Pose p = { 0 };
    switch (state) {
        case A2D_ANIM_IDLE: {
            float breath = sinf(t * 2.5f);
            p.bob_y = breath * 2.0f;
            p.torso_lean = 0.02f;
            p.head_tilt = 0.03f * sinf(t * 1.2f);
            p.front_arm_ang = -0.14f + 0.05f * breath;
            p.back_arm_ang  =  0.14f - 0.05f * breath;
            p.front_forearm_bend = 0.18f;
            p.back_forearm_bend  = 0.18f;
            p.front_leg_ang =  0.18f;
            p.back_leg_ang  = -0.18f;
            break;
        }
        case A2D_ANIM_WALK: {
            float w = t * 7.5f, s = sinf(w), c = cosf(w);
            p.bob_y = -fabsf(c) * 5.0f;
            p.torso_lean = 0.08f;
            p.head_tilt = -0.03f;
            p.front_leg_ang =  0.55f * s;
            p.back_leg_ang  = -0.55f * s;
            p.front_knee_bend = fmaxf(0.05f, -0.55f * c + 0.15f);
            p.back_knee_bend  = fmaxf(0.05f,  0.55f * c + 0.15f);
            p.front_arm_ang = -0.45f * s; /* Brazo contrario a la pierna */
            p.back_arm_ang  =  0.45f * s;
            p.front_forearm_bend = 0.35f + 0.20f * fmaxf(0.0f, -s);
            p.back_forearm_bend  = 0.35f + 0.20f * fmaxf(0.0f,  s);
            break;
        }
        case A2D_ANIM_RUN: {
            float w = t * 12.5f, s = sinf(w), c = cosf(w);
            p.bob_y = -fabsf(c) * 9.0f;
            p.torso_lean = 0.24f;
            p.head_tilt = -0.10f;
            p.front_leg_ang =  0.88f * s;
            p.back_leg_ang  = -0.88f * s;
            p.front_knee_bend = fmaxf(0.10f, -0.95f * c + 0.25f);
            p.back_knee_bend  = fmaxf(0.10f,  0.95f * c + 0.25f);
            p.front_arm_ang = -0.85f * s;
            p.back_arm_ang  =  0.85f * s;
            p.front_forearm_bend = 1.25f;
            p.back_forearm_bend  = 1.25f;
            break;
        }
        case A2D_ANIM_JUMP: {
            p.torso_lean = 0.10f;
            p.front_arm_ang = 2.25f; p.back_arm_ang = 2.05f;
            p.front_forearm_bend = 0.35f; p.back_forearm_bend = 0.35f;
            p.front_leg_ang = 0.48f; p.back_leg_ang = -0.28f;
            p.front_knee_bend = 0.85f; p.back_knee_bend = 0.65f;
            break;
        }
        default: break;
    }
    return p;
}

/* Física secundaria resorte-amortiguador con restricción de longitud máxima */
static void update_spring(A2D_SpringNode *node, A2D_Vec2 rest_pos, float stiffness, float damping,
                          float max_dist, A2D_Vec2 anchor, float dt) {
    if (!node->initialized) {
        node->pos = rest_pos;
        node->vel = (A2D_Vec2){ 0.0f, 0.0f };
        node->initialized = true;
        return;
    }
    float fx = (rest_pos.x - node->pos.x) * stiffness - node->vel.x * damping;
    float fy = (rest_pos.y - node->pos.y) * stiffness - node->vel.y * damping;
    node->vel.x += fx * dt;
    node->vel.y += fy * dt;
    node->pos.x += node->vel.x * dt;
    node->pos.y += node->vel.y * dt;

    float dx = node->pos.x - anchor.x, dy = node->pos.y - anchor.y;
    float d = sqrtf(dx * dx + dy * dy);
    if (d > max_dist && d > 1e-5f) {
        node->pos.x = anchor.x + (dx / d) * max_dist;
        node->pos.y = anchor.y + (dy / d) * max_dist;
    }
}

static A2D_Vec2 limb_end_down(A2D_Vec2 start, float len, float ang, int facing) {
    float a = ang * (float)facing;
    return (A2D_Vec2){ start.x + sinf(a) * len, start.y + cosf(a) * len };
}

/* Solucionador analítico de Cinemática Inversa (IK) para 2 huesos */
static void solve_ik_2bone(A2D_Vec2 root, A2D_Vec2 target, float l1, float l2, int facing,
                           float *out_ang1, float *out_ang2_abs) {
    float dx = target.x - root.x, dy = target.y - root.y;
    float d = a2d_clamp(sqrtf(dx * dx + dy * dy), fabsf(l1 - l2) + 0.5f, (l1 + l2) - 0.5f);
    float base_ang = atan2f(dx, dy);
    float cos_a = a2d_clamp((l1 * l1 + d * d - l2 * l2) / (2.0f * l1 * d), -1.0f, 1.0f);
    float cos_g = a2d_clamp((l1 * l1 + l2 * l2 - d * d) / (2.0f * l1 * l2), -1.0f, 1.0f);
    *out_ang1 = base_ang - acosf(cos_a) * (float)facing;
    *out_ang2_abs = *out_ang1 + (A2D_PI - acosf(cos_g)) * (float)facing;
}

void avatar2d_compute_rig(const A2D_Avatar *av, A2D_RigPoints *out) {
    if (!av || !out) return;
    float s = av->profile.scale;
    int f = (av->facing >= 0) ? 1 : -1;

    /* Squash & Stretch al aterrizar */
    float sq = av->squash_timer;
    out->squash_x = 1.0f + 0.16f * sq;
    out->squash_y = 1.0f - 0.14f * sq;

    float leg_len = 56.0f * s * out->squash_y;
    float thigh_len = 29.0f * s * out->squash_y, calf_len = 27.0f * s * out->squash_y;
    float torso_len = 48.0f * s * out->squash_y;
    float upper_arm = 24.0f * s, forearm = 22.0f * s;

    out->facing = f;
    out->is_blinking = (av->blink_timer > 3.46f);
    out->head_radius = 23.0f * s * av->profile.head_scale;
    out->torso_w = 28.0f * s * av->profile.torso_width * out->squash_x;
    out->limb_r = 6.5f * s;
    out->look_nx = av->look_nx;
    out->look_ny = av->look_ny;
    out->mouth_open = av->mouth_smooth;
    out->ground = (A2D_Vec2){ av->x, av->ground_y };

    /* Pelvis, columna y cabeza */
    out->pelvis = (A2D_Vec2){ av->x, av->y - leg_len + av->pose.bob_y * s };
    float lean = av->pose.torso_lean * (float)f;
    out->chest = (A2D_Vec2){ out->pelvis.x + sinf(lean) * (torso_len * 0.72f), out->pelvis.y - cosf(lean) * (torso_len * 0.72f) };
    out->neck  = (A2D_Vec2){ out->pelvis.x + sinf(lean) * torso_len, out->pelvis.y - cosf(lean) * torso_len };
    float h_ang = lean + av->pose.head_tilt * (float)f;
    out->head  = (A2D_Vec2){ out->neck.x + sinf(h_ang) * (out->head_radius * 1.15f), out->neck.y - cosf(h_ang) * (out->head_radius * 1.15f) };

    /* Hombros y caderas con leve offset 2.5D */
    float sh_off = 5.0f * s * av->profile.torso_width * (float)f;
    out->front_shoulder = (A2D_Vec2){ out->chest.x - sh_off * 0.4f, out->chest.y };
    out->back_shoulder  = (A2D_Vec2){ out->chest.x + sh_off * 0.9f, out->chest.y };
    out->front_hip = (A2D_Vec2){ out->pelvis.x - sh_off * 0.3f, out->pelvis.y };
    out->back_hip  = (A2D_Vec2){ out->pelvis.x + sh_off * 0.6f, out->pelvis.y };

    /* Brazos (el delantero mezcla FK con IK si ik_mix_smooth > 0) */
    out->back_elbow = limb_end_down(out->back_shoulder, upper_arm, av->pose.back_arm_ang, f);
    out->back_hand  = limb_end_down(out->back_elbow, forearm, av->pose.back_arm_ang + av->pose.back_forearm_bend, f);

    float fk_a1 = av->pose.front_arm_ang * (float)f;
    float fk_a2 = (av->pose.front_arm_ang + av->pose.front_forearm_bend) * (float)f;
    if (av->ik_mix_smooth > 0.005f) {
        float ik_a1 = fk_a1, ik_a2 = fk_a2;
        solve_ik_2bone(out->front_shoulder, av->ik_target_smooth, upper_arm, forearm, f, &ik_a1, &ik_a2);
        fk_a1 = a2d_lerp(fk_a1, ik_a1, av->ik_mix_smooth);
        fk_a2 = a2d_lerp(fk_a2, ik_a2, av->ik_mix_smooth);
    }
    out->front_elbow = (A2D_Vec2){ out->front_shoulder.x + sinf(fk_a1) * upper_arm, out->front_shoulder.y + cosf(fk_a1) * upper_arm };
    out->front_hand  = (A2D_Vec2){ out->front_elbow.x + sinf(fk_a2) * forearm, out->front_elbow.y + cosf(fk_a2) * forearm };

    /* Piernas */
    out->back_knee  = limb_end_down(out->back_hip, thigh_len, av->pose.back_leg_ang, f);
    out->back_foot  = limb_end_down(out->back_knee, calf_len, av->pose.back_leg_ang - av->pose.back_knee_bend, f);
    out->front_knee = limb_end_down(out->front_hip, thigh_len, av->pose.front_leg_ang, f);
    out->front_foot = limb_end_down(out->front_knee, calf_len, av->pose.front_leg_ang - av->pose.front_knee_bend, f);

    out->hair_tail  = av->hair_spring.initialized  ? av->hair_spring.pos  : (A2D_Vec2){ out->head.x - 10.0f * f, out->head.y + 22.0f * s };
    out->scarf_tail = av->scarf_spring.initialized ? av->scarf_spring.pos : (A2D_Vec2){ out->neck.x - 12.0f * f, out->neck.y + 20.0f * s };
}

void avatar2d_update(A2D_Avatar *av, const A2D_Inputs *in, float dt) {
    if (!av || dt <= 0.0f) return;
    if (dt > 0.05f) dt = 0.05f;
    A2D_Inputs inp = { 0 };
    if (in) inp = *in;

    av->anim_time += dt;
    av->overlay_time += dt;
    av->blink_timer += dt;
    if (av->blink_timer > 3.6f) av->blink_timer = 0.0f;

    /* Locomoción horizontal y estado base (Track 0) */
    float mx = a2d_clamp(inp.move_x, -1.0f, 1.0f);
    if (fabsf(mx) > 0.05f) {
        av->facing = (mx > 0.0f) ? 1 : -1;
        av->vx = mx * (inp.is_running ? 290.0f : 155.0f);
        if (av->on_ground) av->anim = inp.is_running ? A2D_ANIM_RUN : A2D_ANIM_WALK;
    } else {
        av->vx = 0.0f;
        if (av->on_ground) av->anim = A2D_ANIM_IDLE;
    }

    if (inp.jump_pressed && av->on_ground) {
        av->vy = -470.0f;
        av->on_ground = false;
        av->anim = A2D_ANIM_JUMP;
        if (av->on_event) av->on_event(A2D_EVT_JUMP, av->x, av->y, av->event_user_data);
    }

    /* Gravedad y detección de aterrizaje */
    bool was_on_ground = av->on_ground;
    av->x += av->vx * dt;
    if (!av->on_ground || av->vy < 0.0f) {
        av->vy += 1150.0f * dt;
        av->y += av->vy * dt;
        if (av->y >= av->ground_y) {
            av->y = av->ground_y;
            av->vy = 0.0f;
            av->on_ground = true;
            if (!was_on_ground) {
                av->squash_timer = 1.0f;
                if (av->on_event) av->on_event(A2D_EVT_LAND, av->x, av->y, av->event_user_data);
            }
        }
    }
    av->squash_timer = fmaxf(0.0f, av->squash_timer - dt * 5.0f);

    /* Eventos de pisada sincronizados con el ciclo sinusoidal */
    if (av->on_ground && (av->anim == A2D_ANIM_WALK || av->anim == A2D_ANIM_RUN)) {
        float cur_sin = sinf(av->anim_time * ((av->anim == A2D_ANIM_RUN) ? 12.5f : 7.5f));
        if (av->prev_stride_sin <= 0.0f && cur_sin > 0.0f && av->on_event) av->on_event(A2D_EVT_FOOTSTEP_L, av->x, av->y, av->event_user_data);
        else if (av->prev_stride_sin >= 0.0f && cur_sin < 0.0f && av->on_event) av->on_event(A2D_EVT_FOOTSTEP_R, av->x, av->y, av->event_user_data);
        av->prev_stride_sin = cur_sin;
    }

    /* Track 1: Capa superior simultánea (saludar / hablar) */
    if (inp.wave_active) av->overlay = A2D_OVERLAY_WAVE;
    else if (inp.mouth_open > 0.05f) av->overlay = A2D_OVERLAY_TALK;
    else av->overlay = A2D_OVERLAY_NONE;

    float blend = 1.0f - expf(-14.0f * dt);
    av->overlay_mix = a2d_lerp(av->overlay_mix, (av->overlay != A2D_OVERLAY_NONE) ? 1.0f : 0.0f, blend);

    A2D_Pose target = eval_base_pose(av->anim, av->anim_time);
    if (av->overlay_mix > 0.01f) {
        if (av->overlay == A2D_OVERLAY_WAVE) {
            float wave = sinf(av->overlay_time * 9.5f);
            target.front_arm_ang = a2d_lerp(target.front_arm_ang, 2.35f + 0.14f * wave, av->overlay_mix);
            target.front_forearm_bend = a2d_lerp(target.front_forearm_bend, 0.45f * wave + 0.25f, av->overlay_mix);
            target.head_tilt = a2d_lerp(target.head_tilt, 0.10f * sinf(av->overlay_time * 3.0f), av->overlay_mix);
        } else if (av->overlay == A2D_OVERLAY_TALK) {
            float g = sinf(av->overlay_time * 5.0f);
            target.front_arm_ang = a2d_lerp(target.front_arm_ang, 0.45f + 0.15f * g, av->overlay_mix);
            target.front_forearm_bend = a2d_lerp(target.front_forearm_bend, 1.05f + 0.20f * g, av->overlay_mix);
        }
    }

    av->pose.torso_lean         = a2d_lerp(av->pose.torso_lean, target.torso_lean, blend);
    av->pose.head_tilt          = a2d_lerp(av->pose.head_tilt, target.head_tilt, blend);
    av->pose.bob_y              = a2d_lerp(av->pose.bob_y, target.bob_y, blend);
    av->pose.back_arm_ang       = a2d_lerp(av->pose.back_arm_ang, target.back_arm_ang, blend);
    av->pose.back_forearm_bend  = a2d_lerp(av->pose.back_forearm_bend, target.back_forearm_bend, blend);
    av->pose.front_arm_ang      = a2d_lerp(av->pose.front_arm_ang, target.front_arm_ang, blend);
    av->pose.front_forearm_bend = a2d_lerp(av->pose.front_forearm_bend, target.front_forearm_bend, blend);
    av->pose.back_leg_ang       = a2d_lerp(av->pose.back_leg_ang, target.back_leg_ang, blend);
    av->pose.back_knee_bend     = a2d_lerp(av->pose.back_knee_bend, target.back_knee_bend, blend);
    av->pose.front_leg_ang      = a2d_lerp(av->pose.front_leg_ang, target.front_leg_ang, blend);
    av->pose.front_knee_bend    = a2d_lerp(av->pose.front_knee_bend, target.front_knee_bend, blend);

    /* Paralaje 2.5D de la mirada + Lip-Sync + IK */
    float lx_t = (float)av->facing * 0.45f, ly_t = 0.0f;
    if (inp.look_active) {
        lx_t = a2d_clamp((inp.look_target.x - av->x) / 140.0f, -1.0f, 1.0f);
        ly_t = a2d_clamp((inp.look_target.y - (av->y - 120.0f * av->profile.scale)) / 140.0f, -1.0f, 1.0f);
        if (fabsf(mx) < 0.05f && fabsf(inp.look_target.x - av->x) > 12.0f) av->facing = (inp.look_target.x >= av->x) ? 1 : -1;
    }
    av->look_nx = a2d_lerp(av->look_nx, lx_t, blend);
    av->look_ny = a2d_lerp(av->look_ny, ly_t, blend);
    av->mouth_smooth = a2d_lerp(av->mouth_smooth, a2d_clamp(inp.mouth_open, 0.0f, 1.0f), 1.0f - expf(-22.0f * dt));
    av->ik_mix_smooth = a2d_lerp(av->ik_mix_smooth, inp.ik_arm_active ? a2d_clamp(inp.ik_mix, 0.0f, 1.0f) : 0.0f, blend);
    if (inp.ik_arm_active) {
        av->ik_target_smooth.x = a2d_lerp(av->ik_target_smooth.x, inp.ik_arm_target.x, blend);
        av->ik_target_smooth.y = a2d_lerp(av->ik_target_smooth.y, inp.ik_arm_target.y, blend);
    }

    /* Actualizar resortes de pelo largo y bufanda */
    A2D_RigPoints rig;
    avatar2d_compute_rig(av, &rig);
    float s = av->profile.scale;
    A2D_Vec2 hair_rest  = { rig.head.x - (14.0f * s + av->vx * 0.04f) * (float)rig.facing, rig.head.y + 26.0f * s };
    A2D_Vec2 scarf_rest = { rig.neck.x - (18.0f * s + av->vx * 0.05f) * (float)rig.facing, rig.neck.y + 24.0f * s };
    update_spring(&av->hair_spring, hair_rest, 95.0f, 11.0f, 36.0f * s, rig.head, dt);
    update_spring(&av->scarf_spring, scarf_rest, 80.0f, 9.5f, 34.0f * s, rig.neck, dt);
}

/* ============================================================================
 * PARTE 3: RENDERIZADOR AGNÓSTICO + ADAPTADOR RAYLIB + PROGRAMA DEMO
 * ============================================================================ */

static void draw_top_semicircle(const A2D_Renderer *gfx, A2D_Vec2 c, float r, A2D_Color col) {
    const int segs = 14;
    for (int i = 0; i < segs; ++i) {
        float a0 = A2D_PI * (1.0f - (float)i / (float)segs);
        float a1 = A2D_PI * (1.0f - (float)(i + 1) / (float)segs);
        A2D_Vec2 p0 = { c.x + cosf(a0) * r, c.y - sinf(a0) * r };
        A2D_Vec2 p1 = { c.x + cosf(a1) * r, c.y - sinf(a1) * r };
        gfx->fill_triangle(gfx->ctx, c, p1, p0, col);
    }
}

void avatar2d_render(const A2D_Avatar *av, const A2D_Renderer *gfx) {
    if (!av || !gfx || !gfx->fill_circle || !gfx->fill_ellipse || !gfx->fill_capsule ||
        !gfx->fill_triangle || !gfx->stroke_line || !gfx->stroke_circle) return;

    A2D_RigPoints r;
    avatar2d_compute_rig(av, &r);
    const A2D_Profile *pr = &av->profile;
    float s = pr->scale;

    /* 1. Sombra */
    float sh_s = fmaxf(0.35f, 1.0f - fmaxf(0.0f, av->ground_y - av->y) / 220.0f);
    gfx->fill_ellipse(gfx->ctx, (A2D_Vec2){ r.ground.x, r.ground.y + 4.0f }, 26.0f * s * sh_s * r.squash_x, 7.0f * s * sh_s, (A2D_Color){ 0,0,0,55 });

    /* 2. Capa trasera (extremidades oscurecidas + colas con física) */
    gfx->fill_capsule(gfx->ctx, r.back_hip, r.back_knee, r.limb_r, a2d_shade(pr->pants_color, 0.78f));
    gfx->fill_capsule(gfx->ctx, r.back_knee, r.back_foot, r.limb_r * 0.9f, a2d_shade(pr->pants_color, 0.78f));
    gfx->fill_circle(gfx->ctx, (A2D_Vec2){ r.back_foot.x + 4.0f * r.facing, r.back_foot.y + 2.0f }, r.limb_r * 1.15f, a2d_shade(pr->shoe_color, 0.8f));
    gfx->fill_capsule(gfx->ctx, r.back_shoulder, r.back_elbow, r.limb_r * 0.85f, a2d_shade(pr->shirt_color, 0.80f));
    gfx->fill_capsule(gfx->ctx, r.back_elbow, r.back_hand, r.limb_r * 0.80f, a2d_shade(pr->skin_color, 0.82f));
    if (pr->hair_style == A2D_HAIR_LONG) gfx->fill_capsule(gfx->ctx, r.head, r.hair_tail, r.head_radius * 0.82f, a2d_shade(pr->hair_color, 0.85f));
    if (pr->accessory == A2D_ACC_SCARF)  gfx->fill_capsule(gfx->ctx, r.neck, r.scarf_tail, 5.5f * s, (A2D_Color){ 175,42,52,255 });

    /* 3. Pierna delantera y Torso */
    gfx->fill_capsule(gfx->ctx, r.front_hip, r.front_knee, r.limb_r, pr->pants_color);
    gfx->fill_capsule(gfx->ctx, r.front_knee, r.front_foot, r.limb_r * 0.9f, pr->pants_color);
    gfx->fill_circle(gfx->ctx, (A2D_Vec2){ r.front_foot.x + 4.0f * r.facing, r.front_foot.y + 2.0f }, r.limb_r * 1.15f, pr->shoe_color);
    gfx->fill_capsule(gfx->ctx, r.pelvis, r.neck, r.torso_w * 0.5f, pr->shirt_color);
    if (pr->accessory == A2D_ACC_SCARF) {
        gfx->fill_capsule(gfx->ctx, (A2D_Vec2){ r.neck.x - 9.0f * s, r.neck.y + 3.0f },
                          (A2D_Vec2){ r.neck.x + 9.0f * s, r.neck.y + 3.0f }, 6.0f * s, (A2D_Color){ 215,55,65,255 });
    }

    /* 4. Cabeza, paralaje 2.5D, expresiones y Lip-Sync */
    if (pr->hair_style == A2D_HAIR_BUN) {
        A2D_Vec2 bun = { r.head.x - (r.head_radius * 0.72f * (float)r.facing) - r.look_nx * 4.0f * s,
                         r.head.y - r.head_radius * 0.85f - r.look_ny * 3.0f * s };
        gfx->fill_circle(gfx->ctx, bun, r.head_radius * 0.42f, pr->hair_color);
    }
    gfx->fill_circle(gfx->ctx, r.head, r.head_radius, pr->skin_color);

    float px = r.look_nx * r.head_radius * 0.34f, py = r.look_ny * r.head_radius * 0.20f;
    A2D_Vec2 eye = { r.head.x + px, r.head.y - r.head_radius * 0.08f + py };
    if (r.is_blinking) {
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ eye.x - 4.0f * s, eye.y }, (A2D_Vec2){ eye.x + 4.0f * s, eye.y }, 2.2f, (A2D_Color){20,20,25,255});
    } else {
        float eye_r = (pr->expression == A2D_EXPR_SURPRISED) ? (4.3f * s) : (3.3f * s);
        gfx->fill_circle(gfx->ctx, eye, eye_r, pr->eye_color);
        gfx->fill_circle(gfx->ctx, (A2D_Vec2){ eye.x + r.look_nx * 1.2f, eye.y - 1.0f }, 1.2f * s, (A2D_Color){255,255,255,255});
    }
    float brow_tilt = (pr->expression == A2D_EXPR_ANGRY) ? 3.5f * s : ((pr->expression == A2D_EXPR_SAD) ? -3.0f * s : 0.0f);
    float brow_y = eye.y - 6.5f * s - ((pr->expression == A2D_EXPR_SURPRISED) ? 2.5f * s : 0.0f);
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ eye.x - 4.5f * s, brow_y - brow_tilt * 0.5f * r.facing },
                     (A2D_Vec2){ eye.x + 4.5f * s, brow_y + brow_tilt * 0.5f * r.facing }, 2.2f * s, pr->hair_color);

    A2D_Vec2 mouth = { r.head.x + px * 0.95f, r.head.y + r.head_radius * 0.36f + py * 0.7f };
    if (r.mouth_open > 0.08f || pr->expression == A2D_EXPR_SURPRISED) {
        float mo = fmaxf(r.mouth_open, (pr->expression == A2D_EXPR_SURPRISED) ? 0.55f : 0.0f);
        gfx->fill_ellipse(gfx->ctx, mouth, 4.5f * s, (1.5f + 4.8f * mo) * s, (A2D_Color){ 130,42,48,255 });
    } else {
        float smile = (pr->expression == A2D_EXPR_HAPPY) ? -3.0f * s : ((pr->expression == A2D_EXPR_SAD || pr->expression == A2D_EXPR_ANGRY) ? 2.5f * s : 0.0f);
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ mouth.x - 4.5f * s, mouth.y + smile }, (A2D_Vec2){ mouth.x + 4.5f * s, mouth.y }, 2.2f * s, (A2D_Color){140,65,60,255});
    }

    if (pr->hair_style != A2D_HAIR_BALD) {
        draw_top_semicircle(gfx, (A2D_Vec2){ r.head.x - px * 0.15f,
                                            r.head.y - r.head_radius * 0.28f -
                                                py * 0.15f },
                            r.head_radius * 1.02f, pr->hair_color);
        if (pr->hair_style == A2D_HAIR_SPIKY) {
            for (int k = -1; k <= 1; ++k) {
                A2D_Vec2 tip = { r.head.x + k * 9.0f * s, r.head.y - r.head_radius * 1.45f };
                A2D_Vec2 b1  = { r.head.x + k * 7.0f * s - 6.0f * s, r.head.y - r.head_radius * 0.7f };
                A2D_Vec2 b2  = { r.head.x + k * 7.0f * s + 6.0f * s, r.head.y - r.head_radius * 0.7f };
                gfx->fill_triangle(gfx->ctx, tip, b1, b2, pr->hair_color);
            }
        }
    }
    if (pr->accessory == A2D_ACC_GLASSES) {
        gfx->stroke_circle(gfx->ctx, eye, 6.0f * s, 1.8f, (A2D_Color){ 25,25,30,255 });
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ eye.x - 10.0f * s * r.facing, eye.y }, (A2D_Vec2){ eye.x - 5.5f * s * r.facing, eye.y }, 1.8f, (A2D_Color){25,25,30,255});
    } else if (pr->accessory == A2D_ACC_CAP) {
        draw_top_semicircle(gfx, (A2D_Vec2){ r.head.x,
                                            r.head.y - r.head_radius * 0.50f },
                            r.head_radius * 1.06f, (A2D_Color){ 200,45,45,255 });
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ r.head.x, r.head.y - r.head_radius * 0.42f }, (A2D_Vec2){ r.head.x + r.head_radius * 1.35f * r.facing, r.head.y - r.head_radius * 0.42f }, 5.0f * s, (A2D_Color){160,30,30,255});
    }

    /* 5. Brazo delantero */
    gfx->fill_capsule(gfx->ctx, r.front_shoulder, r.front_elbow, r.limb_r * 0.85f, pr->shirt_color);
    gfx->fill_capsule(gfx->ctx, r.front_elbow, r.front_hand, r.limb_r * 0.80f, pr->skin_color);
}



/* --- Adaptador a la UI propia ------------------------------------------- */

typedef struct {
    Ui *u;
    float ox, oy, scale;
} A2D_UICtx;

static uint32_t a2d_rgba(A2D_Color c) {
    return ((uint32_t)c.r << 24) | ((uint32_t)c.g << 16) |
           ((uint32_t)c.b << 8) | (uint32_t)c.a;
}

static A2D_Vec2 a2d_ui_pt(const A2D_UICtx *ctx, A2D_Vec2 p) {
    A2D_Vec2 q = { ctx->ox + p.x * ctx->scale,
                   ctx->oy + p.y * ctx->scale };
    return q;
}

static void a2d_ui_circle(void *v, A2D_Vec2 c, float r, A2D_Color col) {
    A2D_UICtx *ctx = (A2D_UICtx *)v;
    A2D_Vec2 p = a2d_ui_pt(ctx, c);
    ui_circle(ctx->u, p.x, p.y, r * ctx->scale, a2d_rgba(col));
}

static void a2d_ui_ellipse(void *v, A2D_Vec2 c, float rx, float ry,
                           A2D_Color col) {
    A2D_UICtx *ctx = (A2D_UICtx *)v;
    A2D_Vec2 p = a2d_ui_pt(ctx, c);
    ui_ellipse(ctx->u, p.x, p.y, rx * ctx->scale, ry * ctx->scale,
               a2d_rgba(col));
}

static void a2d_ui_capsule(void *v, A2D_Vec2 a, A2D_Vec2 b, float r,
                           A2D_Color col) {
    A2D_UICtx *ctx = (A2D_UICtx *)v;
    A2D_Vec2 pa = a2d_ui_pt(ctx, a), pb = a2d_ui_pt(ctx, b);
    uint32_t c = a2d_rgba(col);
    ui_line(ctx->u, pa.x, pa.y, pb.x, pb.y, r * 2.0f * ctx->scale, c);
    ui_circle(ctx->u, pa.x, pa.y, r * ctx->scale, c);
    ui_circle(ctx->u, pb.x, pb.y, r * ctx->scale, c);
}

static void a2d_ui_triangle(void *v, A2D_Vec2 a, A2D_Vec2 b, A2D_Vec2 c,
                            A2D_Color col) {
    A2D_UICtx *ctx = (A2D_UICtx *)v;
    A2D_Vec2 pa = a2d_ui_pt(ctx, a), pb = a2d_ui_pt(ctx, b),
             pc = a2d_ui_pt(ctx, c);
    float xy[6] = { pa.x, pa.y, pb.x, pb.y, pc.x, pc.y };
    ui_poly(ctx->u, xy, 3, a2d_rgba(col));
}

static void a2d_ui_line(void *v, A2D_Vec2 a, A2D_Vec2 b, float t,
                        A2D_Color col) {
    A2D_UICtx *ctx = (A2D_UICtx *)v;
    A2D_Vec2 pa = a2d_ui_pt(ctx, a), pb = a2d_ui_pt(ctx, b);
    ui_line(ctx->u, pa.x, pa.y, pb.x, pb.y, t * ctx->scale, a2d_rgba(col));
}

static void a2d_ui_ring(void *v, A2D_Vec2 c, float r, float t,
                        A2D_Color col) {
    A2D_UICtx *ctx = (A2D_UICtx *)v;
    A2D_Vec2 p = a2d_ui_pt(ctx, c);
    ui_ring(ctx->u, p.x, p.y, r * ctx->scale, t * ctx->scale, 0.0f,
            2.0f * A2D_PI, a2d_rgba(col));
}

void avatar2d_draw_ui(Ui *u, const A2D_Avatar *av, float ox, float oy,
                      float scale) {
    if (!u || !av) return;
    A2D_UICtx ctx = { u, ox, oy, scale };
    A2D_Renderer g = {
        &ctx, a2d_ui_circle, a2d_ui_ellipse, a2d_ui_capsule,
        a2d_ui_triangle, a2d_ui_line, a2d_ui_ring
    };
    avatar2d_render(av, &g);
}
