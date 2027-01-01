# Pasada — 2026-12-21 — UV multivista con visibilidad real del hull frame0

## Estado

`TEXTURA MULTIVISTA NO PROMOVIDA / BLOQUEADA` — el hull contiene volúmenes fantasma; el UV con visibilidad no elimina duplicados en 3/4.

## Pedido literal

> «continua con el protocolo»

## Antecedente

El UV por normal dominante produjo brazos/texturas duplicadas en 3/4 porque asignaba textura frontal a superficies ocultas en esa vista. Ahora se prueba un mapa UV real por cara usando **occlusion test** con BVH raycast: para cada cara se consideran las vistas del video frame0 (frontal dir -Y, perfil +X, espalda +Y); solo se usa una vista si la cara es visible desde ella y se elige la de mayor dot normal·dirección de vista. Caras sin visibilidad en ninguna vista quedan sin textura (material neutro), no se les asigna una proyección falsa.

## Datos y cobertura

Video frame0 original: `build/video_frame_000.png` (1280×720), paneles usados antes (cf=229, cs=637.5, cb=1061). Hull frame0 `video_hull_frame0_candidate.blend` (silueta pasa 3 vistas con TrazoCompare). Referencias desnudas no se usan como textura; R7 sigue pendiente. App: comparador nativo ya usado para validar silueta; esta pasada no requiere ampliar app (preflight regla 19).

## Criterio de rollback

Nueva escena `video_hull_frame0_uvmultiview_candidate.blend`; si 3/4 sigue con duplicados graves o aparecen áreas grandes sin textura, no se promueve y se conserva el hull sin textura como candidato. Renderizar frontal/perfil/espalda/3/4 y comparar.


## Resultado UV multivista (no promovido)

- Script `tools/texture_video_hull_frame0_multiview.py`; escena `assets/blender/video_hull_frame0_uvmultiview_candidate.blend`; renders `docs/media/3d/video_hull_frame0_uvmv_front.png`, `_side.png`, `_back.png`, `_threequarter.png`.
- BVH raycast de visibilidad: de 113 580 caras, **51 468 tienen vista visible** y **62 112 quedan sin textura** (material neutro). Las vistas se eligen por dot normal·dirección de vista (frontal -Y, perfil +X, espalda +Y).
- Frontal sigue viéndose bien (la silueta y apariencia frontal son iguales al frame0), pero en **3/4 siguen brazos/cuerpos duplicados** y grandes zonas neutras. El visibility test no resuelve el problema: el hull de vóxeles contiene volumen fantasma procedente de intersección de siluetas y demasiadas superficies ocultas internas.
- **Rollback:** no se promueve. `video_hull_frame0_candidate.blend` (sin textura) sigue siendo el único candidato geométrico que pasa la silueta en las tres vistas. Siguiente trabajo: limpiar/depurar el hull (componentes conectados, concavidades, remesh/voxel cleanup) o reconstruir con profundidad multvista; luego textura. No se transfirieron marcas R7.
