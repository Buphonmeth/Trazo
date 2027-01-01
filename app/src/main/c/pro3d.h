/**
 * @file pro3d.h
 * @brief API reservada para el futuro motor 3D profesional.
 *
 * No forma parte del build actual. Define la frontera para que `screens_pro3d`
 * pueda construirse sin tocar `figure.c` ni `screens_*`.
 */
#ifndef PRO3D_H
#define PRO3D_H

#include "char.h"
#include "gfx.h"

typedef struct Pro3DScene Pro3DScene;

typedef struct {
    float yaw, pitch, distance;
    float fov;
} Pro3DCamera;

typedef struct {
    float azimuth, elevation, intensity;
    float color[3];
    int kind; /**< 0 clave, 1 relleno, 2 rim. */
} Pro3DLight;

/** @brief Crea una escena a partir del personaje y su entrenamiento. */
Pro3DScene *pro3d_scene_new(const CharSpec *c);
void pro3d_scene_free(Pro3DScene *s);

/** @brief Carga mallas locales; devuelve false si faltan assets. */
bool pro3d_scene_load(Pro3DScene *s, const char *asset_dir);

/** @brief Avanza la escena (turntable, morphs, tela). */
void pro3d_scene_update(Pro3DScene *s, float dt);

/** @brief Dibuja a un framebuffer BGRA con z-buffer. */
bool pro3d_render(Pro3DScene *s, const Pro3DCamera *cam, const Pro3DLight *lights,
                  int n_lights, uint32_t *bgra, int w, int h);

/** @brief Exporta PNG, turntable o glTF. */
bool pro3d_export(Pro3DScene *s, const char *path, int kind);

#endif /* PRO3D_H */
