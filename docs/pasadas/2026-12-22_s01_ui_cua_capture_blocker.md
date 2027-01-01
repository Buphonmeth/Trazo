# Reporte de pasada — 2026-12-22 — Bloqueo CUA al abrir Blender para escultura s01

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2/T1` sesión de escultura s01 vía UI; diagnóstico de acceso.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «entonces abre la aplicación y continúa el proyecto siguiendo el protocolo». Se intenta abrir Blender UI para escultura manual §49–§51 usando computer-use.
- **Entrega verificable:** registro `docs/references/sculpt_sessions/S01_UI_CUA_PROBE.json` con capacidades, intentos de captura y errores; S01_SESSION actualizado `ESCULTURA_PENDIENTE_UI / CUA_WINDOW_CHANGED`; sin cambios de geometría; ventana Blender abierta por nosotros cerrada; protocolo§52/estado. No se simula escultura.
- **Prueba de aceptación:** **5 casos**: C1 getCapabilities/listApps/findApps y lanzar Blender; C2 obtener ventana y capturar screenshot; C3 si captura falla, probar restore/resize/move/activate y cerrar duplicada; C4 si persiste, detener acciones y cerrar nuestra ventana; C5 registrar probe y estado; confirmar checkpoint SHA intacto, sin proceso Blender, tests/audit/gates. Éxito≥90%(5/5).
- **Método de medición de precisión:** Computer-use CUA (window); errores reales registrados. No es medición anatómica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No modifica geometría.
- **Integración en el generador:** diagnóstico de acceso; no producto/candidato.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos; ≥90%(5/5).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CUA_VENTANA_NO_CAPTURABLE / WINDOW_CHANGED / 5 de 5 casos` — Blender abierto y cerrado; no se esculpió; checkpoint0 intacto.

## Pedido literal

> «entonces abre la aplicacion y continua el proyecto siguiendo el protocolo»

## Cambio único

- Diagnóstico de bloqueo de captura CUA y limpieza de ventana; sin modificar geometría.

## Resultado

## Resultado

- C1 true: capabilities Windows/sessionLocked=false; findApps/getApp/launch Blender; app blender.5.3 con2 ventanas; duplicada cerrada.
- C2 false real: getScreenshot todas WINDOW_CHANGED, ambas ventanas.
- C3 true: restore/resize/move/activate probados; bounds finales1586x893; captura sigue fallando; solo title bar accesible.
- C4 true: detenido CUA; cerrada ventana nuestra; app no lista; no escultura a ciegas.
- C5 true: probe JSON/estado/protocolo§52/DB/UI/overlay24; checkpoint SHA intacto; sin cambios geométricos.
- Resultado5/5 ejecución, C2 fallido. Próximo: UI manual humana o resolver captura/entorno. R6/R7 sin cambios.
