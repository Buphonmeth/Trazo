# Reporte de pasada — 2026-12-23 — T3-RGB: segmentación anatómica Sapiens2 sobre las referencias sin ropa

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; cuerpo-primero. Aplicar Sapiens2 seg0.4B ya probado a las8 referencias adultas sin ropa de `docs/references/elfa_poses/` para saber qué partes anatómicas son observables antes de vestir.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Por eso hay dentro de las referencias fotos sin ropa con detalles: úsalas como fuente de cuerpo. Continúa segmentando esas8 referencias para obtener partes anatómicas y cobertura de cuerpo.»
- **Entrega verificable:** `tools/trazo_sapiens2_nude_refs.py`; `t3_rgb_v2/sapiens2_nude_refs_R1/{SAPIENS2_NUDE_SUMMARY.json,VALIDACION_SNU.json,cuerpo_clases_por_pose.csv}` y predicciones`.npy` de Sapiens2 por pose.
- **Prueba de aceptación (SNU-1–SNU-5):**
  - SNU-1: registrar los8 archivos (SHA,tamaño,resolución) y ejecutar Sapiens2 seg0.4B CPU local sobre cada uno;una imagen→mapa de29 clases;documentar tiempo/errores.
  - SNU-2: contar píxeles por clase anatómica/ropa/fondo y reportar cobertura de partes corporales relevantes (Torso,upper/lower arms,L/R upper/lower legs,hands,feet). No incluir cara como objetivo primario;se registra aparte si aparece.
  - SNU-3: identificar por pose si las clases corporales están presentes o faltan por oclusión/pose (p.ej.sentada,cabello,ropa). Reportar poses con cobertura corporal insuficiente y motivo observado (si es obvio),sin imputar.
  - SNU-4: derivar un conjunto de poses utilizables para etapa cuerpo con un mínimo: Torso presente y al menos una clase de brazo y una de pierna. Reportar cuántas de8 cumplen. Si no cumplen,recomendar no usarlas aún para medidas.
  - SNU-5: límites/integridad: segmentación2D semántica,no superficie3D ni medida exacta;clases solapadas/ropa residual posible;no se tocan T3/app/R3 ni se generan morphs;Sapiens2 licencia propia registrada.
  Se exige5/5 de ejecución;utilidad condicional. Toda predicción se guarda para auditoría;no se declara cuerpo reconstruido solo por segmentarlo.
- **Prueba en la app nativa:** no aplica;análisis local.
- **Método de medición de precisión:** cobertura de clases anatómicas2D;no anatomía real ni 3D.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento. **Reutiliza:** Sapiens2 seg0.4B vendor,8 referencias sin ropa. **Referencias de la elfa:** se usan como fuente corporal según protocolo;no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] SNU-1: registrados y procesados los8 JPG sin ropa de `docs/references/elfa_poses/` con Sapiens2 seg0.4B CPU;8/8 mapas de clases;≈220,4 s (≈25,47 s/imagen),sin errores. PASS.
- [x] SNU-2: conteo de29 clases por pose;torso presente en8/8;clases de brazos y piernas contabilizadas separadas;cara/pelo registrados aparte. PASS.
- [x] SNU-3: cobertura por pose y clases presentes/faltantes detectada (p.ej.en poses arrodilladas faltan piernas inferiores de una o ambas). PASS.
- [x] SNU-4: **8/8 poses** cumplen Torso+al menos una clase de brazo+al menos una de pierna. PASS.
- [x] SNU-5: no se generaron morphs ni se tocó T3/app/R3;licencia Sapiens2 registrada;límites por ropa residual/artefactos anotados. PASS.

Resumen por pose (clases de brazo/pierna son cuántas de las4 posibles aparecen):

| Pose | Foreground px | Torso px | Clases brazo | Clases pierna | Ropa/apparel % foreground | ¿Apta criterio? |
|---|---:|---:|---:|---:|---:|---|
|01_sentada_pierna_arriba |1 317 950 |314 441 |4 |4 |3,0 % |Sí |
|02_arrodillada_frontal |1 132 951 |354 991 |4 |2 |1,2 % |Sí |
|03_sentada_ventana |898 558 |287 602 |4 |3 |21,6 % |Sí |
|04_sentada_frontal_brazos_abajo |722 098 |288 702 |4 |3 |0,4 % |Sí |
|05_sentada_noche |827 421 |265 899 |4 |4 |1,1 % |Sí |
|06_sentada_espejo |1 148 887 |444 517 |4 |2 |6,5 % |Sí |
|07_arrodillada_lago |820 174 |220 849 |4 |4 |2,5 % |Sí |
|08_cuclillas_guantes |653 032 |187 382 |2 |3 |15,8 % |Sí |

**Cuidado:** aun en referencias sin ropa Sapiens2 asigna clases de ropa/apparel (hasta21,6 % en03 y15,8 % en08;esta última incluye guantes). Son residuos/artefactos/prendas reales;no interpretar esas clases como vestimenta completa ni como verdad anatómica. Algunas poses ocultan segmentos enteros (piernas inferiores arrodillada). La cobertura8/8 es **presencia de clases suficientes para etapa cuerpo**,no calidad métrica ni forma3D validada.

## Resultado
- **SNU PASA5/5.** Evidencia `t3_rgb_v2/sapiens2_nude_refs_R1/{SAPIENS2_NUDE_SUMMARY.json,VALIDACION_SNU.json,cuerpo_clases_por_pose.csv,<pose>_seg.npy,<pose>.jpg}`;SHA manifiesto `895cb55c…`. Las8 refs sin ropa tienen torso,clases de brazo y pierna;son **8/8 aptas como material de observación corporal** para el siguiente ajuste.
- **Siguiente paso:** usar estas segmentaciones como sustrato `cuerpo_base` para medir/optimizar forma de T3 sin confundirla con ropa,empezando por poses con mayor cobertura (01,05,07,04) y comparando multivista/pose. No se declara reconstrucción3D ni aprobación de base;T3/app/R3 intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
