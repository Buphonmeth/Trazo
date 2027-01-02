/**
 * @file motor_reticula.c
 * @brief Retícula observada, máscara C y correspondencias con T3.
 *
 * ESTADO (2026-12-30): integración de la versión entregada en escritorio
 * (optimizacion4). Se completó el .c truncado, se corrigió el criterio de caras
 * frontales y se adaptaron los consumidores a la API nueva. Desde 2026-12-30 el
 * raster T3 usa normal y profundidad en espacio de cámara, válido también para
 * la cámara 3D. La retícula es más densa (borde y rejilla adaptativos) y guarda
 * baricéntricas en MotorPair.
 *
 * PENDIENTE:
 *   - la máscara conserva el umbral fijo 30: el adaptativo por dispersión del
 *     borde se probó en foto real y quitaba sombra del cuerpo (hasta 27.000 px);
 *     no sustituirlo sin máscara de referencia;
 *   - la pose puede ser 2D o 3D ortográfica; el raster resuelve cara y
 *     profundidad por triángulo, pero la 3D sigue sin perspectiva y la oclusión
 *     entre partes puede requerir visibilidad más fina;
 *   - el error de superficie es distancia al vértice T3 del triángulo
 *     (resolución), no error de forma;
 *   - `mask_iou` se calibró en el banco sintético; el umbral 0,91 no está
 *     validado en un lote de fotos reales;
 *   - la inferencia y el rollback en memoria existen; faltan rerender externo,
 *     holdout/CP6 y validación fotográfica;
 *   - el botón principal de la app aún usa el trabajador Python para anchos y
 *     traducción; y falta validar con foto/vídeo real y clic real.
 */
#include "motor_reticula.h"
#include "motor_registro_reticula.h"
#include <direct.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef PIf
#define PIf 3.14159265358979323846f
#endif

#define MRET_DELAUNAY_MAX 8

#ifndef MOTOR_RETICULA_SHADOW_PASSES
#define MOTOR_RETICULA_SHADOW_PASSES 2
#endif

/* EDT solo compensa si el trabajo de la busqueda directa (consultas x semillas)
   supera este multiplo de pixeles medido en esta maquina (33 ns/pixel EDT
   frente a 1.7 ns/pareja directa). */
#ifndef MRET_EDT_WORK_FACTOR
#define MRET_EDT_WORK_FACTOR 24LL
#endif

static const char *SEC_NAMES[MRET_SECTIONS] = {
    "CABEZA", "CUELLO", "PECHO", "CINTURA", "CADERA",
    "BRAZO_SUP_L", "BRAZO_SUP_R", "ANTEBRAZO_L", "ANTEBRAZO_R",
    "MANO_L", "MANO_R", "MUSLO_L", "MUSLO_R",
    "PANTORRILLA_L", "PANTORRILLA_R", "PIE_L", "PIE_R"
};

/* Filtro de vistas: recibe el registro explícitamente en cada build. No hay
 * estado global de filtro. fwd es la dirección de avance de la cámara en mundo. */
static int reticula_camara_forward(const MotorT3Pose *pose, double fwd[3]) {
    if (!pose || !fwd) return 0;
    fwd[0] = 0.0; fwd[1] = 1.0; fwd[2] = 0.0;
    if (pose->cam_3d) {
        double fx = pose->cam_forward[0];
        double fy = pose->cam_forward[1];
        double fz = pose->cam_forward[2];
        double len = sqrt(fx * fx + fy * fy + fz * fz);
        if (len < 0.5) return 0;
        fwd[0] = fx / len; fwd[1] = fy / len; fwd[2] = fz / len;
    }
    return 1;
}

/* Lado del cuerpo que la cámara no ve cuando mira de perfil o tres cuartos.
 * Convención del registro: fwd.x >= 0 mira desde -X y deja oculto RET_RIGHT;
 * fwd.x <= 0 mira desde +X y deja oculto RET_LEFT. */
static uint8_t ret_detect_occluded_side(const MotorT3Pose *pose) {
    double fwd[3];
    if (!pose || !pose->cam_3d) return 0;
    if (!reticula_camara_forward(pose, fwd)) return 0;
    if (fwd[0] >= (double)MRET_OCCLUSION_AXIS_THRESHOLD) return MRET_VIEW_DERECHA;
    if (fwd[0] <= -(double)MRET_OCCLUSION_AXIS_THRESHOLD) return MRET_VIEW_IZQUIERDA;
    return 0;
}

static int reticula_view_masks(const double fwd[3], uint8_t *allow_mask,
                               uint8_t *forbid_mask, int *view_id) {
    if (!fwd || !allow_mask || !forbid_mask || !view_id) return 0;
    const uint8_t tb = (uint8_t)(RET_TOP | RET_BOTTOM);
    const double t = (double)MRET_VIEW_AXIS_THRESHOLD;
    uint8_t allow = 0, forbid = 0;
    int id = MRET_CAM_NONE;
    if (fwd[1] >= t) {
        allow = (uint8_t)(RET_FRONT | RET_LEFT | RET_RIGHT | tb);
        forbid = (uint8_t)RET_BACK;
        id = MRET_CAM_FRONT;
    } else if (fwd[1] <= -t) {
        allow = (uint8_t)(RET_BACK | RET_LEFT | RET_RIGHT | tb);
        forbid = (uint8_t)RET_FRONT;
        id = MRET_CAM_BACK;
    } else if (fwd[0] >= t) {
        allow = (uint8_t)(RET_LEFT | RET_FRONT | RET_BACK | tb);
        forbid = (uint8_t)RET_RIGHT;
        id = MRET_CAM_LEFT;
    } else if (fwd[0] <= -t) {
        allow = (uint8_t)(RET_RIGHT | RET_FRONT | RET_BACK | tb);
        forbid = (uint8_t)RET_LEFT;
        id = MRET_CAM_RIGHT;
    } else {
        /* Zona de tres cuartos: signo de cada hemisferio. El empate exacto a
         * cero se resuelve como frente/izquierda para que el resultado no
         * dependa de redondeos del vector de cámara. */
        int front_hemi = fwd[1] >= 0.0;
        int left_hemi = fwd[0] >= 0.0;
        if (front_hemi && left_hemi) {
            allow = (uint8_t)(RET_FRONT | RET_LEFT | tb);
            forbid = (uint8_t)(RET_BACK | RET_RIGHT);
            id = MRET_CAM_FRONT_LEFT;
        } else if (front_hemi && !left_hemi) {
            allow = (uint8_t)(RET_FRONT | RET_RIGHT | tb);
            forbid = (uint8_t)(RET_BACK | RET_LEFT);
            id = MRET_CAM_FRONT_RIGHT;
        } else if (!front_hemi && left_hemi) {
            allow = (uint8_t)(RET_BACK | RET_LEFT | tb);
            forbid = (uint8_t)(RET_FRONT | RET_RIGHT);
            id = MRET_CAM_BACK_LEFT;
        } else {
            allow = (uint8_t)(RET_BACK | RET_RIGHT | tb);
            forbid = (uint8_t)(RET_FRONT | RET_LEFT);
            id = MRET_CAM_BACK_RIGHT;
        }
    }
    *allow_mask = allow;
    *forbid_mask = forbid;
    *view_id = id;
    return 1;
}

int motor_reticula_view_for_pose(const MotorT3Pose *pose, uint8_t *allow_mask,
                                 uint8_t *forbid_mask, int *view_id) {
    double fwd[3];
    if (!allow_mask || !forbid_mask || !view_id) return 0;
    if (!reticula_camara_forward(pose, fwd)) return 0;
    return reticula_view_masks(fwd, allow_mask, forbid_mask, view_id);
}

const char *motor_reticula_view_name(int view_id) {
    static const char *names[] = {
        "NONE", "FRONT", "BACK", "LEFT", "RIGHT",
        "FRONT_LEFT", "FRONT_RIGHT", "BACK_LEFT", "BACK_RIGHT"};
    return view_id >= MRET_CAM_NONE && view_id <= MRET_CAM_BACK_RIGHT
               ? names[view_id] : "NONE";
}

static int reticula_mask_view_permitida(uint8_t mask, uint8_t allow_mask,
                                       uint8_t forbid_mask) {
    /* El forbid manda: TOP/BOTTOM nunca son comodín de la cara opuesta. */
    if ((mask & forbid_mask) != 0) return 0;
    return (mask & allow_mask) != 0;
}

static int reticula_nodo_estatico_permitido(const MotorRegistroReticula *reg, uint32_t idx,
                                            uint8_t allow_mask, uint8_t forbid_mask) {
    if (!reg || !reg->view_mask || idx >= reg->n_nodes) return 0;
    return reticula_mask_view_permitida(reg->view_mask[idx], allow_mask, forbid_mask);
}

static int reticula_normal_pose_permitida(const float *normal, const double fwd[3]) {
    double dot = (double)normal[0] * fwd[0] + (double)normal[1] * fwd[1] +
                 (double)normal[2] * fwd[2];
    return dot <= (double)MRET_HORIZON_TAU;
}

static int reticula_nodo_permitido(const MotorRegistroReticula *reg, const float *vn_pose,
                                   uint32_t idx, const double fwd[3],
                                   uint8_t allow_mask, uint8_t forbid_mask) {
    if (!reticula_nodo_estatico_permitido(reg, idx, allow_mask, forbid_mask)) return 0;
    if (!vn_pose) return 0;
    return reticula_normal_pose_permitida(vn_pose + (size_t)idx * 3, fwd);
}

static int reticula_triangulo_estatico_permitido(const MotorRegistroReticula *reg,
                                                 int32_t a0, int32_t a1, int32_t a2,
                                                 uint8_t allow_mask, uint8_t forbid_mask) {
    return reticula_nodo_estatico_permitido(reg, (uint32_t)a0, allow_mask, forbid_mask) &&
           reticula_nodo_estatico_permitido(reg, (uint32_t)a1, allow_mask, forbid_mask) &&
           reticula_nodo_estatico_permitido(reg, (uint32_t)a2, allow_mask, forbid_mask);
}

/* Marca los triángulos que pertenecen solo al lado oculto. Usa el view_mask
 * por nodo del registro y su ancla al vértice kept; no supone que anchor sea
 * la identidad. Devuelve NULL si no hay lado oculto o no hay registro útil. */
static uint8_t *reticula_build_skip_tri(const MotorRegistroReticula *reg,
                                        const MotorT3 *m, uint8_t occluded_side) {
    if (!reg || !reg->loaded || !reg->view_mask || !m || !m->tris ||
        !m->body_index || (uint32_t)m->n_kept != reg->n_nodes || m->n_kept == 0 ||
        m->n_tris == 0 || occluded_side == 0) return NULL;
    uint8_t vis_side = (occluded_side == MRET_VIEW_IZQUIERDA)
                           ? MRET_VIEW_DERECHA : MRET_VIEW_IZQUIERDA;
    size_t nk = (size_t)m->n_kept;
    int32_t *node_of_kept = (int32_t *)malloc(nk * sizeof(int32_t));
    if (!node_of_kept) return NULL;
    for (size_t i = 0; i < nk; ++i) node_of_kept[i] = -1;
    for (uint32_t i = 0; i < reg->n_nodes; ++i) {
        uint32_t a = reg->anchor[i];
        if (a >= nk) { free(node_of_kept); return NULL; }
        node_of_kept[a] = (int32_t)i;
    }
    uint8_t *skip = (uint8_t *)calloc((size_t)m->n_tris, 1);
    if (!skip) { free(node_of_kept); return NULL; }
    int any = 0;
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        size_t tb = (size_t)ti * 3u;
        uint32_t u0 = (uint32_t)m->tris[tb + 0];
        uint32_t u1 = (uint32_t)m->tris[tb + 1];
        uint32_t u2 = (uint32_t)m->tris[tb + 2];
        if (u0 >= m->n_verts || u1 >= m->n_verts || u2 >= m->n_verts) continue;
        int32_t a0 = m->body_index[u0];
        int32_t a1 = m->body_index[u1];
        int32_t a2 = m->body_index[u2];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= nk ||
            (uint32_t)a1 >= nk || (uint32_t)a2 >= nk) continue;
        int32_t n0 = node_of_kept[a0], n1 = node_of_kept[a1], n2 = node_of_kept[a2];
        if (n0 < 0 || n1 < 0 || n2 < 0) continue;
        uint8_t mm = (uint8_t)(reg->view_mask[n0] | reg->view_mask[n1] |
                               reg->view_mask[n2]);
        if ((mm & occluded_side) != 0 && (mm & vis_side) == 0) {
            skip[ti] = 1;
            any = 1;
        }
    }
    free(node_of_kept);
    if (!any) { free(skip); return NULL; }
    return skip;
}

static int reticula_normales_pose(const MotorT3 *m, const float *body,
                                  float **vn_out, float **tn_out) {
    if (!m || !body || !vn_out || !tn_out) return 0;
    *vn_out = NULL; *tn_out = NULL;
    size_t nk = (size_t)m->n_kept, nt = (size_t)m->n_tris;
    if (!nk || !nt || !m->tris || !m->body_index) return 0;
    float *vn = (float *)calloc(nk * 3, sizeof(float));
    float *tn = (float *)calloc(nt * 3, sizeof(float));
    if (!vn || !tn) { free(vn); free(tn); return 0; }
    for (uint32_t ti = 0; ti < m->n_tris; ++ti) {
        uint32_t u0 = m->tris[(size_t)ti * 3 + 0];
        uint32_t u1 = m->tris[(size_t)ti * 3 + 1];
        uint32_t u2 = m->tris[(size_t)ti * 3 + 2];
        if (u0 >= m->n_verts || u1 >= m->n_verts || u2 >= m->n_verts) continue;
        int32_t a0 = m->body_index[u0], a1 = m->body_index[u1], a2 = m->body_index[u2];
        if (a0 < 0 || a1 < 0 || a2 < 0 || (uint32_t)a0 >= nk ||
            (uint32_t)a1 >= nk || (uint32_t)a2 >= nk) continue;
        const float *p0 = body + (size_t)a0 * 3;
        const float *p1 = body + (size_t)a1 * 3;
        const float *p2 = body + (size_t)a2 * 3;
        double e1x = (double)p1[0] - p0[0], e1y = (double)p1[1] - p0[1],
               e1z = (double)p1[2] - p0[2];
        double e2x = (double)p2[0] - p0[0], e2y = (double)p2[1] - p0[1],
               e2z = (double)p2[2] - p0[2];
        double nx = e1y * e2z - e1z * e2y;
        double ny = e1z * e2x - e1x * e2z;
        double nz = e1x * e2y - e1y * e2x;
        double len = sqrt(nx * nx + ny * ny + nz * nz);
        if (!(len > 1e-20)) continue;
        tn[(size_t)ti * 3 + 0] = (float)(nx / len);
        tn[(size_t)ti * 3 + 1] = (float)(ny / len);
        tn[(size_t)ti * 3 + 2] = (float)(nz / len);
        vn[(size_t)a0 * 3 + 0] += (float)nx; vn[(size_t)a0 * 3 + 1] += (float)ny; vn[(size_t)a0 * 3 + 2] += (float)nz;
        vn[(size_t)a1 * 3 + 0] += (float)nx; vn[(size_t)a1 * 3 + 1] += (float)ny; vn[(size_t)a1 * 3 + 2] += (float)nz;
        vn[(size_t)a2 * 3 + 0] += (float)nx; vn[(size_t)a2 * 3 + 1] += (float)ny; vn[(size_t)a2 * 3 + 2] += (float)nz;
    }
    for (size_t i = 0; i < nk; ++i) {
        double nx = vn[i * 3 + 0], ny = vn[i * 3 + 1], nz = vn[i * 3 + 2];
        double len = sqrt(nx * nx + ny * ny + nz * nz);
        if (len > 1e-20) {
            vn[i * 3 + 0] = (float)(nx / len);
            vn[i * 3 + 1] = (float)(ny / len);
            vn[i * 3 + 2] = (float)(nz / len);
        }
    }
    *vn_out = vn; *tn_out = tn;
    return 1;
}

