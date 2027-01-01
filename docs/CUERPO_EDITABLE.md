# Tamaños editables: músculo, senos y cadera

En Validación anatómica hay tres deslizadores nuevos:

- **Músculo (0–1)**: controla el macro `muscle` de MPFB y escala los targets de
  pectoral, dorsal, abdomen, hombros, brazos, muslos y pantorrillas.
- **Senos (0–1)**: controla `cupsize` de MPFB y suma targets de contorno/volumen
  de busto. El rango va de pecho mínimo a busto grande.
- **Cadera (−1 a +1)**: reduce o aumenta perímetro de cadera, glúteos y ancho de
  muslos mediante targets MPFB.

Al soltar el deslizador se actualizan las medidas del informe. El botón
**Generar con estas medidas (Blender)** lanza:

`tools/blender_mpfb_morph.py -- --muscle X --bust Y --hip Z`

El script usa MPFB, piel/ojos/pelo reales, el calzón de patrón y renderiza un
BMP nuevo en `app/src/main/assets/anatomia/morph_custom.bmp` (y copia a
`dist/assets` si existe). La app muestra ese render mientras `review_custom`
esté activo. Cambiar de variante o de estilo vuelve a la imagen prefabricada.

## Límites actuales

- El render bajo demanda es **realista** y bloquea la interfaz mientras Blender
  trabaja (16 muestras, 900×1200); no hay barra de progreso ni worker en hilo.
- Requiere Blender 5.3 y MPFB instalados en la ruta local configurada.
- No es morph en tiempo real todavía.
- Los tres controles se recombinan en cada generación, pero el rango muscular
  extremo cambia sobre todo definición; el rango de busto/cadera es el más visible.



> Nota: los estilos Anime/Cómic con superposiciones 2D fueron retirados; ver `PIVOTE_CALIDAD.md`.
