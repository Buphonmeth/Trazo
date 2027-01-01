/**
 * @file screens_common.c
 * @brief Cabecera y cuerpo compartidos por las pantallas.
 *
 * La navegación vive en la barra de menús (`menu.c`); las pantallas solo
 * dibujan su contenido dentro del rectángulo común.
 */
#include "palette.h"
#include "screens.h"

void scr_header(App *a, const char *title, const char *sub) {
    Ui *u = &a->ui;
    ui_text(u, a->content.x, a->content.y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT,
            "%s", title);
    if (sub)
        ui_text(u, a->content.x, a->content.y + 32, 12.0f, FONT_REGULAR,
                C_MUTED, "%s", sub);
}

UiRect scr_body_rect(App *a) {
    return ui_rect(a->content.x, a->content.y + 66.0f, a->content.w,
                   a->content.h - 66.0f);
}
