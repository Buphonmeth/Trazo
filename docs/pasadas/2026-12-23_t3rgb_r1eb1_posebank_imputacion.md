# Reporte de pasada — 2026-12-23 — T3-RGB R1e-b1: banco de poses articuladas T3 y prueba de inferencia de articulaciones ocultas

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; **R1e-b1** tras R1e-a `UTIL_PRELIMINAR`: comprobar la inferencia por correlación sobre poses articuladas variadas del rig T3, no sólo sobre los landmarks casi estáticos de los vídeos.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Genera poses articuladas sintéticas variadas con el rig real T3, con posiciones de articulaciones conocidas, y prueba si desde una parte visible del cuerpo se pueden inferir las articulaciones ocultas; usa retención real de poses.»
- **Entrega verificable:** `tools/blender_t3_rgb_posebank_r1e_b.py` (banco NPZ de poses articuladas T3, sólo en memoria/no guarda blend); `tools/trazo_rgb_pose_impute_r1e_b.py` (entrenamiento/evaluación MLP CPU PyTorch); `t3_rgb_v2/pose_inferencia_R1e_b/` con NPZ banco, resultados, validación. No se estiman proporciones.
- **Prueba de aceptación (R1e-b1-1–R1e-b1-5):**
  - R1e-b1-1: abrir T3 real, generar **N≥600 poses** con rotaciones aleatorias acotadas en cadena (spine,upperarm,lowerarm,upperleg,lowerleg) y yaw global; registrar12 cabezas de huesos mapeadas R1c-a; T3 no se guarda; sha intacto.
  - R1e-b1-2: guardar poses3D/2D normalizadas por altura del esqueleto y parámetros de variación; semilla fija; verificar no degeneradas (altura>0,posiciones finitas).
  - R1e-b1-3: partir poses en train/validation/test por índices aleatorios fijos (60/20/20). Entrenar MLP pequeño para P1 ocultar codo+muñeca izq(7,9), P2 rodilla+tobillo der(14,16), P3 ambos pares(7,9,14,16), desde x,y normalizadas del resto de articulaciones visibles. Sin fuga de pose entre splits.
  - R1e-b1-4: evaluar test error euclídeo %altura y comparación contra baseline media train; criterio predefinido `UTIL_PRELIMINAR` si error≤5 % altura en los3 patrones; reportar también baselines y dispersión. Si no, `NO_DEMOSTRADO`.
  - R1e-b1-5: límites/integridad: es inferencia2D de articulaciones en poses sintéticas propias, no rotaciones del rig ni transferencia real/video/morphs; no se usa como verdad anatómica ni se abre R3. T3/app/R0/R0b/R2/R1e-a intactos.
  Se exige5/5 de ejecución; capacidad condicional. Cualquier resultado positivo es sólo preliminar y deberá probarse en poses/vídeos retenidos reales y con silueta antes de usarse para rig.
- **Prueba en la app nativa:** no aplica; experimento de núcleo CLI/Blender, T4 pendiente.
- **Método de medición de precisión:** error euclídeo medio normalizado en % altura sobre poses sintéticas retenidas; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 ejecución; inferencia según criterio R1e-b1-4. **Reutiliza:** R1c-a mapeo12,R1e-a baseline lineal, rig T3, PyTorch CPU. **Cara fuera; referencias de la elfa no.**
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1e-b1-1: **800 poses articuladas** del rig T3 real,12 cabezas de huesos,posiciones finitas,altura mínima0,948m;T3 SHA intacto,blend no guardado. PASS.
- [x] R1e-b1-2: banco NPZ3D world+2D normalizada por altura;variación registrada;semilla20261223. PASS.
- [x] R1e-b1-3: split480/160/160 por poses,sin fuga;MLP2×128 entrenado por patrón. PASS.
- [x] R1e-b1-4: evaluado contra criterio≤5 % altura;baseline reportado. PASS como evaluación.
- [x] R1e-b1-5: sin rotaciones/morphs;T3/app/R0/R0b/R2/R1e-a intactos. PASS.

| Patrón | Error medio MLP test | Mediana | p95 | Baseline | Mejora | ¿≤5 %? |
|---|---:|---:|---:|---:|---:|---|
| P1 codo+muñeca izq |**5,0541 %** |4,6487 % |10,4352 % |21,3714 % |76,35 % |No (falla por0,054pp) |
| P2 rodilla+tobillo der |**5,2728 %** |4,8886 % |10,0505 % |14,1063 % |62,62 % |No |
| P3 ambos pares |**9,1799 %** |8,5794 % |16,6458 % |17,7388 % |48,25 % |No |

**Decisión predefinida: `NO_DEMOSTRADO`.** El MLP aprende correlación útil y baja el error48–76 % frente al baseline, pero **no supera el umbral predefinido de5 % de altura en ninguno de los tres patrones**, y P3 casi duplica el error de P1/P2. La generalización a poses articuladas aleatorias es bastante peor que la imputación casi estática R1e-a (1,57–1,82 %). No se rebaja el umbral ni se selecciona otro split.

## Resultado
- **R1e-b1 PASA5/5 de ejecución, pero `INVALIDADO_POR_FUGA_DE_NORMALIZACION` tras revisión R1e-b2.** Los errores5,05–9,18 % no son válidos: la normalización por media/altura incluía las articulaciones ocultas. Se conserva como evidencia histórica; no se usa para capacidad. La repetición sin fuga R1e-b2 da≈14–16 % y `NO_DEMOSTRADO`.
- **Lectura:** el rig T3 genera poses articuladas y el MLP generaliza algo, pero una regresión simple no infiere con fiabilidad las articulaciones ocultas cuando la pose varía libremente y el yaw es arbitrario. **No se usa para rig/pose ni R3.** Antes de transferir a real habría que mejorar arquitectura (pose-consciente/grafo temporal), calibrar observación RTMW en esas poses y validar con oclusión real; este intento no lo logra.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
