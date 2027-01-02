/**
 * @file trazo_json.c
 * @brief Implementación del parser JSON mínimo para los portes C.
 */
#include "trazo_json.h"

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    const char *p;
    const char *end;
    int depth;
} TrazoJsonParser;

static void skip_ws(TrazoJsonParser *s) {
    while (s->p < s->end) {
        unsigned char c = (unsigned char)*s->p;
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') s->p++;
        else break;
    }
}

static TrazoJsonValue *new_value(TrazoJsonType type) {
    TrazoJsonValue *v = (TrazoJsonValue *)calloc(1, sizeof(*v));
    if (v) v->type = type;
    return v;
}

static char *parse_string(TrazoJsonParser *s) {
    if (s->p >= s->end || *s->p != '"') return NULL;
    s->p++;
    size_t cap = (size_t)(s->end - s->p) + 1;
    char *out = (char *)malloc(cap);
    if (!out) return NULL;
    size_t n = 0;
    while (s->p < s->end) {
        unsigned char c = (unsigned char)*s->p++;
        if (c == '"') {
            out[n] = '\0';
            return out;
        }
        if (c == '\\') {
            if (s->p >= s->end) break;
            unsigned char e = (unsigned char)*s->p++;
            switch (e) {
                case '"': out[n++] = '"'; break;
                case '\\': out[n++] = '\\'; break;
                case '/': out[n++] = '/'; break;
                case 'b': out[n++] = '\b'; break;
                case 'f': out[n++] = '\f'; break;
                case 'n': out[n++] = '\n'; break;
                case 'r': out[n++] = '\r'; break;
                case 't': out[n++] = '\t'; break;
                case 'u': {
                    if (s->end - s->p < 4) { free(out); return NULL; }
                    unsigned cp = 0;
                    for (int i = 0; i < 4; ++i) {
                        unsigned char h = (unsigned char)*s->p++;
                        unsigned v;
                        if (h >= '0' && h <= '9') v = (unsigned)(h - '0');
                        else if (h >= 'a' && h <= 'f') v = (unsigned)(h - 'a' + 10);
                        else if (h >= 'A' && h <= 'F') v = (unsigned)(h - 'A' + 10);
                        else { free(out); return NULL; }
                        cp = (cp << 4) | v;
                    }
                    if (cp < 0x80) out[n++] = (char)cp;
                    else if (cp < 0x800) {
                        out[n++] = (char)(0xC0 | (cp >> 6));
                        out[n++] = (char)(0x80 | (cp & 0x3F));
                    } else {
                        out[n++] = (char)(0xE0 | (cp >> 12));
                        out[n++] = (char)(0x80 | ((cp >> 6) & 0x3F));
                        out[n++] = (char)(0x80 | (cp & 0x3F));
                    }
                    break;
                }
                default:
                    free(out);
                    return NULL;
            }
        } else {
            if (c < 0x20) { free(out); return NULL; }
            out[n++] = (char)c;
        }
    }
    free(out);
    return NULL;
}

static int append_array(TrazoJsonValue *v, TrazoJsonValue *item) {
    if (v->as.array.count == v->as.array.cap) {
        size_t nc = v->as.array.cap ? v->as.array.cap * 2 : 4;
        TrazoJsonValue **ni = (TrazoJsonValue **)realloc(v->as.array.items,
                                                         nc * sizeof(*ni));
        if (!ni) return 0;
        v->as.array.items = ni;
        v->as.array.cap = nc;
    }
    v->as.array.items[v->as.array.count++] = item;
    return 1;
}

static int append_object(TrazoJsonValue *v, char *key, TrazoJsonValue *val) {
    if (v->as.object.count == v->as.object.cap) {
        size_t nc = v->as.object.cap ? v->as.object.cap * 2 : 4;
        char **nk = (char **)realloc(v->as.object.keys, nc * sizeof(*nk));
        if (!nk) return 0;
        v->as.object.keys = nk;
        TrazoJsonValue **nv = (TrazoJsonValue **)realloc(v->as.object.values,
                                                          nc * sizeof(*nv));
        if (!nv) return 0;
        v->as.object.values = nv;
        v->as.object.cap = nc;
    }
    v->as.object.keys[v->as.object.count] = key;
    v->as.object.values[v->as.object.count] = val;
    v->as.object.count++;
    return 1;
}

