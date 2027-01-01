/**
 * @file motor_pose_bench.c
 * @brief Banco sintético reproducible de pose/cámara para el solver C del T3.
 *
 * El banco no usa el solver para construir la verdad: aplica rotaciones de
 * huesos declaradas sobre el rig y una cámara ortográfica 3D conocida, evalúa
 * la malla real y rasteriza su silueta con z-buffer. Después ejecuta los
 * solvers 2D y 3D sobre las 15 articulaciones (con ruido o corrupción) y mide
 * contra la verdad. La misma T3 es phantom de desarrollo; no es base aprobada.
 *
 * El banco midió el corte provisional de IoU 0,91; su holdout se usa para
 * comprobar el corte, no para elegirlo. PENDIENTE: añadir el término de silueta
 * al refinamiento de pose y validar con más poses y fotos reales.
 */
#include "motor_pose_bench.h"
#include "motor_t3.h"

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#define BENCH_MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#define BENCH_MKDIR(p) mkdir((p), 0777)
#endif

#define BENCH_CASES 48
#define BENCH_W 384
#define BENCH_H 576
#define BENCH_PI 3.14159265358979323846
#define BENCH_OUT "docs\\references\\motor_proporciones\\t3_rgb_v2\\pose_bench_R1"

typedef struct {
    int id, split, kind, mode;
    float noise_px;
    double cam_rot[3];
    double bone_rot[MOTOR_T3_NCONSTR][3];
    double cam_scale, cam_tx, cam_ty;
    MotorT3Pose truth;
    float obs[MOTOR_T3_NJOINTS * 2];
    int solve2, solve3, ok2, ok3, cam3d;
    int truth_px, fit3_px;
    double rms2, rms3, quality2, quality3, depth3;
    double joint2_mean_m, joint2_max_m;
    double joint3_mean_m, joint3_max_m;
    double cam_err3_deg, scale_err3_rel;
    double iou2, iou3;
} BenchCase;

typedef struct {
    int n, accepted2, accepted3;
    double sum_rms2, sum_rms3, sum_joint3, sum_iou2, sum_iou3;
    double sum_quality3;
} BenchAgg;

static uint32_t bench_rng(uint32_t *s) {
    uint32_t x = *s;
    x ^= x << 13; x ^= x >> 17; x ^= x << 5;
    *s = x;
    return x;
}

static double bench_uniform(uint32_t *s) {
    return ((double)bench_rng(s) + 1.0) / 4294967297.0;
}

static double bench_signed(uint32_t *s) {
    return 2.0 * bench_uniform(s) - 1.0;
}

static double bench_gauss(uint32_t *s) {
    double u1 = bench_uniform(s), u2 = bench_uniform(s);
    if (u1 < 1e-15) u1 = 1e-15;
    return sqrt(-2.0 * log(u1)) * cos(2.0 * BENCH_PI * u2);
}

static void bench_rotvec(const double r[3], double R[3][3]) {
    double a = sqrt(r[0] * r[0] + r[1] * r[1] + r[2] * r[2]);
    if (a < 1e-12) {
        memset(R, 0, 9 * sizeof(double));
        R[0][0] = R[1][1] = R[2][2] = 1.0;
        return;
    }
    double x = r[0] / a, y = r[1] / a, z = r[2] / a;
    double c = cos(a), s = sin(a), C = 1.0 - c;
    R[0][0] = c + x * x * C; R[0][1] = x * y * C - z * s; R[0][2] = x * z * C + y * s;
    R[1][0] = y * x * C + z * s; R[1][1] = c + y * y * C; R[1][2] = y * z * C - x * s;
    R[2][0] = z * x * C - y * s; R[2][1] = z * y * C + x * s; R[2][2] = c + z * z * C;
}

/* Verdad: rota el hueso alrededor de su cabeza y arrastra sus descendientes.
 * Usa la misma convención de mundo que el rig; no llama al solver. */
