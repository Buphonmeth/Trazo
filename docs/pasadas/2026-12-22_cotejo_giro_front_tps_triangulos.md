# Reporte de pasada — 2026-12-22 — cotejo 2D↔3D inicial con giro frontal: landmarks, TPS y deformación por triángulo

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 adaptación referenciada de T3; primera aplicación obligatoria §67.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «pues continua y usa el protocolo sin hacer trampa otra vez». Aplicar §67 con los datos existentes: cargar malla2D observada de `referencia_giro_3vistas · p1` (frontal de pie) y triángulos reales de T3 proyectados (§66); detectar landmarks RTMW en ambos; crear correspondencias semánticas reales por índice/nombre; estimar deformación 2D por triángulo (afín/TPS) y cobertura frente a la malla2D. No deformar T3 en 3D ni inventar correspondencias.
- **Entrega verificable:** `t3_landmarks_rtmw.json` sobre render checkpoint008; herramienta `tools/trazo_t3_reference_alignment.py` que carga landmarks, malla2D NPZ y anotaciones T3; alinea, mide y exporta CSV por triángulo/landmark + JSON + overlay bajo `docs/references/reference_adaptation/giro_front_t3_v01/`; estado de si la deformación es hipótesis2D y validación de IoU/cobertura. Sin modificar blend.
- **Prueba de aceptación (7 casos definidos antes de probar):** C1 puerta PASA y §65/§67 respetados. C2 detectar 23/23 landmarks T3 y tener 23/23 referencia; correspondencias por índice semántico, no por IDs de vértice. C3 exportar 23 pares con error afín por landmark y warp TPS evaluado; registrar que TPS interpola controles (residuo≈0) y que no es verdad3D. C4 evaluar todos los triángulos de T3 (16.308 front-facing in-frame; no 26.756 ocultos) y exportar razón de área, lados, orientación/flip, cobertura/inside ref. C5 medir IoU/cobertura antes y después de la deformación contra máscara/malla2D del panel; si no mejora, declarar resultado real y no venderlo como adaptación lograda. C6 overlay revisado; `geometry_changed=false`; no tocar checkpoint008/R6/R7. C7 snapshot/audit/tests pasan.
- **Método de medición de precisión:** RTMW Wholebody XL local en render900×1200 y referencia287×1024; 23 landmarks homólogos por índice/nombre; afín mínimo cuadrático + TPS con U(r)=r²log(r²); el TPS es hipótesis de deformación 2D inducida por landmarks. Máscara de referencia desde su `panel_1_mask.bmp`/malla2D; máscara de T3 rasterizando triángulos front-facing warped; distancia a vértices de malla2D por KDTree; sin z de referencia ni validación anatómica; R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** deja correspondencias y campo de deformación 2D auditables para el siguiente paso de inferencia 3D regularizada sobre T3; no candidato/producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa malla2D anotada y landmarks de la referencia frontal; no aplica marcas ni modifica malla. R7 0/368233.
- **Marcas 2D:** R7 0/368233, sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos, ≥90 % (7/7); un resultado cuantitativo desfavorable se reporta, no se oculta.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`COTEJO_2D_INICIAL_EJECUTADO / TPS_MEJORA_IOU .4195→.6171 / 13 FLIPS / HIPOTESIS_NO_APLICADA_3D` — 7/7 documentado; resultado no apto aún para deformar T3.

## Pedido literal

> «pues continua y usa el protocolo sin hacer trampa otra vez»

## Cambio único

- Generar correspondencias semánticas T3→referencia giro frontal y medir deformación 2D por triángulo; no aplicar aún al volumen3D.

## Resultado

## Resultado

- C1 PASA: puerta PASA; §65/§67 aplicados.
- C2 PASA: T3 landmarks RTMW 23/23 in_frame y referencia giro frontal23/23 válidos; correspondencias por índice/nombre semántico RTMW, no por IDs de vértice.
- C3 PASA: exportados 23 pares en `landmark_correspondences.csv`; afín global error medio**29.584px**, mediana27.377,p9565.266,máx68.695; por grupo: torso/cabeza media25.625, brazos48.914, piernas25.415; TPS interpola23 controles (residual numérico≈0), lo cual no es validación independiente.
- C4 PASA: evaluados16.308 triángulos T3 front-facing in-frame (de26.756 total) y exportado CSV por `TT`: razón de área, ratios de lados, cambio de ángulo, signo orientación, flip, dentro de máscara, distancia firmada y a vértice2D más cercano. Razón de área mediana .595 (p25 .316,p75 .670,p99 2.108,máx149.65); cambio angular abs mediano5.69°,p9537.03,máx80.25; **13 flips**,0 degenerados.
- C5 RESULTADO REAL: máscara T3 rasterizada vs máscara/malla2D de referencia: IoU afín .4195→TPS **.6171** (Δ+.1976); precisión .950→.993; recall .429→.620; interioridad de centroides .94015. El TPS acerca la proyección a la referencia, pero la deformación es fuerte y no se acepta aún como adaptación anatómica.
- C6 PASA: overlay `comparison_ref_affine_tps.png` y `overlay_ref_t3_tps_triangles.png` revisados; `geometry_changed=false`, checkpoint008 SHA intacto; no se aplicó nada al3D ni R6/R7.
- C7 PASA: docs/estado/ORDEN/AGENTS actualizados; snapshot50; STATE_AUDIT PASS19/19; test_core65; check_scope PASA. R6/R7 no validados,gates false.

