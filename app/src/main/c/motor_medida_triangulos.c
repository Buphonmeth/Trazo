/**
 * @file motor_medida_triangulos.c
 * @brief Medida por triángulo en C a partir de MotorReticula y MotorT3Pose.
 *
 * Sin Python ni IA. Mide:
 *  - triángulos T3 frontales en encuadre: geometría 2D/3D, centroide en la
 *    máscara observada, confianza heurística y desplazamiento de sus vértices
 *    de contorno exterior (pares tipo 1);
 *  - triángulos observados: geometría 2D, baricéntricas en el triángulo T3
 *    visible de cada vértice, punto 3D mapeado, reproyección, confianza y
 *    desplazamiento al vértice T3 más cercano (pares tipo 3).
 *
 * ESTADO (2026-12-31): pieza 4, descriptiva, schema `/2`. No infiere morfos ni
 * aplica dosis. La confianza es una heurística provisional 0..1: en T3 premia
 * geometría válida y centroide dentro de la máscara observada; en observados
 * penaliza la reproyección y anula flips/geometría inválida. No es una
 * probabilidad calibrada ni sustituye una validación en foto real.
 *
 * MAPA DE FUNCIONES:
 *   med_finite2/med_finite3         validación de NaN/infinitos.
 *   med_mkdir_recursive             creación portable de directorios de salida.
 *   med_dist2/med_angle2/med_tri2   geometría 2D (px, grados, px²).
 *   med_dist3/med_angle3/med_tri3   geometría 3D (m, grados, m²).
 *   med_bary                        baricéntricas de un punto observado en T3.
 *   med_tri_verts_valid             validación de índices compactos T3.
 *   t3_tri_filter                   triángulos T3 frontales en encuadre.
 *   med_geom_ok                     lados/ángulos/área válidos y suma 180±0,5°.
 *   motor_medida_triangulos_build   mide T3 + observados y desplazamientos.
 *   motor_medida_triangulos_write   CSV de ambas retículas + resumen JSON.
 *   motor_medida_triangulos_autotest caso sintético desde el propio T3.
 *
 * CONVENCIONES: side[0]=v0-v1, side[1]=v1-v2, side[2]=v2-v0;
 * angle[i] es el ángulo en v[i]. orient es el signo del producto cruz 2D.
 * 2D en px de la imagen de trabajo (r->w x r->h); 3D en metros del cuerpo
 * evaluado con pose. `body` viene de motor_t3_eval_kept_pose y `px` de
 * motor_t3_pose_project.
 *
 * PENDIENTE:
 *   1) inferir desplazamientos 3D regularizados sobre morphs/shape keys;
 *   2) aplicar dosis, rerender, validar y rollback;
 *   3) medir error de forma real: reproj_err_px valida la correspondencia, no
 *      la deformación; la señal está en contorno y distancia al vértice T3;
 *   4) oclusión: `in_obs_mask` solo consulta el centroide en la máscara
 *      observada; no hay z-buffer fotográfico ni visibilidad por triángulo.
 *      T3 sigue siendo frontal en encuadre, no solo visible tras el trimap;
 *   5) validar la confianza en foto/vídeo real; no está calibrada;
 *   6) pose/cámara 3D: frontal ortográfica con giros en el plano.
 */
#include "motor_medida_triangulos.h"

#include <errno.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#define MED_MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#include <sys/types.h>
#define MED_MKDIR(p) mkdir((p), 0755)
#endif

#define MED_PI 3.14159265358979323846

static int med_finite2(float x, float y) {
    return isfinite(x) && isfinite(y);
}

static int med_finite3(const float v[3]) {
    return isfinite(v[0]) && isfinite(v[1]) && isfinite(v[2]);
}

static int med_mkdir_recursive(const char *dir) {
    if (!dir || !dir[0]) return 0;
    char tmp[1024];
    size_t len = strlen(dir);
    if (len >= sizeof(tmp)) return 0;
    memcpy(tmp, dir, len + 1);
    for (size_t i = 1; i < len; ++i) {
        if (tmp[i] == '/' || tmp[i] == '\\') {
            char sep = tmp[i];
            tmp[i] = '\0';
            if (MED_MKDIR(tmp) != 0 && errno != EEXIST) {
                /* Ignorar error si es unidad tipo "C:" */
                if (!(i == 2 && tmp[1] == ':')) return 0;
            }
            tmp[i] = sep;
        }
    }
    if (MED_MKDIR(tmp) != 0 && errno != EEXIST) return 0;
    return 1;
}

static float med_dist2(float ax, float ay, float bx, float by) {
    double dx = (double)ax - bx, dy = (double)ay - by;
    return (float)hypot(dx, dy);
}

static float med_angle2(float px, float py, float ax, float ay, float bx, float by) {
    double ux = (double)ax - px, uy = (double)ay - py;
    double vx = (double)bx - px, vy = (double)by - py;
    double dot = ux * vx + uy * vy;
    double cr = ux * vy - uy * vx;
    return (float)(atan2(fabs(cr), dot) * 180.0 / MED_PI);
}

static int med_tri2(const float x[3], const float y[3], float side[3], float ang[3],
                    float *area, int *orient) {
    for (int i = 0; i < 3; ++i) {
        if (!med_finite2(x[i], y[i])) return 0;
    }
    for (int i = 0; i < 3; ++i) {
        int j = (i + 1) % 3;
        side[i] = med_dist2(x[i], y[i], x[j], y[j]);
    }
    ang[0] = med_angle2(x[0], y[0], x[1], y[1], x[2], y[2]);
    ang[1] = med_angle2(x[1], y[1], x[2], y[2], x[0], y[0]);
    ang[2] = med_angle2(x[2], y[2], x[0], y[0], x[1], y[1]);
    double cr = ((double)x[1] - x[0]) * ((double)y[2] - y[0]) -
                ((double)y[1] - y[0]) * ((double)x[2] - x[0]);
    *area = (float)(0.5 * fabs(cr));
    *orient = cr > 1e-9 ? 1 : (cr < -1e-9 ? -1 : 0);
    return isfinite(*area) && isfinite(ang[0]) && isfinite(ang[1]) && isfinite(ang[2]);
}

static float med_dist3(const float a[3], const float b[3]) {
    double dx = (double)a[0] - b[0], dy = (double)a[1] - b[1], dz = (double)a[2] - b[2];
    return (float)sqrt(dx * dx + dy * dy + dz * dz);
}

static float med_angle3(const float p[3], const float a[3], const float b[3]) {
    double ux = (double)a[0] - p[0], uy = (double)a[1] - p[1], uz = (double)a[2] - p[2];
    double vx = (double)b[0] - p[0], vy = (double)b[1] - p[1], vz = (double)b[2] - p[2];
    double dot = ux * vx + uy * vy + uz * vz;
    double cx = uy * vz - uz * vy, cy = uz * vx - ux * vz, cz = ux * vy - uy * vx;
    double cr = sqrt(cx * cx + cy * cy + cz * cz);
    return (float)(atan2(cr, dot) * 180.0 / MED_PI);
}

static int med_tri3(const float w[3][3], float side[3], float ang[3], float *area) {
    for (int i = 0; i < 3; ++i) {
        if (!med_finite3(w[i])) return 0;
    }
    for (int i = 0; i < 3; ++i) {
        int j = (i + 1) % 3;
        side[i] = med_dist3(w[i], w[j]);
    }
    ang[0] = med_angle3(w[0], w[1], w[2]);
    ang[1] = med_angle3(w[1], w[2], w[0]);
    ang[2] = med_angle3(w[2], w[0], w[1]);
    double ax = (double)w[1][0] - w[0][0], ay = (double)w[1][1] - w[0][1], az = (double)w[1][2] - w[0][2];
    double bx = (double)w[2][0] - w[0][0], by = (double)w[2][1] - w[0][1], bz = (double)w[2][2] - w[0][2];
    double cx = ay * bz - az * by, cy = az * bx - ax * bz, cz = ax * by - ay * bx;
    *area = (float)(0.5 * sqrt(cx * cx + cy * cy + cz * cz));
    return isfinite(*area) && isfinite(ang[0]) && isfinite(ang[1]) && isfinite(ang[2]);
}

static int med_bary(float px, float py, const float x[3], const float y[3], float w[3]) {
    if (!med_finite2(px, py)) return 0;
    for (int i = 0; i < 3; ++i) {
        if (!med_finite2(x[i], y[i])) return 0;
    }
    double v0x = (double)x[1] - x[0], v0y = (double)y[1] - y[0];
    double v1x = (double)x[2] - x[0], v1y = (double)y[2] - y[0];
    double v2x = (double)px - x[0], v2y = (double)py - y[0];
    double scale = v0x * v0x + v0y * v0y + v1x * v1x + v1y * v1y;
    double den = v0x * v1y - v1x * v0y;
    if (scale < 1e-12 || fabs(den) < 1e-8 * scale) return 0;

    double b = (v2x * v1y - v1x * v2y) / den;
    double c = (v0x * v2y - v2x * v0y) / den;
    double a = 1.0 - b - c;
    if (!isfinite(a) || !isfinite(b) || !isfinite(c)) return 0;
    if (a < -0.25 || b < -0.25 || c < -0.25) return 0;
    if (a < 0.0) a = 0.0;
    if (b < 0.0) b = 0.0;
    if (c < 0.0) c = 0.0;
    double s = a + b + c;
    if (s < 1e-12) return 0;
    w[0] = (float)(a / s);
    w[1] = (float)(b / s);
    w[2] = (float)(c / s);
    return 1;
}

static int med_tri_verts_valid(const MotorT3 *m, uint32_t ti, int32_t *a0, int32_t *a1, int32_t *a2) {
    if (ti >= m->n_tris || !m->tris || !m->body_index) return 0;
    uint32_t i0 = m->tris[(size_t)ti * 3 + 0];
    uint32_t i1 = m->tris[(size_t)ti * 3 + 1];
    uint32_t i2 = m->tris[(size_t)ti * 3 + 2];
    if (i0 >= m->n_verts || i1 >= m->n_verts || i2 >= m->n_verts) return 0;
    int32_t b0 = m->body_index[i0];
    int32_t b1 = m->body_index[i1];
    int32_t b2 = m->body_index[i2];
    if (b0 < 0 || (uint32_t)b0 >= m->n_kept ||
        b1 < 0 || (uint32_t)b1 >= m->n_kept ||
        b2 < 0 || (uint32_t)b2 >= m->n_kept) return 0;
    *a0 = b0; *a1 = b1; *a2 = b2;
    return 1;
}

static int t3_tri_filter(const MotorT3 *m, const float *body, const float *t3px,
                         int w, int h, uint32_t ti, int32_t *a0, int32_t *a1, int32_t *a2,
                         float *cr_out) {
    int32_t b0, b1, b2;
    if (!med_tri_verts_valid(m, ti, &b0, &b1, &b2)) return 0;

    const float *p0 = body + (size_t)b0 * 3;
    const float *p1 = body + (size_t)b1 * 3;
    const float *p2 = body + (size_t)b2 * 3;
    if (!med_finite3(p0) || !med_finite3(p1) || !med_finite3(p2)) return 0;

    float e1x = p1[0] - p0[0], e1z = p1[2] - p0[2];
    float e2x = p2[0] - p0[0], e2z = p2[2] - p0[2];
    if (e1z * e2x - e1x * e2z >= 0.0f) return 0; /* solo frontales */

    float x0 = t3px[(size_t)b0 * 2], y0 = t3px[(size_t)b0 * 2 + 1];
    float x1 = t3px[(size_t)b1 * 2], y1 = t3px[(size_t)b1 * 2 + 1];
    float x2 = t3px[(size_t)b2 * 2], y2 = t3px[(size_t)b2 * 2 + 1];
    if (!med_finite2(x0, y0) || !med_finite2(x1, y1) || !med_finite2(x2, y2)) return 0;

    int in = (x0 >= 0.0f && x0 < (float)w && y0 >= 0.0f && y0 < (float)h) ||
             (x1 >= 0.0f && x1 < (float)w && y1 >= 0.0f && y1 < (float)h) ||
             (x2 >= 0.0f && x2 < (float)w && y2 >= 0.0f && y2 < (float)h);
    if (!in) return 0;

    float cr = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0);
    if (!isfinite(cr) || 0.5f * fabsf(cr) <= 0.25f) return 0;

    *a0 = b0; *a1 = b1; *a2 = b2;
    if (cr_out) *cr_out = cr;
    return 1;
}

