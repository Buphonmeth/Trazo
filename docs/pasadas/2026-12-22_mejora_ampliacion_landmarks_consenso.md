# Reporte de pasada — 2026-12-22 — mejora y ampliación de landmarks: consenso, validación holdout y areolas en poses sin ropa

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 referencias/medición; control de calidad y ampliación del catálogo de landmarks.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «entonces mejora y amplia la cantidad de los landmarks registralos y vuelve a medir siguiendo el protocolo». Tras72/130 PASS y58 FAIL, construir set propuesto por consenso de detecciones original+espejo+rot/escala; validarlo contra transformaciones nuevas holdout no usadas en la corrección; recuperar los ausentes si hay acuerdo; registrar además16 landmarks anatómicos de areola existentes en8 poses sin ropa. No afirmar verdad anatómica ni aplicar a malla.
- **Entrega verificable:** `tools/trazo_landmark_consensus_refine.py` lee predicciones §67.7, forma medoide de consenso con tolerancia por pose, exporta `nude_poses_v01_refined/landmark_refined_registry.csv` y `areola_landmarks.csv`; ejecuta dos transformaciones holdout nuevas (rotación−2°/escala.90; espejo+rot+3°/escala1.03) con RTMW local, mapea de vuelta y mide PASS/FAIL/UNAVAILABLE del set baseline vs refinado y recuperados. Salida JSON/CSV + overlay.
- **Prueba de aceptación (7 casos):** C1 puerta PASA; C2 generar consenso≥2 observaciones≤tol por landmark y distinguir CONSENSO/NO_CONSENSO/RECUPERADO/UNAVAILABLE; C3 ampliar registro con16 areolas existentes identificadas por pose/lado/fuente/confianza sin inventar homólogos3D; C4 ejecutar2 holdouts nuevos distintos de los usados en consenso y medir estabilidad por landmark/panel antes y después; C5 comparar PASS rate baseline vs refinado y recuperados; aceptar mejora solo si sube pass rate o recupera puntos con acuerdo holdout, sin ocultar caídas; C6 registrar propuestas no aplicadas, overlay revisado y estado/AGENTS/protocolo; C7 snapshot/audit/tests pasan,sin tocar malla/R6/R7.
- **Método de medición de precisión:** RTMW Wholebody XL local offline; transformación holdoutA rotación−2.0°/escala.90; holdoutB flip horizontal+rotación+3.0°/escala1.03; mapeo inverso afín/espejo con permutación anatómica izquierda-derecha(1↔2,…,21↔22); válido score≥.55/in_frame; tol=max(6px,.006·H). Consenso=medoide/average de observaciones original+flip+afín §67.7 dentro de tol. PASS holdout si ambas predicciones mapeadas válidas y error≤tol. Son pruebas de estabilidad, no ground-truth anatómica. R6/R7 no validados; R7 0/368233;measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** catálogo de landmarks más fiable/amplio para correspondencias y adaptación T3; set refinado candidato a revisión, no aplicado.
- **Usa relieve/hull/marcas de las referencias o no:** usa las8 poses sin ropa solo para landmarks/detalles anatómicos faltantes y sus mediciones de areola existentes; no textura/plantilla3D. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**7 casos,≥90%(7/7); mejoras de landmarks se reportan cuantitativamente aunque no alcancen90%.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONSENSO_109 / HOLDOUT .5462→.6000 (+5.38pp) / +16 AREOLAS / 0 RECUPERADOS / NO APLICADO A MALLA` — 7/7 documentado.

## Pedido literal

> «entonces mejora y amplia la cantidad de los landmarks registralos y vuelve a medir siguiendo el protocolo»

## Cambio único

- Proponer landmarks refinados por consenso, añadir areolas existentes y medirlos con holdout independiente.

## Resultado

## Resultado

- C1 PASA: puerta PASA.
- C2 PASA: ensemble original+espejo+afín §67.7 clusterizado dentro de tolerancia. Resultado:109 `CONSENSO` propuestos de130 baseline válidos;21 `SIN_CONSENSO_MANTIENE_BASELINE`;0 `RECUPERADO_PROPUESTO`;54 siguenUNAVAILABLE.
- C3 PASA: registro ampliado con16 landmarks de areola existentes (`AR001…AR016`) de8 poses, dos por pose, `areola_A_menor_x`/`areola_B_mayor_x`, fuente `breast_separation_reference_metrics.json`,confianza media-aproximada, estado `REGISTRADO_ANATOMICO_APROXIMADO / NO_TEST_HOLDOUT_RTMW / TARGET_ANATOMICO`. No se inventaron homólogos3D.
- C4 PASA: ejecutadas dos holdouts nuevas no usadas en consenso: A rot−2°/escala.90; B espejo+rot+3°/escala1.03; RTMW local; mapeo inverso y permutación espejo. Se guardan predicciones crudas. Se corrigió un resumen interno (`by_set` baseline usaba coincidentemente el estado refinado) y se recalculó: baseline holdout71/130 vs refinado78/130.
- C5 PASA con mejora moderada: baseline71/130(**.5462**)→refinado78/130(**.6000**),Δ+5.38pp. Subconjunto consenso78/109(.7156); sin consenso0/21 PASS; recuperados0. La mejora no alcanza el umbral≥90% ni permite llamar validados a los landmarks.
- C6 PASA: overlay revisado (verde refinado pasa holdout, rojo no); registry184 filas+areola16; `accepted_for_application=false`; ninguna propuesta fue aplicada a la malla ni a T3.
- C7 PASA: protocolo §67.8,AGENTS/estado/ORDEN,snapshot/audit; primera llamada a test_core.exe devolvió código anómalo−1073740940 sin salida útil; relanzado aislado dio exit0 y65OK (no reproducido; se registra la incidencia). geometry_changed=false; checkpoint008 intacto; R6/R7 no validados,gates false.

