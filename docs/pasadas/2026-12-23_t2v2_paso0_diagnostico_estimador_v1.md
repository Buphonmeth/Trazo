# Reporte de pasada — 2026-12-23 — T2 v2 Paso 0: diagnóstico del estimador v1

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2, Paso 0: diagnosticar el estimador v1 y auditar qué componentes cumplen los estándares actuales. No se implementa todavía una arquitectura nueva ni se mueve la malla.
- **Fase del PLAN_PRODUCTO:** `0` — diagnóstico del núcleo del motor bajo el plan aprobado y los requisitos T2 v2.
- **Historia de usuario / objetivo:** «Quiero saber exactamente por qué falló el estimador anterior, si fue falta de información o del optimizador, y qué partes de v1 son reutilizables conforme a los estándares actuales y cuáles no.»
- **Entrega verificable:** `tools/trazo_diagnose_t2_v1.py` (diagnóstico reproducible, solo lectura de resultados existentes), `docs/references/motor_proporciones/diagnostico_t2_v1/DIAGNOSTICO_T2_V1.json`, informe de hallazgos y matriz de cumplimiento de componentes, actualización del estado/progreso. No se modifica el estimador v1, el banco, T3 ni la app.
- **Prueba de aceptación (definida antes del diagnóstico):** D1 están los 6 casos v1 con parámetros estimados y verdad; D2 se comparan objetivos fit en raster ×4 y ×8 para base, verdad y estimado en los 6 estados; D3 se mide error por parámetro y error geométrico real ya validado; D4 cada fallo S02/S03 queda clasificado con evidencia numérica como brecha de optimización o de observabilidad del objetivo; D5 la matriz de componentes contra los estándares C1–C7 da estado y evidencia para cada uno; D6 documentación y hashes de base intactos. Se exigen 6/6. No se cambia ningún umbral del estimador.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica a este diagnóstico de núcleo; no hay UI ni capacidad de usuario nueva.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica. Se evalúan los registros sintéticos existentes con IoU de silueta y error geométrico ya medidos; no es validación R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 es activo de desarrollo **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **6/6 diagnósticos**. No se reabre el veredicto de suficiencia T2 v1 (sigue NO SUFICIENTE 4/6).
- **Herramientas existentes que reutilizo:** `ESTIMACIONES.json`, `RESULTADO_ESTIMADOR.json`, `VALIDACION_GEOMETRICA.json`, `morph_basis.npz`, `BASIS_MANIFEST.json`, banco `benchmark_v01`, `trazo_proportion_estimate.Problem` (solo para evaluar la función objetivo en puntos base/verdad/estimado, sin volver a optimizar ni usar verdad dentro de un ajuste).
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Solo resultados sintéticos v1 y T3 de desarrollo.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica todavía.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 Paso 0, diagnóstico en ejecución; T2 v1 sigue cerrado como prototipo insuficiente.

## Pedido literal del usuario

> Exactamente, busca que falló y ve que partes del estimador anterior cumplen con los estandares actuales y que no

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** diagnóstico que separa error de optimización de error de especificación del objetivo y audita componentes de v1 frente a los requisitos T2 v2 C1–C7.
- **Opciones presentadas:** no es una ampliación de app; es el Paso 0 ya definido en `ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`. No se abre otra arquitectura en esta pasada.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script de diagnóstico, resultados nuevos `diagnostico_t2_v1/`, reporte, estado/progreso. No se modifica el código v1 ni el banco.
- **Archivo base:** T3 SHA-256 `d2d1d05d…`; banco manifiesto SHA-256 `64eca90b…`; estimador `ESTIMACIONES.json` SHA-256 `c273b277…`; resultado graduado `RESULTADO_ESTIMADOR.json` SHA-256 `d027e357…` (prefijos).
- **Estado en `docs/ESTADO_ACTUAL.md`:** T2 v1 cerrado como prototipo no suficiente; línea T2 v2 activa en diagnóstico/diseño.
- **Bloqueo o intento anterior conocido que se evita:** no volver a ejecutar Powell ni cambiar umbrales; primero atribuir el fallo con evidencia.

## Cambio único

