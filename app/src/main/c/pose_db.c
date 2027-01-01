/**
 * @file pose_db.c
 * @brief Persistencia, importación y aplicación de la base de poses.
 */
#include "pose_db.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define DB_FILE                                                               \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"      \
    "refs_privadas\\poses_db.txt"
#define BATCH_FILE                                                            \
    "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\"      \
    "refs_privadas\\pose_auto.jsonl"

static const char *base_name(const char *p) {
    const char *a = strrchr(p, '\\');
    const char *b = strrchr(p, '/');
    if (a && b) return (a > b ? a : b) + 1;
    if (a) return a + 1;
    if (b) return b + 1;
    return p;
}

void pose_db_init(PoseDB *db) {
    if (!db) return;
    memset(db, 0, sizeof(*db));
    db->selected = -1;
}

bool pose_db_load(PoseDB *db, const char *file) {
    if (!db) return false;
    pose_db_init(db);
    const char *path = file && file[0] ? file : DB_FILE;
    FILE *f = fopen(path, "rb");
    if (!f) f = fopen("poses_db.txt", "rb");
    if (!f) return false;
    char line[2048];
    while (fgets(line, sizeof(line), f)) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        if (strncmp(line, "pose=", 5) || db->count >= POSE_DB_MAX) continue;
        char *s = line + 5;
        char *fields[6] = {0};
        int nfields = 0;
        for (int i = 0; i < 6; i++) {
            fields[i] = s;
            nfields++;
            char *bar = strchr(s, '|');
            if (!bar) break;
            *bar = 0;
            s = bar + 1;
        }
        if (nfields < 6) continue;
        PoseEntry *e = &db->entry[db->count];
        snprintf(e->name, sizeof(e->name), "%s", fields[0]);
        snprintf(e->source, sizeof(e->source), "%s", fields[1]);
        e->frame = atoi(fields[2]);
        e->confidence = (float)atof(fields[3]);
        sscanf(fields[4], "%f,%f,%f,%f", &e->bbox[0], &e->bbox[1],
               &e->bbox[2], &e->bbox[3]);
        char *j = fields[5];
        int got = 0;
        while (j && *j && got < PH_COUNT) {
            float x = 0, y = 0;
            if (sscanf(j, "%f,%f", &x, &y) == 2) {
                e->joint[got][0] = x;
                e->joint[got][1] = y;
                got++;
            }
            char *semi = strchr(j, ';');
            j = semi ? semi + 1 : NULL;
        }
        if (got == PH_COUNT) {
            e->used = true;
            db->count++;
        }
    }
    fclose(f);
    if (db->count > 0) db->selected = 0;
    return db->count > 0;
}

bool pose_db_save(const PoseDB *db, const char *file) {
    if (!db) return false;
    const char *path = file && file[0] ? file : DB_FILE;
    char buf[131072];
    int n = snprintf(buf, sizeof(buf), "version=1\n");
    for (int i = 0; i < db->count && n < (int)sizeof(buf) - 512; i++) {
        const PoseEntry *e = &db->entry[i];
        n += snprintf(buf + n, sizeof(buf) - (size_t)n,
                      "pose=%s|%s|%d|%.2f|%.4f,%.4f,%.4f,%.4f|",
                      e->name, e->source, e->frame, (double)e->confidence,
                      (double)e->bbox[0], (double)e->bbox[1],
                      (double)e->bbox[2], (double)e->bbox[3]);
        for (int k = 0; k < PH_COUNT; k++)
            n += snprintf(buf + n, sizeof(buf) - (size_t)n, "%s%.4f,%.4f",
                          k ? ";" : "", (double)e->joint[k][0],
                          (double)e->joint[k][1]);
        n += snprintf(buf + n, sizeof(buf) - (size_t)n, "\n");
    }
    FILE *f = fopen(path, "wb");
    if (!f) return false;
    bool ok = fwrite(buf, 1, (size_t)n, f) == (size_t)n;
    fclose(f);
    return ok;
}

