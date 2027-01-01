/**
 * @file motor_medida_triangulos.h
 * @brief Medida por triángulo en C a partir de la retícula observada y sus
 * correspondencias con T3. Sin Python ni modelos de IA.
 *
 * - Triángulos T3 frontales en encuadre: lados (px y m), ángulos, área (px² y
 *   m²), orientación y desplazamiento de sus vértices de contorno exterior
 *   frente a la silueta observada (pares tipo 1 de MotorReticula).
 * - Triángulos observados: geometría 2D, correspondencia de sus tres vértices
 *   con el triángulo T3 visible que los contiene (baricéntricas), punto 3D
 *   mapeado en la superficie, reproyección y desplazamiento al vértice T3 más
 *   cercano (pares tipo 3).
 * - Curvatura diferencial discreta (Meyer et al.): K gaussiana, H media con
 *   signo (H>0 convexo) y radio 1/|H| por triángulo frontal, por sección y
 *   globales. El Laplaciano se acumula sobre toda la topología válida de
 *   m->tris (no solo los triángulos frontales exportados).
 * - Cortes transversales reales por intersección de plano con toda m->tris:
 *   perímetro, área, ancho, profundidad y radio equivalente; antropometría
 *   automática (pecho, cintura, cadera, muslos, pantorrillas, brazos y
 *   antebrazos) con pose->joints.
 *
 * ESTADO (2026-12-31): pieza 4, solo medida descriptiva. Añade confianza
 * provisional por triángulo, visibilidad del centroide T3 en la máscara
 * observada, validación de geometría/índices y salida de baricéntricas en CSV.
 * El módulo se llama motor_medida_triangulos y NO infiere desplazamientos 3D,
 * no aplica dosis, no rerenderiza y no hace rollback. Sin Python ni IA.
 *
 * CONVENCIONES: side[0]=v0-v1, side[1]=v1-v2, side[2]=v2-v0; angle[i] es el
 * ángulo en v[i]; orient es el signo del producto cruz 2D. 2D en px de trabajo
 * (w x h); 3D en metros del cuerpo evaluado con la pose.
 *
 * PENDIENTE: usar estos campos como entrada de la inferencia 3D regularizada
 * sobre shape keys; validar en foto real; validar la confianza heurística y
 * convertir `in_obs_mask` (centroide) en oclusión por triángulo; conectar
 * dosis, rerender, validación y rollback. La pose heredada sigue siendo 2D
 * frontal ortográfica con giros en el plano.
 */
#ifndef MOTOR_MEDIDA_TRIANGULOS_H
#define MOTOR_MEDIDA_TRIANGULOS_H

#include <stdint.h>
#include "motor_t3.h"
#include "motor_reticula.h"

#define MOTOR_MEDIDA_SCHEMA_VERSION "trazo.medida_triangulos_c/3"
#define MOTOR_MEDIDA_NSECTIONS 17

typedef struct MotorMedidaT3Tri {
    int32_t tri;              /* índice en m->tris */
    int32_t v[3];             /* índices compactos (kept) de T3 */
    float x[3], y[3];         /* proyectados en px de trabajo */
    float wx[3], wy[3], wz[3]; /* mundo en metros */
    float side_px[3];         /* lados: 01, 12, 20 */
    float angle_deg[3];       /* ángulos en v0, v1, v2 */
    float area_px2;
    int orient;               /* signo del área 2D (0 si degenerada) */
    float side_m[3];
    float area_m2;
    float angle3_deg[3];
    int section;              /* 0..16 */
    uint8_t in_obs_mask;      /* 1 si el centroide cae dentro de la máscara observada */
    float confidence;         /* 0..1 heurística: geometría válida y visibilidad del centroide */
    /* Curvatura diferencial discreta (promedio en los 3 vértices del triángulo) */
    float gauss_k_m2;         /* curvatura Gaussiana K (1/m^2) */
    float mean_h_m1;          /* curvatura Media con signo H (1/m, >0 convexo) */
    float radius_m;           /* radio de curvatura local 1/|H| (m, acotado a 10 m) */
    int n_boundary;           /* vértices con par de contorno T3->observado */
    float disp_px[3];         /* -1 si no hay par de contorno en ese vértice */
    float dx[3], dy[3];       /* observado - T3 (px), válido si disp_px>=0 */
    float disp_mean, disp_max; /* sobre los vértices con contorno */
} MotorMedidaT3Tri;