- **Qué se cambia:** se añade un diagnóstico reproducible y un informe de cumplimiento de componentes; se actualiza el estado/progreso. No se modifica el estimador v1 ni se implementa el v2.
- **Qué no se toca y por qué:** T3, app, banco y resultados originales intactos; no se re-optimiza ni se escribe en `estimador_v01/`.
- **Parámetros/valores concretos:** para cada estado S00–S05 se evalúa la misma función objetivo v1 (Powell, raster ×4) y la métrica fina ×8 en tres puntos: base, verdad sintética y estimado v1. Se calcula `IoU_fit(estimado)−IoU_fit(verdad)` y `IoU_fit(verdad)−IoU_fit(estimado)`; si verdad supera al estimado, existe al menos una solución mejor en la misma superficie de búsqueda (brecha de optimización). Si el estimado supera a la verdad en ×4 pero pierde en ×8, hay desalineación de la función objetivo. Se revisan además errores por parámetro y la tabla de cumplimiento C1–C7.
- **Copia de seguridad/rollback:** todo diagnóstico es de solo lectura sobre datos existentes; resultados nuevos en carpeta propia. No hay cambios de activos ni de app que revertir.

## Verificación

- [x] **D1 — casos y verdad disponibles:** los 6 estados de `ESTIMACIONES.json` se leyeron junto con su verdad sintética y su calificación ya emitida. PASS.
- [x] **D2 — objetivos comparados:** se evaluó la función de v1 en base, verdad y estimado para cada estado, en raster ×4 y ×8. La tabla está en `TABLA_OBJETIVOS.csv` y `DIAGNOSTICO_T2_V1.json`. PASS.
- [x] **D3 — errores por parámetro y geometría:** 72 celdas estado×control en `ERRORES_PARAMETROS.csv`; error geométrico real ya validado en `VALIDACION_GEOMETRICA.json`. PASS.
- [x] **D4 — clasificación de fallos:** S02 y S03 ambos tienen verdad con mejor objetivo v1 que el estimado (S02 +0,004860; S03 +0,000883 en IoU fit ×4). Es brecha de optimización respecto a la función v1, no ausencia de señal de silueta en esos estados. Además, los 4 aprobados muestran inversión ×4/×8: estimado supera a verdad en ×4 pero pierde en ×8. PASS.
- [x] **D5 — matriz de componentes C1–C7:** 16 componentes auditados; **7 CUMPLE, 3 PARCIAL, 6 NO CUMPLE**, con evidencia por componente en el JSON y el informe Markdown. PASS.
- [x] **D6 — integridad de base y documentación:** T3 y banco sin cambios; estado/progreso actualizados al cierre. PASS.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado un diagnóstico reproducible de v1 y una matriz de qué componentes cumplen los estándares T2 v2. **No se implementó una arquitectura nueva ni se modificó el estimador v1.** Queda pendiente diseñar/implementar T2 v2 usando este diagnóstico.
- **Porcentaje de éxito medido:** **6/6 diagnósticos D1–D6 = 100 %**; esto mide el diagnóstico, no la calidad del estimador. El veredicto de capacidad de T2 v1 sigue **4/6 NO SUFICIENTE**.
- **Decisión:** se confirma T2 v1 como prototipo/base fallida, no se pule. El siguiente diseño debe reemplazar objetivo ×4, observación de una sola silueta, búsqueda Powell limitada y ausencia de incertidumbre; conservar banco, cotejador, base de morphs, evaluación real, aislamiento de verdad y criterio predefinido.
- **Siguiente paso del PLAN_PRODUCTO:** T2 v2 — diseñar e implementar una arquitectura nueva a partir de los hallazgos y del corpus de confirmación separado. No se abre aún la Parte 4 (vídeo real).
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 Paso 0; diagnóstico del estimador del generador.
- **Activo reutilizable o capacidad de usuario que queda disponible:** diagnóstico reproducible (`tools/trazo_diagnose_t2_v1.py` y carpeta `diagnostico_t2_v1/`) y lista explícita de componentes reutilizables/no reutilizables. No es capacidad de usuario nueva; tampoco un estimador mejorado.
- **¿Se abandonó alguna parte necesaria del flujo?** No se abandona el estimador; se investiga el fallo antes de diseñar el v2.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
