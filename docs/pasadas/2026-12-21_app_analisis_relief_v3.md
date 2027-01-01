# Pasada — 2026-12-21 — Mejora de TrazoMeasure y relieve v3

## Estado

`CANDIDATO_NO_APROBADO` (relieve 2.5D con máscara nativa y profundidad suavizada). El modelo sigue sin ser un cuerpo 3D cerrado y requiere revisión visual del usuario.

## Pedido literal

> «con todo lo que sabes que debes hacer mejora la aplicacion para analizar las fotos para que te ayude a generar el modelo vuelve a arreglar el modelo»

## Aplicación mejorada

`app/src/main/c/measure_native.c` → `dist/measure/TrazoMeasure.exe` trabaja con ONNX Runtime C y BiRefNet. El JSON ahora incluye, además de width/height/foreground_px/bbox/rows: `centroid`, `max_row_width_px`, `max_row_width_y` y `bands_pct_height` (21 bandas de ancho normalizado por altura, cada 5%). La salida de esta pasada es `docs/references/appmeasure_ref04.json` (920×1371, 709651 px de foreground, 1371 filas de contorno, centroid [470.17,828.99], max_row_width 920 en y1347, 21 bandas). La app antigua sigue pesando ~650 KiB; solo se reemplazó el worker empaquetado. Limitación: la app nativa aún no ejecuta RTMW/SAM/Depth, solo BiRefNet + análisis de contorno.

## Mejora del modelo

Entrada: máscara nativa de la app y profundidad Depth Anything V2 rellena; v1 (relieve frontal) tenía IoU .9853, MAD .48/255 y peines en el girado. En v3 se aplicó bilateral suave a la profundidad (`build/ref04_depth_smoothed.npy`) usando siempre la máscara nativa de la app; textura RGBA original+máscara. Script `tools/build_ref04_relief_v3.py`. Render: `docs/media/3d/ref04_relief_v3_front.png` y `docs/media/3d/ref04_relief_v3_threequarter.png`; escena `assets/blender/ref04_relief_v3_candidate.blend`.

## Medición

- Frontal: IoU **0,9847** contra máscara nativa; MAD interior **0,48/255** (igual que v1; cumple IoU≥0.97). 
- Girado 32°: los peines/estelas se reducen visualmente respecto a v1/v2, pero **no desaparecen** y el relieve sigue abierto por detrás. No es cuerpo 3D completo ni está aprobado.
- v2 (RGBA sin suavizado de profundidad) quedó INVALIDO/NO PROMOVIDO; v3 es el nuevo candidato 2.5D. No se tocó ningún MPFB. No hay textura adicional fuera de la referencia original en UV.

## Siguiente paso

Reconstruir lateral/espalda con las demás poses y el video, o integrar normal/shading conservando la fidelidad frontal; no presentar este relieve como personaje cerrado.

> **CORRECCIÓN 2026-12-21 — FUERA DE ALCANCE / INVALIDO:** el usuario aclaró que las referencias desnudas se dieron para extraer detalles anatómicos faltantes, no para reconstruir un cuerpo 3D. Este relieve `ref04_relief*` no es candidato del modelo; el 3D se trabaja con el video y las referencias vestidas. No presentarlo como resultado.
