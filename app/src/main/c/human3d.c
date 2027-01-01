/**
 * @file human3d.c
 * @brief Reconstrucción 3D humana desde silueta 2D.
 * 
 * Adaptado del módulo Human3D Studio de Gemini.
 * Pipeline: máscara → esqueleto → profundidad → mesh → skinning.
 */
#include "human3d.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define H3D_PI 3.14159265358979323846f

static const int H3D_JOINT_PARENTS[H3D_JOINT_COUNT] = {
    -1, 0, 1, 2,   2, 4, 5,   2, 7, 8,   0, 10, 11,   0, 13, 14
};

static const char *H3D_JOINT_NAMES[H3D_JOINT_COUNT] = {
    "Pelvis", "Spine", "Neck", "Head",
    "L_Shoulder", "L_Elbow", "L_Wrist",
    "R_Shoulder", "R_Elbow", "R_Wrist",
    "L_Hip", "L_Knee", "L_Ankle",
    "R_Hip", "R_Knee", "R_Ankle"
};

const char *h3d_joint_name(int joint_idx) {
    if (joint_idx < 0 || joint_idx >= H3D_JOINT_COUNT) return "Unknown";
    return H3D_JOINT_NAMES[joint_idx];
}

H3D_Config h3d_default_config(void) {
    H3D_Config cfg = {
        .bg_r = 255, .bg_g = 255, .bg_b = 255,
        .color_threshold = 45.0f,
        .downsample = 2,
        .depth_scale = 0.25f,
        .smooth_passes = 2,
        .keep_largest_blob = 1,
        .repair_pinches = 1,
        .asymmetric_depth = 1
    };
    return cfg;
}

void h3d_free_mesh(H3D_Mesh *mesh) {
    if (!mesh) return;
    free(mesh->positions);
    free(mesh->normals);
    free(mesh->texcoords);
    free(mesh->skin_joints);
    free(mesh->skin_weights);
    free(mesh->indices);
    memset(mesh, 0, sizeof(*mesh));
}

/* --- Helpers geométricos ------------------------------------------------ */

static float h3d_dist_point_to_seg3(const float p[3], const float a[3], const float b[3]) {
    float abx = b[0] - a[0], aby = b[1] - a[1], abz = b[2] - a[2];
    float apx = p[0] - a[0], apy = p[1] - a[1], apz = p[2] - a[2];
    float ab2 = abx * abx + aby * aby + abz * abz;
    float t = (ab2 > 1e-8f) ? ((apx * abx + apy * aby + apz * abz) / ab2) : 0.0f;
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    float dx = p[0] - (a[0] + t * abx);
    float dy = p[1] - (a[1] + t * aby);
    float dz = p[2] - (a[2] + t * abz);
    return sqrtf(dx * dx + dy * dy + dz * dz);
}

static void h3d_grid_to_world(float cx, float cy, int gw, int gh, float max_dim, float out[3]) {
    out[0] = (cx - 0.5f * (float)gw) / max_dim;
    out[1] = (0.5f * (float)gh - cy) / max_dim;
    out[2] = 0.0f;
}

/* --- Estimación de esqueleto anatómico --------------------------------- */