const char *motor_reticula_section_name(int sec) {
    if (sec < 0 || sec >= MRET_SECTIONS) return "DESCONOCIDA";
    return SEC_NAMES[sec];
}

typedef struct { int x, y; } IPoint;
typedef struct { double x, y; } DPoint;
typedef struct { int a, b, c; int alive; } DTri;
typedef struct { int a, b; } DEdge;

static inline double orient2d(DPoint a, DPoint b, DPoint c) {
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
}

static inline int in_circle(DPoint a, DPoint b, DPoint c, DPoint p) {
    double ax = a.x - p.x, ay = a.y - p.y;
    double bx = b.x - p.x, by = b.y - p.y;
    double cx = c.x - p.x, cy = c.y - p.y;
    double a2 = ax * ax + ay * ay;
    double b2 = bx * bx + by * by;
    double c2 = cx * cx + cy * cy;
    double det = a2 * (bx * cy - cx * by)
               - b2 * (ax * cy - cx * ay)
               + c2 * (ax * by - bx * ay);
    return det > 1e-9;
}

static int cmp_edge(const void *u, const void *v) {
    const DEdge *a = (const DEdge *)u;
    const DEdge *b = (const DEdge *)v;
    if (a->a != b->a) return (a->a < b->a) ? -1 : 1;
    if (a->b != b->b) return (a->b < b->b) ? -1 : 1;
    return 0;
}

/* Bowyer-Watson. Devuelve triangulos con indices a los n puntos reales. */
static int delaunay(const double *px, const double *py, int n,
                    int32_t **out_tris, int *out_nt) {
    if (!px || !py || !out_tris || !out_nt || n < 3) return 0;
    *out_tris = NULL;
    *out_nt = 0;

    double minx = px[0], maxx = px[0], miny = py[0], maxy = py[0];
    for (int i = 1; i < n; i++) {
        if (px[i] < minx) minx = px[i];
        if (px[i] > maxx) maxx = px[i];
        if (py[i] < miny) miny = py[i];
        if (py[i] > maxy) maxy = py[i];
    }
    double cx0 = 0.5 * (minx + maxx);
    double cy0 = 0.5 * (miny + maxy);
    double span = fmax(fmax(maxx - minx, maxy - miny), 1.0);

    int total = n + 3;
    DPoint *pts = (DPoint *)malloc((size_t)total * sizeof(DPoint));
    int cap = MRET_DELAUNAY_MAX * n + 256;
    DTri *tr = (DTri *)malloc((size_t)cap * sizeof(DTri));
    int *bad = (int *)malloc((size_t)cap * sizeof(int));
    DEdge *ed = (DEdge *)malloc((size_t)(3 * cap) * sizeof(DEdge));
    if (!pts || !tr || !bad || !ed) {
        free(pts); free(tr); free(bad); free(ed);
        return 0;
    }

    for (int i = 0; i < n; i++) {
        pts[i].x = px[i] - cx0;
        pts[i].y = py[i] - cy0;
    }
    pts[n + 0].x = -20.0 * span; pts[n + 0].y = -20.0 * span;
    pts[n + 1].x =  20.0 * span; pts[n + 1].y = -20.0 * span;
    pts[n + 2].x =   0.0;        pts[n + 2].y =  20.0 * span;

    int nt = 1;
    tr[0] = (DTri){ n, n + 1, n + 2, 1 };

    for (int i = 0; i < n; i++) {
        int nb = 0;
        for (int t = 0; t < nt; t++) {
            if (!tr[t].alive) continue;
            if (in_circle(pts[tr[t].a], pts[tr[t].b], pts[tr[t].c], pts[i])) {
                bad[nb++] = t;
            }
        }
        if (nb == 0) continue;

        int ne = 0;
        for (int k = 0; k < nb; k++) {
            int t = bad[k];
            tr[t].alive = 0;
            int a = tr[t].a, b = tr[t].b, c = tr[t].c;
            ed[ne++] = (DEdge){ a < b ? a : b, a < b ? b : a };
            ed[ne++] = (DEdge){ b < c ? b : c, b < c ? c : b };
            ed[ne++] = (DEdge){ c < a ? c : a, c < a ? a : c };
        }
        qsort(ed, (size_t)ne, sizeof(DEdge), cmp_edge);

        for (int e = 0; e < ne; ) {
            int f = e + 1;
            while (f < ne && ed[f].a == ed[e].a && ed[f].b == ed[e].b) f++;
            if (f == e + 1) {
                int a = ed[e].a, b = ed[e].b;
                if (orient2d(pts[a], pts[b], pts[i]) < 0.0) {
                    int tmp = a; a = b; b = tmp;
                }
                if (nt >= cap) {
                    int ncap = cap * 2;
                    DTri *ntr = (DTri *)realloc(tr, (size_t)ncap * sizeof(DTri));
                    int *nbad = (int *)realloc(bad, (size_t)ncap * sizeof(int));
                    DEdge *ned = (DEdge *)realloc(ed, (size_t)(3 * ncap) * sizeof(DEdge));
                    if (!ntr || !nbad || !ned) {
                        free(pts);
                        free(ntr ? ntr : tr);
                        free(nbad ? nbad : bad);
                        free(ned ? ned : ed);
                        return 0;
                    }
                    tr = ntr; bad = nbad; ed = ned; cap = ncap;
                }
                tr[nt++] = (DTri){ a, b, i, 1 };
            }
            e = f;
        }
    }

    int valid = 0;
    for (int t = 0; t < nt; t++) {
        if (!tr[t].alive) continue;
        if (tr[t].a >= n || tr[t].b >= n || tr[t].c >= n) continue;
        valid++;
    }

    int32_t *out = (int32_t *)malloc((size_t)(valid > 0 ? valid : 1) * 3 * sizeof(int32_t));
    if (!out) {
        free(pts); free(tr); free(bad); free(ed);
        return 0;
    }

    int k = 0;
    for (int t = 0; t < nt; t++) {
        if (!tr[t].alive) continue;
        if (tr[t].a >= n || tr[t].b >= n || tr[t].c >= n) continue;
        out[k * 3 + 0] = tr[t].a;
        out[k * 3 + 1] = tr[t].b;
        out[k * 3 + 2] = tr[t].c;
        k++;
    }

    free(pts); free(tr); free(bad); free(ed);
    *out_tris = out;
    *out_nt = k;
    return 1;
}

/* Fondo conectado al borde de la imagen (excluye huecos internos). */
static uint8_t *outside_region(const uint8_t *mask, int w, int h) {
    size_t n = (size_t)w * (size_t)h;
    uint8_t *out = (uint8_t *)calloc(n, 1);
    int *q = (int *)malloc(n * sizeof(int));
    if (!out || !q) { free(out); free(q); return NULL; }

    int qh = 0, qt = 0;
    for (int x = 0; x < w; x++) {
        int a = x, b = (h - 1) * w + x;
        if (!mask[a] && !out[a]) { out[a] = 1; q[qt++] = a; }
        if (!mask[b] && !out[b]) { out[b] = 1; q[qt++] = b; }
    }
    for (int y = 0; y < h; y++) {
        int a = y * w, b = y * w + (w - 1);
        if (!mask[a] && !out[a]) { out[a] = 1; q[qt++] = a; }
        if (!mask[b] && !out[b]) { out[b] = 1; q[qt++] = b; }
    }
    while (qh < qt) {
        int v = q[qh++];
        int x = v % w, y = v / w;
        if (x > 0     && !mask[v - 1] && !out[v - 1]) { out[v - 1] = 1; q[qt++] = v - 1; }
        if (x + 1 < w && !mask[v + 1] && !out[v + 1]) { out[v + 1] = 1; q[qt++] = v + 1; }
        if (y > 0     && !mask[v - w] && !out[v - w]) { out[v - w] = 1; q[qt++] = v - w; }
        if (y + 1 < h && !mask[v + w] && !out[v + w]) { out[v + w] = 1; q[qt++] = v + w; }
    }
    free(q);
    return out;
}

typedef struct { IPoint *v; int n, cap; } IList;

static int ilist_add(IList *l, int x, int y) {
    if (l->n == l->cap) {
        int nc = l->cap ? l->cap * 2 : 256;
        IPoint *nv = (IPoint *)realloc(l->v, (size_t)nc * sizeof(IPoint));
        if (!nv) return 0;
        l->v = nv;
        l->cap = nc;
    }
    l->v[l->n++] = (IPoint){ x, y };
    return 1;
}

/* Transformada de distancia euclidea exacta (Felzenszwalb-Huttenlocher) sobre
   pixeles semilla. out_d2: distancia al cuadrado; out_src: indice y*w+x del
   pixel semilla mas cercano. Devuelve 0 si no hay semillas dentro de la imagen. */
static int build_edt_map(const IList *seeds, int w, int h,
                         float **out_d2, int32_t **out_src) {
    if (!seeds || !out_d2 || !out_src || w <= 0 || h <= 0) return 0;
    *out_d2 = NULL;
    *out_src = NULL;

    size_t n = (size_t)w * (size_t)h;
    uint8_t *is_seed = (uint8_t *)calloc(n, 1);
    if (!is_seed) return 0;

    int nseed = 0;
    for (int i = 0; i < seeds->n; i++) {
        int x = seeds->v[i].x, y = seeds->v[i].y;
        if (x < 0 || x >= w || y < 0 || y >= h) continue;
        size_t idx = (size_t)y * (size_t)w + (size_t)x;
        if (!is_seed[idx]) {
            is_seed[idx] = 1;
            nseed++;
        }
    }
    if (nseed == 0) { free(is_seed); return 0; }

    const float INF = 1e30f;
    float *g2 = (float *)malloc(n * sizeof(float));
    int32_t *gx = (int32_t *)malloc(n * sizeof(int32_t));
    float *d2 = (float *)malloc(n * sizeof(float));
    int32_t *src = (int32_t *)malloc(n * sizeof(int32_t));
    double *f = (double *)malloc((size_t)h * sizeof(double));
    int *v = (int *)malloc((size_t)h * sizeof(int));
    double *z = (double *)malloc((size_t)(h + 1) * sizeof(double));
    if (!g2 || !gx || !d2 || !src || !f || !v || !z) {
        free(is_seed); free(g2); free(gx); free(d2); free(src);
        free(f); free(v); free(z);
        return 0;
    }

    /* Pase horizontal: semilla mas cercana de cada fila. */
    for (int y = 0; y < h; y++) {
        size_t row = (size_t)y * (size_t)w;
        int last = -1;
        for (int x = 0; x < w; x++) {
            if (is_seed[row + (size_t)x]) last = x;
            if (last >= 0) {
                float dx = (float)(x - last);
                g2[row + (size_t)x] = dx * dx;
                gx[row + (size_t)x] = last;
            } else {
                g2[row + (size_t)x] = INF;
                gx[row + (size_t)x] = -1;
            }
        }
        last = -1;
        for (int x = w - 1; x >= 0; x--) {
            if (is_seed[row + (size_t)x]) last = x;
            if (last >= 0) {
                float dx = (float)(last - x);
                float dd = dx * dx;
                if (dd < g2[row + (size_t)x]) {
                    g2[row + (size_t)x] = dd;
                    gx[row + (size_t)x] = last;
                }
            }
        }
    }

    /* Pase vertical: envolvente de parabolas por columna. */
    const double DINF = 1e30;
    for (int x = 0; x < w; x++) {
        for (int y = 0; y < h; y++) {
            size_t idx = (size_t)y * (size_t)w + (size_t)x;
            f[y] = (gx[idx] >= 0) ? (double)g2[idx] : DINF;
        }
        int vn = 0;
        for (int q = 0; q < h; q++) {
            if (f[q] >= DINF * 0.5) continue;
            double fq = f[q];
            double dq = (double)q;
            if (vn == 0) {
                v[0] = q;
                z[0] = -DINF;
                z[1] = DINF;
                vn = 1;
                continue;
            }
            double s = 0.0;
            for (;;) {
                int p = v[vn - 1];
                double fp = f[p];
                double dp = (double)p;
                s = ((fq + dq * dq) - (fp + dp * dp)) / (2.0 * (dq - dp));
                if (s <= z[vn - 1]) {
                    vn--;
                    if (vn == 0) break;
                } else {
                    break;
                }
            }
            if (vn == 0) {
                v[0] = q;
                z[0] = -DINF;
                z[1] = DINF;
                vn = 1;
            } else {
                v[vn] = q;
                z[vn] = s;
                z[vn + 1] = DINF;
                vn++;
            }
        }
        int kk = 0;
        for (int q = 0; q < h; q++) {
            size_t idx = (size_t)q * (size_t)w + (size_t)x;
            if (vn == 0) {
                d2[idx] = INF;
                src[idx] = -1;
                continue;
            }
            while (z[kk + 1] < (double)q) kk++;
            int yy = v[kk];
            double dy = (double)q - (double)yy;
            d2[idx] = (float)(dy * dy + f[yy]);
            src[idx] = (int32_t)((size_t)yy * (size_t)w + (size_t)gx[(size_t)yy * (size_t)w + (size_t)x]);
        }
    }

    free(is_seed); free(g2); free(gx); free(f); free(v); free(z);
    *out_d2 = d2;
    *out_src = src;
    return 1;
}

/* Pixeles de frontera de una mascara (outer_only=1: solo borde exterior). */
static int collect_boundary(const uint8_t *mask, const uint8_t *outside,
                            int w, int h, int outer_only, IList *out) {
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
            int i = y * w + x;
            if (!mask[i]) continue;
            int edge = 0, outer = 0;
            if (x == 0 || y == 0 || x == w - 1 || y == h - 1) { edge = 1; outer = 1; }
            if (x > 0     && !mask[i - 1]) { edge = 1; if (outside && outside[i - 1]) outer = 1; }
            if (x + 1 < w && !mask[i + 1]) { edge = 1; if (outside && outside[i + 1]) outer = 1; }
            if (y > 0     && !mask[i - w]) { edge = 1; if (outside && outside[i - w]) outer = 1; }
            if (y + 1 < h && !mask[i + w]) { edge = 1; if (outside && outside[i + w]) outer = 1; }
            if (outer_only ? outer : edge) {
                if (!ilist_add(out, x, y)) return 0;
            }
        }
    }
    return 1;
}

/* Suavizado Taubin (lambda/mu, sin encogimiento) sobre un bucle cerrado. */
static void reticula_smooth_contour_loop(float *cx, float *cy, int n, int iters) {
    if (!cx || !cy || n < 6 || iters <= 0) return;
    float *tx = (float *)malloc((size_t)n * sizeof(float));
    float *ty = (float *)malloc((size_t)n * sizeof(float));
    if (!tx || !ty) { free(tx); free(ty); return; }

    const float lambda = 0.35f;
    const float mu = -0.36f;
    for (int it = 0; it < iters; ++it) {
        float step = (it % 2 == 0) ? lambda : mu;
        for (int i = 0; i < n; ++i) {
            int prev = (i == 0) ? (n - 1) : (i - 1);
            int next = (i + 1 == n) ? 0 : (i + 1);
            float avg_x = 0.5f * (cx[prev] + cx[next]);
            float avg_y = 0.5f * (cy[prev] + cy[next]);
            tx[i] = cx[i] + step * (avg_x - cx[i]);
            ty[i] = cy[i] + step * (avg_y - cy[i]);
        }
        memcpy(cx, tx, (size_t)n * sizeof(float));
        memcpy(cy, ty, (size_t)n * sizeof(float));
    }
    free(tx);
    free(ty);
}

