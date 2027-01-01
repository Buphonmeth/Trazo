# Reporte de pasada — 2026-12-23 — T3-RGB: solver de alineación conjunta sobre evidencia A

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; primer solver que consume la fusión multimodal y ajusta una propuesta usando **landmarks+silueta a la vez**.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa con el solver: usa las observaciones `A_dual_limpia` y la propuesta de pose/forma de Multi-HMR para optimizar una alineación 2D que explique simultáneamente los landmarks RTMW y la silueta observada; mide antes/después y no llames forma validada a lo que siga siendo ambiguo.»
- **Entrega verificable:** `tools/trazo_rgb_solver_align.py`; `t3_rgb_v2/solver_align_R1/{SOLVER_ALIGN_RESULTS.json,SOLVER_ALIGN_RESULTS.npz,VALIDACION_SOL.json,RESUMEN_SOLVER.md}`. Solver de 3 grados de libertad (escala uniforme,tx,ty) sobre12 paneles A de Raphael (frames0,48,68,88) con propuesta Multi-HMR ya guardada.
- **Prueba de aceptación (SOL-1–SOL-5):**
  - SOL-1: leer `EVIDENCIA_FUSIONADA.json` y usar sólo detecciones `A_dual_limpia` que tengan propuesta Multi-HMR v3d/j2d y silueta nativa;identificar cobertura exacta (esperado12 paneles Raphael).
  - SOL-2: para cada panel calibrar una transformación 2D global uniforme `(s,tx,ty)` de la malla propuesta y sus12 j2d. Optimizar simultáneamente `loss=(1-IoU_silueta_propuesta_vs_observada)+2*error_medio_landmarks_px/altura_observada`. Rasterizar con warp afín local;NO cambiar forma,rotaciones internas ni usar test futuro. Optimizador global reproducible con semilla fija y bounds explícitos `s∈[0.70,1.40],tx,ty∈[-80,80]`.
  - SOL-3: evaluar por panel antes(identidad) y después(óptimo):IoU medio,error landmarks px y normalizado;reportar cambios y coste. No usar la máscara como verdad anatómica;es la silueta observada.
  - SOL-4: resumen: ganancia media/mínima/máxima de IoU y cambio medio/máximo de error de landmarks;casos empeorados. Dictamen operativo `SOLVER_MEJORA_ALINEACION` si IoU medio sube≥0,02 y error medio de landmarks no empeora;`SIN_MEJORA_NETA` en otro caso. No abrir por ello R3 ni afirmar forma.
  - SOL-5: límites/integridad: Multi-HMR conserva licencia tratada según registro;Raphael estilizado;optimización global2D no corrige forma inconsistente ni pose3D ni proporciones reales;T3/app/R3 intactos;sin red.
  Se exige5/5 de ejecución. Este solver **sí consume la fusión** y usa ambas señales en la función objetivo,pero puede fallar en mejorar;se reporta antes/después.
- **Prueba en la app nativa:** no aplica;prueba de solver local.
- **Método de medición de precisión:** IoU silueta y error de landmarks antes/después de optimización2D;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento;mejora condicional. **Reutiliza:** fusión FUS,Multi-HMR v3d/j2d y máscaras nativas Raphael. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] SOL-1: consumidas sólo observaciones `A_dual_limpia`; **12 paneles Raphael** (frames0,48,68,88 ×3) tienen a la vez silueta nativa,landmarks RTMW y propuesta Multi-HMR. PASS.
- [x] SOL-2: optimización `(s,tx,ty)` por panel con objetivo conjunto silueta+landmarks,bounds fijos y semilla20261223;10,45 s totales. PASS.
- [x] SOL-3: medido antes/después en los12 casos;salida JSON/NPZ/Markdown. PASS.
- [x] SOL-4: IoU medio **0,678936→0,722029 (Δ+0,043092)**;error medio landmarks **25,0653→17,3933 px (Δ−7,6720)**;10/12 mejoran IoU y10/12 mejoran landmarks. Dictamen **`SOLVER_MEJORA_ALINEACION`**. PASS.
- [x] SOL-5: forma y rotaciones internas fijas;no valida3D/T3/proporciones;T3/app/R3 intactos. PASS.

Resultado por panel (IoU / error medio landmarks px):

| Frame | Panel0 | Panel1 | Panel2 |
|---:|---|---|---|
|0 |0,6716→0,6817 /18,82→15,94 |0,4662→0,7252 /34,60→16,93 |0,6695→0,7199 /20,16→15,47 |
|48 |0,6636→0,6597 /26,65→21,07 |0,6715→0,6631 /29,83→15,24 |0,7265→0,7311 /31,53→13,21 |
|68 |0,6624→0,7064 /37,92→26,76 |0,6611→0,7390 /25,87→15,32 |0,7145→0,7413 /28,61→23,06 |
|88 |0,8241→0,8415 /13,75→10,42 |0,7383→0,7545 /14,48→15,68 |0,6781→0,7009 /18,56→19,62 |

El mejor caso es frame0 panel1: IoU+0,259,error−17,67 px. En **2 de12** el IoU baja levemente (frame48 p0,p1) y en **2 de12** el error de landmarks empeora (frame88 p1,p2);se reportan sin ocultar. El error normalizado medio post‑solver es3,1878 % de altura. Aún es un ajuste global sobre una forma/pose propuesta,no un solver de T3.

## Resultado
- **SOL PASA5/5; `SOLVER_MEJORA_ALINEACION`.** Evidencia `t3_rgb_v2/solver_align_R1/{SOLVER_ALIGN_RESULTS.json,SOLVER_ALIGN_RESULTS.npz,RESUMEN_SOLVER.md,VALIDACION_SOL.json}`;SHA `a45f1e59…`. Es el primer consumidor real de la fusión multimodal: optimiza escala/traslación de la propuesta usando silueta y landmarks juntos,y mejora de forma medible ambos errores agregados.
- **Lectura:** el enfoque sinérgico aporta; las dos señales se complementan (casos donde el ajuste de silueta y landmarks negocian). **No valida forma/pose3D/T3**;la forma propuesta sigue siendo inconsistente y el IoU post medio0,722 no alcanza una puerta de validación. R3 bloqueado;T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