static void h3d_estimate_skeleton(const uint8_t *mask, const float *dist, int gw, int gh,
                                   H3D_Skeleton *sk) {
    for (int i = 0; i < H3D_JOINT_COUNT; ++i) {
        sk->parent[i] = H3D_JOINT_PARENTS[i];
        sk->names[i] = H3D_JOINT_NAMES[i];
    }
    
    int min_cy = gh, max_cy = -1, min_cx = gw, max_cx = -1;
    for (int cy = 0; cy < gh; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            if (mask[cy * gw + cx]) {
                if (cy < min_cy) min_cy = cy;
                if (cy > max_cy) max_cy = cy;
                if (cx < min_cx) min_cx = cx;
                if (cx > max_cx) max_cx = cx;
            }
        }
    }
    if (max_cy < min_cy) return;
    
    float H = (float)(max_cy - min_cy + 1);
    float max_dim = (float)(gw > gh ? gw : gh);
    
    /* Cabeza: centroid en la parte superior */
    int head_y_start = min_cy + (int)(0.10f * H);
    int head_y_end = min_cy + (int)(0.26f * H);
    if (head_y_end >= gh) head_y_end = gh - 1;
    
    int neck_cy = min_cy + (int)(0.18f * H);
    int min_w = gw + 1;
    for (int cy = head_y_start; cy <= head_y_end; ++cy) {
        int cnt = 0;
        for (int cx = 0; cx < gw; ++cx) cnt += mask[cy * gw + cx];
        if (cnt > 0 && cnt < min_w) { min_w = cnt; neck_cy = cy; }
    }
    
    float head_x_sum = 0.0f;
    int head_cnt = 0;
    for (int cy = min_cy; cy <= neck_cy; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            if (mask[cy * gw + cx]) { head_x_sum += (float)cx; head_cnt++; }
        }
    }
    float head_cx = (head_cnt > 0) ? (head_x_sum / (float)head_cnt) : (0.5f * (min_cx + max_cx));
    float head_cy = 0.5f * ((float)min_cy + (float)neck_cy);
    
    /* Cuello */
    float neck_x_sum = 0.0f;
    int neck_cnt = 0;
    for (int cx = 0; cx < gw; ++cx) {
        if (mask[neck_cy * gw + cx]) { neck_x_sum += (float)cx; neck_cnt++; }
    }
    float neck_cx = (neck_cnt > 0) ? (neck_x_sum / (float)neck_cnt) : head_cx;
    
    /* Pelvis: donde aparecen dos piernas */
    int crotch_cy = min_cy + (int)(0.54f * H);
    int scan_start = min_cy + (int)(0.38f * H);
    int scan_end = max_cy - (int)(0.12f * H);
    for (int cy = scan_start; cy <= scan_end; ++cy) {
        int runs = 0, in_run = 0;
        for (int cx = 0; cx < gw; ++cx) {
            if (mask[cy * gw + cx]) { if (!in_run) { runs++; in_run = 1; } }
            else in_run = 0;
        }
        if (runs >= 2) { crotch_cy = cy; break; }
    }
    float pelvis_cy = (float)crotch_cy - 0.05f * H;
    if (pelvis_cy < (float)neck_cy + 0.15f * H) pelvis_cy = (float)min_cy + 0.50f * H;
    int pel_row = (int)pelvis_cy;
    if (pel_row >= gh) pel_row = gh - 1;
    
    float pel_peak_d = -1.0f, pel_peak_x = neck_cx;
    int pel_cnt = 0;
    for (int cx = 0; cx < gw; ++cx) {
        if (mask[pel_row * gw + cx]) {
            pel_cnt++;
            if (dist[pel_row * gw + cx] > pel_peak_d) {
                pel_peak_d = dist[pel_row * gw + cx];
                pel_peak_x = (float)cx;
            }
        }
    }
    float pelvis_cx = (pel_cnt > 0) ? pel_peak_x : neck_cx;
    float spine_cx = 0.5f * (pelvis_cx + neck_cx);
    float spine_cy = 0.5f * (pelvis_cy + (float)neck_cy);
    
    /* Hombros */
    int sh_cy = neck_cy + (int)(0.06f * H);
    if (sh_cy >= gh) sh_cy = gh - 1;
    float sh_peak_d = 1.0f, torso_cx = neck_cx;
    for (int cx = 0; cx < gw; ++cx) {
        if (mask[sh_cy * gw + cx] && dist[sh_cy * gw + cx] > sh_peak_d) {
            sh_peak_d = dist[sh_cy * gw + cx];
            torso_cx = (float)cx;
        }
    }
    float sh_half = fmaxf(2.0f, 0.85f * sh_peak_d);
    float l_sh_cx = torso_cx - sh_half, l_sh_cy = (float)sh_cy;
    float r_sh_cx = torso_cx + sh_half, r_sh_cy = (float)sh_cy;
    
    /* Muñecas: extremos de brazos */
    float l_wr_cx = l_sh_cx - sh_half * 0.4f, l_wr_cy = pelvis_cy;
    float r_wr_cx = r_sh_cx + sh_half * 0.4f, r_wr_cy = pelvis_cy;
    int arm_top = neck_cy;
    int arm_bot = (int)(pelvis_cy + 0.08f * H);
    if (arm_bot >= gh) arm_bot = gh - 1;
    float best_lx = torso_cx, best_rx = torso_cx;
    for (int cy = arm_top; cy <= arm_bot; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            if (!mask[cy * gw + cx]) continue;
            if ((float)cx < best_lx) { best_lx = (float)cx; l_wr_cx = (float)cx; l_wr_cy = (float)cy; }
            if ((float)cx > best_rx) { best_rx = (float)cx; r_wr_cx = (float)cx; r_wr_cy = (float)cy; }
        }
    }
    if (l_wr_cx > l_sh_cx - 1.5f) { l_wr_cx = l_sh_cx - 2.0f; l_wr_cy = pelvis_cy; }
    if (r_wr_cx < r_sh_cx + 1.5f) { r_wr_cx = r_sh_cx + 2.0f; r_wr_cy = pelvis_cy; }
    
    /* Piernas */
    int leg_scan_y = crotch_cy + (int)(0.12f * H);
    if (leg_scan_y > max_cy) leg_scan_y = crotch_cy;
    float l_leg_sum = 0.0f, r_leg_sum = 0.0f;
    int l_leg_cnt = 0, r_leg_cnt = 0;
    int l_foot_y = max_cy, r_foot_y = max_cy;
    for (int cy = leg_scan_y; cy <= max_cy; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            if (!mask[cy * gw + cx]) continue;
            if ((float)cx < pelvis_cx) { l_leg_sum += (float)cx; l_leg_cnt++; l_foot_y = cy; }
            else { r_leg_sum += (float)cx; r_leg_cnt++; r_foot_y = cy; }
        }
    }
    float l_leg_cx = (l_leg_cnt > 0) ? (l_leg_sum / (float)l_leg_cnt) : (pelvis_cx - 0.5f * sh_half);
    float r_leg_cx = (r_leg_cnt > 0) ? (r_leg_sum / (float)r_leg_cnt) : (pelvis_cx + 0.5f * sh_half);
    float l_hip_cx = 0.5f * (pelvis_cx + l_leg_cx);
    float r_hip_cx = 0.5f * (pelvis_cx + r_leg_cx);
    float hip_cy = pelvis_cy + 0.03f * H;
    float l_ank_cy = (float)l_foot_y - 0.03f * H;
    float r_ank_cy = (float)r_foot_y - 0.03f * H;
    
    /* Convertir a coordenadas mundo */
    float jgrid[H3D_JOINT_COUNT][2] = {
        { pelvis_cx, pelvis_cy },
        { spine_cx, spine_cy },
        { neck_cx, (float)neck_cy },
        { head_cx, head_cy },
        { l_sh_cx, l_sh_cy },
        { 0.5f * (l_sh_cx + l_wr_cx), 0.5f * (l_sh_cy + l_wr_cy) },
        { l_wr_cx, l_wr_cy },
        { r_sh_cx, r_sh_cy },
        { 0.5f * (r_sh_cx + r_wr_cx), 0.5f * (r_sh_cy + r_wr_cy) },
        { r_wr_cx, r_wr_cy },
        { l_hip_cx, hip_cy },
        { 0.5f * (l_hip_cx + l_leg_cx), 0.5f * (hip_cy + l_ank_cy) },
        { l_leg_cx, l_ank_cy },
        { r_hip_cx, hip_cy },
        { 0.5f * (r_hip_cx + r_leg_cx), 0.5f * (hip_cy + r_ank_cy) },
        { r_leg_cx, r_ank_cy }
    };
    
    for (int i = 0; i < H3D_JOINT_COUNT; ++i) {
        h3d_grid_to_world(jgrid[i][0] + 0.5f, jgrid[i][1] + 0.5f, gw, gh, max_dim, sk->pos[i]);
    }
    sk->neck_y_norm = (float)neck_cy / (float)gh;
    sk->pelvis_y_norm = pelvis_cy / (float)gh;
}