static void bench_rotate_bone(const MotorT3 *m, MotorT3Pose *p, int bone,
                              const double R[3][3]) {
    const float *M = p->bone_mats + (size_t)bone * 16;
    const float *rh = m->bone_rest_head + (size_t)bone * 3;
    float center[3];
    center[0] = M[0] * rh[0] + M[1] * rh[1] + M[2] * rh[2] + M[3];
    center[1] = M[4] * rh[0] + M[5] * rh[1] + M[6] * rh[2] + M[7];
    center[2] = M[8] * rh[0] + M[9] * rh[1] + M[10] * rh[2] + M[11];
    float A[16];
    for (int r = 0; r < 3; ++r) {
        A[r * 4 + 0] = (float)R[r][0];
        A[r * 4 + 1] = (float)R[r][1];
        A[r * 4 + 2] = (float)R[r][2];
        A[r * 4 + 3] = (float)(center[r] -
            (R[r][0] * center[0] + R[r][1] * center[1] + R[r][2] * center[2]));
    }
    A[12] = A[13] = A[14] = 0.0f; A[15] = 1.0f;
    const uint8_t *row = m->desc_mask + (size_t)bone * m->n_bones;
    for (uint32_t d = 0; d < m->n_bones; ++d) {
        if (!row[d]) continue;
        float *D = p->bone_mats + (size_t)d * 16;
        float O[16];
        for (int r = 0; r < 4; ++r)
            for (int c = 0; c < 4; ++c) {
                float s = 0.0f;
                for (int k = 0; k < 4; ++k) s += A[r * 4 + k] * D[k * 4 + c];
                O[r * 4 + c] = s;
            }
        memcpy(D, O, sizeof(O));
    }
}

static void bench_update_joints(const MotorT3 *m, MotorT3Pose *p) {
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        int b = m->joint_bone[j];
        const float *M = p->bone_mats + (size_t)b * 16;
        const float *r = m->joint_rest + (size_t)j * 3;
        p->joints[j][0] = M[0] * r[0] + M[1] * r[1] + M[2] * r[2] + M[3];
        p->joints[j][1] = M[4] * r[0] + M[5] * r[1] + M[6] * r[2] + M[7];
        p->joints[j][2] = M[8] * r[0] + M[9] * r[1] + M[10] * r[2] + M[11];
    }
}

static const char *bench_split_name(int split) {
    return split ? "holdout" : "train";
}

static const char *bench_kind_name(int kind) {
    return kind ? "corrupt" : "clean";
}

