/**
 * @file screens_method.c
 * @brief Método: lista de lecciones, lámina y notas de referencia.
 */
#include <stdio.h>

#include "palette.h"
#include "figure.h"
#include "screens.h"
#include "brand.h"
#include "widgets.h"

void scr_method(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    ui_text(u, x, y + 2, 26.0f, FONT_SEMIBOLD, C_TEXT, "Método");
    ui_text(u, x, y + 32, 12.0f, FONT_REGULAR, C_MUTED,
            "Diez lecciones de dibujo y tres notas para estudiar referencias "
            "sin copiarlas.");
    ui_text(u, x + w - 180, y + 8, 10.5f, FONT_REGULAR, C_DIM,
            "%d lecciones · 3 min cada una", method_count());

    float top = y + 66;
    int cols = w >= 820 ? 2 : 1;
    float gap = 12.0f;
    float cw = (w - gap * (float)(cols - 1)) / (float)cols;
    float chh = 116.0f;
    int rows = (method_count() + cols - 1) / cols;
    float content_h = (float)rows * (chh + gap);
    ui_flush();
    gfx_scissor(x * u->dens, top * u->dens, w * u->dens,
                (h - 66.0f) * u->dens);
    for (int i = 0; i < method_count(); i++) {
        int cx = i % cols, cy = i / cols;
        UiRect card = ui_rect(x + (float)cx * (cw + gap),
                              top + (float)cy * (chh + gap) - a->scroll, cw,
                              chh);
        if (card.y + card.h < top || card.y > y + h) continue;
        const Lesson *l = method_at(i);
        bool over = ui_hit(u, card);
        ui_rrect(u, card, 13.0f, over ? C_SURF2 : C_SURF);
        ui_rrect_outline(u, card, 13.0f, 1.0f,
                         over ? ui_alpha(C_ACCENT, 0.4f) : C_LINE);
        ui_text(u, card.x + 16, card.y + 16, 10.5f, FONT_SEMIBOLD,
                ui_alpha(C_ACCENT, 0.9f), "%s", l->kicker);
        ui_text(u, card.x + 16, card.y + 35, 17.0f, FONT_SEMIBOLD, C_TEXT,
                "%s", l->title);
        ui_text_w(u, card.x + 16, card.y + 60, card.w - 32, 11.0f,
                  FONT_REGULAR, C_MUTED, 0, l->summary);
        ui_text(u, card.x + card.w - 24, card.y + card.h - 28, 13.0f,
                FONT_SEMIBOLD, ui_alpha(C_ACCENT, 0.8f), ">");
        if (over && u->just_down) u->active = 7000 + i;
        if (u->active == 7000 + i && u->just_up) {
            if (over) {
                app_open_lesson(a, i);
                u->active = 0;
                break;
            }
            u->active = 0;
        }
    }
    ui_flush();
    gfx_scissor_off();
    a->scroll_max = content_h - (h - 66.0f);
    if (a->scroll_max < 0) a->scroll_max = 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
}

static void lesson_text(App *a, UiRect box, const Lesson *l) {
    Ui *u = &a->ui;
    float x = box.x + 18, w = box.w - 36;
    float y = box.y + 16 - a->scroll;
    float start = y;
    ui_text(u, x, y, 10.5f, FONT_SEMIBOLD, ui_alpha(C_ACCENT, 0.9f), "%s",
            l->kicker);
    y += 22;
    y += ui_text_wrap(u, ui_rect(x, y, w, 200), 12.5f, FONT_REGULAR,
                      ui_alpha(C_TEXT, 0.9f), 3.0f, l->summary);
    y += 14;
    y += ui_text_wrap(u, ui_rect(x, y, w, 200), 12.0f, FONT_REGULAR, C_MUTED,
                      3.0f, l->why);
    y += 16;
    wg_section(u, x, y, w, "PASOS");
    y += 20;
    for (int i = 0; i < 4; i++) {
        if (!l->steps[i]) continue;
        ui_circle(u, x + 9, y + 8, 9.0f, ui_alpha(C_ACCENT, 0.16f));
        ui_text_w(u, x + 1, y + 2, 16.0f, 10.5f, FONT_SEMIBOLD, C_ACCENT, 1,
                  ui_fmt("%d", i + 1));
        float hh = ui_text_wrap(u, ui_rect(x + 26, y, w - 26, 200), 12.0f,
                                FONT_REGULAR, C_TEXT, 3.0f, l->steps[i]);
        y += (hh > 30 ? hh : 30) + 8;
    }
    y += 6;
    wg_section(u, x, y, w, "ERROR COMÚN");
    y += 20;
    y += ui_text_wrap(u, ui_rect(x, y, w, 200), 11.5f, FONT_REGULAR,
                      ui_alpha(C_WARN, 0.95f), 3.0f, l->error);
    y += 14;
    wg_section(u, x, y, w, "EJERCICIO");
    y += 20;
    y += ui_text_wrap(u, ui_rect(x, y, w, 200), 11.5f, FONT_REGULAR,
                      ui_alpha(C_GOOD, 0.95f), 3.0f, l->exercise);
    y += 10;
    float content = y - start + 10;
    float view = box.h - 24;
    a->scroll_max = content > view ? content - view : 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
}

