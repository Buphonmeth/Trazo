/* Actualiza world/normales/mascaras de vista del registro v3 al bin nuevo.
 * Mantiene nodos, anclas, secciones, aristas, triangulos y procedencia de anotacion.
 * Uso: update_registry_for_bin <bin_nuevo> <registro_viejo> <registro_nuevo> <bin_sha>
 */
#include "motor_t3.h"
#include "motor_registro_reticula.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static uint8_t view_mask_of(double nx, double ny, double nz, double x) {
    double nd = -ny;
    double ax = fabs(nx), ad = fabs(nd), az = fabs(nz);
    const double tau = 0.35;
    int front = nd > tau, back = nd < -tau;
    int vertical = az > tau;
    double m = ax > ad ? ax : ad;
    int vdom = vertical && az >= m;
    int top = (nz > tau) && vdom, bottom = (nz < -tau) && vdom;
    int lateral = (ax > tau) && (ax > ad) && (fabs(x) > 1e-9);
    int left = lateral && (x < 0), right = lateral && (x > 0);
    uint8_t mask = 0;
    if (front) mask |= 1u;
    if (back) mask |= 2u;
    if (top) mask |= 4u;
    if (bottom) mask |= 8u;
    if (left) mask |= 16u;
    if (right) mask |= 32u;
    return mask;
}

static void cross3(const float *a, const float *b, const float *c, double n[3]) {
    double ux = (double)b[0] - a[0], uy = (double)b[1] - a[1], uz = (double)b[2] - a[2];
    double vx = (double)c[0] - a[0], vy = (double)c[1] - a[1], vz = (double)c[2] - a[2];
    n[0] = uy * vz - uz * vy;
    n[1] = uz * vx - ux * vz;
    n[2] = ux * vy - uy * vx;
}

