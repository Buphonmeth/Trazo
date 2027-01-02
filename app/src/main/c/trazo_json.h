/**
 * @file trazo_json.h
 * @brief Parser JSON mínimo y autocontenido en C para los portes de Python a C.
 *
 * Soporta objetos, arreglos, cadenas (incluye escapes y \uXXXX BMP), números,
 * booleanos y null. El árbol es inmutable tras parsearlo; se libera con
 * trazo_json_free. No usa Python ni bibliotecas externas.
 */
#ifndef TRAZO_JSON_H
#define TRAZO_JSON_H

#include <stddef.h>

typedef enum {
    TRAZO_JSON_NULL = 0,
    TRAZO_JSON_BOOL,
    TRAZO_JSON_NUMBER,
    TRAZO_JSON_STRING,
    TRAZO_JSON_ARRAY,
    TRAZO_JSON_OBJECT
} TrazoJsonType;

typedef struct TrazoJsonValue TrazoJsonValue;

struct TrazoJsonValue {
    TrazoJsonType type;
    union {
        int boolean;
        double number;
        char *string;
        struct {
            TrazoJsonValue **items;
            size_t count;
            size_t cap;
        } array;
        struct {
            char **keys;
            TrazoJsonValue **values;
            size_t count;
            size_t cap;
        } object;
    } as;
};

/** Parsea un texto JSON completo. Devuelve NULL y no conserva nada si falla. */
TrazoJsonValue *trazo_json_parse(const char *text);
/** Lee un archivo y lo parsea. Devuelve NULL si falla la lectura o el JSON. */
TrazoJsonValue *trazo_json_parse_file(const char *path);
void trazo_json_free(TrazoJsonValue *value);

const TrazoJsonValue *trazo_json_object_get(const TrazoJsonValue *object,
                                           const char *key);
const TrazoJsonValue *trazo_json_array_get(const TrazoJsonValue *array,
                                          size_t index);
size_t trazo_json_array_size(const TrazoJsonValue *array);
size_t trazo_json_object_size(const TrazoJsonValue *object);
const char *trazo_json_object_key(const TrazoJsonValue *object, size_t index);
const char *trazo_json_string(const TrazoJsonValue *value);
int trazo_json_number(const TrazoJsonValue *value, double *out);
int trazo_json_bool(const TrazoJsonValue *value, int *out);

#endif /* TRAZO_JSON_H */