/* Traza el contorno exterior ordenado de la máscara (Moore, 8 vecinos) y lo
 * suaviza con Taubin (sin encogimiento). Devuelve 1 y dos arrays malloc'd en
 * *sx y *sy; si el trazado falla devuelve 0 y no asigna nada. */
static int reticula_trace_smooth_outer(const uint8_t *mask, int w, int h,
                                       float **sx, float **sy, int *sn) {
    if (sx) *sx = NULL;
    if (sy) *sy = NULL;
    if (sn) *sn = 0;
    if (!mask || w < 3 || h < 3) return 0;
    int start = -1;
    for (int y = 0; y < h && start < 0; ++y)
        for (int x = 0; x < w; ++x)
            if (mask[(size_t)y * (size_t)w + (size_t)x]) { start = y * w + x; break; }
    if (start < 0) return 0;

    static const int dx8[8] = { 1, 1, 0, -1, -1, -1, 0, 1 };
    static const int dy8[8] = { 0, 1, 1, 1, 0, -1, -1, -1 };
    size_t max_cap = (size_t)w * (size_t)h;
    size_t cap = 4u * ((size_t)w + (size_t)h) + 256u;
    if (cap > max_cap) cap = max_cap;
    if (cap < 6u) cap = max_cap;
    float *cx = (float *)malloc(cap * sizeof(float));
    float *cy = (float *)malloc(cap * sizeof(float));
    if (!cx || !cy) { free(cx); free(cy); return 0; }

    int sxp = start % w, syp = start / w;
    int curx = sxp, cury = syp;
    int bx = sxp - 1, by = syp; /* fondo al oeste (o fuera de la imagen) */
    int n = 0;
    cx[n] = (float)curx + 0.5f;
    cy[n] = (float)cury + 0.5f;
    n++;
    size_t max_steps = (size_t)w * (size_t)h * 4u + 16u;
    for (size_t steps = 0; steps < max_steps; ++steps) {
        int db = -1;
        for (int d = 0; d < 8; ++d)
            if (curx + dx8[d] == bx && cury + dy8[d] == by) { db = d; break; }
        if (db < 0) break;
        int kf = -1;
        for (int k = 1; k <= 8; ++k) {
            int d = (db + k) & 7;
            int nx = curx + dx8[d], ny = cury + dy8[d];
            if (nx < 0 || nx >= w || ny < 0 || ny >= h) continue;
            if (mask[(size_t)ny * (size_t)w + (size_t)nx]) { kf = k; break; }
        }
        if (kf < 0) break; /* sin vecino de primer plano: aislado */
        int dprev = (db + kf - 1) & 7;
        int bxn = curx + dx8[dprev], byn = cury + dy8[dprev];
        int dnext = (db + kf) & 7;
        int nx = curx + dx8[dnext], ny = cury + dy8[dnext];
        if (nx == sxp && ny == syp) break; /* vuelve al inicio: bucle cerrado */
        bx = bxn; by = byn;
        curx = nx; cury = ny;
        if ((size_t)n >= cap) {
            size_t ncap = cap * 2u;
            if (ncap > max_cap) ncap = max_cap;
            if (ncap <= cap) break; /* traza truncada al máximo seguro */
            float *nx = (float *)realloc(cx, ncap * sizeof(float));
            float *ny = (float *)realloc(cy, ncap * sizeof(float));
            if (!nx || !ny) {
                if (nx) cx = nx;
                if (ny) cy = ny;
                free(cx); free(cy);
                return 0;
            }
            cx = nx; cy = ny; cap = ncap;
        }
        cx[n] = (float)curx + 0.5f;
        cy[n] = (float)cury + 0.5f;
        n++;
    }
    if (n < 6) { free(cx); free(cy); return 0; }
    reticula_smooth_contour_loop(cx, cy, n, 4);
    if (sx) *sx = cx; else free(cx);
    if (sy) *sy = cy; else free(cy);
    if (sn) *sn = n;
    return 1;
}

/* Punto más cercano de una polilínea cerrada (subpíxel), para emparejar el
 * contorno T3 contra el contorno observado suavizado. */
static int nearest_on_polyline(const float *cx, const float *cy, int n,
                               float qx, float qy, float *ox, float *oy, float *oerr) {
    if (!cx || !cy || n < 2) return 0;
    double best = 1e300, bx = 0.0, by = 0.0;
    for (int i = 0; i < n; ++i) {
        int j = (i + 1 == n) ? 0 : (i + 1);
        double ax = cx[i], ay = cy[i], ex = cx[j], ey = cy[j];
        double vx = ex - ax, vy = ey - ay;
        double wx = (double)qx - ax, wy = (double)qy - ay;
        double l2 = vx * vx + vy * vy;
        double t = (l2 > 1e-12) ? (wx * vx + wy * vy) / l2 : 0.0;
        if (t < 0.0) t = 0.0;
        else if (t > 1.0) t = 1.0;
        double px = ax + t * vx, py = ay + t * vy;
        double dx = (double)qx - px, dy = (double)qy - py;
        double d2 = dx * dx + dy * dy;
        if (d2 < best) { best = d2; bx = px; by = py; }
    }
    if (ox) *ox = (float)bx;
    if (oy) *oy = (float)by;
    if (oerr) *oerr = (float)sqrt(best);
    return 1;
}

/* Mascara observada sin IA: alfa real o fondo por filas + componente con mas
   articulaciones del esqueleto manual. Caso base validado en foto real (84.841 px). */
static uint8_t *build_mask(const uint8_t *rgba, int w, int h,
                           const float joints[MOTOR_T3_NJOINTS][2],
                           int *out_pixels) {
    size_t n = (size_t)w * (size_t)h;
    double jminx = 1e30, jmaxx = -1e30, jminy = 1e30, jmaxy = -1e30;
    for (int i = 0; i < MOTOR_T3_NJOINTS; i++) {
        double x = joints[i][0], y = joints[i][1];
        if (x < jminx) jminx = x;
        if (x > jmaxx) jmaxx = x;
        if (y < jminy) jminy = y;
        if (y > jmaxy) jmaxy = y;
    }
    double margin = 0.35 * (w < h ? w : h);
    int rx0 = (int)floor(jminx - margin), rx1 = (int)ceil(jmaxx + margin);
    int ry0 = (int)floor(jminy - margin), ry1 = (int)ceil(jmaxy + margin);
    if (rx0 < 0) rx0 = 0;
    if (ry0 < 0) ry0 = 0;
    if (rx1 >= w) rx1 = w - 1;
    if (ry1 >= h) ry1 = h - 1;

    int has_alpha = 0;
    for (size_t i = 3; i < n * 4; i += 4 * 7) {
        if (rgba[i] < 250) { has_alpha = 1; break; }
    }

    uint8_t *fg = (uint8_t *)calloc(n, 1);
    if (!fg) return NULL;

    if (has_alpha) {
        for (size_t i = 0; i < n; i++) fg[i] = (rgba[i * 4 + 3] > 10) ? 1 : 0;
    } else {
        for (int y = ry0; y <= ry1; y++) {
            const uint8_t *row = rgba + (size_t)y * (size_t)w * 4;
            int r = ((int)row[0] + (int)row[(w - 1) * 4 + 0]) / 2;
            int g = ((int)row[1] + (int)row[(w - 1) * 4 + 1]) / 2;
            int b = ((int)row[2] + (int)row[(w - 1) * 4 + 2]) / 2;
            for (int x = rx0; x <= rx1; x++) {
                int dr = (int)row[x * 4 + 0] - r;
                int dg = (int)row[x * 4 + 1] - g;
                int db = (int)row[x * 4 + 2] - b;
                /* Un brazo en sombra puede quedar a <30 unidades RGB del
                 * gris de fondo y perderse, aunque conserve R>G>B. Se admite
                 * tambien si es mas calido que el fondo de su fila; el umbral
                 * RGB no cambia y las imagenes con alfa no pasan por aqui. */
                int d2 = dr * dr + dg * dg + db * db;
                int warm_rg = (row[x * 4 + 0] - row[x * 4 + 1]) - (r - g);
                int warm_rb = (row[x * 4 + 0] - row[x * 4 + 2]) - (r - b);
                if (d2 > 30 * 30 ||
                    (warm_rg > 8 && warm_rb > 10 &&
                     row[x * 4 + 0] > row[x * 4 + 1] &&
                     row[x * 4 + 1] >= row[x * 4 + 2])) {
                    fg[(size_t)y * (size_t)w + (size_t)x] = 1;
                }
            }
        }
    }

    int *lab = (int *)malloc(n * sizeof(int));
    int *q = (int *)malloc(n * sizeof(int));
    if (!lab || !q) { free(fg); free(lab); free(q); return NULL; }
    for (size_t i = 0; i < n; i++) lab[i] = -1;

    int ncomp = 0;
    long best_area = -1;
    int best_lab = -1;
    for (int s = 0; s < (int)n; s++) {
        if (!fg[s] || lab[s] >= 0) continue;
        int qh = 0, qt = 0;
        q[qt++] = s;
        lab[s] = ncomp;
        long area = 0;
        while (qh < qt) {
            int v = q[qh++];
            area++;
            int x = v % w, y = v / w;
            if (x > 0     && fg[v - 1] && lab[v - 1] < 0) { lab[v - 1] = ncomp; q[qt++] = v - 1; }
            if (x + 1 < w && fg[v + 1] && lab[v + 1] < 0) { lab[v + 1] = ncomp; q[qt++] = v + 1; }
            if (y > 0     && fg[v - w] && lab[v - w] < 0) { lab[v - w] = ncomp; q[qt++] = v - w; }
            if (y + 1 < h && fg[v + w] && lab[v + w] < 0) { lab[v + w] = ncomp; q[qt++] = v + w; }
        }
        if (area > best_area) { best_area = area; best_lab = ncomp; }
        ncomp++;
    }

    int *tally = (int *)calloc((size_t)(ncomp + 1), sizeof(int));
    if (tally) {
        for (int j = 0; j < MOTOR_T3_NJOINTS; j++) {
            int xi = (int)floor(joints[j][0]);
            int yi = (int)floor(joints[j][1]);
            if (xi >= 0 && xi < w && yi >= 0 && yi < h) {
                int l = lab[(size_t)yi * (size_t)w + (size_t)xi];
                if (l >= 0) tally[l]++;
            }
        }
        int best_j = 0;
        for (int l = 0; l < ncomp; l++) {
            if (tally[l] > best_j) { best_j = tally[l]; best_lab = l; }
        }
        free(tally);
    }

    uint8_t *mask = (uint8_t *)calloc(n, 1);
    if (!mask) { free(fg); free(lab); free(q); return NULL; }
    int px = 0;
    if (best_lab >= 0) {
        for (size_t i = 0; i < n; i++) {
            if (lab[i] == best_lab) { mask[i] = 1; px++; }
        }
    }
    free(fg); free(lab); free(q);
    if (out_pixels) *out_pixels = px;
    return mask;
}

/* Recorta sombra proyectada en el suelo alrededor de tobillos/pies.
 * Solo actúa en filas próximas a los tobillos cuyo ancho supera 2.2x el de la
 * pantorrilla 30 px más arriba; el radio de pie se ata a la separación entre
 * tobillos (0.55x leg_span) porque un radio proporcional a la altura total
 * (~81 px en la foto real) abarca ambas piernas y deja sombra interior. */
static void reticula_prune_floor_shadow(uint8_t *mask, int w, int h,
                                        const float joints[MOTOR_T3_NJOINTS][2],
                                        int *out_pixels) {
    if (!mask || !joints || w <= 8 || h <= 8) return;
    float y_top = 1e9f;
    int low1 = -1, low2 = -1;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float y = joints[j][1];
        if (!isfinite(y)) continue;
        if (y < y_top) y_top = y;
        if (low1 < 0 || y > joints[low1][1]) { low2 = low1; low1 = j; }
        else if (low2 < 0 || y > joints[low2][1]) low2 = j;
    }
    if (low1 < 0 || low2 < 0) return;
    float y_ank1 = joints[low1][1], x_ank1 = joints[low1][0];
    float y_ank2 = joints[low2][1], x_ank2 = joints[low2][0];
    float y_ankle = fmaxf(y_ank1, y_ank2);
    float body_h = y_ankle - y_top;
    if (body_h < 40.0f) return;
    int y_start = (int)floorf(y_ankle - 0.1f * body_h);
    if (y_start < 0) y_start = 0;
    if (y_start >= h) return;
    float leg_span = fabsf(x_ank2 - x_ank1);
    float foot_r = fmaxf(24.0, 0.55f * leg_span);
    float x_min_allow = fminf(x_ank1, x_ank2) - foot_r;
    float x_max_allow = fmaxf(x_ank1, x_ank2) + foot_r;

    int y_ref = y_start - 30; if (y_ref < 0) y_ref = 0;
    int calf_px = 0;
    for (int x = 0; x < w; ++x) if (mask[(size_t)y_ref * w + x]) calf_px++;
    float limit = calf_px > 0 ? 2.2f * (float)calf_px : 1e30f;

    for (int y = y_start; y < h; ++y) {
        uint8_t *row = mask + (size_t)y * (size_t)w;
        int row_px = 0;
        for (int x = 0; x < w; ++x) if (row[x]) row_px++;
        if ((float)row_px <= limit) continue;
        for (int x = 0; x < w; ++x) {
            if (!row[x]) continue;
            float fx = (float)x;
            if (fx < x_min_allow || fx > x_max_allow) { row[x] = 0; continue; }
            float d1 = fabsf(fx - x_ank1), d2 = fabsf(fx - x_ank2);
            if (d1 > foot_r && d2 > foot_r) row[x] = 0;
        }
    }
    if (out_pixels) {
        int p = 0;
        for (size_t i = 0; i < (size_t)w * (size_t)h; ++i) if (mask[i]) p++;
        *out_pixels = p;
    }
}

static int reticula_cmp_u8(const void *a, const void *b) {
    int va = (int)*(const uint8_t *)a;
    int vb = (int)*(const uint8_t *)b;
    return (va > vb) - (va < vb);
}

static int reticula_cmp_f32(const void *a, const void *b) {
    float va = *(const float *)a;
    float vb = *(const float *)b;
    return (va > vb) - (va < vb);
}

static uint8_t reticula_median_u8(uint8_t *v, int n) {
    if (!v || n <= 0) return 0;
    qsort(v, (size_t)n, sizeof(uint8_t), reticula_cmp_u8);
    return v[n / 2];
}

static float reticula_median_f32(float *v, int n) {
    if (!v || n <= 0) return 0.0f;
    qsort(v, (size_t)n, sizeof(float), reticula_cmp_f32);
    return v[n / 2];
}

static int reticula_has_alpha(const uint8_t *rgba, int w, int h) {
    if (!rgba || w <= 0 || h <= 0) return 0;
    size_t n = (size_t)w * (size_t)h;
    for (size_t i = 0; i < n; ++i) {
        if (rgba[i * 4u + 3u] < 250u) return 1;
    }
    return 0;
}

/* Rescata píxeles del cuerpo en sombra dentro de la proyección T3.
 * Estima su propio fondo (mediana de bordes izquierdo/derecho/superior) y su
 * MAD; usa un umbral RGB rebajado y cromaticidad normalizada (invariante a la
 * caída de luz). Solo incorpora píxeles dentro de la silueta T3, por encima
 * de los tobillos, 8-conexos a la máscara existente y a <=6 px por pasada.
 * No modifica build_mask. Devuelve cuántos píxeles añadió. */
