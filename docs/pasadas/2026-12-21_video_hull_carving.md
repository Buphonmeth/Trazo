# Pasada — 2026-12-21 — Carving visual 3D desde el video frame25

## Estado

`CANDIDATO_GEOMETRIA_3D_PARCAL / NO APROBADO` — carving visual cerrado desde el video; perfil pasa IoU, frontal y espalda no; sin textura ni marcas.

## Pedido literal

> «continua»

## Causa raíz que corrige

Los lofts v1/v2 fallaron por topologías múltiples (brazos separados, piernas). Un
loft de una sola elipse por fila no puede representarlas. Se cambia a **intersección
de siluetas 3D (shape-from-silhouette / carving de vóxeles)** con los tres paneles
del frame25:

- eje X: silueta frontal (panel x67..448);
- eje Y/profundidad: silueta de perfil (panel x521..779);
- eje Z: silueta espalda espejada (panel x877..1221).

## Cobertura de referencias

Video frame25 triptych + `video_measurements.json` (forma/perfil/volumen 3D vestido).
Tres vistas, azul y rosa como proporciones vestidas. Ocho poses sin ropa no se
usan como geometría 3D; solo detalle anatómico futuro (regla 17). No se transfieren
marcas a esta malla en esta pasada.

## Método

Cuadrícula de vóxeles con paso 3 px en X/Y/Z; ocupación por intersección de las
tres máscaras alineadas por centro de panel y fila. Extraer caras de frontera
(vóxel ocupado vecino vacío) para malla cerrada. Material neutro para medir
siluetas; render ortográfico 720×720 frontal/perfil/espalda. Comparar cada render
contra la máscara correspondiente del panel: IoU/borde. Si las vistas no pasan o
hay artefactos masivos, no se promueve ni se texturiza.

## Rollback

Archivos `video_hull_v1.*`; cualquier fallo se documenta y no se promueve.


## Resultado del carving visual v1

- Malla cerrada extraída de la ocupación: `assets/blender/video_hull_v1_candidate.blend`; 134 546 vértices, 134 632 caras; grid 240×89×129, vóxeles ocupados 1 197 301; paso 3 px. Scripts `tools/build_video_voxel_hull.py` (generación) y `tools/render_video_hull.py` (render).
- Renders: `docs/media/3d/video_hull_v1_front.png`, `_side.png`, `_back.png`, `_threequarter.png`.
- Métricas `docs/references/video_hull_v1_metrics.json` (máscara de render vs panel del frame25, restringido a su propio panel y centrado; espalda espejada): **frontal IoU 0,9036**, **perfil 0,9884**, **espalda 0,8010**.
- Lectura: el volumen separa brazos y torso, es cerrado y su perfil coincide casi perfectamente. **No cumple el umbral de 0,97 en frontal/espalda**: las tres siluetas del video no son perfectamente coherentes en escala/ángulo, el hull las intersecciona y pierde contorno (por eso el render es subconjunto de la máscara). El render 3/4 es un muñeco de silueta, no una anatomía terminada; hay escalones de vóxel y probables fusiones de brazo/torso.
- No se añadió textura ni se transfirieron marcas. ES un avance de geometría 3D desde el video pero sigue no aprobado; siguiente paso: aflojar/pesar restricciones por vista o corregir alineación/escala de paneles, afinar resolución, y luego UV desde video; las poses desnudas quedan solo para detalles anatómicos faltantes.


## Prueba posterior de ocupación relajada (no promovida)

Se evaluaron reglas alternativas sobre los vóxeles del mismo frame25:
- AND de las tres vistas (v1): proyecciones de vóxeles front ~0,906, back ~0,895, side 1,0 (métricas de render final ya registradas: 0,9036 / 0,9884 / 0,8010).
- mayoría 2-de-3: back sube a ~0,915, front ~0,904, side cae a ~0,836.
- `(front OR back) AND side`: front ~0,904, back ~0,915, side 1,0; ensanchar el perfil ×1.03–1.20 no cambia esos IoU.
Ninguna regla alcanza 0,97 en frontal/espalda. Conclusión: el límite principal es la **inconsistencia de escala/alineación entre los tres paneles del video**, no solo la regla lógica de carving. No se generó una malla v2 ni se promueve nada; siguiente paso real: calibrar escala/posición por panel antes de esculpir.
