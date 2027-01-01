/**
 * @file pose_db.h
 * @brief Base de poses extraídas de fotos, editable y reutilizable.
 */
#ifndef POSE_DB_H
#define POSE_DB_H

#include <stdbool.h>

#include "char.h"
#include "photo.h"

#define POSE_DB_MAX 64

typedef struct {
    char name[48];
    char source[96];
    int frame;       /**< PhotoFrame. */
    float confidence;
    float bbox[4];
    float joint[PH_COUNT][2];
    bool used;
} PoseEntry;

typedef struct {
    PoseEntry entry[POSE_DB_MAX];
    int count;
    int selected;
} PoseDB;

void pose_db_init(PoseDB *db);
bool pose_db_load(PoseDB *db, const char *file);
bool pose_db_save(const PoseDB *db, const char *file);
bool pose_db_capture(PoseDB *db, const PhotoRef *p, int person,
                     const char *name);
int pose_db_import_jsonl(PoseDB *db, const char *file);
bool pose_db_export_json(const PoseDB *db, const char *file);
bool pose_db_delete(PoseDB *db, int index);
void pose_db_apply(const PoseEntry *e, CharSpec *c);

#endif
