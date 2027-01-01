# Reporte de pasada — 2026-12-23 — T3-RGB R2b: lote adicional de siluetas densas

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; **R2b**.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Amplía la cobertura de silueta densa donde faltaba: Gemini y Raphael tienen muy pocos frames. Usa BiRefNet ONNX local en un lote fijado antes de probar; no reentrenes ni estimes proporciones.»
- **Entrega verificable:** `tools/trazo_rgb_silhouette_batch_r2b.py`; `t3_rgb_v2/silueta_densa_R2b/` con máscaras locales nuevas, NPZ de descriptores densos (2048pts/101 anchuras), manifiesto/validación.
- **Prueba de aceptación (R2b-1–R2b-5):**
  - R2b-1: una carga de BiRefNet ONNX local CPU, offline; generar máscara para22 frames nuevos predefinidos: Gemini12 frames wireframe `[64,72,80,88,104,112,120,136,144,160,168,176]`; Raphael10 frames `[8,16,24,32,40,56,72,80,96,104]`; no repetir los ya existentes.
  - R2b-2: cada máscara nueva no vacía y con foreground fracción razonable; guardar hashes; reportar errores si alguno.
  - R2b-3: extraer descriptores densos (R2a:contorno2048pts,101 anchuras) desde nuevas máscaras; en componentes limpios (Raphael) reconstrucción de silueta exterior rellenada≥0,995; Gemini wireframe con huecos se marca y reporta.
  - R2b-4: cobertura total resultante: giro60 + Gemini4+12 + Raphael4+10 =90 frames únicos por vídeo sumados de491 (18,33 %). **Sigue siendo parcial** para entrenar R3; se declara.
  - R2b-5: sin verdad de morphs ni modificación T3/vídeos/R0/R0b/R2a/app/v1.
  Se exige5/5.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; extracción CLI de observación, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** IoU de reconstrucción de contorno/cobertura; no anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5; cobertura completa no se afirma.
- **Herramientas existentes que reutilizo:** BiRefNet ONNX local `dist/measure/birefnet-general-lite.onnx`, R2a descriptor/función resample, R0/R0b. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R2b-1: BiRefNet ONNX local cargado una vez; 22/22 frames nuevos generados (Gemini12 wireframe, Raphael10 full-frame triptych). PASS.
- [x] R2b-2: todas las máscaras nuevas no vacías y con fracción de foreground entre0,001 y0,9; hashes en manifiesto. PASS.
- [x] R2b-3: **42 descriptores nuevos**: Gemini12 (wireframe con huecos, IoU reconstrucción exterior0,99885–1,0, relleno/foreground hasta1,2678 marcado), Raphael30 (limpios, IoU mínimo **0,99949071**≥0,995). PASS.
- [x] R2b-4: cobertura total **90 frames únicos por vídeo sumados de491=18,33 %** (68 previos+22); sigue `PARCIAL_NO_SUFICIENTE_PARA_R3`. PASS como reporte honesto.
- [x] R2b-5: sin verdad de morphs; T3/vídeos/R0/R0b/R2a/app/v1 intactos. PASS.

**Resultado:** R2b **PASA5/5 como lote adicional**. Tiempo BiRefNet local≈276 s. Manifiesto SHA `7834d46d…`.

## Resultado
- **R2b CERRADO5/5.** `t3_rgb_v2/silueta_densa_R2b/` contiene máscaras nuevas NPZ por vídeo + descriptores densos + validación. Cobertura de13,85 % a18,33 %, aún insuficiente para todo el vídeo.
- **Siguiente punto:** **R1c — pose articulada con el rig de T3** sobre el subconjunto emparejado que ya tiene landmarks+descriptores R0b y silueta R2; usar el rig163 huesos, primero forma base y pose, con error por landmark y coherencia con silueta. No se estiman proporciones R3 ni se afirma cobertura completa. T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
