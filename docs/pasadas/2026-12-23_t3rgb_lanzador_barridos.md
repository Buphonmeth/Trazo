# Reporte de pasada — 2026-12-23 — T3-RGB: lanzador local de barridos paramétricos auditables

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; infraestructura local de experimentación, sin nueva estimación anatómica.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Construye el lanzador local que ejecuta muchas combinaciones de parámetros sin intervención del LLM, guarda cada trial y genera un documento agregado para auditar después, evitando usar DeepSeek en cada ejecución.»
  - **Entrega verificable:** `tools/trazo_local_sweep.py`; config de autoprueba `tools/configs/sweep_selftest.json`; trabajador sintético `tools/trazo_local_sweep_selftest_worker.py`; evidencia de autoprueba bajo `docs/references/motor_proporciones/t3_rgb_v2/sweeps/selftest_quadratic/selftest_20261223/` y reporte de auditoría. No se ejecuta ningún modelo pesado ni red.
- **Prueba de aceptación (B1–B5):**
  - B1: CLI `run --config` valida config predeclarada (id,command,parameters,seed,timeout_s,budget_s,max_trials,ranking.metric direccion,acceptance); expande grid cartesiano; impide rankings cuyo nombre de métrica contenga `test` sin bandera explícita (exploratory_only).
  - B2: por trial carpeta aislada con `trial.json,stdout.txt,stderr.txt,metrics.json` propios; subprocess local lista sin shell; timeout y presupuesto global; registra fallos/timeout/budget agotado; `--resume` salta trials completed.
  - B3: ordena sólo por métrica de validación; si no hay trials válidos→NO_FINALIST; reevalúa el ganador una vez con env `TRAZO_SWEEP_FINAL_EVAL=1` en `final_eval/`; si no hay `final_eval` métrica→SIN_EVALUACION_FINAL; no se muestran métricas de test de todos los trials.
  - B4: escribe `SWEEP_REPORT.md` y `SWEEP_INDEX.json` con config/hash,grid,budget,tabla completa de trials,seleccionado,aceptación y limitaciones; incluye fallos.
  - B5: autoprueba local con trabajador determinista cuadrático (incluye un trial que falla a propósito) demuestra grid→rank validación→final test→informe; resultado esperado 5/5 y cero red; no toca T3/app/bench.
  Se exige5/5.
- **Prueba en la app nativa:** no aplica; herramienta de infraestructura local.
- **Método de medición de precisión:** no aplica; autoprueba de software.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 autoprueba. **Reutiliza:** Python stdlib; no modelos. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] B1: `run --config` valida schema/command/parameters/seed/timeout/budget/max_trials/ranking/acceptance y expande el producto cartesiano. Prueba negativa: ranking con `test_score` sin `exploratory_only` fue rechazado (`ValueError`,exit1). PASS.
- [x] B2: cada trial escribe `trial.json`, `stdout.txt`, `stderr.txt`, `metrics.json`, `result.json` en carpeta propia; subprocess lista sin shell,timeout/presupuesto; `--resume-dir` reutilizó los4 completed y volvió a registrar los2 fallos deliberados. PASS.
- [x] B3: ranking sólo por `val_score`; ganador `t0004_x-2_y-2_seed-7`; se ejecutó una evaluación final con `TRAZO_SWEEP_FINAL_EVAL=1`; las métricas de test no aparecen en los trials normales. PASS.
- [x] B4: generados `SWEEP_REPORT.md` y `SWEEP_INDEX.json` con config/hash/planned/6 trials (4 completed,2 failed),selección,test final0,00046608 y veredicto de criterio configurado. PASS.
- [x] B5: autoprueba local sintética sin red ni modelos; T3/app/bench intactos. PASS.

Ejecución: `docs/references/motor_proporciones/t3_rgb_v2/sweeps/selftest_quadratic/selftest_20261223/`; salida final `SWEEP_DONE`:6 trials,4 completados,ganador t0004,`ACEPTA_CRITERIO_CONFIGURADO` **sólo para la cuadrática sintética**. No es evidencia anatómica ni de capacidad del motor.

## Resultado
- **Lanzador local construido y autoprobado5/5.** `tools/trazo_local_sweep.py` lee una config JSON predeclarada, ejecuta el grid sin intervención del LLM, aísla trials/fallos, impide rankear por test por defecto, elige por validación, reevalúa el finalista una vez y genera informe+índice.
- **Uso:** `python tools/trazo_local_sweep.py run --config tools/configs/<sweep>.json --run-id <id>`. Para análisis reales se debe crear un trabajador/config que reciba los parámetros y escriba `metrics.json` con métrica de validación; el runner es genérico y no declara capacidad por sí mismo.
- **Límite:** el test ya observado en experimentos previos deja de ser confirmatorio para nuevas variantes; el informe lo advierte. No se ejecutó barrido sobre modelos reales en esta pasada ni se tocó T3/app.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
