/* Verifica las claves del bin exportado y ejecuta el autotest del motor. */
#include "motor_t3.h"
#include <stdio.h>
#include <string.h>
#include <math.h>

static const struct { const char *name; float value; } expect[24] = {
    { "measure-waist-circ-decr", 0.23201197f },
    { "measure-shoulder-dist-decr", 1.00000000f },
    { "measure-waist-circ-incr", 0.16757742f },
    { "measure-bust-circ-incr", 1.00000000f },
    { "measure-hips-circ-incr", 0.92563635f },
    { "measure-thigh-circ-incr", 0.02580617f },
    { "measure-calf-circ-incr", 0.00000000f },
    { "measure-thigh-circ-decr", 0.47751799f },
    { "measure-knee-circ-decr", 0.66542906f },
    { "measure-calf-circ-decr", 0.94225013f },
    { "l-upperleg-scale-horiz-incr", 0.02367931f },
    { "l-upperleg-scale-depth-incr", 0.12933299f },
    { "l-lowerleg-scale-horiz-incr", 1.00000000f },
    { "l-lowerleg-scale-depth-incr", 0.07733339f },
    { "l-upperleg-muscle-incr", 0.40359804f },
    { "l-lowerleg-muscle-incr", 0.95185101f },
    { "r-upperleg-scale-horiz-incr", 0.00000000f },
    { "r-upperleg-scale-depth-incr", 0.12933305f },
    { "r-lowerleg-scale-horiz-incr", 1.00000000f },
    { "r-lowerleg-scale-depth-incr", 0.07733349f },
    { "r-upperleg-muscle-incr", 0.37777343f },
    { "r-lowerleg-muscle-incr", 0.71046424f },
    { "l-upperarm-muscle-incr", 0.00000000f },
    { "r-upperarm-muscle-incr", 0.00000000f }
};

int main(int argc, char **argv) {
    if (argc < 2) { printf("USO bin\n"); return 2; }
    MotorT3 m; memset(&m, 0, sizeof(m));
    if (!motor_t3_load(&m, argv[1])) { printf("VERIFY_LOAD_FAIL %s\n", argv[1]); return 1; }
    printf("VERIFY_BIN %s n_keys=%u n_verts=%u n_tris=%u n_bones=%u n_kept=%u\n",
           argv[1], (unsigned)m.n_keys, (unsigned)m.n_verts, (unsigned)m.n_tris,
           (unsigned)m.n_bones, (unsigned)m.n_kept);
    printf("VERIFY_BASIS name=%s value=%.8f\n", (const char *)m.key_names[0], (double)m.key_values[0]);
    int mismatch = 0;
    for (int i = 0; i < 24; ++i) {
        int found = -1;
        for (uint32_t k = 0; k < m.n_keys; ++k)
            if (strcmp((const char *)m.key_names[k], expect[i].name) == 0) { found = (int)k; break; }
        if (found < 0) { printf("VERIFY_KEY_MISSING %s\n", expect[i].name); mismatch++; continue; }
        double got = (double)m.key_values[found];
        int bad = fabs(got - (double)expect[i].value) > 1e-6;
        printf("VERIFY_KEY %-34s %.8f expected=%.8f %s\n", expect[i].name, got,
               (double)expect[i].value, bad ? "MISMATCH" : "OK");
        if (bad) mismatch++;
    }
    printf("VERIFY_KEYS mismatch=%d\n", mismatch);
    motor_t3_free(&m);
    int self = motor_t3_autotest(argv[1]);
    printf("VERIFY_AUTOTEST rc=%d\n", self);
    return mismatch ? 1 : (self ? 0 : 3);
}
