/**
 * @file menu.h
 * @brief Barra de menús pull-down y shell de una sola ventana.
 *
 * La app usa un único espacio de trabajo: barra de menús arriba, barra de
 * opciones con las áreas de trabajo, contenido y barra de estado. Los menús
 * se dibujan como capa superpuesta y consumen el clic antes que las pantallas.
 */
#ifndef MENU_H
#define MENU_H

#include "app.h"

#define MENU_BAR_H 34.0f
#define MENU_OPT_H 38.0f
#define MENU_STATUS_H 24.0f

/** @brief Dibuja la barra superior y procesa la entrada del menú. */
void menu_begin(App *a);

/** @brief Dibuja la barra de estado y el desplegable abierto. */
void menu_end(App *a);

/** @brief Teclado del menú; devuelve true si consume la tecla. */
bool menu_key(App *a, int key);

/** @brief Cierra el desplegable. */
void menu_close(App *a);

/** @brief Altura total reservada arriba (menú + opciones). */
float menu_top_height(void);

/* Menú contextual jerárquico usado por la pantalla de Módulos. */
void menu_modules_begin(App *a);
void menu_modules_end(App *a);
bool menu_modules_key(App *a, int key);
void menu_modules_close(App *a);
void menu_modules_preview_open(App *a, int top, int hover, int sub_parent, int sub_hover);
void menu_modules_medir_foto(App *a);
void menu_modules_aplicar_medidas(App *a);

#endif /* MENU_H */
