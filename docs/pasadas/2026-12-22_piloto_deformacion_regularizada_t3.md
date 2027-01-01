# Reporte de pasada — 2026-12-22 — piloto único de deformación regularizada de T3 con landmarks densos

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 adaptación referenciada §67 (piloto geométrico acotado).
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «has lo recomendo [lo recomendado]». Ejecutar UN piloto acotado: ajustar T3 con 23 landmarks RTMW refinados + 241 landmarks de contorno usando un campo TPS regularizado, midiendo orientación/área/IoU; si elimina flips y mejora la cobertura, aplicar el desplazamiento frontal 3D solo a los480 vértices editables de mama, conservando areola/resto, topología, UV1 y82 shape keys. Un candidato o rechazo, sin más iteraciones.
- **Entrega verificable:** `tools/trazo_regularized_pilot.py` evalúa λ de regularización sobre src/dst(T3→ref giro frontal) y elige un único campo; `tools/blender_apply_regularized_t3.py` aplica solo a editables si el campo pasa umbral y guarda copia nueva `build/sculpt_sessions/s01/checkpoint_012_piloto_regularizado.blend` (no sobrescribe). Luego medición real con `trazo_sculpt_session.py measure` sobre checkpoint012 (si existe) y comparación de protección/flips/IoU. Informe/bancos/overlay.
- **Prueba de aceptación (7 casos):** C1 puerta PASA; C2 construir un solo campo regularizado con landmarks existentes y registrar λ/train/holdout 2D; C3 criterio previo de candidato: **0 flips front-facing 3D/2D proyectado en la región deformada**, IoU máscara ≥TPS previo .6171 y mayor que afín .4195, razón de área mediana≥.75 y p99≤2.0; si no cumple → RECHAZAR y no crear candidato3D; C4 si cumple, aplicar solo a480 editables; areola/resto delta exactamente0, topología/UV/shape keys conservados, Deltas máximos por región registrados; C5 medir R4/R5/R6 real y render del candidato, reportar cambios sin presentarlo como validado; C6 comparar contra008/009 y cerrar sin más iteraciones; C7 docs/protocolo/estado/AGENTS/snapshot/audit/tests pasan y checkpoint008 intacto.
- **Método de medición de precisión:** 264 correspondencias2D (23 RTMW refinadas +241 contorno CL) sobre T3 original px900×1200→referencia giro287×1024; TPS regularizado λ explorado en grid fijo (no ajustar tras ver métricas de forma; mejor válido por criterio); error2D/reproyección, flips de triángulos reales T3 evaluados front-facing, IoU rasterizado vs máscara2D; aplicación3D frontal: dx/dz desde píxeles con escala ortofráfica de T3, dy=0; evaluación Blender headless, grupo editable y deltas por grupos originales; son mediciones proxy, no ground-truth anatómica; R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** candidato experimental único para decidir si la vía de landmarks densos merece continuarse; no candidato/producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa malla2D/contornos de referencia y T3; no aplicar marcas ni textura; poses sin ropa solo detalles anatómicos/landmarks. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**7 casos,≥90%(7/7); el criterio geométrico es binario y el fracaso se registra sin fabricar candidato.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PILOTO_RECHAZADO / NINGUN_LAMBDA_CUMPLE LOS CRITERIOS PREVIOS / SIN CANDIDATO / T3 SIN CAMBIOS` — límite duro de la vía TPS regularizado con estos datos.

## Pedido literal

> «has lo recomendo [lo recomendado]»

## Cambio único

- Probar un campo regularizado y, solo si cumple, generar un candidato experimental; no iterar tras el resultado.

## Resultado

## Resultado

- C1 PASA: puerta PASA; mapeo evaluado→original verificado único13.380/13.380,distancia máx7.2e-7m;310 vértices editables visibles de480,13.070 protegidos.
- C2 PASA: campo TPS con264 controles(23 RTMW+241 contorno); grid fijo14 valoresλ. Se registró evaluación en `regularized_pilot/regularized_lambda_grid.csv`,`regularized_field_choice.json`.
- C3 **NO CUMPLE → RECHAZO**: ningún λ logra simultáneamente0 flips, IoU≥.6171, área mediana≥.75,p99≤2.0. Mejor IoU .6746 conλ=1e-6 pero759 flips; λ=.01→59 flips,IoU.6705,área mediana.663,p99 2.242; λ=.5→9 flips,IoU.614,área.625; λ=50→6 flips,IoU.503,área.418,p99.539,residuo control mediano20.5px. El mejor diagnóstico esλ50 por mínimos flips, pero no cumple cobertura/área y NO se aplica.
- C4 **NO EJECUTADO**: al no pasar C3 no se editó T3;no se creó checkpoint012 ni se tocaron editables/protegidos.
- C5 **NO EJECUTADO**: sin candidato3D no hay R4/R5/R6 nuevos que medir; no se presenta candidato.
- C6 PASA: rechazo único registrado; se conserva008 equilibrio/009 mayorR6 experimental; no más iteraciones en esta pasada. Incidencia de evaluación: primera corrida rasterizó refxy en espacio equivocado (IoU~.10); detectado y corregido antes de decidir, se registra. También se comprobó que los IDs/deltas anotados corresponden a la malla evaluada; el mapeo al origen quedó acreditado pero no se usó porque no hay campo válido.
- C7 PASA: protocolo §67.10,AGENTS/estado/ORDEN,snapshot/audit,tests; checkpoint008 SHA intacto; geometry_changed=false; R6/R7 no validados,gates false. Recomendación: no insistir con TPS regularizado sobre estas correspondencias; hace falta mejor restricción de forma/contorno o un modelo3D de referencia real.

