/**
 * @file platform_host.c
 * @brief Plataforma de pruebas: archivos locales y sin permisos.
 */
#include "platform.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <dirent.h>

#include "image.h"

float plat_density = 2.0f;
static char g_export[512];

/* El preview corre desde la raíz del proyecto, pero la app resuelve modelo y
 * evidencia como si el ejecutable estuviera en build/ o dist/: sube un nivel
 * y añade assets/ o docs/. Devolver "build" reproduce esa relación. */
const char *plat_exe_dir(void) {
    return "build";
}

void plat_log(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
}

double plat_now(void) {
    struct timespec ts;
    timespec_get(&ts, TIME_UTC);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

static bool read_file(const char *path, void **out, size_t *size) {
    FILE *f = fopen(path, "rb");
    if (!f) return false;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n <= 0) {
        fclose(f);
        return false;
    }
    void *buf = malloc((size_t)n + 1);
    if (!buf) {
        fclose(f);
        return false;
    }
    if (fread(buf, 1, (size_t)n, f) != (size_t)n) {
        free(buf);
        fclose(f);
        return false;
    }
    ((char *)buf)[(size_t)n] = 0;
    fclose(f);
    *out = buf;
    *size = (size_t)n;
    return true;
}

bool plat_asset(const char *name, void **out, size_t *size) {
    char path[1024];
    snprintf(path, sizeof(path), "app/src/main/assets/%s", name);
    return read_file(path, out, size);
}

bool plat_save_read(const char *name, void **out, size_t *size) {
    char path[1024];
    snprintf(path, sizeof(path), "build/%s", name);
    return read_file(path, out, size);
}

bool plat_save_write(const char *name, const void *data, size_t size) {
    char path[1024];
    snprintf(path, sizeof(path), "build/%s", name);
    FILE *f = fopen(path, "wb");
    if (!f) return false;
    bool ok = fwrite(data, 1, size, f) == size;
    fclose(f);
    return ok;
}

bool plat_export_file(const char *name, const void *data, size_t size) {
    snprintf(g_export, sizeof(g_export), "build/export/%s", name);
    FILE *f = fopen(g_export, "wb");
    if (!f) return false;
    bool ok = fwrite(data, 1, size, f) == size;
    fclose(f);
    return ok;
}

const char *plat_export_path(void) { return g_export; }

/* --- Imágenes ------------------------------------------------------------ */

bool plat_load_image(const char *path, int *w, int *h, uint8_t **rgba) {
    if (!path || !w || !h || !rgba) return false;
    *w = *h = 0;
    *rgba = NULL;
    FILE *f = fopen(path, "rb");
    if (!f) return false;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n <= 0 || n > 64 * 1024 * 1024) {
        fclose(f);
        return false;
    }
    uint8_t *buf = (uint8_t *)malloc((size_t)n);
    if (!buf) {
        fclose(f);
        return false;
    }
    bool ok = fread(buf, 1, (size_t)n, f) == (size_t)n;
    fclose(f);
    Image img;
    ok = ok && image_bmp_decode(buf, (size_t)n, &img);
    free(buf);
    if (!ok) return false;
    *w = img.w;
    *h = img.h;
    *rgba = img.rgba;
    return true;
}

bool plat_asset_image(const char *name, int *w, int *h, uint8_t **rgba) {
    char path[1024];
    snprintf(path, sizeof(path), "app/src/main/assets/%s", name);
    return plat_load_image(path, w, h, rgba);
}

bool plat_pick_image(char *out_path, size_t cap) {
    const char *demo = "app/src/main/assets/referencia_demo.bmp";
    if (!out_path || cap < 2) return false;
    snprintf(out_path, cap, "%s", demo);
    FILE *f = fopen(demo, "rb");
    if (!f) return false;
    fclose(f);
    return true;
}

bool plat_pick_measure_file(char *out_path, size_t cap) {
    (void)out_path; (void)cap;
    return false;
}

void plat_set_pick_dir(const char *dir) { (void)dir; }

bool plat_run_refs_script(void) { return false; }
bool plat_refs_busy(void) { return false; }
bool plat_refs_status(char *out, size_t cap, bool *busy) {
    if (out && cap) out[0] = 0;
    if (busy) *busy = false;
    return false;
}
bool plat_open_refs_log(void) { return false; }
bool plat_open_refs_folder(void) { return false; }

bool plat_run_tool(const char *args) {
    (void)args;
    return false;
}

bool plat_run_morph(float muscle, float bust, float hip) {
    (void)muscle; (void)bust; (void)hip;
    return false;
}

bool plat_start_tool(const char *args) {
    (void)args;
    return false;
}

bool plat_open_folder(const char *path) {
    (void)path;
    return false;
}

bool plat_open_file(const char *path) {
    (void)path;
    return false;
}

bool plat_measure_native(void) {
    return false;
}

bool plat_compare_views(void) {
    return false;
}

int plat_list_images(const char *dir, char out[][512], int max) {
    if (!dir || !dir[0] || max <= 0) return 0;
    DIR *d = opendir(dir);
    if (!d) return 0;
    int n = 0;
    struct dirent *e;
    while (n < max && (e = readdir(d)) != NULL) {
        const char *dot = strrchr(e->d_name, '.');
        if (!dot) continue;
        if (_stricmp(dot, ".jpg") && _stricmp(dot, ".jpeg") &&
            _stricmp(dot, ".png") && _stricmp(dot, ".bmp"))
            continue;
        snprintf(out[n], 512, "%s/%s", dir, e->d_name);
        n++;
    }
    closedir(d);
    return n;
}

void plat_insets(int *top, int *bottom, int *left, int *right) {
    if (top) *top = 0;
    if (bottom) *bottom = 0;
    if (left) *left = 0;
    if (right) *right = 0;
}

bool plat_open_project_doc(const char *relative_path) { (void)relative_path; return false; }

bool plat_measure_reference_local(void) { return false; }

bool plat_prepare_reference_db(void) { return false; }
