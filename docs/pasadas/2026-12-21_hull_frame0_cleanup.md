# Pasada — 2026-12-21 — Depuración del hull frame0

## Estado

`CANDIDATO_GEOMETRIA_3D_LIMPIO / NO APROBADO` — hull frame0 con suavizado ligero; pasa 3 vistas con IoU mejorado; sin textura ni marcas.

## Pedido literal

> «continua con el siguiente paso»

## Preflight de app (regla 19)

No se necesita ampliar la app para esta pasada: TrazoCompare ya mide IoU/borde/bandas y TrazoMeasure ya generó las máscaras. Python/Blender se usan solo para edición de malla.

## Antecedente

`video_hull_frame0_candidate.blend` (113 582 verts, 113 580 quads) pasa las tres siluetas: front .9816, side .9782, back .9790 con TrazoCompare (p95 ≤3). La textura falló en 3/4 por volúmenes fantasma/internos y caras ocultas; el paso actual es depurar la malla antes de reintentar textura.

## Procedimiento

1. Importar la malla original del hull frame0 (sin tocarla).
2. Medir componentes conectados y caras; eliminar componentes pequeños no conectados si existen (no tocar el componente principal).
3. Aplicar un suavizado ligero de vértices (Laplacian) para reducir escalones de vóxeles, preservando forma general.
4. Renderizar clay en frontal/perfil/espalda y validar con TrazoCompare; si algún IoU baja de 0,97 o el borde empeora, se revierte al hull original y se registra.
5. Guardar candidato nuevo `video_hull_frame0_clean_candidate.blend` sin tocar el original; no transferir textura ni marcas en esta pasada.

## Rollback

Cualquier regresión de IoU o artefacto nuevo se revierte al hull original `video_hull_frame0_candidate.blend`.


## Resultado de la depuración

- Componentes conectados del hull: **1** (113 582 vértices, 113 580 caras). No había islas pequeñas que eliminar; las cavidades/profundidades fantasma internas no se eliminan con componentes conectados.
- Se aplicaron dos pasadas de `bmesh.ops.smooth_vert`: factor 0,50 y factor 0,35, en X/Y/Z. Vértices y caras se conservan (113 582 / 113 580); la forma se suaviza ligeramente.
- Render limpio: `docs/media/3d/video_hull_frame0_clean_front.png`, `_side.png`, `_back.png`, `_threequarter.png`; escena `assets/blender/video_hull_frame0_clean_candidate.blend`.
- Validación con TrazoCompare (referencias frame0 y máscaras BiRefNet; espalda volteada):
  - frontal IoU **0,9825**, mediana borde 1,0, p95 2,414;
  - perfil IoU **0,9788**, mediana 1,0, p95 2,414;
  - espalda IoU **0,9802**, mediana 1,0, p95 3,0.
  Las tres mejoran respecto del hull sin depurar (0,9816/0,9782/0,9790) y pasan ≥0,97.
- Reportes app en `docs/references/compare_app_test/frame0_clean/{front,side,back}.json`.
- **Rollback/estado:** candidato limpio no aprobado; no se intentó textura en esta pasada. No se eliminaron cavidades internas ni volúmenes fantasma con el suavizado; el siguiente paso sigue siendo remesh/cleanup interior más profundo o reconstrucción multivista con profundidad, y luego textura. No se transfirieron marcas R7.
