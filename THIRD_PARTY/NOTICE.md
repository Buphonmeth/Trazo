# Terceros

## Noto Sans

- Archivo: `app/src/main/assets/font.bin` (atlas generado desde Noto Sans
  Regular y SemiBold).
- Licencia: SIL Open Font License 1.1.
- Texto completo: `OFL-NotoSans.txt` en esta carpeta.
- Uso: todos los textos de la interfaz y de la ficha PNG.

## Infraestructura reutilizada

El rasterizador software (`gfx_soft.c`), el cargador de atlas (`font.c`), el kit
de UI (`ui.c`) y el patrón de plataforma provienen del trabajo previo del mismo
autor en `voz-clara` y `hanzi-trazo`, dentro de este workspace, y se distribuyen
bajo la misma licencia MIT de este proyecto.

## Contenido original

Personajes, paletas, textos del método, láminas y el motor de figura son
originales de Trazo. No se incluyen imágenes, páginas ni trazos de terceros.

`app/src/main/assets/referencia_demo.bmp` es una **silueta de estudio
original**, generada por `tools/gen_reference_demo.py` con Pillow (formas,
degradado, grano y viñeta). No es una fotografía de una persona real ni usa
material de terceros; sirve como ejemplo del módulo de referencias.

Las **prendas base** (1800–actual) son dibujos geométricos originales, opacos
y de cobertura completa. La documentación histórica se apoya en fuentes
citadas en `docs/REFERENCIAS.md`; no se incluyen fotografías ni patrones de
terceros.
