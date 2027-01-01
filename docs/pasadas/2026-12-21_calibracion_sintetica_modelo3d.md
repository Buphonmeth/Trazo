# Reporte de pasada — 2026-12-21 — Calibración sintética con modelo 3D conocido y muchas vistas

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / medición estandarizada y calibración.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero probar la malla y el medidor colocándolos sobre un modelo 3D conocido y renderizando muchas fotos del mismo modelo para calibrar, ver qué se puede inferir con las mediciones y hacerlas más fiables, ampliando el registro de medidas y actualizando el protocolo.»
- **Entrega verificable:** phantom local T3 rigado elegido y documentado como verdad sintética (no base aprobada); 24 renders ortográficos con cámara/escala/pose fijas (cada 15° de azimut) y sus máscaras alfa; imágenes de entrada compuestas sobre fondo neutro; TrazoMeasure local sobre las 24 fotos; comparación contra la verdad alfa (IoU, borde, foreground) y de anchuras densas a 401 alturas; inferencia multi-vista de anchuras ortogonales mediante modelo elíptico a 21 alturas; registro/NPZ/CSV ampliado; informe de calibración; protocolo §21/AGENTS.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 phantom local definido por SHA y parámetros; no se presenta como base validada;
  C2 ≥24 renders del mismo modelo con cámara ortográfica, escala/pose fijas, azimuts documentados y máscaras alfa de verdad;
  C3 cada foto procesada por el medidor local (BiRefNet ONNX local) sin Internet; máscara medida guardada por vista;
  C4 comparación medida vs verdad: IoU, borde, foreground; agregados y peores vistas;
  C5 anchuras densas medidas vs verdad a 401 alturas por vista: MAE, sesgo, p95 y peores filas/vistas;
  C6 inferencia multi-vista: ajuste elíptico por altura con las 24 anchuras medidas → anchuras inferidas frontal/sagital comparadas con la verdad; se documenta dónde la inferencia es útil y sus límites;
  C7 registro sintético ampliado (JSON+NPZ+CSV), informe, protocolo §21/AGENTS con reglas de calibración; no se cambia la base ni R1–R6/R7;
  C8 `check_scope`, tests/selftest; `measurement_fit` sigue false, R7 0, T8 bloqueado.
  Éxito alto ≥90 % (8/8). La exactitud de las medidas se reporta como resultado, no se oculta para inflar casos.