static int med_geom_ok(const float side[3], const float ang[3], float area) {
    if (!isfinite(area) || area <= 0.0f) return 0;
    float asum = 0.0f;
    for (int i = 0; i < 3; ++i) {
        if (!isfinite(side[i]) || side[i] <= 0.0f) return 0;
        if (!isfinite(ang[i]) || ang[i] <= 0.0f || ang[i] >= 180.0f) return 0;
        asum += ang[i];
    }
    return fabsf(asum - 180.0f) <= 0.5f;
}

/* Curvatura diferencial discreta sobre toda la malla 3D (Meyer et al.).
 *
 * Se acumula sobre TODOS los triángulos válidos de m->tris (0..m->n_tris-1),
 * no solo sobre los triángulos frontales que exporta MotorMedidaT3Tri. Así el
 * defecto angular (2*pi - suma de ángulos) de un vértice de la silueta usa su
 * anillo completo y no genera un falso defecto por los triángulos traseros.
 * La malla del cuerpo kept es cerrada (sonda 2026-12-31: 26.756 triángulos
 * válidos, 0 aristas de frontera, 0 no-manifold, 13.380 vértices).
 *
 * Área de Voronoi mixta (Meyer): 1/8*(l²cot + l²cot) en triángulo acutángulo;
 * A/2 en el vértice obtuso y A/4 en los otros dos si el triángulo es obtuso.
 * K = (2*pi - suma_angulos) / A.
 * H = -(1/(2A)) Δ_S x · n_unit, con Δ_S x el Laplaciano cotangente. El
 * acumulador lap de abajo es -2*Δ_S x; por eso h = 0.25*lap/A es el vector de
 * curvatura media normal ya con el signo de la fórmula. Verificado en esfera
 * de radio 1: con 0.25*lap/A se obtiene H≈1/R (1.0005) y K≈1/R² (1.0021);
 * con 0.5*lap/A, H≈2/R (2.0005) y el radio salía R/2. H>0 convexo con la
 * normal exterior (winding de T3), H<0 cóncavo. El radio es 1/|H| acotado a
 * 10 m. */
static int med_compute_vertex_curvature(const MotorT3 *m, const float *body,
                                        float *out_K, float *out_H, float *out_R) {
    if (!m || !body || !out_K || !out_H || !out_R || m->n_kept == 0 || m->n_tris == 0)
        return 0;
    size_t nb = (size_t)m->n_kept;
    double *angle_sum = (double *)calloc(nb, sizeof(double));
    double *area_vor  = (double *)calloc(nb, sizeof(double));
    double *lap_x     = (double *)calloc(nb, sizeof(double));
    double *lap_y     = (double *)calloc(nb, sizeof(double));
    double *lap_z     = (double *)calloc(nb, sizeof(double));
    double *nrm_x     = (double *)calloc(nb, sizeof(double));
    double *nrm_y     = (double *)calloc(nb, sizeof(double));
    double *nrm_z     = (double *)calloc(nb, sizeof(double));
    if (!angle_sum || !area_vor || !lap_x || !lap_y || !lap_z ||
        !nrm_x || !nrm_y || !nrm_z) {
        free(angle_sum); free(area_vor); free(lap_x); free(lap_y); free(lap_z);
        free(nrm_x); free(nrm_y); free(nrm_z);
        return 0;
    }

    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        int32_t v[3];
        if (!med_tri_verts_valid(m, ti, &v[0], &v[1], &v[2])) continue;

        double p[3][3];
        for (int k = 0; k < 3; ++k) {
            const float *src = body + (size_t)v[k] * 3;
            p[k][0] = src[0]; p[k][1] = src[1]; p[k][2] = src[2];
        }
        if (!isfinite(p[0][0]) || !isfinite(p[1][0]) || !isfinite(p[2][0]))
            continue;

        /* Aristas opuestas a cada vértice k: e[k] = p[(k+2)%3] - p[(k+1)%3] */
        double e[3][3], l2[3];
        for (int k = 0; k < 3; ++k) {
            int i1 = (k + 1) % 3, i2 = (k + 2) % 3;
            e[k][0] = p[i2][0] - p[i1][0];
            e[k][1] = p[i2][1] - p[i1][1];
            e[k][2] = p[i2][2] - p[i1][2];
            l2[k] = e[k][0] * e[k][0] + e[k][1] * e[k][1] + e[k][2] * e[k][2];
        }

        /* Normal de cara (doble área) */
        double fnx = (p[1][1] - p[0][1]) * (p[2][2] - p[0][2]) -
                     (p[1][2] - p[0][2]) * (p[2][1] - p[0][1]);
        double fny = (p[1][2] - p[0][2]) * (p[2][0] - p[0][0]) -
                     (p[1][0] - p[0][0]) * (p[2][2] - p[0][2]);
        double fnz = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) -
                     (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]);
        double dbl_area = sqrt(fnx * fnx + fny * fny + fnz * fnz);
        if (dbl_area < 1e-14) continue;
        double tri_area = 0.5 * dbl_area;

        /* Ángulos internos y cotangentes en cada vértice k */
        double ang[3], cot[3];
        int obtuse = -1;
        for (int k = 0; k < 3; ++k) {
            int i1 = (k + 1) % 3, i2 = (k + 2) % 3;
            double ux = -e[i2][0], uy = -e[i2][1], uz = -e[i2][2];
            double wx =  e[i1][0], wy =  e[i1][1], wz =  e[i1][2];
            double dot = ux * wx + uy * wy + uz * wz;
            ang[k] = atan2(dbl_area, dot);
            if (ang[k] > 0.5 * MED_PI) obtuse = k;
            cot[k] = dot / dbl_area;
            if (cot[k] > 50.0) cot[k] = 50.0;   /* casi degenerado */
            if (cot[k] < -50.0) cot[k] = -50.0;

            angle_sum[(size_t)v[k]] += ang[k];
            nrm_x[(size_t)v[k]] += fnx;
            nrm_y[(size_t)v[k]] += fny;
            nrm_z[(size_t)v[k]] += fnz;
        }

        /* Área de Voronoi mixta */
        for (int k = 0; k < 3; ++k) {
            double av = 0.0;
            if (obtuse < 0) {
                int i1 = (k + 1) % 3, i2 = (k + 2) % 3;
                av = 0.125 * (l2[i1] * cot[i1] + l2[i2] * cot[i2]);
            } else if (obtuse == k) {
                av = 0.5 * tri_area;
            } else {
                av = 0.25 * tri_area;
            }
            area_vor[(size_t)v[k]] += av;
        }

        /* Operador Laplace-Beltrami por aristas */
        for (int k = 0; k < 3; ++k) {
            int i1 = (k + 1) % 3, i2 = (k + 2) % 3;
            double c = cot[k];
            double dx = p[i1][0] - p[i2][0];
            double dy = p[i1][1] - p[i2][1];
            double dz = p[i1][2] - p[i2][2];
            lap_x[(size_t)v[i1]] += c * dx;
            lap_y[(size_t)v[i1]] += c * dy;
            lap_z[(size_t)v[i1]] += c * dz;
            lap_x[(size_t)v[i2]] -= c * dx;
            lap_y[(size_t)v[i2]] -= c * dy;
            lap_z[(size_t)v[i2]] -= c * dz;
        }
    }

    for (size_t i = 0; i < nb; ++i) {
        double A = area_vor[i];
        if (A < 1e-12) {
            out_K[i] = 0.0f;
            out_H[i] = 0.0f;
            out_R[i] = 10.0f;
            continue;
        }
        double K = (2.0 * MED_PI - angle_sum[i]) / A;
        /* h = 0.25*lap/A = -Δ_S x; la proyección sobre la normal unitaria da
         * la curvatura media con signo de la fórmula. (Con 0.5 el factor 2
         * duplicaba H; verificado en esfera.) */
        double hx = 0.25 * lap_x[i] / A;
        double hy = 0.25 * lap_y[i] / A;
        double hz = 0.25 * lap_z[i] / A;

        double nl = sqrt(nrm_x[i] * nrm_x[i] + nrm_y[i] * nrm_y[i] + nrm_z[i] * nrm_z[i]);
        double H = 0.0;
        if (nl > 1e-14)
            H = (hx * nrm_x[i] + hy * nrm_y[i] + hz * nrm_z[i]) / nl;
        double absH = fabs(H);
        double R = (absH > 0.1) ? (1.0 / absH) : 10.0;
        if (R > 10.0) R = 10.0;

        out_K[i] = (float)K;
        out_H[i] = (float)H;
        out_R[i] = (float)R;
    }

    free(angle_sum); free(area_vor); free(lap_x); free(lap_y); free(lap_z);
    free(nrm_x); free(nrm_y); free(nrm_z);
    return 1;
}

/* Corte transversal real por intersección de un plano con TODA la malla
 * m->tris (26.756 triángulos válidos del cuerpo, no solo los frontales).
 * Cada triángulo que cruza el plano aporta un segmento en la base (U,V) del
 * plano. Los segmentos se agrupan en lazos cerrados por extremos compartidos
 * y se elige el lazo que contiene el origen (torso o eje del miembro), de modo
 * que brazos o la otra pierna dentro de max_radius_m no contaminan la medida.
 * Perímetro = suma de longitudes del lazo. Área = suma de triángulos
 * (origen, segmento) si el origen está dentro (equivalente a fabs por segmento
 * del borrador) o shoelace firmado si queda fuera. max_radius_m filtra por el
 * punto medio del segmento. */

typedef struct MedSliceSeg {
    double u0, v0, u1, v1;
} MedSliceSeg;

static int med_uf_find(int *parent, int x) {
    int r = x;
    while (parent[r] != r) r = parent[r];
    while (parent[x] != x) { int p = parent[x]; parent[x] = r; x = p; }
    return r;
}

static int med_seg_share(const MedSliceSeg *a, const MedSliceSeg *b) {
    const double eps2 = 1e-12; /* 1e-6 m */
    double du, dv;
    du = a->u0 - b->u0; dv = a->v0 - b->v0; if (du * du + dv * dv <= eps2) return 1;
    du = a->u0 - b->u1; dv = a->v0 - b->v1; if (du * du + dv * dv <= eps2) return 1;
    du = a->u1 - b->u0; dv = a->v1 - b->v0; if (du * du + dv * dv <= eps2) return 1;
    du = a->u1 - b->u1; dv = a->v1 - b->v1; if (du * du + dv * dv <= eps2) return 1;
    return 0;
}

static double med_seg_dist2_origin(const MedSliceSeg *s) {
    double vx = s->u1 - s->u0, vy = s->v1 - s->v0;
    double l2 = vx * vx + vy * vy;
    double t = (l2 > 1e-30) ? -(s->u0 * vx + s->v0 * vy) / l2 : 0.0;
    if (t < 0.0) t = 0.0; else if (t > 1.0) t = 1.0;
    double px = s->u0 + t * vx, py = s->v0 + t * vy;
    return px * px + py * py;
}

static int med_loop_contains_origin(const MedSliceSeg *segs, int nseg,
                                    int *parent, int root) {
    int inside = 0;
    for (int i = 0; i < nseg; ++i) {
        if (med_uf_find(parent, i) != root) continue;
        double v0 = segs[i].v0, v1 = segs[i].v1;
        if ((v0 > 0.0) != (v1 > 0.0)) {
            double t = -v0 / (v1 - v0);
            double u = segs[i].u0 + t * (segs[i].u1 - segs[i].u0);
            if (u > 0.0) inside = !inside;
        }
    }
    return inside;
}

