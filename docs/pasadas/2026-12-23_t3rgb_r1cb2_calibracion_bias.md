# Reporte de pasada — 2026-12-23 — T3-RGB R1c-b2: calibración de sesgo de longitudes landmarks↔rig

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; subpaso R1c-b2: probar si un factor de calibración por hueso derivado de T3 sintético (donde RGB y rig son el mismo modelo) corrige la incompatibilidad R1c-b1.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Antes de declarar inservibles los landmarks para pose, prueba la corrección obvia: calibrar el sesgo sistemático landmark↔hueso con renders sintéticos de T3 en los que la verdad es conocida; si no mejora, documenta y no continúes a ciegas.»
- **Entrega verificable:** `tools/trazo_rgb_pose_bias_r1c_b2.py`; `t3_rgb_v2/pose_articulada_R1c/CALIBRACION_SESGO_R1CB2.json`; reporte/estado. No se ajustan aún rotaciones ni morphs.
- **Prueba de aceptación (R1c-b2-1–R1c-b2-4):** usar12 vistas sintéticas S00_base con landmarks A1 y R1c-a; estimar por vista la escala global y sesgo mediano por hueso de las8 extremidades; aplicar ese sesgo a los ratios reales R1c-b1; reportar antes/después (mediana, p5–p95, fracción>1,05, fracción<0,70, residuo relativo). **No se declara éxito por ejecutar**: capacidad `CALIBRACION_DE_SESGO_INSUFICIENTE` si no reduce sustancialmente dispersión/fracción>1,05 en giro/Gemini. Integridad T3/app/R0/R0b/R1c-b1 intactos; sin estimación de proporciones.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; diagnóstico CLI, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** ratios2D vs huesos T3; no anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4 diagnóstico; éxito de calibración condicional y se reporta aparte. **Reutiliza:** A1 landmarks sintéticos, R1c-a RIG_JOINTS_MAP, R1c-b1 ratios, R0b. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1c-b2-1: insumos R1c-a,b1 y12 vistas sintéticas S00_base leídos. PASS.
- [x] R1c-b2-2: sesgo sintético por hueso calculado: upperarm L/R0,878/0,863; forearm L/R0,766/0,755; thigh L/R1,173; shin L/R0,963/0,971 (medianas); rangos por vista amplios (forearm0,45–0,99). PASS.
- [x] R1c-b2-3: aplicado a reales; no reduce dispersión. PASS como reporte.
- [x] R1c-b2-4: sin pose3D/morphs; T3/app/R0/R0b/R1c-b1 intactos. PASS.

Antes→después de calibrar por hueso:

| Vídeo | Mediana antes→después | p05–p95 antes→después | Fracción>1,05 antes→después | Fracción<0,70 |
|---|---|---|---|---:|
| Giro |1,310→1,360 |0,263–1,641→0,273–1,916 |74,49 %→69,96 % |24,9→24,7 % |
| Gemini |1,408→1,412 |0,117–1,621→0,121–1,925 |74,41 %→74,82 % |25→25 % |
| Raphael |1,010→1,015 |0,882–1,138→0,881–1,319 |36,57 %→48,99 % |0 % |

**Decisión `CALIBRACION_DE_SESGO_INSUFICIENTE`:** no mejora la compatibilidad; la dispersión/p95 y la cola>1,05 empeoran en giro/Gemini y también en Raphael. Un sesgo sintético constante por hueso no corrige la variación dependiente de vista/pose/oclusión/ropa.

## Resultado
- **R1c-b2 PASA4/4 como diagnóstico, pero calibración NO SATISFACTORIA.** Evidencia `CALIBRACION_SESGO_R1CB2.json`, SHA `ddce8577…`; validación `VALIDACION_R1CB2.json`.
- **R1c (pose articulada guiada por landmarks RTMW) queda NO SUFICIENTE con la evidencia actual:** R1/R1b fallaron por similitud; R1c-b1 encontró longitudes incompatibles; R1c-b2 no las corrige. No se debe ajustar el rig T3 a ciegas ni pasar a R3. T3/app intactos.
- **Siguiendo el estándar, se para esta dirección de pose por landmarks.** Próxima alternativa si se decide continuar: reformular pose **silueta-dominante** (optimización de silueta/bordes con el rig y landmarks solo como inicialización débil) o conseguir una fuente/captura controlada con pose-calibración o ground truth; no implementada en esta pasada.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
