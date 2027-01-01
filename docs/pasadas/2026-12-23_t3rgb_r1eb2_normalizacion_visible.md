# Reporte de pasada — 2026-12-23 — T3-RGB R1e-b2: imputación sin fuga de normalización y con simetría bilateral

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; **R1e-b2** sobre banco sintético T3 de800 poses.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Al revisar R1e-b1 detecté una fuga: la normalización por media y altura usaba las12 articulaciones, incluidas las ocultas. Corrige la normalización para usar sólo articulaciones visibles, añade simetría izquierda-derecha como aumento de entrenamiento y vuelve a evaluar con el mismo criterio, sin rebajarlo.»
- **Entrega verificable:** corrección documental de R1e-b1; `tools/trazo_rgb_pose_impute_r1e_b2.py`; `t3_rgb_v2/pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B2.json`, `VALIDACION_R1E_B2.json`. Se reutiliza banco de800 poses `pose_bank_T3_articuladas.npz` sin regenerarlo.
- **Prueba de aceptación (R1e-b2-1–R1e-b2-5):**
  - R1e-b2-1: marcar R1e-b1 como **INVALIDADO_POR_FUGA_DE_NORMALIZACION** (no como positivo ni negativo limpio); sus números no se usan para capacidad.
  - R1e-b2-2: por pose y patrón, normalizar sólo con media y rango vertical de las articulaciones **visibles de entrada**; las ocultas no participan en media/escala antes de predecir. La salida se devuelve a unidades de altura del esqueleto usando sólo esa escala visible.
  - R1e-b2-3: mismo split fijo480/160/160 por poses; añadir aumento espejo izquierda-derecha sólo al entrenamiento (flip X + intercambio de posiciones L/R y targets espejados); validación/test sin aumento.
  - R1e-b2-4: MLP2×128/ReLU/Adam con semilla fija; reportar test error medio/mediana/p95 en % de altura del esqueleto vs baseline; criterio predefinido sin cambios: `UTIL_PRELIMINAR` sólo si error medio≤5 % en los3 patrones, si no `NO_DEMOSTRADO`.
  - R1e-b2-5: límites/integridad; no rotaciones del rig, no morphs, no tamaños promediados; T3/app/R0/R0b/R2/R1e-a intactos.
  Se exige5/5 de ejecución; capacidad condicional. Diagnóstico honesto de la fuga y corrección; no se cambia el umbral ni el split.
- **Prueba en la app nativa:** no aplica; experimento CLI/CPU.
- **Método de medición de precisión:** error euclídeo medio normalizado por altura de esqueleto en poses sintéticas retenidas; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 ejecución; capacidad según criterio. **Reutiliza:** banco T3 R1e-b1, R1e-a baseline, PyTorch CPU. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1e-b2-1: R1e-b1 invalidado por fuga (se corrige abajo). PASS.
- [x] R1e-b2-2: normalización sólo con las articulaciones visibles no-target (media xy,rango vertical); ocultas no participan. PASS.
- [x] R1e-b2-3: mismo split480/160/160;960 muestras train con espejo,160 val y160 test originales. PASS.
- [x] R1e-b2-4: MLP evaluado con criterio sin cambios. PASS como reporte.
- [x] R1e-b2-5: sin rotaciones/morphs/tamaños promediados;T3/app/etc intactos. PASS.

| Patrón | Error test sin fuga | Mediana | p95 | Baseline | Mejora | ¿≤5 %? |
|---|---:|---:|---:|---:|---:|---|
| P1 codo+muñeca izq |**14,9341 %** |13,3980 % |27,3453 % |25,5861 % |41,63 % |No |
| P2 rodilla+tobillo der |**15,8599 %** |14,1266 % |31,6170 % |17,6785 % |10,29 % |No |
| P3 ambos pares |**14,3654 %** |13,9889 % |24,9417 % |20,8862 % |31,22 % |No |

**Corrección importante:** R1e-b1 (`5,054/5,273/9,180 %`) estaba **INVALIDADO_POR_FUGA_DE_NORMALIZACION**: la media y altura usadas para normalizar incluían las articulaciones ocultas. Al normalizar sólo con visibles, el error sube a≈15 % de altura. La mejora frente al baseline cae a10–42 %. Por tanto el resultado corregido es **`NO_DEMOSTRADO`**; no se usa R1e-b1 para afirmar capacidad ni se cambia el umbral.

## Resultado
- **R1e-b2 PASA5/5 de ejecución, capacidad `NO_DEMOSTRADO`.** Sin fuga, el MLP no infiere articulaciones ocultas con exactitud útil (≈14–16 % altura media, p95 hasta31,6 %). Evidencia `IMPUTACION_POSES_R1E_B2.json`, `VALIDACION_R1E_B2.json`.
- **Lectura:** la señal positiva de R1e-a (landmarks reales casi estáticos) no se extrapola a poses articuladas libres; el MLP simple no es suficiente. No se usa para rig, tamaños ni R3. Una continuación justificaría un modelo pose-consciente real (grafo/atención/temporal) y calibración RTMW, no más ajustes del mismo MLP; el umbral no se rebaja.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
