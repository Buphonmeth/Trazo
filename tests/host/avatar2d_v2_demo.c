/**
 * @file avatar2d_v2_demo.c
 * @brief Muestra del módulo anatómico nuevo de Gemini sobre la UI propia.
 */
#include "ui.h"

#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define A2D_PI 3.14159265358979323846f

/* ============================================================================
 * PARTE 1: API Y PARÁMETROS ANATÓMICOS
 * ============================================================================ */

typedef struct { uint8_t r, g, b, a; } A2D_Color;
typedef struct { float x, y; } A2D_Vec2;

typedef enum { A2D_BODY_ATHLETIC = 0, A2D_BODY_AVERAGE, A2D_BODY_SLENDER, A2D_BODY_HEROIC, A2D_BODY_COUNT } A2D_BodyPreset;
typedef enum { A2D_HAIR_PROTAG = 0, A2D_HAIR_SLICK, A2D_HAIR_LONG, A2D_HAIR_PONYTAIL, A2D_HAIR_BOB, A2D_HAIR_COUNT } A2D_HairStyle;
typedef enum { A2D_OUTFIT_JACKET = 0, A2D_OUTFIT_SUIT, A2D_OUTFIT_TURTLENECK, A2D_OUTFIT_CASUAL, A2D_OUTFIT_COUNT } A2D_OutfitStyle;
typedef enum { A2D_ACC_NONE = 0, A2D_ACC_GLASSES, A2D_ACC_SCARF, A2D_ACC_HEADPHONES, A2D_ACC_COUNT } A2D_Accessory;
typedef enum { A2D_EXPR_NEUTRAL = 0, A2D_EXPR_HAPPY, A2D_EXPR_SURPRISED, A2D_EXPR_SERIOUS, A2D_EXPR_SAD, A2D_EXPR_COUNT } A2D_Expression;

typedef enum { A2D_ANIM_IDLE = 0, A2D_ANIM_WALK, A2D_ANIM_RUN, A2D_ANIM_JUMP, A2D_ANIM_COUNT } A2D_AnimState;
typedef enum { A2D_OVERLAY_NONE = 0, A2D_OVERLAY_WAVE, A2D_OVERLAY_TALK, A2D_OVERLAY_COUNT } A2D_OverlayState;
typedef enum { A2D_EVT_NONE = 0, A2D_EVT_FOOTSTEP_L, A2D_EVT_FOOTSTEP_R, A2D_EVT_JUMP, A2D_EVT_LAND } A2D_EventType;

typedef void (*A2D_EventCallback)(A2D_EventType evt, float x, float y, void *user_data);

typedef struct {
    A2D_Color skin_color, hair_color, eye_color;
    A2D_Color outer_color, inner_color, pants_color, shoe_color, line_color;
    A2D_BodyPreset body_preset;
    A2D_HairStyle hair_style;
    A2D_OutfitStyle outfit;
    A2D_Accessory accessory;
    A2D_Expression expression;
    /* Parámetros de anatomía real */
    float scale;         /* Escala visual (1.0 = ~260 px de altura total) */
    float head_ratio;    /* Canon real adulto: 7.5 .. 8.0 cabezas */
    float leg_ratio;     /* Proporción de piernas respecto a estatura [0.46 .. 0.54] */
    float shoulder_w;    /* Ancho biacromial relativo [0.82 .. 1.30] */
    float muscle_tone;   /* Definición muscular (deltoides/gemelo/cuádriceps) [0.0 .. 1.0] */
    float eye_sharpness; /* Apertura vertical de ojos anime [0.70 .. 1.15] */
} A2D_Profile;

typedef struct {
    float move_x;
    bool is_running, jump_pressed, wave_active, look_active, ik_arm_active;
    A2D_Vec2 look_target, ik_arm_target;
    float ik_mix, mouth_open;
} A2D_Inputs;

typedef struct {
    float torso_lean, head_tilt, bob_y;
    float back_arm_ang, back_forearm_bend, front_arm_ang, front_forearm_bend;
    float back_leg_ang, back_knee_bend, front_leg_ang, front_knee_bend;
} A2D_Pose;

typedef struct { A2D_Vec2 pos, vel; bool initialized; } A2D_SpringNode;

/* Puntos anatómicos calculados por frame */
typedef struct {
    A2D_Vec2 ground, pelvis, waist, ribcage, clavicles, neck_top, head, chin, crown;
    A2D_Vec2 back_shoulder, back_elbow, back_wrist, back_hand_tip;
    A2D_Vec2 front_shoulder, front_elbow, front_wrist, front_hand_tip;
    A2D_Vec2 back_hip, back_knee, back_ankle;
    A2D_Vec2 front_hip, front_knee, front_ankle;
    A2D_Vec2 hair_tail, scarf_tail;
    float head_h_full, head_w, total_h;
    float shoulder_half, rib_half, waist_half, hip_half;
    float upper_arm_len, forearm_len, hand_len;
    float thigh_len, calf_len, foot_h;
    float squash_x, squash_y, look_nx, look_ny, mouth_open, lean, head_ang;
    int facing;
    bool is_blinking;
} A2D_RigPoints;

typedef struct {
    A2D_Profile profile;
    A2D_AnimState anim;
    A2D_OverlayState overlay;
    A2D_Pose pose;
    A2D_SpringNode hair_spring, scarf_spring;
    float x, y, vx, vy, ground_y;
    int facing;
    float anim_time, overlay_time, overlay_mix, blink_timer, squash_timer;
    float look_nx, look_ny, mouth_smooth, ik_mix_smooth;
    A2D_Vec2 ik_target_smooth;
    bool on_ground;
    float prev_stride_sin;
    A2D_EventCallback on_event;
    void *event_user_data;
} A2D_Avatar;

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
 * PARTE 2: LÓGICA ANTROPOMÉTRICA, CINEMÁTICA Y FÍSICA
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
    *s = x; return x;
}

static void avatar2d_apply_body_preset(A2D_Profile *p, A2D_BodyPreset preset) {
    p->body_preset = preset;
    switch (preset) {
        case A2D_BODY_ATHLETIC: p->head_ratio = 7.6f; p->leg_ratio = 0.505f; p->shoulder_w = 1.08f; p->muscle_tone = 0.72f; break;
        case A2D_BODY_AVERAGE:  p->head_ratio = 7.3f; p->leg_ratio = 0.495f; p->shoulder_w = 1.00f; p->muscle_tone = 0.42f; break;
        case A2D_BODY_SLENDER:  p->head_ratio = 7.7f; p->leg_ratio = 0.520f; p->shoulder_w = 0.86f; p->muscle_tone = 0.25f; break;
        case A2D_BODY_HEROIC:   p->head_ratio = 8.0f; p->leg_ratio = 0.515f; p->shoulder_w = 1.24f; p->muscle_tone = 0.95f; break;
        default: break;
    }
}

static A2D_Profile avatar2d_default_profile(void) {
    A2D_Profile p;
    p.skin_color    = (A2D_Color){ 246, 214, 192, 255 };
    p.hair_color    = (A2D_Color){ 32, 34, 48, 255 };
    p.eye_color     = (A2D_Color){ 52, 125, 205, 255 };
    p.outer_color   = (A2D_Color){ 38, 44, 58, 255 };
    p.inner_color   = (A2D_Color){ 228, 232, 238, 255 };
    p.pants_color   = (A2D_Color){ 28, 30, 38, 255 };
    p.shoe_color    = (A2D_Color){ 22, 22, 26, 255 };
    p.line_color    = (A2D_Color){ 24, 20, 28, 255 };
    p.hair_style    = A2D_HAIR_PROTAG;
    p.outfit        = A2D_OUTFIT_JACKET;
    p.accessory     = A2D_ACC_NONE;
    p.expression    = A2D_EXPR_SERIOUS;
    p.scale         = 1.0f;
    p.eye_sharpness = 0.88f;
    avatar2d_apply_body_preset(&p, A2D_BODY_ATHLETIC);
    return p;
}

