/*
 * trazo_uv_export_bridge.c
 * Exporta el atlas UV por triángulo (3 loops UV) y el grupo semántico dominante
 * de Mujer_Base_MPFB a un binario + manifiesto verificable. La triangulación y
 * el orden de triángulos deben ser los mismos que usa blender_motor_t3_export.py
 * (mesh.loop_triangles), para que ti coincida 1:1 con MotorT3::tris.
 *
 * Compilar:
 *   gcc -O2 -shared -o build/trazo_uv_export_bridge.dll tools/trazo_uv_export_bridge.c -lbcrypt
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#ifdef _WIN32
#include <windows.h>
#include <bcrypt.h>
#endif

#ifdef _WIN32
#define TRAZO_API __declspec(dllexport)
#else
#define TRAZO_API
#endif

#define TRAZO_UV_MAGIC 0x545A5556u /* "TZUV" */

#pragma pack(push, 1)
typedef struct {
    uint32_t magic;
    uint32_t version;
    uint32_t n_tris;
    uint32_t n_kept_verts;
    uint32_t valid_uv_tris;
    uint32_t out_of_bounds_uvs;
} TrazoUvHeader;

typedef struct {
    float    uv[6];
    uint16_t sem_group_id;
    uint16_t flags;
} TrazoUvTriRecord;
#pragma pack(pop)

static uint64_t fnv1a_bytes(const void *data, size_t n) {
    const unsigned char *p = (const unsigned char *)data;
    uint64_t h = 14695981039346656037ULL;
    for (size_t i = 0; i < n; ++i) { h ^= (uint64_t)p[i]; h *= 1099511628211ULL; }
    return h;
}

#ifdef _WIN32
static int sha256_file_hex(const char *path, char out[65]) {
    if (!path || !out) return 0;
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    BCRYPT_ALG_HANDLE hAlg = NULL;
    BCRYPT_HASH_HANDLE hHash = NULL;
    unsigned char *obj = NULL;
    unsigned char digest[32];
    int ok = 0;
    do {
        if (BCryptOpenAlgorithmProvider(&hAlg, BCRYPT_SHA256_ALGORITHM, NULL, 0) != 0) break;
        DWORD obj_len = 0, got = 0;
        if (BCryptGetProperty(hAlg, BCRYPT_OBJECT_LENGTH, (PUCHAR)&obj_len,
                              sizeof(obj_len), &got, 0) != 0) break;
        obj = (unsigned char *)malloc(obj_len ? obj_len : 1);
        if (!obj) break;
        if (BCryptCreateHash(hAlg, &hHash, obj, obj_len, NULL, 0, 0) != 0) break;
        unsigned char buf[65536];
        size_t nr;
        while ((nr = fread(buf, 1, sizeof(buf), f)) > 0) {
            if (BCryptHashData(hHash, buf, (ULONG)nr, 0) != 0) break;
        }
        if (ferror(f)) break;
        if (BCryptFinishHash(hHash, digest, 32, 0) != 0) break;
        for (int i = 0; i < 32; ++i) sprintf(out + i * 2, "%02x", (unsigned)digest[i]);
        out[64] = '\0';
        ok = 1;
    } while (0);
    if (hHash) BCryptDestroyHash(hHash);
    if (hAlg) BCryptCloseAlgorithmProvider(hAlg, 0);
    free(obj);
    fclose(f);
    return ok;
}
#else
static int sha256_file_hex(const char *path, char out[65]) {
    (void)path; (void)out; return 0;
}
#endif

static void json_put_string(FILE *f, const char *s, size_t n) {
    fputc('"', f);
    for (size_t i = 0; i < n; ++i) {
        unsigned char c = (unsigned char)s[i];
        if (c == '"' || c == '\\') { fputc('\\', f); fputc(c, f); }
        else if (c == '\n') fputs("\\n", f);
        else if (c == '\r') fputs("\\r", f);
        else if (c == '\t') fputs("\\t", f);
        else if (c < 0x20) fprintf(f, "\\u%04x", (unsigned)c);
        else fputc(c, f);
    }
    fputc('"', f);
}

