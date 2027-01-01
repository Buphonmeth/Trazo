# Pasada — 2026-12-21 — Hull multiftorama: más frames y selección del mejor

## Estado

`CANDIDATO_GEOMETRIA_3D_SILUETA_PASA / NO APROBADO` — el frame 0 pasa IoU/borde en tres vistas con TrazoCompare; sin textura ni marcas.

## Pedido literal

> «usa mas fotogramas y si eso no lo arregla selecciona la que se vea mejor»

## Preflight de mejoras de app (regla 19)

El comparador nativo con best_alignment ya existe; para esta pasada no hace falta
ampliar la app. Se usarán TrazoMeasure para máscaras y TrazoCompare para evaluar
las vistas. Limitación declarada: la app nativa no ejecuta SAM/Depth/pose; la
máscara de cada frame se obtiene con BiRefNet (misma sesión ONNX del worker).

## Fuente y cobertura

Video original canónico `docs/references/imagenes/referencia_video_giro.mp4`.
Se usaron previamente frames 1,25,49,97,145,191. Esta pasada agrega frames
0,8,16,32,40,57,65,80,113,129,153,161,176,184 a resolución nativa. Referencias
vestidas (tres vistas/azul/rosa) proporcionan proporciones; poses desnudas solo
para detalles anatómicos futuros, no para construir 3D (regla 17).

## Procedimiento

1. Extraer y segmentar los nuevos fotogramas con BiRefNet (máscara de persona).
2. Clasificar cada frame por número/tamaño de paneles (triptych frontal/perfil/espalda vs vista única).
3. Para frames triptych candidatos, construir el visual hull por vóxeles con la misma rejilla (paso 3 px) y medir la coherencia de sus tres proyecciones con las máscaras del frame.
4. Elegir el hull con mejores métricas de silueta; si ninguno supera 0,97 en las tres vistas, se documenta y se elige el de mejor resultado global/parecido visual.
5. Renderizar y comparar el elegido; no se transfieren marcas ni textura en esta pasada.


## Resultados de la muestra ampliada

Se segmentaron 14 fotogramas nuevos (0,8,16,32,40,57,65,80,113,129,153,161,176,184) además de los previos. Frames con triptych completo: 0,1,8,16,25,32,40,49,57. Se evaluó la coherencia de proyección de sus vóxeles; resultados en `docs/references/video_hulls_multiframe_projection_metrics.json`.

| Frame | front | perfil | back | media |
|---|---:|---:|---:|---:|
| **0** | **0,9868** | **1,0000** | **0,9852** | **0,9907** |
| 1 | 0,9868 | 1,0000 | 0,9850 | 0,9906 |
| 8 | 0,9589 | 1,0000 | 0,9724 | 0,9771 |
| 16 | 0,9306 | 1,0000 | 0,9198 | 0,9501 |
| 25 | 0,9062 | 1,0000 | 0,8945 | 0,9336 |
| 32 | 0,8335 | 1,0000 | 0,8082 | 0,8806 |
| 40 | 0,8396 | 1,0000 | 0,8375 | 0,8924 |
| 49 | 0,8738 | 1,0000 | 0,9287 | 0,9342 |
| 57 | 0,8071 | 1,0000 | 0,8448 | 0,8840 |

El **frame 0** es el mejor. Se construyó su malla de hull (113 582 vértices, 113 580 caras) y se validó con la app TrazoCompare (referencias recortadas de sus paneles, máscaras BiRefNet, render de silueta umbral de fondo).

| Vista | IoU | Borde mediano px | p95 px | Umbral |
|---|---:|---:|---:|---|
| Frontal | **0,9816** | 1,0 | 2,414 | PASA |
| Perfil | **0,9782** | 1,0 | 2,414 | PASA |
| Espalda | **0,9790** | 1,0 | 3,000 | PASA (render trasero volteado horizontalmente para coincidir con el panel; sin ese volteo 0,8976) |

- Escena: `assets/blender/video_hull_frame0_candidate.blend`; renders `docs/media/3d/video_hull_frame0_front.png`, `_side.png`, `_back.png` (volteado), `_threequarter.png`.
- Reportes app: `docs/references/compare_app_test/frame0/{front,side,back}.json`.
- Se elige el frame 0 como **mejor hull disponible**. Pasa los umbrales de silueta en las tres vistas; NO es todavía anatomía fina: es un hull de vóxeles escalonado, sin textura ni marcas; no se ha hecho transferencia UV ni se ha validado rotación 3/4. Estado: candidato geométrico en silueta que pasa; pendiente de revisión/ajuste de superficie y aprobación del usuario. No se presentan como equivalentes los frames con pose distinta (el 25 era menos consistente).
