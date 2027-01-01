# Reporte de pasada — 2026-12-24 — T3-RGB: gates honestos y auditoría visible en la app

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; hacer que la app muestre el veredicto real de pose/medición y no presente como exitoso un flujo bloqueado.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «Continúa con los siguientes pasos» tras operar el éxito útil; evitar que la app confunda ejecución con puerta superada y exponer la auditoría de medición.
- **Entrega verificable:** `trazo_laboratorio_acciones.py` devuelve `BLOQUEADO_POR_CP2`/`gate_ok=false` cuando la puerta no se supera; `POSE_WORKFLOW_RESULT.json` separará ejecución, gate y permiso de estimación; `trazo_ui_status.py` y T3-RGB muestran medición BODY2 70/70, auditoría 3/8 y veredicto del proxy; app recompilada.
- **Prueba de aceptación (GA-1–GA-6):**
  - GA-1: `pose_workflow07` no devuelve TERMINADO_OK si `gate_passed=false`; escribe `execution_ok=true`, `gate_ok=false`, `ok=false`, `puede_estimar_o_aplicar=false`, `blocking_step=cp2_articulado`.
  - GA-2: acciones individuales `cp2_rigido`/`cp2_articulado` usan el mismo criterio de gate.
  - GA-3: UI publica estado de medición BODY2, secciones verificadas por auditoría y veredicto del proxy.
  - GA-4: T3-RGB muestra esa línea; el toast de Laboratorio distingue BLOQUEADO_POR_CP2 de TERMINADO_OK/ERROR.
  - GA-5: ejecutar la acción individual `cp2_articulado` desde el despachador y confirmar `BLOQUEADO_POR_CP2`; el flujo completo conserva evidencia y no se declara validado.
  - GA-6: app recompilada y selftest integrado OK; clic real CUA pendiente. T3 sigue NO APROBADO, `measurement_fit=false`, R7 0/368233.
  Se exige 6/6 técnicos; el clic CUA no se cuenta si no se hace.
- **Prueba en la app nativa:** selftest + captura preview; clic real CUA pendiente.
- **Método de medición de precisión:** la auditoría expuesta es la de 70 medidas BODY2 (3/8 secciones confiables) y el veredicto de equivalencia ya obtenidos; no se recalcula ni se declara precisión anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 técnicos; fallo crítico: seguir mostrando TERMINADO_OK con gate falso o valores auditados como válidos.
- **Herramientas existentes que reutilizo:** `trazo_laboratorio_acciones.py`, `trazo_ui_status.py`, `screens_modules.c`, `POSE_WORKFLOW_RESULT.json`, `VALIDACION_CP2_ART.json`, `MEDICION_BODY2_INDICE.json`, `AUDITORIA_BODY2.json`, `EQUIVALENCIA_INDICE.json`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** muestra en la app qué pasos están bloqueados y qué medidas son confiables; no produce personaje ni validación.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> continua con los siguientes pasos

## Cambio

- `pose_workflow07`: `TERMINADO_OK` sólo si ejecución y CP2 gate pasan; si no, `BLOQUEADO_POR_CP2`, código 2 y estimación bloqueada.
- Acciones CP2 individuales: mismo tratamiento de gate.
- UI: nuevas filas de medición BODY2/auditoría/proxy en T3-RGB y aviso específico de bloqueo en Laboratorio.
- No se toca T3, BODY2, pesos, solver ni gates.

## Verificación

- [x] GA-1: flujo de pose con separación ejecución/gate. Probada la rama `pose_workflow07` con subprocesos simulados (no se relanzó el flujo completo para no repetir CP1/Sapiens2): `execution_ok=true`, `gate_ok=false`, `ok=false`, `puede_estimar_o_aplicar=false`, `outcome=DIAGNOSTICO_DISPONIBLE_POSE_NO_VALIDADA`, `blocking_step=cp2_articulado`, estado `BLOQUEADO_POR_CP2`, retorno 2. La lectura del gate usa `VALIDACION_CP2_ART.json` real.
- [x] GA-2: CP2 individual con separación ejecución/gate. `cp2_gate()` lee `VALIDACION_CP2_ART.json`/`CP2_RIGID_BASELINE.json`; la acción normal `cp2_articulado` recibió código 2 y estado `BLOQUEADO_POR_CP2`.
- [x] GA-3: campos de auditoría en UI. `trazo_ui_status.py` pasa a **402 campos**; añade `t3rgb_body2_medicion_status=MEDICION_BODY2_70_COMPLETADA`, `medicion_ok=70`, total70, `auditoria_veredicto=BODY2_PARCIALMENTE_UTIL_NO_APTA_PARA_J_COMPLETO`, secciones ok3/total8, `proxy_equivalencia_veredicto=PROXY_RECHAZADO_COMO_SUSTITUTO_BODY2`.
- [x] GA-4: visualización y aviso de bloqueo. T3-RGB muestra «BODY2 real: 70/70 muestras · auditoría: 3/8 secciones confiables · proxy: PROXY_RECHAZADO_COMO_SUSTITUTO_BODY2 (no usar como BODY2)»; Laboratorio muestra `Última acción: cp2_articulado · estado BLOQUEADO_POR_CP2 · código 2` y el mensaje de que no se autoriza estimación/aplicación. La notificación del evento quedó `status=BLOQUEADO`, `exit_code=2`, «Acción terminada con puerta no superada». Capturas del preview `docs/media/ui/20261224_t3rgb_revision.png` y `docs/media/ui/20261224_lab_revision.png` revisadas. `trazo_laboratorio_acciones.py` final SHA `572033cb8fb5d52abeaa4a12551fef898d1689052a2ca91483c936616237a303`.
- [x] GA-5: despachador ejecutado con resultado bloqueado honesto. `python tools/trazo_laboratorio_acciones.py cp2_articulado` terminó con código 2, `LAB_ESTADO.status=BLOQUEADO_POR_CP2`, `returncode=2`, `gate_ok=false`, mensaje de puerta no superada; auto etapas `informe` y `review` no se presentan como superación.
- [x] GA-6: app recompilada y selftest OK; CUA pendiente. `dist/AvatarTrainingSuite.exe` 745 534 bytes SHA `a2dc0e7bb78d1abe66eac4b2d86aad5d23aee573fead13c7702277c1c5277054`; respaldo `build/AvatarTrainingSuite_pre_gates_auditoria_20261224.exe` SHA `374b6f63…4847`; `build_win.py --selftest` OK 54 fotogramas. No se hizo clic real CUA.

## Resultado y decisión

- **Porcentaje de éxito medido:** 6/6 técnicos = 100 %; clic real CUA pendiente y no contado.
- **Decisión de pulido o avance:** la app ya distingue ejecución completada de puerta superada y muestra la fiabilidad de las mediciones. No se declara pose válida ni J: CP2 sigue bloqueado y la auditoría BODY2 sólo respalda 3/8 secciones.
- **Siguiente paso del PLAN_PRODUCTO:** corregir retargeting/pose CP2 y la medición BODY2 de las cinco secciones no confiables; después jacobiana/optimizador y prueba nativa con clic real. El éxito útil y estas vistas ya están operativos.

## Registro de alcance

- Capa `BASE_ANATOMICA`: controles de verdad del motor T3-RGB; no modifica mallas ni assets.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
