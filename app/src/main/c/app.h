/**
 * @file app.h
 * @brief Estado de Trazo, navegación y contrato con las pantallas.
 */
#ifndef APP_H
#define APP_H

#include <stdbool.h>
#include <stdint.h>

#include "char.h"
#include "font.h"
#include "gfx.h"
#include "method.h"
#include "photo.h"
#include "library.h"
#include "aesthetic.h"
#include "pose_db.h"
#include "ui.h"
#include "human3d.h"
#include "avatar2d.h"

/** @brief Pantallas de la aplicación. */
typedef enum {
    SC_STUDIO = 0,
    SC_PRO,
    SC_GALLERY,
    SC_DIVERSITY,
    SC_PHOTO,
    SC_LIBRARY,
    SC_SEARCH,
    SC_VARIANTS,
    SC_POSES,
    SC_AI,
    SC_3D,
    SC_AVATAR2D,
    SC_ATELIER,
    SC_REVIEW,
    SC_CATALOG,
    SC_METHOD,
    SC_LESSON,
    SC_ABOUT,
    SC_CHAR3D,
    SC_HOME,
    SC_MODULES,
} Screen;

typedef struct App App;

App *app_new(void);
bool app_load(App *a);
void app_free(App *a);
void app_resize(App *a, int w_px, int h_px, float dens);
void app_update(App *a, float dt);
void app_render(App *a);

Ui *app_ui(App *a);
Font *app_font(App *a);

void app_go(App *a, Screen s);
bool app_back(App *a);
void app_toast(App *a, const char *msg);
void app_open_lesson(App *a, int index);
void app_randomize(App *a);
void app_save_character(App *a);
void app_undo(App *a);
void app_redo(App *a);
void app_slot_save(App *a, int slot);
bool app_slot_load(App *a, int slot);
void app_slot_clear(App *a, int slot);
void app_request_sheet(App *a);
void app_use_character(App *a, const CharSpec *c);

/* Entrada (coordenadas en píxeles de ventana). */
void app_input_down(App *a, float x_px, float y_px);
void app_input_move(App *a, float x_px, float y_px);
void app_input_up(App *a, float x_px, float y_px);
void app_input_wheel(App *a, float dy);
void app_key(App *a, int key);
void app_char(App *a, int ch);
/** @brief Copia acabado y entrenamiento del perfil global a un personaje. */
void app_apply_global(App *a, CharSpec *c);
/** @brief Aplica la estética medida del lote al personaje y a Pro. */
void app_apply_aesthetic(App *a);
/** @brief Aplica el look de una referencia Nekos al personaje. */
bool app_apply_ref_style(App *a, const char *image_path);
/** @brief Detección, revisión, entrenamiento y volcado en un paso. */
void app_pipeline(App *a);
/** @brief Genera una referencia 2D con ComfyUI y la abre en Foto. */
bool app_generate_2d(App *a);
/** @brief Motor ligero: descripción + etiquetas → avatar en milisegundos. */
bool app_generate_fast(App *a);
/** @brief Motor ONNX: avatar procedural estilizado con AnimeGANv2. */
bool app_generate_onnx(App *a);
/** @brief Exporta el avatar a un paquete MakeHuman/MPFB. */
bool app_export_3d(App *a);
/** @brief Carga una imagen generada y opcionalmente la aplica al avatar. */
bool app_use_generated(App *a, const char *path, bool apply);
/** @brief Reconstruye la malla 3D desde la foto cargada. */
bool app_build_3d(App *a);
/** @brief Exporta la malla 3D actual a ATS_mesh.obj. */
bool app_export_mesh3d(App *a);
/** @brief Cierra la app desde el menú Archivo. */
void app_quit(App *a);

/** @brief Ciclo de fotograma de la UI (lo llama el host y las pruebas). */
void ui_frame_begin(Ui *u, float mx, float my, bool down, float wheel,
                    double time);
void ui_frame_end(Ui *u);

/** @brief Renderiza una pantalla por nombre (capturas y pruebas). */
void app_render_screen(App *a, const char *name);

#define APP_HISTORY 32
#define APP_SLOTS 8