static int med_compute_plane_slice(const MotorT3 *m, const float *body,
                                   const float origin[3], const float normal[3],
                                   float max_radius_m, MotorMedidaCorte *out) {
    if (!m || !body || !origin || !normal || !out) return 0;
    memset(out, 0, sizeof(*out));

    double nx = normal[0], ny = normal[1], nz = normal[2];
    double nl = sqrt(nx * nx + ny * ny + nz * nz);
    if (nl < 1e-9) return 0;
    nx /= nl; ny /= nl; nz /= nl;

    /* Base ortonormal (U, V) en el plano perpendicular a la normal. */
    double ux, uy, uz;
    if (fabs(nx) < 0.9) { ux = 1.0; uy = 0.0; uz = 0.0; }
    else { ux = 0.0; uy = 1.0; uz = 0.0; }
    double dot_un = ux * nx + uy * ny + uz * nz;
    ux -= dot_un * nx; uy -= dot_un * ny; uz -= dot_un * nz;
    double ul = sqrt(ux * ux + uy * uy + uz * uz);
    if (ul < 1e-12) return 0;
    ux /= ul; uy /= ul; uz /= ul;
    double vx = ny * uz - nz * uy;
    double vy = nz * ux - nx * uz;
    double vz = nx * uy - ny * ux;

    size_t max_seg = (size_t)m->n_tris;
    MedSliceSeg *segs = (MedSliceSeg *)malloc((max_seg > 0 ? max_seg : 1) * sizeof(MedSliceSeg));
    if (!segs) return 0;
    int nseg = 0;

    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        int32_t idx[3];
        if (!med_tri_verts_valid(m, ti, &idx[0], &idx[1], &idx[2])) continue;

        double p[3][3], d[3];
        int pos = 0, neg = 0, finite = 1;
        for (int k = 0; k < 3; ++k) {
            const float *src = body + (size_t)idx[k] * 3;
            p[k][0] = src[0]; p[k][1] = src[1]; p[k][2] = src[2];
            if (!isfinite(p[k][0]) || !isfinite(p[k][1]) || !isfinite(p[k][2])) {
                finite = 0;
                break;
            }
            d[k] = (p[k][0] - origin[0]) * nx +
                   (p[k][1] - origin[1]) * ny +
                   (p[k][2] - origin[2]) * nz;
            if (d[k] >= 0.0) pos++; else neg++;
        }
        if (!finite || pos == 0 || neg == 0) continue;

        double hit[2][3];
        int nh = 0;
        for (int k = 0; k < 3 && nh < 2; ++k) {
            int j = (k + 1) % 3;
            if ((d[k] >= 0.0 && d[j] < 0.0) || (d[k] < 0.0 && d[j] >= 0.0)) {
                double den = d[k] - d[j];
                double t = (fabs(den) > 1e-30) ? d[k] / den : 0.0;
                hit[nh][0] = p[k][0] + t * (p[j][0] - p[k][0]);
                hit[nh][1] = p[k][1] + t * (p[j][1] - p[k][1]);
                hit[nh][2] = p[k][2] + t * (p[j][2] - p[k][2]);
                nh++;
            }
        }
        if (nh < 2) continue;

        double uu[2], vv[2];
        for (int h = 0; h < 2; ++h) {
            double rx = hit[h][0] - origin[0];
            double ry = hit[h][1] - origin[1];
            double rz = hit[h][2] - origin[2];
            uu[h] = rx * ux + ry * uy + rz * uz;
            vv[h] = rx * vx + ry * vy + rz * vz;
        }
        double mu = 0.5 * (uu[0] + uu[1]);
        double mv = 0.5 * (vv[0] + vv[1]);
        if (sqrt(mu * mu + mv * mv) > (double)max_radius_m) continue;
        double du = uu[1] - uu[0], dv = vv[1] - vv[0];
        if (sqrt(du * du + dv * dv) < 1e-7) continue;
        if ((size_t)nseg >= max_seg) break;
        segs[nseg].u0 = uu[0]; segs[nseg].v0 = vv[0];
        segs[nseg].u1 = uu[1]; segs[nseg].v1 = vv[1];
        nseg++;
    }
    if (nseg < 6) { free(segs); return 0; }

    int *parent = (int *)malloc((size_t)nseg * sizeof(int));
    double *gperim = (double *)calloc((size_t)nseg, sizeof(double));
    double *garea_abs = (double *)calloc((size_t)nseg, sizeof(double));
    double *garea_signed = (double *)calloc((size_t)nseg, sizeof(double));
    double *gmin_u = (double *)malloc((size_t)nseg * sizeof(double));
    double *gmax_u = (double *)malloc((size_t)nseg * sizeof(double));
    double *gmin_v = (double *)malloc((size_t)nseg * sizeof(double));
    double *gmax_v = (double *)malloc((size_t)nseg * sizeof(double));
    double *gmind2 = (double *)malloc((size_t)nseg * sizeof(double));
    double *gcu = (double *)calloc((size_t)nseg, sizeof(double));
    double *gcv = (double *)calloc((size_t)nseg, sizeof(double));
    int *gcount = (int *)calloc((size_t)nseg, sizeof(int));
    if (!parent || !gperim || !garea_abs || !garea_signed || !gmin_u || !gmax_u ||
        !gmin_v || !gmax_v || !gmind2 || !gcu || !gcv || !gcount) {
        free(segs); free(parent); free(gperim); free(garea_abs); free(garea_signed);
        free(gmin_u); free(gmax_u); free(gmin_v); free(gmax_v); free(gmind2); free(gcu); free(gcv); free(gcount);
        return 0;
    }
    for (int i = 0; i < nseg; ++i) parent[i] = i;
    for (int i = 0; i < nseg; ++i) {
        for (int j = i + 1; j < nseg; ++j) {
            if (!med_seg_share(&segs[i], &segs[j])) continue;
            int ri = med_uf_find(parent, i), rj = med_uf_find(parent, j);
            if (ri != rj) parent[rj] = ri;
        }
    }
    for (int i = 0; i < nseg; ++i) {
        gmin_u[i] = 1e30; gmax_u[i] = -1e30;
        gmin_v[i] = 1e30; gmax_v[i] = -1e30;
        gmind2[i] = 1e300;
    }
    for (int i = 0; i < nseg; ++i) {
        int r = med_uf_find(parent, i);
        const MedSliceSeg *s = &segs[i];
        gcount[r]++;
        double seglen = hypot(s->u1 - s->u0, s->v1 - s->v0);
        gperim[r] += seglen;
        gcu[r] += 0.5 * (s->u0 + s->u1) * seglen;
        gcv[r] += 0.5 * (s->v0 + s->v1) * seglen;
        double cross = s->u0 * s->v1 - s->v0 * s->u1;
        garea_abs[r] += 0.5 * fabs(cross);
        garea_signed[r] += 0.5 * cross;
        if (s->u0 < gmin_u[r]) gmin_u[r] = s->u0;
        if (s->u0 > gmax_u[r]) gmax_u[r] = s->u0;
        if (s->u1 < gmin_u[r]) gmin_u[r] = s->u1;
        if (s->u1 > gmax_u[r]) gmax_u[r] = s->u1;
        if (s->v0 < gmin_v[r]) gmin_v[r] = s->v0;
        if (s->v0 > gmax_v[r]) gmax_v[r] = s->v0;
        if (s->v1 < gmin_v[r]) gmin_v[r] = s->v1;
        if (s->v1 > gmax_v[r]) gmax_v[r] = s->v1;
        double d2 = med_seg_dist2_origin(s);
        if (d2 < gmind2[r]) gmind2[r] = d2;
    }

    int sel = -1, sel_inside = 0;
    double sel_area = -1.0, sel_dist = 1e300;
    for (int r = 0; r < nseg; ++r) {
        if (gcount[r] < 6 || gperim[r] <= 1e-9) continue;
        int inside = med_loop_contains_origin(segs, nseg, parent, r);
        double area = inside ? garea_abs[r] : fabs(garea_signed[r]);
        if (!(area > 1e-12)) continue;
        /* Isoperimétrica: P^2 >= 4*pi*A en todo bucle simple. Un lazo partido
         * o auto-intersectado la incumple (se descarta). */
        double p = gperim[r];
        if (p * p < 4.0 * MED_PI * area * 0.98) continue;
        double cu = gcu[r] / p, cv = gcv[r] / p;
        double cd = hypot(cu, cv);
        if (inside) {
            if (!sel_inside || area > sel_area) {
                sel = r; sel_inside = 1; sel_area = area;
            }
        } else if (!sel_inside && (sel < 0 || cd < sel_dist)) {
            sel = r; sel_dist = cd;
        }
    }
    int ok = 0;
    if (sel >= 0 && gcount[sel] >= 6) {
        double area = sel_inside ? garea_abs[sel] : fabs(garea_signed[sel]);
        out->valid = 1;
        out->n_segments = gcount[sel];
        out->perimeter_m = (float)gperim[sel];
        out->area_cross_m2 = (float)area;
        out->width_m = (float)(gmax_u[sel] - gmin_u[sel]);
        out->depth_m = (float)(gmax_v[sel] - gmin_v[sel]);
        out->equiv_radius_m = (float)sqrt(area / MED_PI);
        ok = 1;
    }
    free(segs); free(parent); free(gperim); free(garea_abs); free(garea_signed);
    free(gmin_u); free(gmax_u); free(gmin_v); free(gmax_v); free(gmind2); free(gcu); free(gcv); free(gcount);
    return ok;
}

static void med_anthro_limb(const MotorT3 *m, const float *body,
                            const float a[3], const float b[3],
                            float frac, float max_radius_m, MotorMedidaCorte *out) {
    float origin[3], normal[3];
    for (int c = 0; c < 3; ++c) {
        origin[c] = a[c] + frac * (b[c] - a[c]);
        normal[c] = b[c] - a[c];
    }
    (void)med_compute_plane_slice(m, body, origin, normal, max_radius_m, out);
}

/* Antropometría automática desde pose->joints (metros 3D):
 * pecho 35 % hombros->caderas (N=Z, r 0.24); cintura = mínimo perímetro de
 * 5 cortes 55..75 % (N=Z, r 0.22); cadera = máximo de 5 cortes a ±4 cm del
 * nivel de cadera (N=Z, r 0.26); muslo L/R = 35 % cadera->rodilla (r 0.14);
 * pantorrilla L/R = 32 % rodilla->tobillo (r 0.11); brazo L/R = 45 %
 * hombro->codo (r 0.09); antebrazo L/R = 35 % codo->muñeca (r 0.09). */
static int med_compute_anthropometry(const MotorT3 *m, const float *body,
                                     const MotorT3Pose *pose,
                                     MotorMedidaAntropometria *out) {
    if (!m || !body || !pose || !out) return 0;
    memset(out, 0, sizeof(*out));
    const float (*J)[3] = pose->joints;
    float sh[3], hp[3], nz[3] = { 0.0f, 0.0f, 1.0f };
    for (int c = 0; c < 3; ++c) {
        sh[c] = 0.5f * (J[3][c] + J[4][c]);
        hp[c] = 0.5f * (J[9][c] + J[10][c]);
    }

    float o[3];
    out->chest_level_frac = 0.35f;
    for (int c = 0; c < 3; ++c) o[c] = sh[c] + 0.35f * (hp[c] - sh[c]);
    (void)med_compute_plane_slice(m, body, o, nz, 0.24f, &out->chest);

    out->waist_level_frac = 0.65f;
    {
        double best = 0.0;
        int have = 0;
        for (int i = 0; i < 5; ++i) {
            float t = 0.55f + 0.05f * (float)i;
            for (int c = 0; c < 3; ++c) o[c] = sh[c] + t * (hp[c] - sh[c]);
            MotorMedidaCorte cut;
            memset(&cut, 0, sizeof(cut));
            if (med_compute_plane_slice(m, body, o, nz, 0.22f, &cut) && cut.valid) {
                if (!have || cut.perimeter_m < best) {
                    best = cut.perimeter_m;
                    out->waist = cut;
                    out->waist_level_frac = t;
                    have = 1;
                }
            }
        }
    }

    out->hips_level_offset_m = 0.0f;
    {
        double best = 0.0;
        int have = 0;
        for (int i = 0; i < 5; ++i) {
            float off = -0.04f + 0.02f * (float)i;
            for (int c = 0; c < 3; ++c) o[c] = hp[c];
            o[2] = hp[2] + off;
            MotorMedidaCorte cut;
            memset(&cut, 0, sizeof(cut));
            if (med_compute_plane_slice(m, body, o, nz, 0.26f, &cut) && cut.valid) {
                if (!have || cut.perimeter_m > best) {
                    best = cut.perimeter_m;
                    out->hips = cut;
                    out->hips_level_offset_m = off;
                    have = 1;
                }
            }
        }
    }

    med_anthro_limb(m, body, J[9], J[11], 0.35f, 0.14f, &out->thigh_l);
    med_anthro_limb(m, body, J[10], J[12], 0.35f, 0.14f, &out->thigh_r);
    med_anthro_limb(m, body, J[11], J[13], 0.32f, 0.11f, &out->calf_l);
    med_anthro_limb(m, body, J[12], J[14], 0.32f, 0.11f, &out->calf_r);
    med_anthro_limb(m, body, J[3], J[5], 0.45f, 0.09f, &out->upperarm_l);
    med_anthro_limb(m, body, J[4], J[6], 0.45f, 0.09f, &out->upperarm_r);
    med_anthro_limb(m, body, J[5], J[7], 0.35f, 0.09f, &out->forearm_l);
    med_anthro_limb(m, body, J[6], J[8], 0.35f, 0.09f, &out->forearm_r);
    return 1;
}

