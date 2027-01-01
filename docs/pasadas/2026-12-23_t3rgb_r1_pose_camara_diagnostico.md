# Reporte de pasada — 2026-12-23 — T3-RGB R1: diagnóstico de pose/cámara 2D por detección

## COMPROBACIÓN DE ALCANCE (se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — rama RGB autorizada; subpaso **R1** del [`PLAN_ACCION_T3_RGB.md`](../PLAN_ACCION_T3_RGB.md).
- **Fase del PLAN_PRODUCTO:** `4` (Parte 4 / T3 vídeo real).
- **Historia de usuario / objetivo:** comprobar si los landmarks reales R0 pueden alinearse de forma fiable con plantillas RTMW de la pose T3 sintética para estimar orientación/cámara2D y excluir detecciones malas.
- **Entrega verificable:** `tools/trazo_rgb_pose_camera_r1.py`; `t3_rgb_v2/pose_camara_R1/` con filas por detección (frame, slot, plantilla/azimut, nº puntos comunes, RMS/max px, escala/rotación, inliers, calidad) + manifiesto/validación; actualización de control/estado/progreso.
- **Prueba de aceptación (R1-1–R1-5 predeterminada):**
  - R1-1: usar los887 registros R0 de los491 frames; plantillas RTMW T3 de S00_base en los12 azimuts del banco A1; no usar verdad de morphs del vídeo.
  - R1-2: por cada detección, emparejar puntos comunes con score≥0,50; similitud2D con Kabsch/Umeyama sin reflexión (escala+rotación+traslación) ajustada a todos los comunes; elegir la plantilla de menor RMS; guardar todos los errores y nº comunes.
  - R1-3: declarar **buena alineación** si ncomunes≥8, RMS≤4,0 px y fracción de puntos con error≤6 px≥0,80. Es un criterio de pose2D estricto predefinido, no de anatomía.
  - R1-4: reportar por vídeo cuántas detecciones/frames cumplen; **capacidad de pose2D suficiente para continuar R2 sólo si cada vídeo tiene≥70 % de detecciones buenas y≥1 frame bueno**. Si falla, estado `POSE_CAMARA_2D_NO_SUFICIENTE_PARA_R2` y no se avanza a estimar. El umbral no se cambia tras el resultado.
  - R1-5: documentar límites de la plantilla (puede haber diferencias de pose A vs caminar, ropa/estilo/oclusión, etiquetas izquierda/derecha); no declarar cámara/pose3D validada ni pasar a R2 con esta evidencia. Integridad de R0/vídeos/T3/banco/app intacta.
  Se exige **5/5 del diagnóstico documental**; aun así la capacidad real puede ser NO SUFICIENTE. No es un PASS de estimación.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no aplica; T4 pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** residual de similitud2D en px, no anatomía/R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO, `measurement_fit=false`, R7 0/368233; R1–R6 no validados.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**5/5 de auditoría; capacidad R1 según R1-4. **Herramientas existentes que reutilizo:** R0 landmarks, A1 semantic landmarks S00_base az0–330, `ESTANDAR_TRANSVERSAL_T3_RGB.md`. **¿Usa referencias de la elfa?** No. Línea congelada intacta.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`EN_CURSO_PRODUCTO` — R1 diagnóstico pose/cámara2D con landmarks reales R0 y plantillas T3, sin estimar proporciones.

## Verificación
- [x] **R1-1 — insumos:**887 detecciones R0/491 frames y12 plantillas S00_base az0–330 usadas; sin verdad de morphs del vídeo. PASS.
- [x] **R1-2 — similitud2D:** se ajustaron **883/887** detecciones (310 giro,252 Gemini,321 Raphael);4 quedaron con<8 puntos comunes score≥0,50 y se marcaron no ajustadas. Se guardaron azimut de plantilla más cercana, RMS/max, inliers, escala/rotación/traslación. La función Umeyama se autocomprobó con una similitud sintética: recupera escala/rotación y residual≈1e-13 (no es un error de implementación). PASS.
- [x] **R1-3 — criterio de buena alineación:** **0/887 detecciones buenas**. RMS mediano: giro **63,25 px** (mín42,55), Gemini **64,65 px** (mín46,85), Raphael **30,77 px** (mín21,49); fracción mediana de inliers≤6 px=**0,0** en los3. Ninguna llega a RMS≤4 px ni inliers≥0,80. PASS como reporte del criterio.
- [x] **R1-4 — capacidad:** ningún vídeo alcanza≥70 % de detecciones buenas (0 % en los3 y0 frames buenos). **`POSE_CAMARA_2D_NO_SUFICIENTE_PARA_R2`.** PASS como aplicación del criterio, NO como capacidad.
- [x] **R1-5 — integridad/límites:** no se estimaron proporciones ni pose3D validada; T3/banco/app/R0 intactos. PASS.

**Resultado:** auditoría R1 **PASA5/5** como diagnóstico, pero **capacidad R1 NO SUFICIENTE**. La plantilla T3 S00_base (pose sintética A-ish, cuerpo de arcilla) no se alinea por similitud2D global con el vídeo real (caminar/poses, ropa, estilo Gemini/Raphael): residuales decenas de píxeles. No se permite pasar a R2/R3 para estimar morphs con esta base; primero habría que rediseñar la normalización de pose (modelo articulado/regiones estables o pose3D del rig), no relajar el umbral.

## Resultado y decisión
- **Aplicado:** diagnóstico R1 en `t3_rgb_v2/pose_camara_R1/` (`POSE_CAMARA_R1_MANIFEST.json`, `VALIDACION_R1.json`, filas NPZ por vídeo). No se estimó proporción ni se creó malla.
- **Porcentaje:** auditoría5/5; capacidad pose2D:0/887 detecciones buenas, **NO SUFICIENTE**. 
- **Decisión:** R1 no se promociona. R2 silueta densa/R3 estimador RGB quedan **BLOQUEADOS hasta resolver pose normalización**. El hito R0 sigue válido como observación; no hereda capacidad de pose.
- **Siguiente paso:** dentro de B, plantear una normalización pose-consciente (p. ej. landmarks por regiones/articulaciones del rig, o estimación de pose/cámara usando geometría3D del T3 y no una similitud global). No se implementa otra variante en esta pasada; el umbral y el fracaso se conservan.

## Registro de alcance
- Nueva observación/analítica de pose; no malla, no app. Evita heredar el PASS de R0 como si fuera pose/cámara correcta.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
