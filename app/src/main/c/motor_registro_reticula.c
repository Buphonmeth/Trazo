/**
 * @file motor_registro_reticula.c
 * @brief Carga el registro anotado de la retícula, lo conecta al .bin actual
 *        y calcula las medidas geométricas R1–R6 de la retícula.
 *
 * El registro lo genera tools/trazo_registro_reticula_bin.py desde la
 * anotación actual del candidato. Este módulo no modifica el modelo ni el
 * estado: verifica posiciones y anclas contra motor_t3_eval_kept, puede evaluar
 * los nodos etiquetados con la pose/morphs del T3, sustituye p->section_t3 en
 * los pares de MotorReticula (la inferencia filtra por esa sección) y calcula
 * medidas geométricas de las secciones anotadas.
 * Las medidas R1–R6 de retícula NO están validadas ni activan gates.
 */
#include "motor_registro_reticula.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#ifdef _WIN32
#include <direct.h>
#endif

#define SEC_PECHO 2
#define SEC_CINTURA 3
#define SEC_CADERA 4
#define SEC_MUSLO_L 11
#define SEC_MUSLO_R 12
#define SEC_PANT_L 13
#define SEC_PANT_R 14

static void mkdir_parent(const char *path) {
    if (!path) return;
    char buf[1400];
    snprintf(buf, sizeof(buf), "%s", path);
    char *a = strrchr(buf, '\\');
    char *b = strrchr(buf, '/');
    char *cut = (a && (!b || a > b)) ? a : b;
    if (!cut) return;
    *cut = '\0';
#ifdef _WIN32
    _mkdir(buf);
#else
    (void)buf;
#endif
}

void motor_registro_reticula_free(MotorRegistroReticula *reg) {
    if (!reg) return;
    free(reg->world); free(reg->ref); free(reg->section);
    free(reg->view_mask); free(reg->normal); free(reg->anchor);
    free(reg->edges); free(reg->tris); free(reg->tri_view_mask);
    memset(reg, 0, sizeof(*reg));
}

const char *motor_registro_reticula_view_code(int view) {
    static const char *codes[MREG_VIEWS] = {
        "FRONT", "BACK", "TOP", "BOTTOM", "LEFT", "RIGHT"};
    return view >= 0 && view < MREG_VIEWS ? codes[view] : "NONE";
}

const char *motor_registro_reticula_view_label_es(int view) {
    static const char *labels[MREG_VIEWS] = {
        "frontal", "trasero", "superior", "inferior",
        "lateral izquierdo", "lateral derecho"};
    return view >= 0 && view < MREG_VIEWS ? labels[view] : "sin direccion";
}