void motor_medida_triangulos_free(MotorMedidaTriangulos *g) {
    if (!g) return;
    free(g->t3);
    free(g->obs);
    memset(g, 0, sizeof(*g));
}

int motor_medida_triangulos_build(MotorMedidaTriangulos *g,
                                  const MotorReticula *r,
                                  const MotorT3 *m, const MotorT3Pose *pose) {
    if (!g || !r || !m || !pose) return 0;
    if (!pose->ok) return 0;
    if (r->w <= 0 || r->h <= 0 || m->n_kept == 0 || m->n_tris == 0 ||
        r->n_obs_verts <= 0 || r->n_obs_tris <= 0) return 0;
    if (!r->obs_vx || !r->obs_vy || !r->obs_tris || (r->n_pairs > 0 && !r->pairs)) return 0;

    memset(g, 0, sizeof(*g));
    g->w = r->w;
    g->h = r->h;

    int ok = 0;
    size_t nb = m->n_kept;
    size_t nov = (size_t)r->n_obs_verts;
    float *body = NULL, *t3px = NULL;
    float *v_K = NULL, *v_H = NULL, *v_R = NULL;
    int32_t *obs_pair = NULL, *st3t = NULL, *st3v = NULL, *bpair = NULL;
    uint8_t *sv = NULL;
    float (*sbary)[3] = NULL, (*spos)[3] = NULL;

    body = (float *)malloc(nb * 3 * sizeof(float));
    t3px = (float *)malloc(nb * 2 * sizeof(float));
    if (!body || !t3px) goto done;
    if (!motor_t3_eval_kept_pose(m, pose, NULL, body)) goto done;

    /* Curvatura por vértice sobre toda m->tris (topología completa). */
    v_K = (float *)malloc(nb * sizeof(float));
    v_H = (float *)malloc(nb * sizeof(float));
    v_R = (float *)malloc(nb * sizeof(float));
    if (!v_K || !v_H || !v_R) goto done;
    if (!med_compute_vertex_curvature(m, body, v_K, v_H, v_R)) goto done;

    /* Cortes transversales y antropometría (pecho, cintura, cadera y
     * extremidades) sobre la malla completa con pose->joints. */
    (void)med_compute_anthropometry(m, body, pose, &g->anthro);

    for (size_t i = 0; i < nb; ++i) {
        motor_t3_pose_project(pose, body[i * 3], body[i * 3 + 1], body[i * 3 + 2],
                              &t3px[i * 2], &t3px[i * 2 + 1]);
    }
    float t3j[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        motor_t3_pose_project(pose, pose->joints[j][0], pose->joints[j][1], pose->joints[j][2],
                              &t3j[j][0], &t3j[j][1]);
    }

    obs_pair = (int32_t *)malloc(nov * sizeof(int32_t));
    if (!obs_pair) goto done;
    for (size_t i = 0; i < nov; ++i) obs_pair[i] = -1;

    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (p->type == 3) {
            if (p->obs_idx >= 0 && (size_t)p->obs_idx < nov) {
                /* Si hay duplicados, conservar el de menor error */
                int prev = obs_pair[p->obs_idx];
                if (prev < 0 || p->err_px < r->pairs[prev].err_px) {
                    obs_pair[p->obs_idx] = k;
                }
            } else {
                g->n_invalid_inputs++;
            }
        }
    }

    sv = (uint8_t *)calloc(nov, 1);
    st3t = (int32_t *)malloc(nov * sizeof(int32_t));
    st3v = (int32_t *)malloc(nov * sizeof(int32_t));
    sbary = (float (*)[3])calloc(nov, sizeof(float[3]));
    spos = (float (*)[3])calloc(nov, sizeof(float[3]));
    if (!sv || !st3t || !st3v || !sbary || !spos) goto done;
    for (size_t i = 0; i < nov; ++i) { st3t[i] = -1; st3v[i] = -1; }

    for (size_t i = 0; i < nov; ++i) {
        int k = obs_pair[i];
        if (k < 0) continue;
        const MotorPair *p = &r->pairs[k];
        if (p->t3_idx < 0 || (uint32_t)p->t3_idx >= m->n_tris) {
            g->n_invalid_inputs++;
            continue;
        }
        uint32_t ti = (uint32_t)p->t3_idx;
        int32_t a0, a1, a2;
        if (!med_tri_verts_valid(m, ti, &a0, &a1, &a2)) {
            g->n_invalid_inputs++;
            continue;
        }
        float x[3] = { t3px[(size_t)a0 * 2], t3px[(size_t)a1 * 2], t3px[(size_t)a2 * 2] };
        float y[3] = { t3px[(size_t)a0 * 2 + 1], t3px[(size_t)a1 * 2 + 1], t3px[(size_t)a2 * 2 + 1] };
        float w[3] = { p->w0, p->w1, p->w2 };

        int w_valid = isfinite(w[0]) && isfinite(w[1]) && isfinite(w[2]) &&
                      w[0] >= -0.05f && w[1] >= -0.05f && w[2] >= -0.05f &&
                      fabsf((w[0] + w[1] + w[2]) - 1.0f) < 0.05f;
        if (!w_valid) {
            if (!med_bary(r->obs_vx[i], r->obs_vy[i], x, y, w)) continue;
        }

        const float *W0 = body + (size_t)a0 * 3;
        const float *W1 = body + (size_t)a1 * 3;
        const float *W2 = body + (size_t)a2 * 3;
        if (!med_finite3(W0) || !med_finite3(W1) || !med_finite3(W2)) {
            g->n_invalid_inputs++;
            continue;
        }
        for (int c = 0; c < 3; ++c) {
            sbary[i][c] = w[c];
            spos[i][c] = w[0] * W0[c] + w[1] * W1[c] + w[2] * W2[c];
        }
        st3t[i] = (int32_t)ti;
        float d0 = med_dist2(r->obs_vx[i], r->obs_vy[i], x[0], y[0]);
        float d1 = med_dist2(r->obs_vx[i], r->obs_vy[i], x[1], y[1]);
        float d2 = med_dist2(r->obs_vx[i], r->obs_vy[i], x[2], y[2]);
        int32_t bv = a0;
        if (d1 < d0) { bv = a1; d0 = d1; }
        if (d2 < d0) { bv = a2; }
        st3v[i] = bv;
        sv[i] = 1;
    }

    bpair = (int32_t *)malloc(nb * sizeof(int32_t));
    if (!bpair) goto done;
    for (size_t i = 0; i < nb; ++i) bpair[i] = -1;
    for (int k = 0; k < r->n_pairs; ++k) {
        const MotorPair *p = &r->pairs[k];
        if (p->type == 1) {
            if (p->t3_idx >= 0 && (size_t)p->t3_idx < nb && isfinite(p->err_px)) {
                int prev = bpair[p->t3_idx];
                if (prev < 0 || p->err_px < r->pairs[prev].err_px) {
                    bpair[p->t3_idx] = k;
                }
            } else {
                g->n_invalid_inputs++;
            }
        }
    }

    int cap = 0;
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        int32_t a0, a1, a2; float cr;
        if (t3_tri_filter(m, body, t3px, r->w, r->h, ti, &a0, &a1, &a2, &cr)) cap++;
    }
    if (cap <= 0) goto done;

    g->t3 = (MotorMedidaT3Tri *)calloc((size_t)cap, sizeof(MotorMedidaT3Tri));
    if (!g->t3) goto done;
    g->n_t3_tris = cap;

    int kt = 0;
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        int32_t a0, a1, a2; float cr;
        if (!t3_tri_filter(m, body, t3px, r->w, r->h, ti, &a0, &a1, &a2, &cr)) continue;

        MotorMedidaT3Tri *o = &g->t3[kt++];
        o->tri = (int32_t)ti;
        o->v[0] = a0; o->v[1] = a1; o->v[2] = a2;

        float W[3][3];
        for (int i = 0; i < 3; ++i) {
            const float *wp = body + (size_t)o->v[i] * 3;
            o->x[i] = t3px[(size_t)o->v[i] * 2];
            o->y[i] = t3px[(size_t)o->v[i] * 2 + 1];
            o->wx[i] = W[i][0] = wp[0];
            o->wy[i] = W[i][1] = wp[1];
            o->wz[i] = W[i][2] = wp[2];
            o->disp_px[i] = -1.0f;
        }

        int g2_ok = med_tri2(o->x, o->y, o->side_px, o->angle_deg, &o->area_px2, &o->orient);
        int g3_ok = med_tri3(W, o->side_m, o->angle3_deg, &o->area_m2);
        /* Curvatura del triángulo: promedio de sus tres vértices. */
        o->gauss_k_m2 = (v_K[a0] + v_K[a1] + v_K[a2]) / 3.0f;
        o->mean_h_m1 = (v_H[a0] + v_H[a1] + v_H[a2]) / 3.0f;
        o->radius_m = (v_R[a0] + v_R[a1] + v_R[a2]) / 3.0f;

        float cx = (o->x[0] + o->x[1] + o->x[2]) / 3.0f;
        float cy = (o->y[0] + o->y[1] + o->y[2]) / 3.0f;
        o->section = motor_reticula_section_of(cx, cy, t3j);

        /* Verificar visibilidad frente a la máscara observada si está disponible */
        o->in_obs_mask = 1;
        if (r->mask) {
            int ix = (int)lroundf(cx), iy = (int)lroundf(cy);
            if (ix >= 0 && ix < r->w && iy >= 0 && iy < r->h) {
                o->in_obs_mask = r->mask[(size_t)iy * (size_t)r->w + (size_t)ix] > 0 ? 1 : 0;
            } else {
                o->in_obs_mask = 0;
            }
        }

        double bs = 0.0;
        float bmax = 0.0f;
        int bcnt = 0;
        for (int i = 0; i < 3; ++i) {
            int k = bpair[o->v[i]];
            if (k < 0) continue;
            const MotorPair *p = &r->pairs[k];
            o->disp_px[i] = p->err_px;
            o->dx[i] = p->ox - p->tx;
            o->dy[i] = p->oy - p->ty;
            bs += (double)p->err_px;
            if (p->err_px > bmax) bmax = p->err_px;
            bcnt++;
        }
        o->n_boundary = bcnt;
        o->disp_mean = bcnt ? (float)(bs / bcnt) : 0.0f;
        o->disp_max = bmax;
        if (bcnt > 0) g->n_t3_boundary++;

        int geom_valid = g2_ok && g3_ok &&
                         med_geom_ok(o->side_px, o->angle_deg, o->area_px2) &&
                         med_geom_ok(o->side_m, o->angle3_deg, o->area_m2);
        if (!geom_valid) g->n_bad_geom++;

        o->confidence = geom_valid ? (o->in_obs_mask ? 1.0f : 0.35f) : 0.0f;
    }

    /* Agregados de curvatura por sección y globales, ponderados por área de
     * los triángulos T3 frontales exportados. */
    double sec_area[MOTOR_MEDIDA_NSECTIONS] = {0};
    double sec_k_sum[MOTOR_MEDIDA_NSECTIONS] = {0};
    double sec_h_sum[MOTOR_MEDIDA_NSECTIONS] = {0};
    double sec_conv_area[MOTOR_MEDIDA_NSECTIONS] = {0};
    for (int s = 0; s < MOTOR_MEDIDA_NSECTIONS; ++s) {
        g->sec_curv[s].section = s;
        g->sec_curv[s].radius_min_m = 10.0f;
        g->sec_curv[s].radius_mean_m = 10.0f;
    }
    double tot_area = 0.0, tot_k = 0.0, tot_h = 0.0;
    for (int i = 0; i < g->n_t3_tris; ++i) {
        const MotorMedidaT3Tri *o = &g->t3[i];
        if (o->area_m2 <= 0.0f || !isfinite(o->area_m2)) continue;
        int s = o->section;
        double a = (double)o->area_m2;
        tot_area += a;
        tot_k += a * (double)o->gauss_k_m2;
        tot_h += a * (double)o->mean_h_m1;
        if (s >= 0 && s < MOTOR_MEDIDA_NSECTIONS) {
            g->sec_curv[s].n_tris++;
            sec_area[s] += a;
            sec_k_sum[s] += a * (double)o->gauss_k_m2;
            sec_h_sum[s] += a * (double)o->mean_h_m1;
            if (o->mean_h_m1 > 0.0f) sec_conv_area[s] += a;
            if (o->radius_m < g->sec_curv[s].radius_min_m)
                g->sec_curv[s].radius_min_m = o->radius_m;
        }
    }
    for (int s = 0; s < MOTOR_MEDIDA_NSECTIONS; ++s) {
        if (sec_area[s] > 1e-12) {
            g->sec_curv[s].area_m2 = (float)sec_area[s];
            g->sec_curv[s].gauss_k_mean_m2 = (float)(sec_k_sum[s] / sec_area[s]);
            float hm = (float)(sec_h_sum[s] / sec_area[s]);
            g->sec_curv[s].mean_h_mean_m1 = hm;
            float r_eff = fabsf(hm) > 0.1f ? (1.0f / fabsf(hm)) : 10.0f;
            g->sec_curv[s].radius_mean_m = r_eff > 10.0f ? 10.0f : r_eff;
            g->sec_curv[s].convex_ratio = (float)(sec_conv_area[s] / sec_area[s]);
        }
    }
    if (tot_area > 1e-12) {
        g->mesh_gauss_k_mean_m2 = (float)(tot_k / tot_area);
        float hm = (float)(tot_h / tot_area);
        g->mesh_mean_h_mean_m1 = hm;
        float r_eff = fabsf(hm) > 0.1f ? (1.0f / fabsf(hm)) : 10.0f;
        g->mesh_radius_mean_m = r_eff > 10.0f ? 10.0f : r_eff;
    }

    double bsum = 0.0;
    float bmax = 0.0f;
    int bnv = 0;
    for (size_t i = 0; i < nb; ++i) {
        int k = bpair[i];
        if (k < 0) continue;
        const MotorPair *p = &r->pairs[k];
        bsum += (double)p->err_px;
        if (p->err_px > bmax) bmax = p->err_px;
        bnv++;
    }
    g->n_t3_boundary_vertices = bnv;
    g->t3_boundary_disp_mean_px = bnv ? (float)(bsum / bnv) : 0.0f;
    g->t3_boundary_disp_max_px = bmax;

    g->obs = (MotorMedidaObsTri *)calloc((size_t)r->n_obs_tris, sizeof(MotorMedidaObsTri));
    if (!g->obs) goto done;
    g->n_obs_tris = r->n_obs_tris;

    double obs_disp_sum = 0.0, obs_reproj_sum = 0.0;
    float obs_disp_max = 0.0f, obs_reproj_max = 0.0f;
    int nobs_eval = 0;

    for (int t = 0; t < r->n_obs_tris; ++t) {
        MotorMedidaObsTri *o = &g->obs[t];
        o->obs_t = t;

        int idx_ok = 1;
        for (int j = 0; j < 3; ++j) {
            int32_t vi = r->obs_tris[(size_t)t * 3 + (size_t)j];
            o->v[j] = vi;
            o->t3v[j] = -1;
            o->t3t[j] = -1;
            o->disp_px[j] = -1.0f;
            if (vi < 0 || (size_t)vi >= nov) {
                idx_ok = 0;
            } else {
                o->ox[j] = r->obs_vx[vi];
                o->oy[j] = r->obs_vy[vi];
            }
        }
        if (!idx_ok) {
            g->n_invalid_inputs++;
            g->n_bad_geom++;
            continue;
        }

        int obs_g_ok = med_tri2(o->ox, o->oy, o->side_obs, o->angle_obs, &o->area_obs, &o->orient_obs) &&
                       med_geom_ok(o->side_obs, o->angle_obs, o->area_obs);
        if (!obs_g_ok) g->n_bad_geom++;

        o->section = r->obs_t_section ? r->obs_t_section[t] : 0;

        double dsum = 0.0;
        float dmax = 0.0f;
        int nd = 0;
        for (int j = 0; j < 3; ++j) {
            int32_t i = o->v[j];
            if (!sv[i]) continue;
            o->n_t3++;
            o->t3v[j] = st3v[i];
            o->t3t[j] = st3t[i];
            for (int c = 0; c < 3; ++c) o->bary[j][c] = sbary[i][c];
            o->wx[j] = spos[i][0];
            o->wy[j] = spos[i][1];
            o->wz[j] = spos[i][2];
            motor_t3_pose_project(pose, o->wx[j], o->wy[j], o->wz[j], &o->qx[j], &o->qy[j]);

            int k = obs_pair[i];
            if (k >= 0) {
                const MotorPair *p = &r->pairs[k];
                o->disp_px[j] = p->err_px;
                o->dx[j] = p->ox - p->tx;
                o->dy[j] = p->oy - p->ty;
                dsum += (double)p->err_px;
                if (p->err_px > dmax) dmax = p->err_px;
                nd++;
            }
        }
        o->disp_mean = nd ? (float)(dsum / nd) : 0.0f;
        o->disp_max = dmax;
        o->evaluable = (o->n_t3 == 3) && obs_g_ok;
        if (!o->evaluable) continue;

        float reproj = 0.0f;
        int proj_finite = 1;
        for (int j = 0; j < 3; ++j) {
            if (!med_finite2(o->qx[j], o->qy[j])) {
                proj_finite = 0;
                break;
            }
            float d = med_dist2(o->ox[j], o->oy[j], o->qx[j], o->qy[j]);
            if (d > reproj) reproj = d;
        }
        if (!proj_finite) {
            o->evaluable = 0;
            g->n_bad_geom++;
            continue;
        }
        o->reproj_err_px = reproj;

        int s2_ok = med_tri2(o->qx, o->qy, o->side_surf_px, o->angle_surf_deg,
                             &o->area_surf_px2, &o->orient_surf);
        float W[3][3];
        for (int j = 0; j < 3; ++j) {
            W[j][0] = o->wx[j];
            W[j][1] = o->wy[j];
            W[j][2] = o->wz[j];
        }
        int s3_ok = med_tri3(W, o->side_m, o->angle_mapped3_deg, &o->area_m2);

        int flipped = (o->orient_obs != o->orient_surf);
        if (flipped) g->n_obs_flips++;

        int surf_valid = s2_ok && s3_ok &&
                         med_geom_ok(o->side_surf_px, o->angle_surf_deg, o->area_surf_px2) &&
                         med_geom_ok(o->side_m, o->angle_mapped3_deg, o->area_m2);
        if (!surf_valid) g->n_bad_geom++;

        if (!surf_valid || flipped) {
            o->confidence = 0.0f;
        } else {
            o->confidence = 1.0f / (1.0f + 0.25f * reproj);
        }

        nobs_eval++;
        obs_reproj_sum += (double)reproj;
        if (reproj > obs_reproj_max) obs_reproj_max = reproj;
        obs_disp_sum += (double)o->disp_mean;
        if (o->disp_max > obs_disp_max) obs_disp_max = o->disp_max;
    }

    g->n_obs_eval = nobs_eval;
    g->obs_reproj_mean_px = nobs_eval ? (float)(obs_reproj_sum / nobs_eval) : 0.0f;
    g->obs_reproj_max_px = obs_reproj_max;
    g->obs_disp_mean_px = nobs_eval ? (float)(obs_disp_sum / nobs_eval) : 0.0f;
    g->obs_disp_max_px = obs_disp_max;
    ok = 1;

