/**
 * @file platform.h
 * @brief Servicios del sistema que el núcleo no debe conocer.
 *
 * Implementaciones:
 *  - `platform_win32.c`   → Windows (archivos en %APPDATA%\Trazo, assets junto al exe).
 *  - `platform_host.c`    → host de pruebas (rutas del repositorio).
 *
 * Contrato:
 *  - `plat_asset`/`plat_save_read` devuelven memoria propia del llamador
 *    (`free`), con un `'\0'` extra en `data[*size]`; `*size` no lo incluye.
 *  - `plat_save_write` y `plat_export_file` son atómicos (tmp + rename).
 */
#ifndef PLATFORM_H
#define PLATFORM_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/** @brief Log de depuración (stderr / OutputDebugString). */
void plat_log(const char *fmt, ...);

/** @brief Reloj monótono en segundos. */
double plat_now(void);

/** @brief Lee un asset empaquetado ("font.bin"). Buffer malloc'd, terminado en `'\0'`. */
bool plat_asset(const char *name, void **out, size_t *size);

/** @brief Lee un archivo privado. Buffer malloc'd y terminado en `'\0'` en `data[*size]`. */
bool plat_save_read(const char *name, void **out, size_t *size);

/** @brief Escribe de forma atómica en el almacenamiento privado. */
bool plat_save_write(const char *name, const void *data, size_t size);

/**
 * @brief Escribe un archivo visible para el usuario (ficha exportada).
 *
 * En Windows se escribe junto al ejecutable; en el host, en `build/export/`.
 */
bool plat_export_file(const char *name, const void *data, size_t size);

/** @brief Ruta donde se escribió el último archivo exportado. */
const char *plat_export_path(void);

/* --- Imágenes ------------------------------------------------------------ */

/**
 * @brief Decodifica una foto del disco (JPEG, PNG o BMP) a RGBA.
 *
 * Devuelve un búfer `malloc` de `w*h*4` bytes en orden R,G,B,A.
 */
bool plat_load_image(const char *path, int *w, int *h, uint8_t **rgba);

/** @brief Decodifica una imagen empaquetada en `assets/`. */
bool plat_asset_image(const char *name, int *w, int *h, uint8_t **rgba);

/**
 * @brief Diálogo de apertura de imagen.
 * @return true y la ruta en `out_path` si el usuario eligió un archivo.
 */
bool plat_pick_image(char *out_path, size_t cap);

/** @brief Diálogo nativo para elegir un archivo JSON de medidas tomadas. */
bool plat_pick_measure_file(char *out_path, size_t cap);

/** @brief Carpeta inicial del diálogo de imágenes (vacío = última usada). */
void plat_set_pick_dir(const char *dir);

/**
 * @brief Lista imágenes JPG/PNG/BMP de una carpeta.
 * @param out Rutas completas, cada una de 512 bytes.
 * @return Número de imágenes encontradas (hasta `max`).
 */
int plat_list_images(const char *dir, char out[][512], int max);

/** @brief Lanza `tools/refs_privadas.py similar` desde la app (async). */
bool plat_run_refs_script(void);
/** @brief true si hay una búsqueda de referencias en curso. */
bool plat_refs_busy(void);
/** @brief Última línea del registro de búsqueda; also sets busy. */
bool plat_refs_status(char *out, size_t cap, bool *busy);
/** @brief Abre el registro de búsqueda. */
bool plat_open_refs_log(void);
/** @brief Abre la carpeta de imágenes descargadas. */
bool plat_open_refs_folder(void);

bool plat_run_tool(const char *args);

/** Mide una imagen con el worker ONNX nativo (BiRefNet) y abre la carpeta de resultados. */
bool plat_measure_native(void);

/** Admite una imagen local: copia+hash, IA local ONNX, paneles, medidas y registro; sin Internet. */
bool plat_measure_reference_local(void);

/** Lanza en segundo plano la base de referencias local (TODAS las imágenes; IA local, sin Internet). */
bool plat_prepare_reference_db(void);

/** Compara siluetas referencia vs render para frontal, perfil y espalda (nativo). */
bool plat_compare_views(void);

/** Render Blender bajo demanda con músculo, seno y cadera editables. */
bool plat_run_morph(float muscle, float bust, float hip);

/** @brief Arranca un script Python sin esperar a que termine. */
bool plat_start_tool(const char *args);

/** @brief Abre una carpeta en el explorador del sistema. */
bool plat_open_folder(const char *path);

/** @brief Abre un archivo con la aplicación predeterminada. */
bool plat_open_file(const char *path);

/** Abre un documento relativo a la raíz del proyecto (exe_dir\..\relpath). */
bool plat_open_project_doc(const char *relative_path);

/** @brief Insets de las barras del sistema en píxeles (0 si no aplica). */
void plat_insets(int *top, int *bottom, int *left, int *right);

/** @brief Densidad de pantalla en dp→px fijada por la plataforma. */
extern float plat_density;

/** @brief Directorio del ejecutable (sin barra final). */
const char *plat_exe_dir(void);

#endif /* PLATFORM_H */