static A2D_Profile avatar2d_randomize_profile(uint32_t seed) {
    static const A2D_Color skins[4]  = { {250,224,205,255}, {244,208,184,255}, {226,180,146,255}, {178,132,98,255} };
    static const A2D_Color hairs[7]  = { {24,24,32,255}, {58,36,28,255}, {215,220,232,255}, {145,42,48,255}, {42,68,118,255}, {188,152,88,255}, {65,45,88,255} };
    static const A2D_Color eyes[6]   = { {52,125,205,255}, {185,55,62,255}, {65,165,115,255}, {205,150,45,255}, {135,75,185,255}, {75,85,95,255} };
    static const A2D_Color outers[6] = { {38,44,58,255}, {118,34,42,255}, {36,78,64,255}, {92,76,62,255}, {32,32,36,255}, {52,72,112,255} };
    static const A2D_Color inners[4] = { {234,236,242,255}, {34,36,42,255}, {185,48,54,255}, {180,192,208,255} };

    A2D_Profile p = avatar2d_default_profile();
    avatar2d_apply_body_preset(&p, (A2D_BodyPreset)(xorshift32(&seed) % A2D_BODY_COUNT));
    p.skin_color    = skins[xorshift32(&seed) % 4];
    p.hair_color    = hairs[xorshift32(&seed) % 7];
    p.eye_color     = eyes[xorshift32(&seed) % 6];
    p.outer_color   = outers[xorshift32(&seed) % 6];
    p.inner_color   = inners[xorshift32(&seed) % 4];
    p.hair_style    = (A2D_HairStyle)(xorshift32(&seed) % A2D_HAIR_COUNT);
    p.outfit        = (A2D_OutfitStyle)(xorshift32(&seed) % A2D_OUTFIT_COUNT);
    p.accessory     = (A2D_Accessory)(xorshift32(&seed) % A2D_ACC_COUNT);
    p.expression    = (A2D_Expression)(xorshift32(&seed) % A2D_EXPR_COUNT);
    p.eye_sharpness = 0.78f + 0.30f * ((xorshift32(&seed) % 100) / 100.0f);
    return p;
}

static int avatar2d_encode_profile(const A2D_Profile *p, char *out_buf, size_t buf_cap) {
    if (!p || !out_buf || buf_cap == 0) return -1;
    int n = snprintf(out_buf, buf_cap,
        "A2D3;%02X%02X%02X;%02X%02X%02X;%02X%02X%02X;%02X%02X%02X;%d;%d;%d;%d;%d;%.1f;%.3f;%.2f;%.2f",
        p->skin_color.r, p->skin_color.g, p->skin_color.b,
        p->hair_color.r, p->hair_color.g, p->hair_color.b,
        p->eye_color.r,  p->eye_color.g,  p->eye_color.b,
        p->outer_color.r,p->outer_color.g,p->outer_color.b,
        (int)p->body_preset, (int)p->hair_style, (int)p->outfit, (int)p->accessory, (int)p->expression,
        p->head_ratio, p->leg_ratio, p->shoulder_w, p->muscle_tone);
    return (n > 0 && (size_t)n < buf_cap) ? n : -1;
}

static void avatar2d_init(A2D_Avatar *av, A2D_Profile profile, float x, float ground_y) {
    if (!av) return;
    memset(av, 0, sizeof(*av));
    av->profile = profile;
    av->anim = A2D_ANIM_IDLE;
    av->overlay = A2D_OVERLAY_NONE;
    av->x = x; av->y = ground_y; av->ground_y = ground_y;
    av->facing = 1; av->on_ground = true;
}

static A2D_Pose eval_base_pose(A2D_AnimState state, float t) {
    A2D_Pose p = { 0 };
    switch (state) {
        case A2D_ANIM_IDLE: {
            float br = sinf(t * 2.1f);
            p.bob_y = br * 1.6f;
            p.torso_lean = 0.015f;
            p.head_tilt = 0.02f * sinf(t * 1.1f);
            p.front_arm_ang = -0.04f + 0.025f * br;
            p.back_arm_ang  =  0.06f - 0.025f * br;
            p.front_forearm_bend = 0.16f;
            p.back_forearm_bend  = 0.12f;
            p.front_leg_ang =  0.07f;
            p.back_leg_ang  = -0.07f;
            break;
        }
        case A2D_ANIM_WALK: {
            float w = t * 6.5f, s = sinf(w), c = cosf(w);
            p.bob_y = -fabsf(c) * 4.5f;
            p.torso_lean = 0.06f;
            p.head_tilt = -0.02f;
            p.front_leg_ang =  0.46f * s;
            p.back_leg_ang  = -0.46f * s;
            p.front_knee_bend = fmaxf(0.03f, -0.50f * c + 0.10f);
            p.back_knee_bend  = fmaxf(0.03f,  0.50f * c + 0.10f);
            p.front_arm_ang = -0.34f * s;
            p.back_arm_ang  =  0.34f * s;
            p.front_forearm_bend = 0.28f + 0.16f * fmaxf(0.0f, -s);
            p.back_forearm_bend  = 0.28f + 0.16f * fmaxf(0.0f,  s);
            break;
        }
        case A2D_ANIM_RUN: {
            float w = t * 11.0f, s = sinf(w), c = cosf(w);
            p.bob_y = -fabsf(c) * 8.5f;
            p.torso_lean = 0.24f;
            p.head_tilt = -0.10f;
            p.front_leg_ang =  0.80f * s;
            p.back_leg_ang  = -0.80f * s;
            p.front_knee_bend = fmaxf(0.06f, -0.92f * c + 0.22f);
            p.back_knee_bend  = fmaxf(0.06f,  0.92f * c + 0.22f);
            p.front_arm_ang = -0.78f * s;
            p.back_arm_ang  =  0.78f * s;
            p.front_forearm_bend = 1.25f;
            p.back_forearm_bend  = 1.25f;
            break;
        }
        case A2D_ANIM_JUMP: {
            p.torso_lean = 0.10f;
            p.front_arm_ang = 1.95f; p.back_arm_ang = 1.75f;
            p.front_forearm_bend = 0.45f; p.back_forearm_bend = 0.45f;
            p.front_leg_ang = 0.42f; p.back_leg_ang = -0.22f;
            p.front_knee_bend = 0.85f; p.back_knee_bend = 0.62f;
            break;
        }
        default: break;
    }
    return p;
}

static void update_spring(A2D_SpringNode *node, A2D_Vec2 rest_pos, float stiffness, float damping,
                          float max_dist, A2D_Vec2 anchor, float dt) {
    if (!node->initialized) { node->pos = rest_pos; node->vel = (A2D_Vec2){0,0}; node->initialized = true; return; }
    float fx = (rest_pos.x - node->pos.x) * stiffness - node->vel.x * damping;
    float fy = (rest_pos.y - node->pos.y) * stiffness - node->vel.y * damping;
    node->vel.x += fx * dt; node->vel.y += fy * dt;
    node->pos.x += node->vel.x * dt; node->pos.y += node->vel.y * dt;
    float dx = node->pos.x - anchor.x, dy = node->pos.y - anchor.y, d = sqrtf(dx*dx + dy*dy);
    if (d > max_dist && d > 1e-5f) { node->pos.x = anchor.x + (dx/d)*max_dist; node->pos.y = anchor.y + (dy/d)*max_dist; }
}

static A2D_Vec2 limb_end_down(A2D_Vec2 start, float len, float ang, int facing) {
    float a = ang * (float)facing;
    return (A2D_Vec2){ start.x + sinf(a) * len, start.y + cosf(a) * len };
}

static void solve_ik_2bone(A2D_Vec2 root, A2D_Vec2 target, float l1, float l2, int facing,
                           float *out_ang1, float *out_ang2_abs) {
    float dx = target.x - root.x, dy = target.y - root.y;
    float d = a2d_clamp(sqrtf(dx*dx + dy*dy), fabsf(l1 - l2) + 0.5f, (l1 + l2) - 0.5f);
    float base_ang = atan2f(dx, dy);
    float cos_a = a2d_clamp((l1*l1 + d*d - l2*l2) / (2.0f*l1*d), -1.0f, 1.0f);
    float cos_g = a2d_clamp((l1*l1 + l2*l2 - d*d) / (2.0f*l1*l2), -1.0f, 1.0f);
    *out_ang1 = base_ang - acosf(cos_a) * (float)facing;
    *out_ang2_abs = *out_ang1 + (A2D_PI - acosf(cos_g)) * (float)facing;
}

