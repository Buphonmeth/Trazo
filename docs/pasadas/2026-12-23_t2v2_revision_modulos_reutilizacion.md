# Reporte de pasada — 2026-12-23 — Revisión de módulos existentes para T2 v2

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — apoyo al T2 v2 en diseño: revisar los módulos existentes de medición/corroboración y detectar piezas reutilizables sin alterar el estándar ni la app.
- **Fase del PLAN_PRODUCTO:** `0`.
- **Historia de usuario / objetivo:** «Revisa los módulos que ya están en Trazo porque el objetivo incluía corregir y corroborar mediciones con distintas metodologías; puede haber piezas útiles para el estimador sin perder de vista el estándar actual de la aplicación.»
- **Entrega verificable:** informe `docs/references/motor_proporciones/REVISION_MODULOS_REUTILIZABLES_T2V2.md` con inventario, hallazgos, clasificación REUTILIZAR/ADAPTAR/METODOLOGÍA/NO USAR, pruebas de humo y enlace a evidencias. Actualización del panel de progreso/estado. No se modifica código ni datos del proyecto en esta pasada.
- **Prueba de aceptación (definida antes):** M1 inventario de los186 scripts de `tools/` agrupado por función; M2 prueba real de `trazo_fit.detect_landmarks` sobre3 vistas del nuevo banco; M3 `trazo_coordinate_contract self-test` PASS; M4 cifras de corroboración histórica verificadas contra sus registros (no solo recordadas); M5 cada candidato tiene decisión y justificación frente a C1–C7; M6 integridad de T3/banco/observaciones y estado documentado. Se exige6/6.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica: revisión de módulos de núcleo y documentación, sin cambio de UI ni capacidad de usuario nueva.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 sigue activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6 M1–M6.
- **Herramientas existentes que reutilizo:** `trazo_fit.py`, `trazo_consensus.py`, `trazo_landmark_consensus_refine.py`, `trazo_landmark_quality_filter.py`, `trazo_coordinate_contract.py`, `trazo_measurement_audit_postfix.py`, `trazo_geometry_fit.py`, `trazo_video_motion_audit.py`, `trazo_multiview_calibrate.py`, `blender_t3_triangle_annotations.py`, observaciones v2, banco v1.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta revisión. La línea anatómica congelada no se reabre.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; los candidatos se evaluarán en pasos posteriores de T2 v2.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2: revisión de módulos existentes; T2 v1 cerrado como prototipo insuficiente; Paso 1 observaciones completado.

## Pedido literal del usuario

> revisa los modulos que estan en el espacio de trabajo de trazo porque dentro de los objetivos que teniamos planteados era corregir y corroborar con difererntes metodologias las mediciones, ouede ser que encuentres algo utilsin perder vista de el standard actual de la aplicacion

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** identificación de piezas reutilizables para C1 (landmarks semánticos, retícula interna), C4 (incertidumbre/corroboración) y C6 (auditoría de métricas), sin adoptar resultados rechazados ni reabrir líneas congeladas.
- **Opciones presentadas:** no es nueva funcionalidad de app; es trabajo de revisión acotado al T2 v2.

## Punto de partida

- **Fase, capa y archivos afectados:** solo nuevo informe y actualización documental; script y datos intactos.
- **Estado en `docs/ESTADO_ACTUAL.md`:** Pasos0–1 completados; siguiente objetivo alineado y arquitectura nueva; T2 v1 y línea anatómica no se tocan.
- **Bloqueo que se evita:** reutilizar módulos antiguos con resultados rechazados como si fueran verdad, o descartar métodos de auditoría/consenso que sí pueden servir al estándar de corroboración.

## Cambio único