bool pose_db_capture(PoseDB *db, const PhotoRef *p, int person,
                     const char *name) {
    if (!db || !p || db->count >= POSE_DB_MAX) return false;
    if (person < 0 || person >= p->npeople) return false;
    PoseEntry *e = &db->entry[db->count];
    memset(e, 0, sizeof(*e));
    snprintf(e->name, sizeof(e->name), "%s",
             name && name[0] ? name : "Pose");
    snprintf(e->source, sizeof(e->source), "%s", base_name(p->path));
    e->frame = p->frame;
    e->confidence = p->people[person].confidence;
    memcpy(e->bbox, p->people[person].bbox, sizeof(e->bbox));
    memcpy(e->joint, p->people[person].joint, sizeof(e->joint));
    e->used = true;
    db->count++;
    db->selected = db->count - 1;
    return true;
}

static const char *find_str(const char *line, const char *key) {
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = strstr(line, pat);
    if (!p) return NULL;
    p += strlen(pat);
    while (*p == ' ' || *p == '\t') p++;
    if (*p != ':') return NULL;
    p++;
    while (*p == ' ' || *p == '\t') p++;
    if (*p == '"') p++;
    return p;
}

static bool find_joint(const char *line, const char *key, float *x, float *y) {
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = strstr(line, pat);
    if (!p) return false;
    p += strlen(pat);
    while (*p == ' ' || *p == '\t') p++;
    if (*p != ':') return false;
    p++;
    while (*p == ' ' || *p == '\t') p++;
    if (*p != '[') return false;
    return sscanf(p + 1, "%f,%f", x, y) == 2;
}

static int find_num(const char *line, const char *key, int fallback) {
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = strstr(line, pat);
    if (!p) return fallback;
    p += strlen(pat);
    while (*p && *p != ':') p++;
    if (*p == ':') p++;
    return atoi(p);
}

static float find_float(const char *line, const char *key, float fallback) {
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = strstr(line, pat);
    if (!p) return fallback;
    p += strlen(pat);
    while (*p && *p != ':') p++;
    if (*p == ':') p++;
    return (float)atof(p);
}

int pose_db_import_jsonl(PoseDB *db, const char *file) {
    if (!db) return 0;
    const char *path = file && file[0] ? file : BATCH_FILE;
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    char line[4096];
    int added = 0;
    while (fgets(line, sizeof(line), f) && db->count < POSE_DB_MAX) {
        if (!strstr(line, "\"puntos\"")) continue;
        const char *arch = find_str(line, "archivo");
        if (!arch) continue;
        char src[96];
        size_t sn = 0;
        while (arch[sn] && arch[sn] != '"' && sn < sizeof(src) - 1) {
            src[sn] = arch[sn];
            sn++;
        }
        src[sn] = 0;
        int persona = find_num(line, "persona", 1);
        PoseEntry *e = &db->entry[db->count];
        memset(e, 0, sizeof(*e));
        snprintf(e->source, sizeof(e->source), "%s", src);
        const char *dot = strrchr(src, '.');
        int cut = dot ? (int)(dot - src) : (int)strlen(src);
        if (cut > 30) cut = 30;
        snprintf(e->name, sizeof(e->name), "%.*s P%d", cut, src, persona);
        const char *enc = find_str(line, "encuadre");
        e->frame = 0;
        if (enc && !strncmp(enc, "medio", 5)) e->frame = 1;
        if (enc && !strncmp(enc, "retrato", 7)) e->frame = 2;
        const char *box = strstr(line, "\"caja\"");
        if (box) {
            box = strchr(box, ':');
            if (box) sscanf(box + 1, " [%f,%f,%f,%f", &e->bbox[0],
                            &e->bbox[1], &e->bbox[2], &e->bbox[3]);
        }
        e->confidence = find_float(line, "confianza", 0.6f);
        static const char *keys[PH_COUNT] = {
            "cabeza", "barbilla", "cuello", "hombro_i", "hombro_d",
            "codo_i", "codo_d", "muneca_i", "muneca_d", "cadera_i",
            "cadera_d", "rodilla_i", "rodilla_d", "tobillo_i", "tobillo_d"};
        int got = 0;
        for (int k = 0; k < PH_COUNT; k++) {
            float x, y;
            if (find_joint(line, keys[k], &x, &y)) {
                e->joint[k][0] = x;
                e->joint[k][1] = y;
                got++;
            }
        }
        if (got == PH_COUNT) {
            e->used = true;
            db->count++;
            added++;
        }
    }
    fclose(f);
    if (added && db->selected < 0) db->selected = 0;
    return added;
}

