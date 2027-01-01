/**
 * @file screens.h
 * @brief Pantallas de Trazo.
 */
#ifndef SCREENS_H
#define SCREENS_H

#include "app.h"

void scr_studio(App *a);
void scr_pro(App *a);
void scr_gallery(App *a);
void scr_diversity(App *a);
void scr_photo(App *a);
/** Medición de foto automática dentro del ejecutable real (mismo photo_measure_all del botón).
 *  Carga img_path y los 15 puntos de joints_txt_path (formato: jw jh + 15 pares px py). */
int scr_photo_auto_medir(App *a, const char *img_path, const char *joints_txt_path);
void scr_library(App *a);
void scr_search(App *a);
void scr_variants(App *a);
void scr_poses(App *a);
void scr_ai(App *a);
void scr_3d(App *a);
void scr_char3d(App *a);
void scr_avatar2d(App *a);
void scr_atelier(App *a);
void scr_review(App *a);
void scr_catalog(App *a);
void scr_method(App *a);
void scr_lesson(App *a);
void scr_about(App *a);
void scr_home(App *a);
void scr_modules(App *a);
void scr_modules_set_tab(int tab);
int scr_modules_get_tab(void);
void scr_modules_refresh_status(void);
void scr_modules_tamano_set_page(int page);
int scr_modules_tamano_guardar_aplicar(void);
void scr_modules_tamano_reset_base(void);
void scr_modules_tamano_set_independent_scales(float breast, float glute);
int scr_modules_tamano_hay_cambios_locales(void);
void scr_modules_tamano_s0b(void);
int scr_modules_tamano_save(void);
void scr_sheet(App *a);

/** @brief Cabecera común: título grande y subtítulo. */
void scr_header(App *a, const char *title, const char *sub);

/** @brief Rectángulo de contenido bajo la cabecera. */
UiRect scr_body_rect(App *a);

#endif /* SCREENS_H */
