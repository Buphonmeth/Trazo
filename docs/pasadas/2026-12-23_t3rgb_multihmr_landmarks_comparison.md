# Reporte de pasada — 2026-12-23 — T3-RGB: comparación de articulaciones 2D Multi-HMR Anny vs landmarks RTMW

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; siguiente diagnóstico tras MHRP (`POSE_SILUETA_NO_SUFICIENTE`): comparar la pose 2D de Multi-HMR con los landmarks corporales RTMW observados en los mismos paneles originales de Raphael.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Sigue con el proyecto: la silueta estaba confundida por ropa; compara ahora las articulaciones de la pose Multi-HMR contra los landmarks RTMW de los mismos paneles para ver si la pose 2D es al menos aproximadamente coherente.»
- **Entrega verificable:** `tools/trazo_multihmr_landmarks_compare.py`; `t3_rgb_v2/multihmr_landmarks_R1/{MULTIHMR_LANDMARKS_COMPARE.json,VALIDACION_MHRL.json}`. Reutiliza `multihmr_raphael_predicciones.npz` y `landmarks_R0c`.
- **Prueba de aceptación (MHRL-1–MHRL-5):**
  - MHRL-1: mapear **12 articulaciones corporales** RTMW a huesos Anny: hombros5/6→upperarm01 L/R,codos7/8→lowerarm01 L/R,muñecas9/10→wrist L/R,caderas11/12→upperleg01 L/R,rodillas13/14→lowerleg01 L/R,tobillos15/16→foot L/R. Cara fuera.
  - MHRL-2: usar predicciones `j2d` de Multi-HMR existentes y landmarks RTMW133 existentes en frames originales0,48,68,88,paneles0–2;ninguna nueva inferencia. Convertir coordenadas Multi-HMR672→original640 (×640/672);ambas en píxeles de imagen640.
  - MHRL-3: por panel calcular error euclídeo de cada una de las12 articulaciones;reportar media,mediana,p95,máximo y error medio normalizado por altura del bbox RTMW23 observado. Reportar también error medio por articulación para detectar offsets sistemáticos.
  - MHRL-4: criterio preliminar predefinido `COHERENCIA_2D_PRELIMINAR` si **≥9/12 paneles** tienen error medio≤5 % de la altura observada;si no `NO_COHERENTE`. No se eliminan outliers ni se cambia umbral. Este es un cribado grueso de pose2D,no validación3D.
  - MHRL-5: límites/integridad: Multi-HMR predice centros de hueso y RTMW puntos de superficie;diferencias no equivalen a error3D;Raphael estilizado,vestido,pose variable;no se modifica T3/app/R3,no se usa como verdad para medir;licencia tratada por instrucción del usuario.
  Se exige5/5 de ejecución;capacidad condicional. Si el error es aceptable,permite usar Multi-HMR como inicialización de pose;no valida forma.
- **Prueba en la app nativa:** no aplica;diagnóstico local CLI.
- **Método de medición de precisión:** error euclídeo2D entre puntos correspondientes;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento;coherencia condicional. **Reutiliza:** salidas Multi-HMR previas,RTMW R0c. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] MHRL-1: mapeo de12 articulaciones corporales RTMW a huesos Anny;cara excluida. PASS.
- [x] MHRL-2: comparación sobre frames originales0,48,68,88 ×3 paneles,usando solo NPZ existentes;coordenadas Multi-HMR672→640. PASS.
- [x] MHRL-3: errores por panel/articulación calculados;144 distancias;finitas. PASS.
- [x] MHRL-4: **7/12 paneles** con error medio≤5 % altura;criterio exigía≥9/12 →`NO_COHERENTE`. PASS como reporte.
- [x] MHRL-5: límites de puntos de hueso vs superficie y de Raphael estilizado documentados;T3/app/R3 intactos. PASS.

Global: error euclídeo medio **25,0653 px**,mediano23,9019,p95 47,1519,máximo122,0375. Error medio normalizado por altura observada:media entre paneles **4,5953 %**. Por articulación,los menores son rodillas (16,58–17,48 px) y los mayores muñecas (27,10–33,07 px) y tobillos (30,48–30,99 px).

| Frame | Panel0 media% | Panel1 media% | Panel2 media% | Paneles que cumplen≤5 % |
|---:|---:|---:|---:|---:|
|0 |3,4379 |6,3388 |3,7033 |2/3 |
|48 |4,8513 |5,4285 |5,7643 |1/3 |
|68 |7,0382 |4,7865 |5,2944 |1/3 |
|88 |2,5000 |2,6180 |3,3826 |3/3 |

**Dictamen: `NO_COHERENTE`** por el criterio predefinido. La pose2D es aproximadamente plausible en varias vistas (especialmente espalda/frame88),pero no en suficientes paneles;los errores en muñecas/tobillos y casos como frame68 panel0 (máximo122 px) muestran que aún no es una inicialización fiable sin regularización/abstención. Parte del error es esperable por comparar orígenes de hueso con puntos de superficie RTMW,lo que refuerza que no debe interpretarse como validación3D.

## Resultado
- **MHRL PASA5/5 de ejecución; capacidad `NO_COHERENTE`.** Evidencia `t3_rgb_v2/multihmr_landmarks_R1/{MULTIHMR_LANDMARKS_COMPARE.json,VALIDACION_MHRL.json}`;SHA `cb8babcf…`.
- **Lectura:** Multi-HMR aporta una pose2D cercana en varias vistas,pero no supera el umbral de coherencia en9/12 paneles;no se usa como pose validada ni para T3. La vía de forma/pose real sigue bloqueada para R3;T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