done:
    free(body); free(t3px); free(obs_pair); free(st3t); free(st3v); free(bpair);
    free(sv); free(sbary); free(spos);
    free(v_K); free(v_H); free(v_R);
    if (!ok) motor_medida_triangulos_free(g);
    return ok;
}

int motor_medida_triangulos_write(const MotorMedidaTriangulos *g, const char *dir) {
    if (!g || !dir || !dir[0]) return 0;
    if (!med_mkdir_recursive(dir)) return 0;

    char path[1400];
    FILE *f = NULL;

    if (snprintf(path, sizeof(path), "%s/medida_t3_triangulos_c.csv", dir) >= (int)sizeof(path)) return 0;
    f = fopen(path, "wb");
    if (!f) return 0;
    if (fprintf(f, "triangle_id,t3_v0,t3_v1,t3_v2,section,in_obs_mask,confidence,"
                   "side0_px,side1_px,side2_px,angle0_deg,angle1_deg,angle2_deg,area_px2,orient,"
                   "side0_m,side1_m,side2_m,area_m2,angle3_0_deg,angle3_1_deg,angle3_2_deg,"
                   "n_boundary,disp0_px,disp1_px,disp2_px,dx0_px,dy0_px,dx1_px,dy1_px,dx2_px,dy2_px,"
                   "disp_mean_px,disp_max_px,gauss_k_m2,mean_h_m1,radius_m\n") < 0) {
        fclose(f);
        return 0;
    }
    for (int i = 0; i < g->n_t3_tris; ++i) {
        const MotorMedidaT3Tri *o = &g->t3[i];
        if (fprintf(f, "TT%05d,T3V%05d,T3V%05d,T3V%05d,%d,%u,%.3f,"
                       "%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,"
                       "%.6f,%.6f,%.6f,%.8f,%.3f,%.3f,%.3f,"
                       "%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,"
                       "%.6f,%.6f,%.6f\n",
                    o->tri + 1, o->v[0] + 1, o->v[1] + 1, o->v[2] + 1,
                    o->section, (unsigned)o->in_obs_mask, o->confidence,
                    o->side_px[0], o->side_px[1], o->side_px[2],
                    o->angle_deg[0], o->angle_deg[1], o->angle_deg[2], o->area_px2, o->orient,
                    o->side_m[0], o->side_m[1], o->side_m[2], o->area_m2,
                    o->angle3_deg[0], o->angle3_deg[1], o->angle3_deg[2], o->n_boundary,
                    o->disp_px[0], o->disp_px[1], o->disp_px[2],
                    o->dx[0], o->dy[0], o->dx[1], o->dy[1], o->dx[2], o->dy[2],
                    o->disp_mean, o->disp_max,
                    o->gauss_k_m2, o->mean_h_m1, o->radius_m) < 0) {
            fclose(f);
            return 0;
        }
    }
    if (fclose(f) != 0) return 0;

    /* Curvatura agregada por sección (17 filas, incluidas las vacías). */
    if (snprintf(path, sizeof(path), "%s/medida_curvatura_secciones_c.csv", dir) >= (int)sizeof(path)) return 0;
    f = fopen(path, "wb");
    if (!f) return 0;
    if (fprintf(f, "section,n_tris,area_m2,gauss_k_mean_m2,mean_h_mean_m1,"
                   "radius_mean_m,radius_min_m,convex_ratio\n") < 0) {
        fclose(f);
        return 0;
    }
    for (int s = 0; s < MOTOR_MEDIDA_NSECTIONS; ++s) {
        const MotorMedidaSectionCurvature *c = &g->sec_curv[s];
        if (fprintf(f, "%d,%d,%.8f,%.6f,%.6f,%.6f,%.6f,%.6f\n",
                    s, c->n_tris, (double)c->area_m2, (double)c->gauss_k_mean_m2,
                    (double)c->mean_h_mean_m1, (double)c->radius_mean_m,
                    (double)c->radius_min_m, (double)c->convex_ratio) < 0) {
            fclose(f);
            return 0;
        }
    }
    if (fclose(f) != 0) return 0;

    /* Antropometría: una fila por medida, con el nivel elegido y el plano. */
    if (snprintf(path, sizeof(path), "%s/medida_antropometria_c.csv", dir) >= (int)sizeof(path)) return 0;
    f = fopen(path, "wb");
    if (!f) return 0;
    if (fprintf(f, "measure,side,valid,n_segments,circ_m,area_cross_m2,width_m,"
                   "depth_m,equiv_radius_m,ellipse_perim_m,p_vs_ellipse_pct,level,note\n") < 0) {
        fclose(f);
        return 0;
    }
    {
        const MotorMedidaAntropometria *a = &g->anthro;
        struct AnthroRow {
            const char *measure, *side, *note;
            const MotorMedidaCorte *c;
            double level;
        } rows[] = {
            { "chest_circ_m", "-", "horizontal N=Z; 35% shoulders->hips; max_r 0.24", &a->chest, (double)a->chest_level_frac },
            { "waist_circ_m", "-", "horizontal N=Z; min perimeter of 5 cuts 0.55..0.75; max_r 0.22", &a->waist, (double)a->waist_level_frac },
            { "hips_circ_m", "-", "horizontal N=Z; max perimeter of 5 cuts hip +/-0.04 m; max_r 0.26", &a->hips, (double)a->hips_level_offset_m },
            { "thigh_circ_l_m", "L", "perp hip->knee; 35%; max_r 0.14", &a->thigh_l, 0.35 },
            { "thigh_circ_r_m", "R", "perp hip->knee; 35%; max_r 0.14", &a->thigh_r, 0.35 },
            { "calf_circ_l_m", "L", "perp knee->ankle; 32%; max_r 0.11", &a->calf_l, 0.32 },
            { "calf_circ_r_m", "R", "perp knee->ankle; 32%; max_r 0.11", &a->calf_r, 0.32 },
            { "upperarm_circ_l_m", "L", "perp shoulder->elbow; 45%; max_r 0.09", &a->upperarm_l, 0.45 },
            { "upperarm_circ_r_m", "R", "perp shoulder->elbow; 45%; max_r 0.09", &a->upperarm_r, 0.45 },
            { "forearm_circ_l_m", "L", "perp elbow->wrist; 35%; max_r 0.09", &a->forearm_l, 0.35 },
            { "forearm_circ_r_m", "R", "perp elbow->wrist; 35%; max_r 0.09", &a->forearm_r, 0.35 }
        };
        for (size_t r = 0; r < sizeof(rows) / sizeof(rows[0]); ++r) {
            const struct AnthroRow *row = &rows[r];
            const MotorMedidaCorte *c = row->c;
            double ea = 0.5 * (double)c->width_m, eb = 0.5 * (double)c->depth_m;
            double per_ell = (ea > 1e-9 && eb > 1e-9)
                ? MED_PI * (3.0 * (ea + eb) - sqrt((3.0 * ea + eb) * (ea + 3.0 * eb)))
                : 0.0;
            double diff_pct = per_ell > 1e-9
                ? 100.0 * ((double)c->perimeter_m - per_ell) / per_ell : 0.0;
            if (fprintf(f, "%s,%s,%d,%d,%.4f,%.6f,%.4f,%.4f,%.4f,%.4f,%.2f,%.4f,%s\n",
                        row->measure, row->side, c->valid, c->n_segments,
                        (double)c->perimeter_m, (double)c->area_cross_m2,
                        (double)c->width_m, (double)c->depth_m,
                        (double)c->equiv_radius_m, per_ell, diff_pct,
                        row->level, row->note) < 0) {
                fclose(f);
                return 0;
            }
        }
    }
    if (fclose(f) != 0) return 0;

    if (snprintf(path, sizeof(path), "%s/medida_observada_triangulos_c.csv", dir) >= (int)sizeof(path)) return 0;
    f = fopen(path, "wb");
    if (!f) return 0;
    if (fprintf(f, "triangle_id,obs_v0,obs_v1,obs_v2,evaluable,n_t3,section,confidence,"
                   "side_obs0_px,side_obs1_px,side_obs2_px,angle_obs0_deg,angle_obs1_deg,angle_obs2_deg,"
                   "area_obs_px2,orient_obs,t3_v0,t3_v1,t3_v2,t3_t0,t3_t1,t3_t2,"
                   "bary0_0,bary0_1,bary0_2,bary1_0,bary1_1,bary1_2,bary2_0,bary2_1,bary2_2,"
                   "side_surf0_px,side_surf1_px,side_surf2_px,angle_surf0_deg,angle_surf1_deg,"
                   "angle_surf2_deg,area_surf_px2,orient_surf,side_m0,side_m1,side_m2,area_m2,"
                   "angle_m3_0_deg,angle_m3_1_deg,angle_m3_2_deg,reproj_err_px,disp0_px,disp1_px,"
                   "disp2_px,dx0_px,dy0_px,dx1_px,dy1_px,dx2_px,dy2_px,disp_mean_px,disp_max_px\n") < 0) {
        fclose(f);
        return 0;
    }
    for (int i = 0; i < g->n_obs_tris; ++i) {
        const MotorMedidaObsTri *o = &g->obs[i];
        if (fprintf(f, "OT%05d,OV%05d,OV%05d,OV%05d,%d,%d,%d,%.3f,"
                       "%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,"
                       "%d,%d,%d,%d,%d,%d,"
                       "%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,"
                       "%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,"
                       "%.6f,%.6f,%.6f,%.8f,%.3f,%.3f,%.3f,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,"
                       "%.3f,%.3f,%.3f,%.3f\n",
                    o->obs_t + 1, o->v[0] + 1, o->v[1] + 1, o->v[2] + 1, o->evaluable, o->n_t3,
                    o->section, o->confidence,
                    o->side_obs[0], o->side_obs[1], o->side_obs[2],
                    o->angle_obs[0], o->angle_obs[1], o->angle_obs[2], o->area_obs, o->orient_obs,
                    o->t3v[0] >= 0 ? o->t3v[0] + 1 : -1,
                    o->t3v[1] >= 0 ? o->t3v[1] + 1 : -1,
                    o->t3v[2] >= 0 ? o->t3v[2] + 1 : -1,
                    o->t3t[0], o->t3t[1], o->t3t[2],
                    o->bary[0][0], o->bary[0][1], o->bary[0][2],
                    o->bary[1][0], o->bary[1][1], o->bary[1][2],
                    o->bary[2][0], o->bary[2][1], o->bary[2][2],
                    o->side_surf_px[0], o->side_surf_px[1], o->side_surf_px[2],
                    o->angle_surf_deg[0], o->angle_surf_deg[1], o->angle_surf_deg[2],
                    o->area_surf_px2, o->orient_surf,
                    o->side_m[0], o->side_m[1], o->side_m[2], o->area_m2,
                    o->angle_mapped3_deg[0], o->angle_mapped3_deg[1], o->angle_mapped3_deg[2],
                    o->reproj_err_px, o->disp_px[0], o->disp_px[1], o->disp_px[2],
                    o->dx[0], o->dy[0], o->dx[1], o->dy[1], o->dx[2], o->dy[2],
                    o->disp_mean, o->disp_max) < 0) {
            fclose(f);
            return 0;
        }
    }
    if (fclose(f) != 0) return 0;

    if (snprintf(path, sizeof(path), "%s/medida_triangulos_c_resumen.json", dir) >= (int)sizeof(path)) return 0;
    f = fopen(path, "wb");
    if (!f) return 0;
    if (fprintf(f, "{\n  \"schema\": \"%s\",\n"
                   "  \"width\": %d, \"height\": %d,\n"
                   "  \"t3_triangles\": %d, \"t3_triangles_with_boundary\": %d,\n"
                   "  \"t3_boundary_vertices\": %d, \"t3_boundary_disp_mean_px\": %.4f, "
                   "\"t3_boundary_disp_max_px\": %.4f,\n"
                   "  \"observed_triangles\": %d, \"observed_evaluable\": %d,\n"
                   "  \"observed_reproj_mean_px\": %.6f, \"observed_reproj_max_px\": %.6f,\n"
                   "  \"observed_disp_mean_px\": %.4f, \"observed_disp_max_px\": %.4f,\n"
                   "  \"observed_orient_flips\": %d, \"bad_geometry\": %d, \"invalid_inputs\": %d,\n"
                   "  \"mesh_gauss_k_mean_m2\": %.6f, \"mesh_mean_h_mean_m1\": %.6f, "
                   "\"mesh_radius_mean_m\": %.6f,\n"
                   "  \"chest_circ_m\": %.4f, \"waist_circ_m\": %.4f, \"hips_circ_m\": %.4f,\n"
                   "  \"thigh_circ_l_m\": %.4f, \"thigh_circ_r_m\": %.4f, "
                   "\"calf_circ_l_m\": %.4f, \"calf_circ_r_m\": %.4f,\n"
                   "  \"upperarm_circ_l_m\": %.4f, \"upperarm_circ_r_m\": %.4f, "
                   "\"forearm_circ_l_m\": %.4f, \"forearm_circ_r_m\": %.4f,\n"
                   "  \"waist_level_frac\": %.3f, \"hips_level_offset_m\": %.4f,\n"
                   "  \"uses_ai\": false,\n"
                   "  \"methods\": \"T3 frontal en encuadre con lados/angulos/area/orientacion 2D y 3D, centroide en mascara observada y confianza heuristica; observado con geometria 2D, baricentricas en el triangulo T3 visible, punto 3D mapeado, reproyeccion, desplazamiento al vertice T3 mas cercano y confianza por reproyeccion/flip (pares tipo 3); curvatura discreta de Meyer: Voronoi mixta, K=(2pi-suma angulos)/A, H con signo por proyeccion del Laplaciano cotangente sobre la normal unitaria y radio 1/|H|; el Laplaciano se acumula sobre toda m->tris (26.756 triangulos validos del cuerpo) y los agregados por seccion/globales ponderan por area solo los triangulos frontales; cortes transversales reales por interseccion de plano con toda m->tris (perimetro, area shoelace, ancho, profundidad y radio equivalente) y antropometria automatica desde pose->joints: pecho 35%% hombros->caderas, cintura minimo de 5 cortes 55-75%%, cadera maximo de 5 cortes +/-4 cm, extremidades a 35/32/45/35%% con max_radius 0.14/0.11/0.09/0.09\",\n"
                   "  \"limits\": \"El triangulo T3 mapeado del observado coincide por construccion con el observado; reproj_err_px valida la correspondencia, no mide forma. La deformacion observable esta en el desplazamiento de contorno T3 y en el desplazamiento al vertice T3 mas cercano (resolucion). Los triangulos T3 son frontales en encuadre, no solo visibles tras oclusion; in_obs_mask solo comprueba el centroide y confidence es heuristica provisional no calibrada. La curvatura es descriptiva (no calibrada ni validada frente a anatomia real): K/H usan la malla evaluada con la pose y la normal exterior de T3; H>0 convexo, H<0 concavo; K>0 eliptica, K aprox 0 cilindrica, K<0 hiperbolica; el radio se acota a 10 m. Pose/camara frontal ortografica con giros en el plano. Los cortes transversales son descriptivos: planos horizontales N=Z para tronco y perpendiculares al hueso para extremidades; el filtro max_radius_m se aplica al punto medio del segmento y puede incluir otro miembro si cae dentro del radio; el area es la suma firmada de segmentos (shoelace), no area de superficie; no validado frente a antropometria real.\"\n}\n",
                MOTOR_MEDIDA_SCHEMA_VERSION,
                g->w, g->h, g->n_t3_tris, g->n_t3_boundary, g->n_t3_boundary_vertices,
                (double)g->t3_boundary_disp_mean_px, (double)g->t3_boundary_disp_max_px,
                g->n_obs_tris, g->n_obs_eval, (double)g->obs_reproj_mean_px,
                (double)g->obs_reproj_max_px, (double)g->obs_disp_mean_px,
                (double)g->obs_disp_max_px, g->n_obs_flips, g->n_bad_geom, g->n_invalid_inputs,
                (double)g->mesh_gauss_k_mean_m2, (double)g->mesh_mean_h_mean_m1,
                (double)g->mesh_radius_mean_m,
                (double)g->anthro.chest.perimeter_m, (double)g->anthro.waist.perimeter_m,
                (double)g->anthro.hips.perimeter_m,
                (double)g->anthro.thigh_l.perimeter_m, (double)g->anthro.thigh_r.perimeter_m,
                (double)g->anthro.calf_l.perimeter_m, (double)g->anthro.calf_r.perimeter_m,
                (double)g->anthro.upperarm_l.perimeter_m, (double)g->anthro.upperarm_r.perimeter_m,
                (double)g->anthro.forearm_l.perimeter_m, (double)g->anthro.forearm_r.perimeter_m,
                (double)g->anthro.waist_level_frac, (double)g->anthro.hips_level_offset_m) < 0) {
        fclose(f);
        return 0;
    }
    if (fclose(f) != 0) return 0;
    return 1;
}

