/**
 * @file screens_catalog.c
 * @brief Catálogo de moda: looks reales con prendas MakeHuman.
 */
#include <stdio.h>

#include "palette.h"
#include "platform.h"
#include "screens.h"
#include "widgets.h"

static const char *LOOK_FILE[4] = {"look_elegante", "look_casual",
                                   "look_fino", "look_deportivo"};
static const char *LOOK_NAME[4] = {"Traje sastre elegante", "Casual urbano",
                                   "Conjunto fino", "Deportivo ligero"};
static const char *LOOK_DESC[4] = {
    "Blusa rayada de manga larga, falda lápiz verde oliva y zapatos de piel marrón. Silueta de oficina.",
    "Camiseta azul con estampado, jean recto azul claro y zapatillas de ante. Look urbano relajado.",
    "Top corto azul, short vaquero y botas negras. Conjunto de verano para uso diario.",
    "Top deportivo azul, leggings de compresión negros y zapatillas. Línea de ejercicio."
};
static const char *LOOK_PIECES[4] = {"Blusa · falda · zapatos", "Camiseta · jean · zapatillas",
                                     "Top · short · botas", "Top · leggings · zapatillas"};
static GfxImage g_img[4];
static int g_tried[4];

static void load_look(int i) {
    if (i < 0 || i > 3 || g_tried[i]) return;
    g_tried[i] = 1;
    char name[96];
    snprintf(name, sizeof(name), "anatomia/%s.bmp", LOOK_FILE[i]);
    if (!plat_asset_image(name, &g_img[i].w, &g_img[i].h, &g_img[i].rgba)) {
        g_img[i].w = g_img[i].h = 0;
        g_img[i].rgba = NULL;
    }
}

void scr_catalog(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    if (a->catalog_sel < 0 || a->catalog_sel > 3) a->catalog_sel = 0;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Catálogo de moda");
    ui_text_w(u, x, y + 34, w - 190, 11.0f, FONT_REGULAR, C_MUTED, 0,
              "Looks de estudio sobre modelo adulto real, con prendas, telas y "
              "zapatos de MakeHuman. Selecciona un look para ver el detalle.");
    if (ui_button(u, ui_rect(x + w - 104, y + 4, 104, 30), UI_ID + 1200,
                  "Volver", BTN_SOFT))
        app_back(a);

    float top = y + 76;
    float gap = 14.0f;
    int cols = w >= 940.0f ? 4 : 2;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float img_h = cw * 1.333f;
    int rows = (4 + cols - 1) / cols;
    for (int i = 0; i < 4; i++) {
        int cx = i % cols, cy = i / cols;
        float card_x = x + (float)cx * (cw + gap);
        float card_y = top + (float)cy * (img_h + 86.0f);
        UiRect card = ui_rect(card_x, card_y, cw, img_h + 78.0f);
        ui_rrect(u, card, 12.0f, C_SURF);
        ui_rrect_outline(u, card, 12.0f, i == a->catalog_sel ? 2.0f : 1.0f,
                         i == a->catalog_sel ? C_ACCENT : C_LINE);
        load_look(i);
        UiRect art = ui_rect(card.x + 7, card.y + 7, card.w - 14, img_h - 8);
        if (g_img[i].rgba)
            ui_image(u, &g_img[i], art.x, art.y, art.w, art.h);
        else
            ui_rect_fill(u, art, C_SURF2);
        ui_text_w(u, card.x + 10, card.y + img_h + 3, card.w - 20, 11.0f,
                  FONT_SEMIBOLD, C_TEXT, 0, LOOK_NAME[i]);
        ui_text_w(u, card.x + 10, card.y + img_h + 22, card.w - 20, 8.8f,
                  FONT_REGULAR, C_DIM, 0, LOOK_PIECES[i]);
        if (ui_button(u, ui_rect(card.x + 8, card.y + img_h + 43, card.w - 16, 28),
                      UI_ID + 1210 + i, i == a->catalog_sel ? "Look seleccionado"
                                                           : "Ver este look",
                      i == a->catalog_sel ? BTN_PRIMARY : BTN_SOFT))
            a->catalog_sel = i;
    }

    float detail_y = top + (float)rows * (img_h + 86.0f) + 4.0f;
    if (detail_y + 150.0f > y + h) detail_y = y + h - 146.0f;
    UiRect det = ui_rect(x, detail_y, w, 140.0f);
    ui_rrect(u, det, 12.0f, C_SURF);
    int sel = a->catalog_sel;
    ui_text_w(u, det.x + 18, det.y + 14, det.w - 36, 17.0f, FONT_SEMIBOLD,
              C_ACCENT, 0, LOOK_NAME[sel]);
    ui_text_w(u, det.x + 18, det.y + 44, det.w - 36, 10.5f, FONT_REGULAR,
              C_MUTED, 0, LOOK_DESC[sel]);
    ui_text(u, det.x + 18, det.y + 100, 9.5f, FONT_REGULAR, C_DIM,
            "Tallas de muestra: S · M · L · XL     |     Precios y stock: pendientes de conectar con la tienda.");
    /* El catálogo es una referencia visual: no viste la malla 3D ni guarda
     * prendas. Antes había aquí un botón que sólo mostraba un toast diciendo
     * que guardaba el look; se sustituye por una nota honesta. */
    ui_text_w(u, det.x + det.w - 252, det.y + 96, 234, 9.5f, FONT_REGULAR,
              C_DIM, 1, "Sólo referencia visual · no modifica tu personaje");
}
