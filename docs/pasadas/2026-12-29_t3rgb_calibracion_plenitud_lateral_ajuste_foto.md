# Reporte — 2026-12-29 — T3-RGB: calibración de `trazo_mama_plenitud_lateral_v1` como 11.º control del ajuste frontal/lateral

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — continuación del control de plenitud lateral integrado y probado en la app. El usuario pidió «arrancala pero no la tienes que setar monitoreando ni esperando» tras proponerle incorporar la clave al optimizador que compara la malla proyectada con la referencia y validarla con holdout frontal/lateral.
- **Fase del PLAN_PRODUCTO:** `4` — experimento/calibración en `build`, sin modificar la app ni la dosis aplicada; T3 sigue NO APROBADO.
- **Historia de usuario / objetivo:** la clave nueva mejora el relieve frontal en ensayo OFAT (RMSE frontal train 13,83→10,99 px a dosis 1,0; lateral idéntico), pero todavía no forma parte del optimizador que busca dosis contra las observaciones frontal y lateral. El objetivo es calibrar su sensibilidad y ejecutar una campaña Pareto de **11 controles** (los 10 de la campaña poseada + la clave nueva, 0–1) con los mismos objetivos, train/holdout, para medir si el optimizador la usa y si las dosis propuestas generalizan en el holdout.
- **Entrega verificable:** dataset de 11 controles con procedencia y validación; campaña Pareto de 11 controles ejecutada en segundo plano con el mismo presupuesto que la de 10 (población 56 × 12 generaciones, semilla 20261227); tabla de calibración OFAT de la clave; frente no dominado con dosis de la clave; métricas train/holdout; continuidad con el frente previo de 10 controles; reporte y evidencia. **No se aplica ninguna dosis ni se cambia el estado.**
- **Prueba de aceptación técnica:** A1 el dataset de 11 controles reproduce exactamente la base poseada y la clave nueva a dosis 0/0,5/1 coincide con el ensayo v1 (error ≤0,001 px); A2 la campaña termina sin errores, con cache reutilizada, frente sin dominadas y estado sin cambios; A3 el frente resultante incluye dosis de la clave nueva y se compara con el frente previo de 10 controles; A4 se publican las métricas de holdout (filas alternas) de los puntos del frente y si mejoran ambos objetivos frente a la base. El resultado puede ser que la clave no entre en el frente o que no generalice; se publicará igual.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se modifica la UI, el aplicador ni el estado; el experimento es un prototipo de calibración en `build` y no se cuenta como integración nativa del ajuste automático. La siguiente pasada, sólo si esta calibración pasa, conectaría la dosis calibrada al flujo de foto y se probaría en la app.
- **Método de medición:** mismas observaciones frontal (61 filas) y lateral (41 filas) ya registradas; rasterizado real de la malla visible poseada (13380 vértices, MASK activo) con los triángulos de la campaña poseada; RMSE train (filas pares) y holdout (filas impares) en píxeles; NSGA-II sin agregar objetivos; sin IA, sin nueva segmentación, sin nueva foto, sin recomputar la pose.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El holdout de filas alternas es débil y no independiente de pose/cámara/referencia; no es validación anatómica ni estética.
- **Porcentaje/casos definidos:** 4 criterios técnicos A1–A4; se reportan todos los valores, incluido el resultado negativo si la clave no ayuda en combinación.
- **Herramientas existentes que reutilizo:** `build/campana_mama_poseada/T3_BASE_POSEADA_VISIBLE_CONTROLES.npz` (10 controles), `build/campana_mama_poseada/CAMPANA_PARETO_MAMA_POSEADA.json` (frente previo de 13 puntos), `build/mama_plenitud_lateral_v01/VALORES_REALES.npz` (vértices visibles reales de la clave nueva a 0/0,25/0,5/0,75/1), `tools/trazo_campana_pareto_mama_poseada.py`, `tools/trazo_campana_multivista_auto.py`, `tools/trazo_auditar_pareto_multivista.py`, `build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json`, `docs/references/motor_proporciones/t3_rgb_v2/forward_senos/{AJUSTE_GEOMETRICO_APP_ULTIMO.json,OBJETIVO_FRONTAL_MAMA_REGIONAL.json}` y la base experimental poseada v1.0 (SHA `d6521a10…2198`). La clave nueva está en el estado/candidato de la app a 0,00; no se toca.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. No se tocan referencias ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`CALIBRACION_11_COMPLETADA / FRENTE_NO_DOMINADO_6 / ID626_CLAVE_0_2394_MEJORA_AMBOS_TRAIN_Y_HOLDOUT / NO_APLICADO`

## Alcance concreto
- **Sí:** preparar el dataset de 11 controles a partir de las respuestas reales ya exportadas; ejecutar una campaña Pareto de 11 controles en `build`; medir calibración OFAT y holdout; comparar con la campaña de 10; documentar.
- **No:** no modificar la app, el worker de foto, `trazo_aplicar_ajuste_geometrico.py`, el estado `EDITOR_TAMANO_STATE.json`, el candidato BLEND/GLB, la T3 base, la pose, la cámara ni las referencias; no aplicar dosis; no declarar integración automática ni aprobación de T3.