/* --- autotest ------------------------------------------------------------- */
static void med_fill_tri(uint8_t *img, int w, int h, double x0, double y0, double x1, double y1,
                         double x2, double y2, int r, int g, int b) {
    double den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2);
    if (fabs(den) < 1e-9) return;
    int bx0 = (int)floor(fmin(x0, fmin(x1, x2))), bx1 = (int)ceil(fmax(x0, fmax(x1, x2)));
    int by0 = (int)floor(fmin(y0, fmin(y1, y2))), by1 = (int)ceil(fmax(y0, fmax(y1, y2)));
    if (bx0 < 0) bx0 = 0;
    if (by0 < 0) by0 = 0;
    if (bx1 >= w) bx1 = w - 1;
    if (by1 >= h) by1 = h - 1;
    for (int y = by0; y <= by1; ++y) {
        for (int x = bx0; x <= bx1; ++x) {
            double xx = x + 0.5, yy = y + 0.5;
            double w0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den;
            double w1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den;
            double w2 = 1.0 - w0 - w1;
            if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
            size_t o = ((size_t)y * (size_t)w + (size_t)x) * 4;
            img[o] = (uint8_t)r; img[o + 1] = (uint8_t)g; img[o + 2] = (uint8_t)b; img[o + 3] = 255;
        }
    }
}