static int reticula_rescue_shadow_body(uint8_t *mask, const uint8_t *t3mask,
                                       const uint8_t *rgba, int w, int h,
                                       const float joints[MOTOR_T3_NJOINTS][2]) {
    if (!mask || !t3mask || !rgba || w <= 8 || h <= 8) return 0;

    int n_edge = 0;
    size_t max_edge = (size_t)(2 * h + w);
    uint8_t *er = (uint8_t *)malloc(max_edge);
    uint8_t *eg = (uint8_t *)malloc(max_edge);
    uint8_t *eb = (uint8_t *)malloc(max_edge);
    float *ed = (float *)malloc(max_edge * sizeof(float));
    if (!er || !eg || !eb || !ed) {
        free(er); free(eg); free(eb); free(ed);
        return 0;
    }
    for (int y = 0; y < h; ++y) {
        for (int k = 0; k < 2; ++k) {
            int x = (k == 0) ? 0 : w - 1;
            size_t o = ((size_t)y * (size_t)w + (size_t)x) * 4u;
            er[n_edge] = rgba[o + 0];
            eg[n_edge] = rgba[o + 1];
            eb[n_edge] = rgba[o + 2];
            ++n_edge;
        }
    }
    for (int x = 1; x < w - 1; ++x) {
        size_t o = (size_t)x * 4u;
        er[n_edge] = rgba[o + 0];
        eg[n_edge] = rgba[o + 1];
        eb[n_edge] = rgba[o + 2];
        ++n_edge;
    }
    float bg_r = (float)reticula_median_u8(er, n_edge);
    float bg_g = (float)reticula_median_u8(eg, n_edge);
    float bg_b = (float)reticula_median_u8(eb, n_edge);
    for (int i = 0; i < n_edge; ++i) {
        float dr = (float)er[i] - bg_r;
        float dg = (float)eg[i] - bg_g;
        float db = (float)eb[i] - bg_b;
        ed[i] = sqrtf(dr * dr + dg * dg + db * db);
    }
    float mad = reticula_median_f32(ed, n_edge);
    free(er); free(eg); free(eb); free(ed);

    /* Un fondo perfectamente uniforme es el de los renders sintéticos; no se
     * toca. La foto real tiene MAD > 0,5 y sí entra. */
    if (mad < 0.5f) return 0;

    int y_limit = h - 1;
    if (joints) {
        float y_max_j = -1.0f;
        for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
            if (isfinite(joints[j][1]) && joints[j][1] > y_max_j)
                y_max_j = joints[j][1];
        }
        if (y_max_j > 0.0f && (int)y_max_j < y_limit) y_limit = (int)y_max_j;
    }
    if (y_limit < 0) return 0;
    if (y_limit >= h) y_limit = h - 1;

    float bg_sum = bg_r + bg_g + bg_b + 24.0f;
    float bg_rn = bg_r / bg_sum;
    float bg_gn = bg_g / bg_sum;
    float thr_base = fmaxf(28.0f, 3.2f * mad);
    float thr_shadow = fmaxf(15.0f, 0.56f * thr_base);

    size_t np = (size_t)w * (size_t)h;
    uint8_t *cand = (uint8_t *)calloc(np, 1);
    uint8_t *depth = (uint8_t *)malloc(np);
    int *q = (int *)malloc(np * sizeof(int));
    if (!cand || !depth || !q) {
        free(cand); free(depth); free(q);
        return 0;
    }
    memset(depth, 0xFF, np);

    int head = 0, tail = 0;
    for (int y = 0; y <= y_limit; ++y) {
        for (int x = 0; x < w; ++x) {
            size_t idx = (size_t)y * (size_t)w + (size_t)x;
            if (mask[idx]) {
                q[tail++] = (int)idx;
                depth[idx] = 0;
                continue;
            }
            /* Solo dentro de la silueta T3: no se añade un halo fuera de ella. */
            if (!t3mask[idx]) continue;
            size_t o = idx * 4u;
            float pr = (float)rgba[o + 0];
            float pg = (float)rgba[o + 1];
            float pb = (float)rgba[o + 2];
            float dr = pr - bg_r, dg = pg - bg_g, db = pb - bg_b;
            float d_rgb = sqrtf(dr * dr + dg * dg + db * db);
            float p_sum = pr + pg + pb + 24.0f;
            float d_chr = hypotf((pr / p_sum) - bg_rn,
                                 (pg / p_sum) - bg_gn);
            if (d_rgb > thr_shadow || (d_rgb > 13.0f && d_chr > 0.042f))
                cand[idx] = 1;
        }
    }

    int added = 0;
    const int max_grow = 6;
    while (head < tail) {
        int cur = q[head++];
        int cx = cur % w;
        int cy = cur / w;
        int dcur = (int)depth[cur];
        if (dcur >= max_grow) continue;
        for (int dy = -1; dy <= 1; ++dy) {
            int ny = cy + dy;
            if (ny < 0 || ny > y_limit) continue;
            for (int dx = -1; dx <= 1; ++dx) {
                if (dx == 0 && dy == 0) continue;
                int nx = cx + dx;
                if (nx < 0 || nx >= w) continue;
                size_t nidx = (size_t)ny * (size_t)w + (size_t)nx;
                if (cand[nidx] && !mask[nidx]) {
                    mask[nidx] = 1;
                    cand[nidx] = 0;
                    depth[nidx] = (uint8_t)(dcur + 1);
                    q[tail++] = (int)nidx;
                    ++added;
                }
            }
        }
    }
    free(cand);
    free(depth);
    free(q);
    return added;
}

/* Conserva la componente conectada principal tras la poda de sombra. */
static void reticula_keep_largest_component(uint8_t *mask, int w, int h) {
    if (!mask || w <= 0 || h <= 0) return;
    size_t n = (size_t)w * (size_t)h;
    int *lab = (int *)malloc(n * sizeof(int));
    int *q = (int *)malloc(n * sizeof(int));
    if (!lab || !q) { free(lab); free(q); return; }
    for (size_t i = 0; i < n; ++i) lab[i] = -1;
    int best_lab = -1; long best_area = -1; int ncomp = 0;
    for (int s = 0; s < (int)n; ++s) {
        if (!mask[s] || lab[s] >= 0) continue;
        int qh = 0, qt = 0; q[qt++] = s; lab[s] = ncomp; long area = 0;
        while (qh < qt) {
            int v = q[qh++]; area++; int x = v % w, y = v / w;
            if (x > 0 && mask[v-1] && lab[v-1] < 0) { lab[v-1] = ncomp; q[qt++] = v-1; }
            if (x + 1 < w && mask[v+1] && lab[v+1] < 0) { lab[v+1] = ncomp; q[qt++] = v+1; }
            if (y > 0 && mask[v-w] && lab[v-w] < 0) { lab[v-w] = ncomp; q[qt++] = v-w; }
            if (y + 1 < h && mask[v+w] && lab[v+w] < 0) { lab[v+w] = ncomp; q[qt++] = v+w; }
        }
        if (area > best_area) { best_area = area; best_lab = ncomp; }
        ncomp++;
    }
    if (best_lab >= 0) for (size_t i = 0; i < n; ++i) if (lab[i] != best_lab) mask[i] = 0;
    free(lab); free(q);
}
/* Rejilla convexa de 4 puntos + clasificacion en 17 secciones (mismo criterio
   geometrico del registro de secciones). joints: [15][2] px. */
static int hull4(const float j[MOTOR_T3_NJOINTS][2], float hx[4], float hy[4]) {
    float x[4] = { j[3][0], j[4][0], j[10][0], j[9][0] };
    float y[4] = { j[3][1], j[4][1], j[10][1], j[9][1] };
    for (int i = 0; i < 4; i++) {
        for (int k = i + 1; k < 4; k++) {
            if (x[k] < x[i] || (x[k] == x[i] && y[k] < y[i])) {
                float tx = x[i]; x[i] = x[k]; x[k] = tx;
                float ty = y[i]; y[i] = y[k]; y[k] = ty;
            }
        }
    }
    int n = 0;
    float Hx[8], Hy[8];
    for (int i = 0; i < 4; i++) {
        while (n >= 2 && (Hx[n - 1] - Hx[n - 2]) * (y[i] - Hy[n - 2])
                       - (Hy[n - 1] - Hy[n - 2]) * (x[i] - Hx[n - 2]) <= 0.0f) n--;
        Hx[n] = x[i]; Hy[n] = y[i]; n++;
    }
    int lower = n;
    for (int i = 2; i >= 0; i--) {
        while (n > lower && (Hx[n - 1] - Hx[n - 2]) * (y[i] - Hy[n - 2])
                          - (Hy[n - 1] - Hy[n - 2]) * (x[i] - Hx[n - 2]) <= 0.0f) n--;
        Hx[n] = x[i]; Hy[n] = y[i]; n++;
    }
    if (n > 0) n--;
    if (n > 4) n = 4;
    for (int i = 0; i < n; i++) { hx[i] = Hx[i]; hy[i] = Hy[i]; }
    return n;
}

static inline float seg_dist(float px, float py, float ax, float ay, float bx, float by) {
    float vx = bx - ax, vy = by - ay;
    float l2 = vx * vx + vy * vy;
    float t = (l2 > 1e-12f) ? ((px - ax) * vx + (py - ay) * vy) / l2 : 0.0f;
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    float dx = px - (ax + t * vx), dy = py - (ay + t * vy);
    return sqrtf(dx * dx + dy * dy);
}

static int section_of(float px, float py, const float j[MOTOR_T3_NJOINTS][2]) {
    int nh;
    float hx[4], hy[4];
    nh = hull4(j, hx, hy);

    float shx = 0.5f * (j[3][0] + j[4][0]), shy = 0.5f * (j[3][1] + j[4][1]);
    float hix = 0.5f * (j[9][0] + j[10][0]), hiy = 0.5f * (j[9][1] + j[10][1]);
    float ax = hix - shx, ay = hiy - shy;
    float l2 = ax * ax + ay * ay;
    float t = (l2 > 1e-9f) ? ((px - shx) * ax + (py - shy) * ay) / l2 : 0.0f;

    int inside = (nh >= 3);
    for (int i = 0; i < nh && inside; i++) {
        int k = (i + 1) % nh;
        float cr = (hx[k] - hx[i]) * (py - hy[i]) - (hy[k] - hy[i]) * (px - hx[i]);
        if (cr < -1e-4f) inside = 0;
    }
    if (inside && t > 0.08f && t < 1.08f) {
        return (t < 0.40f) ? 2 : (t < 0.72f ? 3 : 4);
    }

    float handlx = j[7][0] + 0.55f * (j[7][0] - j[5][0]);
    float handly = j[7][1] + 0.55f * (j[7][1] - j[5][1]);
    float handrx = j[8][0] + 0.55f * (j[8][0] - j[6][0]);
    float handry = j[8][1] + 0.55f * (j[8][1] - j[6][1]);
    float footlx = j[13][0] + 0.85f * (j[13][0] - j[11][0]);
    float footly = j[13][1] + 0.85f * (j[13][1] - j[11][1]);
    float footrx = j[14][0] + 0.85f * (j[14][0] - j[12][0]);
    float footry = j[14][1] + 0.85f * (j[14][1] - j[12][1]);

    float sx = j[4][0] - j[3][0], sy = j[4][1] - j[3][1];
    float S = sqrtf(sx * sx + sy * sy);
    if (S < 1e-6f) S = 1.0f;

    struct Seg { int sec; float ax, ay, bx, by, rad; } segs[14] = {
        {  0, j[0][0],  j[0][1],  j[1][0],  j[1][1],  0.26f },
        {  1, j[2][0],  j[2][1],  shx,      shy,      0.12f },
        {  5, j[3][0],  j[3][1],  j[5][0],  j[5][1],  0.16f },
        {  7, j[5][0],  j[5][1],  j[7][0],  j[7][1],  0.12f },
        {  9, j[7][0],  j[7][1],  handlx,   handly,   0.09f },
        {  6, j[4][0],  j[4][1],  j[6][0],  j[6][1],  0.16f },
        {  8, j[6][0],  j[6][1],  j[8][0],  j[8][1],  0.12f },
        { 10, j[8][0],  j[8][1],  handrx,   handry,   0.09f },
        { 11, j[9][0],  j[9][1],  j[11][0], j[11][1], 0.22f },
        { 13, j[11][0], j[11][1], j[13][0], j[13][1], 0.15f },
        { 15, j[13][0], j[13][1], footlx,   footly,   0.10f },
        { 12, j[10][0], j[10][1], j[12][0], j[12][1], 0.22f },
        { 14, j[12][0], j[12][1], j[14][0], j[14][1], 0.15f },
        { 16, j[14][0], j[14][1], footrx,   footry,   0.10f }
    };

    int best = 0;
    float bs = 1e30f;
    for (int i = 0; i < 14; i++) {
        float d = seg_dist(px, py, segs[i].ax, segs[i].ay, segs[i].bx, segs[i].by) / (segs[i].rad * S);
        if (d < bs) { bs = d; best = segs[i].sec; }
    }
    return best;
}

int motor_reticula_section_of(float px, float py, const float joints_px[MOTOR_T3_NJOINTS][2]) {
    if (!joints_px) return 0;
    return section_of(px, py, joints_px);
}

