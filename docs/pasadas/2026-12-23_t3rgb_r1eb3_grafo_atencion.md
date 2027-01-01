# Reporte de pasada — 2026-12-23 — T3-RGB R1e-b3: predictor pose-consciente con auto-atención entre articulaciones

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; **R1e-b3** tras R1e-b2 `NO_DEMOSTRADO`: sustituir el MLP que trata las articulaciones como vector plano por un modelo que razona sobre la relación entre articulaciones (Transformer pequeño con tokens por articulación, máscara visible/oculta y predicción de coordenadas de las ocultas).
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «El siguiente paso justificable es un modelo pose-consciente de verdad, no otro ajuste del MLP. Usa las articulaciones como entidades relacionadas, entrena con múltiples patrones de oclusión y evalúa con el mismo split y umbral.»
- **Entrega verificable:** `tools/trazo_rgb_pose_graph_r1e_b3.py`; `t3_rgb_v2/pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B3.json`, `VALIDACION_R1E_B3.json`; banco800 poses existente; sin estimar tamaños.
- **Prueba de aceptación (R1e-b3-1–R1e-b3-5):**
  - R1e-b3-1: usar banco T3 de800 poses y split fijo480/160/160; entradas12 tokens de articulación (x,y normalizados por visibles,máscara visible/oculta,identidad posicional); sin fuga de ocultas en media/escala.
  - R1e-b3-2: construir entrenamiento con6 patrones por pose: P1 original y espejo (codo+muñeca de un brazo),P2 original/espejo (rodilla+tobillo de una pierna),P3 original/espejo (ambos pares);validación/test sólo originales P1/P2/P3. No aumentar validación/test.
  - R1e-b3-3: TransformerEncoder pequeño (d_model64,4 cabezas,2 capas,FF128,dropout0,05),cabeza lineal a2 coords por12 tokens;loss MSE ponderada en articulaciones ocultas+0,1 en visibles para mantener marco;Adam,early stop con validación. Semilla fija.
  - R1e-b3-4: evaluar error euclídeo medio/mediana/p95 en % de altura del esqueleto total usando sólo escala visible; baseline media train; mismo criterio predefinido `UTIL_PRELIMINAR` sólo si≤5 % en los3 patrones,si no `NO_DEMOSTRADO`. No cambiar umbral ni split.
  - R1e-b3-5: límites/integridad; sin rotaciones3D,mesh,morphs,tamaños;T3/app/R0/R0b/R2/R1e-a intactos.
  Se exige5/5 de ejecución; capacidad condicional. Arquitectura distinta, misma vara.
- **Prueba en la app nativa:** no aplica;experimento CLI/CPU.
- **Método de medición de precisión:** error euclídeo en poses sintéticas retenidas;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 ejecución;capacidad según criterio. **Reutiliza:** banco T3 R1e-b,R1e-b2 split fijo,PyTorch CPU. **Cara fuera; referencias de la elfa no.**
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1e-b3-1: tokens por articulación con xy normalizado sólo por visibles, máscara visible/oculta e identidad posicional; sin fuga. PASS.
- [x] R1e-b3-2: train480 poses×6 patrones=2880 muestras;val/test sólo originales480 cada uno. PASS.
- [x] R1e-b3-3: PoseTransformer d64/4 cabezas/2 capas entrenado (422 s); no hubo early stop antes de450 épocas. PASS de ejecución.
- [x] R1e-b3-4: evaluado con criterio original; no cumple. PASS de reporte.
- [x] R1e-b3-5: sin rotaciones/morphs/tamaños;T3/app/etc intactos. PASS.

| Patrón | Error Transformer test | Mediana | p95 | Baseline train | Mejora vs baseline | ¿≤5 %? |
|---|---:|---:|---:|---:|---:|---|
| P1 codo+muñeca izq |**25,6628 %** |24,7830 % |45,7102 % |25,6003 % |−0,24 % |No |
| P2 rodilla+tobillo der |**18,0250 %** |16,5050 % |36,1124 % |17,6529 % |−2,11 % |No |
| P3 ambos pares |**20,9732 %** |20,1924 % |32,4609 % |20,8747 % |−0,47 % |No |

**Decisión `NO_DEMOSTRADO`:** este Transformer pequeño **ni siquiera supera el baseline de media** en los tres patrones; está ligeramente peor. Con800 poses y2880 muestras de entrenamiento no aprendió una relación útil; probablemente sobreajuste/falta de variedad y de calibración de dominio. No se selecciona como ganador ni se rebaja el umbral. Un primer intento terminó tras entrenar por un error en una línea de diagnóstico no usada; se corrigió esa línea y se repitió el experimento completo con idéntico modelo/split.

## Resultado
- **R1e-b3 PASA5/5 de ejecución, capacidad `NO_DEMOSTRADO`.** Transformer de atención entre articulaciones: error medio18–25,7 % altura, peor que baseline media; no infiere articulaciones ocultas de forma útil. Evidencia `IMPUTACION_POSES_R1E_B3.json`, `VALIDACION_R1E_B3.json`.
- **Conclusión:** ni MLP sin fuga (R1e-b2≈14–16 %) ni Transformer pequeño (R1e-b3≈18–26 %) alcanzan el criterio; el baseline de media≈18–26 %. Con este banco sintético aleatorio de800 poses y sin calibración a observaciones reales, **la línea de imputación sintética no está demostrada**. No se usa para rig, tamaños ni R3. Antes de continuar haría falta mucho más datos realistas/observación RTMW y una arquitectura/entrenamiento validados; continuar con modelos más grandes sobre estos800 datos no se justifica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
