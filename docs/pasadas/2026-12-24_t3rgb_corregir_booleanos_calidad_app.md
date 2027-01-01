# Reporte de pasada — 2026-12-24 — T3-RGB: corregir booleanos de perfección en la app

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; hacer que la app use **confianza graduada** en lugar de bloquear por booleanos de calidad.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «Corrígelo revisando toda la aplicación por booleanos que hagan lo mismo»: evitar que la app exija perfección y que convierta umbrales de calidad en aceptado/rechazado o bloqueado/desbloqueado.
- **Entrega verificable:** `tools/trazo_calidad_pose.py`; `trazo_laboratorio_acciones.py` deja de bloquear por CP2 y escribe calidad graduada; `trazo_ui_status.py` y las pantallas de Inicio/Resumen/Laboratorio/T3-RGB muestran confianza y recomendaciones graduadas; app recompilada y probada.
- **Prueba de aceptación (BC-1–BC-7):**
  - BC-1: auditar todos los `.c` de la app y el puente Python por campos/ramas `gate_passed`, `gate_ok`, `downstream_allowed`, `BLOQUEADO`, `measurement_fit`, `bloqueado`, `ok` usados para calidad; separar en el informe booleanos de integridad legítimos y gates de calidad a corregir.
  - BC-2: crear `trazo_calidad_pose.py`: a partir de las métricas de CP2 calcular un nivel `ALTA/MEDIA/BAJA/SIN_EVALUAR`, aspectos de referencia cumplidos (0–3), brechas numéricas y recomendación; no es una puerta que prohíba continuar.
  - BC-3: `pose_workflow07` y acciones CP2 terminan en `TERMINADO_OK` o `TERMINADO_CON_ADVERTENCIAS` con retorno 0 si la ejecución terminó; guardan `calidad_pose` y recomendación; no `BLOQUEADO_POR_CP2`, `gate_ok=false` como veto ni `puede_estimar_o_aplicar=false`.
  - BC-4: notificación de advertencia usa estado `ADVERTENCIA`, no `BLOQUEADO`; Laboratorio muestra nivel de calidad y métricas, no «gate superado/no superado».
  - BC-5: Inicio, Resumen, T3-RGB y los textos activos del menú sustituyen el lenguaje de bloqueo/perfecto por estado de desarrollo/confianza graduada; conservan avisos de no aprobado, no anatomic truth y no calibrated.
  - BC-6: ejecutar CP2 real otra vez: esperado `TERMINADO_CON_ADVERTENCIAS`, retorno 0, `t3rgb_pose_quality_level=BAJA`, brechas inferior/resto/IoU visibles; la acción no se impide.
  - BC-7: recompliar app, selftest OK, revisar preview; CUA real pendiente. T3 y los archivos científicos de validación no se borran ni se manipulan para simular aprobación.
  Se exige 7/7 técnicos; el clic CUA no se cuenta si no se hace.
- **Prueba en la app nativa:** selftest + preview de pantallas modificadas; clic real CUA pendiente.
- **Método de medición de precisión:** el nivel de calidad de pose se calcula de métricas ya medidas (error inferior/resto e IoU CP2); no cambia esos números ni la anatomía. Las métricas son orientativas, no una probabilidad calibrada.
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`; R7 0/368233. No se autoproclama aprobación; el cambio afecta a cómo se comunica y permite seguir con confianza graduada.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 técnicos; fallo crítico: volver a convertir el nivel de calidad en un veto total o borrar advertencias de integridad.
- **Herramientas existentes que reutilizo:** `CP2_METRICS.json`, `CP2_RIGID_BASELINE.json`, `trazo_laboratorio_acciones.py`, `trazo_ui_status.py`, `screens_modules.c`, `screens_home.c`, `menu.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** el motor/UI pasa de cadena de gates a informe de confianza que permite continuar en modo aproximado con reservas; el éxito útil pondera observación e inferencia.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> corrigelo revisando toda la aplicacion por booleanos que hagan lo mismo

## Qué se cambia

- Nuevo cálculo de calidad de pose por niveles con recomendación (no bloquea).
- El despachador y las notificaciones dejan de llamar «bloqueado» a un resultado aproximado.
- UI: lenguaje graduado y métricas en lugar de gate superado/no superado.
- Se revisan todos los `.c` de la app para detectar estos booleans; los checks de integridad (sha/archivo/guardado/aprobación explícita) se conservan.

## Qué no se toca

- T3, BODY2, datos de auditoría/equivalencia, pesos, solver y umbrales experimentales como evidencia. No se borra la puerta de aprobación del usuario.

## Verificación