/* Rellena triangulos T3 frontales en trimap/depth/px de trabajo. */
static int raster_t3(const MotorT3 *m, const MotorT3Pose *pose,
                     float **t3px_out, float **body_out,
                     int32_t **trimap_out, uint8_t **t3mask_out,
                     float **depth_out, int w, int h) {
    if (!m || !pose) return 0;
    size_t nb = (size_t)m->n_kept;
    size_t n = (size_t)w * (size_t)h;
    float *body = (float *)malloc(nb * 3 * sizeof(float));
    float *px = (float *)malloc(nb * 2 * sizeof(float));
    int32_t *trimap = (int32_t *)malloc(n * sizeof(int32_t));
    uint8_t *t3mask = (uint8_t *)calloc(n, 1);
    float *depth = (float *)malloc(n * sizeof(float));
    if (!body || !px || !trimap || !t3mask || !depth) {
        free(body); free(px); free(trimap); free(t3mask); free(depth);
        return 0;
    }
    if (!m->tris || !m->body_index) {
        free(body); free(px); free(trimap); free(t3mask); free(depth);
        return 0;
    }
    if (!motor_t3_eval_kept_pose(m, pose, NULL, body)) {
        free(body); free(px); free(trimap); free(t3mask); free(depth);
        return 0;
    }
    for (size_t i = 0; i < nb; i++) {
        motor_t3_pose_project(pose, body[i * 3 + 0], body[i * 3 + 1], body[i * 3 + 2],
                              &px[i * 2 + 0], &px[i * 2 + 1]);
    }
    for (size_t i = 0; i < n; i++) { trimap[i] = -1; depth[i] = 1e30f; }

    double fwd[3] = { 0.0, 1.0, 0.0 };
    if (pose->cam_3d) {
        fwd[0] = pose->cam_forward[0];
        fwd[1] = pose->cam_forward[1];
        fwd[2] = pose->cam_forward[2];
    }
    double fn = sqrt(fwd[0] * fwd[0] + fwd[1] * fwd[1] + fwd[2] * fwd[2]);
    if (fn < 0.5) {
        free(body); free(px); free(trimap); free(t3mask); free(depth);
        return 0;
    }

    /* Factor de escala subpixel (16x) para edge functions en enteros exactos */
    const double SUB = 16.0;
    for (uint32_t ti = 0; ti < m->n_tris; ti++) {
        size_t tb = (size_t)ti * 3u;
        uint32_t u0 = (uint32_t)m->tris[tb + 0];
        uint32_t u1 = (uint32_t)m->tris[tb + 1];
        uint32_t u2 = (uint32_t)m->tris[tb + 2];
        if (u0 >= m->n_verts || u1 >= m->n_verts || u2 >= m->n_verts) continue;
        int32_t a0 = m->body_index[u0];
        int32_t a1 = m->body_index[u1];
        int32_t a2 = m->body_index[u2];
        if (a0 < 0 || (uint32_t)a0 >= m->n_kept ||
            a1 < 0 || (uint32_t)a1 >= m->n_kept ||
            a2 < 0 || (uint32_t)a2 >= m->n_kept) continue;

        const float *v0 = body + (size_t)a0 * 3;
        const float *v1 = body + (size_t)a1 * 3;
        const float *v2 = body + (size_t)a2 * 3;
        double e1x = v1[0] - v0[0], e1y = v1[1] - v0[1], e1z = v1[2] - v0[2];
        double e2x = v2[0] - v0[0], e2y = v2[1] - v0[1], e2z = v2[2] - v0[2];
        double nx = e1y * e2z - e1z * e2y;
        double ny = e1z * e2x - e1x * e2z;
        double nz = e1x * e2y - e1y * e2x;
        /* La cara frontal mira contra la dirección de avance de la cámara.
         * En 2D fwd={0,1,0} y equivale al criterio frontal anterior. */
        if (nx * fwd[0] + ny * fwd[1] + nz * fwd[2] >= 0.0) continue;

        double x0 = px[(size_t)a0 * 2 + 0], y0 = px[(size_t)a0 * 2 + 1];
        double x1 = px[(size_t)a1 * 2 + 0], y1 = px[(size_t)a1 * 2 + 1];
        double x2 = px[(size_t)a2 * 2 + 0], y2 = px[(size_t)a2 * 2 + 1];

        int bx0 = (int)floor(fmin(x0, fmin(x1, x2)));
        int bx1 = (int)ceil (fmax(x0, fmax(x1, x2)));
        int by0 = (int)floor(fmin(y0, fmin(y1, y2)));
        int by1 = (int)ceil (fmax(y0, fmax(y1, y2)));
        if (bx0 < 0) bx0 = 0;
        if (by0 < 0) by0 = 0;
        if (bx1 >= w) bx1 = w - 1;
        if (by1 >= h) by1 = h - 1;
        if (bx1 < bx0 || by1 < by0) continue;

        int64_t ix0 = (int64_t)llround(x0 * SUB), iy0 = (int64_t)llround(y0 * SUB);
        int64_t ix1 = (int64_t)llround(x1 * SUB), iy1 = (int64_t)llround(y1 * SUB);
        int64_t ix2 = (int64_t)llround(x2 * SUB), iy2 = (int64_t)llround(y2 * SUB);

        int64_t area = (ix1 - ix0) * (iy2 - iy0) - (iy1 - iy0) * (ix2 - ix0);
        if (area == 0) continue;
        double inv_area = 1.0 / (double)area;

        /* Pasos incrementales por pixel (+16 en subpixeles) */
        int64_t A01 = (iy0 - iy1) * 16, B01 = (ix1 - ix0) * 16;
        int64_t A12 = (iy1 - iy2) * 16, B12 = (ix2 - ix1) * 16;
        int64_t A20 = (iy2 - iy0) * 16, B20 = (ix0 - ix2) * 16;

        int64_t px_start = (int64_t)bx0 * 16 + 8;
        int64_t py_start = (int64_t)by0 * 16 + 8;

        int64_t w0_row = (ix2 - ix1) * (py_start - iy1) - (iy2 - iy1) * (px_start - ix1);
        int64_t w1_row = (ix0 - ix2) * (py_start - iy2) - (iy0 - iy2) * (px_start - ix2);
        int64_t w2_row = (ix1 - ix0) * (py_start - iy0) - (iy1 - iy0) * (px_start - ix0);

        float d0 = (float)(v0[0] * fwd[0] + v0[1] * fwd[1] + v0[2] * fwd[2]);
        float d1 = (float)(v1[0] * fwd[0] + v1[1] * fwd[1] + v1[2] * fwd[2]);
        float d2 = (float)(v2[0] * fwd[0] + v2[1] * fwd[1] + v2[2] * fwd[2]);
        float d10 = d1 - d0, d20 = d2 - d0;

        for (int y = by0; y <= by1; y++) {
            int64_t ew0 = w0_row;
            int64_t ew1 = w1_row;
            int64_t ew2 = w2_row;
            size_t row_off = (size_t)y * (size_t)w;
            for (int x = bx0; x <= bx1; x++) {
                int inside = (area > 0)
                    ? (ew0 >= 0 && ew1 >= 0 && ew2 >= 0)
                    : (ew0 <= 0 && ew1 <= 0 && ew2 <= 0);
                if (inside) {
                    double w1 = (double)ew1 * inv_area;
                    double w2 = (double)ew2 * inv_area;
                    float d = d0 + (float)w1 * d10 + (float)w2 * d20;
                    size_t idx = row_off + (size_t)x;
                    if (d < depth[idx]) {
                        depth[idx] = d;
                        trimap[idx] = (int32_t)ti;
                        t3mask[idx] = 1;
                    }
                }
                ew0 += A12;
                ew1 += A20;
                ew2 += A01;
            }
            w0_row += B12;
            w1_row += B20;
            w2_row += B01;
        }
    }

    *t3px_out = px;
    *body_out = body;
    *trimap_out = trimap;
    *t3mask_out = t3mask;
    *depth_out = depth;
    return 1;
}

static int add_pair(MotorReticula *r, const MotorPair *p) {
    if (r->n_pairs == r->cap_pairs) {
        int nc = r->cap_pairs ? r->cap_pairs * 2 : 1024;
        MotorPair *np = (MotorPair *)realloc(r->pairs, (size_t)nc * sizeof(MotorPair));
        if (!np) return 0;
        r->pairs = np;
        r->cap_pairs = nc;
    }
    r->pairs[r->n_pairs++] = *p;
    return 1;
}

static inline float dist_px(float ax, float ay, float bx, float by) {
    float dx = ax - bx, dy = ay - by;
    return sqrtf(dx * dx + dy * dy);
}

static int nearest_pixel(const IList *l, float x, float y,
                         float *ox, float *oy, float *err) {
    if (l->n == 0) return 0;
    float bd = 1e30f;
    int bi = 0;
    for (int i = 0; i < l->n; i++) {
        float dx = x - ((float)l->v[i].x + 0.5f);
        float dy = y - ((float)l->v[i].y + 0.5f);
        float d = dx * dx + dy * dy;
        if (d < bd) { bd = d; bi = i; }
    }
    *ox = (float)l->v[bi].x + 0.5f;
    *oy = (float)l->v[bi].y + 0.5f;
    *err = sqrtf(bd);
    return 1;
}

static void barycentric_2d(float px, float py,
                           float x0, float y0, float x1, float y1, float x2, float y2,
                           float *w0, float *w1, float *w2) {
    double den = (double)(y1 - y2) * (double)(x0 - x2) + (double)(x2 - x1) * (double)(y0 - y2);
    if (fabs(den) < 1e-9) {
        *w0 = 1.0f / 3.0f; *w1 = 1.0f / 3.0f; *w2 = 1.0f / 3.0f;
        return;
    }
    double a = ((double)(y1 - y2) * (double)(px - x2) + (double)(x2 - x1) * (double)(py - y2)) / den;
    double b = ((double)(y2 - y0) * (double)(px - x2) + (double)(x0 - x2) * (double)(py - y2)) / den;
    double c = 1.0 - a - b;
    *w0 = (float)a;
    *w1 = (float)b;
    *w2 = (float)c;
}

void motor_reticula_free(MotorReticula *r) {
    if (!r) return;
    free(r->mask);
    free(r->obs_vx);
    free(r->obs_vy);
    free(r->obs_tris);
    free(r->obs_t_section);
    free(r->obs_v_section);
    free(r->obs_v_outer);
    free(r->obs_v_covered);
    free(r->obs_v_surf_err);
    free(r->obs_v_t3_gap);
    free(r->pairs);
    memset(r, 0, sizeof(*r));
}

int motor_reticula_quality_ok(const MotorReticula *r, char *reason, int reason_cap) {
    if (!r || r->n_obs_verts <= 0 || !r->obs_v_covered) {
        if (reason && reason_cap > 0) snprintf(reason, (size_t)reason_cap, "sin_reticula");
        return 0;
    }
    if (r->obs_covered_ratio < MOTOR_RETICULA_MIN_COVERAGE) {
        if (reason && reason_cap > 0)
            snprintf(reason, (size_t)reason_cap, "cobertura_baja (%.1f %% < %.1f %%)",
                     100.0 * (double)r->obs_covered_ratio,
                     100.0 * (double)MOTOR_RETICULA_MIN_COVERAGE);
        return 0;
    }
    if (r->mask_iou < MOTOR_RETICULA_MIN_IOU) {
        if (reason && reason_cap > 0)
            snprintf(reason, (size_t)reason_cap, "iou_silueta_bajo (%.3f < %.3f)",
                     (double)r->mask_iou, (double)MOTOR_RETICULA_MIN_IOU);
        return 0;
    }
    if (reason && reason_cap > 0) reason[0] = '\0';
    return 1;
}

/* Construye toda la reticula observada y las correspondencias.
   PENDIENTE: la pose debe venir con la escala de la imagen (w, h): si se cambia
   el lado de trabajo hay que escalar cam_c / cam_t antes de llamar (lo hace
   motor_reticula_app). Los pares tipo 4 ya llevan vecino T3 y distancia. */
