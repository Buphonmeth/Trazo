# Reporte de pasada — 2026-12-23 — T3-RGB: bus unificado de observaciones R0c+R2

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; integración de observaciones existentes para que dejen de ser compuertas aisladas.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Las herramientas sólo funcionan como compuertas; haz que trabajen juntas como una unidad sinérgica. Empieza uniendo landmarks y siluetas por vídeo/frame/panel/detección en un estado común que las demás etapas puedan consumir.»
- **Entrega verificable:** `tools/trazo_rgb_integration.py` (API y CLI `build`/`status`); `docs/references/motor_proporciones/t3_rgb_v2/estado_unificado_R2/{UESTADO_OBSERVACIONES.json,UESTADO_OBSERVACIONES.npz,RESUMEN_UNIFICADO.md,VALIDACION_UEST.json}`. Integra R0c133 y siluetas R2a/R2b; no estima proporciones ni morphs.
- **Prueba de aceptación (UI-1–UI-5):**
  - UI-1: cargar los tres NPZ R0c (887 detecciones) y las cinco fuentes de silueta R2a(giro,Gemini,Raphael) y R2b(Gemini,Raphael) con **186 filas**; hashes y conteos.
  - UI-2: normalizar a coordenadas de imagen original: siluetas giro/Gemini ya full-frame;R2a Raphael compensar `crop_x_range[panel]`;R2b full-frame original;guardar `panel` uniforme (R2a/R2b Raphael0–2;Gemini/giro -1).
  - UI-3: asociar por frame y centro X una silueta a cada detección R0c,uno-a-uno con coste creciente y umbral max0,15×ancho de imagen; registrar silueta_id,distancia_x,distancia_normalizada y estado `matched`/`no_silhouette`/`unmatched_silhouette`. Usar x media de landmarks23 como centro de detección y centro del bbox de silueta.
  - UI-4: generar887 registros de detección con secciones `identity`,`landmarks_R0c`(referencia+fecha/score/frame),`silhouette_R2`(referencia+vacío si no),`coverage`;estadísticas por vídeo/fuente;ninguna imputación silenciosa. Escribir NPZ y resumen Markdown legibles por otras herramientas.
  - UI-5: integridad/límites: no se estima forma/pose/tamaño; asociación por X no valida identidad anatómica;R2 parcial se reporta;T3/app/R3 intactos;licencias tratadas según registro. Repetible sin red/modelos.
  Se exige5/5. Es el primer eslabón real de unidad: **mismo estado de observaciones para las etapas siguientes**;no afirma que R1e/MultiHMR ya consuman este estado.
- **Prueba en la app nativa:** no aplica;infraestructura CLI/API local.
- **Método de medición de precisión:** cobertura de asociación y distancias de centro;no anatomía.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de integración. **Reutiliza:** salidas congeladas R0c,R2a,R2b,metadatos Raphael. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] UI-1: cargados3 NPZ R0c con **887 detecciones** y5 fuentes R2 con **186 siluetas**;hashes registrados. PASS.
- [x] UI-2: bboxes normalizadas a imagen original;R2a Raphael desplazado con `crop_x_range[panel]`;todas dentro del ancho del vídeo. PASS.
- [x] UI-3: asociación uno-a-uno por X dentro de cada vídeo/frame; **186/186 siluetas y186 detecciones emparejadas**,sin duplicados;distancia normalizada máxima **0,023588** (umbral0,15),mediana0,004279. PASS.
- [x] UI-4:887 registros de detección;701 sin silueta asociada;escritos JSON,NPZ y resumen Markdown. PASS.
- [x] UI-5:sin estimación de forma/pose/tamaños;asociación por X no equivale a verdad anatómica;T3/app/R3 intactos. PASS.

Cobertura unificada:

| Vídeo | Detecciones | Con silueta asociada | Siluetas | Siluetas asociadas |
|---|---:|---:|---:|---:|
| giro |311 |128 |128 |128 |
| Gemini |255 |16 |16 |16 |
| Raphael |321 |42 |42 |42 |
| **Total** |**887** |**186** |**186** |**186** |

Las701 detecciones restantes quedan explícitamente como `matched_silhouette_id=null` (abstención de silueta),no como fallo de la detección ni como valor imputado.

## Resultado
- **UEST PASA5/5.** Primer eslabón de integración real: `trazo_rgb_integration.py` construye un estado común que une R0c133 y R2a/R2b por vídeo/frame/slot/detección con asociación uno-a-uno verificada. Salidas: `t3_rgb_v2/estado_unificado_R2/{UESTADO_OBSERVACIONES.json,UESTADO_OBSERVACIONES.npz,RESUMEN_UNIFICADO.md,VALIDACION_UEST.json}`;JSON≈4,2 MB,NPZ≈5,6 KB. Las etapas siguientes ya pueden consumir este estado en vez de buscar cruces a mano.
- **Límite:** R2 sigue cubriendo sólo186 de887 detecciones (20,97 %). La unión es de observaciones,no de capacidades:no hay aún solver que use ambos tipos de señal para estimar pose/formas. Siguiente paso de integración: adaptar el consumidor de pose/forma para leer este estado y,cuando una señal falta,abstenerse o ponderar en vez de fallar como compuerta separada.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