- **Qué se cambia:** solo documentación de revisión (informe y estado/progreso); no se cambian scripts ni umbrales.
- **Qué no se toca:** app, T3, banco, observaciones, estimador v1, línea congelada. Las pruebas de humo usan archivos temporales en `build/` que se eliminan; no persisten cambios en activos.
- **Parámetros/valores concretos:** búsqueda en `trazo/tools` (186 scripts), lectura de módulos clave y registros, prueba RTMW local sobre tres vistas `S00_base__az000`, `S02_caderas_llenas__az000`, `S00_base__az090` compuestas temporalmente sobre fondo neutro para el detector; self-test del contrato de coordenadas.
- **Copia de seguridad/rollback:** no aplica cambio de activo; reversión documental simple.

## Verificación

- [x] **M1 — inventario:** `tools/` contiene **186 scripts**; se agruparon por propósito (9 motor v2,28 medición/auditoría,10 estructura,18 pose/vídeo,37 anatomía heredada,5 referencias,9 render/app,70 otros/legado) y se leyó el código/registros de los candidatos relevantes. PASS.
- [x] **M2 — RTMW local sobre banco nuevo:** `trazo_fit.detect_landmarks` devolvió `available=true`, **23/23 puntos score≥0,5 e in_frame** en cada una de las3 vistas de humo (`S00_base__az000`, `S02_caderas_llenas__az000`, `S00_base__az090`) compuestas temporalmente sobre fondo neutro. PASS; no se probaron aún las72, no se integra todavía al estimador.
- [x] **M3 — guardia de coordenadas:** `python tools/trazo_coordinate_contract.py self-test` → **PASS3/3**: xy-only rechazado como3D, xyz aceptado, vacío rechazado. PASS.
- [x] **M4 — corroboración histórica verificada:** TrazoConsensus aceptó1 de13 variantes (`height_bias_LOO`); MAE1,1333→0,6420px y exactitud99,1909→99,5416 % solo sobre phantom; `dense` no se cuenta como estimador independiente. El refinamiento de landmarks pasó54,6→60,0 % (71→78 de130) y **no se aceptó**. Auditoría de medición:5 hallazgos, reauditoría6/6. `trazo_geometry_fit` fue RECHAZADO por caída de IoU. PASS.
- [x] **M5 — clasificación:** REUTILIZAR directamente `trazo_fit.detect_landmarks`, `compare_landmarks`, `trazo_coordinate_contract`; ADAPTAR métodos de `trazo_consensus`, auditorías, quality filter y anotaciones de triángulos; USAR SOLO COMO PRECEDENTE/WARNING geometry_fit, landmark consensus, inverse check y video_motion_audit; NO USAR como verdad multiview_calibrate, TPS/referencias rechazadas ni wireframes2D. PASS.
- [x] **M6 — estándar e integridad:** no se modificó T3, banco, observaciones, app ni v1; T2 v1 sigue NO SUFICIENTE4/6, C1 observaciones sigue parcial; toda pieza se clasifica frente a C1–C7. PASS.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado un informe de revisión con tres piezas de reutilización directa y varios métodos adaptables; **no se incorporaron aún al pipeline ni se modificó código de producción**. Queda pendiente añadir landmarks semánticos RTMW a `observaciones_v2`, adaptar aristas visibles y después atacar objetivo/arquitectura.
- **Porcentaje de éxito medido:** **6/6 M1–M6 = 100 %** de la revisión; no es un éxito de capacidad del estimador, que sigue pendiente de v2.
- **Decisión:** se aprovecha `trazo_fit.detect_landmarks` como fuente local para C1 semántico; se adaptan ideas de corroboración con fuentes independientes y se evita reutilizar resultados rechazados o calibraciones in-sample como verdad. El estándar actual no cambia.
- **Siguiente paso:** incorporar los landmarks RTMW con score a las observaciones v2 (72 vistas, carga única del modelo) y evaluar su estabilidad; después continuar con objetivo alineado y arquitectura.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2, Fase0: reutilización para un estimador de proporciones mejor.
- **Activo reutilizable o capacidad de usuario que queda disponible:** informe de reutilización y evidencia de detector RTMW local + guardia de coordenadas; no es capacidad de usuario final ni cambia el veredicto del estimador.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se contrasta con el estándar actual y se separa lo útil de lo rechazado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
