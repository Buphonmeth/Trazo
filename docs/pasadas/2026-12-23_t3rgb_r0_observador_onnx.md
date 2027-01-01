# Reporte de pasada — 2026-12-23 — T3-RGB R0: observador ONNX local de landmarks

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — rama B autorizada por el usuario: rediseñar el estimador para observación RGB real usando ONNX locales. Primer subpaso **R0 del [`PLAN_ACCION_T3_RGB.md`](../PLAN_ACCION_T3_RGB.md)**: observador de landmarks ONNX.
- **Fase del PLAN_PRODUCTO:** `4` (Parte 4/T3 vídeo real).
- **Historia de usuario / objetivo:** «Usa los ONNX locales para construir la observación RGB real que necesita el nuevo estimador, extrayendo landmarks con score en todos los frames de los vídeos disponibles y midiendo su cobertura; no intentes reutilizar correspondencias sintéticas de retícula interna.»
- **Entrega verificable:** `tools/trazo_rgb_observer_onnx.py`; `docs/references/motor_proporciones/t3_rgb_v2/observaciones_R0/` con NPZ por los3 vídeos, manifiesto JSON, validación R0 y demo visual; reporte/estado/progreso. No se entrena ni se estima proporción real todavía.
- **Prueba de aceptación (R0-1–R0-5 definidos en el plan antes de editar):** 1 carga local ONNX y491 frames procesados; hasta3 personas/frame con23 landmarks con score; cobertura≥90 % frames con al menos una persona por vídeo; salida NPZ/manifiesto/hashes/demo; T3/vídeos/banco/C/D/E/app/v1 intactos. **5/5**.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica aún: R0 es observador de núcleo en CLI; T4 nativa pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica; R0 mide cobertura/score de landmarks ONNX, no precisión anatómica ni proporciones.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** R0 5/5; si cobertura<90 % en algún vídeo, se registra limitación y no se avanza a R1 sin corregir.
- **Herramientas existentes que reutilizo:** RTMW Wholebody XL/YOLOX ONNX locales vía `rtmlib`/onnxruntime CPU (`trazo_fit.detect_landmarks` como referencia de carga local), opencv lectura de los3 MP4 canónicos, inventario F1. No se usa BiRefNet en R0 (se conserva como fase R2).
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; se procesan los vídeos de referencia locales; no se modifica malla ni línea congelada.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; observación de núcleo.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T3-RGB R0 en curso; rama B abierta; T3 real aún sin estimación.

## Pedido literal del usuario

> B — rediseñar el estimador para observación RGB real usando estos ONNX locales

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** observación RGB real fiable (landmarks multi-persona con score) como entrada de una arquitectura nueva, no del estimador C de retícula sintética.
- **Opciones presentadas:** B autorizada; se ejecuta sólo R0. R1–R5 quedan pendientes; no se declara estimador real ni producto.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script, carpeta nueva `t3_rgb_v2/observaciones_R0/`, plan/reporte/estado. No se modifica código C/D/E ni activos.
- **Estado en `docs/ESTADO_ACTUAL.md`:** T2 v2 sintético confirmado18 estados; F0/F1 T3 real bloqueados; usuario elige B (rediseño RGB con ONNX).
- **Bloqueo o intento anterior que se evita:** no reutilizar correspondencias de retícula interna A2/E (son sintéticas/etiquetadas desde verdad); no promediar paneles no simultáneos; no usar landmarks como verdad de morphs.

## Cambio único

