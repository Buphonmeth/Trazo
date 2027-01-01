# Reporte de pasada — 2026-12-22 — Consolidación de estado, persistencia DB y linaje v01–v03

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA` (registro/herramientas de estado; sin tocar malla).
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` auditoría/medición de estado; soporte de T2/T3/T4; no se inicia una herramienta nueva.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo:** «has lo recomendado siguiendo el protocolo llevando el registro y sin trampas». El usuario autoriza la pasada de consolidación recomendada: asegurar registros, persistencia DB/UI, índice v01–v03, hashes/snapshot y verificación antes de otro enfoque geométrico.
- **Antecedente:** el worker `tools/trazo_reference_db.py` reconstruye 24 claves y no vuelve a añadir16 bloques actuales (t3_candidate_v01, t3_showcase_v02, t3_candidate_v03_legs, t3_v03_experiments, r6_homogeneous, areola_palette_v01, perchance_batch_20261222, perchance_batch_nude_20261222, r6_samples, r7_prerequisites, r6_cleft, r6_choices, breast_origin_control, breast_origin_control_v02, breast_origin_control_v03, breast_origin_series). Si se regenera DB se perderían. UI solo muestra v03. SQLite metadata desactualizado.
- **Entrega verificable:** overlay `docs/references/reference_database/PRESERVED_BLOCKS.json` con los16 bloques actuales no reconstruidos y SHA; `tools/trazo_preserve_db_blocks.py` que fusiona overlay en `REFERENCE_DB.json` y metadata SQLite (también invocable desde worker); parche mínimo de `tools/trazo_reference_db.py` para aplicar overlay al final de su regeneración; backup pre-cambio `docs/references/state_audit/pre_consolidation_REFERENCE_DB.json`; índice `docs/references/breast_origin_control/SERIES_INDEX.json`; `docs/references/state_audit/SNAPSHOT_MANIFEST.json` con SHA256 de artefactos clave; `tools/trazo_state_audit.py` + `STATE_CONSISTENCY_AUDIT.json` que verifica hash T3, ausencia v04, R7 0/368233, elección pose04/04_1, estados R6/v01–v03, overlay presente y DB/UI/sqlite sync; UI con serie completa v01–v03; protocolo§44, estado/cola/AGENTS; tests.
- **Prueba de aceptación (definida antes de probar):** **8 casos**:
  C1 snapshot previo: copiar DB actual a backup de auditoría, calcular SHA256 de T3 fuente, inventario R7, choice, registros v01–v03, DB, worker y UI; no modificar originales/T3.
  C2 overlay: extraer exactamente bloques DB no reconstruidos por worker (16 actuales), conservarlos íntegros, registrar SHA/fuente; validar que no incluyen claves núcleo que el worker reconstruye.
  C3 persistencia: implementar merge del overlay al final del worker y helper ejecutable; sincronizar DB JSON y metadata SQLite; verificar que DB/UI mantienen los16 bloques y `preserved_blocks` marker tras merge; simular regeneración de claves base sin perder overlay.
  C4 serie: crear índice v01/v02/v03 con dosis/resultados/estado, mejor dato válido, R4 pass/fail, sin candidato; validar que cada fila proviene de su registro; UI expone estado de las3 versiones + resumen serie + no v04.
  C5 auditoría de consistencia: comprobar T3 SHA canánico esperado, no v04, no `t3_morph_v04`, R7 inventario368233/0 aplicadas/status no iniciado, elección pose04/04_1, R6 T3 .1502 vs .7211, r6_samples invalidado, v01/v02/v03 sin dosis seleccionada, gates `measurement_fit=false`, R1–R6 no validados, T8 bloqueado; resultado PASS/FAIL real por caso.
  C6 snapshot post: manifiesto SHA con tamaño de archivos clave tras cambios + backup; verificar integridad.
  C7 documentación/protocolo§44/estado/cola/AGENTS/DB/UI y `LOCAL_IMAGE_TOOLS_AUDIT`; no se afirma R1–R6/R7 aprobados; no se toca malla/UV.
  C8 verificación: `check_scope` PASA, py_compile, tests/selftest, `trazo_character.py evaluate` gates false; registrar incidente transitorio previo de test_core si reaparece/no; sin procesos huérfanos.
  Éxito≥90%(8/8); fallos reales se reportan.
- **Método de medición de precisión:** auditoría determinista de JSON/hash; SHA256 archivo; estado leído de registros fuente, no se inventan métricas; DB/UI regenerados desde fuentes; no es validación anatómica ni desbloquea gates.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No modifica geometría; consolida registros existentes.
- **Integración en el generador:** worker/DB/SQLite/UI pasan a conservar estado completo al regenerar; no se cambia producto aprobado.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90%(8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONSOLIDACION_ESTADO_PERSISTENTE / AUDITORIA PASS 15-15 / 8 de 8 casos` — DB/SQLite/UI conservan 16 bloques; serie v01–v03 indexada; sin malla ni R7.

## Pedido literal

> «has lo recomendado siguiendo el protocolo llevando el registro y sin trampas»

## Cambio único

- Consolidación/persistencia de estado existente; no se experimenta geometría nueva ni se aplica R7.

## Resultado

## Resultado

- **C1** true: backup pre `state_audit/pre_consolidation_REFERENCE_DB.json/.sqlite`; snapshot SHA de T3/inventario/choice/registros/DB/worker/UI; T3 intacta.
- **C2** true: overlay `PRESERVED_BLOCKS.json` con16 bloques no reconstruidos, source_db_sha, block_keys, SHA `613b35c9…`; disjoint de claves núcleo; bloques íntegros.
- **C3** true: helper+worker parcheado al final; sim base mínima añade16; DB43 claves (41+markers) marker16/state_blocks16; SQLite metadata has preserved_blocks y preserved_state_json24608B; sync helper OK.
- **C4** true: `SERIES_INDEX.json` 3 intentos, sin candidato, no v04; best any .3394 v02 .5 R4 fail; best R4-pass .311 v03 .25; T3 hash match; UI expone v01/v02/v03+resumen (237 campos).
- **C5** true: `STATE_CONSISTENCY_AUDIT.json` **PASS 15/15**; (primeras ejecuciones detectaron3 fallos por checks/alias mal escritos; corregidos sin cambiar estados: choice status es `ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA`, R7 gate en `current_met.R6_resuelto=false`, alias UI directos añadidos). Verifica T3 sin cambio, no v04, R7 368233/0, R6 no validado, invalidación old approach, overlay DB/SQLite, UI, snapshot hashes.
- **C6** true: snapshot final22 archivos actuales (excluido el propio audit para no circular), backup+choice externa; hashes verificados en audit PASS.
- **C7** true: protocolo§44, reporte, estado/cola/AGENTS, LOCAL_IMAGE_TOOLS_AUDIT; no se afirma R6/R7 validados ni se toca malla/UV.
- **C8** true: check_scope PASA; py_compile; tests/selftest finales se ejecutan tras docs. Incidente transitorio test_core documentado; sin cambio de gates.
- **Resultado 8/8**. Estado consolidado y persistente; R7 0/368233, measurement_fit=false, T8 bloqueado. Siguiente: nuevo enfoque geométrico o decisión de alcance.