TRAZO_API int trazo_c_export_uv_y_grupos(
    const char *out_bin_path,
    const char *out_json_path,
    const int32_t *tri_verts,      /* [n_tris*3] índices de vértice en Blender */
    const float *tri_loop_uvs,     /* [n_tris*6] (u0,v0,u1,v1,u2,v2) */
    const uint16_t *vert_group_id, /* [n_verts] grupo semántico dominante (1..N; 0 = ninguno) */
    const uint8_t *vert_is_kept,   /* [n_verts] 1 = cuerpo kept (13.380) */
    const char *group_names,        /* nombres de grupo separados por NUL, n_groups entradas */
    int n_groups,
    int n_tris,
    int n_verts,
    int n_kept_verts) {
    if (!out_bin_path || !out_json_path || !tri_verts || !tri_loop_uvs ||
        !vert_group_id || !vert_is_kept || n_tris <= 0 || n_verts <= 0 ||
        n_kept_verts <= 0 || n_kept_verts > n_verts || n_groups < 0 ||
        (n_groups > 0 && !group_names)) return -1;

    int kept_flags = 0;
    for (int i = 0; i < n_verts; ++i) if (vert_is_kept[i]) kept_flags++;
    if (kept_flags != n_kept_verts) return -6;

    TrazoUvTriRecord *recs = (TrazoUvTriRecord *)calloc((size_t)n_tris, sizeof(TrazoUvTriRecord));
    if (!recs) return -2;
    uint32_t valid_uv_tris = 0, oob_uvs = 0, body_tris = 0;
    uint32_t body_group0 = 0;
    for (int i = 0; i < n_verts; ++i)
        if (vert_is_kept[i] && vert_group_id[i] == 0) body_group0++;
    float min_u = 1e30f, max_u = -1e30f, min_v = 1e30f, max_v = -1e30f;

    for (int t = 0; t < n_tris; ++t) {
        int32_t v0 = tri_verts[t * 3 + 0];
        int32_t v1 = tri_verts[t * 3 + 1];
        int32_t v2 = tri_verts[t * 3 + 2];
        if (v0 < 0 || v0 >= n_verts || v1 < 0 || v1 >= n_verts || v2 < 0 || v2 >= n_verts) {
            free(recs); return -3;
        }
        int is_body = (vert_is_kept[v0] && vert_is_kept[v1] && vert_is_kept[v2]) ? 1 : 0;
        if (is_body) body_tris++;
        uint16_t g0 = vert_group_id[v0], g1 = vert_group_id[v1], g2 = vert_group_id[v2];
        uint16_t g_tri = (g0 == g1 || g0 == g2) ? g0 : ((g1 == g2) ? g1 : g0);
        recs[t].sem_group_id = g_tri;

        int uv_ok = 1;
        for (int c = 0; c < 6; ++c) {
            float val = tri_loop_uvs[t * 6 + c];
            recs[t].uv[c] = val;
            if (!isfinite(val)) {
                uv_ok = 0;
            } else if (is_body) {
                if (c % 2 == 0) {
                    if (val < min_u) min_u = val;
                    if (val > max_u) max_u = val;
                } else {
                    if (val < min_v) min_v = val;
                    if (val > max_v) max_v = val;
                }
                if (val < -1e-4f || val > 1.0f + 1e-4f) { oob_uvs++; uv_ok = 0; }
            }
        }
        float du1 = recs[t].uv[2] - recs[t].uv[0], dv1 = recs[t].uv[3] - recs[t].uv[1];
        float du2 = recs[t].uv[4] - recs[t].uv[0], dv2 = recs[t].uv[5] - recs[t].uv[1];
        float area2 = fabsf(du1 * dv2 - dv1 * du2);
        if (is_body && area2 < 1e-10f) uv_ok = 0;
        if (is_body && uv_ok) valid_uv_tris++;
        recs[t].flags = (uint16_t)((is_body ? 1 : 0) | (uv_ok ? 2 : 0));
    }

    TrazoUvHeader hdr;
    hdr.magic = TRAZO_UV_MAGIC;
    hdr.version = 1;
    hdr.n_tris = (uint32_t)n_tris;
    hdr.n_kept_verts = (uint32_t)n_kept_verts;
    hdr.valid_uv_tris = valid_uv_tris;
    hdr.out_of_bounds_uvs = oob_uvs;

    FILE *fb = fopen(out_bin_path, "wb");
    if (!fb) { free(recs); return -4; }
    int wok = fwrite(&hdr, sizeof(hdr), 1, fb) == 1 &&
               fwrite(recs, sizeof(TrazoUvTriRecord), (size_t)n_tris, fb) == (size_t)n_tris;
    fclose(fb);
    if (!wok) { free(recs); return -4; }
    uint64_t tri_hash = fnv1a_bytes(tri_verts, (size_t)n_tris * 3u * sizeof(int32_t));
    free(recs);

    char bin_sha[65];
    if (!sha256_file_hex(out_bin_path, bin_sha)) return -8;
    int c8_ok = (body_tris > 0 && n_groups > 0 && group_names && body_group0 == 0) ? 1 : 0;
    int c9_ok = (body_tris > 0 && valid_uv_tris == body_tris && oob_uvs == 0) ? 1 : 0;

    FILE *fj = fopen(out_json_path, "w");
    if (!fj) return -5;
    fprintf(fj,
        "{\n"
        "  \"schema\": \"trazo.uv_semantic_atlas/1\",\n"
        "  \"mesh_object\": \"Mujer_Base_MPFB\",\n"
        "  \"n_tris_total\": %d,\n"
        "  \"n_tris_body\": %u,\n"
        "  \"n_verts\": %d,\n"
        "  \"n_kept_verts\": %d,\n"
        "  \"valid_uv_tris\": %u,\n"
        "  \"out_of_bounds_uvs\": %u,\n"
        "  \"uv_bounds\": {\"min_u\": %.8f, \"max_u\": %.8f, \"min_v\": %.8f, \"max_v\": %.8f},\n"
        "  \"tri_order_fnv1a64\": \"0x%016llx\",\n"
        "  \"bin_sha256\": \"%s\",\n"
        "  \"bin_bytes\": %lu,\n"
        "  \"C8_semantic_group_map_available\": %s,\n"
        "  \"C9_uv_atlas_verified\": %s,\n"
        "  \"C9_scope\": \"estructura UV por loop valida en [0,1]; no implica marcas R7 transferidas ni cobertura C10\",\n"
        "  \"C10_real_base3d_coverage_ge_98\": false,\n"
        "  \"R7_marks_applied\": false,\n"
        "  \"body_verts_with_group0\": %u,\n"
        "  \"semantic_groups\": [",
        n_tris, body_tris, n_verts, n_kept_verts, valid_uv_tris, oob_uvs,
        (double)min_u, (double)max_u, (double)min_v, (double)max_v,
        (unsigned long long)tri_hash, bin_sha,
        (unsigned long)(sizeof(TrazoUvHeader) + (size_t)n_tris * sizeof(TrazoUvTriRecord)),
        c8_ok ? "true" : "false", c9_ok ? "true" : "false", body_group0);
    const char *gp = group_names;
    for (int i = 0; i < n_groups; ++i) {
        const char *e = gp;
        while (*e) e++;
        if (i) fputs(", ", fj);
        fprintf(fj, "{\"id\": %d, \"name\": ", i + 1);
        json_put_string(fj, gp, (size_t)(e - gp));
        fputc('}', fj);
        gp = (i + 1 < n_groups) ? e + 1 : e;
    }
    fputs("]\n}\n", fj);
    fclose(fj);
    return (c8_ok && c9_ok) ? 0 : 1;
}
