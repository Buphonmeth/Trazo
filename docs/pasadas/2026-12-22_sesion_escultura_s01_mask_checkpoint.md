# Reporte de pasada — 2026-12-22 — Sesión local de escultura s01: copia, máscaras, checkpoint 0 y medición

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2/T1` preparación de escultura local §49; no aplica escultura nueva aún.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua con todo el proyecto siguiendo el protocolo». Tras §49, siguiente paso: preparar sesión de escultura real local con protecciones, checkpoints, renders y mediciones; sin remesh global ni pinceladas automáticas a ciegas.
- **Entrega verificable:** `tools/blender_t3_sculpt_session_init.py` + `tools/trazo_sculpt_session.py init s01`: copia `build/sculpt_sessions/s01/checkpoint_000.blend` desde v03 legs; vertex groups `SCULPT_EDITABLE_BREAST`, `PROTECT_AREOLA`, `PROTECT_REST` con conteos; render front fijo `docs/media/sculpt_sessions/s01/checkpoint_000_front.png`; registro `docs/references/sculpt_sessions/S01_SESSION.json` con fuente SHA, weights, gate R6/R4/R5 baseline, targets y estado `CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_NO_INICIADA`. Copia original intacta. Si se esculpe, el flujo es guardar checkpoint y reejecutar medición/rollback; esta pasada no simula escultura.
- **Prueba de aceptación (definida antes de probar):** **7 casos**:
  C1 copiar v03 a build/sculpt_sessions/s01/checkpoint_000.blend; conservar originales; registrar hashes.
  C2 crear vertex groups/máscaras: `SCULPT_EDITABLE_BREAST` (mama frontal x .02–.24 abs, z .975–1.165, y<.015), `PROTECT_AREOLA` (radio≤.065 alrededor x±.1324,z1.0648, frente), `PROTECT_REST` complemento; registrar vértices/porcentajes y solapamiento; areola protegida.
  C3 render front fijo900×1200 del checkpoint 0; medir R6 corregido (Lab-a*, RTMW hombros, torso, cleft) y comparar con baseline v03 esperado; registrar valores reales.
  C4 medir malla del checkpoint base (R4/R5 cotas §30) y registrar deltas frente a T3 guía; no debe haber cambios de forma en checkpoint 0.
  C5 registrar sesión S01 con instrucciones mínimas de continuación (pasos pincel §49, medir por checkpoint, rollback) y estado no iniciado; no autoesculpir.
  C6 persistencia/integración DB/UI/overlay/estado/ORDEN/AGENTS/protocolo; no cambiar gates/R6/R7.
  C7 check_scope,py_compile,tests/selftest,snapshot/audit; T3/v03 intactos; R7 0/368233, measurement_fit=false.
  Éxito≥90%(7/7).
- **Método de medición de precisión:** Blender headless; vertex groups sobre mezcla completa Basis+shape keys (19.158) mientras la malla evaluada visible es13.380; render front900×1200; R6 §39, RTMW/torso §34, mesh §30. No es validación R6.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa v03/referencias; no originales.
- **Integración en el generador:** sesión local editable y medible; checkpoint no candidato aprobado.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`S01_CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_NO_INICIADA / 7 de 7 casos` — copia v03 con máscaras sin solape, R6 baseline .7561/.6619/.1502; no se esculpió.

## Pedido literal

> «continua con todo el proyecto siguiendo el protocolo»

## Cambio único

- Infraestructura local de sesión de escultura y checkpoint 0; no se modifica la forma todavía.

## Resultado

## Resultado

- **C1** true: `build/sculpt_sessions/s01/checkpoint_000.blend` copiado de v03; originales intactos; SHA fuente/checkpoint registrados.
- **C2** true: `SCULPT_EDITABLE_BREAST` 480 vértices, `PROTECT_AREOLA` 360, `PROTECT_REST` 18318; solapamiento editable∩areola **0** (corregido de un primer intento con354 solapados; se rehizo init). Máscaras/scope registrados.
- **C3** true: checkpoint0 render front y R6: sep/h .7561, sep/torso .6619, cleft .1502; targets.777/.637/.7211 → no cumple (es baseline v03). shape keys82, UV1.
- **C4** true: malla checkpoint: muslo+6.5mm,pantorrilla+4.398mm vs T3 guía (v03 aplicado), busto/cintura/cadera/glúteo0; no cambios nuevos.
- **C5** true: `S01_SESSION.json` con status CHECKPOINT_0_MASCARA_LISTA/ESCULTURA_NO_INICIADA, next steps §49 y rollback; no autoesculpido.
- **C6** true: DB/UI/overlay22/estado/ORDEN/AGENTS/protocolo/registro; R7 0; gates false.
- **C7** true: check_scope,py_compile,tests/selftest/audit/snapshot al cierre; T3/v03 intactos.
- Resultado7/7. Errores reales documentados: ruta de métrica corregida y solapamiento de máscara corregido antes de registrar. Próximo: sesión real de escultura en Blender sobre copia usando grupos/máscara, o rollback si empeora.