int motor_reticula_build(MotorReticula *r,
                         const uint8_t *rgba, int w, int h,
                         const float joints_px[MOTOR_T3_NJOINTS][2],
                         const MotorT3 *m,
                         const MotorT3Pose *pose,
                         const MotorRegistroReticula *reg) {
    if (!r || !rgba || !joints_px || !m || !pose || w <= 4 || h <= 4) return 0;
    motor_reticula_free(r);
    r->w = w;
    r->h = h;
    double fwd[3] = {0.0, 1.0, 0.0};
    uint8_t view_allow = 0, view_forbid = 0;
    int view_id = MRET_CAM_NONE;
    int filtro_direccional = 0;
    if (m && pose && reg && reg->loaded && reg->view_mask &&
        reg->n_nodes == m->n_kept && reticula_camara_forward(pose, fwd) &&
        reticula_view_masks(fwd, &view_allow, &view_forbid, &view_id)) {
        filtro_direccional = 1;
    }
    r->view_filter_active = filtro_direccional;
    r->view_id = view_id;
    r->view_allow_mask = view_allow;
    r->view_forbid_mask = view_forbid;
    r->occluded_side = ret_detect_occluded_side(pose);
    r->inferred_by_sym = (r->occluded_side != 0);

    r->mask = build_mask(rgba, w, h, joints_px, &r->mask_pixels);
    if (!r->mask || r->mask_pixels < 16) { motor_reticula_free(r); return 0; }
    r->shadow_rescued = 0;
    reticula_prune_floor_shadow(r->mask, w, h, joints_px, &r->mask_pixels);
    reticula_keep_largest_component(r->mask, w, h);
    { int npx = 0; for (size_t i = 0; i < (size_t)w * (size_t)h; ++i) if (r->mask[i]) npx++; r->mask_pixels = npx; }

    /* Rescate de sombra: solo en imágenes opacas (fotos reales). La silueta T3
     * se renderiza aquí para acotar espacialmente el rescate antes de extraer
     * el contorno observado; build_mask no se modifica. */
    if (!reticula_has_alpha(rgba, w, h)) {
        uint8_t *t3rescue = (uint8_t *)malloc((size_t)w * (size_t)h);
        if (t3rescue &&
            motor_t3_render_silhouette(m, pose, w, h, t3rescue, NULL)) {
            size_t inter = 0, uni = 0;
            size_t np = (size_t)w * (size_t)h;
            for (size_t i = 0; i < np; ++i) {
                if (r->mask[i] && t3rescue[i]) ++inter;
                if (r->mask[i] || t3rescue[i]) ++uni;
            }
            float iou_pre = uni ? (float)((double)inter / (double)uni) : 0.0f;
            /* No se rescata con una alineación T3 aún pobre: el interior de T3
             * contiene demasiado fondo y tumbaría la cobertura del motor. */
            if (iou_pre >= 0.72f && iou_pre < MOTOR_RETICULA_MIN_IOU) {
                int added = 0;
                /* Varias pasadas con el mismo criterio: cada una solo puede
                 * avanzar 6 px desde la máscara ya rescatada. La T3 y la
                 * puerta de alineación no cambian. */
                for (int pass = 0; pass < MOTOR_RETICULA_SHADOW_PASSES; ++pass) {
                    int n = reticula_rescue_shadow_body(r->mask, t3rescue, rgba,
                                                        w, h, joints_px);
                    if (n <= 0) break;
                    added += n;
                    reticula_prune_floor_shadow(r->mask, w, h, joints_px,
                                                &r->mask_pixels);
                    reticula_keep_largest_component(r->mask, w, h);
                    int npx = 0;
                    for (size_t i = 0; i < (size_t)w * (size_t)h; ++i)
                        if (r->mask[i]) npx++;
                    r->mask_pixels = npx;
                }
                r->shadow_rescued = added;
            }
        }
        free(t3rescue);
    }

    uint8_t *outside = outside_region(r->mask, w, h);
    if (!outside) { motor_reticula_free(r); return 0; }

    IList obs_edge = { 0 }, obs_outer = { 0 };
    if (!collect_boundary(r->mask, outside, w, h, 0, &obs_edge) ||
        !collect_boundary(r->mask, outside, w, h, 1, &obs_outer)) {
        free(obs_edge.v); free(obs_outer.v); free(outside);
        motor_reticula_free(r);
        return 0;
    }

    int side = (w < h) ? w : h;
    int bstep = side / 120;
    if (bstep < 3) bstep = 3;
    int gstep = side / 32;
    if (gstep < 10) gstep = 10;

    int max_pts = obs_edge.n / bstep + (w / gstep + 2) * (h / gstep + 2) + MOTOR_T3_NJOINTS + 16;
    double *px = (double *)malloc((size_t)max_pts * sizeof(double));
    double *py = (double *)malloc((size_t)max_pts * sizeof(double));
    uint8_t *is_outer = (uint8_t *)calloc((size_t)max_pts, 1);
    if (!px || !py || !is_outer) {
        free(px); free(py); free(is_outer);
        free(obs_edge.v); free(obs_outer.v); free(outside);
        motor_reticula_free(r);
        return 0;
    }

    /* 1. Contorno observado (exterior e interior de huecos) */
    int nv = 0;
    for (int i = 0; i < obs_edge.n && nv < max_pts; i += bstep) {
        int x = obs_edge.v[i].x, y = obs_edge.v[i].y;
        px[nv] = (double)x + 0.5;
        py[nv] = (double)y + 0.5;
        int out = (x == 0 || y == 0 || x == w - 1 || y == h - 1);
        if (!out) {
            int k = y * w + x;
            if (outside[k - 1] || outside[k + 1] || outside[k - w] || outside[k + w]) out = 1;
        }
        is_outer[nv] = (uint8_t)out;
        nv++;
    }
    /* 2. Rejilla interior */
    for (int y = gstep / 2; y < h; y += gstep) {
        for (int x = gstep / 2; x < w; x += gstep) {
            if (!r->mask[y * w + x]) continue;
            double vx = (double)x + 0.5, vy = (double)y + 0.5;
            int dup = 0;
            for (int k = 0; k < nv; k++) {
                double dx = px[k] - vx, dy = py[k] - vy;
                if (dx * dx + dy * dy < 0.25 * (double)gstep * (double)gstep) { dup = 1; break; }
            }
            if (!dup && nv < max_pts) {
                px[nv] = vx; py[nv] = vy; is_outer[nv] = 0; nv++;
            }
        }
    }
    /* 3. Articulaciones manuales dentro de la mascara */
    for (int j = 0; j < MOTOR_T3_NJOINTS; j++) {
        double vx = (double)joints_px[j][0], vy = (double)joints_px[j][1];
        int xi = (int)floor(vx), yi = (int)floor(vy);
        if (xi < 0 || xi >= w || yi < 0 || yi >= h) continue;
        if (!r->mask[yi * w + xi]) continue;
        int dup = 0;
        for (int k = 0; k < nv; k++) {
            double dx = px[k] - vx, dy = py[k] - vy;
            if (dx * dx + dy * dy < 4.0) { dup = 1; break; }
        }
        if (!dup && nv < max_pts) {
            px[nv] = vx; py[nv] = vy; is_outer[nv] = 0; nv++;
        }
    }

    int32_t *raw_tris = NULL;
    int raw_nt = 0;
    if (!delaunay(px, py, nv, &raw_tris, &raw_nt)) {
        free(px); free(py); free(is_outer);
        free(obs_edge.v); free(obs_outer.v); free(outside);
        motor_reticula_free(r);
        return 0;
    }

    /* Filtrado de triangulos fuera de la mascara */
    int32_t *ft = (int32_t *)malloc((size_t)(raw_nt > 0 ? raw_nt : 1) * 3 * sizeof(int32_t));
    int *tsec = (int *)malloc((size_t)(raw_nt > 0 ? raw_nt : 1) * sizeof(int));
    if (!ft || !tsec) {
        free(ft); free(tsec); free(raw_tris);
        free(px); free(py); free(is_outer);
        free(obs_edge.v); free(obs_outer.v); free(outside);
        motor_reticula_free(r);
        return 0;
    }
    int nt = 0;
    for (int t = 0; t < raw_nt; t++) {
        int a = raw_tris[t * 3 + 0], b = raw_tris[t * 3 + 1], c = raw_tris[t * 3 + 2];
        if (a < 0 || b < 0 || c < 0 || a >= nv || b >= nv || c >= nv) continue;
        double cx = (px[a] + px[b] + px[c]) / 3.0;
        double cy = (py[a] + py[b] + py[c]) / 3.0;
        int xi = (int)floor(cx), yi = (int)floor(cy);
        if (xi < 0 || xi >= w || yi < 0 || yi >= h) continue;
        if (!r->mask[(size_t)yi * (size_t)w + (size_t)xi]) continue;
        double m01x = 0.5 * (px[a] + px[b]), m01y = 0.5 * (py[a] + py[b]);
        double m12x = 0.5 * (px[b] + px[c]), m12y = 0.5 * (py[b] + py[c]);
        double m20x = 0.5 * (px[c] + px[a]), m20y = 0.5 * (py[c] + py[a]);
        int x01 = (int)floor(m01x), y01 = (int)floor(m01y);
        int x12 = (int)floor(m12x), y12 = (int)floor(m12y);
        int x20 = (int)floor(m20x), y20 = (int)floor(m20y);
        if (x01 < 0 || x01 >= w || y01 < 0 || y01 >= h ||
            x12 < 0 || x12 >= w || y12 < 0 || y12 >= h ||
            x20 < 0 || x20 >= w || y20 < 0 || y20 >= h) continue;
        if (!r->mask[(size_t)y01 * (size_t)w + (size_t)x01]) continue;
        if (!r->mask[(size_t)y12 * (size_t)w + (size_t)x12]) continue;
        if (!r->mask[(size_t)y20 * (size_t)w + (size_t)x20]) continue;
        ft[nt * 3 + 0] = a;
        ft[nt * 3 + 1] = b;
        ft[nt * 3 + 2] = c;
        tsec[nt] = section_of((float)cx, (float)cy, joints_px);
        nt++;
    }
    free(raw_tris);
    raw_tris = NULL;

    int ok = 0;
    float *t3px = NULL, *body = NULL, *depth = NULL;
    float *vn_pose = NULL, *tn_pose = NULL;
    int32_t *trimap = NULL;
    uint8_t *t3mask = NULL, *out3 = NULL, *t3omap = NULL, *t3sil = NULL;
    int32_t *pix2vert = NULL;
    IList t3_outer = { 0 }, t3_any = { 0 }, t3_v_seeds = { 0 };
    float *t3_dist2 = NULL, *v_dist2 = NULL;
    int32_t *t3_src = NULL, *v_src = NULL;
    int32_t *t3bverts = NULL, *t3_inframe = NULL;
    int n_inframe = 0, ntb = 0;

    if (nt <= 0 || m->n_kept == 0) goto done;

    r->n_obs_verts = nv;
    r->n_obs_tris = nt;
    r->obs_vx = (float *)malloc((size_t)nv * sizeof(float));
    r->obs_vy = (float *)malloc((size_t)nv * sizeof(float));
    r->obs_v_section = (int *)malloc((size_t)nv * sizeof(int));
    r->obs_v_outer = (uint8_t *)malloc((size_t)nv * sizeof(uint8_t));
    r->obs_v_covered = (uint8_t *)calloc((size_t)nv, 1);
    r->obs_v_surf_err = (float *)calloc((size_t)nv, sizeof(float));
    r->obs_v_t3_gap = (float *)calloc((size_t)nv, sizeof(float));
    if (!r->obs_vx || !r->obs_vy || !r->obs_v_section || !r->obs_v_outer ||
        !r->obs_v_covered || !r->obs_v_surf_err || !r->obs_v_t3_gap) goto done;
    for (int i = 0; i < nv; i++) {
        r->obs_vx[i] = (float)px[i];
        r->obs_vy[i] = (float)py[i];
        r->obs_v_section[i] = section_of((float)px[i], (float)py[i], joints_px);
        r->obs_v_outer[i] = is_outer[i];
    }
    r->obs_tris = ft;
    r->obs_t_section = tsec;
    ft = NULL;
    tsec = NULL;

    if (!raster_t3(m, pose, &t3px, &body, &trimap, &t3mask, &depth, w, h)) goto done;
    if (filtro_direccional && !reticula_normales_pose(m, body, &vn_pose, &tn_pose)) goto done;
    /* Silueta global del T3 para la puerta de forma: no depende del culling
     * frontal de raster_t3 ni de los triángulos seleccionados por la retícula. */
    t3sil = (uint8_t *)malloc((size_t)w * (size_t)h);
    if (!t3sil || !motor_t3_render_silhouette(m, pose, w, h, t3sil, NULL)) goto done;
    {
        size_t inter = 0, uni = 0;
        size_t np = (size_t)w * (size_t)h;
        for (size_t i = 0; i < np; ++i) {
            if (r->mask[i] && t3sil[i]) ++inter;
            if (r->mask[i] || t3sil[i]) ++uni;
        }
        r->mask_iou = uni ? (float)((double)inter / (double)uni) : 0.0f;
    }
    /* IoU diagnóstico sobre la silueta T3 sin los triángulos del lado oculto.
     * No cambia mask_iou ni las puertas: se conserva el IoU global bruto. */
    r->mask_iou_vis = r->mask_iou;
    if (r->occluded_side != 0) {
        uint8_t *skip_tri = reticula_build_skip_tri(reg, m, r->occluded_side);
        if (skip_tri) {
            uint8_t *t3sil_vis = (uint8_t *)malloc((size_t)w * (size_t)h);
            if (t3sil_vis &&
                motor_t3_render_silhouette_ex(m, pose, w, h, t3sil_vis, NULL, skip_tri)) {
                size_t inter_v = 0, uni_v = 0;
                size_t np = (size_t)w * (size_t)h;
                for (size_t i = 0; i < np; ++i) {
                    if (r->mask[i] && t3sil_vis[i]) ++inter_v;
                    if (r->mask[i] || t3sil_vis[i]) ++uni_v;
                }
                r->mask_iou_vis = uni_v ? (float)((double)inter_v / (double)uni_v) : 0.0f;
            }
            free(t3sil_vis);
            free(skip_tri);
        }
    }
    out3 = outside_region(t3mask, w, h);
    if (!out3) goto done;
    if (!collect_boundary(t3mask, out3, w, h, 1, &t3_outer) ||
        !collect_boundary(t3mask, out3, w, h, 0, &t3_any)) goto done;
    free(t3_any.v);
    t3_any.v = NULL;

    t3omap = (uint8_t *)calloc((size_t)w * (size_t)h, 1);
    if (!t3omap) goto done;
    for (int k = 0; k < t3_outer.n; k++)
        t3omap[(size_t)t3_outer.v[k].y * (size_t)w + (size_t)t3_outer.v[k].x] = 1;

    float t3j[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; j++)
        motor_t3_pose_project(pose, pose->joints[j][0], pose->joints[j][1], pose->joints[j][2],
                              &t3j[j][0], &t3j[j][1]);

    t3bverts = (int32_t *)malloc((size_t)m->n_kept * sizeof(int32_t));
    t3_inframe = (int32_t *)malloc((size_t)m->n_kept * sizeof(int32_t));
    if (!t3bverts || !t3_inframe) goto done;
    for (size_t i = 0; i < (size_t)m->n_kept; i++) {
        int xi = (int)floor(t3px[i * 2]), yi = (int)floor(t3px[i * 2 + 1]);
        if (xi < 0 || xi >= w || yi < 0 || yi >= h) continue;
        t3_inframe[n_inframe++] = (int32_t)i;
        int hit = 0;
        for (int dy = -1; dy <= 1 && !hit; dy++) for (int dx = -1; dx <= 1; dx++) {
            int x = xi + dx, y = yi + dy;
            if (x >= 0 && x < w && y >= 0 && y < h &&
                t3omap[(size_t)y * (size_t)w + (size_t)x]) { hit = 1; break; }
        }
        if (hit) t3bverts[ntb++] = (int32_t)i;
    }

    /* 0) 15 articulaciones observadas <-> 15 articulaciones T3 proyectadas. */
    double sum0 = 0.0; int n0 = 0;
    for (int j = 0; j < MOTOR_T3_NJOINTS; j++) {
        MotorPair p; memset(&p, 0, sizeof(p));
        p.type = 0; p.obs_idx = j; p.t3_idx = j;
        p.ox = joints_px[j][0]; p.oy = joints_px[j][1];
        p.tx = t3j[j][0]; p.ty = t3j[j][1];
        p.err_px = dist_px(p.ox, p.oy, p.tx, p.ty);
        p.w0 = 1.0f; p.w1 = 0.0f; p.w2 = 0.0f;
        p.section_obs = section_of(p.ox, p.oy, joints_px);
        p.section_t3 = section_of(p.tx, p.ty, t3j);
        if (!add_pair(r, &p)) goto done;
        sum0 += (double)p.err_px * (double)p.err_px; n0++;
    }
    r->err_joints_px = n0 ? (float)sqrt(sum0 / n0) : 0.0f;

    /* 1) contorno T3 -> contorno observado. El contorno exterior de la máscara
     * se traza ordenado (Moore) y se suaviza con Taubin antes de emparejar,
     * para que los pares type 1 no hereden el serrucho de 1-2 px del borde
     * segmentado. Si el trazado falla, se cae al píxel de obs_outer. */
    float *smx = NULL, *smy = NULL; int smn = 0;
    int sm_ok = reticula_trace_smooth_outer(r->mask, w, h, &smx, &smy, &smn);
    double sum1 = 0.0; int n1 = 0;
    for (int k = 0; k < ntb; k++) {
        int32_t i = t3bverts[k];
        if (filtro_direccional &&
            !reticula_nodo_permitido(reg, vn_pose, (uint32_t)i, fwd,
                                     view_allow, view_forbid)) continue;
        float qx, qy, err;
        if (!nearest_pixel(&obs_outer, t3px[(size_t)i * 2], t3px[(size_t)i * 2 + 1],
                           &qx, &qy, &err)) continue;
        MotorPair p; memset(&p, 0, sizeof(p));
        p.type = 1; p.obs_idx = -1; p.t3_idx = i;
        p.ox = qx; p.oy = qy;
        p.tx = t3px[(size_t)i * 2]; p.ty = t3px[(size_t)i * 2 + 1];
        p.err_px = err; p.w0 = 1.0f;
        if (sm_ok) {
            float sxq, syq, serr;
            if (nearest_on_polyline(smx, smy, smn, t3px[(size_t)i * 2],
                                    t3px[(size_t)i * 2 + 1], &sxq, &syq, &serr)) {
                p.sox = sxq; p.soy = syq; p.serr_px = serr; p.has_smooth = 1;
            }
        }
        p.section_obs = section_of(p.ox, p.oy, joints_px);
        p.section_t3 = section_of(p.tx, p.ty, t3j);
        if (!add_pair(r, &p)) { free(smx); free(smy); goto done; }
        sum1 += (double)err * (double)err; n1++;
    }
    free(smx);
    free(smy);
    r->err_t3_to_obs_px = n1 ? (float)sqrt(sum1 / n1) : 0.0f;

    /* 2) contorno observado -> contorno T3 (EDT si compensa). */
    int q_outer = 0;
    for (int i = 0; i < nv; i++) if (r->obs_v_outer[i]) q_outer++;
    int use_edt_c = ((long long)q_outer * (long long)t3_outer.n >
                     MRET_EDT_WORK_FACTOR * (long long)w * (long long)h);
    if (use_edt_c && build_edt_map(&t3_outer, w, h, &t3_dist2, &t3_src)) {
        r->edt_used_contour = 1; r->edt_ok = 1;
    }
    double sum2 = 0.0; int n2 = 0;
    for (int i = 0; i < nv; i++) {
        if (!r->obs_v_outer[i]) continue;
        float tx, ty, err;
        int used = 0;
        if (r->edt_used_contour) {
            int xi = (int)floor(r->obs_vx[i]), yi = (int)floor(r->obs_vy[i]);
            if (xi >= 0 && xi < w && yi >= 0 && yi < h) {
                int32_t s = t3_src[(size_t)yi * (size_t)w + (size_t)xi];
                if (s >= 0) {
                    tx = (float)(s % w) + 0.5f; ty = (float)(s / w) + 0.5f;
                    err = dist_px(r->obs_vx[i], r->obs_vy[i], tx, ty);
                    used = 1;
                }
            }
        }
        if (!used && !nearest_pixel(&t3_outer, r->obs_vx[i], r->obs_vy[i], &tx, &ty, &err)) continue;
        MotorPair p; memset(&p, 0, sizeof(p));
        p.type = 2; p.obs_idx = i; p.t3_idx = -1;
        p.ox = r->obs_vx[i]; p.oy = r->obs_vy[i]; p.tx = tx; p.ty = ty;
        p.err_px = err; p.w0 = 1.0f;
        p.section_obs = r->obs_v_section[i];
        p.section_t3 = section_of(tx, ty, t3j);
        if (!add_pair(r, &p)) goto done;
        sum2 += (double)err * (double)err; n2++;
    }
    r->err_obs_to_t3_px = n2 ? (float)sqrt(sum2 / n2) : 0.0f;
    free(t3_dist2); free(t3_src); t3_dist2 = NULL; t3_src = NULL;

    /* 3/4) superficie T3 visible o vértice T3 más cercano para cada observado. */
    int n_uncovered = 0;
    for (int i = 0; i < nv; i++) {
        int xi = (int)floor(r->obs_vx[i]), yi = (int)floor(r->obs_vy[i]);
        if (xi < 0 || xi >= w || yi < 0 || yi >= h ||
            !t3mask[(size_t)yi * (size_t)w + (size_t)xi]) n_uncovered++;
    }
    int use_edt_v = ((long long)n_uncovered * (long long)m->n_kept >
                     MRET_EDT_WORK_FACTOR * (long long)w * (long long)h);
    if (use_edt_v) {
        pix2vert = (int32_t *)malloc((size_t)w * (size_t)h * sizeof(int32_t));
        if (pix2vert) {
            for (size_t i = 0; i < (size_t)w * (size_t)h; i++) pix2vert[i] = -1;
            for (int j = 0; j < n_inframe; j++) {
                int32_t k = t3_inframe[j];
                int xi = (int)floor(t3px[(size_t)k * 2]), yi = (int)floor(t3px[(size_t)k * 2 + 1]);
                size_t idx = (size_t)yi * (size_t)w + (size_t)xi;
                if (pix2vert[idx] < 0) {
                    pix2vert[idx] = k;
                    ilist_add(&t3_v_seeds, xi, yi);
                }
            }
            if (build_edt_map(&t3_v_seeds, w, h, &v_dist2, &v_src)) {
                r->edt_used_verts = 1; r->edt_ok = 1;
            }
        }
    }
    double sum_surf = 0.0, sum_gap = 0.0;
    int n_surf = 0, n_out = 0;
    for (int i = 0; i < nv; i++) {
        int xi = (int)floor(r->obs_vx[i]), yi = (int)floor(r->obs_vy[i]);
        int32_t ti = (xi >= 0 && xi < w && yi >= 0 && yi < h)
                   ? trimap[(size_t)yi * (size_t)w + (size_t)xi] : -1;
        MotorPair p; memset(&p, 0, sizeof(p));
        p.obs_idx = i; p.ox = r->obs_vx[i]; p.oy = r->obs_vy[i];
        p.section_obs = r->obs_v_section[i];
        if (ti >= 0 && (uint32_t)ti < m->n_tris && m->tris && m->body_index) {
            size_t tb = (size_t)ti * 3u;
            uint32_t u0 = (uint32_t)m->tris[tb + 0];
            uint32_t u1 = (uint32_t)m->tris[tb + 1];
            uint32_t u2 = (uint32_t)m->tris[tb + 2];
            int32_t a0 = -1, a1 = -1, a2 = -1;
            if (u0 < m->n_verts && u1 < m->n_verts && u2 < m->n_verts) {
                a0 = m->body_index[u0];
                a1 = m->body_index[u1];
                a2 = m->body_index[u2];
                if (a0 < 0 || (uint32_t)a0 >= m->n_kept) a0 = -1;
                if (a1 < 0 || (uint32_t)a1 >= m->n_kept) a1 = -1;
                if (a2 < 0 || (uint32_t)a2 >= m->n_kept) a2 = -1;
            }
            if (a0 >= 0 && a1 >= 0 && a2 >= 0 &&
                (!filtro_direccional ||
                 (reticula_triangulo_estatico_permitido(reg, a0, a1, a2,
                                                         view_allow, view_forbid) &&
                  reticula_normal_pose_permitida(tn_pose + (size_t)ti * 3, fwd)))) {
                float x0 = t3px[(size_t)a0 * 2], y0 = t3px[(size_t)a0 * 2 + 1];
                float x1 = t3px[(size_t)a1 * 2], y1 = t3px[(size_t)a1 * 2 + 1];
                float x2 = t3px[(size_t)a2 * 2], y2 = t3px[(size_t)a2 * 2 + 1];
                float w0, w1, w2;
                barycentric_2d(p.ox, p.oy, x0, y0, x1, y1, x2, y2, &w0, &w1, &w2);
                float d0 = dist_px(p.ox, p.oy, x0, y0);
                float d1 = dist_px(p.ox, p.oy, x1, y1);
                float d2 = dist_px(p.ox, p.oy, x2, y2);
                int32_t bv = a0; float btx = x0, bty = y0, bd = d0;
                if (d1 < bd) { bv = a1; btx = x1; bty = y1; bd = d1; }
                if (d2 < bd) { bv = a2; btx = x2; bty = y2; bd = d2; }
                (void)bv;
                p.type = 3; p.t3_idx = ti;
                p.tx = btx; p.ty = bty; p.err_px = bd;
                p.w0 = w0; p.w1 = w1; p.w2 = w2;
                p.section_t3 = section_of(btx, bty, t3j);
                if (!add_pair(r, &p)) goto done;
                r->obs_v_covered[i] = 1;
                r->obs_v_surf_err[i] = bd;
                r->obs_v_t3_gap[i] = 0.0f;
                sum_surf += (double)bd * (double)bd; n_surf++;
                continue;
            }
        }
        int32_t bv = -1; float btx = 0.0f, bty = 0.0f, bd = 0.0f;
        int used = 0;
        if (r->edt_used_verts && xi >= 0 && xi < w && yi >= 0 && yi < h) {
            int32_t s = v_src[(size_t)yi * (size_t)w + (size_t)xi];
            if (s >= 0 && pix2vert) {
                bv = pix2vert[s];
                if (bv >= 0) {
                    btx = t3px[(size_t)bv * 2]; bty = t3px[(size_t)bv * 2 + 1];
                    bd = dist_px(p.ox, p.oy, btx, bty);
                    if (filtro_direccional &&
                        !reticula_nodo_permitido(reg, vn_pose, (uint32_t)bv, fwd,
                                                 view_allow, view_forbid)) {
                        bv = -1; btx = 0.0f; bty = 0.0f; bd = 0.0f;
                    } else {
                        used = 1;
                    }
                }
            }
        }
        if (!used) {
            for (int j = 0; j < n_inframe; j++) {
                int32_t k = t3_inframe[j];
                if (filtro_direccional &&
                    !reticula_nodo_permitido(reg, vn_pose, (uint32_t)k, fwd,
                                             view_allow, view_forbid)) continue;
                float tx = t3px[(size_t)k * 2], ty = t3px[(size_t)k * 2 + 1];
                float dd = dist_px(p.ox, p.oy, tx, ty);
                if (bv < 0 || dd < bd) { bv = k; btx = tx; bty = ty; bd = dd; }
            }
        }
        if (bv < 0) {
            r->obs_v_covered[i] = 0;
            r->obs_v_t3_gap[i] = 0.0f;
            continue;
        }
        p.type = 4; p.t3_idx = bv; p.tx = btx; p.ty = bty; p.err_px = bd;
        p.w0 = 1.0f;
        p.section_t3 = bv >= 0 ? section_of(btx, bty, t3j) : -1;
        if (!add_pair(r, &p)) goto done;
        r->obs_v_covered[i] = 0;
        r->obs_v_t3_gap[i] = bd;
        sum_gap += (double)bd * (double)bd; n_out++;
    }
    r->err_obs_surf_px = n_surf ? (float)sqrt(sum_surf / n_surf) : 0.0f;
    r->err_obs_vert_px = n_out ? (float)sqrt(sum_gap / n_out) : 0.0f;
    r->obs_covered_ratio = nv ? (float)n_surf / (float)nv : 0.0f;
    ok = 1;

done:
    free(raw_tris); free(ft); free(tsec);
    free(px); free(py); free(is_outer);
    free(obs_edge.v); free(obs_outer.v); free(outside);
    free(t3px); free(body); free(trimap); free(t3mask); free(depth); free(out3);
    free(vn_pose); free(tn_pose);
    free(t3sil);
    free(t3_outer.v); free(t3_any.v); free(t3omap); free(t3bverts); free(t3_inframe);
    free(t3_dist2); free(t3_src); free(v_dist2); free(v_src); free(pix2vert);
    free(t3_v_seeds.v);
    if (!ok) { motor_reticula_free(r); return 0; }
    return 1;
}