static TrazoJsonValue *parse_value(TrazoJsonParser *s);

static TrazoJsonValue *parse_array(TrazoJsonParser *s) {
    if (s->p >= s->end || *s->p != '[') return NULL;
    s->p++;
    TrazoJsonValue *v = new_value(TRAZO_JSON_ARRAY);
    if (!v) return NULL;
    skip_ws(s);
    if (s->p < s->end && *s->p == ']') { s->p++; return v; }
    for (;;) {
        TrazoJsonValue *item = parse_value(s);
        if (!item) { trazo_json_free(v); return NULL; }
        if (!append_array(v, item)) {
            trazo_json_free(item);
            trazo_json_free(v);
            return NULL;
        }
        skip_ws(s);
        if (s->p >= s->end) { trazo_json_free(v); return NULL; }
        if (*s->p == ',') { s->p++; continue; }
        if (*s->p == ']') { s->p++; return v; }
        trazo_json_free(v);
        return NULL;
    }
}

static TrazoJsonValue *parse_object(TrazoJsonParser *s) {
    if (s->p >= s->end || *s->p != '{') return NULL;
    s->p++;
    TrazoJsonValue *v = new_value(TRAZO_JSON_OBJECT);
    if (!v) return NULL;
    skip_ws(s);
    if (s->p < s->end && *s->p == '}') { s->p++; return v; }
    for (;;) {
        skip_ws(s);
        char *key = parse_string(s);
        if (!key) { trazo_json_free(v); return NULL; }
        skip_ws(s);
        if (s->p >= s->end || *s->p != ':') { free(key); trazo_json_free(v); return NULL; }
        s->p++;
        TrazoJsonValue *val = parse_value(s);
        if (!val) { free(key); trazo_json_free(v); return NULL; }
        if (!append_object(v, key, val)) {
            free(key);
            trazo_json_free(val);
            trazo_json_free(v);
            return NULL;
        }
        skip_ws(s);
        if (s->p >= s->end) { trazo_json_free(v); return NULL; }
        if (*s->p == ',') { s->p++; continue; }
        if (*s->p == '}') { s->p++; return v; }
        trazo_json_free(v);
        return NULL;
    }
}

static TrazoJsonValue *parse_value(TrazoJsonParser *s) {
    skip_ws(s);
    if (s->p >= s->end) return NULL;
    if (s->depth > 200) return NULL;
    s->depth++;
    TrazoJsonValue *v = NULL;
    unsigned char c = (unsigned char)*s->p;
    if (c == '{') v = parse_object(s);
    else if (c == '[') v = parse_array(s);
    else if (c == '"') {
        char *str = parse_string(s);
        if (str) {
            v = new_value(TRAZO_JSON_STRING);
            if (v) v->as.string = str;
            else free(str);
        }
    } else if (c == 't' && s->end - s->p >= 4 && !strncmp(s->p, "true", 4)) {
        s->p += 4;
        v = new_value(TRAZO_JSON_BOOL);
        if (v) v->as.boolean = 1;
    } else if (c == 'f' && s->end - s->p >= 5 && !strncmp(s->p, "false", 5)) {
        s->p += 5;
        v = new_value(TRAZO_JSON_BOOL);
        if (v) v->as.boolean = 0;
    } else if (c == 'n' && s->end - s->p >= 4 && !strncmp(s->p, "null", 4)) {
        s->p += 4;
        v = new_value(TRAZO_JSON_NULL);
    } else if (c == '-' || (c >= '0' && c <= '9')) {
        errno = 0;
        char *endp = NULL;
        const char *start = s->p;
        double d = strtod(start, &endp);
        if (endp != start && endp <= s->end) {
            s->p = endp;
            v = new_value(TRAZO_JSON_NUMBER);
            if (v) v->as.number = d;
        }
    }
    s->depth--;
    return v;
}