int motor_registro_reticula_load(MotorRegistroReticula *reg, const char *path) {
    if (!reg || !path) return 0;
    memset(reg, 0, sizeof(*reg));
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    char magic[8];
    uint32_t h[6];
    int ok = 0;
    if (fread(magic, 1, 8, f) != 8 || memcmp(magic, MREG_MAGIC, 7) != 0) goto done;
    if (fread(h, sizeof(uint32_t), 6, f) != 6) goto done;
    if (h[0] != MREG_VERSION || h[1] == 0 || h[1] > 1000000u || h[2] > 4000000u || h[3] > 4000000u ||
        h[4] != MREG_SECTIONS || h[5] != MREG_HEADER_BYTES) goto done;
    if (fread(reg->candidate_sha, 1, 65, f) != 65 || fread(reg->motor_bin_sha, 1, 65, f) != 65 ||
        fread(reg->npz_sha, 1, 65, f) != 65 || fread(reg->annotation_json_sha, 1, 65, f) != 65) goto done;
    reg->candidate_sha[64] = reg->motor_bin_sha[64] = reg->npz_sha[64] = reg->annotation_json_sha[64] = '\0';
    reg->version = h[0];
    reg->n_nodes = h[1]; reg->n_edges = h[2]; reg->n_tris = h[3]; reg->n_sections = h[4];
    size_t n = (size_t)reg->n_nodes, ne = (size_t)reg->n_edges, nt = (size_t)reg->n_tris;
    reg->world = (float *)malloc(n * 3 * sizeof(float));
    reg->ref = (float *)malloc(n * 3 * sizeof(float));
    reg->section = (uint8_t *)malloc(n * sizeof(uint8_t));
    reg->view_mask = (uint8_t *)malloc(n * sizeof(uint8_t));
    reg->normal = (float *)malloc(n * 3 * sizeof(float));
    reg->anchor = (uint32_t *)malloc(n * sizeof(uint32_t));
    reg->edges = (uint32_t *)malloc(ne * 2 * sizeof(uint32_t));
    reg->tris = (uint32_t *)malloc(nt * 3 * sizeof(uint32_t));
    reg->tri_view_mask = (uint8_t *)malloc(nt * sizeof(uint8_t));
    if (!reg->world || !reg->ref || !reg->section || !reg->view_mask || !reg->normal ||
        !reg->anchor || !reg->edges || !reg->tris || !reg->tri_view_mask) goto done;
    if (fread(reg->world, sizeof(float), n * 3, f) != n * 3) goto done;
    if (fread(reg->ref, sizeof(float), n * 3, f) != n * 3) goto done;
    if (fread(reg->section, 1, n, f) != n) goto done;
    if (fread(reg->view_mask, 1, n, f) != n) goto done;
    if (fread(reg->normal, sizeof(float), n * 3, f) != n * 3) goto done;
    if (fread(reg->anchor, sizeof(uint32_t), n, f) != n) goto done;
    if (fread(reg->edges, sizeof(uint32_t), ne * 2, f) != ne * 2) goto done;
    if (fread(reg->tris, sizeof(uint32_t), nt * 3, f) != nt * 3) goto done;
    if (fread(reg->tri_view_mask, 1, nt, f) != nt) goto done;
    uint8_t *seen_anchor = (uint8_t *)calloc(n, 1);
    if (!seen_anchor) goto done;
    int labels_ok = 1;
    for (size_t i = 0; i < n; ++i) {
        if (reg->section[i] >= MREG_SECTIONS) { labels_ok = 0; break; }
        if (reg->view_mask[i] == 0 || (reg->view_mask[i] & ~0x3Fu) != 0) { labels_ok = 0; break; }
        if (reg->anchor[i] >= reg->n_nodes || seen_anchor[reg->anchor[i]]) { labels_ok = 0; break; }
        seen_anchor[reg->anchor[i]] = 1;
        double nx = reg->normal[i * 3 + 0], ny = reg->normal[i * 3 + 1];
        double nz = reg->normal[i * 3 + 2];
        double len = sqrt(nx * nx + ny * ny + nz * nz);
        if (!isfinite(len) || fabs(len - 1.0) > 0.01) { labels_ok = 0; break; }
    }
    free(seen_anchor);
    if (!labels_ok) goto done;
    for (size_t i = 0; i < ne * 2; ++i)
        if (reg->edges[i] >= reg->n_nodes) goto done;
    for (size_t i = 0; i < nt * 3; ++i)
        if (reg->tris[i] >= reg->n_nodes) goto done;
    for (size_t i = 0; i < nt; ++i)
        if (reg->tri_view_mask[i] == 0 || (reg->tri_view_mask[i] & ~0x3Fu) != 0) goto done;
    reg->loaded = 1;
    ok = 1;
done:
    fclose(f);
    if (!ok) motor_registro_reticula_free(reg);
    return ok;
}

int motor_registro_reticula_verificar_modelo(const MotorRegistroReticula *reg,
                                             const MotorT3 *m, float *out_max_err_m) {
    if (!reg || !reg->loaded || !m) return 0;
    if (out_max_err_m) *out_max_err_m = -1.0f;
    if ((uint32_t)m->n_kept != reg->n_nodes) return 0;
    float *out = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    if (!out) return 0;
    if (!motor_t3_eval_kept(m, NULL, out)) { free(out); return 0; }
    float maxd = 0.0f;
    for (size_t i = 0; i < reg->n_nodes; ++i) {
        uint32_t a = reg->anchor[i];
        if (a >= m->n_kept) { free(out); return 0; }
        for (int c = 0; c < 3; ++c) {
            float d = fabsf(out[(size_t)a * 3 + c] - reg->world[i * 3 + c]);
            if (!isfinite(d)) { free(out); return 0; }
            if (d > maxd) maxd = d;
        }
    }
    free(out);
    if (out_max_err_m) *out_max_err_m = maxd;
    return maxd <= MREG_TOL_GEOM_M;
}