- **Qué se cambia:** se crea el observador ONNX R0 que lee todos los frames de los3 vídeos y guarda hasta3 personas por frame con23 landmarks/score/in_frame y recuentos de cobertura. Es el primer activo nuevo de la rama RGB.
- **Qué no se toca:** vídeos originales, T3, banco sintético, observaciones A1–E, estimador C/D/E, app, v1. No se modifica `measurement_fit`.
- **Parámetros/valores concretos:** modelo Wholebody local `to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu"`; `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `HF_DATASETS_OFFLINE=1`; una instancia del modelo en todo el proceso; lectura RGB/BGR a través de OpenCV de los MP4 originales; hasta3 detecciones por frame ordenadas por x; por detección primeros23 keypoints con score crudo; `in_frame` exige coords dentro del frame; umbrales de reporte0,30/0,50; no se reescala ni corrige la máscara en R0. Se guardan slots fijos3 con `present`; ausentes NaN/scoreNaN.
- **Copia de seguridad/rollback:** solo salidas nuevas en `t3_rgb_v2/observaciones_R0/`; si falla cobertura se conserva como diagnóstico y no se avanza a R1.

## Verificación

- [x] **R0-1 — modelo local/frames:** `model_instantiations=1` Wholebody+YOLOX ONNX CPU offline; **491/491 frames** leídos y procesados (192 giro+192 Gemini+107 Raphael), sin descargas. PASS.
- [x] **R0-2 — slots/landmarks:** hasta3 personas por frame; por detección23 puntos con score crudo e `in_frame`; **887 detecciones/personas** en total,20 401 posiciones de landmarks reportadas. Giro:311 personas (hist frame0/1/2/3=0/132/1/59); Gemini:255 (0/160/1/31); Raphael:321 (0/0/0/107). Las ausencias son NaN/presentFalse, no se rellenan. PASS.
- [x] **R0-3 — cobertura:** los3 vídeos tienen **100 %** de frames con al menos una persona detectada. Landmarks válidos en cuadro con score≥0,30 por persona detectada: giro **15,4405**, Gemini **17,7137**, Raphael **23,0000**; con score≥0,50: giro12,7524,Gemini13,5020,Raphael22,9907. El primer slot del giro reproduce la media histórica16,3854 (mín10,máx23), lo que respalda coherencia. PASS.
- [x] **R0-4 — trazabilidad/demo:** tres NPZ+hashes, `OBSERVACIONES_R0_MANIFEST.json` SHA `5ebb592f…`, `VALIDACION_R0.json`, demo por vídeo sobre el frame con más personas detectadas. PASS.
- [x] **R0-5 — integridad/alcance:** no se usó verdad de morphs; no se modificaron vídeos, T3, banco, C/D/E, app ni v1. R0 sólo mide observación/cobertura; no es estimación ni validación anatómica. PASS.

**Resultado:** R0 **5/5 PASA**. Se dispone por fin de observación RGB real local y uniforme sobre los3 vídeos: landmarks multi-persona para los491 frames. Es una base válida para afrontar R1 pose/cámara, pero **no demuestra por sí sola proporciones ni resuelve la pose/sincronía de paneles**.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado `tools/trazo_rgb_observer_onnx.py` y `t3_rgb_v2/observaciones_R0/` con landmarks ONNX reales de los491 frames de los3 vídeos, manifiesto/validación/demos. Queda pendiente R1 pose/cámara por frame/panel, R2 silueta densa, R3 estimador RGB, R4 validación real multi-fotograma y R5 salida/app. **No existe aún estimación real de proporciones.**
- **Porcentaje de éxito medido:** **R0 5/5**; cobertura de detección100 % en los3 vídeos. No es porcentaje de acierto de proporciones.
- **Decisión:** R0 **CERRADO**; rama B pasa a R1. No se reabre C ni se presenta observación como verdad morfológica. T3 real sigue sin salida `.blend/.glb`.
- **Siguiente paso:** **R1 — normalización pose/cámara por frame y por panel**: separar/agrupar paneles sincronizados, estimar pose3D/cámara T3 con error por frame, excluir no fiables y modelar movimiento/fase. No se abre R2/R3 sin cerrar R1.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T3-RGB R0, Fase4: observador real de la nueva arquitectura autorizada B.
- **Activo reutilizable o capacidad de usuario que queda disponible:** observación RGB ONNX de landmarks multi-persona sobre los3 vídeos (`t3_rgb_v2/observaciones_R0/`); es activo de núcleo, no UI ni capacidad final.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se empieza por la observación real que faltaba, sin saltar a estimar.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