TrazoJsonValue *trazo_json_parse(const char *text) {
    if (!text) return NULL;
    TrazoJsonParser s;
    s.p = text;
    s.end = text + strlen(text);
    s.depth = 0;
    if (s.end - s.p >= 3 && (unsigned char)s.p[0] == 0xEF &&
        (unsigned char)s.p[1] == 0xBB && (unsigned char)s.p[2] == 0xBF)
        s.p += 3;
    TrazoJsonValue *v = parse_value(&s);
    if (!v) return NULL;
    skip_ws(&s);
    if (s.p != s.end) { trazo_json_free(v); return NULL; }
    return v;
}

TrazoJsonValue *trazo_json_parse_file(const char *path) {
    if (!path || !path[0]) return NULL;
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return NULL; }
    long sz = ftell(f);
    if (sz < 0) { fclose(f); return NULL; }
    if (fseek(f, 0, SEEK_SET) != 0) { fclose(f); return NULL; }
    char *buf = (char *)malloc((size_t)sz + 1);
    if (!buf) { fclose(f); return NULL; }
    size_t n = fread(buf, 1, (size_t)sz, f);
    fclose(f);
    if (n != (size_t)sz) { free(buf); return NULL; }
    buf[sz] = '\0';
    TrazoJsonValue *v = trazo_json_parse(buf);
    free(buf);
    return v;
}

void trazo_json_free(TrazoJsonValue *v) {
    if (!v) return;
    if (v->type == TRAZO_JSON_STRING) free(v->as.string);
    else if (v->type == TRAZO_JSON_ARRAY) {
        for (size_t i = 0; i < v->as.array.count; ++i)
            trazo_json_free(v->as.array.items[i]);
        free(v->as.array.items);
    } else if (v->type == TRAZO_JSON_OBJECT) {
        for (size_t i = 0; i < v->as.object.count; ++i) {
            free(v->as.object.keys[i]);
            trazo_json_free(v->as.object.values[i]);
        }
        free(v->as.object.keys);
        free(v->as.object.values);
    }
    free(v);
}

const TrazoJsonValue *trazo_json_object_get(const TrazoJsonValue *object,
                                           const char *key) {
    if (!object || !key || object->type != TRAZO_JSON_OBJECT) return NULL;
    for (size_t i = 0; i < object->as.object.count; ++i)
        if (!strcmp(object->as.object.keys[i], key))
            return object->as.object.values[i];
    return NULL;
}

const TrazoJsonValue *trazo_json_array_get(const TrazoJsonValue *array,
                                          size_t index) {
    if (!array || array->type != TRAZO_JSON_ARRAY || index >= array->as.array.count)
        return NULL;
    return array->as.array.items[index];
}

size_t trazo_json_array_size(const TrazoJsonValue *array) {
    return (array && array->type == TRAZO_JSON_ARRAY) ? array->as.array.count : 0;
}

size_t trazo_json_object_size(const TrazoJsonValue *object) {
    return (object && object->type == TRAZO_JSON_OBJECT) ? object->as.object.count : 0;
}

const char *trazo_json_object_key(const TrazoJsonValue *object, size_t index) {
    if (!object || object->type != TRAZO_JSON_OBJECT ||
        index >= object->as.object.count) return NULL;
    return object->as.object.keys[index];
}

const char *trazo_json_string(const TrazoJsonValue *value) {
    return (value && value->type == TRAZO_JSON_STRING) ? value->as.string : NULL;
}

int trazo_json_number(const TrazoJsonValue *value, double *out) {
    if (!value || value->type != TRAZO_JSON_NUMBER || !out) return 0;
    *out = value->as.number;
    return 1;
}

int trazo_json_bool(const TrazoJsonValue *value, int *out) {
    if (!value || value->type != TRAZO_JSON_BOOL || !out) return 0;
    *out = value->as.boolean;
    return 1;
}