static void avatar2d_compute_rig(const A2D_Avatar *av, A2D_RigPoints *out) {
    if (!av || !out) return;
    const A2D_Profile *pr = &av->profile;
    float s = pr->scale;
    int f = (av->facing >= 0) ? 1 : -1;

    float sq = av->squash_timer;
    out->squash_x = 1.0f + 0.12f * sq;
    out->squash_y = 1.0f - 0.10f * sq;

    /* ========================================================================
     * CÁLCULO ANTROPOMÉTRICO REAL (Basado en estatura y canon de H cabezas)
     * ======================================================================== */
    float total_h = 264.0f * s;
    float H = total_h / a2d_clamp(pr->head_ratio, 6.2f, 8.6f); /* 1 unidad de cabeza */
    out->total_h = total_h;
    out->head_h_full = H;
    out->head_w = H * 0.37f; /* Cráneo adulto: ancho total ~0.74 * H */

    /* Piernas = leg_ratio (~50% de la altura total); Fémur 52% / Tibia 48% */
    float leg_len = total_h * a2d_clamp(pr->leg_ratio, 0.45f, 0.55f) * out->squash_y;
    out->foot_h    = 0.28f * H;
    float bone_leg = leg_len - out->foot_h;
    out->thigh_len = bone_leg * 0.52f;
    out->calf_len  = bone_leg * 0.48f;

    /* Tronco + Cuello + Cabeza completan la estatura */
    float neck_len  = 0.34f * H;
    float torso_len = fmaxf(1.8f * H, (total_h * out->squash_y) - leg_len - H - neck_len);

    /* Proporciones reales de extremidad superior:
     * Brazo = 1.24*H (codo en cintura), Antebrazo = 1.04*H (muñeca en cadera), Mano = 0.56*H (muslo medio) */
    out->upper_arm_len = 1.24f * H;
    out->forearm_len   = 1.04f * H;
    out->hand_len      = 0.56f * H;

    /* Anchuras proporcionales al cráneo (hombros adultos ~2.1 - 2.6x ancho de cabeza) */
    out->shoulder_half = (0.58f * H) * pr->shoulder_w * out->squash_x;
    out->rib_half      = (0.48f * H) * (0.85f + 0.15f * pr->shoulder_w) * out->squash_x;
    out->waist_half    = (0.37f * H) * out->squash_x;
    out->hip_half      = (0.44f * H) * out->squash_x;

    out->facing = f;
    out->is_blinking = (av->blink_timer > 3.47f);
    out->look_nx = av->look_nx;
    out->look_ny = av->look_ny;
    out->mouth_open = av->mouth_smooth;
    out->ground = (A2D_Vec2){ av->x, av->ground_y };

    /* Posicionamiento vertical desde el suelo hasta la coronilla */
    out->pelvis = (A2D_Vec2){ av->x, av->y - leg_len + av->pose.bob_y * s };
    float lean = av->pose.torso_lean * (float)f;
    out->lean = lean;
    out->waist     = (A2D_Vec2){ out->pelvis.x + sinf(lean)*(torso_len*0.38f), out->pelvis.y - cosf(lean)*(torso_len*0.38f) };
    out->ribcage   = (A2D_Vec2){ out->pelvis.x + sinf(lean)*(torso_len*0.72f), out->pelvis.y - cosf(lean)*(torso_len*0.72f) };
    out->clavicles = (A2D_Vec2){ out->pelvis.x + sinf(lean)*(torso_len*0.92f), out->pelvis.y - cosf(lean)*(torso_len*0.92f) };
    out->neck_top  = (A2D_Vec2){ out->pelvis.x + sinf(lean)*(torso_len + neck_len), out->pelvis.y - cosf(lean)*(torso_len + neck_len) };

    float h_ang = lean + av->pose.head_tilt * (float)f;
    out->head_ang = h_ang;
    out->chin  = out->neck_top;
    out->head  = (A2D_Vec2){ out->chin.x + sinf(h_ang)*(H*0.50f), out->chin.y - cosf(h_ang)*(H*0.50f) };
    out->crown = (A2D_Vec2){ out->chin.x + sinf(h_ang)*H,          out->chin.y - cosf(h_ang)*H };

    /* Articulaciones con perspectiva 2.5D */
    float sh_off = out->shoulder_half * 0.34f * (float)f;
    out->front_shoulder = (A2D_Vec2){ out->clavicles.x - sh_off * 0.65f, out->clavicles.y + 0.04f*H };
    out->back_shoulder  = (A2D_Vec2){ out->clavicles.x + sh_off * 1.15f, out->clavicles.y + 0.02f*H };
    out->front_hip = (A2D_Vec2){ out->pelvis.x - out->hip_half * 0.25f * f, out->pelvis.y + 0.05f*H };
    out->back_hip  = (A2D_Vec2){ out->pelvis.x + out->hip_half * 0.45f * f, out->pelvis.y + 0.05f*H };

    /* Brazos (FK o IK de 2 huesos) */
    out->back_elbow    = limb_end_down(out->back_shoulder, out->upper_arm_len, av->pose.back_arm_ang, f);
    out->back_wrist    = limb_end_down(out->back_elbow, out->forearm_len, av->pose.back_arm_ang + av->pose.back_forearm_bend, f);
    out->back_hand_tip = limb_end_down(out->back_wrist, out->hand_len, av->pose.back_arm_ang + av->pose.back_forearm_bend, f);

    float fk_a1 = av->pose.front_arm_ang * (float)f;
    float fk_a2 = (av->pose.front_arm_ang + av->pose.front_forearm_bend) * (float)f;
    if (av->ik_mix_smooth > 0.005f) {
        float ik_a1 = fk_a1, ik_a2 = fk_a2;
        solve_ik_2bone(out->front_shoulder, av->ik_target_smooth, out->upper_arm_len, out->forearm_len, f, &ik_a1, &ik_a2);
        fk_a1 = a2d_lerp(fk_a1, ik_a1, av->ik_mix_smooth);
        fk_a2 = a2d_lerp(fk_a2, ik_a2, av->ik_mix_smooth);
    }
    out->front_elbow    = (A2D_Vec2){ out->front_shoulder.x + sinf(fk_a1)*out->upper_arm_len, out->front_shoulder.y + cosf(fk_a1)*out->upper_arm_len };
    out->front_wrist    = (A2D_Vec2){ out->front_elbow.x + sinf(fk_a2)*out->forearm_len, out->front_elbow.y + cosf(fk_a2)*out->forearm_len };
    out->front_hand_tip = (A2D_Vec2){ out->front_wrist.x + sinf(fk_a2)*out->hand_len, out->front_wrist.y + cosf(fk_a2)*out->hand_len };

    /* Piernas */
    out->back_knee   = limb_end_down(out->back_hip, out->thigh_len, av->pose.back_leg_ang, f);
    out->back_ankle  = limb_end_down(out->back_knee, out->calf_len, av->pose.back_leg_ang - av->pose.back_knee_bend, f);
    out->front_knee  = limb_end_down(out->front_hip, out->thigh_len, av->pose.front_leg_ang, f);
    out->front_ankle = limb_end_down(out->front_knee, out->calf_len, av->pose.front_leg_ang - av->pose.front_knee_bend, f);

    out->hair_tail  = av->hair_spring.initialized  ? av->hair_spring.pos  : (A2D_Vec2){ out->head.x - 0.55f*H*f, out->head.y + 1.5f*H };
    out->scarf_tail = av->scarf_spring.initialized ? av->scarf_spring.pos : (A2D_Vec2){ out->clavicles.x - 0.65f*H*f, out->clavicles.y + 1.3f*H };
}

