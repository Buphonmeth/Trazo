# Reporte de pasada — 2026-12-23 — Auditoría de infraestructura local (barridos e informe)

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; auditoría y endurecimiento de las utilidades locales recién creadas, sin nueva estimación anatómica.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Revisa que el lanzador de barridos y el generador del informe consolidado estén al nivel del proyecto: trazabilidad, reanudación segura, sin fuga de test, sin aceptar validaciones inconsistentes y con autopruebas de regresión.»
- **Entrega verificable:** correcciones en `tools/trazo_local_sweep.py` y `tools/trazo_rgb_informe_local.py`; `tools/test_local_infra_t3rgb.py`; regeneración de las autopruebas y del informe local; documentación de hallazgos.
- **Prueba de aceptación (AI-1–AI-6):**
  - AI-1: revisar código y reproducir fallos potenciales de reanudación/mezcla de configuraciones, fuga de métricas de test en trials no finales y consistencia de checks del informe.
  - AI-2: el lanzador guarda `config_sha256` y se niega a reanudar una carpeta con configuración distinta o resultado/metrics manipulados; trials `completed` sólo se reutilizan si coinciden config y hash de metrics.
  - AI-3: en trials normales, cualquier métrica con nombre que contenga `test`/`heldout` se considera violación de protocolo y no puede rankear; sólo `final_eval` puede contener test; ranking por test sigue bloqueado salvo `exploratory_only`.
  - AI-4: el informe recalcula consistencia `checks`/`checks_passed`/resultado; exige `measurement_fit=false`; si hay inconsistencia/hash roto devuelve fallo; incluye inventario de sweeps locales y hashes de las herramientas de infraestructura.
  - AI-5: pruebas de regresión locales: config correcta pasa; reanudación normal reutiliza completados; config distinta `--resume-dir` se rechaza; métrica test en trial normal se marca violación; checks falsos en validación se detectan; todas sin red/modelos.
  - AI-6: regenerar selftest e informe, hashes14/14,T3 correcto,`measurement_fit=false`; no se toca T3/app/banco/v1 ni se declara capacidad nueva.
  Se exige6/6. La auditoría busca defectos reales y no debe cerrar con un simple "parece bien".
- **Prueba en la app nativa:** no aplica; infraestructura local CLI.
- **Método de medición de precisión:** no aplica; pruebas de software y consistencia documental.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 tras correcciones. **Reutiliza:** runners/autoprueba/informe existentes. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Hallazgos iniciales de la revisión
- `run_trial` reutilizaba `result.json` completed sin comprobar que la config del run fuese la misma ni el hash de `metrics.json`; `--resume-dir` podía mezclar configuraciones.
- Un trabajador podía escribir `test_score` en el `metrics.json` de todos los trials; el runner sólo evitaba rankear por test, pero conservaba esas métricas en `SWEEP_INDEX.json`.
- El generador del informe confiaba en `checks_passed/result` sin recalcular coherencia con el diccionario `checks`; `measurement_fit` se leía pero no afectaba al código de salida; no listaba los barridos locales generados.
- Faltaban pruebas de regresión automatizadas para esos casos.

## Verificación
- [x] AI-1: revisados `trazo_local_sweep.py` e `trazo_rgb_informe_local.py`; se confirmaron los cuatro grupos de defectos listados arriba (reanudación sin huella, fuga de test en metrics no finales, consistencia no recalculada, sin inventario de sweeps). PASS.
- [x] AI-2: el runner escribe `run_meta.json` con `config_sha256` y `planned_count`; `--resume-dir` rechaza config/planned distintos; cada resultado completed guarda config/sha de metrics y sólo se reutiliza si coinciden. Tamper de metrics y config distinta levantan `RuntimeError`; config distinta por CLI sale con `RESUME_RECHAZADO`. PASS.
- [x] AI-3: `test_like_keys` recorre métricas; cualquier clave test/heldout en un trial normal cambia estado a `protocol_violation` y no rankea; ranking por test sigue rechazado salvo exploratory_only. PASS.
- [x] AI-4: el generador recalcula `validation_consistent`; salida distinta de0 si T3/hash/consistencia fallan o `measurement_fit!=False`; imprime sweeps registrados/hashes de herramientas en Markdown/JSON. PASS.
- [x] AI-5: `python tools/test_local_infra_t3rgb.py`→**6/6 OK** (guarda ranking test,reuse/tamper/config mismatch,test leak,resume dir,consistencia informe,determinismo). PASS.
- [x] AI-6: nueva autoprueba endurecida `selftest_hardened_20261223`:6 trials(4 completed,2 failed),finalista t0004,test final0,00046608,`ACEPTA_CRITERIO_CONFIGURADO` sólo sintético. Informe regenerado:14/14 hashes,`all_validations_consistent=true`,T3 OK,`measurement_fit=false`. PASS.

**Correcciones aplicadas:** `run_meta.json`, hashes de config/metrics en resultados y reanudación verificada; `protocol_violation` para métricas test en trials normales; `not_run` para trials no ejecutados por max_trials/budget; reporte v2 `SWEEP_INDEX`; informe local con validación de consistencia, guard de `measurement_fit`, inventario de sweeps y hashes de herramientas;6 pruebas de regresión. 

**Límite honesto:** el runner puede detectar métricas de test escritas por el trabajador, pero no puede impedir que un trabajador evalúe test internamente y no lo registre; el código de cada trabajador debe auditarse o firmarse. Esta infraestructura no convierte un barrido sintético en evidencia anatómica ni autoriza a usar test para seleccionar variantes.

## Resultado
- **Auditoría y endurecimiento CERRADO6/6.** Infraestructura al nivel operativo del proyecto: reanudación con huella, presupuesto/fallos registrados, guard de fuga de test en métricas, informe que recalcula consistencia y falla si T3/guards se desalinean, pruebas de regresión locales.
- **Evidencia nueva:** `docs/references/motor_proporciones/t3_rgb_v2/sweeps/selftest_quadratic/selftest_hardened_20261223/SWEEP_REPORT.md`; informe actualizado `docs/INFORME_LOCAL_T3_RGB.md`; tests `tools/test_local_infra_t3rgb.py`6/6. No se ejecutaron modelos reales ni se tocó T3/app/banco/v1.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
