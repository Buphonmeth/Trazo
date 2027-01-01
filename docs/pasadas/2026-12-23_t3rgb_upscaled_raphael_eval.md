# Reporte de pasada — 2026-12-23 — T3-RGB: evaluación de muestra Raphael escalada

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; evaluación de un vídeo derivado aportado por el usuario para ver si ayuda a pose/medición. No es R3 ni estimación de morphs.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Estoy probando un vídeo de Raphael pasado por un upscaler para ver si ayuda; revísalo, regístralo sin sobrescribir originales y mide si mejora las observaciones locales locales de landmarks/pose.»
- **Entrega verificable:** copia íntegra del derivado en `docs/references/imagenes_derivadas/` con SHA; `tools/trazo_upscaled_raphael_eval.py`; `t3_rgb_v2/upscaled_eval_Raphael/` con landmarks RTMW107frames, comparación vs Raphael original R0, compatibilidad de8 huesos vs rig T3 y dictamen. No se toca el original canónico.
- **Prueba de aceptación (U1–U5):**
  - U1: `C:\Users\Jesus\Downloads\upscaled-video.mp4` legible107 frames,24 fps,2560×2560, SHA `1596a414…`; copia intacta en trazo y hash coincide. Es derivado, no reemplaza `referencia_video_raphael_tresposiciones_bb2cdb66.mp4`.
  - U2: ejecutar RTMW/YOLOX ONNX local CPU sobre107 frames upscaled, hasta3 personas,23 landmarks/score; guardar NPZ; reportar disponibilidad y scores.
  - U3: comparar con R0 original Raphael: detecciones/frame, landmarks válidos≥0,30/0,50, scores y estabilidad; no asumir mejora por resolución.
  - U4: calcular ratios de longitud de8 huesos frente al rig T3 con mismo método R1c-b1; comparar con original (mediana1,0105,p05–p95 0,8825–1,1382). Dictamen: si no mejora cobertura/consistencia de forma sustancial, usarlo sólo como referencia visual derivada, no como calibración.
  - U5: integridad/no sobrescritura; no se estiman proporciones ni se modifica T3/app/banco/v1. Cualquier mejora de imagen generada por IA se reporta como derivada, no verdad anatómica.
  Se exige5/5. La prueba mide si el escalado ayuda a la cadena local RTMW y su compatibilidad cinemática; no mide verdad anatómica.
- **Prueba en la app nativa:** no aplica; prueba de núcleo.
- **Método de medición de precisión:** cobertura/score RTMW y ratios de longitudes de huesos; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de la evaluación; capacidad de pose se juzga por U2–U4. **Herramientas:** RTMW/YOLOX ONNX local, R0 Raphael original, R0c/R1c-b1. **Referencias de la elfa:** no; original Raphael intacto.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] U1: original usuario107frames,24fps,2560×2560,11 307 706 bytes,SHA `1596a414…`; copia derivada íntegra en `docs/references/imagenes_derivadas/raphael_upscaled_1596a414.mp4` con hash idéntico; original Raphael `bb2cdb66…` intacto. PASS.
- [x] U2: RTMW/YOLOX local ONNX en107/107 frames,321 detecciones; NPZ133 keypoints/score guardado. PASS.
- [x] U3: comparado con R0 original: casi sin cambio; ver tabla. PASS.
- [x] U4: compatibilidad de longitudes comparada con mismo método R1c-b1. PASS.
- [x] U5: sin truth morfológica ni cambios T3/app/v1; original no sobrescrito. PASS.

| Métrica | Original640×640 | Upescalado2560×2560 | Δ |
|---|---:|---:|---:|
| Detecciones/personas |321 |321 |0 |
| Media válidas≥0,50 de23 |22,9907 |22,9969 |+0,0062 |
| Media válidas≥0,50 de12 mapeados |11,9907 |11,9969 |+0,0062 |
| Score medio |0,8562 |0,8545 |−0,0017 |
| Ratio longitud mediano vs rig |1,010469 |1,005305 |−0,005164 |
| Ratio p95 |1,138179 |1,139403 |+0,001224 |
| Fracción ratio>1,05 |36,57 % |38,63 % |+2,06pp |

**Dictamen U: `NO_MEJORA_OBSERVACION_LOCAL`.** A 4× han cambiado muy poco las detecciones: +0,006 puntos válidos por detección (prácticamente ya estaba saturado en22,99/23), score medio ligeramente peor. La mediana de compatibilidad con el rig mejora sólo0,5 puntos porcentuales y el p95/cola>1,05 empeora levemente. **No resuelve la incompatibilidad de pose/rig ni justifica reabrir R3/R1c-b2.** Puede servir como copia visual más nítida para inspección, pero como **derivado IA no es nueva verdad anatómica ni referencia calibrada**.

## Resultado
- **Evaluación U PASA5/5; aporte al motor: NO.** El vídeo upscaled es legible y válido como derivado visual, pero no mejora sustancialmente cobertura/score RTMW ni compatibilidad cinemática. No se reabre la línea de pose guiada por landmarks ni se cambia el estado NO SUFICIENTE de R1c.
- Evidencia: `t3_rgb_v2/upscaled_eval_Raphael/{EVALUACION_UPSCALED_RAPHAEL.json,VALIDACION_EVALUACION_UPSCALED.json,landmarks_upscaled_raphael.npz}`. Original canónico y T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