void scr_lesson(App *a) {
    Ui *u = &a->ui;
    const Lesson *l = method_at(a->lesson);
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;

    UiRect back = ui_rect(x, y + 4, 96, 30);
    if (wg_chip(u, back, UI_ID, "< Método", false)) {
        app_go(a, SC_METHOD);
        return;
    }
    ui_text(u, x + 108, y + 8, 13.0f, FONT_SEMIBOLD, C_DIM, "%s", l->kicker);
    ui_text(u, x + 108, y + 26, 22.0f, FONT_SEMIBOLD, C_TEXT, "%s", l->title);

    UiRect act = ui_rect(x + w - 186, y + 6, 186, 36);
    if (ui_button(u, act, UI_ID, "Probar este estilo", BTN_PRIMARY)) {
        char_apply_style(&a->ch, l->style);
        char_validate(&a->ch);
        app_go(a, SC_STUDIO);
        app_toast(a, "Estilo de la lección cargado");
        return;
    }

    float top = y + 66, bh = h - 66 - 46;
    bool wide = a->desktop && w > 860.0f;
    UiRect dia, txt;
    if (wide) {
        float dw = w * 0.54f;
        dia = ui_rect(x, top, dw, bh);
        txt = ui_rect(x + dw + 14, top, w - dw - 14, bh);
    } else {
        dia = ui_rect(x, top, w, bh * 0.46f);
        txt = ui_rect(x, top + bh * 0.46f + 12, w, bh * 0.54f - 12);
    }
    ui_rrect(u, dia, 12.0f, C_SURF);
    UiRect art = ui_rect(dia.x + 8, dia.y + 8, dia.w - 16, dia.h - 16);
    if (l->diagram >= 0) {
        CharSpec dc = char_style_spec(l->style, "Estudio");
        figure_diagram(u, art, l->diagram, &dc, (float)a->now);
    }
    ui_rrect(u, txt, 12.0f, C_SURF);
    ui_flush();
    gfx_scissor((txt.x + 1) * u->dens, (txt.y + 1) * u->dens,
                (txt.w - 2) * u->dens, (txt.h - 2) * u->dens);
    lesson_text(a, txt, l);
    ui_flush();
    gfx_scissor_off();

    /* Navegación entre lecciones. */
    float by = y + h - 40;
    if (wg_chip(u, ui_rect(x, by, 84, 30), UI_ID, "< Anterior", false)) {
        a->lesson = (a->lesson + method_count() - 1) % method_count();
        a->scroll = 0;
    }
    if (wg_chip(u, ui_rect(x + 92, by, 84, 30), UI_ID, "Siguiente >", false)) {
        a->lesson = (a->lesson + 1) % method_count();
        a->scroll = 0;
    }
    char num[48];
    snprintf(num, sizeof(num), "%d / %d", a->lesson + 1, method_count());
    ui_text(u, x + 190, by + 8, 11.0f, FONT_REGULAR, C_DIM, "%s", num);
}

