# Reporte de pasada — 2026-12-23 — T3-RGB R0b: landmarks reales enriquecidos con descriptores

## COMPROBACIÓN DE ALCANCE (antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; subpaso **R0b** posterior a R0: añadir descriptores geométricos y de apariencia a los landmarks RTMW reales, sin estimar proporciones.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo anatómico:** «Los landmarks con score no bastan como descriptores. Añade a los landmarks reales sus descriptores geométricos (esqueleto normalizado, huesos, escala) y de apariencia local para que la siguiente etapa de pose articulada tenga una observación utilizable y trazable.»
- **Entrega verificable:** `tools/trazo_rgb_landmark_descriptors_r0b.py`; `docs/references/motor_proporciones/t3_rgb_v2/descriptores_R0b/` con tres NPZ enriquecidos (landmarks originales+copia), manifiesto/validación y demo; actualización de plan/estado/progreso.
- **Prueba de aceptación (R0b-1–R0b-5):**
  - R0b-1: leer R0 sin modificarlo; los491 frames/887 detecciones R0 tienen representación en los descriptores; R0 hash intacto.
  - R0b-2: por detección presente, bbox/cuerpo normalizado con centro y altura>0, coordenadas normalizadas finitas; por cada arista esquelética definida, vector/longitud/ángulo finitos si ambos extremos están en cuadro.
  - R0b-3: por landmark en cuadro y con score≥0,30, guardar descriptor de apariencia local RGB/grís (parche7×7 normalizado Z-score) y su validez; reportar cobertura de parche y contraste. Se exige≥95 % de landmarks válidos con parche.
  - R0b-4: NPZ/manifiesto con hashes y rerun determinista de arrays; no se inventan puntos/parches ausentes.
  - R0b-5: no se estima morph ni pose3D; vídeos/T3/banco/R0/app/v1 intactos. Los descriptores son observaciones, no ground truth.
  Se exige5/5. Descriptores de silueta densa (contorno/anchuras) siguen siendo R2; este paso no los sustituye.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; es núcleo CLI, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** no aplica; se miden coberturas de descriptores y residuales de ingeniería, no anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 activo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**5/5; sin verdad de morphs.
- **Herramientas existentes que reutilizo:** R0 landmarks/NPZ/manifiesto, vídeos canónicos, `ESTANDAR_TRANSVERSAL_T3_RGB.md`, aristas pose23 estándar OpenPose/Wholebody.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No; sólo observación RGB local y T3 como referencia de rig, sin modificar malla.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado:** no aplica; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`EN_CURSO_PRODUCTO` — R0b: enriqueciendo landmarks R0 con geometría esquelética normalizada y apariencia local.

## Qué se prepara
- Observación más rica para R1c (rig articulado): huesos normalizados/ángulos para inicializar pose, parches para seguimiento/visibilidad. **No es todavía el estimador de proporciones ni sustituye la silueta densa.**

## Verificación
- [x] **R0b-1:** los tres NPZ enriquecidos cubren **491 frames y887 detecciones** R0; manifiesto R0 SHA `5ebb592f…` intacto. PASS.
- [x] **R0b-2:** geometría completa en **887/887** detecciones: bbox, centro, altura>0 y coordenadas normalizadas finitas para landmarks presentes. Aristas esqueléticas definidas16 por detección; válidas cuando ambos extremos están en cuadro: giro **3956/4976** (media12,72), Gemini **3558/4080** (13,95), Raphael **5136/5136** (16,0). PASS.
- [x] **R0b-3:** parche gris7×7 local normalizado Z-score para landmarks en cuadro con score≥0,30; cobertura de parche **giro4789/4802=99,73 %**, Gemini4508/4517=99,80 %, Raphael7383/7383=100 %. Contraste suficiente98,83–100 %. PASS.
- [x] **R0b-4:** tres NPZ+hashes, `DESCRIPTORES_R0B_MANIFEST.json` SHA `5477593a…`, `VALIDACION_R0B.json`; segunda construcción en memoria reprodujo todos los arrays. PASS.
- [x] **R0b-5:** no se estimó morph/pose3D; vídeos/T3/banco/R0/app/v1 intactos. PASS.

**Contenido añadido por detección/persona:** landmarks originales, bbox/centro/altura, coordenadas normalizadas por altura corporal, vectores/longitudes/ángulos de16 aristas esqueléticas, parche de apariencia local7×7 normalizado y validez/contraste. **Son descriptores observacionales, no verdad de forma ni huesos del rig T3.**

## Resultado y decisión
- **R0b CERRADO5/5.** Se añaden descriptores geométricos y de apariencia a los landmarks reales; aún faltan los descriptores de silueta densa.
- **Siguiente punto a seguir: R2a — extracción de observación de silueta densa RGB por fotograma** (máscara/contorno local BiRefNet-TrazoMeasure y perfiles/anchuras). Es independiente de la pose y servirá para (a) validar/ajustar la pose articulada R1c y (b) aportar la señal de forma que los23 landmarks no dan. No se estimarán proporciones aún.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