static int bench_make_case(const MotorT3 *m, int id, BenchCase *bc) {
    memset(bc, 0, sizeof(*bc));
    bc->id = id;
    bc->split = (id % 4 == 3) ? 1 : 0;
    bc->kind = (id % 3 == 1) ? 1 : 0;
    bc->mode = (id / 2) % 3; /* 0: casi 2D, 1: 3D moderado, 2: 3D fuerte */
    bc->noise_px = (float)(0.5 * (id % 4));
    uint32_t rng = 0x9e3779b9u ^ (uint32_t)(id * 2654435761u) ^ 20261230u;

    double cam_amp_xz = bc->mode == 0 ? 0.0 : (bc->mode == 1 ? 0.20 : 0.38);
    double cam_amp_y = bc->mode == 0 ? 0.45 : (bc->mode == 1 ? 0.40 : 0.50);
    double cam_amp_z = bc->mode == 0 ? 0.0 : (bc->mode == 1 ? 0.12 : 0.22);
    bc->cam_rot[0] = cam_amp_xz * bench_signed(&rng);
    bc->cam_rot[1] = cam_amp_y * bench_signed(&rng);
    bc->cam_rot[2] = cam_amp_z * bench_signed(&rng);

    double bxz = bc->mode == 0 ? 0.0 : (bc->mode == 1 ? 0.12 : 0.24);
    double by = bc->mode == 0 ? 0.25 : (bc->mode == 1 ? 0.32 : 0.40);
    const double bscale[MOTOR_T3_NCONSTR] = { 1.0, 0.85, 1.0, 0.85, 0.90, 0.80, 0.90, 0.80,
                                              0.55, 0.35 };
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        bc->bone_rot[c][0] = bxz * bscale[c] * bench_signed(&rng);
        bc->bone_rot[c][1] = by * bscale[c] * bench_signed(&rng);
        bc->bone_rot[c][2] = bxz * bscale[c] * bench_signed(&rng);
    }

    if (!motor_t3_pose_init(m, &bc->truth)) return 0;
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        double R[3][3];
        bench_rotvec(bc->bone_rot[c], R);
        bench_rotate_bone(m, &bc->truth, (int)m->c_bone[c], R);
    }
    bench_update_joints(m, &bc->truth);

    double Rc[3][3];
    bench_rotvec(bc->cam_rot, Rc);
    double br[3] = { 1.0, 0.0, 0.0 };
    double bu[3] = { 0.0, 0.0, 1.0 };
    double bf[3] = { 0.0, 1.0, 0.0 };
    for (int k = 0; k < 3; ++k) {
        bc->truth.cam_right[k] = Rc[k][0] * br[0] + Rc[k][1] * br[1] + Rc[k][2] * br[2];
        bc->truth.cam_up[k] = Rc[k][0] * bu[0] + Rc[k][1] * bu[1] + Rc[k][2] * bu[2];
        bc->truth.cam_forward[k] = Rc[k][0] * bf[0] + Rc[k][1] * bf[1] + Rc[k][2] * bf[2];
    }
    bc->truth.cam_3d = 1;

    size_t nb = (size_t)m->n_kept;
    float *body = (float *)malloc(nb * 3 * sizeof(float));
    if (!body || !motor_t3_eval_kept_pose(m, &bc->truth, NULL, body)) {
        free(body);
        return 0;
    }
    double umin = 1e30, umax = -1e30, vmin = 1e30, vmax = -1e30;
    for (size_t i = 0; i < nb; ++i) {
        const float *P = body + i * 3;
        double u = P[0] * bc->truth.cam_right[0] + P[1] * bc->truth.cam_right[1] +
                   P[2] * bc->truth.cam_right[2];
        double v = P[0] * bc->truth.cam_up[0] + P[1] * bc->truth.cam_up[1] +
                   P[2] * bc->truth.cam_up[2];
        if (u < umin) umin = u;
        if (u > umax) umax = u;
        if (v < vmin) vmin = v;
        if (v > vmax) vmax = v;
    }
    free(body);
    double du = umax - umin, dv = vmax - vmin;
    if (du < 1e-6 || dv < 1e-6) return 0;
    double zoom = 0.86 + 0.03 * (double)(id % 5);
    double scale = fmin(0.74 * (double)BENCH_W / du, 0.80 * (double)BENCH_H / dv) * zoom;
    bc->cam_scale = scale;
    bc->truth.cam_scale = scale;
    bc->truth.cam_tx = 0.5 * (double)BENCH_W - scale * 0.5 * (umin + umax);
    bc->truth.cam_ty = 0.5 * (double)BENCH_H + scale * 0.5 * (vmin + vmax);
    bc->truth.ok = 1;
    bc->truth.quality = 1.0f;
    bc->truth.reject_reason[0] = '\0';
    double oop = hypot(bc->cam_rot[0], bc->cam_rot[2]);
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c) {
        double v = hypot(bc->bone_rot[c][0], bc->bone_rot[c][2]);
        if (v > oop) oop = v;
    }
    bc->truth.depth_ambiguity = (float)oop;

    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        float px, py;
        motor_t3_pose_project(&bc->truth, bc->truth.joints[j][0],
                              bc->truth.joints[j][1], bc->truth.joints[j][2],
                              &px, &py);
        if (bc->noise_px > 0.0f) {
            px += (float)((double)bc->noise_px * bench_gauss(&rng));
            py += (float)((double)bc->noise_px * bench_gauss(&rng));
        }
        bc->obs[j * 2 + 0] = px;
        bc->obs[j * 2 + 1] = py;
    }

    if (bc->kind) {
        /* Corrupción de articulaciones de extremidades, sin tocar el torso:
         * una puerta de silueta/pose debe notar que los puntos no encajan. */
        const int pool[12] = { 0, 1, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14 };
        int nbad = 1 + ((id / 3) % 3);
        for (int b = 0; b < nbad; ++b) {
            int j = pool[(id * 5 + b * 7) % 12];
            double ang = (double)((id * 29 + b * 71) % 360) * BENCH_PI / 180.0;
            double mag = 30.0 + 15.0 * (double)((id + b) % 4);
            bc->obs[j * 2 + 0] += (float)(mag * cos(ang));
            bc->obs[j * 2 + 1] += (float)(mag * sin(ang));
        }
    }
    return 1;
}

