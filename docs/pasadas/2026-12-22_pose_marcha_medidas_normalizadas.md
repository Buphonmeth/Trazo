# Reporte de pasada — 2026-12-22 — Pose local por fotograma, proxy de marcha y registro de medidas normalizadas

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — medición estandarizada/calibración de la base; consume T2–T7 como evidencia.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Continuar con lo siguiente según el protocolo y con las mejoras que hemos hecho: obtener pose/landmarks locales por fotograma, separar fases de marcha, medir en coordenadas ligadas a la pose, reservar holdout temporal y ampliar el protocolo y el registro de métricas.»
- **Antecedente:** la auditoría §26 demostró movimiento (192 frames; flujo piernas frente .4893 px; hull frame0 .9907→frame25 .9336) e invalidó los ajustes v0.1/v0.2 como medidas de forma. No se puede seguir midiendo anchuras globales como si fuera una pose fija.
- **Entrega verificable:** `tools/trazo_pose_gait_metrics.py` que ejecuta RTMW Wholebody XL local (caché local, sin Internet) en una sola carga por el panel frontal de los 192 fotogramas; guarda por fotograma 23 puntos con score/validez, trayectorias de hombros/cadera/rodillas/tobillos, `step_signal` normalizado (diferencia de tobillos), proxy de fase con confianza explícita y ausentes=null; calcula medidas ligadas a pose (ancho hombros, ancho cadera, cadera/hombro, longitud tronco/hombro, muslo y pierna normalizados por tronco) por fotograma y por fase; divide registro temporal train 0–95 / holdout 96–191; salida `docs/references/pose_gait_metrics/POSE_GAIT_REGISTRY.json`, NPZ, CSV, overlays de diagnóstico; `docs/references/video_motion_audit/POSE_METRICS_REGISTRY.json` o ruta equivalente enlazada; protocolo §27 y AGENTS; UI/estado.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 RTMW local reutilizando una instancia, 192/192 fotogramas intentados; 23 landmarks por fotograma con score/validez/ausente=null; no se inventan puntos; se registra tasa de validez de tobillos/rodillas/cadera/hombros.
  C2 serie temporal de `step_signal` (diferencia de tobillos normalizada) y proxy de fase (`left_swing_proxy`, `right_swing_proxy`, `transition_proxy`, `unknown`) con umbral/histéresis documentados; se evalúa periodicidad y fuerza espectral; no se llama “fase clínica validada”.
  C3 medidas ligadas a pose por fotograma: shoulder_width_px, hip_width_px, hip_over_shoulder, torso_len_over_shoulder, thigh_* / torso, shin_* / torso, ankle_x_span_over_shoulder, ankle_y_diff_over_torso; válidas solo con landmarks de score/validez suficiente; null si falta algún punto.
  C4 agregados por proxy de fase y por split temporal (train 0–95 / holdout 96–191); se declara que el proxy de marcha debe validarse antes de usarlo para ajuste; si no es fiable, se registra el límite y no se usa para corregir geometría.
  C5 registro ampliado de métricas con procedencia, modelo, scores, timestamps, versiones, split temporal y hashes; no se sustituye la fuente canónica ni los registros previos; `measurement_fit=false`, R7 0, T8 bloqueado.
  C6 protocolo §27 y AGENTS: prioridad de pose/landmarks locales, holdout temporal, prohibición de anchuras globales mezcladas por fase, separar entrenamiento/validación y no presentar 2D como 3D/R1–R6/R7.
  C7 `check_scope`, compilación/tests/selftest, estado/UI actualizado; no se promueve geometría.
  Éxito alto ≥90 % (7/7). Metricas de fiabilidad del proxy se reportan como resultado; si son bajas no se oculta en un “éxito” de forma.
- **Prueba en la app nativa:** se enlaza el nuevo registro en UI Módulos (proxy de marcha y medidas normalizadas) y en estado; preview/selftest. La prueba de ratón real sigue pendiente por `WINDOW_CHANGED`.
- **Método de medición de precisión:** RTMW Wholebody XL local sobre crop frontal (x 20–470, sin reescalar) reutilizando una instancia; `to_openpose=False` con índice COCO: 5/6 hombros, 7/8 codos, 9/10 muñecas, 11/12 caderas, 13/14 rodillas, 15/16 tobillos; score de los puntos y `in_frame`. Fase proxy por diferencia vertical de tobillos normalizada por longitud de tronco (hombro medio→cadera media); no es fase clínica ni pies en contacto. Medidas normalizadas por hombro o tronco; 2D, no constituyen R1–R6/R7 ni verdad 3D.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0 aplicadas; T8 bloqueado. Esta pasada no crea base aprobada.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa el video original y landmarks locales; no modifica malla, marcas ni originales.
- **Integración en el generador:** registro de pose/marcha y medidas ligadas a pose; será insumo para el futuro ajuste pose-normalizado, no aplicado aún a geometría; UI Módulos lee estado.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`POSE_LOCAL_INSUFICIENTE_PARA_NORMALIZACION / 7 de 7 casos ejecutados` — 192 frames RTMW; tier 0.30 8.786 landmarks/frame, 58 señales (todas transition, 0/96 holdout); tier 0.10 exploratorio con outliers; no se usa para geometría.

