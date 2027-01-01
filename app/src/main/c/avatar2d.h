/**
 * @file avatar2d.h
 * @brief Avatar 2D procedural, animación, IK y física secundaria.
 *
 * Módulo autónomo en C99, sin memoria dinámica. El render es agnóstico:
 * recibe seis primitivas y puede conectarse a cualquier backend 2D.
 */
#ifndef AVATAR2D_H
#define AVATAR2D_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "ui.h"

#define A2D_PI 3.14159265358979323846f

typedef struct { uint8_t r, g, b, a; } A2D_Color;
typedef struct { float x, y; } A2D_Vec2;

typedef enum {
    A2D_HAIR_SHORT = 0, A2D_HAIR_SPIKY, A2D_HAIR_LONG, A2D_HAIR_BUN,
    A2D_HAIR_BALD, A2D_HAIR_COUNT
} A2D_HairStyle;
typedef enum {
    A2D_ACC_NONE = 0, A2D_ACC_GLASSES, A2D_ACC_CAP, A2D_ACC_SCARF,
    A2D_ACC_COUNT
} A2D_Accessory;
typedef enum {
    A2D_EXPR_NEUTRAL = 0, A2D_EXPR_HAPPY, A2D_EXPR_SURPRISED,
    A2D_EXPR_ANGRY, A2D_EXPR_SAD, A2D_EXPR_COUNT
} A2D_Expression;
typedef enum {
    A2D_ANIM_IDLE = 0, A2D_ANIM_WALK, A2D_ANIM_RUN, A2D_ANIM_JUMP,
    A2D_ANIM_COUNT
} A2D_AnimState;
typedef enum {
    A2D_OVERLAY_NONE = 0, A2D_OVERLAY_WAVE, A2D_OVERLAY_TALK,
    A2D_OVERLAY_COUNT
} A2D_OverlayState;
typedef enum {
    A2D_EVT_NONE = 0, A2D_EVT_FOOTSTEP_L, A2D_EVT_FOOTSTEP_R,
    A2D_EVT_JUMP, A2D_EVT_LAND
} A2D_EventType;

typedef void (*A2D_EventCallback)(A2D_EventType evt, float x, float y,
                                  void *user_data);

typedef struct {
    A2D_Color skin_color, hair_color, eye_color;
    A2D_Color shirt_color, pants_color, shoe_color;
    A2D_HairStyle hair_style;
    A2D_Accessory accessory;
    A2D_Expression expression;
    float scale;
    float head_scale;
    float torso_width;
} A2D_Profile;

typedef struct {
    float move_x;
    bool is_running;
    bool jump_pressed;
    bool wave_active;
    bool look_active;
    A2D_Vec2 look_target;
    bool ik_arm_active;
    A2D_Vec2 ik_arm_target;
    float ik_mix;
    float mouth_open;
} A2D_Inputs;

typedef struct {
    float torso_lean, head_tilt, bob_y;
    float back_arm_ang, back_forearm_bend;
    float front_arm_ang, front_forearm_bend;
    float back_leg_ang, back_knee_bend;
    float front_leg_ang, front_knee_bend;
} A2D_Pose;

typedef struct {
    A2D_Vec2 pos, vel;
    bool initialized;
} A2D_SpringNode;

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

typedef struct {
    void *ctx;
    void (*fill_circle)(void *ctx, A2D_Vec2 c, float r, A2D_Color col);
    void (*fill_ellipse)(void *ctx, A2D_Vec2 c, float rx, float ry,
                         A2D_Color col);
    void (*fill_capsule)(void *ctx, A2D_Vec2 a, A2D_Vec2 b, float r,
                         A2D_Color col);
    void (*fill_triangle)(void *ctx, A2D_Vec2 a, A2D_Vec2 b, A2D_Vec2 c,
                          A2D_Color col);
    void (*stroke_line)(void *ctx, A2D_Vec2 a, A2D_Vec2 b, float thickness,
                        A2D_Color col);
    void (*stroke_circle)(void *ctx, A2D_Vec2 c, float r, float thickness,
                          A2D_Color col);
} A2D_Renderer;

A2D_Profile avatar2d_default_profile(void);
A2D_Profile avatar2d_randomize_profile(uint32_t seed);
int avatar2d_encode_profile(const A2D_Profile *p, char *out_buf,
                            size_t buf_cap);
void avatar2d_init(A2D_Avatar *av, A2D_Profile profile, float x,
                   float ground_y);
void avatar2d_update(A2D_Avatar *av, const A2D_Inputs *in, float dt);
void avatar2d_compute_rig(const A2D_Avatar *av, A2D_RigPoints *out);
void avatar2d_render(const A2D_Avatar *av, const A2D_Renderer *gfx);

/** @brief Dibuja el avatar con las primitivas de la UI (dp). */
void avatar2d_draw_ui(Ui *u, const A2D_Avatar *av, float ox, float oy,
                      float scale);

#endif