static double bench_joint_error(const MotorT3Pose *a, const MotorT3Pose *b,
                                double *max_out) {
    double sum = 0.0, mx = 0.0;
    for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
        double dx = a->joints[j][0] - b->joints[j][0];
        double dy = a->joints[j][1] - b->joints[j][1];
        double dz = a->joints[j][2] - b->joints[j][2];
        double d = sqrt(dx * dx + dy * dy + dz * dz);
        sum += d;
        if (d > mx) mx = d;
    }
    if (max_out) *max_out = mx;
    return sum / (double)MOTOR_T3_NJOINTS;
}

static int bench_count_mask(const uint8_t *m, size_t n) {
    int c = 0;
    for (size_t i = 0; i < n; ++i) if (m[i]) ++c;
    return c;
}

static double bench_iou(const uint8_t *a, const uint8_t *b, size_t n) {
    size_t inter = 0, uni = 0;
    for (size_t i = 0; i < n; ++i) {
        if (a[i] && b[i]) ++inter;
        if (a[i] || b[i]) ++uni;
    }
    return uni ? (double)inter / (double)uni : 0.0;
}

static int bench_write_pgm(const char *path, const uint8_t *mask, int w, int h) {
    FILE *f = fopen(path, "wb");
    if (!f) return 0;
    fprintf(f, "P5\n%d %d\n255\n", w, h);
    uint8_t *row = (uint8_t *)malloc((size_t)w);
    if (!row) { fclose(f); return 0; }
    for (int y = 0; y < h; ++y) {
        for (int x = 0; x < w; ++x) row[x] = mask[(size_t)y * (size_t)w + x] ? 255 : 0;
        if (fwrite(row, 1, (size_t)w, f) != (size_t)w) { free(row); fclose(f); return 0; }
    }
    free(row);
    fclose(f);
    return 1;
}

static void bench_add_agg(BenchAgg *a, const BenchCase *bc) {
    a->n++;
    a->accepted2 += bc->ok2;
    a->accepted3 += bc->ok3;
    if (bc->solve2) a->sum_rms2 += bc->rms2;
    if (bc->solve3) a->sum_rms3 += bc->rms3;
    if (bc->solve3) a->sum_joint3 += bc->joint3_mean_m;
    if (bc->solve2) a->sum_iou2 += bc->iou2;
    if (bc->solve3) a->sum_iou3 += bc->iou3;
    if (bc->solve3) a->sum_quality3 += bc->quality3;
}

