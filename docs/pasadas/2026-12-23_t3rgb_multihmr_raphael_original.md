# Reporte de pasada — 2026-12-23 — T3-RGB: Multi-HMR Anny sobre vistas originales de Raphael

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; continuación de Multi-HMR Anny ejecutado en CPU y tratado como comercialmente autorizado en Trazo por instrucción del usuario.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Sigue con el proyecto: como Multi-HMR ya corre, pruébalo en vistas reales originales de la misma persona/foto de Raphael para medir si la forma inferida es consistente entre paneles; la lámina generada variaba demasiado.»
- **Entrega verificable:** `tools/trazo_multihmr_raphael_orig_probe.py`; `t3_rgb_v2/multihmr_raphael_R0/{MULTIHMR_RAPHAEL_PROBE.json,VALIDACION_MHR.json,predicciones.npz}`. Se analizan frames originales0,48,68,88 de Raphael (front/profile/back y repeticiones),640×640,3 paneles cada uno,sin usar la lámina generada como verdad.
- **Prueba de aceptación (MHR-1–MHR-5):**
  - MHR-1: cargar Multi-HMR Anny local con checkpoint ya verificado,SHA/licencia tratada,CPU sin red;reusar shim Anny0.6.2.
  - MHR-2: procesar cuatro frames originales0,48,68,88 de Raphael (SHA original `bb2cdb66…`);verificar tres personas por frame (12 salidas) y asignarlas a panel0/1/2 por x proyectada.
  - MHR-3: guardar por detección pose/forma (shape11,rotvec,transl),j2d,j3d;verificar finitud;tiempos.
  - MHR-4: medir consistencia intra-frame de los parámetros fenotípicos entre los3 paneles: rango de `weight`,`height`,`proportions`,`muscle` por frame;reportar por frame/pose y variación global. Criterio preliminar `CONSISTENCIA_INTER_VISTAS_UTIL` si en al menos3 de4 frames los rangos de `weight` y `proportions` son≤0,10;si no `NO_CONSISTENTE_INTER_VISTAS`. No se promedian como resultado de tamaño;las medias sólo son diagnóstico.
  - MHR-5: límites/integridad: Raphael estilizado con ropa/tríptico;Multi-HMR licencia tratada por usuario;no T3 ground truth,no medidas reales,no R3;no cambios a T3/app/artefactos previos. Sin inferencia remota.
  Se exige5/5 de ejecución;consistencia condicional medida. **No se declara al modelo como válido para T3** aunque la consistencia sea baja/alta.
- **Prueba en la app nativa:** no aplica;prueba de núcleo local.
- **Método de medición de precisión:** variación de parámetros de forma entre vistas del mismo frame;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de intento. **Reutiliza:** Multi-HMR vendor,Anny vendor,vídeo original Raphael. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] MHR-1: Multi-HMR Anny cargado en CPU local con checkpoint verificado y decisión de licencia de Trazo; shim Anny0.6.2 aplicado. PASS.
- [x] MHR-2: procesados frames originales0,48,68,88 de Raphael; **12/12 detecciones**,3 por frame,asignadas a panel correcto por x del j2d. PASS.
- [x] MHR-3: guardadas predicciones finitas (shape/rotvec/j3d/j2d/transl);≈61,5 s totales. PASS.
- [x] MHR-4: consistencia intra-frame medida; solo **1 de4 frames** cumple rangos≤0,10 en weight y proportions. PASS como reporte.
- [x] MHR-5: Raphael estilizado/vestido;sin T3 ground truth ni cambios a artefactos previos;licencia tratada por instrucción del usuario. PASS.

| Frame | Vistas por panel | Rango weight | Rango proportions | ¿Cumple≤0,10 ambos? |
|---:|---|---:|---:|---|
|0 | front / profile / back |0,3640 |0,4976 |No |
|48 | front / front / front |0,1560 |0,3560 |No |
|68 | profile / profile / profile |0,1321 |0,2277 |No |
|88 | back / back / back |0,0233 |0,0048 |Sí |

**Dictamen: `NO_CONSISTENTE_INTER_VISTAS`.** Globalmente weight varía0,452 y proportions0,555 entre las12 predicciones. Incluso tres paneles con la misma orientación (front en frame48;profile en frame68) difieren mucho,así que la inconsistencia no se explica solo por el ángulo de cámara. El modelo detecta/pose bien las siluetas,pero la forma que infiere por persona no es una medida estable de esa misma referencia. No se promedian como tamaño.

## Resultado
- **MHR PASA5/5 de ejecución; capacidad `NO_CONSISTENTE_INTER_VISTAS`.** Evidencia `t3_rgb_v2/multihmr_raphael_R0/{MULTIHMR_RAPHAEL_PROBE.json,VALIDACION_MHR.json,multihmr_raphael_predicciones.npz}`;SHA fuente `2bc618d7…`. 
- **Lectura:** Multi-HMR Anny es útil como detector/estimador de pose y punto de partida, pero **su vector de forma no se puede usar todavía como medida real ni como verdad para T3**. La variación entre vistas/poses sobre el mismo Raphael estilizado es del mismo orden que la ambigüedad identificada en ANNYF. No se abre R3 ni se transfiere forma a T3. T3/app/artefactos previos intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