int motor_registro_reticula_eval_pose(const MotorRegistroReticula *reg,
                                      const MotorT3 *m, const MotorT3Pose *pose,
                                      const float *values, float *out_world) {
    if (!reg || !reg->loaded || !m || !pose || !pose->bone_mats || !out_world) return 0;
    if ((uint32_t)m->n_kept != reg->n_nodes) return 0;
    float *kept = (float *)malloc((size_t)m->n_kept * 3 * sizeof(float));
    if (!kept) return 0;
    int ok = motor_t3_eval_kept_pose(m, pose, values, kept);
    if (ok) {
        for (uint32_t i = 0; i < reg->n_nodes; ++i) {
            uint32_t a = reg->anchor[i];
            if (a >= m->n_kept) { ok = 0; break; }
            out_world[(size_t)i * 3 + 0] = kept[(size_t)a * 3 + 0];
            out_world[(size_t)i * 3 + 1] = kept[(size_t)a * 3 + 1];
            out_world[(size_t)i * 3 + 2] = kept[(size_t)a * 3 + 2];
        }
    }
    free(kept);
    return ok;
}

int motor_registro_reticula_aplicar_secciones(MotorReticula *r,
                                              const MotorRegistroReticula *reg) {
    if (!r || !r->pairs || !reg || !reg->loaded) return 0;
    int applied = 0;
    for (int i = 0; i < r->n_pairs; ++i) {
        MotorPair *p = &r->pairs[i];
        if (p->type != 1 || p->t3_idx < 0 || (uint32_t)p->t3_idx >= reg->n_nodes) continue;
        p->section_t3 = (int)reg->section[p->t3_idx];
        applied++;
    }
    return applied;
}

typedef struct { float minx, maxx, miny, maxy, minz, maxz; int n; } SecBox;

static int bbox_section(const MotorRegistroReticula *reg, int sec, SecBox *b) {
    memset(b, 0, sizeof(*b));
    b->minx = b->miny = b->minz = 1e30f;
    b->maxx = b->maxy = b->maxz = -1e30f;
    for (uint32_t i = 0; i < reg->n_nodes; ++i) {
        if (reg->section[i] != sec) continue;
        const float *w = &reg->world[(size_t)i * 3];
        if (w[0] < b->minx) b->minx = w[0];
        if (w[0] > b->maxx) b->maxx = w[0];
        if (w[1] < b->miny) b->miny = w[1];
        if (w[1] > b->maxy) b->maxy = w[1];
        if (w[2] < b->minz) b->minz = w[2];
        if (w[2] > b->maxz) b->maxz = w[2];
        b->n++;
    }
    return b->n > 0;
}

