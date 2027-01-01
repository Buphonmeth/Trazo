# Reporte — 2026-12-31 — complexión con entrada 0,52 y refiner posterior a la aplicación

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — destrabar la entrada de `motor_inferencia_morfos_complexion` en la foto real y encadenar una pasada de refiner después de aplicar complexión.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** con los números de la app `d1c41211…`, el usuario aisló el bloqueo en la interacción entre la pose 3D de juntas manuales y el contorno de la silueta: el candidato 0.6548 tiene `rms=21.409 > 18`; propone bajar `MINF_MIN_COMPLEXION_IOU` de 0.58 a 0.52 (manteniendo `pose.ok=1`, `rms<=15` y cobertura alta) para ejecutar complexión antes del refiner, y después de aplicar complexión, si `mask_iou < 0.91`, ejecutar una pasada de refiner antes de medir y reproponer.
- **Entrega verificable:** `motor_inferencia_morfos.h` con `MINF_MIN_COMPLEXION_IOU 0.52f` y textos/autotest coherentes; `screens_photo.c` con la pasada de refiner posterior a `res.applied` cuando la retícula quede bajo 0.91, reconstruyendo retícula si se conserva, antes de la remedición y la nueva inferencia. Se mantienen `pose.ok`, `pose.rms_px <= 15.0f` y `obs_covered_ratio >= MINF_MIN_COVERAGE`; no se relaja la calidad de pose ni se toca el candidato/estado.
- **Prueba de aceptación:** (1) compilación RC0; (2) autotest de inferencia/CP4 sin regresión y puerta de entrada 0.52 probada; (3) en la foto real, complexión se ejecuta con 0.52 y se mide si produce propuesta; (4) al aplicar una propuesta, la cadena reconstruye retícula, intenta refiner si el IoU sigue bajo 0.91, remedide y vuelve a proponer; (5) no se relaja `pose.ok`; (6) prueba headless en app nativa, selftest global y hashes canónicos. 6/6 definidos antes de editar.
- **Prueba en la app nativa:** selftest, autotests C y simulación headless de clics reales sobre el renderizador; no se usa CUA.
- **Método de medición:** foto real de control, banco sintético del autotest de morfos, inspección de `pose.ok/rms_px/mask_iou/obs_covered_ratio` y JSON de inferencia antes/después de aplicar.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_inferencia_morfos`, `screens_photo`, `motor_refina_pose`, `motor_reticula`, `motor_medida_triangulos`, `motor_t3`, autotest, preview y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Con los números que obtuviste en la app nativa (d1c41211…), la causa del último bloqueo queda completamente aislada en una sola interacción entre la pose 3D de juntas manuales y el contorno de la silueta… Solución limpia sin relajar pose.ok de forma permanente: bajar `MINF_MIN_COMPLEXION_IOU` de 0.58 a 0.52 … y, después de aplicar complexión, si `mask_iou < 0.91`, ejecutar una pasada de `motor_refina_app` antes de `motor_medida_app` y `motor_inferencia_app`.

## Qué herramienta/producto mejora esta pasada

La foto real ya tiene `pose.ok=1`, `rms=13.19` y cobertura 85.5 %, pero complexión no entra porque `mask_iou=0.551 < 0.58`. El refiner no puede llevar a `pose.ok=1` el candidato que sube el IoU a 0.6548. Esta pasada prueba entrar a complexión directamente con 0.52 y, tras aplicar, reintentar el refiner con la malla ya deformada.

## Punto de partida

- App instalada `d1c41211…`; foto real: `pose.ok=1`, `rms=13.19`, `reticle_coverage=0.8546`, `reticle_mask_iou=0.5511`, JSON de inferencia `status=0`, `n_keys=10`, `min_entry_iou=0.58`, `n_constraints=0`, `reason=reticula_iou_silueta_bajo (0.551 < 0.910)`.
- Refiner real: `kept=0`; candidato mejor `iou=0.6548`, `rms=21.409`, `ok=0`, `q=0.3635`.
- Cadena actual de `motor_inferencia_apply_app`: tras `res.applied`, reconstruye retícula, remedide y vuelve a inferir; no ejecuta refiner después de aplicar.
- `motor_inferencia_morfos_build_ex` ya exige `pose->ok`, `pose->rms_px <= MINF_POSE_RMS_LIMIT` (15.0) y, en la entrada escalonada, `obs_covered_ratio >= MINF_MIN_COVERAGE` (0.75).

## Cambio único

- `motor_inferencia_morfos.h`: `MINF_MIN_COMPLEXION_IOU` 0.58 → 0.52; actualizar comentarios/limits y el autotest de la puerta para probar 0.52.
- `screens_photo.c`: si `res.applied` y `g_reticula.mask_iou < 0.91`, ejecutar `motor_refina_app(a)` antes de `motor_medida_app` y `motor_inferencia_app`; si `g_refina.kept`, reconstruir retícula. Mantener la propuesta explícita y el no auto-aplicar.
- No se toca `pose.ok`, `MINF_POSE_RMS_LIMIT`, `MINF_MIN_COVERAGE` ni el candidato/estado canónicos.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0; `--tests` RC0 con `TODO OK`; app `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0. `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`.
- [x] CP4/autotest de inferencia sin regresión y puerta 0.52: `MOTOR_INFERENCIA_STEP_GATE step_ok=1 low_iou_reject=1 low_cov_reject=1`; CP4 conserva `DOSE ... thigh=0.55634 calf=0.35108 ... mejora=52.3%`, `APPLY applied=1 net=53.9%`, `ROLLBACK rollback=1 restored=1`, `GATE PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`; `MOTOR_T3_PASS` y `MOTOR_REFINA_POSE_PASS`. El autotest prueba ahora el valor `MINF_MIN_COMPLEXION_IOU` exacto y 0.001 por debajo.
- [x] Foto real con complexión ejecutada a 0.52 y propuesta medida: **sí ejecuta y propone**. JSON `build/real_photo052_inferencia_20261231.json`: `status=1`, `reason=propuesta`, `n_keys=10`, `n_constraints=681`, `min_entry_iou=0.520000`, `pose_ok=1`, `pose_rms_px=13.186704`, `pose_quality=0.912445`, `reticle_coverage=0.854595`, `reticle_mask_iou=0.551128`, `contour_rms_before_px=14.329239`, `contour_rms_after_px=13.025377`, `improvement_pct=9.0993`, `d3_mean_m=0.00241757`, `d3_max_m=0.02179002`. Cambian 7 de 10 claves: shoulder-dist-decr 0.631→1.000, hips-circ-incr 0.462→0.706, thigh-circ-incr 0.226→0.000, thigh-circ-decr 0.202→1.000, knee-circ-decr 0.187→1.000, calf-circ-incr 0.128→0.000, calf-circ-decr 0.012→1.000; waist-decr, waist-incr y bust-incr no cambian. Captura `build/host_photo052_1.png`.
- [ ] Aplicar → retícula → refiner si IoU < 0.91 → medida → repropuesta: **NO se cumple en la foto real**. Al pulsar «Aplicar propuesta (solo en memoria)», `apply_validate` devuelve `applied=0`, `rolled_back=1`, `reason=rollback_sin_mejora_real`; la app muestra «Rollback: la propuesta no mejora el contorno; valores restaurados» y «Descartado por la validación: contorno 20.26→20.08 px. Se restauraron los valores.» (captura `build/host_photo052_2.png`). El probe de motor a 512×768 midió `rms=20.1341→20.1890`, `iou=0.5493→0.5606`, `net=-0.27%`; en la app la mejora de RMS es ~0,9 %, por debajo del 2 % que exige `apply_validate`. Como `res.applied=0`, la rama nueva de refiner posterior no llega a ejecutarse. El caso sintético T3 570×760 sí aplica (`applied=1`, retícula 0.982→0.997, remedición, `ya_alineado`), pero no entra al refiner posterior porque su IoU ya es ≥0.91.
- [x] `pose.ok` y RMS <= 15 sin relajar: `MINF_POSE_RMS_LIMIT` sigue 15.0, `pose.ok` sigue siendo obligatorio y `MINF_MIN_COVERAGE` sigue 0.75; solo se bajó `MINF_MIN_COMPLEXION_IOU` a 0.52, como pidió el usuario. La foto real entra con `pose_ok=1` y `pose_rms_px=13.186704`.
- [x] Selftest, hashes canónicos y app instalada: `selftest OK: 54 fotogramas`, `--tests` en `TODO OK`; app `dcbcbfad952e35bc125a851ed1f2206c3ebc39dce5af506ce9eaa090c544764a` (955.925 bytes); anterior `d1c41211f40f0696c366ebc6cd3eacf3f3d07ebce2342ae5785e548b35e25437` en `dist/AvatarTrainingSuite.exe.viejo34-20261231` (955.925). `motor_inferencia_morfos.h` `4c8601b8f4ac806fe8382819171c12813a78f5f8f7fc9a54a5399c5a86c02ca5` (7.600); `motor_inferencia_morfos.c` `897aaaf43150df20dde2a7627a85967eb994cc3dc621924f9345e6790178a3d5` (39.965); `screens_photo.c` `cc258c5a37162c1bc1452267944ed48020a10fe91e727150a7c29546cf161668` (73.946). Sin cambios `motor_t3.c` `2e9cb4ae…`, `motor_refina_pose.c` `56111a0d…`, `motor_medida_triangulos.c` `9bb493b2…`; candidato `68704706…` y estado `35d29a8a…` intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- **Qué pasa si se aplica forzando los valores** (probe de diagnóstico, sin tocar `pose.ok` ni la validación): tras fijar las 10 claves propuestas y reconstruir la retícula, `FORCED_APPLIED cov=0.8127 iou=0.5606 quality_ok=0`. El refiner posterior devuelve `kept=0`, `iou=0.5606→0.5606`, `best=0.6681`, `cov=0.8127`, `rms=14.280`, `ok=1→1`, `reason=rollback_iou_silueta_bajo (0.561 < 0.910)`. La siguiente complexión devuelve `status=0`, `reason=sin_mejora_suficiente`, `ncons=618`, `imp=0.11`, `before=14.2758`, `after=14.2607`. Es decir: aun saltándose el rollback de `apply_validate`, el IoU solo llega a **0.5606**, no a 0.75–0.85; el refiner posterior no conserva el candidato 0.6681 y no hay una segunda propuesta.
- **Claves saturadas:** en la propuesta real 7 de 10 claves cambian; 6 tocan límite (shoulder-dist-decr→1.0, thigh-incr→0, calf-incr→0, thigh-decr→1.0, knee-decr→1.0, calf-decr→1.0) y hips-incr sube a 0.7055. El espacio de las 10 claves de complexión existentes queda agotado en ese punto y el área T3 sigue siendo ~1.6× la observada; no hay claves `measure-chest/upperarm/forearm` en el modelo.
- **Diferencia de métrica en `apply_validate`:** el solver de complexión mide RMS sobre sus pares seleccionados (14.329→13.025, +9.10%) y el IoU global sube 0.5493→0.5606; `apply_validate` mide su RMS de contorno completo (512×768: 20.134→20.189, net −0.27%; app 507×760: 20.26→20.08, ~+0.9%) y exige 2.0% de mejora, por lo que revierte. Aun si se ajustara esa validación para aceptar la propuesta, el probe forzado muestra que el resultado no desbloquea la foto.
- **Recorte de pies:** se confirmó en la pasada previa que el T3 no mete pies en la máscara (los tobillos observados están en y=768 y los pies T3 proyectan fuera); el problema de área está en tronco y muslos. No se tocó la pose ni la máscara de visibilidad en esta pasada.
- **Regresión o fallo residual:** la entrada 0.52 rompe el primer bloqueo (complexión ya propone), pero el siguiente bloqueo es doble: (1) `apply_validate` revierte porque su métrica de contorno completo no alcanza el 2%; (2) aunque se aplique a la fuerza, el IoU solo sube a 0.5606, el refiner posterior no conserva el candidato 0.6681 y la siguiente complexión se abstiene por `sin_mejora_suficiente`. La foto real sigue sin una cadena aplicable que llegue a 0.91.

