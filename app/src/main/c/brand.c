/**
 * @file brand.c
 * @brief Dibujo del monograma ATS y del lockup de marca.
 */
#include "brand.h"

#include "palette.h"

void brand_logo(Ui *u, float x, float y, float size, uint32_t bg,
                uint32_t fg) {
    ui_rrect(u, ui_rect(x, y, size, size), size * 0.24f, bg);
    ui_rrect_outline(u, ui_rect(x, y, size, size), size * 0.24f,
                     size * 0.025f, ui_alpha(fg, 0.28f));
    float fs = size * 0.38f;
    ui_text_w(u, x, y + (size - fs) * 0.52f, size, fs, FONT_SEMIBOLD, fg, 1,
              BRAND_SHORT);
    ui_rect_fill(u, ui_rect(x + size * 0.24f, y + size * 0.80f,
                            size * 0.52f, size * 0.055f),
                 ui_alpha(fg, 0.65f));
}

void brand_lockup(Ui *u, float x, float y, float size, float text_size,
                  uint32_t text, uint32_t dim) {
    brand_logo(u, x, y, size, C_ACCENT, 0x15120AFFu);
    float tx = x + size + size * 0.34f;
    ui_text(u, tx, y + size * 0.02f, text_size, FONT_SEMIBOLD, text,
            BRAND_NAME);
    ui_text(u, tx, y + size * 0.02f + text_size * 1.15f, text_size * 0.44f,
            FONT_REGULAR, dim, "Taller de personajes · 2D y 3D");
}