int motor_registro_reticula_medidas(const MotorRegistroReticula *reg,
                                    MotorRegistroMedidas *out) {
    if (!reg || !reg->loaded || !out) return 0;
    memset(out, 0, sizeof(*out));
    out->n_nodes = (int)reg->n_nodes; out->n_edges = (int)reg->n_edges;
    out->n_tris = (int)reg->n_tris; out->n_sections = (int)reg->n_sections;
    for (uint32_t i = 0; i < reg->n_nodes; ++i) {
        if (reg->section[i] < MREG_SECTIONS) out->n_section_nodes[reg->section[i]]++;
        for (int d = 0; d < MREG_VIEWS; ++d)
            if (reg->view_mask[i] & (1u << d)) out->n_view_nodes[d]++;
        if ((reg->view_mask[i] & (reg->view_mask[i] - 1u)) != 0) out->n_multi_view_nodes++;
        out->n_anchored_nodes++;
    }
    for (uint32_t t = 0; t < reg->n_tris; ++t)
        for (int d = 0; d < MREG_VIEWS; ++d)
            if (reg->tri_view_mask[t] & (1u << d)) out->n_view_tris[d]++;
    for (uint32_t t = 0; t < reg->n_tris; ++t)
        if ((reg->tri_view_mask[t] & (reg->tri_view_mask[t] - 1u)) != 0) out->n_multi_view_tris++;
    SecBox pecho, cadera, muslo_l, muslo_r, pant_l, pant_r, cintura;
    if (!bbox_section(reg, SEC_PECHO, &pecho) || !bbox_section(reg, SEC_CADERA, &cadera) ||
        !bbox_section(reg, SEC_CINTURA, &cintura) || !bbox_section(reg, SEC_MUSLO_L, &muslo_l) ||
        !bbox_section(reg, SEC_MUSLO_R, &muslo_r) || !bbox_section(reg, SEC_PANT_L, &pant_l) ||
        !bbox_section(reg, SEC_PANT_R, &pant_r)) return 0;
    out->r1_bust_width_m = pecho.maxx - pecho.minx;
    out->r1_bust_depth_m = pecho.maxy - pecho.miny;
    out->r1_bust_projection_front_m = -pecho.miny;
    out->r3_thigh_width_left_m = muslo_l.maxx - muslo_l.minx;
    out->r3_thigh_width_right_m = muslo_r.maxx - muslo_r.minx;
    out->r3_calf_width_left_m = pant_l.maxx - pant_l.minx;
    out->r3_calf_width_right_m = pant_r.maxx - pant_r.minx;
    out->r4_waist_width_m = cintura.maxx - cintura.minx;
    out->r4_waist_depth_m = cintura.maxy - cintura.miny;
    /* Cadera: sección CADERA + nodos MUSLO en la misma banda z (la sección
     * CADERA sola no incluye los laterales de la cadera). Sin brazos/manos. */
    float hminx = 1e30f, hmaxx = -1e30f, hminy = 1e30f, hmaxy = -1e30f;
    for (uint32_t i = 0; i < reg->n_nodes; ++i) {
        int s = reg->section[i];
        const float *w = &reg->world[(size_t)i * 3];
        if (!((s == SEC_CADERA) || (s == SEC_MUSLO_L) || (s == SEC_MUSLO_R))) continue;
        if (w[2] < cadera.minz || w[2] > cadera.maxz) continue;
        if (w[0] < hminx) hminx = w[0];
        if (w[0] > hmaxx) hmaxx = w[0];
        if (w[1] < hminy) hminy = w[1];
        if (w[1] > hmaxy) hmaxy = w[1];
    }
    out->r2_hip_width_m = hmaxx - hminx;
    out->r2_hip_depth_m = hmaxy - hminy;
    out->r2_glute_projection_back_m = hmaxy;
    if (out->r2_hip_width_m > 1e-6f) out->r4_waist_over_hip_width = out->r4_waist_width_m / out->r2_hip_width_m;
    if (out->r1_bust_width_m > 1e-6f) out->r5_hip_over_bust_width = out->r2_hip_width_m / out->r1_bust_width_m;
    float thigh_avg = 0.5f * (out->r3_thigh_width_left_m + out->r3_thigh_width_right_m);
    float calf_avg = 0.5f * (out->r3_calf_width_left_m + out->r3_calf_width_right_m);
    if (thigh_avg > 1e-6f) out->r5_hip_over_thigh_width = out->r2_hip_width_m / thigh_avg;
    if (calf_avg > 1e-6f) out->r5_hip_over_calf_width = out->r2_hip_width_m / calf_avg;
    /* R6 geométrico de retícula: banda del ápice frontal del PECHO (±3 cm z),
     * centro |x|<=2 cm vs flancos mediales 4–10 cm; retroceso del centro
     * respecto al flanco frontal (m). NO es el proxy de luminancia R6. */
    float apex_y = 1e30f, apex_z = 0.0f;
    for (uint32_t i = 0; i < reg->n_nodes; ++i) {
        if (reg->section[i] != SEC_PECHO) continue;
        float y = reg->world[(size_t)i * 3 + 1];
        if (y < apex_y) { apex_y = y; apex_z = reg->world[(size_t)i * 3 + 2]; }
    }
    float cy = 1e30f, sy = 1e30f;
    int nc = 0, ns = 0;
    for (uint32_t i = 0; i < reg->n_nodes; ++i) {
        if (reg->section[i] != SEC_PECHO) continue;
        const float *w = &reg->world[(size_t)i * 3];
        if (fabsf(w[2] - apex_z) > 0.03f) continue;
        float ax = fabsf(w[0]);
        if (ax <= 0.02f) { if (w[1] < cy) cy = w[1]; nc++; }
        else if (ax >= 0.04f && ax <= 0.10f) { if (w[1] < sy) sy = w[1]; ns++; }
    }
    out->r6_cleft_apex_z_m = apex_z;
    out->r6_cleft_center_nodes = nc;
    out->r6_cleft_side_nodes = ns;
    int cleft_ok = (nc > 0 && ns > 0 && cy < 1e29f && sy < 1e29f);
    if (cleft_ok) out->r6_cleft_reticula_m = cy - sy;
    out->ok = (!(out->r1_bust_width_m <= 0.0f) && !(out->r1_bust_depth_m <= 0.0f) &&
               !(out->r2_hip_width_m <= 0.0f) && !(out->r3_thigh_width_left_m <= 0.0f) &&
               !(out->r3_thigh_width_right_m <= 0.0f) && !(out->r3_calf_width_left_m <= 0.0f) &&
               !(out->r3_calf_width_right_m <= 0.0f) && !(out->r4_waist_width_m <= 0.0f) &&
               out->r5_hip_over_bust_width > 0.0f && out->r5_hip_over_thigh_width > 0.0f &&
               out->r5_hip_over_calf_width > 0.0f && cleft_ok);
    return out->ok;
}

