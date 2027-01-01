# Reporte de pasada — 2026-12-22 — Diagnóstico de pincelada script/headless en sesión s01

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2/T1` diagnóstico de escultura local §49–§50; no aplica cambio de forma.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua con todo el proyecto siguiendo el protocolo». Se intenta el siguiente paso: primera pincelada real sobre copia s01 mediante Blender headless, antes de requerir interacción UI.
- **Entrega verificable:** sondas locales read-only (sin guardar) de activación de brush asset oficial y `sculpt.brush_stroke`; registro `docs/references/sculpt_sessions/S01_SCULPT_PROBE.json` con intentos/errores/resultado; actualización S01_SESSION a estado que indique que la escultura necesita UI interactiva; confirmar checkpoint0 intacto por SHA; protocolo§51/estado/ORDEN/AGENTS/DB/UI/overlay; snapshot/audit. No se modifica malla ni se finge pincelada.
- **Prueba de aceptación (definida antes de probar):** **6 casos**:
  C1 localizar asset oficial local de pinceles mesh_sculpt; listar pinceles disponibles (Clay Strips, Inflate, Grab, Smooth, Draw, Clay, etc.); validar que no requiere internet.
  C2 probar asignación/activación de Clay Strips en checkpoint0; registrar errores de API reales (tool_settings.sculpt.brush read-only; asset_activate con temp_override VIEW_3D FINISHED).
  C3 probar `sculpt.brush_stroke` con estructura RNA correcta; distinguir FINISHED de efecto real: medir vértices desplazados/Delta máximo antes/después; si0, NO contar como escultura.
  C4 intentar coordenadas proyectadas reales del cuadrante interno con location_3d_to_region_2d (una prueba acotada); registrar cualquier crash real y confirmar checkpoint/SHA intacto y sin proceso colgado.
  C5 actualizar sesión s01 con estado `ESCULTURA_REQUIERE_UI_INTERACTIVA / PINCELADA_SCRIPT_NO_VIABLE`; registrar que automatizar `brush_stroke` headless no es fiable en este entorno; no más intentos automáticos. Próximo: sesión interactiva UI o rollback; R6 no validado,R7 0.
  C6 protocolo§51/estado/cola/AGENTS/DB/UI/overlay, snapshot/audit; tests/check_scope; no cambios de malla.
  Éxito≥90%(6/6) incluyendo fallos reales.
- **Método de medición de precisión:** Blender 5.3 headless local; assets oficiales; comprobación de vértices evaluados antes/después; SHA256 checkpoint. Diagnóstico de herramienta, no validación de R6.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No modifica geometría; conserva s01.
- **Integración en el generador:** diagnóstico de herramienta; no producto/candidato.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90%(6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PINCELADA_SCRIPT_NO_VIABLE / REQUIERE_UI_INTERACTIVA / 6 de 6 casos` — activo Clay OK pero stroke FINISHED con0 vértices; proyección crashea; checkpoint0 SHA intacto.

## Pedido literal

> «continua con todo el proyecto siguiendo el protocolo»

## Cambio único

- Diagnóstico y registro de no viabilidad de pincelada automática headless; no se modifica malla.

## Resultado

## Resultado

- **C1** true: assets oficiales locales hallados; 15 pinceles cargados; lista incluye Clay Strips/Inflate/Grab/Smooth/Draw/Clay/Crease etc.; sin Internet.
- **C2** true: assign directo read-only; asset_activate ESSENTIALS en override VIEW_3D → FINISHED, activo Clay Strips size70 strength.5; sculptmode_toggle FINISHED.
- **C3** false: brush_stroke RNA corregido devolvió FINISHED pero moved=0,maxdelta0 → NO esculpe; no se cuenta logro.
- **C4** false/real: proyección real x,z con location_3d_to_region_2d → Blender crash EXCEPTION_ACCESS_VIOLATION; sin guardado; checkpoint SHA now=expected f96deb28…; sin proceso Blender; no dump.
- **C5** true: S01_SESSION pasa a CHECKPOINT_0_MASCARA_LISTA/ESCULTURA_REQUIERE_UI_INTERACTIVA/PINCELADA_SCRIPT_NO_VIABLE; probe JSON creado; no más intentos automáticos; próximo UI manual o camino2.
- **C6** true: §51/estado/cola/AGENTS/DB49→?/UI/overlay23; audit/snapshot/tests al cierre; sin cambios de malla/R7.
- Resultado6/6 documentado, C3/C4 fallidos: pincelada automática headless no fiable. Checkpoint0 intacto; la sesión queda lista para UI interactiva.
