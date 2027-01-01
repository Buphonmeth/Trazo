# Reporte de pasada — 2026-12-21 — UV solo del panel frontal sobre base remesh v2

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (información/marcas 2D prioritarias).
- **Historia de usuario / objetivo anatómico:** «Esta pasada aplica todas las marcas 2D visibles del panel frontal del frame 0 del video sobre las caras frontalmente visibles de la base femenina, dejando el resto neutro para no falsear las vistas laterales.»
- **Entrega verificable:** escena `video_hull_frame0_remesh_v2_uvfront_candidate.blend` con UV real y textura frontal, más renders; si el 3/4 queda limpio, queda candidata parcial de base; si no, se documenta y no se promueve.
- **Prueba de aceptación:** la malla conserva la silueta que pasa (TrazoCompare); el frontal muestra las marcas del video (collar, escote/pliegues del vestido, brillos, pelo, piel); al girar 35° no aparecen brazos/cuerpos duplicados porque las caras no frontales quedan neutras; las marcas R7 de ref04 siguen registradas como pendientes.
- **Herramientas existentes que reutilizo:** `video_hull_frame0_remesh_v2_candidate.blend`, `build/video_frame_000.png`, script UV con BVH visibility, cámara/render existentes, TrazoCompare.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí, es la línea activa de base anatómica; esta pasada usa el panel frontal del video vestido como fuente 2D de marcas.
- **Integración en el generador (obligatoria):** si pasa, la base texturada parcial (frente) pasa a biblioteca de bases candidatas para trabajar la apariencia; faltan laterales/espalda y R7. Si no, sigue la base geométrica sin textura.
- **Marcas 2D — prioridad y estado:** inventario visual del panel frontal frame0: collar/colgante, escote y pliegues del vestido, brillos metálicos, mechones de pelo, contorno de piel/hombros y brazos; todas se intentan transferir en las caras visibles. Se dejan neutras las no visibles para evitar duplicar. R7 de ref04 (ombligo, línea alba, abdomen, etc.) sigue pendiente por pose/ropa distintas.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — base remesh v2 con **UV frontal**: marcas 2D del panel frontal aplicadas en caras visibles; caras ocultas neutras; sin duplicados pintados al girar; no aprobada.

## Pedido literal

> «continua con el proyecto»

## Punto de partida y cambio único

- Parte de `video_hull_frame0_remesh_v2_candidate.blend` sin textura; 54 152 vértices, pasa silueta 0,9825/0,9848/0,9802.
- Cambio: UV frontal por visibilidad BVH; todas las caras no visibles desde -Y usan material neutro. No se usan paneles lateral/espalda en esta prueba (evita los duplicados de la pasada multivista). No se modifica la geometría.

## Verificación

- [ ] Render frontal con marcas visibles y comparación con frame0.
- [ ] Giro 3/4 sin brazos/cuerpos duplicados (caras no frontales neutras).
- [ ] Silueta sin cambios con TrazoCompare (misma geometría).
- [ ] Limitaciones/fallos residuales registrados.

## Resultado y decisión

- Escena: `assets/blender/video_hull_frame0_remesh_v2_uvfront_candidate.blend`. Renders: `docs/media/3d/video_hull_frame0_remesh_v2_uvfront_front.png`, `_side.png`, `_back.png`, `_threequarter.png`.
- UV frontal por BVH: **13 098 caras visibles** con textura del panel frontal; **41 052 caras neutras** (material gris) para superficies no vistas por la cámara frontal.
- Frontal: se ven collar, escote, pliegues y brillos del vestido, mechones de pelo, piel/hombros: marcas 2D del frame0 transferidas por UV real. El giro 3/4 muestra la figura texturada del frente y una zona neutra detrás; **no aparecen brazos/cuerpos duplicados pintados** (a diferencia del UV multivista). La zona neutra es una limitación honesta: laterales y trasera aún no están texturizadas.
- Silueta con TrazoCompare (misma geometría remesh v2, render texturado): front **0,9823** mediana 1 p95 **3,0**; side **0,9848** p95 2,0; back **0,9802** p95 3,0. Todas pasan. Reportes en `docs/references/compare_app_test/frame0_remesh_v2_uvfront/`.
- **Marcas 2D:** inventario del panel frontal intentado y aplicado en caras frontales visibles. No se filtró ninguna. Las marcas R7 de ref04 (ombligo, línea alba, abdomen, etc.) siguen pendientes: esta malla está vestida y en otra pose; no se sustituyen por esta textura.
- **Integración:** queda como candidata parcial de base femenina texturada por el frente para la biblioteca; faltan laterales/espalda, anatomía fina, R7, morphs/rig. No aprobada por el usuario.
- `ESTADO_ACTUAL.md`: actualizado. Scope guard: PASA (BASE_ANATOMICA).