static void avatar2d_update(A2D_Avatar *av, const A2D_Inputs *in, float dt) {
    if (!av || dt <= 0.0f) return;
    if (dt > 0.05f) dt = 0.05f;
    A2D_Inputs inp = { 0 };
    if (in) inp = *in;

    av->anim_time += dt;
    av->overlay_time += dt;
    av->blink_timer += dt;
    if (av->blink_timer > 3.6f) av->blink_timer = 0.0f;

    float mx = a2d_clamp(inp.move_x, -1.0f, 1.0f);
    if (fabsf(mx) > 0.05f) {
        av->facing = (mx > 0.0f) ? 1 : -1;
        av->vx = mx * (inp.is_running ? 330.0f : 175.0f);
        if (av->on_ground) av->anim = inp.is_running ? A2D_ANIM_RUN : A2D_ANIM_WALK;
    } else {
        av->vx = 0.0f;
        if (av->on_ground) av->anim = A2D_ANIM_IDLE;
    }

    if (inp.jump_pressed && av->on_ground) {
        av->vy = -530.0f; av->on_ground = false; av->anim = A2D_ANIM_JUMP;
        if (av->on_event) av->on_event(A2D_EVT_JUMP, av->x, av->y, av->event_user_data);
    }

    bool was_on_ground = av->on_ground;
    av->x += av->vx * dt;
    if (!av->on_ground || av->vy < 0.0f) {
        av->vy += 1240.0f * dt; av->y += av->vy * dt;
        if (av->y >= av->ground_y) {
            av->y = av->ground_y; av->vy = 0.0f; av->on_ground = true;
            if (!was_on_ground) {
                av->squash_timer = 1.0f;
                if (av->on_event) av->on_event(A2D_EVT_LAND, av->x, av->y, av->event_user_data);
            }
        }
    }
    av->squash_timer = fmaxf(0.0f, av->squash_timer - dt * 5.5f);

    if (av->on_ground && (av->anim == A2D_ANIM_WALK || av->anim == A2D_ANIM_RUN)) {
        float cur_sin = sinf(av->anim_time * ((av->anim == A2D_ANIM_RUN) ? 11.0f : 6.5f));
        if (av->prev_stride_sin <= 0.0f && cur_sin > 0.0f && av->on_event) av->on_event(A2D_EVT_FOOTSTEP_L, av->x, av->y, av->event_user_data);
        else if (av->prev_stride_sin >= 0.0f && cur_sin < 0.0f && av->on_event) av->on_event(A2D_EVT_FOOTSTEP_R, av->x, av->y, av->event_user_data);
        av->prev_stride_sin = cur_sin;
    }

    if (inp.wave_active) av->overlay = A2D_OVERLAY_WAVE;
    else if (inp.mouth_open > 0.05f) av->overlay = A2D_OVERLAY_TALK;
    else av->overlay = A2D_OVERLAY_NONE;

    float blend = 1.0f - expf(-14.0f * dt);
    av->overlay_mix = a2d_lerp(av->overlay_mix, (av->overlay != A2D_OVERLAY_NONE) ? 1.0f : 0.0f, blend);

    A2D_Pose target = eval_base_pose(av->anim, av->anim_time);
    if (av->overlay_mix > 0.01f) {
        if (av->overlay == A2D_OVERLAY_WAVE) {
            float wave = sinf(av->overlay_time * 9.0f);
            target.front_arm_ang = a2d_lerp(target.front_arm_ang, 2.25f + 0.12f * wave, av->overlay_mix);
            target.front_forearm_bend = a2d_lerp(target.front_forearm_bend, 0.42f * wave + 0.25f, av->overlay_mix);
            target.head_tilt = a2d_lerp(target.head_tilt, 0.07f * sinf(av->overlay_time * 3.0f), av->overlay_mix);
        } else if (av->overlay == A2D_OVERLAY_TALK) {
            float g = sinf(av->overlay_time * 5.0f);
            target.front_arm_ang = a2d_lerp(target.front_arm_ang, 0.42f + 0.14f * g, av->overlay_mix);
            target.front_forearm_bend = a2d_lerp(target.front_forearm_bend, 1.08f + 0.18f * g, av->overlay_mix);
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

    float lx_t = (float)av->facing * 0.42f, ly_t = 0.0f;
    if (inp.look_active) {
        lx_t = a2d_clamp((inp.look_target.x - av->x) / 150.0f, -1.0f, 1.0f);
        ly_t = a2d_clamp((inp.look_target.y - (av->y - 230.0f * av->profile.scale)) / 150.0f, -1.0f, 1.0f);
        if (fabsf(mx) < 0.05f && fabsf(inp.look_target.x - av->x) > 14.0f) av->facing = (inp.look_target.x >= av->x) ? 1 : -1;
    }
    av->look_nx = a2d_lerp(av->look_nx, lx_t, blend);
    av->look_ny = a2d_lerp(av->look_ny, ly_t, blend);
    av->mouth_smooth = a2d_lerp(av->mouth_smooth, a2d_clamp(inp.mouth_open, 0.0f, 1.0f), 1.0f - expf(-22.0f * dt));
    av->ik_mix_smooth = a2d_lerp(av->ik_mix_smooth, inp.ik_arm_active ? a2d_clamp(inp.ik_mix, 0.0f, 1.0f) : 0.0f, blend);
    if (inp.ik_arm_active) {
        av->ik_target_smooth.x = a2d_lerp(av->ik_target_smooth.x, inp.ik_arm_target.x, blend);
        av->ik_target_smooth.y = a2d_lerp(av->ik_target_smooth.y, inp.ik_arm_target.y, blend);
    }

    A2D_RigPoints rig;
    avatar2d_compute_rig(av, &rig);
    float H = rig.head_h_full;
    A2D_Vec2 hair_rest  = { rig.head.x - (0.55f * H + av->vx * 0.06f) * (float)rig.facing, rig.head.y + 1.55f * H };
    A2D_Vec2 scarf_rest = { rig.clavicles.x - (0.65f * H + av->vx * 0.07f) * (float)rig.facing, rig.clavicles.y + 1.35f * H };
    update_spring(&av->hair_spring, hair_rest, 85.0f, 9.5f, 1.85f * H, rig.head, dt);
    update_spring(&av->scarf_spring, scarf_rest, 75.0f, 8.5f, 1.65f * H, rig.clavicles, dt);
}

/* ============================================================================
 * PARTE 3: RENDERIZADO ANATÓMICO (MÚSCULOS, MANOS, PIES Y CRÁNEO LOOMIS)
 * ============================================================================ */

static void draw_quad(const A2D_Renderer *gfx, A2D_Vec2 a, A2D_Vec2 b, A2D_Vec2 c, A2D_Vec2 d, A2D_Color col) {
    gfx->fill_triangle(gfx->ctx, a, b, c, col);
    gfx->fill_triangle(gfx->ctx, a, c, d, col);
}

static void draw_tapered_seg(const A2D_Renderer *gfx, A2D_Vec2 a, A2D_Vec2 b, float r1, float r2, A2D_Color col) {
    float dx = b.x - a.x, dy = b.y - a.y, len = sqrtf(dx*dx + dy*dy);
    if (len < 1e-4f) { gfx->fill_circle(gfx->ctx, a, r1, col); return; }
    float nx = -dy / len, ny = dx / len;
    A2D_Vec2 a1 = { a.x + nx*r1, a.y + ny*r1 }, a2 = { a.x - nx*r1, a.y - ny*r1 };
    A2D_Vec2 b2 = { b.x - nx*r2, b.y - ny*r2 }, b1 = { b.x + nx*r2, b.y + ny*r2 };
    gfx->fill_circle(gfx->ctx, a, r1, col);
    gfx->fill_circle(gfx->ctx, b, r2, col);
    draw_quad(gfx, a1, a2, b2, b1, col);
}

/* Pierna anatómica: cuádriceps frontal + rótula + curvatura trasera del gemelo + pie con arco */
static void draw_anatomical_leg(const A2D_Renderer *gfx, A2D_Vec2 hip, A2D_Vec2 knee, A2D_Vec2 ankle,
                                int facing, float H, float tone,
                                A2D_Color pants, A2D_Color shoe, A2D_Color line) {
    float ol = 0.048f * H;
    float dx_t = knee.x - hip.x, dy_t = knee.y - hip.y, len_t = fmaxf(1.0f, sqrtf(dx_t*dx_t + dy_t*dy_t));
    /* Punto medio del muslo desplazado ligeramente hacia adelante (cuádriceps) */
    A2D_Vec2 thigh_mid = {
        a2d_lerp(hip.x, knee.x, 0.42f) + (dy_t / len_t) * (0.045f * H * tone) * facing,
        a2d_lerp(hip.y, knee.y, 0.42f) - (dx_t / len_t) * (0.045f * H * tone) * facing
    };
    float dx_c = ankle.x - knee.x, dy_c = ankle.y - knee.y, len_c = fmaxf(1.0f, sqrtf(dx_c*dx_c + dy_c*dy_c));
    /* Pico del gemelo al 32% bajo la rodilla, desplazado hacia atrás */
    A2D_Vec2 calf_peak = {
        a2d_lerp(knee.x, ankle.x, 0.32f) - (dy_c / len_c) * (0.055f * H * (0.5f + 0.7f*tone)) * facing,
        a2d_lerp(knee.y, ankle.y, 0.32f) + (dx_c / len_c) * (0.055f * H * (0.5f + 0.7f*tone)) * facing
    };

    float r_hip   = (0.22f + 0.03f*tone) * H;
    float r_tmid  = (0.20f + 0.04f*tone) * H;
    float r_knee  = 0.145f * H;
    float r_calf  = (0.15f + 0.045f*tone) * H;
    float r_ank   = 0.095f * H;

    /* Pie anatómico: talón + empeine arqueado + puntera */
    A2D_Vec2 heel = { ankle.x - 0.10f * H * facing, ankle.y + 0.20f * H };
    A2D_Vec2 arch = { ankle.x + 0.06f * H * facing, ankle.y + 0.12f * H };
    A2D_Vec2 toe  = { ankle.x + 0.42f * H * facing, ankle.y + 0.22f * H };

    /* Pasada 1: Lineart exterior continuo */
    draw_tapered_seg(gfx, hip, thigh_mid, r_hip+ol, r_tmid+ol, line);
    draw_tapered_seg(gfx, thigh_mid, knee, r_tmid+ol, r_knee+ol, line);
    draw_tapered_seg(gfx, knee, calf_peak, r_knee+ol, r_calf+ol, line);
    draw_tapered_seg(gfx, calf_peak, ankle, r_calf+ol, r_ank+ol, line);
    draw_tapered_seg(gfx, ankle, heel, r_ank+ol, 0.09f*H+ol, line);
    draw_tapered_seg(gfx, heel, toe, 0.09f*H+ol, 0.06f*H+ol, line);
    draw_tapered_seg(gfx, arch, toe, 0.10f*H+ol, 0.06f*H+ol, line);

    /* Pasada 2: Relleno limpio */
    draw_tapered_seg(gfx, hip, thigh_mid, r_hip, r_tmid, pants);
    draw_tapered_seg(gfx, thigh_mid, knee, r_tmid, r_knee, pants);
    draw_tapered_seg(gfx, knee, calf_peak, r_knee, r_calf, pants);
    draw_tapered_seg(gfx, calf_peak, ankle, r_calf, r_ank, pants);
    draw_tapered_seg(gfx, ankle, heel, r_ank, 0.09f*H, shoe);
    draw_tapered_seg(gfx, heel, toe, 0.09f*H, 0.06f*H, shoe);
    draw_tapered_seg(gfx, arch, toe, 0.10f*H, 0.06f*H, shoe);
}

/* Brazo anatómico: deltoides -> bíceps -> braquiorradial en antebrazo -> mano articulada */
static void draw_anatomical_arm(const A2D_Renderer *gfx, A2D_Vec2 sh, A2D_Vec2 el, A2D_Vec2 wr, A2D_Vec2 hand_tip,
                                int facing, float H, float tone,
                                A2D_Color sleeve, A2D_Color skin, A2D_Color line) {
    float ol = 0.044f * H;
    float dx_f = wr.x - el.x, dy_f = wr.y - el.y, len_f = fmaxf(1.0f, sqrtf(dx_f*dx_f + dy_f*dy_f));
    A2D_Vec2 fore_peak = {
        a2d_lerp(el.x, wr.x, 0.28f) + (dy_f / len_f) * (0.025f * H * tone) * facing,
        a2d_lerp(el.y, wr.y, 0.28f) - (dx_f / len_f) * (0.025f * H * tone) * facing
    };
    float r_delt  = (0.16f + 0.03f*tone) * H;
    float r_el    = 0.115f * H;
    float r_fpeak = (0.125f + 0.025f*tone) * H;
    float r_wr    = 0.082f * H;

    /* Mano anatómica (palma + dedos afinados) */
    A2D_Vec2 palm_mid = { a2d_lerp(wr.x, hand_tip.x, 0.45f), a2d_lerp(wr.y, hand_tip.y, 0.45f) };

    draw_tapered_seg(gfx, sh, el, r_delt+ol, r_el+ol, line);
    draw_tapered_seg(gfx, el, fore_peak, r_el+ol, r_fpeak+ol, line);
    draw_tapered_seg(gfx, fore_peak, wr, r_fpeak+ol, r_wr+ol, line);
    draw_tapered_seg(gfx, wr, palm_mid, r_wr+ol, 0.095f*H+ol, line);
    draw_tapered_seg(gfx, palm_mid, hand_tip, 0.095f*H+ol, 0.042f*H+ol, line);

    draw_tapered_seg(gfx, sh, el, r_delt, r_el, sleeve);
    draw_tapered_seg(gfx, el, fore_peak, r_el, r_fpeak, sleeve);
    draw_tapered_seg(gfx, fore_peak, wr, r_fpeak, r_wr, sleeve);
    draw_tapered_seg(gfx, wr, palm_mid, r_wr, 0.095f*H, skin);
    draw_tapered_seg(gfx, palm_mid, hand_tip, 0.095f*H, 0.042f*H, skin);
}

static void draw_anime_eye(const A2D_Renderer *gfx, A2D_Vec2 c, float ew, float eh, int facing,
                           bool blinking, A2D_Color iris_col, A2D_Color line, float look_nx, float H) {
    float s = H / 32.0f;
    if (blinking) {
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ c.x - ew, c.y }, (A2D_Vec2){ c.x + ew, c.y + 0.02f*H }, 0.065f*H, line);
        return;
    }
    A2D_Color white = { 248, 250, 255, 255 };
    gfx->fill_ellipse(gfx->ctx, c, ew, eh, white);
    A2D_Vec2 ic = { c.x + look_nx * 0.025f * H, c.y + 0.008f * H };
    gfx->fill_ellipse(gfx->ctx, ic, ew * 0.62f, eh * 0.90f, iris_col);
    gfx->fill_ellipse(gfx->ctx, (A2D_Vec2){ ic.x, ic.y - eh*0.22f }, ew * 0.56f, eh * 0.48f, a2d_shade(iris_col, 0.45f));
    gfx->fill_circle(gfx->ctx, ic, ew * 0.27f, line);
    gfx->fill_circle(gfx->ctx, (A2D_Vec2){ ic.x - ew*0.24f, ic.y - eh*0.32f }, 1.15f * s, white);
    gfx->fill_circle(gfx->ctx, (A2D_Vec2){ ic.x + ew*0.20f, ic.y + eh*0.30f }, 0.65f * s, white);
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ c.x - ew*1.05f*facing, c.y - eh*0.35f }, (A2D_Vec2){ c.x, c.y - eh*1.02f }, 0.068f*H, line);
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ c.x, c.y - eh*1.02f }, (A2D_Vec2){ c.x + ew*1.22f*facing, c.y - eh*0.52f }, 0.074f*H, line);
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ c.x - ew*0.65f, c.y + eh*0.95f }, (A2D_Vec2){ c.x + ew*0.65f, c.y + eh*0.95f }, 0.030f*H, a2d_shade(line, 1.3f));
}