/* --- Reconstrucción principal ------------------------------------------ */

int h3d_reconstruct(const H3D_Image *img, const H3D_Config *cfg, H3D_Mesh *out) {
    if (!img || !img->rgb || img->width <= 0 || img->height <= 0 || !out) return -1;
    
    H3D_Config c = cfg ? *cfg : h3d_default_config();
    int step = (c.downsample > 0) ? c.downsample : 1;
    int gw = img->width / step;
    int gh = img->height / step;
    if (gw < 2 || gh < 2) return -2;
    
    size_t cell_count = (size_t)gw * (size_t)gh;
    
    /* Máscaras y campos */
    uint8_t *raw_mask = (uint8_t *)calloc(cell_count, 1);
    uint8_t *clean_mask = (uint8_t *)calloc(cell_count, 1);
    float *dist = (float *)calloc(cell_count, sizeof(float));
    float *front_depth = (float *)calloc(cell_count, sizeof(float));
    float *back_depth = (float *)calloc(cell_count, sizeof(float));
    
    if (!raw_mask || !clean_mask || !dist || !front_depth || !back_depth) {
        free(raw_mask); free(clean_mask); free(dist); free(front_depth); free(back_depth);
        return -3;
    }
    
    /* Umbral de color para extraer silueta */
    float thresh_sq = c.color_threshold * c.color_threshold;
    for (int cy = 0; cy < gh; ++cy) {
        int py = cy * step + step / 2;
        if (py >= img->height) py = img->height - 1;
        for (int cx = 0; cx < gw; ++cx) {
            int px = cx * step + step / 2;
            if (px >= img->width) px = img->width - 1;
            size_t pidx = ((size_t)py * (size_t)img->width + (size_t)px) * 3;
            float dr = (float)img->rgb[pidx] - c.bg_r;
            float dg = (float)img->rgb[pidx + 1] - c.bg_g;
            float db = (float)img->rgb[pidx + 2] - c.bg_b;
            if (dr * dr + dg * dg + db * db > thresh_sq) {
                raw_mask[cy * gw + cx] = 1;
            }
        }
    }
    
    /* Copiar y limpiar máscara */
    memcpy(clean_mask, raw_mask, cell_count);
    
    /* Connected-component: mantener solo el blob más grande */
    if (c.keep_largest_blob) {
        int *comp_id = (int *)malloc(cell_count * sizeof(int));
        int *bfs_q = (int *)malloc(cell_count * sizeof(int));
        if (comp_id && bfs_q) {
            for (size_t i = 0; i < cell_count; ++i) comp_id[i] = -1;
            int best_comp = -1, best_size = 0, num_comps = 0;
            
            for (int i = 0; i < (int)cell_count; ++i) {
                if (!clean_mask[i] || comp_id[i] != -1) continue;
                int head = 0, tail = 0;
                bfs_q[tail++] = i;
                comp_id[i] = num_comps;
                while (head < tail) {
                    int cur = bfs_q[head++];
                    int cx = cur % gw, cy = cur / gw;
                    const int dxy[4][2] = { {-1,0}, {1,0}, {0,-1}, {0,1} };
                    for (int k = 0; k < 4; ++k) {
                        int nx = cx + dxy[k][0], ny = cy + dxy[k][1];
                        if (nx >= 0 && nx < gw && ny >= 0 && ny < gh) {
                            int ni = ny * gw + nx;
                            if (clean_mask[ni] && comp_id[ni] == -1) {
                                comp_id[ni] = num_comps;
                                bfs_q[tail++] = ni;
                            }
                        }
                    }
                }
                if (tail > best_size) { best_size = tail; best_comp = num_comps; }
                num_comps++;
            }
            
            for (size_t i = 0; i < cell_count; ++i) {
                if (clean_mask[i] && comp_id[i] != best_comp) {
                    clean_mask[i] = 0;
                }
            }
        }
        free(comp_id);
        free(bfs_q);
    }
    
    int clean_cnt = 0;
    for (size_t i = 0; i < cell_count; ++i) clean_cnt += clean_mask[i];
    if (clean_cnt == 0) {
        free(raw_mask); free(clean_mask); free(dist); free(front_depth);
        free(back_depth);
        return -5;
    }

    /* Distance transform (Chamfer 3-4) */
    const float INF = 1e6f, DIAG = 1.41421356f;
    for (size_t i = 0; i < cell_count; ++i) {
        dist[i] = clean_mask[i] ? INF : 0.0f;
    }
    
    /* Forward pass */
    for (int cy = 0; cy < gh; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            int idx = cy * gw + cx;
            if (!clean_mask[idx]) continue;
            float d = dist[idx];
            float d_l = (cx > 0) ? dist[idx - 1] : 0.0f;
            float d_u = (cy > 0) ? dist[idx - gw] : 0.0f;
            float d_ul = (cx > 0 && cy > 0) ? dist[idx - gw - 1] : 0.0f;
            float d_ur = (cx + 1 < gw && cy > 0) ? dist[idx - gw + 1] : 0.0f;
            if (d_l + 1.0f < d) d = d_l + 1.0f;
            if (d_u + 1.0f < d) d = d_u + 1.0f;
            if (d_ul + DIAG < d) d = d_ul + DIAG;
            if (d_ur + DIAG < d) d = d_ur + DIAG;
            dist[idx] = d;
        }
    }
    /* Backward pass */
    for (int cy = gh - 1; cy >= 0; --cy) {
        for (int cx = gw - 1; cx >= 0; --cx) {
            int idx = cy * gw + cx;
            if (!clean_mask[idx]) continue;
            float d = dist[idx];
            float d_r = (cx + 1 < gw) ? dist[idx + 1] : 0.0f;
            float d_d = (cy + 1 < gh) ? dist[idx + gw] : 0.0f;
            float d_dr = (cx + 1 < gw && cy + 1 < gh) ? dist[idx + gw + 1] : 0.0f;
            float d_dl = (cx > 0 && cy + 1 < gh) ? dist[idx + gw - 1] : 0.0f;
            if (d_r + 1.0f < d) d = d_r + 1.0f;
            if (d_d + 1.0f < d) d = d_d + 1.0f;
            if (d_dr + DIAG < d) d = d_dr + DIAG;
            if (d_dl + DIAG < d) d = d_dl + DIAG;
            dist[idx] = d;
        }
    }
    
    /* Estimación de esqueleto */
    h3d_estimate_skeleton(clean_mask, dist, gw, gh, &out->skeleton);
    
    /* Profundidad asíncrona front/back */
    float max_dim = (float)(gw > gh ? gw : gh);
    for (int cy = 0; cy < gh; ++cy) {
        float yn = (float)cy / (float)gh;
        float fm = 1.0f, bm = 1.0f;
        if (c.asymmetric_depth) {
            if (yn < out->skeleton.neck_y_norm) { fm = 1.15f; bm = 1.05f; }
            else if (yn <= out->skeleton.pelvis_y_norm) { fm = 1.12f; bm = 0.90f; }
            else { fm = 0.92f; bm = 0.88f; }
        }
        for (int cx = 0; cx < gw; ++cx) {
            int idx = cy * gw + cx;
            if (!clean_mask[idx]) continue;
            float bz = c.depth_scale * sqrtf(dist[idx] / max_dim);
            front_depth[idx] = bz * fm;
            back_depth[idx] = bz * bm;
        }
    }
    
    /* Generar mesh: superficies frontal/trasera, paredes y skinning. */
    int max_verts = (int)cell_count * 2;
    int max_tris = (int)cell_count * 12;
    out->positions = (float *)malloc((size_t)max_verts * 3 * sizeof(float));
    out->normals = (float *)calloc((size_t)max_verts * 3, sizeof(float));
    out->texcoords = (float *)malloc((size_t)max_verts * 2 * sizeof(float));
    out->skin_joints =
        (uint16_t *)malloc((size_t)max_verts * 4 * sizeof(uint16_t));
    out->skin_weights =
        (float *)malloc((size_t)max_verts * 4 * sizeof(float));
    out->indices = (int *)malloc((size_t)max_tris * 3 * sizeof(int));
    int *front_id = (int *)malloc((size_t)cell_count * sizeof(int));
    int *back_id = (int *)malloc((size_t)cell_count * sizeof(int));

    if (!out->positions || !out->normals || !out->texcoords ||
        !out->skin_joints || !out->skin_weights || !out->indices ||
        !front_id || !back_id) {
        free(front_id);
        free(back_id);
        h3d_free_mesh(out);
        free(raw_mask); free(clean_mask); free(dist); free(front_depth);
        free(back_depth);
        return -4;
    }
    for (size_t i = 0; i < cell_count; ++i) {
        front_id[i] = -1;
        back_id[i] = -1;
    }

    int vert_idx = 0;
    int tri_idx = 0;
    float max_d = (float)(gw > gh ? gw : gh) * 0.5f;

    /* 1) Dos vértices por celda: cara frontal y cara trasera. */
    for (int cy = 0; cy < gh; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            int cell = cy * gw + cx;
            if (!clean_mask[cell]) continue;
            float fx = (cx + 0.5f - 0.5f * gw) / max_d;
            float fy = (0.5f * gh - (cy + 0.5f)) / max_d;
            float u = (float)cx / (float)gw;
            float v = 1.0f - (float)cy / (float)gh;

            out->positions[vert_idx * 3 + 0] = fx;
            out->positions[vert_idx * 3 + 1] = fy;
            out->positions[vert_idx * 3 + 2] = front_depth[cell];
            out->texcoords[vert_idx * 2 + 0] = u;
            out->texcoords[vert_idx * 2 + 1] = v;
            front_id[cell] = vert_idx++;

            out->positions[vert_idx * 3 + 0] = fx;
            out->positions[vert_idx * 3 + 1] = fy;
            out->positions[vert_idx * 3 + 2] = -back_depth[cell];
            out->texcoords[vert_idx * 2 + 0] = u;
            out->texcoords[vert_idx * 2 + 1] = v;
            back_id[cell] = vert_idx++;
        }
    }

    /* 2) Caras frontales y traseras entre celdas vecinas. */
    for (int cy = 0; cy + 1 < gh; ++cy) {
        for (int cx = 0; cx + 1 < gw; ++cx) {
            int a = cy * gw + cx, b = a + 1, d = a + gw, c = d + 1;
            if (!(clean_mask[a] && clean_mask[b] && clean_mask[c] &&
                  clean_mask[d]))
                continue;
            /* Frontal (+z): el orden deja la normal hacia fuera. */
            out->indices[tri_idx * 3 + 0] = front_id[a];
            out->indices[tri_idx * 3 + 1] = front_id[d];
            out->indices[tri_idx * 3 + 2] = front_id[c];
            tri_idx++;
            out->indices[tri_idx * 3 + 0] = front_id[a];
            out->indices[tri_idx * 3 + 1] = front_id[c];
            out->indices[tri_idx * 3 + 2] = front_id[b];
            tri_idx++;
            /* Trasera (-z). */
            out->indices[tri_idx * 3 + 0] = back_id[a];
            out->indices[tri_idx * 3 + 1] = back_id[b];
            out->indices[tri_idx * 3 + 2] = back_id[c];
            tri_idx++;
            out->indices[tri_idx * 3 + 0] = back_id[a];
            out->indices[tri_idx * 3 + 1] = back_id[c];
            out->indices[tri_idx * 3 + 2] = back_id[d];
            tri_idx++;
        }
    }

    /* 3) Paredes del contorno para cerrar el volumen. */
    for (int cy = 0; cy < gh; ++cy) {
        for (int cx = 0; cx < gw; ++cx) {
            int cell = cy * gw + cx;
            if (!clean_mask[cell]) continue;
            int f0 = front_id[cell], b0 = back_id[cell];
            int l = cx > 0 ? cell - 1 : -1;
            int r = cx + 1 < gw ? cell + 1 : -1;
            int u = cy > 0 ? cell - gw : -1;
            int dn = cy + 1 < gh ? cell + gw : -1;
            int quad[4];

            if ((u < 0 || !clean_mask[u]) && r >= 0 && clean_mask[r]) {
                quad[0] = f0; quad[1] = b0;
                quad[2] = back_id[cell + 1]; quad[3] = front_id[cell + 1];
                for (int k = 0; k < 2; ++k) {
                    out->indices[tri_idx * 3 + 0] = quad[0];
                    out->indices[tri_idx * 3 + 1] = quad[k + 1];
                    out->indices[tri_idx * 3 + 2] = quad[k + 2];
                    tri_idx++;
                }
            }
            if ((dn < 0 || !clean_mask[dn]) && r >= 0 && clean_mask[r]) {
                quad[0] = f0; quad[1] = front_id[cell + 1];
                quad[2] = back_id[cell + 1]; quad[3] = b0;
                for (int k = 0; k < 2; ++k) {
                    out->indices[tri_idx * 3 + 0] = quad[0];
                    out->indices[tri_idx * 3 + 1] = quad[k + 1];
                    out->indices[tri_idx * 3 + 2] = quad[k + 2];
                    tri_idx++;
                }
            }
            if ((l < 0 || !clean_mask[l]) && dn >= 0 && clean_mask[dn]) {
                quad[0] = f0; quad[1] = b0;
                quad[2] = back_id[cell + gw]; quad[3] = front_id[cell + gw];
                for (int k = 0; k < 2; ++k) {
                    out->indices[tri_idx * 3 + 0] = quad[0];
                    out->indices[tri_idx * 3 + 1] = quad[k + 1];
                    out->indices[tri_idx * 3 + 2] = quad[k + 2];
                    tri_idx++;
                }
            }
            if ((r < 0 || !clean_mask[r]) && dn >= 0 && clean_mask[dn]) {
                quad[0] = f0; quad[1] = front_id[cell + gw];
                quad[2] = back_id[cell + gw]; quad[3] = b0;
                for (int k = 0; k < 2; ++k) {
                    out->indices[tri_idx * 3 + 0] = quad[0];
                    out->indices[tri_idx * 3 + 1] = quad[k + 1];
                    out->indices[tri_idx * 3 + 2] = quad[k + 2];
                    tri_idx++;
                }
            }
        }
    }

    /* 4) Skinning por cápsulas: 4 huesos más cercanos por vértice. */
    {
        static const int bone_seg[H3D_BONE_COUNT][2] = {
            { J_PELVIS, J_SPINE }, { J_SPINE, J_NECK }, { J_NECK, J_HEAD },
            { J_L_SHOULDER, J_L_ELBOW }, { J_L_ELBOW, J_L_WRIST },
            { J_R_SHOULDER, J_R_ELBOW }, { J_R_ELBOW, J_R_WRIST },
            { J_L_HIP, J_L_KNEE }, { J_L_KNEE, J_L_ANKLE },
            { J_R_HIP, J_R_KNEE }, { J_R_KNEE, J_R_ANKLE }
        };
        for (int i = 0; i < vert_idx; ++i) {
            float *p = &out->positions[i * 3];
            float best_d[4] = { 1e9f, 1e9f, 1e9f, 1e9f };
            int best_j[4] = { J_PELVIS, J_PELVIS, J_PELVIS, J_PELVIS };
            for (int k = 0; k < H3D_BONE_COUNT; ++k) {
                const float *a0 = out->skeleton.pos[bone_seg[k][0]];
                const float *b0 = out->skeleton.pos[bone_seg[k][1]];
                float d = h3d_dist_point_to_seg3(p, a0, b0);
                for (int s = 0; s < 4; ++s) {
                    if (d < best_d[s]) {
                        for (int t = 3; t > s; --t) {
                            best_d[t] = best_d[t - 1];
                            best_j[t] = best_j[t - 1];
                        }
                        best_d[s] = d;
                        best_j[s] = bone_seg[k][0];
                        break;
                    }
                }
            }
            float sum = 0.0f, w[4];
            for (int s = 0; s < 4; ++s) {
                w[s] = 1.0f / (best_d[s] * best_d[s] + 1e-4f);
                sum += w[s];
            }
            for (int s = 0; s < 4; ++s) {
                out->skin_joints[i * 4 + s] = (uint16_t)best_j[s];
                out->skin_weights[i * 4 + s] = w[s] / sum;
            }
        }
    }

    /* 5) Normales acumuladas por cara y normalizadas. */
    for (int t = 0; t < tri_idx; ++t) {
        int ia = out->indices[t * 3 + 0];
        int ib = out->indices[t * 3 + 1];
        int ic = out->indices[t * 3 + 2];
        float *pa = &out->positions[ia * 3];
        float *pb = &out->positions[ib * 3];
        float *pc = &out->positions[ic * 3];
        float ux = pb[0] - pa[0], uy = pb[1] - pa[1], uz = pb[2] - pa[2];
        float vx = pc[0] - pa[0], vy = pc[1] - pa[1], vz = pc[2] - pa[2];
        float nx = uy * vz - uz * vy;
        float ny = uz * vx - ux * vz;
        float nz = ux * vy - uy * vx;
        for (int k = 0; k < 3; ++k) {
            int vi = out->indices[t * 3 + k];
            out->normals[vi * 3 + 0] += nx;
            out->normals[vi * 3 + 1] += ny;
            out->normals[vi * 3 + 2] += nz;
        }
    }
    for (int i = 0; i < vert_idx; ++i) {
        float nx = out->normals[i * 3 + 0];
        float ny = out->normals[i * 3 + 1];
        float nz = out->normals[i * 3 + 2];
        float len = sqrtf(nx * nx + ny * ny + nz * nz);
        if (len > 1e-6f) {
            out->normals[i * 3 + 0] = nx / len;
            out->normals[i * 3 + 1] = ny / len;
            out->normals[i * 3 + 2] = nz / len;
        } else {
            out->normals[i * 3 + 0] = 0.0f;
            out->normals[i * 3 + 1] = 0.0f;
            out->normals[i * 3 + 2] = 1.0f;
        }
    }

    out->vertex_count = vert_idx;
    out->triangle_count = tri_idx;
    free(front_id);
    free(back_id);
    
    free(raw_mask);
    free(clean_mask);
    free(dist);
    free(front_depth);
    free(back_depth);
    
    return 0;
}

