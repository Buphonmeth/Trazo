# Reporte de pasada — 2026-12-22 — Endurecimiento de herramientas de sesión, R6 completo, auditoría dinámica y CUA reproducible

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** soporte T2/T1 para la sesión de escultura s01; no se abre T8 ni se altera geometría.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua con lo que recomiendas siguiendo el protocolo». Ejecutar las mejoras necesarias de herramientas: comando reutilizable de medición de checkpoints (malla + render + R6 completo con RTMW/detección de areola), rollback registrado, auditoría de overlay sin conteos hardcodeados, snapshot con registros s01/parche CUA y patch de CUA reproducible con hash.
- **Entrega verificable:** `tools/trazo_sculpt_session.py measure s01 --checkpoint N` funcional; mediciones completas R6 de checkpoint000–004 en JSON; `trazo_state_audit.py` dinámico (sin literal29) y snapshot incluye S01_SESSION/S01_SCULPT_TRIALS/PATCH_RECORD; script `build/cua_fix/apply_cua_wgc_patch.py` con backup/verify/restore; registro/estado/protocolo actualizados; tests/audit.
- **Prueba de aceptación (antes de probar):** **7 casos**:
  C1 `measure` reutilizable existe y ejecuta render+métricas de malla para un checkpoint existente sin modificar blend.
  C2 R6 completo (RTMW/detección de areolas/cleft/torso) se ejecuta y guarda para baseline y checkpoints001–004; no se inventan valores; si falla detección se registra.
  C3 rollback CLI copia a working.blend y registra SHA/origen sin tocar originales; no requiere scripts ad hoc.
  C4 auditoría dinámica: el conteo de bloques se deriva de PRESERVED_BLOCKS.block_keys; no queda `== 29` literal; audit PASS.
  C5 snapshot incorpora S01_SESSION/S01_SCULPT_TRIALS/PATCH_RECORD y verifica hashes; audit PASS.
  C6 CUA fix reproducible: script local valida hash original/parcheado, aplica/restaura sobre copia y documenta offset; no daña exe actual; hash actual verificado.
  C7 protocolo/estado/ORDEN/AGENTS/DB/UI/snapshot/audit/tests; R6 NO validado,R7 0/368233,measurement_fit=false,T8 bloqueado; sin cambios de geometría ni de checkpoints.
  Éxito≥90%(7/7).
- **Método de medición de precisión:** `tools/blender_s01_checkpoint_measure.py` (métricas8+render900x1200 fijo) y `measure_r6` (RTMW local offline + detección areola Lab + `cleft_depth_ratio`§39). Se conservan filas baseline y checkpoints; R6 sigue proxy, no validación.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No se toca geometría ni originales.
- **Integración en el generador:** soporte de trazabilidad/medición reutilizable para futuras sesiones s01; no candidato/producto.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PASS_TECNICO_16_DE_16 / R6_NO_VALIDADO / SIN_CAMBIO_DE_GEOMETRIA` — CLI measure/rollback, R6 completo 000–004, audit dinámico, snapshot28 y CUA reproducible.

## Pedido literal

> «continua con lo que recomiendas siguiendo el protocolo»

## Cambio único

- Soporte reutilizable para medir checkpoints, R6 completo, auditoría dinámica, snapshot y parche CUA reproducible.

## Resultado

## Resultado

- C1 PASA: `trazo_sculpt_session.py measure s01 --checkpoint N` corre render/métricas fijas y verifica blend_unchanged_after_measure; probado 000–004 rc0. No cambia malla.
- C2 PASA con hallazgo: R6 completo generó `checkpoint_000..004_r6.json`. Sin prior, ckpt004 detecta pico falso areola440 por sombra/relieve; la areola real sigue en382/400 (Lab147.13) y520/400. Se añadió prior desde baseline con radio35px porque PROTECT_AREOLA delta0 y se registró `areola_detection.mode=tracked_prior`. Resultados completos: 000 .1502,001 .1506 (hombros180.923, sep/h.7683),002 .1330,003 .2023,004 **.2648** (hombros183.774,sep/h.7509,sep/torso.6571). Ninguno within_target_tolerances (R6 no validado). El .2666 de centros fijos queda como valor histórico, no la cifra completa.
- C3 PASA: `rollback s01 --checkpoint 4` creó working.blend con SHA idéntico bdc415b… y `rollback_to_004.json`; no modificó checkpoint004.
- C4 PASA: audit deriva n_overlay de blocks/block_keys y falla si hay desajuste; sin literal29; audit PASS16/16.
- C5 PASA: snapshot ampliado a **28 archivos**, incluye S01_SESSION,S01_SCULPT_TRIALS,PATCH_RECORD,apply_cua_wgc_patch.py,tools/trazo_sculpt_session.py,blender_s01_checkpoint_measure.py. Todos presentes/hashes coincidentes.
- C6 PASA: `apply_cua_wgc_patch.py` en copia original→PATCHED a1104db2→ORIGINAL fc1740af, dry-run y estado instalado PATCHED; no se tocó el exe instalado durante la prueba.
- C7 PASA: protocolo§59/estado/ORDEN/AGENTS/S01/overlay/DB56/UI304/comprobación de coherencia R6; snapshot28; audit16/16; test_core65 OK. R6 no validado,R7 0/368233,measurement_fit=false,T8 bloqueado. Sin cambios de geometría.
- Resultado7/7; próximo decisión estética con hoja y R6 completo.