static void avatar2d_render(const A2D_Avatar *av, const A2D_Renderer *gfx) {
    if (!av || !gfx || !gfx->fill_circle || !gfx->fill_ellipse || !gfx->fill_capsule ||
        !gfx->fill_triangle || !gfx->stroke_line || !gfx->stroke_circle) return;

    A2D_RigPoints r;
    avatar2d_compute_rig(av, &r);
    const A2D_Profile *pr = &av->profile;
    float H = r.head_h_full, ol = 0.048f * H, tone = pr->muscle_tone;
    int f = r.facing;

    /* 1. Sombra en el suelo */
    float sh_s = fmaxf(0.35f, 1.0f - fmaxf(0.0f, av->ground_y - av->y) / 260.0f);
    gfx->fill_ellipse(gfx->ctx, (A2D_Vec2){ r.ground.x, r.ground.y + 0.12f*H }, 0.90f*H*sh_s*r.squash_x, 0.18f*H*sh_s, (A2D_Color){0,0,0,50});

    /* 2. Capa trasera */
    draw_anatomical_leg(gfx, r.back_hip, r.back_knee, r.back_ankle, f, H, tone,
                        a2d_shade(pr->pants_color, 0.78f), a2d_shade(pr->shoe_color, 0.80f), pr->line_color);
    draw_anatomical_arm(gfx, r.back_shoulder, r.back_elbow, r.back_wrist, r.back_hand_tip, f, H, tone,
                        a2d_shade(pr->outer_color, 0.78f), a2d_shade(pr->skin_color, 0.85f), pr->line_color);

    if (pr->hair_style == A2D_HAIR_LONG || pr->hair_style == A2D_HAIR_PONYTAIL) {
        float hr = (pr->hair_style == A2D_HAIR_LONG) ? (0.34f * H) : (0.16f * H);
        A2D_Vec2 root_h = (pr->hair_style == A2D_HAIR_LONG) ? r.head : (A2D_Vec2){ r.head.x - r.head_w*0.85f*f, r.head.y - 0.16f*H };
        draw_tapered_seg(gfx, root_h, r.hair_tail, hr + ol, 0.09f*H + ol, pr->line_color);
        draw_tapered_seg(gfx, root_h, r.hair_tail, hr, 0.09f*H, a2d_shade(pr->hair_color, 0.82f));
    }
    if (pr->accessory == A2D_ACC_SCARF) {
        draw_tapered_seg(gfx, r.clavicles, r.scarf_tail, 0.17f*H + ol, 0.11f*H + ol, pr->line_color);
        draw_tapered_seg(gfx, r.clavicles, r.scarf_tail, 0.17f*H, 0.11f*H, (A2D_Color){165,38,48,255});
    }

    /* 3. Pierna delantera */
    draw_anatomical_leg(gfx, r.front_hip, r.front_knee, r.front_ankle, f, H, tone,
                        pr->pants_color, pr->shoe_color, pr->line_color);

    /* 4. Torso anatómico: Trapecios -> Caja torácica -> Cintura -> Cadera */
    float lc = cosf(r.lean), ls = sinf(r.lean);
    A2D_Vec2 sh_f = { r.clavicles.x + lc*r.shoulder_half*f,       r.clavicles.y + ls*r.shoulder_half*f };
    A2D_Vec2 sh_b = { r.clavicles.x - lc*r.shoulder_half*0.85f*f, r.clavicles.y - ls*r.shoulder_half*0.85f*f };
    A2D_Vec2 rb_f = { r.ribcage.x   + lc*r.rib_half*f,            r.ribcage.y   + ls*r.rib_half*f };
    A2D_Vec2 rb_b = { r.ribcage.x   - lc*r.rib_half*0.88f*f,      r.ribcage.y   - ls*r.rib_half*0.88f*f };
    A2D_Vec2 wa_f = { r.waist.x     + lc*r.waist_half*f,          r.waist.y     + ls*r.waist_half*f };
    A2D_Vec2 wa_b = { r.waist.x     - lc*r.waist_half*0.92f*f,    r.waist.y     - ls*r.waist_half*0.92f*f };
    A2D_Vec2 pe_f = { r.pelvis.x    + lc*r.hip_half*f,            r.pelvis.y    + ls*r.hip_half*f };
    A2D_Vec2 pe_b = { r.pelvis.x    - lc*r.hip_half*0.95f*f,      r.pelvis.y    - ls*r.hip_half*0.95f*f };

    /* Trapecio anatómico (pendiente cuello -> hombros) */
    A2D_Vec2 nk_f = { r.clavicles.x + lc*0.16f*H*f, r.clavicles.y - 0.14f*H };
    A2D_Vec2 nk_b = { r.clavicles.x - lc*0.16f*H*f, r.clavicles.y - 0.14f*H };
    A2D_Color shirt_fill = (pr->outfit == A2D_OUTFIT_TURTLENECK || pr->outfit == A2D_OUTFIT_CASUAL) ? pr->outer_color : pr->inner_color;

    draw_quad(gfx, nk_b, nk_f, sh_f, sh_b, shirt_fill);
    draw_quad(gfx, sh_b, sh_f, rb_f, rb_b, shirt_fill);
    draw_quad(gfx, rb_b, rb_f, wa_f, wa_b, shirt_fill);
    draw_quad(gfx, wa_b, wa_f, pe_f, pe_b, shirt_fill);

    if (pr->outfit == A2D_OUTFIT_JACKET || pr->outfit == A2D_OUTFIT_SUIT) {
        A2D_Vec2 mc = { r.clavicles.x + lc*0.06f*H*f, r.clavicles.y }, mr = { r.ribcage.x + lc*0.06f*H*f, r.ribcage.y };
        A2D_Vec2 mw = { r.waist.x     + lc*0.07f*H*f, r.waist.y },     mp = { r.pelvis.x  + lc*0.08f*H*f, r.pelvis.y };
        draw_quad(gfx, nk_b, mc, sh_b, sh_b, pr->outer_color);
        draw_quad(gfx, sh_b, mc, mr, rb_b, pr->outer_color);
        draw_quad(gfx, rb_b, mr, mw, wa_b, pr->outer_color);
        draw_quad(gfx, wa_b, mw, mp, pe_b, pr->outer_color);
        gfx->fill_triangle(gfx->ctx, nk_f, sh_f, rb_f, a2d_shade(pr->outer_color, 0.85f));
        if (pr->outfit == A2D_OUTFIT_SUIT) {
            draw_tapered_seg(gfx, (A2D_Vec2){ r.clavicles.x + lc*0.12f*H*f, r.clavicles.y },
                             (A2D_Vec2){ r.waist.x + lc*0.12f*H*f, r.waist.y }, 0.05f*H, 0.09f*H, (A2D_Color){165,38,46,255});
        }
    }
    gfx->stroke_line(gfx->ctx, nk_b, sh_b, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, sh_b, rb_b, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, rb_b, wa_b, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, wa_b, pe_b, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, nk_f, sh_f, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, sh_f, rb_f, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, rb_f, wa_f, ol, pr->line_color);
    gfx->stroke_line(gfx->ctx, wa_f, pe_f, ol, pr->line_color);

    /* 5. Cuello anatómico con sombra cel-shaded del mentón y clavículas */
    draw_tapered_seg(gfx, r.clavicles, r.head, 0.15f*H + ol, 0.135f*H + ol, pr->line_color);
    draw_tapered_seg(gfx, r.clavicles, r.head, 0.15f*H, 0.135f*H, pr->skin_color);
    gfx->fill_triangle(gfx->ctx, r.chin, (A2D_Vec2){ r.clavicles.x - 0.13f*H, r.clavicles.y - 0.05f*H },
                       (A2D_Vec2){ r.clavicles.x + 0.13f*H, r.clavicles.y - 0.05f*H }, a2d_shade(pr->skin_color, 0.80f));
    if (pr->outfit == A2D_OUTFIT_CASUAL || tone > 0.5f) {
        /* Línea sutil de clavículas */
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ r.clavicles.x - 0.25f*H, r.clavicles.y + 0.04f*H },
                         (A2D_Vec2){ r.clavicles.x - 0.06f*H, r.clavicles.y + 0.08f*H }, 0.025f*H, a2d_shade(pr->skin_color, 0.72f));
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ r.clavicles.x + 0.25f*H, r.clavicles.y + 0.04f*H },
                         (A2D_Vec2){ r.clavicles.x + 0.06f*H, r.clavicles.y + 0.08f*H }, 0.025f*H, a2d_shade(pr->skin_color, 0.72f));
    }
    if (pr->outfit == A2D_OUTFIT_TURTLENECK) {
        draw_tapered_seg(gfx, r.clavicles, (A2D_Vec2){ r.clavicles.x, r.clavicles.y - 0.24f*H }, 0.18f*H, 0.17f*H, pr->outer_color);
    } else if (pr->accessory == A2D_ACC_SCARF) {
        draw_tapered_seg(gfx, (A2D_Vec2){ r.clavicles.x - 0.22f*H, r.clavicles.y },
                         (A2D_Vec2){ r.clavicles.x + 0.22f*H, r.clavicles.y }, 0.16f*H, 0.16f*H, (A2D_Color){205,48,58,255});
    }

    /* 6. Cráneo adulto (Canon Loomis: ojos al 50%, nariz al 72%, boca al 83%) */
    float hw = r.head_w;
    float prof = a2d_clamp((fabsf(r.look_nx) - 0.25f) / 0.75f, 0.0f, 1.0f);
    A2D_Vec2 cranium_c = { r.head.x, r.head.y - 0.13f * H };
    A2D_Vec2 brow_f    = { r.head.x + (hw*0.95f + 0.03f*H*prof) * f, r.head.y - 0.07f * H };
    A2D_Vec2 nose_prof = { r.head.x + (hw*0.96f + 0.09f*H*prof) * f, r.head.y + 0.20f * H };
    A2D_Vec2 cheek_f   = { r.head.x + hw * 0.90f * f, r.head.y + 0.26f * H };
    A2D_Vec2 jaw_b     = { r.head.x - hw * 0.85f * f, r.head.y + 0.26f * H };
    A2D_Vec2 back_h    = { r.head.x - hw * 0.98f * f, r.head.y - 0.04f * H };

    gfx->fill_circle(gfx->ctx, cranium_c, hw * 1.00f, pr->skin_color);
    draw_quad(gfx, back_h, brow_f, cheek_f, jaw_b, pr->skin_color);
    gfx->fill_triangle(gfx->ctx, brow_f, nose_prof, cheek_f, pr->skin_color);
    gfx->fill_triangle(gfx->ctx, jaw_b, cheek_f, r.chin, pr->skin_color);

    gfx->stroke_line(gfx->ctx, brow_f, nose_prof, ol*0.80f, pr->line_color);
    gfx->stroke_line(gfx->ctx, nose_prof, cheek_f, ol*0.80f, pr->line_color);
    gfx->stroke_line(gfx->ctx, cheek_f, r.chin, ol*0.90f, pr->line_color);
    gfx->stroke_line(gfx->ctx, r.chin, jaw_b, ol*0.90f, pr->line_color);

    /* Oreja ubicada exactamente entre línea de ojos y base de nariz */
    A2D_Vec2 ear = { r.head.x - hw*0.86f*f - r.look_nx*0.06f*H, r.head.y + 0.10f*H };
    gfx->fill_ellipse(gfx->ctx, ear, 0.08f*H, 0.14f*H, a2d_shade(pr->skin_color, 0.90f));
    gfx->stroke_circle(gfx->ctx, ear, 0.085f*H, 0.025f*H, pr->line_color);

    /* 7. Rasgos faciales con paralaje 2.5D */
    float px = r.look_nx * hw * 0.36f, py = r.look_ny * 0.10f * H;
    float eye_y = r.head.y + py; /* Línea de ojos = exacto 50% de la cabeza */
    float eye_eh = 0.095f * H * pr->eye_sharpness, near_ew = 0.125f * H;
    A2D_Vec2 near_eye = { r.head.x + px + 0.08f * H * f, eye_y };
    draw_anime_eye(gfx, near_eye, near_ew, eye_eh, f, r.is_blinking, pr->eye_color, pr->line_color, r.look_nx, H);

    float far_vis = 1.0f - fabsf(r.look_nx);
    if (far_vis > 0.25f) {
        A2D_Vec2 far_eye = { near_eye.x - 0.30f * H * f * (0.4f + 0.6f * far_vis), eye_y };
        draw_anime_eye(gfx, far_eye, near_ew * (0.62f + 0.38f * far_vis), eye_eh, -f, r.is_blinking, pr->eye_color, pr->line_color, r.look_nx, H);
    }

    float b_tilt = (pr->expression == A2D_EXPR_SERIOUS) ? 0.065f*H : ((pr->expression == A2D_EXPR_SAD) ? -0.065f*H : 0.0f);
    float by = eye_y - eye_eh - 0.08f*H - ((pr->expression == A2D_EXPR_SURPRISED) ? 0.07f*H : 0.0f);
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ near_eye.x - 0.12f*H, by - b_tilt*0.5f*f },
                     (A2D_Vec2){ near_eye.x + 0.12f*H, by + b_tilt*0.5f*f }, 0.042f*H, pr->hair_color);

    A2D_Vec2 nose_tip = { r.head.x + px * 1.15f + 0.09f * H * f, r.head.y + 0.21f * H + py * 0.7f };
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ nose_tip.x - 0.04f*H*f, nose_tip.y - 0.10f*H }, nose_tip, 0.032f*H, pr->line_color);

    A2D_Vec2 mouth = { r.head.x + px * 0.85f + 0.02f * H * f, r.head.y + 0.33f * H + py * 0.5f };
    if (r.mouth_open > 0.08f || pr->expression == A2D_EXPR_SURPRISED) {
        float mo = fmaxf(r.mouth_open, (pr->expression == A2D_EXPR_SURPRISED) ? 0.55f : 0.0f);
        gfx->fill_ellipse(gfx->ctx, mouth, 0.10f*H, (0.03f + 0.09f*mo)*H, (A2D_Color){145,52,58,255});
    } else {
        float sm = (pr->expression == A2D_EXPR_HAPPY) ? -0.06f*H : ((pr->expression == A2D_EXPR_SAD) ? 0.05f*H : 0.0f);
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ mouth.x - 0.09f*H, mouth.y + sm }, (A2D_Vec2){ mouth.x + 0.08f*H, mouth.y }, 0.038f*H, pr->line_color);
    }

    /* 8. Cabello anime y accesorios */
    A2D_Color h_col = pr->hair_color, h_hi = a2d_shade(h_col, 1.45f);
    gfx->fill_ellipse(gfx->ctx, (A2D_Vec2){ r.head.x - px*0.15f, r.head.y - 0.24f*H }, hw * 1.14f, 0.34f * H, h_col);
    int bangs = (pr->hair_style == A2D_HAIR_SLICK) ? 2 : 4;
    for (int i = 0; i < bangs; ++i) {
        float t = ((float)i / (float)(bangs - 1)) - 0.5f;
        float bx = r.head.x + t * hw * 1.50f - px * 0.1f;
        float drop = (pr->hair_style == A2D_HAIR_SLICK) ? (0.02f * H) : (0.28f * H + 0.12f * H * fabsf(t));
        gfx->fill_triangle(gfx->ctx, (A2D_Vec2){ bx + 0.09f*H*f, r.head.y - 0.12f*H + drop },
                           (A2D_Vec2){ bx - 0.13f*H, r.head.y - 0.34f*H }, (A2D_Vec2){ bx + 0.13f*H, r.head.y - 0.34f*H }, h_col);
    }
    A2D_Vec2 side_top = { r.head.x - hw*0.55f*f, r.head.y - 0.14f*H };
    A2D_Vec2 side_tip = { r.head.x - hw*0.45f*f, r.head.y + ((pr->hair_style == A2D_HAIR_BOB) ? 0.62f*H : 0.42f*H) };
    gfx->fill_triangle(gfx->ctx, side_tip, (A2D_Vec2){side_top.x - 0.11f*H, side_top.y}, (A2D_Vec2){side_top.x + 0.11f*H, side_top.y}, h_col);

    if (pr->hair_style == A2D_HAIR_PROTAG) {
        for (int k = -1; k <= 1; ++k) {
            gfx->fill_triangle(gfx->ctx, (A2D_Vec2){ r.head.x + k*0.21f*H - 0.08f*H*f, r.head.y - 0.68f*H },
                               (A2D_Vec2){ r.head.x + k*0.17f*H - 0.14f*H, r.head.y - 0.35f*H },
                               (A2D_Vec2){ r.head.x + k*0.17f*H + 0.14f*H, r.head.y - 0.35f*H }, h_col);
        }
    }
    gfx->stroke_line(gfx->ctx, (A2D_Vec2){ r.head.x - hw*0.45f, r.head.y - 0.38f*H },
                     (A2D_Vec2){ r.head.x + hw*0.40f, r.head.y - 0.39f*H }, 0.06f*H, h_hi);

    if (pr->accessory == A2D_ACC_GLASSES) {
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ near_eye.x - 0.16f*H, near_eye.y - 0.09f*H }, (A2D_Vec2){ near_eye.x + 0.16f*H, near_eye.y - 0.09f*H }, 0.045f*H, pr->line_color);
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ near_eye.x - 0.16f*H, near_eye.y + 0.09f*H }, (A2D_Vec2){ near_eye.x + 0.16f*H, near_eye.y + 0.09f*H }, 0.035f*H, pr->line_color);
        gfx->stroke_line(gfx->ctx, (A2D_Vec2){ near_eye.x - 0.16f*H*f, near_eye.y - 0.06f*H }, ear, 0.04f*H, pr->line_color);
    } else if (pr->accessory == A2D_ACC_HEADPHONES) {
        gfx->stroke_line(gfx->ctx, ear, (A2D_Vec2){ r.head.x - 0.05f*H*f, r.head.y - 0.56f*H }, 0.09f*H, (A2D_Color){45,48,56,255});
        gfx->fill_ellipse(gfx->ctx, ear, 0.13f*H, 0.19f*H, (A2D_Color){205,52,62,255});
    }

    /* 9. Brazo delantero */
    draw_anatomical_arm(gfx, r.front_shoulder, r.front_elbow, r.front_wrist, r.front_hand_tip, f, H, tone,
                        pr->outer_color, pr->skin_color, pr->line_color);
}