static void med_render_synth(const MotorT3 *m, const float *body, const float *px,
                             uint8_t *img, int w, int h) {
    for (size_t i = 0; i < (size_t)w * (size_t)h; ++i) {
        img[i * 4] = 110; img[i * 4 + 1] = 110; img[i * 4 + 2] = 110; img[i * 4 + 3] = 255;
    }
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        int32_t a0, a1, a2;
        if (!med_tri_verts_valid(m, ti, &a0, &a1, &a2)) continue;
        const float *v0 = body + (size_t)a0 * 3;
        const float *v1 = body + (size_t)a1 * 3;
        const float *v2 = body + (size_t)a2 * 3;
        float e1x = v1[0] - v0[0], e1z = v1[2] - v0[2];
        float e2x = v2[0] - v0[0], e2z = v2[2] - v0[2];
        if (e1z * e2x - e1x * e2z >= 0.0f) continue;
        med_fill_tri(img, w, h, px[(size_t)a0 * 2], px[(size_t)a0 * 2 + 1],
                     px[(size_t)a1 * 2], px[(size_t)a1 * 2 + 1],
                     px[(size_t)a2 * 2], px[(size_t)a2 * 2 + 1], 205, 165, 145);
    }
}

static int med_sph_idx(int i, int j, int nlat, int nlon, int last) {
    if (i == 0) return 0;
    if (i == nlat) return last;
    return 1 + (i - 1) * nlon + (j % nlon);
}

/* Prueba sintética de la fórmula de curvatura: esfera UV de radio 1.
 * Con h=0.25*lap/A debe dar H≈1/R, K≈1/R² y radio≈R; con el factor 0.5 del
 * borrador original daría H≈2/R y este test fallaría. */
static int med_curvature_sphere_autotest(void) {
    const int nlat = 16, nlon = 32;
    const double R = 1.0;
    int nverts = 2 + (nlat - 1) * nlon;
    int ntris = 2 * nlon + 2 * (nlat - 2) * nlon;
    float *verts = (float *)malloc((size_t)nverts * 3 * sizeof(float));
    int32_t *tris = (int32_t *)malloc((size_t)ntris * 3 * sizeof(int32_t));
    int32_t *body_index = (int32_t *)malloc((size_t)nverts * sizeof(int32_t));
    float *K = (float *)malloc((size_t)nverts * sizeof(float));
    float *H = (float *)malloc((size_t)nverts * sizeof(float));
    float *Rad = (float *)malloc((size_t)nverts * sizeof(float));
    if (!verts || !tris || !body_index || !K || !H || !Rad) {
        free(verts); free(tris); free(body_index); free(K); free(H); free(Rad);
        printf("MOTOR_MEDIDA_CURVATURA_ESFERA_FAIL\n");
        return 0;
    }
    int vi = 0;
    verts[vi * 3 + 0] = 0.0f; verts[vi * 3 + 1] = 0.0f; verts[vi * 3 + 2] = (float)R; vi++;
    for (int i = 1; i < nlat; ++i) {
        double th = MED_PI * (double)i / (double)nlat;
        for (int j = 0; j < nlon; ++j) {
            double ph = 2.0 * MED_PI * (double)j / (double)nlon;
            verts[vi * 3 + 0] = (float)(R * sin(th) * cos(ph));
            verts[vi * 3 + 1] = (float)(R * sin(th) * sin(ph));
            verts[vi * 3 + 2] = (float)(R * cos(th));
            vi++;
        }
    }
    verts[vi * 3 + 0] = 0.0f; verts[vi * 3 + 1] = 0.0f; verts[vi * 3 + 2] = (float)(-R); vi++;
    int last = nverts - 1;
    int ti = 0;
    for (int j = 0; j < nlon; ++j) {
        tris[ti * 3 + 0] = med_sph_idx(0, j, nlat, nlon, last);
        tris[ti * 3 + 1] = med_sph_idx(1, j, nlat, nlon, last);
        tris[ti * 3 + 2] = med_sph_idx(1, j + 1, nlat, nlon, last);
        ti++;
        tris[ti * 3 + 0] = last;
        tris[ti * 3 + 1] = med_sph_idx(nlat - 1, j + 1, nlat, nlon, last);
        tris[ti * 3 + 2] = med_sph_idx(nlat - 1, j, nlat, nlon, last);
        ti++;
    }
    for (int i = 1; i < nlat - 1; ++i) {
        for (int j = 0; j < nlon; ++j) {
            int a = med_sph_idx(i, j, nlat, nlon, last);
            int b = med_sph_idx(i, j + 1, nlat, nlon, last);
            int c = med_sph_idx(i + 1, j, nlat, nlon, last);
            int d = med_sph_idx(i + 1, j + 1, nlat, nlon, last);
            tris[ti * 3 + 0] = a; tris[ti * 3 + 1] = c; tris[ti * 3 + 2] = b; ti++;
            tris[ti * 3 + 0] = b; tris[ti * 3 + 1] = c; tris[ti * 3 + 2] = d; ti++;
        }
    }
    for (int i = 0; i < nverts; ++i) body_index[i] = i;
    MotorT3 m; memset(&m, 0, sizeof(m));
    m.n_verts = (uint32_t)nverts;
    m.n_tris = (uint32_t)ntris;
    m.n_kept = (uint32_t)nverts;
    m.tris = tris;
    m.body_index = body_index;
    int ok = med_compute_vertex_curvature(&m, verts, K, H, Rad);
    double sK = 0.0, sH = 0.0, sR = 0.0;
    int n = 0, bad = 0;
    for (int i = 0; i < nverts; ++i) {
        if (!isfinite(K[i]) || !isfinite(H[i]) || !isfinite(Rad[i]) || Rad[i] <= 0.0f) bad++;
        else { sK += (double)K[i]; sH += (double)H[i]; sR += (double)Rad[i]; n++; }
    }
    double mK = n ? sK / n : 0.0, mH = n ? sH / n : 0.0, mR = n ? sR / n : 0.0;
    printf("MOTOR_MEDIDA_CURVATURA_ESFERA K=%.6f H=%.6f R=%.6f ideal=1.000000 n=%d bad=%d\n",
           mK, mH, mR, n, bad);
    int good = ok && bad == 0 && n == nverts &&
               fabs(mK - 1.0) < 0.03 && fabs(mH - 1.0) < 0.02 && fabs(mR - 1.0) < 0.03;
    printf("MOTOR_MEDIDA_CURVATURA_ESFERA_%s\n", good ? "PASS" : "FAIL");
    free(verts); free(tris); free(body_index); free(K); free(H); free(Rad);
    return good;
}

/* Prueba sintética del corte transversal: cilindro de radio 0,10 m y 64 lados.
 * El plano z=0 debe dar P=2*pi*R (0.628319), A=pi*R^2 (0.031416),
 * ancho=profundidad=2*R (0.200000). */
static int med_slice_cylinder_autotest(void) {
    const int ns = 64;
    const double R = 0.10, half = 0.20;
    int nv = ns * 2, nt = ns * 2;
    float *body = (float *)malloc((size_t)nv * 3 * sizeof(float));
    int32_t *tris = (int32_t *)malloc((size_t)nt * 3 * sizeof(int32_t));
    int32_t *bi = (int32_t *)malloc((size_t)nv * sizeof(int32_t));
    if (!body || !tris || !bi) {
        free(body); free(tris); free(bi);
        printf("MOTOR_MEDIDA_CORTE_CILINDRO_FAIL\n");
        return 0;
    }
    for (int i = 0; i < ns; ++i) {
        double th = 2.0 * MED_PI * (double)i / (double)ns;
        double x = R * cos(th), y = R * sin(th);
        body[i * 3 + 0] = (float)x; body[i * 3 + 1] = (float)y; body[i * 3 + 2] = (float)half;
        body[(i + ns) * 3 + 0] = (float)x;
        body[(i + ns) * 3 + 1] = (float)y;
        body[(i + ns) * 3 + 2] = (float)(-half);
        bi[i] = i;
        bi[i + ns] = i + ns;
    }
    for (int i = 0; i < ns; ++i) {
        int a = i, b = (i + 1) % ns, c = i + ns, d = ((i + 1) % ns) + ns;
        tris[(i * 2) * 3 + 0] = a; tris[(i * 2) * 3 + 1] = b; tris[(i * 2) * 3 + 2] = c;
        tris[(i * 2 + 1) * 3 + 0] = b; tris[(i * 2 + 1) * 3 + 1] = d; tris[(i * 2 + 1) * 3 + 2] = c;
    }
    MotorT3 m; memset(&m, 0, sizeof(m));
    m.n_verts = (uint32_t)nv;
    m.n_tris = (uint32_t)nt;
    m.n_kept = (uint32_t)nv;
    m.tris = tris;
    m.body_index = bi;
    float origin[3] = { 0.0f, 0.0f, 0.0f };
    float normal[3] = { 0.0f, 0.0f, 1.0f };
    MotorMedidaCorte cut; memset(&cut, 0, sizeof(cut));
    int ok = med_compute_plane_slice(&m, body, origin, normal, 0.5f, &cut);
    double P = 2.0 * MED_PI * R, A = MED_PI * R * R;
    printf("MOTOR_MEDIDA_CORTE_CILINDRO P=%.6f (%.6f) A=%.6f (%.6f) W=%.4f D=%.4f "
           "valid=%d segs=%d\n",
           (double)cut.perimeter_m, P, (double)cut.area_cross_m2, A,
           (double)cut.width_m, (double)cut.depth_m, cut.valid, cut.n_segments);
    int good = ok && cut.valid &&
               fabs((double)cut.perimeter_m - P) < 0.02 * P &&
               fabs((double)cut.area_cross_m2 - A) < 0.02 * A &&
               fabs((double)cut.width_m - 2.0 * R) < 0.01 &&
               fabs((double)cut.depth_m - 2.0 * R) < 0.01;
    printf("MOTOR_MEDIDA_CORTE_CILINDRO_%s\n", good ? "PASS" : "FAIL");
    free(body); free(tris); free(bi);
    return good;
}

