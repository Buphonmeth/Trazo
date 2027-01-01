#include "library.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <direct.h>
#define LIB_MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#define LIB_MKDIR(p) mkdir((p), 0777)
#endif

#include "image.h"
#include "platform.h"

#define SEL_FILE "biblioteca.txt"

static const char *base_name(const char *p) {
    const char *a = strrchr(p, '\\');
    const char *b = strrchr(p, '/');
    if (a && b) return (a > b ? a : b) + 1;
    if (a) return a + 1;
    if (b) return b + 1;
    return p;
}

void library_init(Library *l) {
    if (!l) return;
    memset(l, 0, sizeof(*l));
}

void library_free(Library *l) {
    if (!l) return;
    for (int i = 0; i < l->count; i++) {
        free(l->thumb[i].rgba);
        l->thumb[i].rgba = NULL;
        l->thumb[i].w = l->thumb[i].h = 0;
        l->thumb_state[i] = 0;
    }
    l->count = 0;
    l->loaded = false;
}

static void save_selection(const Library *l) {
    char buf[8192];
    int n = 0;
    for (int i = 0; i < l->count && n < (int)sizeof(buf) - 80; i++)
        n += snprintf(buf + n, sizeof(buf) - (size_t)n, "%s=%d\n",
                      base_name(l->paths[i]), l->selected[i] ? 1 : 0);
    if (n > 0 && !plat_save_write(SEL_FILE, buf, (size_t)n)) {
        FILE *f = fopen(SEL_FILE, "wb");
        if (f) {
            fwrite(buf, 1, (size_t)n, f);
            fclose(f);
        }
    }
}

static void load_selection(Library *l) {
    void *data = NULL;
    size_t size = 0;
    if (!plat_save_read(SEL_FILE, &data, &size)) {
        FILE *f = fopen(SEL_FILE, "rb");
        if (!f) return;
        fseek(f, 0, SEEK_END);
        long n = ftell(f);
        fseek(f, 0, SEEK_SET);
        if (n > 0 && n < 1 << 20) {
            data = malloc((size_t)n + 1);
            if (data) {
                size = fread(data, 1, (size_t)n, f);
                ((char *)data)[size] = 0;
            }
        }
        fclose(f);
    }
    if (!data) return;
    char *text = (char *)data;
    char *line = text;
    while (line && *line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        char *eq = strchr(line, '=');
        if (eq) {
            *eq = 0;
            for (int i = 0; i < l->count; i++) {
                if (!strcmp(base_name(l->paths[i]), line)) {
                    l->selected[i] = (uint8_t)(atoi(eq + 1) ? 1 : 0);
                    break;
                }
            }
        }
        line = nl ? nl + 1 : NULL;
    }
    free(data);
}

void library_scan(Library *l, const char *dir) {
    if (!l || !dir || l->loaded) return;
    library_free(l);
    int n = plat_list_images(dir, l->paths, LIB_MAX);
    l->count = n < 0 ? 0 : n;
    for (int i = 0; i < l->count; i++) {
        l->selected[i] = 1;
        l->thumb_state[i] = 0;
        memset(&l->thumb[i], 0, sizeof(l->thumb[i]));
    }
    l->loaded = true;
    load_selection(l);
}

const GfxImage *library_thumb(Library *l, int index) {
    if (!l || index < 0 || index >= l->count) return NULL;
    if (l->thumb_state[index] == 2) return NULL;
    if (l->thumb_state[index] == 1) return &l->thumb[index];
    l->thumb_state[index] = 2;
    Image img;
    memset(&img, 0, sizeof(img));
    if (!plat_load_image(l->paths[index], &img.w, &img.h, &img.rgba))
        return NULL;
    image_downscale(&img, 240);
    l->thumb[index].w = img.w;
    l->thumb[index].h = img.h;
    l->thumb[index].rgba = img.rgba;
    l->thumb_state[index] = 1;
    return &l->thumb[index];
}

void library_rescan(Library *l, const char *dir) {
    if (!l) return;
    l->loaded = false;
    library_free(l);
    library_scan(l, dir);
}

int library_selected_count(const Library *l) {
    if (!l) return 0;
    int n = 0;
    for (int i = 0; i < l->count; i++) n += l->selected[i] ? 1 : 0;
    return n;
}

void library_toggle(Library *l, int index) {
    if (!l || index < 0 || index >= l->count) return;
    l->selected[index] = l->selected[index] ? 0 : 1;
    save_selection(l);
}

void library_set_all(Library *l, bool selected) {
    if (!l) return;
    for (int i = 0; i < l->count; i++)
        l->selected[i] = selected ? 1 : 0;
    save_selection(l);
}

bool library_train(const Library *l, PhotoTraining *out) {
    if (!l || !out) return false;
    const char *paths[LIB_MAX];
    int n = 0;
    for (int i = 0; i < l->count; i++)
        if (l->selected[i]) paths[n++] = l->paths[i];
    if (n == 0) return false;
    return photo_train_paths(paths, n, out);
}

int library_discard_unselected(Library *l, const char *dest_dir) {
    if (!l || !dest_dir || !dest_dir[0]) return 0;
    LIB_MKDIR(dest_dir);
    int moved = 0;
    for (int i = 0; i < l->count; i++) {
        if (l->selected[i]) continue;
        char dst[600];
        snprintf(dst, sizeof(dst), "%s/%s", dest_dir, base_name(l->paths[i]));
        if (rename(l->paths[i], dst) == 0) moved++;
    }
    return moved;
}
