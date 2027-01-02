/**
 * @file motor_blender_sync.h
 * @brief Bloque de memoria compartida nombrada para publicar las claves T3 a Blender.
 *
 * Formato (512 bytes, alineacion natural, little-endian en Windows x64):
 *   offset  0  uint32_t magic       = 0x545A4B31 ("TZK1")
 *   offset  4  uint32_t seq         contador de actualizacion (seqlock: impar = escribiendo)
 *   offset  8  uint8_t  origin      1 = motor C/app, 2 = Blender
 *   offset  9  uint8_t  reserved[7] ceros
 *   offset 16  uint64_t names_hash  FNV-1a 64 de los nombres de clave en orden,
 *                                   cada nombre en UTF-8 mas un byte 0x00
 *   offset 24  float    keys[122]   valores de las shape keys en orden del .bin
 *
 * T3 tiene 92 claves (indice 0 = Basis). El escritor pone seq impar, escribe
 * cabecera y claves con memcpy y deja seq par; el lector exige seq par y
 * estable antes/despues de copiar. El nombre por defecto es Local\\TrazoBlenderSync.
 */
#ifndef MOTOR_BLENDER_SYNC_H
#define MOTOR_BLENDER_SYNC_H

#include <stdint.h>
#include "motor_t3.h"

#define MOTOR_BLENDER_SYNC_NAME "Local\\TrazoBlenderSync"
#define MOTOR_BLENDER_SYNC_MAGIC 0x545A4B31u
#define MOTOR_BLENDER_SYNC_BYTES 512u
#define MOTOR_BLENDER_SYNC_MAX_KEYS 122u
#define MOTOR_BLENDER_SYNC_ORIGIN_APP 1u
#define MOTOR_BLENDER_SYNC_ORIGIN_BLENDER 2u

typedef struct MotorBlenderSyncBlock {
    uint32_t magic;
    uint32_t seq;
    uint8_t origin;
    uint8_t reserved[7];
    uint64_t names_hash;
    float keys[MOTOR_BLENDER_SYNC_MAX_KEYS];
} MotorBlenderSyncBlock;

typedef struct MotorBlenderSyncMap {
    void *mapping;
    void *view;
} MotorBlenderSyncMap;

/** Hash FNV-1a 64 de los nombres en orden, con separador 0x00 tras cada nombre. */
uint64_t motor_blender_sync_names_hash(const MotorT3 *m);

/** Crea o abre el bloque nombrado y lo mapea (Windows). Devuelve 1 si ok. */
int motor_blender_sync_open(MotorBlenderSyncMap *map, const char *name);

/** Desmapea y cierra. */
void motor_blender_sync_close(MotorBlenderSyncMap *map);

/** Puntero al bloque mapeado (o NULL). */
MotorBlenderSyncBlock *motor_blender_sync_block(MotorBlenderSyncMap *map);

/** Publica las claves actuales del modelo con seqlock y memcpy. */
void motor_blender_sync_write(MotorBlenderSyncBlock *block, const MotorT3 *m, uint8_t origin);

/** Publica un vector alternativo de n_keys floats (p. ej. la vista previa de
 *  sliders) usando los nombres/orden del modelo. Si values es NULL usa
 *  m->key_values. */
void motor_blender_sync_write_values(MotorBlenderSyncBlock *block, const MotorT3 *m,
                                     const float *values, uint8_t origin);

/** Lee una instantanea estable; devuelve 1 si magic/seq/hash son validos. */
int motor_blender_sync_read(const MotorBlenderSyncBlock *block, uint64_t expected_hash,
                            float *out_keys, uint32_t n_keys, uint8_t *out_origin,
                            uint32_t *out_seq);

/** Lee una actualización nueva publicada por Blender (origin=2), con
 *  seqlock estable, magic y names_hash válidos. Aplica Basis=0 y recorta a
 *  [-3,3]; no toca el modelo. Devuelve 1 si aplicó un paquete nuevo y deja
 *  *last_seen_seq en el seq aplicado para no reaplicarlo ni hacer eco. */
int motor_blender_sync_pull(const MotorBlenderSyncBlock *block, const MotorT3 *m,
                            float *out_values, uint32_t *last_seen_seq);

#endif /* MOTOR_BLENDER_SYNC_H */
