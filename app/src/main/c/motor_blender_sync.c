/**
 * @file motor_blender_sync.c
 * @brief Publicacion C de las shape keys T3 en memoria compartida nombrada.
 */
#include "motor_blender_sync.h"

#include <math.h>
#include <stddef.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h>
#endif

_Static_assert(sizeof(MotorBlenderSyncBlock) == MOTOR_BLENDER_SYNC_BYTES,
               "MotorBlenderSyncBlock debe medir 512 bytes");
_Static_assert(offsetof(MotorBlenderSyncBlock, magic) == 0, "offset magic");
_Static_assert(offsetof(MotorBlenderSyncBlock, seq) == 4, "offset seq");
_Static_assert(offsetof(MotorBlenderSyncBlock, origin) == 8, "offset origin");
_Static_assert(offsetof(MotorBlenderSyncBlock, names_hash) == 16, "offset names_hash");
_Static_assert(offsetof(MotorBlenderSyncBlock, keys) == 24, "offset keys");

uint64_t motor_blender_sync_names_hash(const MotorT3 *m) {
    if (!m || !m->key_names || m->n_keys == 0) return 0;
    uint64_t h = UINT64_C(14695981039346656037);
    for (uint32_t k = 0; k < m->n_keys; ++k) {
        const unsigned char *name = (const unsigned char *)m->key_names[k];
        size_t n = 0;
        while (n < 63 && name[n]) ++n;
        for (size_t i = 0; i < n; ++i) {
            h ^= (uint64_t)name[i];
            h *= UINT64_C(1099511628211);
        }
        /* Separador NUL para que dos nombres distintos no colisionen por concatenacion. */
        h ^= UINT64_C(0);
        h *= UINT64_C(1099511628211);
    }
    return h;
}

#ifdef _WIN32
int motor_blender_sync_open(MotorBlenderSyncMap *map, const char *name) {
    if (!map) return 0;
    map->mapping = NULL;
    map->view = NULL;
    if (!name || !name[0]) name = MOTOR_BLENDER_SYNC_NAME;
    wchar_t wname[256];
    int wn = MultiByteToWideChar(CP_UTF8, 0, name, -1, wname, (int)(sizeof(wname) / sizeof(wname[0])));
    if (wn <= 0) return 0;
    HANDLE h = CreateFileMappingW(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE, 0,
                                  MOTOR_BLENDER_SYNC_BYTES, wname);
    if (!h) return 0;
    void *v = MapViewOfFile(h, FILE_MAP_ALL_ACCESS, 0, 0, MOTOR_BLENDER_SYNC_BYTES);
    if (!v) { CloseHandle(h); return 0; }
    map->mapping = (void *)h;
    map->view = v;
    return 1;
}

void motor_blender_sync_close(MotorBlenderSyncMap *map) {
    if (!map) return;
    if (map->view) { UnmapViewOfFile(map->view); map->view = NULL; }
    if (map->mapping) { CloseHandle((HANDLE)map->mapping); map->mapping = NULL; }
}

MotorBlenderSyncBlock *motor_blender_sync_block(MotorBlenderSyncMap *map) {
    return (map && map->view) ? (MotorBlenderSyncBlock *)map->view : NULL;
}
#else
int motor_blender_sync_open(MotorBlenderSyncMap *map, const char *name) {
    (void)map; (void)name; return 0;
}
void motor_blender_sync_close(MotorBlenderSyncMap *map) { (void)map; }
MotorBlenderSyncBlock *motor_blender_sync_block(MotorBlenderSyncMap *map) {
    (void)map; return NULL;
}
#endif

void motor_blender_sync_write(MotorBlenderSyncBlock *block, const MotorT3 *m, uint8_t origin) {
    motor_blender_sync_write_values(block, m, m ? m->key_values : NULL, origin);
}

