/**
 * @file palette.h
 * @brief Paleta de Trazo: interfaz nocturna de taller y papel cálido.
 *
 * La app usa una interfaz oscura (mesa de dibujo) y un lienzo de papel claro,
 * de modo que la figura y la tinta destacan sin competir con los paneles.
 */
#ifndef PALETTE_H
#define PALETTE_H

/* Interfaz. */
#define C_BG 0x0C0E13FFu
#define C_SURF 0x13161DFFu
#define C_SURF2 0x1B2029FFu
#define C_SURF3 0x252C37FFu
#define C_LINE 0x2C3542FFu
#define C_TEXT 0xF3F5F8FFu
#define C_MUTED 0xA6B2C2FFu
#define C_DIM 0x6D7A8CFFu
#define C_ACCENT 0xF2C14EFFu
#define C_ACCENT2 0xE8735AFFu
#define C_GOOD 0x7FD6A5FFu
#define C_WARN 0xF2B84BFFu
#define C_BAD 0xEF6B62FFu

/* Papel y lápiz. */
#define C_PAPER 0xF3EBDCFFu
#define C_PAPER2 0xE7DCC7FFu
#define C_PAPER_INK 0x2A211CFFu
#define C_PENCIL 0x5D7FA8FFu
#define C_PENCIL2 0xB4544AFFu

#endif /* PALETTE_H */
