/**
 * @file ui.h
 * @brief Kit de interfaz inmediata: formas, texto, botones y gráficas.
 *
 * Todo se mide en **dp**; `Ui::dens` convierte a píxeles en el momento de
 * emitir triángulos. El estado de interacción (hover, pulsado, arrastre) vive
 * en `Ui` y se reinicia en `ui_frame`.
 *
 * Los identificadores de widget son enteros estables por pantalla; usa
 * @ref UI_ID para generarlos a partir de la línea de llamada.
 */
#ifndef UI_H
#define UI_H

#include <stdbool.h>
#include <stdint.h>

#include "font.h"
#include "gfx.h"
#include "palette.h"

#define UI_ID (__LINE__ * 4)

/** @brief Rectángulo en dp. */
typedef struct {
    float x, y, w, h;
} UiRect;

/** @brief Contexto de UI compartido por todas las pantallas. */
typedef struct {
    const Font *font;
    float dens;      /**< Píxeles por dp. */
    float w, h;      /**< Tamaño lógico en dp. */
    float mx, my;    /**< Puntero en dp. */
    bool down;       /**< Puntero pulsado este fotograma. */
    bool just_down;  /**< Flanco de bajada. */
    bool just_up;    /**< Flanco de subida. */
    float wheel;     /**< Delta de rueda en dp. */
    int active;      /**< Widget pulsado. */
    int hot;         /**< Widget bajo el puntero. */
    int focus;       /**< Campo de texto con foco. */
    int edit_char;   /**< Último carácter tecleado (compatibilidad). */
    int edit_key;    /**< Última tecla de edición (8/13/27). */
    int edit_buf[32]; /**< Cola de caracteres del fotograma. */
    int edit_len;
    int edit_cursor;  /**< Posición del cursor en el campo con foco. */
    int edit_off;     /**< Desplazamiento horizontal visible. */
    double time;     /**< Segundos desde el arranque (animaciones). */
    int key;         /**< Última tecla (0 si ninguna). */
} Ui;

/* --- Rectángulos --------------------------------------------------------- */
UiRect ui_rect(float x, float y, float w, float h);
UiRect ui_inset(UiRect r, float dx, float dy);
UiRect ui_pad(UiRect r, float l, float t, float rr, float b);
bool ui_hit(Ui *u, UiRect r);

/* --- Formas -------------------------------------------------------------- */
void ui_rect_fill(Ui *u, UiRect r, uint32_t rgba);
void ui_rrect(Ui *u, UiRect r, float radius, uint32_t rgba);
void ui_rrect_top(Ui *u, UiRect r, float radius, uint32_t rgba);
void ui_rrect_outline(Ui *u, UiRect r, float radius, float thick,
                      uint32_t rgba);
void ui_grad_v(Ui *u, UiRect r, uint32_t top, uint32_t bottom);
void ui_circle(Ui *u, float cx, float cy, float radius, uint32_t rgba);
/** @brief Elipse rellena (se usa para anatomía: cabeza, pulmones, vientre). */
void ui_ellipse(Ui *u, float cx, float cy, float rx, float ry, uint32_t rgba);
/** @brief Polígono relleno por abanico desde el centroide (siluetas). */
void ui_poly(Ui *u, const float *xy, int n, uint32_t rgba);
/** @brief Cuadrilátero relleno (miembros con grosor variable). */
void ui_quad(Ui *u, float x0, float y0, float x1, float y1, float x2, float y2,
             float x3, float y3, uint32_t rgba);
/** @brief Polilínea suave con extremos redondeados (contornos anatómicos). */
void ui_polyline(Ui *u, const float *xy, int n, float thick, uint32_t rgba);
void ui_ring(Ui *u, float cx, float cy, float radius, float thick, float a0,
             float a1, uint32_t rgba);
void ui_line(Ui *u, float x0, float y0, float x1, float y1, float thick,
             uint32_t rgba);

/* --- Texto --------------------------------------------------------------- */
void ui_text(Ui *u, float x, float y, float size, int face, uint32_t rgba,
             const char *fmt, ...);
void ui_text_at(Ui *u, float x, float baseline, float size, int face,
                uint32_t rgba, const char *text);