int motor_registro_reticula_write_json(const MotorRegistroReticula *reg,
                                       const MotorRegistroMedidas *med,
                                       const char *path, int section_overrides) {
    if (!reg || !reg->loaded || !med || !path) return 0;
    mkdir_parent(path);
    FILE *f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f,
        "{\n"
        "  \"schema\": \"trazo.reticula_modelo_medidas/1\",\n"
        "  \"status\": \"MEDIDAS_GEOMETRICAS_DE_RETICULA_CONECTADAS_AL_MODELO\",\n"
        "  \"source\": {\"candidate_sha256\": \"%s\", \"motor_bin_sha256\": \"%s\", \"npz_sha256\": \"%s\", \"annotation_json_sha256\": \"%s\"},\n"
        "  \"registry_version\": %u,\n"
        "  \"counts\": {\"nodes\": %u, \"edges\": %u, \"triangles\": %u, \"sections\": %u, \"section_overrides\": %d},\n"
        "  \"views\": {\"mask\": \"RET_FRONT|RET_BACK|RET_TOP|RET_BOTTOM|RET_LEFT|RET_RIGHT\", \"threshold\": %.2f, \"node_counts\": {\"front\": %d, \"back\": %d, \"top\": %d, \"bottom\": %d, \"left\": %d, \"right\": %d}, \"triangle_counts\": {\"front\": %d, \"back\": %d, \"top\": %d, \"bottom\": %d, \"left\": %d, \"right\": %d}, \"multi_node\": %d, \"multi_triangle\": %d, \"anchors\": {\"nodes\": %d, \"kind\": \"t3_kept_vertex_index\"}},\n"
        "  \"R1_reticula_geometria\": {\"bust_width_m\": %.6f, \"bust_depth_m\": %.6f, \"bust_projection_front_m\": %.6f, \"section_nodes_PECHO\": %d},\n"
        "  \"R2_reticula_geometria\": {\"hip_width_m\": %.6f, \"hip_depth_m\": %.6f, \"glute_projection_back_m\": %.6f, \"section_nodes_CADERA\": %d},\n"
        "  \"R3_reticula_geometria\": {\"thigh_width_left_m\": %.6f, \"thigh_width_right_m\": %.6f, \"calf_width_left_m\": %.6f, \"calf_width_right_m\": %.6f, \"section_nodes_MUSLO_L\": %d, \"section_nodes_MUSLO_R\": %d, \"section_nodes_PANTORRILLA_L\": %d, \"section_nodes_PANTORRILLA_R\": %d},\n"
        "  \"R4_reticula_geometria\": {\"waist_width_m\": %.6f, \"waist_depth_m\": %.6f, \"waist_over_hip_width\": %.6f, \"section_nodes_CINTURA\": %d},\n"
        "  \"R5_reticula_geometria\": {\"hip_over_bust_width\": %.6f, \"hip_over_thigh_width\": %.6f, \"hip_over_calf_width\": %.6f},\n"
        "  \"R6_reticula_geometria\": {\"cleft_reticula_m\": %.6f, \"cleft_apex_z_m\": %.6f, \"center_nodes\": %d, \"side_nodes\": %d, \"note\": \"retroceso del centro del PECHO frente a flancos mediales; geometria de reticula, NO es el proxy de luminancia R6\"},\n"
        "  \"validated\": false,\n"
        "  \"measurement_fit\": false,\n"
        "  \"r7_applied_px\": 0,\n"
        "  \"note\": \"Medidas R1-R6 de la reticula conectada al modelo actual; no estan validadas, no sustituyen los proxies R1-R6 ni desbloquean R7.\"\n"
        "}\n",
        reg->candidate_sha, reg->motor_bin_sha, reg->npz_sha, reg->annotation_json_sha,
        reg->version,
        reg->n_nodes, reg->n_edges, reg->n_tris, reg->n_sections, section_overrides,
        (double)MREG_VIEW_THRESHOLD,
        med->n_view_nodes[0], med->n_view_nodes[1], med->n_view_nodes[2],
        med->n_view_nodes[3], med->n_view_nodes[4], med->n_view_nodes[5],
        med->n_view_tris[0], med->n_view_tris[1], med->n_view_tris[2],
        med->n_view_tris[3], med->n_view_tris[4], med->n_view_tris[5],
        med->n_multi_view_nodes, med->n_multi_view_tris,
        med->n_anchored_nodes,
        med->r1_bust_width_m, med->r1_bust_depth_m, med->r1_bust_projection_front_m, med->n_section_nodes[SEC_PECHO],
        med->r2_hip_width_m, med->r2_hip_depth_m, med->r2_glute_projection_back_m, med->n_section_nodes[SEC_CADERA],
        med->r3_thigh_width_left_m, med->r3_thigh_width_right_m, med->r3_calf_width_left_m, med->r3_calf_width_right_m,
        med->n_section_nodes[SEC_MUSLO_L], med->n_section_nodes[SEC_MUSLO_R], med->n_section_nodes[SEC_PANT_L], med->n_section_nodes[SEC_PANT_R],
        med->r4_waist_width_m, med->r4_waist_depth_m, med->r4_waist_over_hip_width, med->n_section_nodes[SEC_CINTURA],
        med->r5_hip_over_bust_width, med->r5_hip_over_thigh_width, med->r5_hip_over_calf_width,
        med->r6_cleft_reticula_m, med->r6_cleft_apex_z_m, med->r6_cleft_center_nodes, med->r6_cleft_side_nodes);
    int close_ok = (fclose(f) == 0);
    return close_ok;
}