bool pose_db_export_json(const PoseDB *db, const char *file) {
    if (!db || !file || !file[0]) return false;
    FILE *f = fopen(file, "wb");
    if (!f) return false;
    fprintf(f, "[\n");
    for (int i = 0; i < db->count; i++) {
        const PoseEntry *e = &db->entry[i];
        fprintf(f, "  {\"name\":\"%s\",\"source\":\"%s\",\"frame\":%d,"
                   "\"confidence\":%.2f,\"bbox\":[%.4f,%.4f,%.4f,%.4f],"
                   "\"joints\":{",
                e->name, e->source, e->frame, (double)e->confidence,
                (double)e->bbox[0], (double)e->bbox[1], (double)e->bbox[2],
                (double)e->bbox[3]);
        static const char *keys[PH_COUNT] = {
            "cabeza", "barbilla", "cuello", "hombro_i", "hombro_d",
            "codo_i", "codo_d", "muneca_i", "muneca_d", "cadera_i",
            "cadera_d", "rodilla_i", "rodilla_d", "tobillo_i", "tobillo_d"};
        for (int k = 0; k < PH_COUNT; k++)
            fprintf(f, "%s\"%s\":[%.4f,%.4f]", k ? "," : "", keys[k],
                    (double)e->joint[k][0], (double)e->joint[k][1]);
        fprintf(f, "}}%s\n", i + 1 < db->count ? "," : "");
    }
    fprintf(f, "]\n");
    fclose(f);
    return true;
}

bool pose_db_delete(PoseDB *db, int index) {
    if (!db || index < 0 || index >= db->count) return false;
    for (int i = index; i < db->count - 1; i++) db->entry[i] = db->entry[i + 1];
    db->count--;
    memset(&db->entry[db->count], 0, sizeof(PoseEntry));
    if (db->selected >= db->count) db->selected = db->count - 1;
    return true;
}

void pose_db_apply(const PoseEntry *e, CharSpec *c) {
    if (!e || !c) return;
    const float (*j)[2] = e->joint;
    float shx = (j[PH_SH_L][0] + j[PH_SH_R][0]) * 0.5f;
    float shy = (j[PH_SH_L][1] + j[PH_SH_R][1]) * 0.5f;
    float hpx = (j[PH_HIP_L][0] + j[PH_HIP_R][0]) * 0.5f;
    float hpy = (j[PH_HIP_L][1] + j[PH_HIP_R][1]) * 0.5f;
    float span = hpy - shy;
    if (span < 0.01f) span = 0.01f;
    c->lean = fmaxf(-1.0f, fminf(1.0f, (shx - hpx) / span * 1.15f));

    float dax = j[PH_HEAD][0] - j[PH_CHIN][0];
    float day = j[PH_CHIN][1] - j[PH_HEAD][1];
    c->head_tilt = fmaxf(-1.0f, fminf(1.0f, atan2f(dax, day > 0.001f ?
                                                   day : 0.001f) / 0.45f));

    float al = atan2f(-(j[PH_WR_L][0] - j[PH_SH_L][0]),
                      j[PH_WR_L][1] - j[PH_SH_L][1]);
    float ar = atan2f(j[PH_WR_R][0] - j[PH_SH_R][0],
                      j[PH_WR_R][1] - j[PH_SH_R][1]);
    c->arm_l = fmaxf(-1.0f, fminf(1.0f, (al - 0.08f) / 0.36f));
    c->arm_r = fmaxf(-1.0f, fminf(1.0f, (ar - 0.08f) / 0.36f));

    float hipw = fabsf(j[PH_HIP_R][0] - j[PH_HIP_L][0]);
    if (hipw < 0.01f) hipw = 0.01f;
    float stance = fabsf(j[PH_ANK_L][0] - j[PH_ANK_R][0]) / hipw;
    c->stance = fmaxf(0.0f, fminf(1.0f, (stance - 0.45f) / 0.55f));

    if (e->frame == 0) {
        float hh = 2.0f * (j[PH_CHIN][1] - j[PH_HEAD][1]);
        if (hh > 0.01f) {
            float top = j[PH_HEAD][1] - (j[PH_CHIN][1] - j[PH_HEAD][1]);
            float foot = (j[PH_ANK_L][1] + j[PH_ANK_R][1]) * 0.5f;
            c->heads = fmaxf(6.0f, fminf(9.0f, (foot - top) / hh));
        }
    }
    char_validate(c);
}