int motor_reticula_iou_regions(const MotorReticula *r,
                               const MotorT3 *m,
                               const MotorT3Pose *pose,
                               const float joints_px[MOTOR_T3_NJOINTS][2],
                               MotorReticulaIouRegion out[MRET_SECTIONS],
                               int *out_observed_px,
                               int *out_t3_px,
                               int *out_intersection_px,
                               int *out_union_px) {
    if (!r || !r->mask || !m || !pose || !joints_px || !out ||
        r->w <= 0 || r->h <= 0) return 0;
    memset(out, 0, sizeof(*out) * MRET_SECTIONS);
    for (int s = 0; s < MRET_SECTIONS; ++s) {
        out[s].section = s;
        out[s].observed_x0 = r->w; out[s].observed_y0 = r->h;
        out[s].observed_x1 = -1; out[s].observed_y1 = -1;
        out[s].t3_x0 = r->w; out[s].t3_y0 = r->h;
        out[s].t3_x1 = -1; out[s].t3_y1 = -1;
    }
    if (out_observed_px) *out_observed_px = 0;
    if (out_t3_px) *out_t3_px = 0;
    if (out_intersection_px) *out_intersection_px = 0;
    if (out_union_px) *out_union_px = 0;
    size_t n = (size_t)r->w * (size_t)r->h;
    uint8_t *t3sil = (uint8_t *)calloc(n, 1);
    if (!t3sil) return 0;
    if (!motor_t3_render_silhouette(m, pose, r->w, r->h, t3sil, NULL)) {
        free(t3sil);
        return 0;
    }
    int gb = 0, gt = 0, gi = 0;
    double obs_sx[MRET_SECTIONS] = {0}, obs_sy[MRET_SECTIONS] = {0};
    double t3_sx[MRET_SECTIONS] = {0}, t3_sy[MRET_SECTIONS] = {0};
    for (int y = 0; y < r->h; ++y) {
        for (int x = 0; x < r->w; ++x) {
            size_t i = (size_t)y * (size_t)r->w + (size_t)x;
            int b = r->mask[i] ? 1 : 0;
            int t = t3sil[i] ? 1 : 0;
            if (!b && !t) continue;
            int sec = section_of((float)x + 0.5f, (float)y + 0.5f, joints_px);
            if (sec < 0 || sec >= MRET_SECTIONS) sec = 0;
            MotorReticulaIouRegion *o = &out[sec];
            double xc = (double)x + 0.5, yc = (double)y + 0.5;
            gb += b;
            gt += t;
            o->observed_px += b;
            o->t3_px += t;
            if (b) {
                obs_sx[sec] += xc; obs_sy[sec] += yc;
                if (x < o->observed_x0) o->observed_x0 = x;
                if (y < o->observed_y0) o->observed_y0 = y;
                if (x > o->observed_x1) o->observed_x1 = x;
                if (y > o->observed_y1) o->observed_y1 = y;
            }
            if (t) {
                t3_sx[sec] += xc; t3_sy[sec] += yc;
                if (x < o->t3_x0) o->t3_x0 = x;
                if (y < o->t3_y0) o->t3_y0 = y;
                if (x > o->t3_x1) o->t3_x1 = x;
                if (y > o->t3_y1) o->t3_y1 = y;
            }
            if (b && t) {
                o->intersection_px++;
                gi++;
            } else if (b) {
                o->observed_outside_t3_px++;
            } else {
                o->t3_extra_px++;
            }
        }
    }
    free(t3sil);
    int uni = gb + gt - gi;
    for (int s = 0; s < MRET_SECTIONS; ++s) {
        MotorReticulaIouRegion *o = &out[s];
        int su = o->observed_px + o->t3_px - o->intersection_px;
        if (o->observed_px) {
            o->observed_cx = (float)(obs_sx[s] / (double)o->observed_px);
            o->observed_cy = (float)(obs_sy[s] / (double)o->observed_px);
        }
        if (o->t3_px) {
            o->t3_cx = (float)(t3_sx[s] / (double)o->t3_px);
            o->t3_cy = (float)(t3_sy[s] / (double)o->t3_px);
        }
        if (o->observed_px && o->t3_px) {
            o->centroid_dx = o->t3_cx - o->observed_cx;
            o->centroid_dy = o->t3_cy - o->observed_cy;
            o->centroid_distance_px = hypotf(o->centroid_dx, o->centroid_dy);
        }
        o->iou = su > 0 ? (float)((double)o->intersection_px / (double)su) : 0.0f;
        o->union_share = uni > 0 ? (float)((double)su / (double)uni) : 0.0f;
        o->mismatch_share = uni > 0
            ? (float)((double)(o->observed_outside_t3_px + o->t3_extra_px) / (double)uni)
            : 0.0f;
    }
    if (out_observed_px) *out_observed_px = gb;
    if (out_t3_px) *out_t3_px = gt;
    if (out_intersection_px) *out_intersection_px = gi;
    if (out_union_px) *out_union_px = uni;
    return 1;
}

