# Reporte de pasada — 2026-12-22 — banco de pruebas y corrección de landmarks en las ocho poses sin ropa

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 referencias/medición de landmarks; control de calidad de las referencias desnudas usadas solo para detalles anatómicos.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «entoncers continua con el protocolo». Construir el banco ausente de pruebas de landmarks en las8 poses sin ropa: medir aciertos/errores por landmark y por panel con transformaciones reproducibles, registrar fallos y proponer corrección. Las poses desnudas solo informan detalles anatómicos faltantes, no son plantilla3D.
- **Entrega verificable:** `tools/trazo_landmark_stress_tests.py`; por cada panel detecta RTMW en original(misma anotación existente) y en imagen espejo horizontal y en imagen rotada/escalada ligeramente; mapea predicciones de vuelta y calcula error por landmark; comprueba orden anatómico/simetría/máscara; exporta CSV por panel-landmark, JSON de éxito/error por grupo y panel, correcciones propuestas por consenso de 3 observaciones (`medoide`), overlay de revisión. No cambia las referencias originales; resultados en `docs/references/landmark_tests/nude_poses_v01/`.
- **Prueba de aceptación (7 casos):** C1 puerta PASA y datos de las8 poses identificados; C2 ejecutar transformaciones reales sobre cada imagen y detectar landmarks localmente; C3 registrar baseline+dos tests con errores por landmark, tolerancias fijadas antes (`tol_px=max(6,0.006*H_original)`), clasificar PASS/FAIL/UNAVAILABLE; C4 aplicar controles anatómicos básicos (orden vertical, simetría de pares, dentro de máscara, scores) y registrar violaciones; C5 registrar errores y proponer corrección por consenso para fallos recuperables: ≥2 observaciones válidas que coincidan dentro de tolerancia; si no hay consenso se marca NO_CORREGIDO; C6 overlay revisado y resumen honesto (estabilidad≠verdad); C7 docs/estado/ORDEN/AGENTS, snapshot/audit/tests pasan; no malla/UV/R6/R7 cambiados.
- **Método de medición de precisión:** RTMW Wholebody XL local offline sobre las imágenes admitidas1081×1920/920×1371 de las8 poses sin ropa; transformación T_flip x'=W−1−x; T_affine rotación+2.5°,escala0.94 sobre centro y mapa inverso afín exacto; umbral de landmark válido del plan existente score≥0.55/in_frame; tolerancia `tol=max(6px,0.006*H)`; error=distancia euclídea entre predicciones en píxeles de la imagen original; consenso=medoide de predicciones válidas con distancia mutua≤tol. No es verdad ground-truth ni valida R1–R6/R7; R7 0/368233,measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** banco de calidad reutilizable para detectar landmarks inestables en las referencias admitidas y corregirlos antes de usar correspondencias para adaptar T3; no candidato/producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa8 imágenes de referencia no canónicas a3D y sus landmarks RTMW/máscaras ya admitidos; no aplica texturas ni R7. Inventario R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos, ≥90 % (7/7). El porcentaje de landmarks estables es un resultado a reportar, no se fuerza.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BANCO_EJECUTADO / 72 PASS 58 FAIL 54 UNAVAILABLE / 37 CORRECCIONES PROPUESTAS / NO VERDAD ANATOMICA` — 7/7 documentado; sin tocar la malla.

## Pedido literal

> «entoncers continua con el protocolo»

## Cambio único

- Construir y ejecutar las pruebas de landmarks en las8 poses sin ropa y registrar aciertos/errores/correcciones propuestas.

## Resultado

## Resultado

- C1 PASA: puerta PASA; ocho paneles sin ropa identificados con medidas existentes (184 observaciones de landmarks=8×23).
- C2 PASA: RTMW local ejecutado de nuevo sobre espejo horizontal y rotación+2.5°escala0.94 por cada panel; imágenes transformadas en `build/landmark_tests/nude_poses_v01/`, predicciones crudas guardadas.
- C3 PASA con corrección de test: primer intento comparó índices de espejo sin permutar izquierda/derecha y dio errores~300px (PASS8/130); se diagnosticó que RTMW intercambia índices anatómicos en espejo. Se aplicó permutación esperada 1↔2,3↔4,…,21↔22 y se relanzó. Resultado final: baseline válido130, PASS72,FAIL58,UNAVAILABLE54; pass_rate.5538. Error espejo (n122) mediana6.365px,p9542.245,máx409.971; afín (n130) mediana6.132,p9537.472,máx52.249. La comparación de espejo inicial inválida no se usa como métrica de landmarks.
- C4 PASA: controles registrados por panel: orden vertical violado en pose01(cadera→rodilla_12_14) y pose07(rodilla→tobillo13_15,14_16);2 landmarks fuera de máscara en pose07(17,18) por perfil/oclusión; simetría dy de hombros/caderas registrada por panel. No se borran flags.
- C5 PASA: de58 FAIL se propusieron37 correcciones `CORRECCION_PROPUESTA_CONSENSO_MEDOIDE` (≥2 observaciones válidas coincidentes≤tol; promedio del cluster) y21 quedan `NO_CORREGIDO_SIN_ACUERDO`. Son propuestas, no verdad ni aplicadas a malla.
- C6 PASA: overlay contact sheet8 revisado (verdePASS, rojoFAIL, azul propuesta). Peores: caderas ind11 y12 0/8PASS; se observa fiabilidad menor en pelvis/piernas, puntos faciales0–3 y hombro izq5 con8/8. Estabilidad geométrica≠verdad anatómica.
- C7 PASA: docs/estado/ORDEN/AGENTS y snapshot/audit actualizados; test_core65; check_scope PASA; geometry_changed=false; R6/R7 no validados,gates false.