int motor_pose_bench_autotest(const char *model_path) {
    MotorT3 m;
    memset(&m, 0, sizeof(m));
    if (!motor_t3_load(&m, model_path)) {
        printf("MOTOR_POSE_BENCH_LOAD_FAIL path=%s\n", model_path ? model_path : "(null)");
        return 0;
    }
    if (BENCH_MKDIR(BENCH_OUT) != 0) {
        /* El directorio ya existía o no se pudo crear; se comprueba al abrir. */
    }
    char truth_csv[1200], metrics_csv[1200], manifest[1200];
    snprintf(truth_csv, sizeof(truth_csv), "%s\\pose_bench_truth.csv", BENCH_OUT);
    snprintf(metrics_csv, sizeof(metrics_csv), "%s\\pose_bench_metrics.csv", BENCH_OUT);
    snprintf(manifest, sizeof(manifest), "%s\\POSE_BENCH_MANIFEST.json", BENCH_OUT);
    FILE *ft = fopen(truth_csv, "wb");
    FILE *fm = fopen(metrics_csv, "wb");
    if (!ft || !fm) {
        if (ft) fclose(ft);
        if (fm) fclose(fm);
        printf("MOTOR_POSE_BENCH_OPEN_FAIL\n");
        motor_t3_free(&m);
        return 0;
    }
    fprintf(ft, "case,split,kind,mode,noise_px,cam_rx,cam_ry,cam_rz,cam_scale,cam_tx,cam_ty");
    for (int c = 0; c < MOTOR_T3_NCONSTR; ++c)
        fprintf(ft, ",bone%d_rx,bone%d_ry,bone%d_rz", c, c, c);
    fprintf(ft, "\n");
    fprintf(fm, "case,split,kind,mode,noise_px,solve2,ok2,rms2_px,quality2,"
                "joint_err2_mean_m,joint_err2_max_m,iou2,solve3,ok3,rms3_px,quality3,"
                "depth3_rad,joint_err3_mean_m,joint_err3_max_m,cam3d,cam_err3_deg,"
                "scale_err3_rel,iou3,truth_px,fit3_px\n");

    size_t npix = (size_t)BENCH_W * (size_t)BENCH_H;
    uint8_t *truth_mask = (uint8_t *)malloc(npix);
    uint8_t *mask2 = (uint8_t *)malloc(npix);
    uint8_t *mask3 = (uint8_t *)malloc(npix);
    BenchAgg agg[2][2];
    memset(agg, 0, sizeof(agg));
    int n_truth = 0, n_solve2 = 0, n_solve3 = 0, n_fit3 = 0;
    int n_train = 0, n_holdout = 0, n_clean = 0, n_corrupt = 0;
    int samples_ok = 0;
    int ok = 0;
    if (!truth_mask || !mask2 || !mask3) {
        printf("MOTOR_POSE_BENCH_MEM_FAIL\n");
        goto done;
    }
    for (int id = 0; id < BENCH_CASES; ++id) {
        BenchCase bc;
        if (!bench_make_case(&m, id, &bc)) {
            printf("MOTOR_POSE_BENCH_CASE_FAIL case=%d\n", id);
            motor_t3_pose_free(&bc.truth);
            goto done;
        }
        n_train += bc.split == 0; n_holdout += bc.split == 1;
        n_clean += bc.kind == 0; n_corrupt += bc.kind == 1;
        if (!motor_t3_render_silhouette(&m, &bc.truth, BENCH_W, BENCH_H, truth_mask, NULL)) {
            printf("MOTOR_POSE_BENCH_TRUTH_RENDER_FAIL case=%d\n", id);
            motor_t3_pose_free(&bc.truth);
            goto done;
        }
        bc.truth_px = bench_count_mask(truth_mask, npix);
        if (bc.truth_px > 0) n_truth++;
        memcpy(mask2, truth_mask, npix);
        memcpy(mask3, truth_mask, npix);

        MotorT3Pose p2, p3;
        memset(&p2, 0, sizeof(p2));
        memset(&p3, 0, sizeof(p3));
        int init2 = motor_t3_pose_init(&m, &p2);
        int init3 = motor_t3_pose_init(&m, &p3);
        bc.solve2 = init2 && motor_t3_pose_fit(&m, &p2, bc.obs);
        bc.solve3 = init3 && motor_t3_pose_fit_3d(&m, &p3, bc.obs);
        bc.ok2 = bc.solve2 ? p2.ok : 0;
        bc.ok3 = bc.solve3 ? p3.ok : 0;
        bc.cam3d = bc.solve3 ? p3.cam_3d : 0;
        bc.rms2 = bc.solve2 ? p2.rms_px : NAN;
        bc.rms3 = bc.solve3 ? p3.rms_px : NAN;
        bc.quality2 = bc.solve2 ? p2.quality : NAN;
        bc.quality3 = bc.solve3 ? p3.quality : NAN;
        bc.depth3 = bc.solve3 ? p3.depth_ambiguity : NAN;
        bc.joint2_mean_m = bc.solve2 ? bench_joint_error(&p2, &bc.truth, &bc.joint2_max_m) : NAN;
        bc.joint3_mean_m = bc.solve3 ? bench_joint_error(&p3, &bc.truth, &bc.joint3_max_m) : NAN;
        if (!bc.solve2) bc.joint2_max_m = NAN;
        if (!bc.solve3) bc.joint3_max_m = NAN;
        if (bc.solve2 && motor_t3_render_silhouette(&m, &p2, BENCH_W, BENCH_H, mask2, NULL))
            bc.iou2 = bench_iou(truth_mask, mask2, npix);
        else bc.iou2 = NAN;
        if (bc.solve3 && motor_t3_render_silhouette(&m, &p3, BENCH_W, BENCH_H, mask3, NULL)) {
            bc.fit3_px = bench_count_mask(mask3, npix);
            bc.iou3 = bench_iou(truth_mask, mask3, npix);
        } else {
            bc.iou3 = NAN;
        }
        if (bc.solve2) n_solve2++;
        if (bc.solve3) n_solve3++;
        if (bc.fit3_px > 0) n_fit3++;
        bc.cam_err3_deg = NAN;
        bc.scale_err3_rel = NAN;
        if (bc.solve3 && bc.cam3d) {
            double dot = bc.truth.cam_forward[0] * p3.cam_forward[0] +
                         bc.truth.cam_forward[1] * p3.cam_forward[1] +
                         bc.truth.cam_forward[2] * p3.cam_forward[2];
            if (dot > 1.0) dot = 1.0;
            if (dot < -1.0) dot = -1.0;
            bc.cam_err3_deg = acos(dot) * 180.0 / BENCH_PI;
            bc.scale_err3_rel = fabs(p3.cam_scale - bc.cam_scale) / bc.cam_scale;
        }
        bench_add_agg(&agg[bc.split][bc.kind], &bc);

        fprintf(ft, "%d,%s,%s,%d,%.2f", id, bench_split_name(bc.split),
                bench_kind_name(bc.kind), bc.mode, (double)bc.noise_px);
        for (int k = 0; k < 3; ++k) fprintf(ft, ",%.6f", bc.cam_rot[k]);
        fprintf(ft, ",%.6f,%.6f,%.6f", bc.cam_scale, bc.truth.cam_tx, bc.truth.cam_ty);
        for (int c = 0; c < MOTOR_T3_NCONSTR; ++c)
            fprintf(ft, ",%.6f,%.6f,%.6f", bc.bone_rot[c][0], bc.bone_rot[c][1],
                    bc.bone_rot[c][2]);
        fprintf(ft, "\n");
        fprintf(fm, "%d,%s,%s,%d,%.2f,%d,%d,%.4f,%.4f,%.6f,%.6f,%.6f,"
                    "%d,%d,%.4f,%.4f,%.4f,%.6f,%.6f,%d,%.3f,%.6f,%.6f,%d,%d\n",
                id, bench_split_name(bc.split), bench_kind_name(bc.kind), bc.mode,
                (double)bc.noise_px, bc.solve2, bc.ok2, bc.rms2, bc.quality2,
                bc.joint2_mean_m, bc.joint2_max_m, bc.iou2, bc.solve3, bc.ok3, bc.rms3,
                bc.quality3, bc.depth3, bc.joint3_mean_m, bc.joint3_max_m, bc.cam3d,
                bc.cam_err3_deg, bc.scale_err3_rel, bc.iou3, bc.truth_px, bc.fit3_px);

        if (id == 0 || id == 47) {
            char a[1200], b[1200];
            snprintf(a, sizeof(a), "%s\\truth_case%02d.pgm", BENCH_OUT, id);
            snprintf(b, sizeof(b), "%s\\fit3d_case%02d.pgm", BENCH_OUT, id);
            if (bench_write_pgm(a, truth_mask, BENCH_W, BENCH_H) &&
                bench_write_pgm(b, mask3, BENCH_W, BENCH_H)) samples_ok++;
        }
        motor_t3_pose_free(&p2);
        motor_t3_pose_free(&p3);
        motor_t3_pose_free(&bc.truth);
    }

    const char *split_names[2] = { "train", "holdout" };
    const char *kind_names[2] = { "clean", "corrupt" };
    for (int s = 0; s < 2; ++s) {
        for (int k = 0; k < 2; ++k) {
            const BenchAgg *a = &agg[s][k];
            printf("MOTOR_POSE_BENCH_GROUP split=%s kind=%s n=%d accepted2=%d accepted3=%d "
                   "rms3_mean=%.3f jerr3_mean_mm=%.3f iou2_mean=%.4f iou3_mean=%.4f "
                   "quality3_mean=%.3f\n",
                   split_names[s], kind_names[k], a->n, a->accepted2, a->accepted3,
                   a->n ? a->sum_rms3 / a->n : 0.0,
                   a->n ? 1000.0 * a->sum_joint3 / a->n : 0.0,
                   a->n ? a->sum_iou2 / a->n : 0.0,
                   a->n ? a->sum_iou3 / a->n : 0.0,
                   a->n ? a->sum_quality3 / a->n : 0.0);
        }
    }
    printf("MOTOR_POSE_BENCH_CASES n=%d train=%d holdout=%d clean=%d corrupt=%d "
           "truth_masks=%d solve2=%d solve3=%d fit3_masks=%d\n",
           BENCH_CASES, n_train, n_holdout, n_clean, n_corrupt, n_truth, n_solve2,
           n_solve3, n_fit3);

    FILE *fj = fopen(manifest, "wb");
    if (!fj) {
        printf("MOTOR_POSE_BENCH_MANIFEST_FAIL\n");
        goto done;
    }
    fprintf(fj, "{\n  \"schema\": \"trazo.pose_bench_R1/1\",\n"
                "  \"model\": \"assets/models/motor/t3_modelo_motor_v1.bin\",\n"
                "  \"width\": %d, \"height\": %d, \"n_cases\": %d,\n"
                "  \"seed_base\": 20261230, \"splits\": {\"train\": %d, \"holdout\": %d},\n"
                "  \"kinds\": {\"clean\": %d, \"corrupt\": %d},\n"
                "  \"integrity\": {\"truth_masks\": %d, \"solve2\": %d, \"solve3\": %d, "
                "\"fit3_masks\": %d, \"samples_pgm\": %d},\n"
                "  \"truth\": \"pose 3D, huesos, camara y mascara generados desde el T3 actual; alfa/z-buffer propio\",\n"
                "  \"aggregate\": [\n",
            BENCH_W, BENCH_H, BENCH_CASES, n_train, n_holdout, n_clean, n_corrupt,
            n_truth, n_solve2, n_solve3, n_fit3, samples_ok);
    int group = 0;
    for (int s = 0; s < 2; ++s) for (int k = 0; k < 2; ++k) {
        const BenchAgg *a = &agg[s][k];
        fprintf(fj, "    {\"split\": \"%s\", \"kind\": \"%s\", \"n\": %d, "
                    "\"accepted2\": %d, \"accepted3\": %d, \"rms3_mean\": %.4f, "
                    "\"joint3_mean_m\": %.6f, \"iou2_mean\": %.4f, \"iou3_mean\": %.4f, "
                    "\"quality3_mean\": %.4f}%s\n",
                split_names[s], kind_names[k], a->n, a->accepted2, a->accepted3,
                a->n ? a->sum_rms3 / a->n : 0.0,
                a->n ? a->sum_joint3 / a->n : 0.0,
                a->n ? a->sum_iou2 / a->n : 0.0,
                a->n ? a->sum_iou3 / a->n : 0.0,
                a->n ? a->sum_quality3 / a->n : 0.0,
                (s == 1 && k == 1) ? "" : ",");
        group++;
    }
    fprintf(fj, "  ],\n  \"limits\": [\n"
                "    \"Verdad sintetica del mismo T3; no es recuperacion de una foto real ni base aprobada.\",\n"
                "    \"La mascara es geometria renderizada con z-buffer; no valida mascara real ni oclusion fotografica.\",\n"
                "    \"Los umbrales de la puerta no se calibran en esta pasada; el banco solo mide.\",\n"
                "    \"Los casos corruptos desplazan articulaciones sin cambiar la imagen; sirven para estimar falsos positivos de la puerta actual.\"\n"
                "  ]\n}\n");
    fclose(fj);
    (void)group;
    ok = n_truth == BENCH_CASES && n_solve2 == BENCH_CASES &&
         n_solve3 == BENCH_CASES && n_fit3 == BENCH_CASES &&
         n_train == 36 && n_holdout == 12 && n_clean == 32 && n_corrupt == 16 &&
         samples_ok == 2;
    printf("MOTOR_POSE_BENCH_%s\n", ok ? "PASS" : "FAIL");

done:
    fclose(ft); fclose(fm);
    free(truth_mask); free(mask2); free(mask3);
    motor_t3_free(&m);
    return ok;
}