## Datos de partida
- Campaña poseada de 10 controles: `CAMPANA_PARETO_MAMA_POSEADA.json` SHA `84f6857a…44e80`; frente de **13** puntos; base lateral train 19,975972 px, frontal train 13,826249 px; holdout lateral 19,687645, frontal 14,049626.
- Clave nueva en el ensayo v1: delta visible máximo **10,818519 mm**; RMSE frontal train por dosis 0/0,25/0,5/0,75/1 = 13,826249 / 13,285413 / 12,611795 / 11,921940 / 10,986325; holdout frontal 14,049626 / 13,482038 / 12,849972 / 12,124244 / 11,211442; lateral constante 19,975972 (train) y 19,687645 (holdout).
- La base visible de la campaña poseada y la dosis 0 del ensayo v1 coinciden con diferencia máxima 0,0 mm; la respuesta de la clave es lineal en dosis (error ≤0,00012 mm).

## Ejecución y resultados
- **Scripts nuevos (no se tocó la app ni el estado):** `tools/trazo_preparar_calibracion_plenitud_11.py` SHA `565b31f1…90a8`; `tools/trazo_campana_pareto_mama_poseada_11.py` SHA `9fa2ede3…2496`; `tools/trazo_verificar_calibracion_plenitud_11.py` SHA `1b6fa58f…a49f`; `tools/trazo_analizar_calibracion_plenitud_11.py` SHA `994168fc…97f3`. Todos compilan.
- **Dataset de 11 controles:** `build/calibracion_plenitud_lateral_11/T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz` SHA `0ce8a151d1fce9923699d157087ebe4094b3309ded09eac3a9afc4990f3c8731`; meta `…_11.json` SHA `7f2b72c3…779d`. **11/11 checks** de preparación: 10 pendientes reales copiadas, clave nueva con delta visible máximo **10,818519 mm** (622 vértices visibles movidos >1e-7 m), base idéntica 0,0 mm a la dosis 0 del ensayo v1, linealidad de la clave ≤0,00012 mm. El 11.º control tiene rango [0,1], dosis base 0,0; `low_slope = high_slope = delta visible` porque la base está en el extremo inferior y sólo se usa la pendiente alta.
- **Auto-reprueba de la campaña (`--self-test`):** `SELF_TEST_CAMPANA_MAMA_POSEADA_11 OK`. Reproduce la base de la campaña de 10 (lateral train 19,975972 px / frontal 13,826249 px; holdout 19,687645 / 14,049626) y el OFAT v1 de la clave a 0,25/0,5/0,75/1 (frontal train 13,285413/12,611795/11,921940/10,986325; holdout 13,482038/12,849972/12,124244/11,211442; lateral constante). Reutiliza caché.
- **Lanzamiento:** campaña `trazo_campana_pareto_mama_poseada_11.py` con población 56 × 12 generaciones, semilla 20261227, en **segundo plano** (job `pwsh-c30a13cf8ba94ed3`), log `build/calibracion_plenitud_lateral_11/campaign.log`, salida `build/calibracion_plenitud_lateral_11/CAMPANA_PARETO_MAMA_POSEADA_11.json`. La población inicial siembra el frente previo de 13 puntos con la clave a 0 y lo completa con candidatos de 11 dimensiones.
- **Resultado del job (terminado, exit 0):** `CAMPANA_MAMA_POSEADA_11 OK`; **47,89 s**; **730 geometrías únicas**, 5 hits de caché; frente no dominado de **6 puntos**; estado antes/después `27647d37…7f459` (sin cambios). Salida `build/calibracion_plenitud_lateral_11/CAMPANA_PARETO_MAMA_POSEADA_11.json` SHA `ac1326c08fec23ae53c4fcbe1369b22b06c2228d92337a79e82ddc594327f843`.
- **Verificación independiente:** `tools/trazo_verificar_calibracion_plenitud_11.py` → `build/calibracion_plenitud_lateral_11/VERIFICACION_CALIBRACION_11.json` SHA `ea981f1ff1658b276108ba02e30462c33a26ae38a35ef25c7bea853898f4f981`; **17/17 checks true**: se recalcularon las **730** geometrías del archivo (error máximo de objetivos ≤0,001 px y de métricas ≤0,0002), ids contiguos, dimensión 11, frente sin dominadas e igual al recalculado, OFAT de 5 puntos reproducido, caché reutilizada, estado sin cambios y clave nueva en 0,00, `aplicado=false`. Resumen `RESUMEN_CALIBRACION_11.json` SHA `77edb8add4284cdc04f87eee35cdad193a6380142c695cfe8d97fa22237b6615`.

