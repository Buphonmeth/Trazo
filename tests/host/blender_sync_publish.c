/* Publicador C del vector validado de la inferencia R2 al bloque compartido Blender. */
#include "motor_blender_sync.h"
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const struct { const char *name; float value; } doses[24] = {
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

static int stop_requested(void) {
    return GetFileAttributesA("build\\blender_sync_stop.txt") != INVALID_FILE_ATTRIBUTES;
}

int main(int argc, char **argv) {
    DWORD hold_ms = (argc > 1) ? (DWORD)strtoul(argv[1], NULL, 10) : 60000u;
    MotorT3 m; memset(&m, 0, sizeof(m));
    if (!motor_t3_load(&m, "assets/models/motor/t3_modelo_motor_v1.bin")) {
        printf("SYNC_LOAD_FAIL\n"); return 1;
    }
    int applied = 0;
    for (int i = 0; i < 24; ++i) {
        int found = -1;
        for (uint32_t k = 0; k < m.n_keys; ++k)
            if (strcmp((const char *)m.key_names[k], doses[i].name) == 0) { found = (int)k; break; }
        if (found < 0) { printf("SYNC_KEY_MISSING %s\n", doses[i].name); return 2; }
        m.key_values[found] = doses[i].value;
        applied++;
    }
    MotorBlenderSyncMap map; memset(&map, 0, sizeof(map));
    if (!motor_blender_sync_open(&map, MOTOR_BLENDER_SYNC_NAME)) {
        printf("SYNC_MAP_FAIL name=%s\n", MOTOR_BLENDER_SYNC_NAME); return 3;
    }
    MotorBlenderSyncBlock *block = motor_blender_sync_block(&map);
    uint64_t hash = motor_blender_sync_names_hash(&m);
    motor_blender_sync_write(block, &m, MOTOR_BLENDER_SYNC_ORIGIN_APP);
    float back[MOTOR_BLENDER_SYNC_MAX_KEYS]; uint8_t origin = 0; uint32_t seq = 0;
    int rd = motor_blender_sync_read(block, hash, back, m.n_keys, &origin, &seq);
    int mismatch = 0, finite = 0;
    if (rd) {
        for (uint32_t k = 0; k < m.n_keys; ++k) {
            if (memcmp(&back[k], &m.key_values[k], sizeof(float)) != 0) mismatch++;
            if (back[k] == back[k]) finite++;
        }
    }
    printf("SYNC name=%s bytes=%u applied_doses=%d n_keys=%u magic=0x%08X seq=%u origin=%u "
           "names_hash=0x%016llX readback=%d mismatch=%d finite=%d\n",
           MOTOR_BLENDER_SYNC_NAME, (unsigned)sizeof(MotorBlenderSyncBlock), applied,
           (unsigned)m.n_keys, (unsigned)block->magic, (unsigned)seq, (unsigned)origin,
           (unsigned long long)hash, rd, mismatch, finite);
    int ks = -1, kml = -1, kmr = -1, kh = -1, kk = -1;
    for (uint32_t k = 0; k < m.n_keys; ++k) {
        const char *n = (const char *)m.key_names[k];
        if (!strcmp(n, "measure-shoulder-dist-decr")) ks = (int)k;
        if (!strcmp(n, "l-upperarm-muscle-incr")) kml = (int)k;
        if (!strcmp(n, "r-upperarm-muscle-incr")) kmr = (int)k;
        if (!strcmp(n, "measure-hips-circ-incr")) kh = (int)k;
        if (!strcmp(n, "measure-knee-circ-decr")) kk = (int)k;
    }
    printf("SYNC_VALUES shoulder=%.8f muscle_l=%.8f muscle_r=%.8f hips=%.8f knee=%.8f\n",
           ks >= 0 ? (double)back[ks] : -1.0, kml >= 0 ? (double)back[kml] : -1.0,
           kmr >= 0 ? (double)back[kmr] : -1.0, kh >= 0 ? (double)back[kh] : -1.0,
           kk >= 0 ? (double)back[kk] : -1.0);
    FILE *ready = fopen("build/blender_sync_ready.txt", "wb");
    if (ready) {
        fprintf(ready, "seq=%u\nhash=0x%016llX\nn_keys=%u\nname=%s\n",
                (unsigned)seq, (unsigned long long)hash, (unsigned)m.n_keys, MOTOR_BLENDER_SYNC_NAME);
        fclose(ready);
    }
    fflush(stdout);
    DWORD t0 = GetTickCount();
    while (hold_ms && (DWORD)(GetTickCount() - t0) < hold_ms) {
        if (stop_requested()) break;
        Sleep(100);
    }
    DeleteFileA("build\\blender_sync_ready.txt");
    motor_blender_sync_close(&map);
    motor_t3_free(&m);
    return 0;
}