void scr_about(App *a) {
    Ui *u = &a->ui;
    float x = a->content.x, y = a->content.y, w = a->content.w,
          h = a->content.h;
    brand_logo(u, x, y + 2, 44.0f, C_ACCENT, 0x15120AFFu);
    ui_text(u, x + 56, y + 4, 24.0f, FONT_SEMIBOLD, C_TEXT,
            "Acerca de Avatar Training Suite");
    ui_text(u, x + 56, y + 34, 12.0f, FONT_REGULAR, C_MUTED,
            "Un taller de personajes escrito en C, sin dependencias externas.");

    float top = y + 66;
    float colw = w > 760 ? w * 0.60f : w;
    ui_flush();
    gfx_scissor(x * u->dens, top * u->dens, w * u->dens,
                (h - 66.0f) * u->dens);
    float cx = x, cy = top - a->scroll + 4;
    wg_section(u, cx, cy, colw, "QUÉ ES");
    cy += 22;
    cy += ui_text_wrap(
        u, ui_rect(cx, cy, colw, 300), 12.5f, FONT_REGULAR, C_TEXT, 4.0f,
        "Avatar Training Suite es una aplicación de creación de personajes para cómic, manga y "
        "novela gráfica. El personaje no es una imagen: es un conjunto de "
        "decisiones —proporción, gesto, rostro, pelo, ropa, tinta y valor— que "
        "el motor reconstruye en cada fotograma. Puedes activar las capas de "
        "construcción para ver el maniquí, el eje de la cabeza y la regla de "
        "cabezas sobre el dibujo terminado.");
    cy += 18;
    wg_section(u, cx, cy, colw, "REFERENCIAS Y ÉTICA");
    cy += 22;
    cy += ui_text_wrap(
        u, ui_rect(cx, cy, colw, 300), 12.5f, FONT_REGULAR, C_TEXT, 4.0f,
        "La app se inspira en metodologías de dibujo —Loomis, gesto, "
        "construcción por masas, peso de línea, trama— y en la tradición de la "
        "novela gráfica y del manga adulto. No copia el trazo de ningún autor: "
        "cada figura se genera con geometría propia. Las referencias se "
        "estudian por sus decisiones (encuadre, luz, anatomía, silencio), no "
        "se calcan.");
    cy += 18;
    cy += ui_text_wrap(
        u, ui_rect(cx, cy, colw, 200), 12.0f, FONT_REGULAR, C_MUTED, 4.0f,
        "El manga adulto aporta claroscuro, anatomía madura y densidad; este "
        "taller usa esas herramientas con personajes adultos y sin contenido "
        "sexual explícito. La referencia es técnica, no temática.");
    cy += 18;
    wg_section(u, cx, cy, colw, "TÉCNICA");
    cy += 22;
    cy += ui_text_wrap(
        u, ui_rect(cx, cy, colw, 200), 12.0f, FONT_REGULAR, C_TEXT, 4.0f,
        "C11 puro, sin frameworks. Rasterizador software con triángulos y un "
        "atlas de fuente binario; el mismo código dibuja la pantalla y la ficha "
        "PNG. La ficha se escribe con un codificador PNG propio (deflate en "
        "bloques almacenados) y se guarda junto al ejecutable. El personaje se "
        "guarda en %APPDATA%\\Trazo\\personaje.txt.");
    cy += 18;
    wg_section(u, cx, cy, colw, "ATAJOS");
    cy += 22;
    cy += ui_text_wrap(
        u, ui_rect(cx, cy, colw, 200), 12.0f, FONT_REGULAR, C_MUTED, 3.0f,
        "1–5 cambian de pestaña · R aleatorio · S guardar · E exportar ficha · "
        "Esc volver. Rueda del ratón para desplazar paneles.");
    cy += 18;
    wg_section(u, cx, cy, colw, "CRÉDITOS");
    cy += 22;
    cy += ui_text_wrap(
        u, ui_rect(cx, cy, colw, 200), 11.5f, FONT_REGULAR, C_DIM, 3.0f,
        "Fuente Noto Sans (SIL Open Font License 1.1). Motor de dibujo, "
        "paletas y textos originales de este taller. Hecho con el mismo "
        "enfoque que Voz Clara y Hanzi Trazo: C, sin red, sin cuentas.");
    cy += 24;

    if (w > 760) {
        /* Tarjeta lateral con la ficha técnica. */
        UiRect card = ui_rect(x + colw + 20, top, w - colw - 20, 360);
        ui_rrect(u, card, 14.0f, C_SURF);
        ui_rrect_outline(u, card, 14.0f, 1.0f, C_LINE);
        float tx = card.x + 18, ty = card.y + 18;
        ui_text(u, tx, ty, 11.0f, FONT_SEMIBOLD, C_DIM, "FICHA TÉCNICA");
        ty += 26;
        static const char *rows[8][2] = {
            {"Lenguaje", "C11"},       {"Gráficos", "rasterizador propio"},
            {"Plataforma", "Windows"}, {"Dependencias", "ninguna"},
            {"PNG", "codificador propio"},
            {"Guardado", "%APPDATA%\\Trazo"},
            {"Pantalla", "adaptativa"},
            {"Versión", "1.0"},
        };
        for (int i = 0; i < 8; i++) {
            ui_text(u, tx, ty, 10.5f, FONT_REGULAR, C_DIM, "%s", rows[i][0]);
            ui_text(u, tx + 120, ty, 11.0f, FONT_SEMIBOLD, C_TEXT, "%s",
                    rows[i][1]);
            ty += 30;
        }
        UiRect mini = ui_rect(card.x + 18, card.y + 300, card.w - 36, 44);
        ui_rrect(u, mini, 10.0f, ui_alpha(C_ACCENT, 0.10f));
        ui_text_w(u, mini.x + 12, mini.y + 14, mini.w - 24, 11.0f,
                  FONT_SEMIBOLD, C_ACCENT, 0,
                  "El dibujo es tuyo: expórtalo y sigue trabajando.");
    }
    ui_flush();
    gfx_scissor_off();
    float content = cy - (top - a->scroll);
    a->scroll_max = content - (h - 66.0f);
    if (a->scroll_max < 0) a->scroll_max = 0;
    if (a->scroll > a->scroll_max) a->scroll = a->scroll_max;
}