int motor_registro_reticula_autotest(const char *model_path, const char *registry_path) {
    MotorT3 m; MotorRegistroReticula reg; MotorRegistroMedidas med;
    memset(&m, 0, sizeof(m)); memset(&reg, 0, sizeof(reg)); memset(&med, 0, sizeof(med));
    if (!motor_t3_load(&m, model_path)) {
        printf("MOTOR_REGISTRO_RETICULA_LOAD_MODEL_FAIL\n");
        return 0;
    }
    if (!motor_registro_reticula_load(&reg, registry_path)) {
        printf("MOTOR_REGISTRO_RETICULA_LOAD_REG_FAIL\n");
        motor_t3_free(&m);
        return 0;
    }
    float geom_err = -1.0f;
    int vm = motor_registro_reticula_verificar_modelo(&reg, &m, &geom_err);
    int idxs[8] = {0, 100, 1000, 5000, 10000, (int)reg.n_nodes - 1, 42, 777};
    MotorPair pp[8]; memset(pp, 0, sizeof(pp));
    MotorReticula rr; memset(&rr, 0, sizeof(rr));
    rr.pairs = pp; rr.n_pairs = 8;
    for (int i = 0; i < 8; ++i) {
        pp[i].type = 1;
        pp[i].t3_idx = idxs[i] % (int)reg.n_nodes;
        pp[i].section_t3 = -1;
    }
    int over = motor_registro_reticula_aplicar_secciones(&rr, &reg);
    int match = (over == 8);
    for (int i = 0; i < 8 && match; ++i)
        if (pp[i].section_t3 != (int)reg.section[pp[i].t3_idx]) match = 0;
    int medok = motor_registro_reticula_medidas(&reg, &med);
    int nodes_marked = 0, tris_marked = 0;
    for (uint32_t i = 0; i < reg.n_nodes; ++i)
        if (reg.view_mask[i] != 0) nodes_marked++;
    for (uint32_t t = 0; t < reg.n_tris; ++t)
        if (reg.tri_view_mask[t] != 0) tris_marked++;
    int labels_ok = (nodes_marked == (int)reg.n_nodes && tris_marked == (int)reg.n_tris &&
                     med.n_anchored_nodes == (int)reg.n_nodes);
    printf("MOTOR_REGISTRO_RETICULA_OK nodes=%u edges=%u tris=%u sections=%u geom_err_m=%.9f overrides=%d overrides_match=%d med_ok=%d version=%u anchors=%d\n",
           reg.n_nodes, reg.n_edges, reg.n_tris, reg.n_sections, (double)geom_err, over, match, medok,
           reg.version, med.n_anchored_nodes);
    printf("MOTOR_REGISTRO_RETICULA_MASCARA nodos front=%d back=%d top=%d bottom=%d left=%d right=%d multi=%d marcados=%d triangulos front=%d back=%d top=%d bottom=%d left=%d right=%d multi=%d marcados=%d\n",
           med.n_view_nodes[0], med.n_view_nodes[1], med.n_view_nodes[2],
           med.n_view_nodes[3], med.n_view_nodes[4], med.n_view_nodes[5],
           med.n_multi_view_nodes, nodes_marked,
           med.n_view_tris[0], med.n_view_tris[1], med.n_view_tris[2],
           med.n_view_tris[3], med.n_view_tris[4], med.n_view_tris[5],
           med.n_multi_view_tris, tris_marked);
    printf("MOTOR_REGISTRO_RETICULA_MEDIDAS R1_bust_width=%.4f R1_bust_projection=%.4f R2_hip_width=%.4f R2_glute_proj=%.4f R3_thigh_L=%.4f R3_calf_L=%.4f R4_waist_width=%.4f R5_hip_over_bust=%.4f R6_cleft=%.4f\n",
           (double)med.r1_bust_width_m, (double)med.r1_bust_projection_front_m, (double)med.r2_hip_width_m,
           (double)med.r2_glute_projection_back_m, (double)med.r3_thigh_width_left_m, (double)med.r3_calf_width_left_m,
           (double)med.r4_waist_width_m, (double)med.r5_hip_over_bust_width, (double)med.r6_cleft_reticula_m);
    int ok = vm && reg.loaded && over == 8 && match && medok && med.ok && labels_ok;
    printf("MOTOR_REGISTRO_RETICULA_%s\n", ok ? "PASS" : "FAIL");
    motor_registro_reticula_free(&reg);
    motor_t3_free(&m);
    return ok;
}