## Pedido literal

> «sigueindo el protocolo continua con lo siguiente y con las mejoras que hemos hecho agrega lo pertinente al protocolo para que sea mas preciso y tambien al registro de metricas que ahora se toman»

## Cambio único

- Nueva capa de pose local, proxy de marcha y medidas normalizadas por pose, con split temporal y registro ampliado; protocolo §27. No se aplica aún a geometría ni se promueve base.

## Resultado

## Resultado

- **C1** true: RTMW Wholebody XL local, una carga, panel frontal crop x20–470, **192/192 frames** con detección; 23 puntos/frame con score/validez/NaN; sin interpolación en las medidas. Tier alta confianza score≥0.30: media **8.786** landmarks válidos (min1,max18); tobillos ambos 148, hombros ambos 60, caderas ambas 60, rodillas ambas 64. Tier exploratorio score≥0.10: media 19.646; se conserva aparte.
- **C2** true: definido `step_signal=(ankleL.y−ankleR.y)/torso_len_px`; umbral ±0.04. Alta confianza: solo **58** señales calculables, **58 transition_proxy, 134 unknown**; holdout 96–191 **0 señales** (todo unknown). Periodicity no válida (señal insuficiente; no se afirma fase). Baja confianza: 189 señales, 59 left_stance/2 right_stance/128 transition/3 unknown, pero outliers step_signal −2.213..+1.382, pico espectral 2.099×mediana y correlación con flujo −0.0915 → **no fiable**; no se usa para fases ni geometría.
- **C3** true: medidas normalizadas generadas por fotograma (shoulder_width_px, hip_width_px, hip_over_shoulder, torso_len_over_shoulder, thigh/shin/leg over torso, ankle_x_span_over_shoulder, step_signal) con null cuando falta punto. En alta confianza incluso n≤60 y rangos inestables (hip/shoulder .604–1.213; torso/shoulder 1.663–4.807), lo que corrobora que no son fiables para forma todavía.
- **C4** true: agregados por tier, por proxy de fase y por split temporal fijado train 0–95 / holdout 96–191. Alta confianza holdout sin señales; baja confianza con outliers. Se concluye que el proxy no está validado y no se usa para ajuste. Sin inventar fases.
- **C5** true: registro ampliado `docs/references/pose_gait_metrics/{POSE_GAIT_INDEX.json, POSE_GAIT_HIGH_CONFIDENCE_0_30.json, POSE_GAIT_REGISTRY.json (exploratorio 0.10), pose_landmarks*.npz, normalized_metrics*.csv, phase_by_frame*.csv, gait_proxy_signal.png}`; DB `pose_gait`, UI status 97 campos, estado/ORDEN; no se sustituyen referencias canónicas ni registros previos. `measurement_fit=false`, R7 0, T8 bloqueado.
- **C6** true: protocolo §27 y AGENTS exigen pose local antes de reajustar, holdout temporal, no mezclar umbrales, ausente=NaN, y establecen `POSE_LOCAL_INSUFICIENTE_PARA_NORMALIZACION`; no se presenta 2D como 3D/R1–R6/R7 ni se usa para geometría.
- **C7** true: `check_scope` PASA; `trazo_pose_gait_metrics.py`/`trazo_ui_status.py` compilan; 192 frames procesados; selftest 54/test65 OK (sin cambios C desde el build de auditoría `4b3b9399…`); UI/estado con pose_status y pose_gait_validated=0. La prueba de ratón real sigue pendiente por CUA.
- **Resultado 7/7** de casos ejecutados, pero **resultado científico negativo**: la pose local disponible NO permite fase de marcha validada ni medidas normalizadas fiables; no se ajustó geometría con ella. Próximo paso: mejorar captura de pose (fuente/crop/resolución/modelo) o corregir landmarks manualmente y repetir esta pasada; no otro ajuste de forma a ciegas.