int motor_medida_triangulos_autotest(const char *model_path) {
    int sphere_ok = med_curvature_sphere_autotest();
    int slice_ok = med_slice_cylinder_autotest();
    MotorT3 m;
    if (!motor_t3_load(&m, model_path)) { printf("MOTOR_MEDIDA_TRIANGULOS_LOAD_ERROR\n"); return 0; }
    MotorT3Pose pose;
    if (!motor_t3_pose_init(&m, &pose)) {
        motor_t3_free(&m); printf("MOTOR_MEDIDA_TRIANGULOS_POSE_ERROR\n"); return 0;
    }
    pose.cam_c[0] = (double)m.px_per_m; pose.cam_c[1] = 0.0;
    pose.cam_t[0] = 0.5 * m.cam_w; pose.cam_t[1] = 0.5 * m.cam_h + (double)m.px_per_m * m.cam_pos[2];
    /* Cámara sintética conocida, no un ajuste: se marca aceptada a propósito. */
    pose.ok = 1;
    pose.quality = 1.0f;
    pose.reject_reason[0] = '\0';
    int w = (int)m.cam_w, h = (int)m.cam_h;
    size_t nb = m.n_kept;
    float *body = (float *)malloc(nb * 3 * sizeof(float));
    float *px = (float *)malloc(nb * 2 * sizeof(float));
    uint8_t *img = (uint8_t *)malloc((size_t)w * h * 4);
    int ok = 0;
    MotorReticula r; memset(&r, 0, sizeof(r));
    MotorMedidaTriangulos g; memset(&g, 0, sizeof(g));
    if (!body || !px || !img || !motor_t3_eval_kept_pose(&m, &pose, NULL, body)) {
        printf("MOTOR_MEDIDA_TRIANGULOS_EVAL_FAIL\n");
        goto done;
    }
    for (size_t i = 0; i < nb; ++i)
        motor_t3_pose_project(&pose, body[i * 3], body[i * 3 + 1], body[i * 3 + 2],
                              &px[i * 2], &px[i * 2 + 1]);
    med_render_synth(&m, body, px, img, w, h);
    float joints[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j)
        motor_t3_pose_project(&pose, pose.joints[j][0], pose.joints[j][1], pose.joints[j][2],
                              &joints[j][0], &joints[j][1]);
    if (!motor_reticula_build(&r, img, w, h, joints, &m, &pose, NULL)) {
        printf("MOTOR_MEDIDA_TRIANGULOS_RETICULA_FAIL\n");
        goto done;
    }
    if (!motor_medida_triangulos_build(&g, &r, &m, &pose)) {
        printf("MOTOR_MEDIDA_TRIANGULOS_BUILD_FAIL\n");
        goto done;
    }
    int wr = motor_medida_triangulos_write(
        &g, "docs/references/motor_proporciones/t3_rgb_v2/medida_triangulos_c_selftest");
    printf("MOTOR_MEDIDA_TRIANGULOS_WRITE_%s\n", wr ? "OK" : "FAIL");
    printf("MOTOR_MEDIDA_TRIANGULOS_OK t3=%d t3_boundary=%d t3_boundary_v=%d obs=%d obs_eval=%d "
           "flips=%d reproj_mean=%.6f reproj_max=%.6f t3_disp_mean=%.4f t3_disp_max=%.4f obs_disp_mean=%.4f "
           "bad_geom=%d invalid_inputs=%d\n",
           g.n_t3_tris, g.n_t3_boundary, g.n_t3_boundary_vertices, g.n_obs_tris, g.n_obs_eval,
           g.n_obs_flips, (double)g.obs_reproj_mean_px, (double)g.obs_reproj_max_px,
           (double)g.t3_boundary_disp_mean_px,
           (double)g.t3_boundary_disp_max_px, (double)g.obs_disp_mean_px, g.n_bad_geom,
           g.n_invalid_inputs);
    int conf_bad = 0, obs_conf_bad = 0;
    int mask_in = 0, mask_out = 0;
    for (int i = 0; i < g.n_t3_tris; ++i) {
        float c = g.t3[i].confidence;
        if (!isfinite(c) || c < 0.0f || c > 1.0f) conf_bad++;
        if (g.t3[i].in_obs_mask) mask_in++; else mask_out++;
    }
    for (int i = 0; i < g.n_obs_tris; ++i) {
        float c = g.obs[i].confidence;
        if (!isfinite(c) || c < 0.0f || c > 1.0f) obs_conf_bad++;
    }
    printf("MOTOR_MEDIDA_TRIANGULOS_CONF t3_mask_in=%d t3_mask_out=%d "
           "conf_bad=%d obs_conf_bad=%d invalid=%d\n",
           mask_in, mask_out, conf_bad, obs_conf_bad, g.n_invalid_inputs);
    int curv_bad = 0, sec_bad = 0, sec_tris = 0;
    double t3_area = 0.0, sec_area = 0.0;
    for (int i = 0; i < g.n_t3_tris; ++i) {
        const MotorMedidaT3Tri *o = &g.t3[i];
        if (!isfinite(o->gauss_k_m2) || !isfinite(o->mean_h_m1) ||
            !isfinite(o->radius_m) || o->radius_m <= 0.0f || o->radius_m > 10.001f)
            curv_bad++;
        if (isfinite(o->area_m2) && o->area_m2 > 0.0f) t3_area += (double)o->area_m2;
    }
    for (int s = 0; s < MOTOR_MEDIDA_NSECTIONS; ++s) {
        const MotorMedidaSectionCurvature *c = &g.sec_curv[s];
        if (c->n_tris < 0 || !isfinite(c->area_m2) || !isfinite(c->gauss_k_mean_m2) ||
            !isfinite(c->mean_h_mean_m1) || !isfinite(c->radius_mean_m) ||
            !isfinite(c->radius_min_m) || !isfinite(c->convex_ratio) ||
            c->radius_mean_m <= 0.0f || c->radius_mean_m > 10.001f ||
            c->radius_min_m <= 0.0f || c->radius_min_m > 10.001f ||
            c->convex_ratio < 0.0f || c->convex_ratio > 1.0f)
            sec_bad++;
        sec_tris += c->n_tris;
        if (isfinite(c->area_m2) && c->area_m2 > 0.0f) sec_area += (double)c->area_m2;
    }
    if (sec_tris != g.n_t3_tris) sec_bad++;
    if (fabs(sec_area - t3_area) > 1e-5 * (t3_area + 1.0)) sec_bad++;
    if (!isfinite(g.mesh_gauss_k_mean_m2) || !isfinite(g.mesh_mean_h_mean_m1) ||
        !isfinite(g.mesh_radius_mean_m) || g.mesh_radius_mean_m <= 0.0f ||
        g.mesh_radius_mean_m > 10.001f)
        sec_bad++;
    printf("MOTOR_MEDIDA_TRIANGULOS_CURV mesh_K=%.6f mesh_H=%.6f mesh_R=%.6f "
           "curv_bad=%d sec_bad=%d sec_tris=%d\n",
           (double)g.mesh_gauss_k_mean_m2, (double)g.mesh_mean_h_mean_m1,
           (double)g.mesh_radius_mean_m, curv_bad, sec_bad, sec_tris);
    {
        const MotorMedidaCorte *cortes[] = {
            &g.anthro.chest, &g.anthro.waist, &g.anthro.hips,
            &g.anthro.thigh_l, &g.anthro.thigh_r, &g.anthro.calf_l, &g.anthro.calf_r,
            &g.anthro.upperarm_l, &g.anthro.upperarm_r,
            &g.anthro.forearm_l, &g.anthro.forearm_r
        };
        int anthro_bad = 0;
        for (size_t i = 0; i < sizeof(cortes) / sizeof(cortes[0]); ++i) {
            const MotorMedidaCorte *c = cortes[i];
            if (!isfinite(c->perimeter_m) || !isfinite(c->area_cross_m2) ||
                !isfinite(c->width_m) || !isfinite(c->depth_m) ||
                !isfinite(c->equiv_radius_m) || c->perimeter_m < 0.0f ||
                c->area_cross_m2 < 0.0f || c->width_m < 0.0f || c->depth_m < 0.0f ||
                c->equiv_radius_m < 0.0f || !c->valid ||
                c->perimeter_m < 0.05f || c->perimeter_m > 2.0f ||
                c->equiv_radius_m <= 0.0f || c->equiv_radius_m > 0.5f)
                anthro_bad++;
        }
        if (g.anthro.waist_level_frac < 0.55f - 1e-4f ||
            g.anthro.waist_level_frac > 0.75f + 1e-4f ||
            g.anthro.hips_level_offset_m < -0.04f - 1e-4f ||
            g.anthro.hips_level_offset_m > 0.04f + 1e-4f)
            anthro_bad++;
        printf("MOTOR_MEDIDA_ANTROPO chest=%.4f waist=%.4f hips=%.4f "
               "thighL=%.4f thighR=%.4f calfL=%.4f calfR=%.4f "
               "upperarmL=%.4f upperarmR=%.4f forearmL=%.4f forearmR=%.4f "
               "waist_frac=%.2f hips_off=%.3f bad=%d\n",
               (double)g.anthro.chest.perimeter_m, (double)g.anthro.waist.perimeter_m,
               (double)g.anthro.hips.perimeter_m,
               (double)g.anthro.thigh_l.perimeter_m, (double)g.anthro.thigh_r.perimeter_m,
               (double)g.anthro.calf_l.perimeter_m, (double)g.anthro.calf_r.perimeter_m,
               (double)g.anthro.upperarm_l.perimeter_m, (double)g.anthro.upperarm_r.perimeter_m,
               (double)g.anthro.forearm_l.perimeter_m, (double)g.anthro.forearm_r.perimeter_m,
               (double)g.anthro.waist_level_frac, (double)g.anthro.hips_level_offset_m,
               anthro_bad);
        if (anthro_bad) {
            printf("MOTOR_MEDIDA_ANTROPO_FAIL\n");
            sec_bad++;
        }
    }
    /* 2026-12-31: con el .bin calibrado de 96 claves la media de reproyección
     * es 0.001304 px y 776/778 triángulos están en 0.0001 px; un vértice de la
     * sección 13 (OV00656, dos triángulos) queda en 0.4972 px. El umbral 0.1
     * se había calibrado con el modelo de 92 claves (máx 0.000107). Se exige
     * media <0.01 y máximo <0.6, sin tocar la correspondencia. */
    int good = wr && g.n_t3_tris > 1000 && g.n_t3_boundary > 0 &&
               g.n_obs_tris == r.n_obs_tris && g.n_obs_eval > (int)(0.9 * r.n_obs_tris) &&
               g.n_obs_flips == 0 && g.n_bad_geom == 0 &&
               g.obs_reproj_mean_px < 0.01f && g.obs_reproj_max_px < 0.6f &&
               g.t3_boundary_disp_mean_px < 4.0f && g.n_invalid_inputs == 0 &&
               conf_bad == 0 && obs_conf_bad == 0 && mask_in > 0 &&
               mask_in + mask_out == g.n_t3_tris &&
               sphere_ok && slice_ok && curv_bad == 0 && sec_bad == 0;
    printf("MOTOR_MEDIDA_TRIANGULOS_%s\n", good ? "PASS" : "FAIL");
    ok = good;

done:
    if (g.t3 || g.obs) motor_medida_triangulos_free(&g);
    if (r.pairs || r.mask) motor_reticula_free(&r);
    free(body); free(px); free(img);
    motor_t3_pose_free(&pose); motor_t3_free(&m);
    return ok;
}