- [x] BC-1: auditoría de booleanos en toda la app y puente Python. Se escanearon **50 `.c`** y los tres scripts del puente; quedaron **0 textos/ramas de veto de calidad en C**. Las 3 menciones restantes en Python son `gate_ok=None`/`downstream_allowed=None` para borrar campos antiguos, no para bloquear. Evidencia `forward_R1/auditoria_booleanos_R1/AUDITORIA_BOOLEANOS_APP.json` SHA `42e831a71110f26cd12a315e3d2315ff3f2c6974afa4c734f16a144f07c21e0e`. Se conservaron como booleanos legítimos los checks de integridad, ejecución, guardado/reopen y aprobación final del usuario.
- [x] BC-2: `tools/trazo_calidad_pose.py` (SHA `bc211b102755cafd4bf2815ec21b3a576c502f461264be545a13ccb99e764d45`) convierte las métricas CP2 en `ALTA/MEDIA/BAJA/SIN_EVALUAR`, con aspectos en referencia 0–3, brechas y recomendación. No bloquea; `modo_aproximado_permitido=true` siempre. Pose07 actual: **BAJA**, 0/3 referencias (inferior 9,785% vs ≤6; resto 17,894% vs ≤8; IoU 0,220067 vs ≥0,80).
- [x] BC-3: `pose_workflow07` real ejecutado completo: retorno **0**, `execution_ok=true`, `ok=true`, `outcome=TERMINADO_CON_ADVERTENCIAS`, `modo_aproximado_permitido=true`, `calidad_pose.nivel=BAJA`, sin `gate_ok`/`downstream_allowed`/`puede_estimar` como veto. Los 8 pasos devolvieron 0. Resultado en `laboratorio_R1/POSE_WORKFLOW_RESULT.json` SHA `ceb45328caad9ecc5ba4169c8418bbda91b319496bccf67856be5a50c6123256`. La acción individual `cp2_articulado` también devolvió 0 y `TERMINADO_CON_ADVERTENCIAS`.
- [x] BC-4: notificación `ADVERTENCIA`, `exit_code=0`, mensaje «Acción terminada; resultado aproximado con calidad limitada»; Laboratorio muestra estado `TERMINADO_CON_ADVERTENCIAS` y el mensaje con las tres métricas. Ya no aparece `BLOQUEADO_POR_CP2` ni «gate superado/no superado».
- [x] BC-5: textos corregidos en Inicio, Resumen, T3-RGB, Laboratorio, `screens_character.c` y menú. T3-RGB expone «PROXY_RECHAZADO_COMO_SUSTITUTO_BODY2 (referencia exploratoria, no medición BODY2)» y la línea inferior usa «DESARROLLO APROXIMADO». Se conserva «aprobación final pendiente» y las advertencias de no ser medición anatómica.
- [x] BC-5/6: UI pasa a **403 campos** con `t3rgb_pose_quality_level=BAJA`, `t3rgb_pose_quality_aspects=0`; ya no publica `t3rgb_pose_gate_passed`. Capturas actualizadas: `docs/media/ui/20261224_t3rgb_calidad_graduada.png` y `docs/media/ui/20261224_lab_calidad_graduada.png`; ambas revisadas.
- [x] BC-7: app recompilada: `dist/AvatarTrainingSuite.exe` 745 534 bytes, SHA `8ffafdb29588a81d22be9c61e2646e52c9159283d86823ffa0ead76961d661c1`; respaldo previo `build/AvatarTrainingSuite_pre_calidad_graduada_20261224.exe` SHA `a2dc0e7b…7054`. `build_win.py --selftest` OK, 54 fotogramas. Clic real CUA pendiente.

## Resultado y decisión

- **Porcentaje de éxito medido:** 7/7 técnicos = 100 %; clic real CUA pendiente y no contado.
- **Decisión:** la app ya no usa la perfección como interruptor. CP2 entrega un resultado **aproximado de calidad BAJA**, utilizable como hipótesis/visualización con recomendación de revisar pose; no bloquea el trabajo ni convierte el aprobado/rechazado en el único lenguaje. Los niveles ALTA/MEDIA/BAJA, las brechas métricas y la confianza ponderada orientan la siguiente acción.
- **Siguiente paso del PLAN_PRODUCTO:** aplicar el mismo criterio de confianza gradual a la medición BODY2 de las 5 secciones no confiables (marcarlas y buscar más certidumbre, no vetar el cuerpo completo); continuar hacia jacobiana/optimizador con las secciones más firmes y holdout. El activo T3 sigue NO APROBADO y los números no se presentan como precisión anatómica.

## Registro de alcance

- Capa `BASE_ANATOMICA`: calidad y comunicación del motor de medidas; no cambia la geometría ni valida el activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