int motor_reticula_write(const MotorReticula *r, const char *dir) {
    if (!r || !dir) return 0;
    _mkdir(dir);
    char path[1400];
    FILE *f;
    int n0 = 0, n1 = 0, n2 = 0, n3 = 0, n4 = 0;
    for (int i = 0; i < r->n_pairs; i++) {
        switch (r->pairs[i].type) {
            case 0: n0++; break;
            case 1: n1++; break;
            case 2: n2++; break;
            case 3: n3++; break;
            case 4: n4++; break;
        }
    }
    snprintf(path, sizeof(path), "%s\\reticula_observada_c_vertices.csv", dir);
    f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "vertex_id,x_px,y_px,x_norm,y_norm,section,outer,covered,surface_err_px,t3_gap_px\n");
    for (int i = 0; i < r->n_obs_verts; i++)
        fprintf(f, "OV%05d,%.3f,%.3f,%.6f,%.6f,%s,%d,%d,%.3f,%.3f\n", i + 1,
                r->obs_vx[i], r->obs_vy[i], r->obs_vx[i] / (float)r->w,
                r->obs_vy[i] / (float)r->h, motor_reticula_section_name(r->obs_v_section[i]),
                (int)r->obs_v_outer[i], (int)r->obs_v_covered[i],
                r->obs_v_surf_err[i], r->obs_v_t3_gap[i]);
    fclose(f);
    snprintf(path, sizeof(path), "%s\\reticula_observada_c_triangulos.csv", dir);
    f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "triangle_id,v0,v1,v2,area_px2,section\n");
    for (int t = 0; t < r->n_obs_tris; t++) {
        int a = r->obs_tris[(size_t)t * 3 + 0];
        int b = r->obs_tris[(size_t)t * 3 + 1];
        int c = r->obs_tris[(size_t)t * 3 + 2];
        float ox = r->obs_vx[b] - r->obs_vx[a], oy = r->obs_vy[b] - r->obs_vy[a];
        float px2 = r->obs_vx[c] - r->obs_vx[a], py2 = r->obs_vy[c] - r->obs_vy[a];
        float ar = 0.5f * fabsf(ox * py2 - oy * px2);
        fprintf(f, "OT%05d,OV%05d,OV%05d,OV%05d,%.3f,%s\n", t + 1, a + 1, b + 1, c + 1, ar,
                motor_reticula_section_name(r->obs_t_section[t]));
    }
    fclose(f);
    snprintf(path, sizeof(path), "%s\\correspondencias_c.csv", dir);
    f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "type,obs_id,t3_id,t3_triangle,joint,error_px,section_obs,section_t3,evaluable,ox_px,oy_px,tx_px,ty_px,w0,w1,w2\n");
    for (int i = 0; i < r->n_pairs; i++) {
        const MotorPair *p = &r->pairs[i];
        const char *tn = p->type == 0 ? "articulacion" : (p->type == 1 ? "contorno_t3_obs" :
                         (p->type == 2 ? "contorno_obs_t3" : (p->type == 3 ? "superficie" : "sin_superficie")));
        char ob[32], tb[32];
        if (p->type == 0) {
            snprintf(ob, sizeof(ob), "J%02d", p->obs_idx);
            snprintf(tb, sizeof(tb), "J%02d", p->t3_idx);
        } else {
            if ((p->type == 2 || p->type == 3 || p->type == 4) && p->obs_idx >= 0)
                snprintf(ob, sizeof(ob), "OV%05d", p->obs_idx + 1);
            else snprintf(ob, sizeof(ob), "-");
            if ((p->type == 1 || p->type == 4) && p->t3_idx >= 0)
                snprintf(tb, sizeof(tb), "T3V%05d", p->t3_idx + 1);
            else snprintf(tb, sizeof(tb), "-");
        }
        int t3tri = p->type == 3 ? p->t3_idx : -1;
        int joint = p->type == 0 ? p->obs_idx : -1;
        int ev = p->type == 4 ? 0 : 1;
        fprintf(f, "%s,%s,%s,%d,%d,%.4f,%s,%s,%d,%.3f,%.3f,%.3f,%.3f,%.6f,%.6f,%.6f\n",
                tn, ob, tb, t3tri, joint, p->err_px,
                p->section_obs >= 0 ? motor_reticula_section_name(p->section_obs) : "-",
                p->section_t3 >= 0 ? motor_reticula_section_name(p->section_t3) : "-",
                ev, p->ox, p->oy, p->tx, p->ty, p->w0, p->w1, p->w2);
    }
    fclose(f);
    snprintf(path, sizeof(path), "%s\\correspondencias_c_resumen.json", dir);
    f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "{\n  \"schema\": \"trazo.reticula_c/2\",\n"
               "  \"width\": %d, \"height\": %d,\n  \"mask_pixels\": %d,\n"
               "  \"observed_vertices\": %d, \"observed_triangles\": %d,\n"
               "  \"joint_pairs\": %d, \"joint_rms_px\": %.4f,\n"
               "  \"contour_t3_pairs\": %d, \"contour_rms_px\": %.4f,\n"
               "  \"contour_obs_pairs\": %d, \"contour_obs_rms_px\": %.4f,\n"
               "  \"surface_pairs\": %d, \"surface_rms_px\": %.4f,\n"
               "  \"outside_pairs\": %d, \"outside_gap_rms_px\": %.4f,\n"
               "  \"obs_covered_ratio\": %.4f, \"mask_iou\": %.4f, "
               "\"mask_iou_vis\": %.4f, \"occluded_side\": %u, \"inferred_by_sym\": %d, \"edt_used_contour\": %d, "
               "\"edt_used_verts\": %d, \"edt_ok\": %d, \"view_filter_active\": %d, "
               "\"view_id\": %d, \"view_mode\": \"%s\", \"view_allow_mask\": %u, "
               "\"view_forbid_mask\": %u, \"horizon_tau\": %.2f,\n  \"uses_ai\": false,\n"
               "  \"methods\": \"mascara por bandas con umbral fijo 30; reticula con bordes interiores; Delaunay propia; correspondencias con baricentricas; rasterizado T3 frontal y silueta global z-buffer\",\n"
               "  \"limits\": \"La mascara no es GrabCut. La pose puede ser 2D o 3D ortografica. El error de superficie es al vertice T3 del triangulo (resolucion). mask_iou se calibro en sintetico; el umbral 0.91 no esta validado en foto real.\"\n}\n",
            r->w, r->h, r->mask_pixels, r->n_obs_verts, r->n_obs_tris, n0,
            (double)r->err_joints_px, n1, (double)r->err_t3_to_obs_px, n2,
            (double)r->err_obs_to_t3_px, n3, (double)r->err_obs_surf_px, n4,
            (double)r->err_obs_vert_px, (double)r->obs_covered_ratio, (double)r->mask_iou,
            (double)r->mask_iou_vis, (unsigned)r->occluded_side, r->inferred_by_sym,
            r->edt_used_contour, r->edt_used_verts, r->edt_ok, r->view_filter_active,
            r->view_id, motor_reticula_view_name(r->view_id),
            (unsigned)r->view_allow_mask, (unsigned)r->view_forbid_mask,
            (double)MRET_HORIZON_TAU);
    fclose(f);
    return 1;
}

static void ret_fill_tri(uint8_t *img, int w, int h, double x0, double y0, double x1, double y1,
                         double x2, double y2, int r, int g, int b) {
    double den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2);
    if (fabs(den) < 1e-9) return;
    int bx0 = (int)floor(fmin(x0, fmin(x1, x2))), bx1 = (int)ceil(fmax(x0, fmax(x1, x2)));
    int by0 = (int)floor(fmin(y0, fmin(y1, y2))), by1 = (int)ceil(fmax(y0, fmax(y1, y2)));
    if (bx0 < 0) bx0 = 0;
    if (by0 < 0) by0 = 0;
    if (bx1 >= w) bx1 = w - 1;
    if (by1 >= h) by1 = h - 1;
    for (int y = by0; y <= by1; y++) for (int x = bx0; x <= bx1; x++) {
        double xx = x + 0.5, yy = y + 0.5;
        double w0 = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den;
        double w1 = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den;
        double w2 = 1.0 - w0 - w1;
        if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
        size_t o = ((size_t)y * (size_t)w + (size_t)x) * 4;
        img[o] = (uint8_t)r; img[o + 1] = (uint8_t)g; img[o + 2] = (uint8_t)b; img[o + 3] = 255;
    }
}

static int ret_autotest_edt(void) {
    int w = 64, h = 48;
    const int sx[4] = { 3, 40, 17, 60 }, sy[4] = { 5, 30, 44, 10 };
    IList seeds = { 0 };
    for (int i = 0; i < 4; i++) ilist_add(&seeds, sx[i], sy[i]);
    float *d2 = NULL; int32_t *src = NULL;
    int ok = build_edt_map(&seeds, w, h, &d2, &src);
    int bad = 0;
    if (ok) {
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
            double best = 1e30;
            for (int k = 0; k < 4; k++) {
                double dx = x - sx[k], dy = y - sy[k], dd = dx * dx + dy * dy;
                if (dd < best) best = dd;
            }
            size_t idx = (size_t)y * (size_t)w + (size_t)x;
            if (fabs((double)d2[idx] - best) > 1e-4) bad++;
            int32_t s = src[idx];
            if (s < 0 || s >= (int32_t)(w * h)) bad++;
            else {
                int sxp = s % w, syp = s / w;
                double sd = (double)(x - sxp) * (x - sxp) + (double)(y - syp) * (y - syp);
                if (fabs(sd - best) > 1e-6) bad++;
            }
        }
    }
    free(d2); free(src); free(seeds.v);
    printf("MOTOR_RETICULA_EDT_%s bad=%d\n", ok && bad == 0 ? "PASS" : "FAIL", bad);
    return ok && bad == 0;
}

int motor_reticula_autotest(char *msg, int msg_cap) {
    const char *model_path = "assets/models/motor/t3_modelo_motor_v1.bin";
    MotorT3 m; memset(&m, 0, sizeof(m));
    if (!motor_t3_load(&m, model_path)) {
        if (msg && msg_cap > 0) snprintf(msg, (size_t)msg_cap, "load error");
        return 0;
    }
    MotorT3Pose pose;
    if (!motor_t3_pose_init(&m, &pose)) {
        motor_t3_free(&m);
        if (msg && msg_cap > 0) snprintf(msg, (size_t)msg_cap, "pose error");
        return 0;
    }
    pose.cam_c[0] = (double)m.px_per_m; pose.cam_c[1] = 0.0;
    pose.cam_t[0] = 0.5 * m.cam_w;
    pose.cam_t[1] = 0.5 * m.cam_h + (double)m.px_per_m * m.cam_pos[2];
    /* Cámara sintética conocida, no un ajuste: se marca aceptada a propósito. */
    pose.ok = 1;
    pose.quality = 1.0f;
    pose.reject_reason[0] = '\0';
    int w = (int)m.cam_w, h = (int)m.cam_h;
    size_t nb = (size_t)m.n_kept;
    float *body = (float *)malloc(nb * 3 * sizeof(float));
    float *px = (float *)malloc(nb * 2 * sizeof(float));
    uint8_t *img = (uint8_t *)malloc((size_t)w * (size_t)h * 4);
    int ok = 0;
    MotorReticula r; memset(&r, 0, sizeof(r));
    if (!body || !px || !img || !motor_t3_eval_kept_pose(&m, &pose, NULL, body)) {
        printf("MOTOR_RETICULA_EVAL_FAIL\n");
        goto done;
    }
    for (size_t i = 0; i < nb; i++)
        motor_t3_pose_project(&pose, body[i * 3], body[i * 3 + 1], body[i * 3 + 2],
                              &px[i * 2], &px[i * 2 + 1]);
    for (size_t i = 0; i < (size_t)w * (size_t)h; i++) {
        img[i * 4] = 110; img[i * 4 + 1] = 110; img[i * 4 + 2] = 110; img[i * 4 + 3] = 255;
    }
    for (uint32_t ti = 0; ti < m.n_tris; ti++) {
        if (!m.tris || !m.body_index) break;
        size_t tb = (size_t)ti * 3u;
        uint32_t u0 = (uint32_t)m.tris[tb + 0];
        uint32_t u1 = (uint32_t)m.tris[tb + 1];
        uint32_t u2 = (uint32_t)m.tris[tb + 2];
        if (u0 >= m.n_verts || u1 >= m.n_verts || u2 >= m.n_verts) continue;
        int32_t a0 = m.body_index[u0];
        int32_t a1 = m.body_index[u1];
        int32_t a2 = m.body_index[u2];
        if (a0 < 0 || (uint32_t)a0 >= m.n_kept ||
            a1 < 0 || (uint32_t)a1 >= m.n_kept ||
            a2 < 0 || (uint32_t)a2 >= m.n_kept) continue;
        const float *v0 = body + (size_t)a0 * 3, *v1 = body + (size_t)a1 * 3, *v2 = body + (size_t)a2 * 3;
        float e1x = v1[0] - v0[0], e1z = v1[2] - v0[2], e2x = v2[0] - v0[0], e2z = v2[2] - v0[2];
        if (e1z * e2x - e1x * e2z >= 0.0f) continue;
        ret_fill_tri(img, w, h, px[(size_t)a0 * 2], px[(size_t)a0 * 2 + 1],
                     px[(size_t)a1 * 2], px[(size_t)a1 * 2 + 1],
                     px[(size_t)a2 * 2], px[(size_t)a2 * 2 + 1], 205, 165, 145);
    }
    float joints[MOTOR_T3_NJOINTS][2];
    for (int j = 0; j < MOTOR_T3_NJOINTS; j++)
        motor_t3_pose_project(&pose, pose.joints[j][0], pose.joints[j][1], pose.joints[j][2],
                              &joints[j][0], &joints[j][1]);
    if (!motor_reticula_build(&r, img, w, h, joints, &m, &pose, NULL)) {
        printf("MOTOR_RETICULA_BUILD_FAIL\n");
        if (msg && msg_cap > 0) snprintf(msg, (size_t)msg_cap, "build fail");
        goto done;
    }
    int wr = motor_reticula_write(&r, "docs/references/motor_proporciones/t3_rgb_v2/reticula_c_selftest");
    printf("MOTOR_RETICULA_WRITE_%s\n", wr ? "OK" : "FAIL");
    int edt_ok = ret_autotest_edt();
    int n0 = 0, n1 = 0, n2 = 0, n3 = 0, n4 = 0;
    for (int i = 0; i < r.n_pairs; i++) {
        switch (r.pairs[i].type) {
            case 0: n0++; break;
            case 1: n1++; break;
            case 2: n2++; break;
            case 3: n3++; break;
            case 4: n4++; break;
        }
    }
    printf("MOTOR_RETICULA_OK obs_v=%d obs_t=%d joint_pairs=%d joint_rms=%.4f contour_t3=%d contour_rms=%.4f contour_obs=%d contour_obs_rms=%.4f surface=%d outside=%d covered_ratio=%.4f mask_iou=%.4f edt_used_c=%d edt_used_v=%d\n",
           r.n_obs_verts, r.n_obs_tris, n0, (double)r.err_joints_px, n1,
           (double)r.err_t3_to_obs_px, n2, (double)r.err_obs_to_t3_px, n3, n4,
           (double)r.obs_covered_ratio, (double)r.mask_iou, r.edt_used_contour,
           r.edt_used_verts);
    MotorReticulaIouRegion regions[MRET_SECTIONS];
    int reg_b = 0, reg_t = 0, reg_i = 0, reg_u = 0;
    int reg_ok = motor_reticula_iou_regions(&r, &m, &pose, joints, regions,
                                            &reg_b, &reg_t, &reg_i, &reg_u);
    int sum_b = 0, sum_t = 0, sum_i = 0, sum_u = 0, sum_out = 0, sum_extra = 0;
    for (int s = 0; s < MRET_SECTIONS; ++s) {
        sum_b += regions[s].observed_px;
        sum_t += regions[s].t3_px;
        sum_i += regions[s].intersection_px;
        sum_u += regions[s].observed_px + regions[s].t3_px -
                 regions[s].intersection_px;
        sum_out += regions[s].observed_outside_t3_px;
        sum_extra += regions[s].t3_extra_px;
    }
    double region_iou = reg_u > 0 ? (double)reg_i / (double)reg_u : 0.0;
    int reg_match = reg_ok && sum_b == reg_b && sum_t == reg_t &&
                    sum_i == reg_i && sum_u == reg_u &&
                    sum_out == reg_b - reg_i && sum_extra == reg_t - reg_i &&
                    fabs(region_iou - (double)r.mask_iou) < 1e-5;
    printf("MOTOR_RETICULA_IOU_REGIONES regions=%d B=%d T3=%d inter=%d union=%d "
           "B_out=%d T3_extra=%d IoU=%.6f global=%.6f result=%s\n",
           MRET_SECTIONS, reg_b, reg_t, reg_i, reg_u, sum_out, sum_extra,
           region_iou, (double)r.mask_iou, reg_match ? "PASS" : "FAIL");
    char gate_msg[96];
    int gate_ok = motor_reticula_quality_ok(&r, gate_msg, (int)sizeof(gate_msg));
    int good = wr && edt_ok && gate_ok && r.n_obs_tris > 20 && r.err_joints_px < 0.05f &&
               r.err_t3_to_obs_px < 4.0f && r.err_obs_to_t3_px < 4.0f &&
               r.obs_covered_ratio > 0.8f && r.n_obs_verts > 100 &&
               r.err_obs_surf_px < 8.0f && r.mask_iou >= MOTOR_RETICULA_MIN_IOU &&
               reg_match;
    printf("MOTOR_RETICULA_%s\n", good ? "PASS" : "FAIL");
    if (msg && msg_cap > 0)
        snprintf(msg, (size_t)msg_cap,
                 "obs_v=%d obs_t=%d joint_rms=%.4f contour_rms=%.4f contour_obs_rms=%.4f covered=%.4f mask_iou=%.4f",
                 r.n_obs_verts, r.n_obs_tris, (double)r.err_joints_px,
                 (double)r.err_t3_to_obs_px, (double)r.err_obs_to_t3_px,
                 (double)r.obs_covered_ratio, (double)r.mask_iou);
    ok = good;
done:
    if (r.pairs || r.mask) motor_reticula_free(&r);
    free(body); free(px); free(img); motor_t3_pose_free(&pose); motor_t3_free(&m);
    return ok;
}