### Calibración OFAT de la clave nueva (demás 10 controles en su dosis base)
| Dosis clave | Lateral train px | Frontal train px | Lateral holdout px | Frontal holdout px | Frontal máx train px | Frontal máx holdout px |
|---:|---:|---:|---:|---:|---:|---:|
| 0,00 | 19,975972 | 13,826249 | 19,687645 | 14,049626 | 19,004665 | 19,228080 |
| 0,25 | 19,975972 | 13,285413 | 19,687645 | 13,482038 | 18,616898 | 18,520929 |
| 0,50 | 19,975972 | 12,611795 | 19,687645 | 12,849972 | 17,214975 | 17,438390 |
| 0,75 | 19,975972 | 11,921940 | 19,687645 | 12,124244 | 16,827209 | 16,731240 |
| 1,00 | 19,975972 | 10,986325 | 19,687645 | 11,211442 | 15,037519 | 15,186364 |

- A dosis 1,0 la clave reduce el RMSE frontal train **2,839924 px** (13,826249→10,986325) y el holdout **2,838184 px** (14,049626→11,211442); lateral train y holdout no cambian (delta 0,0). El máximo frontal baja de 19,00 a 15,04 px (train) y de 19,23 a 15,19 px (holdout). La respuesta es monótona y la geometría es lineal en dosis (verificado).

### Frente no dominado de 11 controles (6 puntos, ordenado por lateral train)
| Id | Dosis clave nueva | Lateral train px | Frontal train px | Lateral holdout px | Frontal holdout px | ¿Mejora ambos train? | ¿Mejora ambos holdout? |
|---:|---:|---:|---:|---:|---:|:---:|:---:|
| 377 | 0,000000 | 3,6776 | 14,4699 | 3,8219 | 14,7568 | no | no |
| 541 | 0,270910 | 3,6806 | 13,6126 | 3,8271 | 13,8224 | sí | sí |
| 713 | 0,240660 | 3,7133 | 13,1631 | 3,8022 | 13,3412 | sí | sí |
| 593 | 0,240964 | 3,7322 | 12,5913 | 3,8280 | 12,8261 | sí | sí |
| **626** | **0,239356** | **3,8869** | **12,5656** | **3,7886** | **12,8008** | **sí** | **sí** |
| 4 | 1,000000 | 19,9760 | 10,9863 | 19,6876 | 11,2114 | no | no |

- **Lectura:** el frente pasa de 13 puntos (campaña de 10) a **6**; rango lateral train **3,6776–19,9760 px**, frontal train **10,9863–14,4699 px**. El mejor lateral (id 377) tiene clave 0,0; el mejor frontal (id 4) es la clave sola a 1,0 (lateral igual que la base, no mejora ambos). **4 de 6** puntos mejoran ambos objetivos en train **y** holdout; **5 de 6** usan la clave nueva (>0,05), dosis mediana 0,2408, mínimo 0,0, máximo 1,0.
- **Mejor compromiso:** **id 626**, clave **0,239356** (≈0,24), lateral train 3,8869 / frontal train 12,5656; holdout lateral 3,7886 / frontal 12,8008, ambos por debajo de la base (19,9760/13,8262 train y 19,6876/14,0496 holdout). Frente a la campaña de 10 (mejor lateral 3,7842 / mejor frontal 13,3040), la de 11 añade puntos con clave ≈0,24 que bajan el frontal hasta 12,5656 sin perder el compromiso lateral; los 13 puntos previos sembrados (clave 0) quedaron dominados y **ninguno** permanece en el frente nuevo.
- **Decisión:** la calibración técnica **pasa** (A1–A4, 4/4). La clave es utilizada por el optimizador frontal/lateral y mejora el compromiso con holdout. **No se aplica ninguna dosis**: el estado sigue con la clave en 0,00 y el candidato/GLB/T3 base/exe no cambian. La integración en el worker automático de foto y la prueba nativa de ese flujo quedan para una pasada posterior (no se reclaman aquí). El holdout es de filas alternas, débil y no independiente de pose/cámara/referencia; no es validación anatómica ni estética. T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Archivos de la pasada
- `tools/trazo_preparar_calibracion_plenitud_11.py` SHA `565b31f1…90a8`; `tools/trazo_campana_pareto_mama_poseada_11.py` SHA `9fa2ede3…2496`; `tools/trazo_verificar_calibracion_plenitud_11.py` SHA `1b6fa58f…a49f`; `tools/trazo_analizar_calibracion_plenitud_11.py` SHA `994168fc…97f3`.
- `build/calibracion_plenitud_lateral_11/T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz` SHA `0ce8a151…c8731`; `T3_BASE_POSEADA_VISIBLE_CONTROLES_11.json` SHA `7f2b72c3…1779d`; `CAMPANA_PARETO_MAMA_POSEADA_11.json` SHA `ac1326c0…7f843`; `VERIFICACION_CALIBRACION_11.json` SHA `ea981f1f…4f981`; `RESUMEN_CALIBRACION_11.json` SHA `77edb8ad…7b6615`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