typedef struct MotorMedidaObsTri {
    int32_t obs_t;            /* índice en r->obs_tris */
    int32_t v[3];             /* índices de vértices observados */
    int evaluable;            /* 1 si los 3 vértices tienen superficie T3 */
    int n_t3;                 /* 0..3 vértices con correspondencia de superficie */
    int32_t t3v[3];           /* vértice T3 más cercano por vértice observado */
    int32_t t3t[3];           /* triángulo T3 visible que contiene cada vértice */
    float ox[3], oy[3];       /* observado 2D */
    float side_obs[3];        /* lados observados: 01, 12, 20 (px) */
    float angle_obs[3];       /* ángulos observados en v0, v1, v2 (grados) */
    float area_obs;
    int orient_obs;
    float bary[3][3];         /* [vértice][peso a0,a1,a2] en su triángulo T3 */
    float wx[3], wy[3], wz[3]; /* punto 3D mapeado en la superficie T3 (m) */
    float qx[3], qy[3];       /* proyección del punto 3D mapeado (px) */
    float reproj_err_px;      /* máximo |q - observado| por triángulo */
    float disp_px[3];         /* distancia al vértice T3 más cercano (px) */
    float dx[3], dy[3];       /* observado - vértice T3 (px) */
    float disp_mean, disp_max; /* sobre los vértices con correspondencia */
    float side_surf_px[3];    /* lados del T3 mapeado proyectado (px) */
    float angle_surf_deg[3];  /* ángulos del T3 mapeado proyectado (grados) */
    float area_surf_px2;
    int orient_surf;
    float side_m[3];          /* lados del triángulo 3D mapeado (m) */
    float area_m2;
    float angle_mapped3_deg[3];
    int section;              /* sección geométrica del triángulo observado */
    float confidence;         /* 0..1 penalizado por flip de orientación o reproyección */
} MotorMedidaObsTri;

typedef struct MotorMedidaSectionCurvature {
    int section;               /* 0..16 */
    int n_tris;                /* triángulos T3 frontales en esta sección */
    float area_m2;             /* área 3D total de la sección (m^2) */
    float gauss_k_mean_m2;     /* curvatura Gaussiana media ponderada por área (1/m^2) */
    float mean_h_mean_m1;      /* curvatura Media ponderada por área (1/m) */
    float radius_mean_m;       /* radio de curvatura efectivo 1/|H_mean| (m) */
    float radius_min_m;        /* radio de curvatura mínimo local (cresta/pliegue más cerrado) */
    float convex_ratio;        /* fracción de área con H > 0 (0..1) */
} MotorMedidaSectionCurvature;

typedef struct MotorMedidaCorte {
    int valid;
    int n_segments;
    float perimeter_m;      /* perímetro real de la sección (m) */
    float area_cross_m2;    /* área transversal (m^2) */
    float width_m;          /* diámetro lateral máximo (m) */
    float depth_m;          /* diámetro anteroposterior máximo (m) */
    float equiv_radius_m;   /* radio equivalente sqrt(area / pi) (m) */
} MotorMedidaCorte;

typedef struct MotorMedidaAntropometria {
    MotorMedidaCorte chest, waist, hips;
    MotorMedidaCorte thigh_l, thigh_r, calf_l, calf_r;
    MotorMedidaCorte upperarm_l, upperarm_r, forearm_l, forearm_r;
    float chest_level_frac;      /* 0.35 hombros->caderas */
    float waist_level_frac;      /* fracción elegida 0.55..0.75 (mínimo perímetro) */
    float hips_level_offset_m;   /* desplazamiento elegido -0.04..+0.04 m (máximo perímetro) */
} MotorMedidaAntropometria;

typedef struct MotorMedidaTriangulos {
    int w, h;
    MotorMedidaT3Tri *t3;
    int n_t3_tris;
    int n_t3_boundary;        /* triángulos T3 con algún vértice de contorno */
    int n_t3_boundary_vertices;
    float t3_boundary_disp_mean_px;
    float t3_boundary_disp_max_px;
    MotorMedidaObsTri *obs;
    int n_obs_tris;
    int n_obs_eval;
    float obs_reproj_mean_px; /* media por triángulo evaluable */
    float obs_reproj_max_px;
    float obs_disp_mean_px;   /* media por triángulo evaluable de disp_mean */
    float obs_disp_max_px;
    int n_obs_flips;          /* orientación observada != orientación mapeada */
    int n_bad_geom;           /* suma de ángulos fuera de 180±0.5° o degenerada */
    int n_invalid_inputs;     /* índices fuera de rango, NaN o pares inválidos */
    MotorMedidaSectionCurvature sec_curv[MOTOR_MEDIDA_NSECTIONS];
    float mesh_gauss_k_mean_m2; /* K media global ponderada por área (triángulos frontales) */
    float mesh_mean_h_mean_m1;  /* H media global ponderada por área (1/m) */
    float mesh_radius_mean_m;   /* radio efectivo global 1/|H_media| (m) */
    MotorMedidaAntropometria anthro;
} MotorMedidaTriangulos;

/** Construye la medida por triángulo. r debe haberse construido con la misma
 *  malla/pose que m/pose. Devuelve 1 si OK. */
int motor_medida_triangulos_build(MotorMedidaTriangulos *g,
                                  const MotorReticula *r,
                                  const MotorT3 *m, const MotorT3Pose *pose);

void motor_medida_triangulos_free(MotorMedidaTriangulos *g);

/** Escribe los CSV de triángulos T3 y observados y el resumen JSON. */
int motor_medida_triangulos_write(const MotorMedidaTriangulos *g, const char *dir);

/** Prueba sintética completa: imagen generada desde el propio T3. */
int motor_medida_triangulos_autotest(const char *model_path);

#endif /* MOTOR_MEDIDA_TRIANGULOS_H */
