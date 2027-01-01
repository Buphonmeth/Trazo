# Pasada — 2026-12-21 — Voxel remesh del hull limpio frame0

## Estado

`CANDIDATO_GEOMETRIA_3D_REMESH_FINO / NO APROBADO` — remesh v2 (vóxel 0,006) pasa tres vistas; remesh v1 (0,012) fue descartado.

## Pedido literal

> «continua con el proyecto siguiendo el protocolo»

## Preflight de app

TrazoCompare / overlays ya existen; no hace falta ampliar la app en esta pasada. Faltan todavía cavidades internas; se prueba remesh superficial como paso acotado.

## Entrada

`assets/blender/video_hull_frame0_clean_candidate.blend` (113 582 vértices, 113 580 quads; IoU 0,9825/0,9788/0,9802 con TrazoCompare). No se toca el archivo original.

## Cambio único

Aplicar voxel remesh con tamaño de vóxel 0,012 y un suavizado corto para sustituir la superficie escalonada de vóxeles por una malla más uniforme; conservar dimensiones generales. Después:

- renderizar clay frontal/perfil/espalda con la cámara y luces equivalentes;
- validar con TrazoCompare contra las referencias del frame0 y comparar IoU/borde;
- si empeora o baja de IoU 0,97, se descarta y se vuelve al hull limpio;
- no se transfiere textura ni marcas.

## Rollback

Nueva escena `video_hull_frame0_remesh_candidate.blend`; si falla, se conserva el hull limpio.


## Resultado remesh

### v1 — vóxel 0,012 (DESCARTADO)
- 12 358 vértices / 12 360 caras, suavizado 0,25.
- TrazoCompare: front **0,9604** (p95 22), side **0,9847** (p95 2,0), back **0,9554** (p95 24,484). Front/back bajan de 0,97: redondeo excesivo de manos/vestido. **No se promueve**; no se usa.

### v2 — vóxel 0,006, suavizado 0,12 (CANDIDATO)
- Escena `assets/blender/video_hull_frame0_remesh_v2_candidate.blend`: **54 152 vértices, 54 150 caras**. 
- Renders `docs/media/3d/video_hull_frame0_remesh_v2_front.png`, `_side.png`, `_back.png`, `_threequarter.png`.
- TrazoCompare (mismas referencias/máscaras frame0, espalda volteada):
  - frontal IoU **0,9825**, mediana borde 1,0, p95 **2,828**;
  - perfil IoU **0,9848**, mediana 1,0, p95 **2,0** (mejora sobre hull limpio 0,9788);
  - espalda IoU **0,9802**, mediana 1,0, p95 **3,0**.
  Las tres pasan IoU≥0,97 y p95≤6. Reportes en `docs/references/compare_app_test/frame0_remesh_v2/`.
- **Estado:** nuevo mejor candidato geométrico por topología más uniforme y perfil mejorado; no aprobado. El remesh no elimina por sí solo los volúmenes fantasma internos; no se reintentó textura ni se transfirieron marcas R7.
