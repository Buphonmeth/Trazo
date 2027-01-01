# Reporte de pasada — 2026-12-22 — Auditoría de movimiento/marcha del video y validez de medidas de forma

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — validez de medidas de forma y calibración; consume T2–T7 como evidencia.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «¿Notaste que el modelo del video se mueve porque está caminando y lo tomaste en cuenta en las mediciones? Haz lo que haya que hacer para corregir el proceso, siguiendo el protocolo y sin trampas.» El usuario detectó un fallo real: el hull/ajuste de forma v0.1/v0.2 y el holdout se basaban en el tríptico del frame0 tratado como estático; la persona camina y las vistas de un mismo típtico/fotograma distinto pueden no ser la misma pose.
- **Entrega verificable:** `tools/trazo_video_motion_audit.py` que decodifica los 192 fotogramas del video original, mide flujo óptico local por tercio (frente/perfil/espalda) y bandas tronco/piernas, produce `docs/references/video_motion_audit/MOTION_AUDIT.json` + NPZ/CSV/overlay de diagnóstico; cruza con la coherencia multi-frame del hull (frame0 .9907 vs frame25 .9336) y marca explícitamente que el ajuste geométrico v0.1/v0.2 queda invalidado como estimación de forma por movimiento no modelado; protocolo §26 con reglas de video dinámico/marcha; estado/DB/UI muestran el fallo y la suspensión del ajuste geométrico.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 todos los fotogramas 0–191 decodificados; por fotograma se mide flujo óptico en frente/perfil/espalda y bandas tronco/piernas; registros completos (sin huecos inventados);
  C2 se demuestra movimiento con cifras (flujo medio/p95, frames con mayor/menor movimiento) y no solo afirmación cualitativa;
  C3 se cruza con la inconsistencia multi-frame ya registrada del hull/frame25 y se concluye que el cambio no es solo geometría: hay movimiento/pose; no se usa como validación de forma;
  C4 no se identifican como “estacionarios” fotogramas solo por baja diferencia global sin justificación; si no hay pose consistente se documenta y se exige normalización de pose futura;
  C5 el ajuste geométrico v0.1/v0.2 se marca `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO` como evidencia de forma (se conserva el registro del intento) y no se promueve;
  C6 protocolo §26/AGENTS: reglas de video caminando, normalización de pose/fase, holdout temporal, prohibición de usar el mismo típtico como holdout independiente, sin declarar 3D/R1–R6/R7;
  C7 `check_scope`, tests/selftest; `measurement_fit=false`, R7 0, T8 bloqueado; estado actualizado.
  Éxito alto ≥90 % (7/7). Si el flujo no permite separar fase de marcha con fiabilidad, se declara el límite y no se inventa fase.
- **Prueba en la app nativa:** el estado de Módulos mostrará `ajuste geométrico INVALIDADO por movimiento` (no RECHAZADO como único motivo) y enlazará el informe; preview/selftest; CUA ratón real sigue pendiente por `WINDOW_CHANGED`.
- **Método de medición de precisión:** flujo óptico local de Farneback en gris entre pares consecutivos (24 fps) por tercio y banda; magnitudes en px/fotograma; cuantiles; SIN verdad de pose; no es segmentación de fase clínica. La coherencia multi-frame viene de `docs/references/video_hulls_multiframe_projection_metrics.json` ya existente; el fallo de coherencia se reporta como sospecha/confirmación de movimiento, no como verdad anatómica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0; T8 bloqueado. Esta pasada no crea base aprobada; invalida un uso indebido.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa el video original y el hull frame0; no modifica malla, marcas ni originales.
- **Integración en el generador:** el estado del ajuste geométrico pasa a invalidado por movimiento; la auditoría se registra y la app lo muestra; futuras mediciones de forma deberán usar pose normalizada/fases comparables.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`AUDITORIA_MOVIMIENTO_COMPLETADA / 7 de 7` — 192 fotogramas auditados; movimiento confirmado; v0.1/v0.2 INVALIDADO por movimiento no modelado; fase de marcha por flujo no validada.

## Pedido literal

> «has lo que hay que hacer siguiendo el protocolo y sin hacer trampas»

(Respuesta a: «¿notaste que el modelo del video se está moviendo porque está caminando y lo tomaste en cuenta en las mediciones?»)

## Cambio único

- Auditoría de movimiento del video, invalidación del ajuste geométrico por movimiento no modelado y protocolo §26; no se crea ni promueve geometría nueva.

## Resultado

## Resultado

- **C1** true: `tools/trazo_video_motion_audit.py` decodificó **192 fotogramas**, 24 fps, 8 s; generó flujo óptico Farneback local por tercio frente/perfil/espalda y bandas tronco/piernas; 191 transiciones completas en `motion_metrics_by_frame.csv`, `motion_audit.npz`; sin huecos.
- **C2** true: flujo medio piernas frente .4893 px/fotograma (p95 2.3101, máx3.0715); perfil 2.6226 (p95 4.8073); espalda .5877 (p95 2.9858). Mayor flujo frontal frames 25,24,20,19,32; menor 187,186,189,178,183 (no se declaran estáticos). Movimiento demostrado cuantitativamente.
- **C3** true: coherencia multi-frame del hull ya registrada: frame0 .9907, frame1 .9906, frame8 .9771, frame16 .9501, frame25 .9336, frame32 .8806, frame49 .9342; caída frame0→25 **.0571**, coherente con movimiento/pose no modelados. Ya no se interpreta la caída como solo geometría.
- **C4** true: el flujo da periodicidad candidata (frente 191 frames/7.96 s; perfil 95.5/3.98 s; espalda 191/7.96 s) pero **no validada** como fase de marcha; no se inventan pies en contacto ni clusters de pose validados. Límite documentado.
- **C5** true: `GEOMETRY_FIT_REGISTRY.json` pasa a **`INVALIDADO_POR_MOVIMIENTO_NO_MODELADO`**, con reason, drop de coherencia y required_next; `accepted_as_approximation=false`. v0.1/v0.2 y prior trials se conservan solo como evidencia del intento; no se promueve. DB/UI/Review muestran el estado invalidado.
- **C6** true: protocolo §26 y AGENTS documentan reglas de video caminando: auditoría de movimiento, no usar tríptico como pose estática, holdout temporal/fase, medidas ligadas a pose, prohibición de llamar forma a hull de una postura. `measurement_fit=false`, R1–R6/R7 no validados.
- **C7** true: `check_scope` PASA; compilación app/preview/selftest/tests OK, selftest 54 fotogramas/tests 65 OK; UI Modules muestra `INVALIDADO por movimiento no modelado`; build final `dist/AvatarTrainingSuite.exe` SHA-256 `4b3b939987e2e7c68f616e2cbd542e4484c6cb55fa1cd1015d6543b43d644fb5`; DB/estado/TrazoReview actualizados; `measurement_fit=false`, R7 0, T8 bloqueado.
- **Resultado 7/7 = 100 %** de la auditoría. No es éxito de forma: **el hallazgo es que las medidas v0.1/v0.2 no son válidas para forma por movimiento no modelado**. El siguiente paso obligatorio es pose/landmarks por fotograma o normalización de pose y holdout temporal; no otro ajuste con las mismas máscaras globales.