struct App {
    Font font;
    Ui ui;
    CharSpec ch;
    CharSpec slots[APP_SLOTS];
    bool slot_used[APP_SLOTS];
    int slot_cur;
    CharSpec history[APP_HISTORY];
    int hist_n, hist_pos;
    uint32_t hist_hash;
    float hist_t;
    float autosave_t;
    bool autosave_dirty;
    int figure_pref; /**< -1 = la figura del estilo; 0 neutra, 1 fem, 2 masc. */
    int div_figure;
    int div_skin;
    uint32_t div_seed;
    PhotoRef ref;
    Library lib;
    PhotoTraining training;
    Aesthetic aesthetic;
    bool aesthetic_ok;
    PoseDB poses;
    int pose_drag;
    char pose_name[48];
    char photo_desc[160]; /**< Descripción de cámara/pose para aprender. */
    bool pipe_done;
    char pipe_log[768];   /**< Resultado del proceso de un botón. */
    char ai_log[512];     /**< Estado del puente IA/3D. */
    bool ai_waiting;
    float ai_elapsed;
    bool onnx_waiting;
    float onnx_elapsed;
    bool splash_done;
    float splash_t;
    int menu_open;      /**< Menú desplegable abierto, -1 = ninguno. */
    int menu_hover;     /**< Ítem resaltado del menú abierto. */
    int menu_press;     /**< Acción pulsada, a la espera de soltar. */
    bool menu_keyboard; /**< Navegación de menú con teclado. */
    bool quit;
    bool refs_busy;        /**< Búsqueda de referencias en curso. */
    float refs_poll_t;     /**< Próxima consulta del registro. */
    char refs_status[256]; /**< Última línea del registro de búsqueda. */
    H3D_Mesh mesh3d;    /**< Malla reconstruida desde la foto. */
    bool mesh3d_ok;
    float mesh_rot;     /**< Rotación de la vista 3D en radianes. */
    bool mesh_spin;
    A2D_Avatar av2d;    /**< Avatar 2D procedural animado. */
    int av2d_mode;      /**< 0 idle, 1 caminar, 2 correr, 3 saludar, 4 hablar. */
    int atelier_canon;  /**< Canon elegido en Crítica Atelier. */
    int atelier_value;  /**< Filtro de valores de la referencia. */
    int atelier_grid;   /**< Rejilla de composición. */
    Image atelier_img;  /**< Referencia transformada a gris/notan. */
    bool atelier_ok;
    int atelier_done;   /**< Modo con el que se generó atelier_img. */
    float atelier_timer; /**< Temporizador de gesto en segundos. */
    bool atelier_timer_run;
    bool review_dressed; /**< Validación anatómica: mostrar con ropa. */
    int review_variant;  /**< 0 esbelta, 1 natural, 2 curva, 3 muy curva. */
    int review_style; /**< 0 realista, 1 anime, 2 cómic. */
    int review_hair; /**< 0 hime, 1 cortina, 2 capas, 3 ondas. */
    int review_vrm_shape; /**< 0 base 1x, 1 2x, 2 4x, 3 6x curvas. */
    int review_vrm_waist; /**< 0 normal, 1 fina, 2 muy fina, 3 extrema. */
    bool review_custom; /**< 1 = mostrar render paramétrico propio. */
    int catalog_sel; /**< Look seleccionado en el catálogo de moda. */
    bool gen_preview;
    int gen_engine; /**< 0 = motor ligero, 1 = ComfyUI. */
    int gen_pose;
    int gen_level;
    int gen_size;
    int gen_seed;
    float gen_steps;
    float gen_cfg;
    char gen_extra[256];
    char gen_negative[256];
    char gen_checkpoint[80];
    char gen_seed_text[16];
    int pro_mode;      /**< 0 = 2D Pro, 1 = busto, 2 = 3D. */
    int pro_shader;    /**< 0 suave, 1 cel, 2 rim, 3 estudio. */
    bool pro_cascade;  /**< aplica acabado y entrenamiento a todos. */
    bool pro_diff;     /**< compara estado anterior y actual. */
    bool lib_confirm;  /**< espera confirmación para descartar fotos. */
    float pro_az, pro_el, pro_int;
    float pro_yaw, pro_pitch, pro_zoom;
    bool training_ok;
    bool photo_tried;
    Screen screen;
    int tab;     /**< Pestaña del inspector. */
    int lesson;  /**< Lección abierta. */
    float scroll;
    float scroll_max;
    bool dragging;
    float drag_y, drag_scroll;
    bool mouse_down;

    double now;
    float wdp, hdp;
    int wpx, hpx;
    float dens;
    bool desktop;
    UiRect content;

    unsigned layers; /**< Capas de construcción visibles. */
    char toast[128];
    float toast_t;
    float sheet_t;      /**< Muestra la ficha exportada. */
    bool sheet_saved;
    bool export_now;
    bool transparent_sheet;
    bool turnaround;
    uint32_t rng;
};

#endif /* APP_H */
