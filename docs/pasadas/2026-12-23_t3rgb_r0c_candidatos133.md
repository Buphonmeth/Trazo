# Reporte de pasada — 2026-12-23 — T3-RGB R0c: catálogo ampliado de landmarks candidatos RTMW133

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; **R0c** autorizado por «hagamos lo adecuado»: guardar los133 keypoints RTMW crudos locales por detección para tener catálogo candidato, sin declararlos útiles aún.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Conserva los candidatos que RTMW ya calcula (cuerpo, pies, cara, manos) con su score/validez para poder elegir por grupos según pruebas; usa el núcleo mapeado al rig para la primera pose y no multiplicques puntos correlacionados como independientes.»
- **Entrega verificable:** `tools/trazo_rgb_observer_onnx_r0c.py`; `t3_rgb_v2/landmarks_R0c/` con3 NPZ de133 keypoints×3 slots×frames y scores, manifiesto por grupos, validación y cobertura. No se ajusta aún pose/proporciones.
- **Prueba de aceptación (R0c-1–R0c-5):**
  - R0c-1: una carga local RTMW/YOLOX ONNX offline;491 frames, hasta3 personas/frame, sin red.
  - R0c-2: por detección133 posiciones xy y133 scores finitos (o ausencia marcada presentFalse/NaN); guardar in_frame133 y nº detecciones. Se exige887 detecciones y133×887 posiciones reportadas.
  - R0c-3: validar coherencia con R0: primeros23 xy/scores idénticos a los guardados R0 en todas las detecciones; si no, fallo. Es control de no haber cambiado modelo/preprocesado.
  - R0c-4: reportar cobertura por grupos (cuerpo17, pies6, cara68, mano izquierda21, mano derecha21) y por score≥0,30/0,50 e in_frame; grupos extra quedan `CANDIDATOS_NO_ADOPTADOS` hasta ablación, no se usan todavía para pose ni forma.
  - R0c-5: integridad/trazabilidad; no verdad de morphs; T3/app/banco/R0/R0b/R2/v1 intactos. Sin estimación.
  Se exige5/5. El núcleo de12 articulaciones del rig sigue siendo base de R1c-b; R0c sólo amplía candidatos.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; observación CLI de núcleo, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** no aplica; cobertura/consistencia de keypoints, no anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**5/5; cobertura alta no equivale a utilidad.
- **Herramientas existentes que reutilizo:** RTMW Wholebody XL/YOLOX local ONNX, R0 imágenes/fotos/detecciones, R0b política de candidatos, R1c-a mapeo rig12. **Referencias de la elfa:** no se usan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R0c-1: RTMW/YOLOX ONNX local una carga offline;491 frames y887 detecciones. PASS.
- [x] R0c-2: **133 posiciones xy +133 scores** por detección;117 971 posiciones reportadas, con present/in_frame explícitos. PASS.
- [x] R0c-3: primeros23 xy/scores **exactamente iguales a R0** en todas las detecciones tras comparación NaN-aware (dif max0,0). La primera comprobación marcó fallo por `NaN != NaN`; se corrigió el comparador a `equal_nan=True` y se reauditó sin reejecutar el modelo. PASS.
- [x] R0c-4: cobertura de candidatos por detección con score≥0,50: body17 medio giro12,04/Gemini13,31/Raphael16,99 de17; pies6 medio0,71/0,20/6,00; cara68 medio16,36/34,38/68,0; mano izquierda21 medio20,29/20,83/20,09; mano derecha21 medio19,82/17,43/20,30. Grupos extra quedan `CANDIDATOS_NO_ADOPTADOS`. PASS.
- [x] R0c-5: sin verdad de morphs ni estimación; T3/app/banco/R0/R0b/R2 intactos. PASS.

**Resultado:** R0c **PASA5/5**, manifiesto SHA `7faa4569…`. La cobertura alta de manos/cara no implica utilidad para proporciones: son puntos correlacionados con la detección y Gemini/giro tienen pies y cara incompletos.

## Resultado
- **R0c CERRADO5/5 como catálogo candidato.** `t3_rgb_v2/landmarks_R0c/` guarda133 keypoints×score por detección, agrupados y con cobertura. No se usan aún para pose/forma.
- **Decisión de uso:** núcleo para R1c-b =12 índices RTMW5–16 mapeados al rig T3 + descriptores R0b + silueta R2. Grupos pies/cara/manos son candidatos; sólo se añadirán tras ablación retenida que muestre mejora de pose/silueta sin empeorar estabilidad. No se cuentan como votos independientes.
- **Siguiente punto:** **R1c-b — ajuste articulado con rig T3 usando núcleo12+silueta**. T3/app intactos; R3 sigue bloqueado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
