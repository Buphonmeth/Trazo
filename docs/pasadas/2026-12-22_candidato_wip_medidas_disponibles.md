# Reporte de pasada — 2026-12-22 — qué modelo se logra con las medidas disponibles

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 síntesis de activo desde medidas existentes.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «intenta ver que puedes lograr en un modelo con las medidas que tenemos». Revisar y presentar el mejor activo WIP obtenido con las mediciones actuales, con vista renderizada y métricas verificables, sin declarar base aprobada.
- **Entrega verificable:** render de la malla WIP calibrada (BLEND/GLB existentes), ficha de lo logrado y límites; verificación de topología/hash; sin modificar T3.
- **Prueba de aceptación (5 casos):** C1 gate; C2 render/visual verificable; C3 registrar recuento topológico y métricas de silueta; C4 declarar lo que no cumple R6/R7/UV; C5 auditoría/estado y sin cambio de T3.
- **Método de medición de precisión:** IoU2D de siluetas normalizadas (mejor búsqueda in-sample .9426) y topología Blender (vértices,polígonos,aristas boundary/no-manifold,islas). No es precisión anatómica3D; R6/R7 no validados; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; `measurement_fit=false`; T8 bloqueado.
- **Integración en el generador:** modelo WIP para revisión/desarrollo; no se integra como personaje aprobado.
- **Usa relieve/hull/marcas de las referencias o no:** usa malla calibrada de siluetas de video; sin textura/marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos,≥90%; resultado real se publica.
- **Resultado de la puerta:** `PASA`.

## Resultado

## Resultado revisado

- C1 PASA.
- C2 PASA: renderizadas tres vistas con `tools/blender_render_mesh_preview.py`;preview WIP calibrada en `pose_carving/calibrated_v01/clean/preview/`.
- C3 PASA: WIP **16.908 vértices,21.609 polígonos,0 boundary,0 no-manifold,2 islas**;silueta calibrada .9426.
- C4 **NO UTILIZABLE COMO BASE**: la inspección visual de las tres vistas mostró que la WIP pose-normalizada es un **bloque rectangular**,no un cuerpo reconocible. Se rechaza como modelo utilizable pese a su topología.
- Se renderizó también `assets/blender/video_hull_frame0_remesh_v2_candidate.blend` en `pose_carving/best_existing/preview/`: sí tiene silueta humana aproximada pero es una envolvente tosca,silueta de vestido,poca separación anatómica,sin cara/manos detalladas,sin textura/marcas. Su IoU histórico .9825/.9848/.9802 es solo silueta2D y no mide calidad anatómica.
- **Con las mediciones actuales se logra como máximo un blockout volumétrico aproximado**,no un personaje ni base anatómica validada. El render invalida presentar la WIP calibrada como modelo.
- C5: T3 intacto,R6/R7 no validados,measurement_fit=false. No hay candidato aprobado.


## Prueba ejecutada con el mejor activo integral

Exportado `build/sculpt_sessions/s01/checkpoint_008.blend` a `assets/models/candidates/best_available_s01/trazo_s01_checkpoint008_best_available.glb`(33.1MB) y renderizado frontal/lateral/espalda en `.../preview/`. La vista frontal muestra un cuerpo humano modelado (no un bloque). Reimportado en Blender limpio: GLB_REIMPORT=[('Mujer_Base_MPFB',21833,36972,82 shape keys),ojos/pestañas]. Total23.283 vértices/39.572 polígonos. Sigue siendo **candidato de trabajo NO aprobado**:R6.3074<.7211,R7 0/368233,sin validación final.
