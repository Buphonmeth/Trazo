# Reporte de pasada — 2026-12-22 — corrección de evaluación de landmarks con cuerpo incompleto / encuadre

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 referencias/medición; corrección del banco de landmarks y del criterio de éxito.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «debe tomar en cuenta que en las fotos puede salir el cuerpo incompleto asi que corrige con eso en mente y arreglalo y registralo siguiendo el protocolo». Corregir el banco §67.7/§67.8 para que ausencia de un landmark por encuadre/oclusión no sea error del detector: calcular la aplicabilidad transformando la posición baseline válida; si cae fuera de imagen o fuera de máscara → NOT_EVALUABLE_POR_ENCUADRE. Reevaluar los raw predictions ya guardados (sin nuevas detecciones) y registrar tasas corregidas baseline vs refinado por consenso.
- **Entrega verificable:** `tools/trazo_landmark_visibility_eval.py` lee CSV/raw/holdout de §67.7–§67.8, matrices de transformación y máscaras; produce `docs/references/landmark_tests/nude_poses_v01_visibility_v02/` con CSV por landmark con estado de aplicabilidad y errores, JSON resumen baseline/refinado bajo la nueva regla, y overlay actualizado. No modifica coordenadas ni imágenes originales; no aplica a malla.
- **Prueba de aceptación (7 casos):** C1 puerta PASA; C2 toda prueba transformada tiene aplicabilidad calculada desde baseline válido y encuadre/máscara; C3 casos fuera de imagen/máscara = NOT_EVALUABLE y no cuentan en denominador de fallo; C4 registrar por test cuántos PASS/FAIL_ERROR/FAIL_SIN_PREDICCION/NO_EVALUABLE y reportar cómo cambian las tasas anteriores; C5 reevaluar baseline vs refinado sobre holdouts nuevos con la misma aplicabilidad y reportar Δ; no usar denominador inflado; C6 actualizar protocolo/AGENTS/estado/reportes y no declarar verdad anatómica ni aplicar a malla; C7 snapshot/audit/tests pasan.
- **Método de medición de precisión:** transformar baseline válido con T_flip(H) o T_affine(rot/escala registradas) y comprobar 0≤x<W,0≤y<H y máscara foreground transformada; test aplicable solo si el punto esperado está visible. Predicción mapeada inválida en punto aplicable = FAIL_SIN_PREDICCION; error>tol=FAIL_ERROR; ≤tol=PASS. Holdouts nuevos A rot−2°/escala.90 y B flip+rot+3°/escala1.03 reconstruidos desde la config registrada en §67.8. Validación de estabilidad geométrica, no verdad anatómica; R6/R7 no validados,R7 0/368233,measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** estados de disponibilidad de landmarks por pose para no exigir puntos ausentes en fotos con cuerpo incompleto; registro fiable para correspondencias futuras.
- **Usa relieve/hull/marcas de las referencias o no:** usa las8 poses sin ropa solo para landmarks/detalles anatómicos faltantes, no textura/plantilla3D. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**7 casos,≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`REEVALUADO_VISIBILITY_AWARE / 72 PASS 56 FAIL 2 NO_EVALUABLE (banco) / HOLDOUT 128 EVALUABLES: 71→78 (.5547→.6094) / SIN CAMBIOS DE MALLA` — 7/7 documentado.

## Pedido literal

> «debe tomar en cuenta que en las fotos puede salir el cuerpo incompleto asi que corrige con eso en mente y arreglalo y registralo siguiendo el protocolo»

## Cambio único

- Hacer visibility-aware el banco y la validación holdout; reevaluar y registrar.

## Resultado

## Resultado

- C1 PASA: puerta PASA; no se ejecutó RTMW nuevo, se reevaluaron raw predictions ya guardadas.
- C2 PASA: para cada baseline válido se transformó su coordenada con T_flip/T_affine registradas y se comprobó bounds+foreground en máscara transformada; misma regla en holdouts A/B. `trazo_landmark_visibility_eval.py`.
- C3 PASA: aplicable solo si el punto esperado cae dentro de imagen y máscara transformada; si no, `NOT_EVALUABLE_ENCUADRE`. No se exige predicción ni se cuenta FAIL.
- C4: banco original: PASS72 se mantiene; FAIL58→**56**;2 pruebas en pose07 pasan a `NOT_EVALUABLE_ENCUADRE` (flip_not_evaluable2,affine_not_evaluable2; mismos landmarks);UNAVAILABLE54. Tasa nueva72/130=.5538 (no cambia PASS, cambia la lectura de2 fallos).
- C5: holdout nuevos: baseline válido130, evaluables128, no evaluables por encuadre2 (pose07). Baseline PASS**71/128(.5547)** vs refinado **78/128(.6094)**,Δ**+5.47pp**;FAIL baseline57 vs refinado50. La tasa anterior71→78/130 (.5462→.6000) queda como referencia histórica; la correcta con cuerpo incompleto es sobre128 evaluables.
- C6 PASA: `docs/references/landmark_tests/nude_poses_v01_visibility_v02/` con `visibility_aware_summary.json`, `landmark_visibility_stress.csv`, `landmark_visibility_holdout.csv`, `visibility_aware_overlay.png` revisado; protocolo §67.9/AGENTS/estado/ORDEN. Sigue estabilidad geométrica,NO verdad anatómica; `accepted_for_application=false`, no aplicado a malla.
- C7 PASA: snapshot/audit y test_core; geometry_changed=false; checkpoint008 intacto; R6/R7 no validados,gates false.