/* --- Adaptador UI ------------------------------------------------------- */
typedef struct { Ui *u; float ox, oy, scale; } A2D_UICtx;
static uint32_t a2d_ui_rgba(A2D_Color c) {
    return ((uint32_t)c.r << 24) | ((uint32_t)c.g << 16) |
           ((uint32_t)c.b << 8) | (uint32_t)c.a;
}
static A2D_Vec2 a2d_ui_pt(const A2D_UICtx *c, A2D_Vec2 p) {
    A2D_Vec2 q = { c->ox + p.x * c->scale, c->oy + p.y * c->scale };
    return q;
}
static void a2d_ui_circle(void *v, A2D_Vec2 c, float r, A2D_Color col) {
    A2D_UICtx *x = (A2D_UICtx *)v; A2D_Vec2 p = a2d_ui_pt(x, c);
    ui_circle(x->u, p.x, p.y, r * x->scale, a2d_ui_rgba(col));
}
static void a2d_ui_ellipse(void *v, A2D_Vec2 c, float rx, float ry, A2D_Color col) {
    A2D_UICtx *x = (A2D_UICtx *)v; A2D_Vec2 p = a2d_ui_pt(x, c);
    ui_ellipse(x->u, p.x, p.y, rx * x->scale, ry * x->scale, a2d_ui_rgba(col));
}
static void a2d_ui_capsule(void *v, A2D_Vec2 a, A2D_Vec2 b, float r, A2D_Color col) {
    A2D_UICtx *x = (A2D_UICtx *)v; A2D_Vec2 pa = a2d_ui_pt(x, a), pb = a2d_ui_pt(x, b);
    uint32_t c = a2d_ui_rgba(col);
    ui_line(x->u, pa.x, pa.y, pb.x, pb.y, r * 2.0f * x->scale, c);
    ui_circle(x->u, pa.x, pa.y, r * x->scale, c);
    ui_circle(x->u, pb.x, pb.y, r * x->scale, c);
}
static void a2d_ui_triangle(void *v, A2D_Vec2 a, A2D_Vec2 b, A2D_Vec2 c, A2D_Color col) {
    A2D_UICtx *x = (A2D_UICtx *)v; A2D_Vec2 pa = a2d_ui_pt(x, a), pb = a2d_ui_pt(x, b), pc = a2d_ui_pt(x, c);
    float xy[6] = { pa.x, pa.y, pb.x, pb.y, pc.x, pc.y };
    ui_poly(x->u, xy, 3, a2d_ui_rgba(col));
}
static void a2d_ui_line(void *v, A2D_Vec2 a, A2D_Vec2 b, float t, A2D_Color col) {
    A2D_UICtx *x = (A2D_UICtx *)v; A2D_Vec2 pa = a2d_ui_pt(x, a), pb = a2d_ui_pt(x, b);
    ui_line(x->u, pa.x, pa.y, pb.x, pb.y, t * x->scale, a2d_ui_rgba(col));
}
static void a2d_ui_ring(void *v, A2D_Vec2 c, float r, float t, A2D_Color col) {
    A2D_UICtx *x = (A2D_UICtx *)v; A2D_Vec2 p = a2d_ui_pt(x, c);
    ui_ring(x->u, p.x, p.y, r * x->scale, t * x->scale, 0, 6.2831853f, a2d_ui_rgba(col));
}
static void draw_avatar(Ui *u, const A2D_Avatar *av, float ox, float oy, float sc) {
    A2D_UICtx ctx = { u, ox, oy, sc };
    A2D_Renderer g = { &ctx, a2d_ui_circle, a2d_ui_ellipse, a2d_ui_capsule,
                       a2d_ui_triangle, a2d_ui_line, a2d_ui_ring };
    avatar2d_render(av, &g);
}
static void step(A2D_Avatar *av, A2D_Inputs in, int n) {
    for (int i = 0; i < n; ++i) {
        avatar2d_update(av, &in, 1.0f / 60.0f);
        av->x = 0; av->y = 0; av->ground_y = 0; av->on_ground = true;
    }
}
static void write_bmp(const char *path, const uint32_t *px, int w, int h) {
    FILE *f = fopen(path, "wb"); if (!f) return;
    uint32_t img = (uint32_t)(w * h * 4); uint8_t hdr[54] = {0};
    hdr[0]='B'; hdr[1]='M'; memcpy(hdr+2,&(uint32_t){54+img},4);
    memcpy(hdr+10,&(uint32_t){54},4); memcpy(hdr+14,&(uint32_t){40},4);
    memcpy(hdr+18,&w,4); memcpy(hdr+22,&h,4);
    memcpy(hdr+26,&(uint16_t){1},2); memcpy(hdr+28,&(uint16_t){32},2);
    memcpy(hdr+34,&img,4); fwrite(hdr,1,54,f);
    for (int y=h-1;y>=0;y--) fwrite(px+(size_t)y*(size_t)w,4,(size_t)w,f);
    fclose(f);
}
int main(void) {
    const int W=2560,H=1440; gfx_set_clear_color(0x10141CFFu); gfx_begin(W,H);
    Ui u; memset(&u,0,sizeof(u)); u.dens=1; u.w=W; u.h=H; u.mx=-1; u.my=-1;
    ui_rect_fill(&u, ui_rect(0,0,W,H), 0x10141CFFu);
    ui_rect_fill(&u, ui_rect(0,1220,W,220), 0x1A202BFFu);
    ui_line(&u,0,1220,W,1220,4,0x2C3542FFu);
    A2D_Profile p[4];
    A2D_BodyPreset bp[4]={A2D_BODY_ATHLETIC,A2D_BODY_AVERAGE,A2D_BODY_SLENDER,A2D_BODY_HEROIC};
    A2D_OutfitStyle of[4]={A2D_OUTFIT_JACKET,A2D_OUTFIT_SUIT,A2D_OUTFIT_CASUAL,A2D_OUTFIT_TURTLENECK};
    A2D_HairStyle hs[4]={A2D_HAIR_PROTAG,A2D_HAIR_SLICK,A2D_HAIR_LONG,A2D_HAIR_PONYTAIL};
    A2D_Expression ex[4]={A2D_EXPR_SERIOUS,A2D_EXPR_HAPPY,A2D_EXPR_NEUTRAL,A2D_EXPR_SURPRISED};
    for(int i=0;i<4;i++){ p[i]=avatar2d_default_profile(); avatar2d_apply_body_preset(&p[i],bp[i]); p[i].outfit=of[i]; p[i].hair_style=hs[i]; p[i].expression=ex[i]; }
    p[1].outer_color=(A2D_Color){118,34,42,255}; p[1].inner_color=(A2D_Color){234,236,242,255};
    p[2].outer_color=(A2D_Color){36,78,64,255}; p[2].inner_color=(A2D_Color){234,236,242,255};
    p[3].outer_color=(A2D_Color){32,32,36,255}; p[3].inner_color=(A2D_Color){185,48,54,255};
    A2D_Avatar av[4]; float xs[4]={320,960,1600,2240};
    for(int i=0;i<4;i++){ avatar2d_init(&av[i],p[i],0,0); A2D_Inputs in={0}; in.wave_active=(i==1); in.look_active=true; in.look_target=(A2D_Vec2){20,-220}; step(&av[i],in,90); draw_avatar(&u,&av[i],xs[i],1300,2.4f); }
    ui_flush(); gfx_end(); int pw,ph; const uint32_t *px=gfx_soft_pixels(&pw,&ph);
    write_bmp("build/preview/avatar2d_v2.bmp",px,pw,ph);
    printf("avatar2d_v2 -> build/preview/avatar2d_v2.bmp (%dx%d)\n",pw,ph);
    return 0;
}