void motor_blender_sync_write_values(MotorBlenderSyncBlock *block, const MotorT3 *m,
                                     const float *values, uint8_t origin) {
    if (!block || !m || !values || !m->key_names) return;
    if (m->n_keys == 0 || m->n_keys > MOTOR_BLENDER_SYNC_MAX_KEYS) return;
    uint32_t seq = block->seq;
    if (block->magic != MOTOR_BLENDER_SYNC_MAGIC || (seq & 1u)) seq = 0;
    block->seq = seq + 1u;
#ifdef _WIN32
    MemoryBarrier();
#endif
    block->magic = MOTOR_BLENDER_SYNC_MAGIC;
    block->origin = origin;
    memset(block->reserved, 0, sizeof(block->reserved));
    block->names_hash = motor_blender_sync_names_hash(m);
    for (uint32_t i = 0; i < m->n_keys; ++i) {
        float v = values[i];
        if (i == 0 && m->key_names[0] &&
            strcmp((const char *)m->key_names[0], "Basis") == 0) v = 0.0f;
        if (v < -3.0f) v = -3.0f;
        if (v > 3.0f) v = 3.0f;
        block->keys[i] = v;
    }
    if (m->n_keys < MOTOR_BLENDER_SYNC_MAX_KEYS) {
        memset(block->keys + m->n_keys, 0,
               (MOTOR_BLENDER_SYNC_MAX_KEYS - m->n_keys) * sizeof(float));
    }
#ifdef _WIN32
    MemoryBarrier();
#endif
    block->seq = seq + 2u;
}

int motor_blender_sync_read(const MotorBlenderSyncBlock *block, uint64_t expected_hash,
                            float *out_keys, uint32_t n_keys, uint8_t *out_origin,
                            uint32_t *out_seq) {
    if (!block || !out_keys || n_keys == 0 || n_keys > MOTOR_BLENDER_SYNC_MAX_KEYS) return 0;
    for (int attempt = 0; attempt < 128; ++attempt) {
        uint32_t s1 = block->seq;
        if (s1 & 1u) continue;
#ifdef _WIN32
        MemoryBarrier();
#endif
        uint32_t magic = block->magic;
        uint64_t hash = block->names_hash;
        uint8_t origin = block->origin;
        if (magic != MOTOR_BLENDER_SYNC_MAGIC) return 0;
        float tmp[MOTOR_BLENDER_SYNC_MAX_KEYS];
        memcpy(tmp, block->keys, (size_t)n_keys * sizeof(float));
#ifdef _WIN32
        MemoryBarrier();
#endif
        uint32_t s2 = block->seq;
        if (s1 != s2 || (s2 & 1u)) continue;
        if (expected_hash && hash != expected_hash) return 0;
        memcpy(out_keys, tmp, (size_t)n_keys * sizeof(float));
        if (out_origin) *out_origin = origin;
        if (out_seq) *out_seq = s2;
        return 1;
    }
    return 0;
}

int motor_blender_sync_pull(const MotorBlenderSyncBlock *block, const MotorT3 *m,
                            float *out_values, uint32_t *last_seen_seq) {
    if (!block || !m || !m->key_names || !out_values || !last_seen_seq) return 0;
    if (m->n_keys == 0 || m->n_keys > MOTOR_BLENDER_SYNC_MAX_KEYS) return 0;
    float tmp[MOTOR_BLENDER_SYNC_MAX_KEYS];
    uint8_t origin = 0;
    uint32_t seq = 0;
    uint64_t expected_hash = motor_blender_sync_names_hash(m);
    if (!motor_blender_sync_read(block, expected_hash, tmp, m->n_keys, &origin, &seq))
        return 0;
    if (origin != MOTOR_BLENDER_SYNC_ORIGIN_BLENDER) return 0;
    if (seq == 0 || seq == *last_seen_seq) return 0;
    for (uint32_t i = 0; i < m->n_keys; ++i) {
        float v = tmp[i];
        if (!isfinite(v)) return 0;
        if (i == 0 && m->key_names[0] &&
            strcmp((const char *)m->key_names[0], "Basis") == 0) v = 0.0f;
        if (v < -3.0f) v = -3.0f;
        if (v > 3.0f) v = 3.0f;
        tmp[i] = v;
    }
    memcpy(out_values, tmp, (size_t)m->n_keys * sizeof(float));
    *last_seen_seq = seq;
    return 1;
}