void ui_text_w(Ui *u, float x, float y, float w, float size, int face,
               uint32_t rgba, int align, const char *text);
float ui_text_wrap(Ui *u, UiRect box, float size, int face, uint32_t rgba,
                   float line_gap, const char *text);
float ui_measure(Ui *u, float size, int face, const char *text);
/** @brief Campo de texto de una línea; devuelve true si cambió. */
bool ui_text_field(Ui *u, UiRect r, char *buf, int cap, int id);
/** @brief Párrafo con ajuste; devuelve la altura ocupada en dp. */
float ui_para(Ui *u, UiRect box, float size, int face, uint32_t rgba,
              const char *text);
/** @brief Número grande con unidad pequeña opcional. */
void ui_metric(Ui *u, float x, float baseline, float size, uint32_t color,
               const char *value, const char *unit);
/** @brief Dibuja una imagen (retrato) en dp. */
void ui_image(Ui *u, const GfxImage *img, float x, float y, float w, float h);

/**
 * @brief Fuerza el volcado de la geometría pendiente.
 *
 * Imprescindible antes de cambiar el scissor: los triángulos se rasterizan al
 * volcarse y, si quedan en el búfer, se recortarían con el rectángulo nuevo.
 */
void ui_flush(void);

/* --- Widgets ------------------------------------------------------------- */
typedef enum {
    BTN_PRIMARY = 0, /**< Relleno de acento. */
    BTN_SOFT,        /**< Superficie elevada. */
    BTN_GHOST,       /**< Solo texto. */
    BTN_DANGER,      /**< Relleno rojizo. */
} BtnKind;

bool ui_button(Ui *u, UiRect r, int id, const char *label, BtnKind kind);
bool ui_button_icon(Ui *u, UiRect r, int id, const char *glyph,
                    const char *label, BtnKind kind);
/** @brief Fila de opciones tipo segmento; devuelve el índice elegido o -1. */
int ui_segment(Ui *u, UiRect r, int id, const char **labels, int count,
               int selected);
/** @brief Interruptor; devuelve true si el usuario lo cambió. */
bool ui_toggle(Ui *u, UiRect r, int id, bool *on);
/** @brief Barra de progreso 0..1. */
void ui_progress(Ui *u, UiRect r, float t, uint32_t color);
/** @brief Chip redondeado con texto; `active` lo rellena. */
void ui_chip(Ui *u, float x, float y, const char *text, uint32_t color,
             bool filled);
/** @brief Anillo de progreso con contenido central ya dibujado por el llamador. */
void ui_progress_ring(Ui *u, float cx, float cy, float radius, float thick,
                      float t, uint32_t color);
/** @brief Tarjeta base (superficie + borde sutil). */
void ui_card(Ui *u, UiRect r, uint32_t fill);
/** @brief Sección con título pequeño en mayúsculas. */
void ui_section(Ui *u, float x, float y, const char *label);

/* --- Gráficas ------------------------------------------------------------ */
/** @brief Curva de puntos (y ya normalizado 0..1) con relleno opcional. */
void ui_spark(Ui *u, UiRect r, const float *v, int n, float lo, float hi,
              uint32_t color, bool fill);
/** @brief Traza de tono con zona objetivo opcional. */
void ui_pitch_trace(Ui *u, UiRect r, const float *hz, const float *conf,
                    int n, float lo_hz, float hi_hz, float target_lo,
                    float target_hi, uint32_t color);
/** @brief Vúmetro horizontal con zona verde. */
void ui_meter(Ui *u, UiRect r, float t, float zone_lo, float zone_hi,
              uint32_t color);

/* --- Utilidades ---------------------------------------------------------- */
/** @brief Formatea un float con un decimal en un búfer estático rotativo. */
const char *ui_num(float v, int decimals);
/** @brief Búfer estático rotativo con formato printf. */
const char *ui_fmt(const char *fmt, ...);
/** @brief Convierte 0xRRGGBBAA con alfa multiplicado por `a` (0..1). */
uint32_t ui_alpha(uint32_t rgba, float a);
/** @brief Mezcla dos colores (0 = a, 1 = b). */
uint32_t ui_mix(uint32_t a, uint32_t b, float t);

#endif /* UI_H */

