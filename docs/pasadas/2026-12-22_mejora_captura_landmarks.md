# Reporte de pasada — 2026-12-22 — Mejora de captura de landmarks con Wholebody full-frame

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — medición estandarizada/calibración de la base.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «mejora la captura de landmarks siguiendo el protocolo, sin hacer trampas y sin mentiras usando lo que tenemos trabajado». La pose local RTMW con crop/Wholebody previa era insuficiente (media 8.786/23, hombros/cadera 60/192). Se busca mejor captura con los mismos checkpoints locales y evaluarla sin cambiar la verdad.
- **Base de trabajo:** `tools/trazo_pose_gait_metrics.py`, RTMW Wholebody XL + YOLOX local (caché local, sin Internet); video original 192 frames; registros previos de alta/baja confianza conservados.
- **Entrega verificable:** mejora de captura: **Wholebody completo sobre el frame y selección de la persona frontal (más a la izquierda)** frente al crop/Wholebody anterior; registro nuevo `docs/references/pose_gait_metrics/POSE_GAIT_INDEX.json` y `POSE_GAIT_REGISTRY.json`; métricas por fotograma, poses y comparativa de variantes; protocolo §27/§28 y estado. Intentos fallidos conservados (bbox directo rechazado, baja confianza).
- **Prueba de aceptación (casos definidos antes de la prueba):** **6 casos**:
  C1 comparar en muestra fija train/holdout variantes locales con verificación estricta de coordenadas dentro de imagen: baseline crop, Wholebody full-left, bbox directo, bbox detector expandido y upscale; no aceptar una variante por scores si las coordenadas colapsan.
  C2 si una variante supera cobertura y plausibilidad, ejecutarla en los 192 frames con umbral 0,30; registrar medias/mín/máx de landmarks válidos y cobertura de hombros, caderas, rodillas, tobillos; contraste con baseline 8.786/media y 60/60 pares.
  C3 reevaluar el proxy de marcha/periodicidad con la nueva captura; si sigue sin validar fase, declararlo y no usarla para geometría.
  C4 conservar registros previos y separar tiers; actualizar índice/DB/estado/UI y registro de métricas; no sobrescribir originales ni inventar datos.
  C5 protocolo §27/§28 y AGENTS: misma máquina, umbral/validación estricta, no aceptar mejora por artefacto de coordenadas, próxima ruta si sigue insuficiente.
  C6 `check_scope`, compilación/tests/selftest; `measurement_fit=false`, R7 0, T8 bloqueado; no se promueve geometría.
  Éxito alto ≥90 % (6/6). Cualquier mejora de captura se reporta con su límite de fase.
- **Método de medición de precisión:** RTMW Wholebody XL local (checkpoint cacheado) + YOLOX local humanoart; inferencia sobre frame completo 1280×720 y elección de la persona con menor media x de hombros/6 primeros puntos (<520, figura frontal). Validez estricta: score≥0,30 y x,y dentro de [0,1280)×[0,720); NaN si falta. Límite: 2D, con ropa/oclusión; no es R1–R6/R7 ni verdad 3D.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa video original y modelos locales; no modifica hull/marcas/originales.
- **Integración en el generador:** registros de pose/marcha y estado de captura serán consumidos por UI/estado; no se aplica a geometría hasta que la fase/pose sea validada.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA` (se ejecuta al consolidar este reporte; la prueba exploratoria se hizo en memoria sin modificar el registro canónico).

## Estado en una línea

`POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA / 6 de 6 casos ejecutados` — captura Wholebody full-frame: 16.385 landmarks/frame vs 8.786; hombros/cadera/rodilla pares192/192, tobillos160/192; proxy de marcha sigue sin validar.

## Pedido literal

> «entonces mejora la captura de landmarks siguiendo el protocolo , sin hacer trampas y sin mentiras usando lo que tenemos trabajado»

## Cambio único

- Captura de landmarks: Wholebody sobre frame completo + selección de persona frontal; sin cambiar umbral de score, sin etiquetar fases no validadas ni aplicar a geometría.

## Resultado

## Resultado

- **C1** true: comparación controlada en muestra fija train+holdout (12 frames) con validez estricta dentro de imagen: baseline Wholebody crop **8.67** landmarks, Wholebody full-frame eligiendo persona frontal **16.0**, bbox detector full→pose 4.42, bbox crop expandido 4.75, crop upscaled×2 8.58. Gana full-frame + persona más a la izquierda. Se rechazó RTMPose directo con bbox fijo [30,0,440,720]: parecía 15.17 pero las coordenadas colapsaban a x≈570 fuera del bbox desde el frame≈80, con scores >0.3; se conserva como `POSE_GAIT_DIRECTBBOX_REJECTED_0_30.json`. El fallo de validación de coordenadas se corrigió antes de concluir; no se aceptó el espejismo.
- **C2** true: nueva captura Wholebody full-frame + persona frontal ejecutada en **192/192 frames**, umbral 0,30, coordenadas full-frame válidas dentro de [0,1280)×[0,720). Media **16.385** landmarks válidos/frame (mín10,máx23) frente a 8.786 del baseline; hombros, caderas y rodillas pares válidos **192/192**; tobillos **160/192**. Mejora real de cobertura.
- **C3** true/límite: el proxy de marcha con nueva captura tiene 160 señales; **159 transition_proxy, 1 right_stance_left_swing_proxy, 32 unknown**; step_signal −0.06936..+0.03347; pico espectral en 192 frames (8 s, clip completo), correlación con flujo .0578. Sigue **NO validado** y no se usa para geometría ni se bajan umbrales a ciegas.
- **C4** true: registros conservados/renombrados: `POSE_GAIT_BASELINE_WHOLEBODY_0_30.json`, `POSE_GAIT_EXPLORATORY_WHOLEBODY_0_10.json`, `POSE_GAIT_DIRECTBBOX_REJECTED_0_30.json`, nuevo `POSE_GAIT_IMPROVED_WHOLEBODY_FULL_0_30.json` y `POSE_GAIT_IMPROVED_WHOLEBODY_FULL_0_30.csv`/npz; índice v2 `POSE_GAIT_INDEX.json` con estado `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`; DB/UI (97 campos) actualizados. No se inventaron puntos ni se tocaron originales.
- **C5** true: protocolo §28 y AGENTS documentan Wholebody full-frame, selección persona frontal, validez estricta de coordenadas, rechazo del bbox directo por colapso y proxy de marcha no validado; gates false.
- **C6** true: `check_scope` PASA; py_compile OK; tests previos 65 OK/selftest 54 OK (sin cambio C); `measurement_fit=false`, R7 0, T8 bloqueado. UI status `pose_status=POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`, `pose_high_valid_mean=16.385`, `pose_gait_validated=0`.
- **Resultado 6/6** de la mejora de captura; **la fase de marcha NO está validada y no se ajustó geometría**. Próximo paso: definir hipótesis de fase específicas (ángulos de rodilla/cadera, detector de apoyo) antes de probar; no usar umbral a ciegas ni presentar captura mejorada como verdad 3D/R1–R6/R7.
