# Reporte de pasada — 2026-12-23 — T3-RGB R1c-b1: compatibilidad cinemática landmarks↔rig T3

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; subpaso R1c-b1 dentro de R1c (pose articulada), usando **sólo cuerpo** (prioridad del usuario).
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Antes de ajustar rotaciones con el rig, comprueba si las longitudes de huesos observadas en R0b son coherentes con las longitudes reales de malla T3 R1c-a y cuánto se acortan por proyección/pose; identifica qué articulaciones corporales son fiables y cuáles no.»
- **Entrega verificable:** `tools/trazo_rgb_pose_kinematics_r1c_b1.py`; `t3_rgb_v2/pose_articulada_R1c/COMPATIBILIDAD_CINEMATICA_R1CB1.json` con ratios por detección de8 huesos de extremidades (upperarm,forearm,thigh,shin L/R) frente a longitudes T3 reales, escala global por detección, factor de acortamiento2D y cobertura; actualización de estado.
- **Prueba de aceptación (R1c-b1-1–R1c-b1-4):**
  - R1c-b1-1: insumos reales R1c-a (8 longitudes de extremidades normalizadas) y R0b (bone_length_norm) sin verdad de morphs.
  - R1c-b1-2: para detecciones con los8 huesos válidos, ajustar una escala global s (mínimos cuadrados) y guardar ratio_obs/(s*L_T3 por lado); no usar cara (face68 excluida).
  - R1c-b1-3: reportar cobertura por vídeo, mediana/p95 de ratio y residual; distinguir acortamiento proyectivo plausible (ratio<1) de alargamiento>1 (posible error de landmark/pose); no declarar por ello pose3D correcta.
  - R1c-b1-4: integridad y límites: no se ajusta todavía rotación por frame ni se estiman morphs; T3/app/R0/R0b/R2 intactos.
  Se exige4/4 del diagnóstico. Si los landmarks no son cinemáticamente compatibles, se documenta y R1c-b2 deberá manejar incertidumbre; no se rebaja ningún umbral.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; diagnóstico CLI, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** ratios de longitudes óseas2D/RIG; no valida anatomía real.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4 diagnóstico; capacidad de pose se decide después. **Herramientas existentes:** R1c-a RIG_JOINTS_MAP, R0b bone_length_norm/bone_valid. **Referencias de la elfa:** no; línea congelada intacta.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1c-b1-1: insumos R1c-a+R0b leídos, sin verdad de morphs. PASS.
- [x] R1c-b1-2: ratios por detección guardados para8 huesos L/R;776/887 detecciones tienen los8 huesos válidos (giro243/311,Gemini212/255,Raphael321/321). PASS.
- [x] R1c-b1-3: resumen por vídeo guardado. PASS como diagnóstico.
- [x] R1c-b1-4: sin rotaciones por frame ni morphs; T3/app/R0/R0b/R2 intactos. PASS.

Resultado de compatibilidad (ratio=longitud2D normalizada/(escala global×longitud real T3 normalizada); ratio<1 acortamiento proyectivo posible, >1.05 inconsistencia):

| Vídeo | Detecciones completas8 | Mediana ratio | p05–p95 | Fracción>1,05 | Fracción<0,70 |
|---|---:|---:|---:|---:|---:|
| Giro |243/311 |1,3100 |0,2631–1,6410 |74,49 % |24,90 % |
| Gemini |212/255 |1,4078 |0,1172–1,6209 |74,41 % |25,00 % |
| Raphael |321/321 |1,0105 |0,8825–1,1382 |36,57 % |0 % |

**Hallazgo:** Raphael estilizado es bastante coherente con una escala global del rig T3; giro real y Gemini wireframe **no**: proporciones de longitudes de extremidades muy dispersas y mediana30–41 % por encima del rig. Puede deberse a que las cabezas de hueso T3 y los landmarks RTMW no son el mismo punto anatómico, a pose/oclusión, ropa o errores. **No se debe ajustar el rig a ciegas con estos12 puntos como si fueran cinemáticamente exactos.**

## Resultado
- **R1c-b1 PASA4/4 como diagnóstico**, pero la compatibilidad cinemática de longitud de extremidades es **NO SATISFACTORIA en giro/Gemini**, aceptable sólo en Raphael estilizado. No se declara pose articulada válida ni se rebaja el estándar.
- **Decisión:** no continuar a un ajuste de rotaciones que confíe en estas longitudes sin corrección. **R1c-b2** deberá calibrar correspondencia punto RTMW↔hueso T3 (offset/escala por articulación) y/o usar la silueta como restricción dominante, con abstención por detección; medir error de pose/silueta en retención. Si no converge, R1c/T3 real queda NO SUFICIENTE y no se abre R3.
- Evidencia: `pose_articulada_R1c/COMPATIBILIDAD_CINEMATICA_R1CB1.json`, `VALIDACION_R1CB1.json`. T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