## Resultado y decisión

- **Qué queda aplicado:** `MINF_MIN_COMPLEXION_IOU=0.52` (con `pose.ok`, RMS<=15 y cobertura 0.75 intactos), textos/JSON `/2` y autotest coherentes; refiner posterior a `res.applied` cuando `mask_iou<0.91` (reconstruye retícula si se conserva) antes de medir y reproponer; app instalada `dcbcbfad…` con la anterior `d1c41211…` en `.viejo34-20261231`.
- **Qué queda demostrado:** con 0.52 complexión entra en la foto real y produce una propuesta de 10 claves (7 cambios, mejora de contorno seleccionado 9.10%, IoU teórico 0.5493→0.5606). Pero al pulsar «Aplicar» la validación revierte; la foto real no tiene todavía una propuesta aplicable ni una cadena que llegue a 0.91. En el caso sintético T3 la cadena de aplicar/medir/reinferir sigue funcionando.
- **Porcentaje de éxito medido:** 5/6 = 83,3 % de la prueba de aceptación definida antes de editar. Se cumple 3 (complexión ejecuta y propone), 5 (no se relaja pose) y los controles de compilación/autotest/app; falla 4 (aplicar→retícula→refiner→medida→repropuesta en la foto real). El objetivo de usuario (desbloquear la foto real) no se cumple.
- **Decisión de pulido o avance:** no declarar cerrada la foto real ni avanzar de fase. No se cambian `apply_validate`, `pose.ok` ni más umbrales sin nueva decisión. El siguiente trabajo no debe ser bajar otro umbral: hay que atacar la incapacidad de las 10 claves de complexión para reducir el área T3 (~1.6×) y decidir si se necesita otro conjunto de morphs/una base más adecuada, o si se acepta una validación de aplicación basada en el IoU global aun sabiendo que el resultado forzado solo llega a 0.5606.
- **Siguiente paso:** decisión del usuario entre (a) ampliar/reformular el espacio de morphs o la base para reducir el área del tronco/brazos (las claves actuales se saturan y el techo medido con la pose dada es ~0.56), (b) revisar la política de `apply_validate` (métrica de pares seleccionados vs contorno completo) aunque por sí sola no llegue a 0.91, o (c) volver a la app `d1c41211…` si no se quiere dejar instalada la entrada experimental 0.52. No se auto-aplica ni se guarda el blend.
- **¿Necesita revisión/aprobación del usuario?** Sí para (a) o (b); la app instalada es una prueba experimental, no una aprobación del flujo real.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras la de CICLO COMPLEXIÓN EN LA FOTO.

## Registro de alcance

- Capa PRODUCTO: prueba de la entrada de complexión y del encadenado posterior a aplicar; no es desviación.
- Capacidad disponible: si complexión propone, el usuario podrá aplicar en memoria y reintentar el refiner con la malla deformada.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
