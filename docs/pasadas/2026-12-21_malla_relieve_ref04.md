# Pasada — 2026-12-21 — Malla de relieve construida desde la referencia 04

## Estado

`EN_CURSO_GEOMETRIA` — primera malla construida desde la propia referencia (no
morphs MPFB); sin declarar aprobada ni completa.

## Pedido literal

> «usa las referencias para todo y si debes construir la forma qeu muestran o nunca vas a lograrlo, por lo tanto no estas midiendo lo suficiente»

## Método

En lugar de deformar una esfera MPFB con pocos morphs, se reconstruye una
superficie desde la referencia maestra 04:

- máscara de persona BiRefNet para la silueta exacta;
- mapa de profundidad **Depth Anything V2 Small** para el relieve frontal
  (profundidad relativa monocular);
- malla regular de rejilla con vértices sólo dentro de la máscara, UV real que
  mapea cada vértice a los píxeles originales de la imagen;
- textura original sin retoques de color, sin zonas, sin filtros; el fondo queda
  fuera de la malla, no se pinta;
- render frontal y girado para comprobar que la textura está en UV y sigue la
  superficie; no es una capa de pantalla.

## Cobertura de referencias

- **04 sin ropa:** maestra de forma y textura.
- **Otras 7 poses sin ropa:** referencia de coherencia morfológica; no se usan
  todavía para corregir la profundidad monocular.
- **Tres vistas:** control de proporciones globales; no se usa como textura.
- **Azul y rosa:** control de busto/piernas y ropa; no se proyectan.
- **Video:** perfil y medidas en `video_measurements.json`; control de forma,
  con vestido y sin textura directa.

## Límites anunciados antes de medir

La reconstrucción de una sola imagen es un **relieve 2.5D**, no una malla
cerrada: la parte trasera no existe como superficie esculpida y el perfil es una
interpretación monocular del modelo de profundidad. Las orejas/pelo/brazos que
estén en la imagen se incluyen como relieve/color, sin topología separada. No se
presenta como personaje 3D completo; es el primer candidato que debe parecerse
al 2D maestro. Si el relieve pasa IoU/silueta y las marcas, se podrá usar como
referencia de forma para reconstruir las vistas restantes.

## Archivos

Se crearán en `build/`, `assets/blender/` y `docs/media/3d/` con sufijo
`ref04_relief`. No se modifica ningún `.blend` anterior ni el generador MPFB.


## Resultado medido

- Malla: `assets/blender/ref04_relief_candidate.blend`; textura = los píxeles originales de la referencia 04 mapeados por UV real, sin retoques ni zonas; material emission para reproducir el 2D sin cambios de iluminación.
- Render frontal: `docs/media/3d/ref04_relief_front.png`; girado 32°: `docs/media/3d/ref04_relief_threequarter.png`; mapa de profundidad: `docs/media/3d/ref04_relief_depth_map.png`.
- Métricas: `docs/references/mpfb_ref04_relief_metrics.json` — **IoU silueta 0,9853**, error de borde mediana/p95 0 px frente a la máscara BiRefNet, diferencia media absoluta de RGB interior **0,48/255**. **Pasa el umbral geométrico frontal del paso 7** (IoU≥0,97).
- Vista girada: aparecen peines/estelas en el borde de la máscara y en oclusiones (pelo, brazos, muslos). Es un relieve 2.5D abierto por detrás, no una malla cerrada; la profundidad es monocular y no mide volume nétrico. **No se debe presentar como cuerpo 3D completo ni como aprobado por el usuario.**
- Siguiente paso: usar este relieve (que ya coincide en frontal) como restricción de forma y reconstruir superficies laterales/trasera a partir de las demás poses y del video, corrigiendo peines del borde; solo después integrar material con iluminación y topología.
- No se modificó ningún blend anterior ni se horneó/Zona/bake adicional; esta es una escena nueva separada.

> **CORRECCIÓN 2026-12-21 — FUERA DE ALCANCE / INVALIDO:** el usuario aclaró que las referencias desnudas se dieron para extraer detalles anatómicos faltantes, no para reconstruir un cuerpo 3D. Este relieve `ref04_relief*` no es candidato del modelo; el 3D se trabaja con el video y las referencias vestidas. No presentarlo como resultado.
