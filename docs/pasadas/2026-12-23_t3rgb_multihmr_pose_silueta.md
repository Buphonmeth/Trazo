# Reporte de pasada — 2026-12-23 — T3-RGB: fidelidad de pose Multi-HMR Anny frente a siluetas originales

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; siguiente paso tras MHR (`NO_CONSISTENTE_INTER_VISTAS`): probar si la **pose** recuperada por Multi-HMR Anny explica la silueta observada, aunque su vector de forma no sea estable.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Sigue con el proyecto: usa Multi-HMR como estimador de pose y comprueba contra las siluetas reales de Raphael si la malla proyectada coincide con la persona observada. Si la forma varía pero la pose es buena, podemos usar Multi-HMR para inicializar/regularizar la pose de T3.»
- **Entrega verificable:** `tools/trazo_multihmr_pose_silhouette.py`; `t3_rgb_v2/multihmr_pose_silueta_R1/{MULTIHMR_POSE_SILUETA.json,VALIDACION_MHRP.json,multihmr_v3d_metadatos.npz}`. Usa frames originales0,48,68,88 y las12 máscaras nativas BiRefNet existentes `raphael_video_native/mask_f*.bmp`.
- **Prueba de aceptación (MHRP-1–MHRP-5):**
  - MHRP-1: reejecutar Multi-HMR Anny local CPU sobre los4 frames originales (3 paneles cada uno),guardando `v3d` por detección (no sólo parámetros);verificar12 mallas y verts finitos.
  - MHRP-2: proyectar `v3d` con la K del modelo para imagen640×640 y rasterizar la silueta de cada malla;no usar la máscara observada como entrada del modelo.
  - MHRP-3: alinear cada silueta predicha al panel correspondiente usando `crop_x_range` de `raphael_video_measurements.json`;comparar con la máscara nativa BiRefNet observada de ese frame/panel. Reportar IoU de silueta y diferencia de bbox/altura.
  - MHRP-4: resumir por frame/vista: n,media/min/max IoU;criterio provisional `POSE_SILUETA_UTIL_PRELIMINAR` si **≥9/12 paneles tienen IoU≥0,80**;si no `POSE_SILUETA_NO_SUFICIENTE`. El umbral se fija antes de ejecutar y no se cambia. La forma inferida no se promedia ni se usa como verdad.
  - MHRP-5: límites/integridad: Raphael estilizado,ropa y silueta BiRefNet observada tienen error propio;IoU de silueta no valida identidad,forma ni T3;licencia Multi-HMR tratada según instrucción del usuario;no T3/app/R3. No se entrena ni se transfiere modelo.
  Se exige5/5 de ejecución;capacidad de pose condicional. La forma sigue NO CONSISTENTE para medida.
- **Prueba en la app nativa:** no aplica;prueba de núcleo local.
- **Método de medición de precisión:** IoU silueta proyectada vs máscara nativa;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento;utilidad pose condicional. **Reutiliza:** Multi-HMR vendor/checkpoint,Anny,masks nativas Raphael. **Referencias de la elfa:** no se modifican.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] MHRP-1: Multi-HMR Anny CPU reejecutado sobre4 frames originales; **12 mallas v3d** finitas guardadas. PASS.
- [x] MHRP-2: proyectadas con K(672,fov60) y rasterizadas localmente; sin usar la máscara como entrada. PASS.
- [x] MHRP-3: las12 siluetas comparadas en su `crop_x_range` contra las12 máscaras nativas BiRefNet existentes. PASS.
- [x] MHRP-4: IoU medio **0,678936**,mediano0,671524,mín0,466185,máx0,824052;solo **1/12** paneles≥0,80 (criterio exigía9/12)→`POSE_SILUETA_NO_SUFICIENTE`. PASS como reporte.
- [x] MHRP-5: límites/licencia/estado documentados;no T3/app/morphs/tamaños. PASS.

| Frame | Paneles | IoU medio | IoU mínimo | ¿Paneles≥0,80? |
|---:|---:|---:|---:|---:|
|0 |3 |0,6024 |0,4662 |0 |
|48 |3 |0,6872 |0,6636 |0 |
|68 |3 |0,6793 |0,6611 |0 |
|88 |3 |0,7468 |0,6781 |1 |

Las alturas de bbox predichas estuvieron relativamente cerca de las observadas (p.ej. frame0:604→605–611 px;frame88:603–604→581–592 px),pero el solapamiento de área fue bajo. **Confusor importante:** Anny modela cuerpo sin la ropa/vestido de Raphael;la máscara observada incluye vestido,escote,aberturas,etc. Por tanto el IoU bajo **no permite concluir por sí solo que la pose sea mala**,pero tampoco permite aprobarla: la meta de ≥9/12 no se cumple.

**Primer intento:** el proceso terminó con `UnicodeEncodeError` sólo al imprimir el resumen y marcó MHRP-1 falso por un umbral de conteo de arrays (`>40` cuando había37). Los archivos ya estaban escritos; se corrigió el conteo a "12 claves `_v3d`",se repitió la pasada con UTF-8 y ahora **PASA5/5 de ejecución**,con el mismo dictamen `POSE_SILUETA_NO_SUFICIENTE`.

## Resultado
- **MHRP PASA5/5 de ejecución; `POSE_SILUETA_NO_SUFICIENTE`.** Evidencia `t3_rgb_v2/multihmr_pose_silueta_R1/{MULTIHMR_POSE_SILUETA.json,VALIDACION_MHRP.json,multihmr_pose_silueta.npz}`;SHA fuente `a995e465…`;≈65 s.
- **Lectura:** Multi-HMR Anny detecta y reconstruye las tres personas con alturas de silueta aproximadamente correctas,pero la malla proyectada no explica suficientemente la silueta real observada. No se puede usar todavía como pose validada para T3 ni como verdad. El confusor ropa/estilo y la forma inconsistente impiden aislar el error de pose; **no se sigue a transferencia T3 ni a R3**.
- **Siguiente paso posible si se insiste:** probar con una referencia/persona de ropa ajustada o silueta controlada,o comparar landmarks 2D de Multi-HMR con los RTMW23 en lugar de silueta vestida. T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
