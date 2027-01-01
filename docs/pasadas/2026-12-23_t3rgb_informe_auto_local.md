# Reporte de pasada — 2026-12-23 — T3-RGB: generador local de informe automático

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; utilidades de auditoría y documentación del motor, sin nueva estimación.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Si el análisis corre en local, automatiza también la revisión: un script debe leer/verificar los resultados locales y generar un documento con el análisis, en vez de revisarlo manualmente en tiempo real.»
- **Entrega verificable:** `tools/trazo_rgb_informe_local.py`; ejecutable desde CLI; genera `docs/INFORME_LOCAL_T3_RGB.md` y un índice JSON en `docs/references/motor_proporciones/t3_rgb_v2/informe_local/INFORME_LOCAL_T3_RGB.json`.
- **Prueba de aceptación (IA-1–IA-4):**
  - IA-1: leer los resultados locales R0,R0b,R0c,R2a,R2b,R1c-a/b1/b2,R1d,R1e-a/b2/b3 (y evaluación upscaled) desde sus JSON de validación; no hardcodear métricas numéricas de esos JSON (se extraen de campo).
  - IA-2: recalcular hashes de artefactos referenciados y detectar desalineación; comprobar SHA de T3 y que existe `measurement_fit=false` en BASELINE_MANIFEST; no ejecutar modelos pesados ni red.
  - IA-3: generar Markdown consolidado con tablas de puras cifras extraídas, dictamen por etapa, checks, limitaciones (fuga R1e-b1 invalidado,pose guiada por landmarks no suficiente, R1e-b2/b3 no demostrado, R3 bloqueado) y enlaces relativos; fecha UTC de generación; secciones de trazabilidad.
  - IA-4: salida determinista salvo timestamp, sin modificar evidencia fuente; script idempotente. No promedia tamaños ni afirma éxito; documenta automáticamente.
  Se exige4/4. Es una herramienta de گزارش/auditoría local, no cambia T3,app,banco,v1 ni estado de validación del motor.
- **Prueba en la app nativa:** no aplica; utilidad CLI de auditoría.
- **Método de medición de precisión:** no aplica; recopilación/hash/check de JSON.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4 de generación automática. **Reutiliza:** validaciones locales existentes. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] IA-1: el script lee14 validaciones locales (R0,R0b,R0c,R2a,R2b,R1c-a/b1/b2,R1d,R1e-a/b1/b2/b3,upscaled) y extrae sus métricas de los JSON, sin hardcodearlas. PASS.
- [x] IA-2: recalcula hashes de los14 artefactos referenciados→**14/14 OK**; SHA T3 correcto; lee `gates.measurement_fit=false` del BASELINE. PASS.
- [x] IA-3: genera `docs/INFORME_LOCAL_T3_RGB.md` con estado de base, tabla de etapas, cobertura R2, ratios R1c-b1/R1c-b2, grupos R1d, tablas R1e-a/b2/b3, evaluación upscaled, lectura consolidada,trazabilidad y reproducción. PASS.
- [x] IA-4: salida idempotente salvo timestamp UTC; sólo lectura de evidencia y escritura de informe/índice; no ejecuta modelos, no red, no promedio de tamaños ni cambios de estado. PASS.

Primera ejecución detectó dos bugs del propio generador (fila plana pasada a tabla y `measurement_fit` anidado en `gates`); se corrigieron y la ejecución final dio `INFORME_LOCAL_OK`, 14 etapas,14/14 hashes, T3 OK, `measurement_fit=false`.

## Resultado
- **IA CERRADO4/4.** `python tools/trazo_rgb_informe_local.py` regenera localmente el informe consolidado y su índice JSON sin modelos pesados ni red. La revisión de estado ya es reproducible por script; no requiere revisión manual en tiempo real.
- **Salida:** `docs/INFORME_LOCAL_T3_RGB.md` (≈9 KB) e `informe_local/INFORME_LOCAL_T3_RGB.json`. El informe enlaza las validado​ras y presenta dictámenes; no confunde PASA de auditoría con capacidad validada. R3 sigue bloqueado y T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
