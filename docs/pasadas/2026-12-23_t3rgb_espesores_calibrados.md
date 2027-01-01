# Reporte de pasada — 2026-12-23 — T3-RGB: calibración de correspondencia y espesores por parte

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; tras BODY1: corregir la baja cobertura de anchuras perpendiculares y comprobar la correspondencia de lados Sapiens2↔RTMW antes de usar estos espesores como objetivo de morphs.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa: mejora la correspondencia de lados/clases y landmarks para que las anchuras anatómicas de las8 referencias sin ropa tengan mejor cobertura; comprueba si de verdad el problema era el mapeo o la segmentación.»
- **Entrega verificable:** `tools/trazo_body_thickness_calibrated.py`; `t3_rgb_v2/espesores_cuerpo_R2/{ESPESORES_CUERPO_CALIBRADO.json,VALIDACION_BODY2.json,RESUMEN_ESPESORES_CALIBRADO.md}`. Usa las mismas8 predicciones Sapiens2 y landmarks de BODY1;no nuevos modelos.
- **Prueba de aceptación (BODY2-1–BODY2-5):**
  - BODY2-1: por cada clase de parte (upper/lower arm/leg L/R) comparar su centroide X con el punto medio del hueso RTMW esperado y con el lado opuesto;reportar aciertos de lado por parte/pose. No asumir que Sapiens2 y RTMW usan el mismo eje de lado.
  - BODY2-2: para cada máscara presente calcular su núcleo de espesor (`DT>=0.6*DT_max`); desde el punto medio del hueso esperado **saltar al píxel del núcleo más cercano**;medir el ancho perpendicular al hueso en ese punto y normalizarlo por sqrt(área Torso). Guardar distancia del salto relativa a sqrt(Torso).
  - BODY2-3: comparar cobertura y distribución con BODY1 (ancho en punto medio sin salto). Reportar cuántas partes pasan de sin medida a medida y cuáles siguen sin cubrir.
  - BODY2-4: resumen por parte con n/8,mediana,IQR,rango de ancho calibrado y de espesor máximo;marcar si side-match es correcta y si la anchura puede ser usada como observación candidata. No se aplican morphs.
  - BODY2-5: límites/integridad: sigue siendo2D/píxeles,posibles clases parciales/oclusión;mejor cobertura no equivale a verdad;no T3/app/R3;sin promediar como valor del sujeto.
  Se exige5/5 de ejecución; capacidad condicional. Si la cobertura no mejora sustancialmente,se documenta y se busca otra vía (depth/pointmap o modelo paramétrico).
- **Prueba en la app nativa:** no aplica;análisis local.
- **Método de medición de precisión:** cobertura y dispersión de espesores2D calibrados;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento. **Reutiliza:** mapas Sapiens2 SNU,landmarks wireframe,salida BODY1. **Referencias de la elfa:** no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] BODY2-1: comparados centroides X de cada clase Sapiens2 con el punto medio esperado y con el lado opuesto por pose. **38/39 partes presentes** coinciden con el lado esperado;la única discordancia es right_lower_leg en una pose. PASS.
- [x] BODY2-2: ancho perpendicular medido desde el píxel del núcleo (`DT≥0,6·DTmax`) más cercano al punto medio RTMW;distancia de salto guardada. PASS.
- [x] BODY2-3: comparada cobertura con BODY1. PASS.
- [x] BODY2-4: resumen por parte generado;sin aplicar morphs. PASS.
- [x] BODY2-5: integridad/límites2D;T3/app/R3 intactos. PASS.

### Cobertura antes → después y valores calibrados

| Parte | Presente | Lados OK | Ancho BODY1→BODY2 | Mediana normalizada | IQR | Rango |
|---|---:|---:|---:|---:|---|---|
| brazo superior L |8/8 |8/8 |0→**8** |0,1016 |— |0,0718–0,2032 |
| brazo superior R |8/8 |8/8 |1→**8** |0,1016 |— |0,0234–0,1829 |
| antebrazo L |7/8 |7/7 |4→**7** |0,1219 |— |0,0578–0,2024 |
| antebrazo R |7/8 |7/7 |3→**7** |0,0940 |— |0,0075–0,1627 |
| muslo L |8/8 |8/8 |6→**8** |0,5325 |— |0,3927–0,6227 |
| muslo R |8/8 |8/8 |5→**8** |0,4589 |— |0,2809–0,5933 |
| pierna L |3/8 |3/3 |1→**3** |0,4034 |— |0,3171–0,4235 |
| pierna R |6/8 |5/6 |1→**6** |0,0780 |— |0,0019–0,3694 |

La calibración **sí mejora la cobertura**: todas las partes presentes ganan medidas. BODY1 tenía 0+1+4+3+6+5+1+1=**21** mediciones; BODY2 tiene 8+8+7+7+8+8+3+6=**55**. El lado Sapiens2↔RTMW era mayoritariamente correcto; el problema principal era que el punto medio del hueso caía fuera de una máscara parcial. Saltar al núcleo recupera la mayor parte.

**Pero:** la dispersión sigue siendo grande (antebrazo R de0,0075 a0,1627;pierna R de0,0019 a0,3694). Las clases Sapiens2 pueden ser fragmentos o estar ocluidas;las8 poses no son vistas del mismo cuerpo. Por tanto estas55 mediciones son **observaciones candidatas por pose**,no objetivos de morphs validados todavía.

## Resultado
- **BODY2 PASA5/5 de ejecución.** Evidencia `t3_rgb_v2/espesores_cuerpo_R2/{ESPESORES_CUERPO_CALIBRADO.json,ESPESORES_CUERPO_CALIBRADO.npz,RESUMEN_ESPESORES_CALIBRADO.md,VALIDACION_BODY2.json}`;SHA `1153067e…`. La correspondencia de lado se confirmó en38/39 casos;el salto al núcleo llevó la cobertura de21→55 mediciones de ancho perpendicular.
- **Lectura:** la calibración arregla parte del problema de mapeo (el punto de hueso caía fuera de la máscara de la clase),pero no la variabilidad por pose/oclusión/errores de segmentación. No se aplican morphs ni se abre R3;T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