static int write_registry(FILE *f, const MotorRegistroReticula *reg) {
    const char magic[8] = { 'T', 'R', 'Z', 'R', 'E', 'G', '1', '\0' };
    uint32_t h[6] = { reg->version, reg->n_nodes, reg->n_edges, reg->n_tris, reg->n_sections, MREG_HEADER_BYTES };
    if (fwrite(magic, 1, 8, f) != 8) return 0;
    if (fwrite(h, sizeof(uint32_t), 6, f) != 6) return 0;
    if (fwrite(reg->candidate_sha, 1, 65, f) != 65) return 0;
    if (fwrite(reg->motor_bin_sha, 1, 65, f) != 65) return 0;
    if (fwrite(reg->npz_sha, 1, 65, f) != 65) return 0;
    if (fwrite(reg->annotation_json_sha, 1, 65, f) != 65) return 0;
    size_t n = reg->n_nodes, ne = reg->n_edges, nt = reg->n_tris;
    if (fwrite(reg->world, sizeof(float), n * 3, f) != n * 3) return 0;
    if (fwrite(reg->ref, sizeof(float), n * 3, f) != n * 3) return 0;
    if (fwrite(reg->section, 1, n, f) != n) return 0;
    if (fwrite(reg->view_mask, 1, n, f) != n) return 0;
    if (fwrite(reg->normal, sizeof(float), n * 3, f) != n * 3) return 0;
    if (fwrite(reg->anchor, sizeof(uint32_t), n, f) != n) return 0;
    if (fwrite(reg->edges, sizeof(uint32_t), ne * 2, f) != ne * 2) return 0;
    if (fwrite(reg->tris, sizeof(uint32_t), nt * 3, f) != nt * 3) return 0;
    if (fwrite(reg->tri_view_mask, 1, nt, f) != nt) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 5) { printf("USO bin_nuevo registro_viejo registro_nuevo bin_sha\n"); return 2; }
    MotorT3 m; memset(&m, 0, sizeof(m));
    if (!motor_t3_load(&m, argv[1])) { printf("REG_UPDATE_BIN_LOAD_FAIL\n"); return 1; }
    MotorRegistroReticula oldr; memset(&oldr, 0, sizeof(oldr));
    if (!motor_registro_reticula_load(&oldr, argv[2])) { printf("REG_UPDATE_OLD_LOAD_FAIL\n"); return 1; }
    size_t n = oldr.n_nodes, nt = oldr.n_tris;
    if ((uint32_t)m.n_kept != oldr.n_nodes) { printf("REG_UPDATE_NODES_MISMATCH\n"); return 1; }
    float *kept = (float *)malloc((size_t)m.n_kept * 3 * sizeof(float));
    if (!kept || !motor_t3_eval_kept(&m, NULL, kept)) { printf("REG_UPDATE_EVAL_FAIL\n"); return 1; }
    uint8_t *old_vmask = (uint8_t *)malloc(n);
    uint8_t *old_tmask = (uint8_t *)malloc(nt);
    if (!old_vmask || !old_tmask) return 1;
    memcpy(old_vmask, oldr.view_mask, n);
    memcpy(old_tmask, oldr.tri_view_mask, nt);
    double max_move = 0.0;
    for (size_t i = 0; i < n; ++i) {
        uint32_t a = oldr.anchor[i];
        if (a >= m.n_kept) { printf("REG_UPDATE_ANCHOR_OUT\n"); return 1; }
        for (int c = 0; c < 3; ++c) {
            float nv = kept[(size_t)a * 3 + c];
            double d = fabs((double)nv - (double)oldr.world[i * 3 + c]);
            if (d > max_move) max_move = d;
            oldr.world[i * 3 + c] = nv;
        }
    }
    /* Normales de vertice ponderadas por area (suma de normales de triangulo). */
    double *vn = (double *)calloc(n * 3, sizeof(double));
    if (!vn) return 1;
    for (size_t t = 0; t < nt; ++t) {
        uint32_t a = oldr.tris[t * 3 + 0], b = oldr.tris[t * 3 + 1], c = oldr.tris[t * 3 + 2];
        double nn[3];
        cross3(&oldr.world[(size_t)a * 3], &oldr.world[(size_t)b * 3], &oldr.world[(size_t)c * 3], nn);
        for (int k = 0; k < 3; ++k) {
            vn[(size_t)a * 3 + k] += nn[k];
            vn[(size_t)b * 3 + k] += nn[k];
            vn[(size_t)c * 3 + k] += nn[k];
        }
    }
    int vmask_changed = 0, tmask_changed = 0;
    for (size_t i = 0; i < n; ++i) {
        double nx = vn[i * 3 + 0], ny = vn[i * 3 + 1], nz = vn[i * 3 + 2];
        double len = sqrt(nx * nx + ny * ny + nz * nz);
        if (!isfinite(len) || len <= 1e-20) { printf("REG_UPDATE_NORMAL_VERTEX_FAIL i=%zu\n", i); return 1; }
        float nn[3] = { (float)(nx / len), (float)(ny / len), (float)(nz / len) };
        memcpy(&oldr.normal[i * 3], nn, sizeof(nn));
        uint8_t mask = view_mask_of(nn[0], nn[1], nn[2], oldr.world[i * 3 + 0]);
        oldr.view_mask[i] = mask;
        if (mask != old_vmask[i]) vmask_changed++;
    }
    for (size_t t = 0; t < nt; ++t) {
        uint32_t a = oldr.tris[t * 3 + 0], b = oldr.tris[t * 3 + 1], c = oldr.tris[t * 3 + 2];
        double nn[3];
        cross3(&oldr.world[(size_t)a * 3], &oldr.world[(size_t)b * 3], &oldr.world[(size_t)c * 3], nn);
        double len = sqrt(nn[0] * nn[0] + nn[1] * nn[1] + nn[2] * nn[2]);
        if (!isfinite(len) || len <= 1e-20) { printf("REG_UPDATE_NORMAL_TRI_FAIL t=%zu\n", t); return 1; }
        double cx = ((double)oldr.world[(size_t)a * 3] + oldr.world[(size_t)b * 3] + oldr.world[(size_t)c * 3]) / 3.0;
        uint8_t mask = view_mask_of(nn[0] / len, nn[1] / len, nn[2] / len, cx);
        oldr.tri_view_mask[t] = mask;
        if (mask != old_tmask[t]) tmask_changed++;
    }
    snprintf(oldr.motor_bin_sha, sizeof(oldr.motor_bin_sha), "%s", argv[4]);
    FILE *f = fopen(argv[3], "wb");
    if (!f) { printf("REG_UPDATE_OPEN_FAIL %s\n", argv[3]); return 1; }
    int wr = write_registry(f, &oldr);
    fclose(f);
    if (!wr) { printf("REG_UPDATE_WRITE_FAIL\n"); return 1; }
    printf("REG_UPDATE_OUT %s world_moved_anchor_max_m=%.9f view_mask_changed_nodes=%d view_mask_changed_tris=%d "
           "motor_bin_sha=%s\n", argv[3], max_move, vmask_changed, tmask_changed, oldr.motor_bin_sha);
    MotorRegistroReticula newr; memset(&newr, 0, sizeof(newr));
    if (!motor_registro_reticula_load(&newr, argv[3])) { printf("REG_UPDATE_VERIFY_LOAD_FAIL\n"); return 1; }
    float ge = -1.0f;
    int vok = motor_registro_reticula_verificar_modelo(&newr, &m, &ge);
    printf("REG_UPDATE_VERIFY ok=%d max_geom_err_m=%.9f nodes=%u edges=%u tris=%u\n", vok, (double)ge,
           (unsigned)newr.n_nodes, (unsigned)newr.n_edges, (unsigned)newr.n_tris);
    MotorRegistroMedidas mo, mn; memset(&mo, 0, sizeof(mo)); memset(&mn, 0, sizeof(mn));
    int mok1 = motor_registro_reticula_medidas(&oldr, &mo);
    int mok2 = motor_registro_reticula_medidas(&newr, &mn);
    if (mok1 && mok2) {
        printf("REG_UPDATE_MEDIDAS ok=1 r1_bust_w=%.5f->%.5f r1_bust_d=%.5f->%.5f r2_hip_w=%.5f->%.5f "
               "r2_hip_d=%.5f->%.5f r4_waist_w=%.5f->%.5f r4_waist_d=%.5f->%.5f r5_hip_over_thigh=%.5f->%.5f "
               "r6_cleft=%.6f->%.6f\n",
               mo.r1_bust_width_m, mn.r1_bust_width_m, mo.r1_bust_depth_m, mn.r1_bust_depth_m,
               mo.r2_hip_width_m, mn.r2_hip_width_m, mo.r2_hip_depth_m, mn.r2_hip_depth_m,
               mo.r4_waist_width_m, mn.r4_waist_width_m, mo.r4_waist_depth_m, mn.r4_waist_depth_m,
               mo.r5_hip_over_thigh_width, mn.r5_hip_over_thigh_width, mo.r6_cleft_reticula_m, mn.r6_cleft_reticula_m);
    }
    free(vn); free(old_vmask); free(old_tmask); free(kept);
    motor_registro_reticula_free(&oldr); motor_registro_reticula_free(&newr); motor_t3_free(&m);
    return vok ? 0 : 3;
}