/* --- Exportación .obj --------------------------------------------------- */

int h3d_export_obj(const H3D_Mesh *mesh, const char *path) {
    if (!mesh || !path || mesh->vertex_count == 0) return -1;
    
    FILE *f = fopen(path, "w");
    if (!f) return -2;
    
    fprintf(f, "# Human3D Mesh - %d vertices, %d triangles\n",
            mesh->vertex_count, mesh->triangle_count);
    fprintf(f, "o human_mesh\n");
    
    /* Vertices */
    for (int i = 0; i < mesh->vertex_count; ++i) {
        fprintf(f, "v %f %f %f\n",
                mesh->positions[i * 3 + 0],
                mesh->positions[i * 3 + 1],
                mesh->positions[i * 3 + 2]);
    }
    
    /* Normales */
    for (int i = 0; i < mesh->vertex_count; ++i) {
        fprintf(f, "vn %f %f %f\n",
                mesh->normals[i * 3 + 0],
                mesh->normals[i * 3 + 1],
                mesh->normals[i * 3 + 2]);
    }
    
    /* UVs */
    for (int i = 0; i < mesh->vertex_count; ++i) {
        fprintf(f, "vt %f %f\n",
                mesh->texcoords[i * 2 + 0],
                mesh->texcoords[i * 2 + 1]);
    }
    
    /* Caras con índice de vértice, UV y normal. */
    for (int t = 0; t < mesh->triangle_count; ++t) {
        int a = mesh->indices[t * 3 + 0] + 1;
        int b = mesh->indices[t * 3 + 1] + 1;
        int c = mesh->indices[t * 3 + 2] + 1;
        fprintf(f, "f %d/%d/%d %d/%d/%d %d/%d/%d\n",
                a, a, a, b, b, b, c, c, c);
    }
    
    fprintf(f, "\n# Mesh generated by Avatar Training Suite\n");
    
    fclose(f);
    return 0;
}

/* --- Exportación .glb (placeholder) ------------------------------------- */

int h3d_export_glb(const H3D_Mesh *mesh, const char *path) {
    /* Implementación completa requiere glTF 2.0 binary writer */
    (void)mesh;
    (void)path;
    fprintf(stderr, "GLB export: TODO - requires glTF binary writer\n");
    return 0;
}
