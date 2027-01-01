/**
 * @file human3d.h
 * @brief Reconstrucción 3D humana desde silueta 2D.
 * 
 * Pipeline completo: máscara → esqueleto → profundidad → mesh → skinning.
 * Exporta .obj y .glb riggado. Sin dependencias externas.
 */
#ifndef HUMAN3D_H
#define HUMAN3D_H

#include <stdint.h>
#include <stddef.h>

#define H3D_JOINT_COUNT 16
#define H3D_BONE_COUNT 11

typedef enum {
    J_PELVIS = 0, J_SPINE, J_NECK, J_HEAD,
    J_L_SHOULDER, J_L_ELBOW, J_L_WRIST,
    J_R_SHOULDER, J_R_ELBOW, J_R_WRIST,
    J_L_HIP, J_L_KNEE, J_L_ANKLE,
    J_R_HIP, J_R_KNEE, J_R_ANKLE
} H3D_JointId;

typedef struct {
    int width;
    int height;
    const uint8_t *rgb;  /* RGB interleaved */
} H3D_Image;

typedef struct {
    uint8_t bg_r, bg_g, bg_b;
    float color_threshold;
    int downsample;
    float depth_scale;
    int smooth_passes;
    int keep_largest_blob;
    int repair_pinches;
    int asymmetric_depth;
} H3D_Config;

typedef struct {
    float pos[H3D_JOINT_COUNT][3];
    int parent[H3D_JOINT_COUNT];
    const char *names[H3D_JOINT_COUNT];
    float neck_y_norm;
    float pelvis_y_norm;
} H3D_Skeleton;

typedef struct {
    int gw, gh;
    int vertex_count;
    int triangle_count;
    float *positions;      /* 3 * vertex_count */
    float *normals;        /* 3 * vertex_count */
    float *texcoords;      /* 2 * vertex_count */
    uint16_t *skin_joints; /* 4 * vertex_count */
    float *skin_weights;   /* 4 * vertex_count */
    int *indices;          /* 3 * triangle_count */
    H3D_Skeleton skeleton;
} H3D_Mesh;

/** @brief Config por defecto (fondo blanco, umbral 45, downsample 2). */
H3D_Config h3d_default_config(void);

/**
 * @brief Reconstruye mesh 3D desde foto RGB.
 * @param img Imagen de entrada (RGB, sin alpha).
 * @param cfg Configuración de reconstrucción.
 * @param out Mesh resultante (llamar a h3d_free_mesh para liberar).
 * @return 0 si éxito, < 0 si error.
 */
int h3d_reconstruct(const H3D_Image *img, const H3D_Config *cfg, H3D_Mesh *out);

/** @brief Libera todos los buffers del mesh. */
void h3d_free_mesh(H3D_Mesh *mesh);

/**
 * @brief Exporta mesh a archivo .obj (con material básico).
 * @param mesh Mesh a exportar.
 * @param path Ruta del archivo .obj.
 * @return 0 si éxito, < 0 si error.
 */
int h3d_export_obj(const H3D_Mesh *mesh, const char *path);

/**
 * @brief Exporta mesh riggada a archivo .glb (glTF 2.0 binario).
 * Incluye esqueleto, skinning y textura embebida.
 * @param mesh Mesh riggada a exportar.
 * @param path Ruta del archivo .glb.
 * @return 0 si éxito, < 0 si error.
 */
int h3d_export_glb(const H3D_Mesh *mesh, const char *path);

/** @brief Nombre de articulación por índice. */
const char *h3d_joint_name(int joint_idx);

#endif /* HUMAN3D_H */