- **Prueba en la app nativa:** no es una acción de UI; es calibración BASE con el worker TrazoMeasure nativo y código local. La app sigue bloqueada para Personaje 3D.
- **Método de medición de precisión:** verdad = alpha del render del modelo 3D conocido (misma pose, cámara ortográfica, escala fija, 512×768, 24 azimuts cada 15°). Medida = TrazoMeasure.exe local BiRefNet ONNX CPU + anchuras densas a 401 filas normalizadas; sin usar verdad alfa para corregir la medida. Inferencia multi-vista = ajuste de elipse por mínimos cuadrados a las anchuras medidas; no es anatomía 3D real, es una aproximación de soporte transversal. Se reportan px, normalizados y error.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 no validados; R7 0 aplicadas. El phantom MPFB no es base aprobada ni sus siluetas equivalen a R1–R6. Esta pasada calibra el instrumento de medición, no valida el cuerpo.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aporta marcas ni modifica la malla base; el phantom T3 es un modelo 3D local con texturas/rig existentes, usado como verdad sintética de calibración.
- **Integración en el generador (obligatoria):** el registro de calibración sintética y sus sesgos/incertidumbres se usarán para interpretar con más precisión las mediciones de las referencias; no cambia el modelo canónico.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas. La calibración no sustituye R7.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CALIBRACION_SINTETICA_COMPLETADA / 8 de 8` — phantom T3 + 24 vistas ortográficas; IoU .9926, MAE anchura 1.07px; inferencia frontal 2.42px, sagital 13.15px NO FIABLE; registro y protocolo §21 actualizados.

## Pedido literal

> «todo siguiendo el protocolo: creo que la malla debes probarla colocandola en un modelo 3d y muchas fotos del mismo modelo 3d para calibrarla y ver lo que se puede inferir por las mediciones para poder hacer mas fiables las medidas y expandir el registro de las medidas de la malla y actualizar el protocolo»

## Cambio único

- Calibración del medidor con phantom 3D local y 24 vistas sintéticas con verdad alfa; registro ampliado e inferencia de anchuras; protocolo §21. No se modifica la malla base ni se desbloquea el gate.

## Resultado

## Resultado

- **C1** true: phantom `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`, SHA-256 `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; documentado como MPFB T3 rigado usado SOLO como verdad sintética, no base aprobada; no se usa para R1–R6/R7.
- **C2** true: **24 renders** (`docs/references/synthetic_calibration/renders/az000…az345_rgba.png`), cámara ortográfica órbita Z, radio 5, centro z=0,85353, ortho_scale 1.9, 512×768, 8 muestras, misma pose/escala, azimuts 0°…345° cada 15°; alfa RGBA = verdad de silueta; bbox de prueba con márgenes correctos. Las primeras pruebas con ortho 1.55 tocaban bordes y se corrigieron a 1.9 antes de calibrar.
- **C3** true: **24/24 vistas** procesadas sin errores con `dist/measure/TrazoMeasure.exe` BiRefNet ONNX local CPU; se guardaron inputs compuestos, alfales GT, máscaras medidas BMP y JSON de medida por vista; sin Internet y sin usar alfa para corregir la máscara.
- **C4** true: IoU medio **0,99260**, mínimo **0,99138**, máximo **0,99343**; borde mediano 0 px en todas, p95 medio 1,0 px/máx 1,0; 24/24 sin errores. La máscara medida tiende a ser levemente mayor (sesgo positivo).
- **C5** true: error absoluto medio de anchura a 401 alturas **1,070 px** (máx. de vista 1,237 px, az150°); sesgo +0,272…+0,920 px, media +0,608 px; se guardan arrays 24×401 GT/medidas (`calibration_measurements.npz`) y `view_metrics.csv`. Peor vista y peores alturas documentadas.
- **C6** true: inferencia elíptica a 19 alturas (5–95 % cada 5 %): error frontal mediano **2,418 px** (media 2,224, máx. 6,912 px a 65 %); error sagital mediano **13,148 px** (media 13,656, máx. 26,934 px a 90 %); R² mediano 0,9742, mínimo 0,3093. Conclusión honesta: anchura frontal razonablemente inferible (~2,4 px), **profundidad sagital NO FIABLE** con este método; no se usa como anatomía. `ellipse_inference.csv` y registro.
- **C7** true: registro `SYNTHETIC_CALIBRATION_REGISTRY.json` (24 vistas, agregados, inferencias, límites), NPZ, CSV, `CALIBRATION_REPORT.md`, sección de calibración en TrazoReview, campo `synthetic_calibration` en `REFERENCE_DB`; protocolo §21 y AGENTS documentan método, mínimo 24 vistas, verdad alfa, reglas de inferencia, no usar sagital inferida como R1–R6 y no entrenar IA sin control. No se cambia la base ni R7.
- **C8** true: `check_scope` PASA; `calibrate_synthetic_phantom.py`/renderer/worker/review compilan; worker exit 0; 65 tests y selftest 54 OK (sin cambios C); `measurement_fit=false`, bloquean r7_marks+measurement_fit, R7 0 aplicadas, T8 bloqueado, UI Personaje 3D bloqueada. La app no cambia C: usa worker actualizado. Ratón real pendiente por CUA.
- **Resultado 8/8 = 100 %**. **Calibración sintética lograda**: la tubería de silueta/anchura es precisa en condiciones controladas; la inferencia de profundidad por elipses no es fiable. Queda pendiente validar con fotos reales y R7; no se convierte el phantom en base aprobada.
