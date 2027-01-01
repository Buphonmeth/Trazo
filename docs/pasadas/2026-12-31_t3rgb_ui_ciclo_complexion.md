# Reporte — 2026-12-31 — flujo real: pose refinada → complexión → propuesta y aplicación manual

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — conectar la cadena pose/refiner/complexión/inferencia en la pantalla de foto conservando la propuesta explícita antes de aplicar.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** petición de aplicar el plan exacto: prior 10,0 en `lowerleg01.R/L`, puerta intermedia del refiner con `pose.ok` estricto, copia de `key_values` base, selección complexión/default por IoU, cadena aplicar→retícula→medición→siguiente propuesta y visualización dinámica de claves.
- **Entrega verificable:** `motor_t3.c` con prior 10,0 en restricciones de tibia; `motor_refina_pose.c` que acepta `kept=1` con `cur.ok=1`, fallo exclusivo de IoU (`iou_silueta_bajo`), `iou_after >= 0,60` e `iou_after > iou_before + MRP_MIN_IOU_GAIN` y cobertura no decreciente; `screens_photo.c` con copia/restauración de claves base, rama `complexion` si `mask_iou<0,91` o `default` si no, aplicación manual que reconstruye/remide/repropone, y panel que muestra las claves realmente cambiadas. No se auto-aplica: toda deformación se confirma con «Aplicar propuesta (solo en memoria)».
- **Prueba de aceptación:** (1) compilación RC0; (2) refiner real conserva la mejora de pose y deja IoU ~0,64 con pose.ok; (3) CP4/autotest de refiner e inferencia sin regresión; (4) el botón Medir no aplica morfos, solo deja propuesta; (5) una aplicación en memoria reconstruye retícula, vuelve a medir y vuelve a proponer; (6) selftest global, hashes canónicos y una prueba headless del flujo real. 6/6 definidos antes de editar.
- **Prueba en la app nativa:** selftest, bancos C y simulación headless de clics sobre el renderizador; no se usa CUA.
- **Método de medición:** banco sintético, foto real de control, inspección de estados `pose.ok/mask_iou`, ejecución headless del botón y de la aplicación explícita.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_t3`, `motor_refina_pose`, `motor_inferencia_morfos`, `screens_photo`, `motor_reticula`, `motor_medida_triangulos`, autotest, preview y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Vamos a cargar screens_photo.c... para leer las líneas exactas ... antes de proponer una sola línea ... 1. motor_t3.c prior 10 en lowerleg01.R/L ... 2. motor_refina_pose.c aceptar ... iou_after >= 0.60 ... 3. Integrar los puntos A–E en screens_photo.c y pulsar «Medir esta foto» en la foto real de control ...

## Qué herramienta/producto mejora esta pasada

El motor de morfos ya soporta complexión, pero la pantalla sigue usando solo CP4 y el refiner no admite la mejora intermedia 0,55→0,6446 que necesita la foto real. Se conecta la cadena completa respetando la confirmación manual: primero se propone; solo al pulsar Aplicar se deforma `g_motor` en memoria, se reconstruye la retícula, se remide y se prepara la siguiente propuesta.

## Punto de partida

- `photo_measure_all` actual: pose → retícula → medida → `motor_inferencia_app` (solo `default`).
- `motor_inferencia_app`: guarda una propuesta en `g_inf`; no modifica `g_motor`. La aplicación está en `motor_inferencia_apply_app` y el botón «Aplicar propuesta (solo en memoria)».
- No existe `photo_run_reticle` ni campos `a->t3`, `a->t3_pose`, `a->reticula`; el estado real es estático (`g_motor`, `g_pose`, `g_pose_rc`, `g_reticula`, `g_inf`, `g_apply`).
- `g_motor.key_values` no parte de cero: el modelo carga valores base (p. ej. muslo 0,226, pantorrilla 0,128, busto 1,0). No se debe hacer `memset` a cero; hay que conservar una copia base.
- `motor_t3_pose_refresh_quality` ya existe de la pasada anterior. El refiner aún tiene `pose_gate` con retícula estándar 0,91 y la excepción de cobertura monótona; no admite aún la puerta intermedia de IoU 0,60.
- La foto real de control tiene `pose.ok=0` por `depth_ambiguity=1,528` (tibias), `mask_iou=0,5496`; con prior 10 en tibias la rodilla baja a ~0,07 y `pose.ok` pasa.

## Cambio único

- `motor_t3.c`: peso 10,0 para X/Z de las restricciones de tibia (`lowerleg01.R/L`, índices 5 y 7), manteniendo el resto del prior.
- `motor_refina_pose.c`: ampliar la decisión de puerta para aceptar `iou_after>=0,60`, fallo exclusivo de `iou_silueta_bajo`, ganancia de IoU y cobertura no decreciente, siempre con `cur.ok=1`; conservar la puerta normal y la excepción de cobertura.
- `screens_photo.c`: snapshot de claves base al cargar; restaurarlas al cambiar de foto/reiniciar; inferencia `complexion` si `mask_iou<0,91` o `default` si ≥; `photo_measure_all` refina automáticamente la pose si la retícula falla y el IoU es bajo; al aplicar, reconstruir retícula, remidir y volver a proponer sin auto-aplicar; panel con claves dinámicas.
- No se toca el candidato ni el estado canónico. No se auto-aplica ni se guarda el blend.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0; `--tests` RC0 con `TODO OK`; `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0. `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`.
- [ ] Refiner real conserva pose y sube IoU a ~0,60–0,65: **NO**. El candidato que sube el IoU (mejor `iou_best=0.6548`) no llega a `cur`: la guarda de paso existente lo rechaza con `rms=21.409`, `ok=0`, `q=0.3635` frente a `cur` `rms=14.280`, `ok=1`, `q=0.8995`. El refiner devuelve `kept=0`, `iou=0.5493→0.5493`, `reason=rollback_iou_silueta_bajo (0.549 < 0.910)`. Barrido de pesos 6, 10, 12, 14, 16, 20, 24 y 32 (solo tibias y brazos+tibias): todos `kept=0`; mejores candidatos 0.6344–0.6643 con `ok=0` y rms 20.8–22.7. La puerta intermedia nueva queda implementada y probada, pero la foto real no produce una pose refinada que la alcance.
- [x] CP4 y autotests sin regresión: `MOTOR_T3_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`; `MOTOR_INFERENCIA_DOSE ... thigh=0.55634 calf=0.35108 ... mejora=52.3%`, `APPLY applied=1 net=53.9%`, `ROLLBACK rollback=1 restored=1`, `GATE PASS`. La puerta del refiner imprime las 14 comprobaciones: `cover_ok=1 reticle_ok=1 cov_below_reject=1 pose_reject=1 other_reject=1 no_gain_reject=1 no_cov_reject=1 iou_ok=1 iou_min_ok=1 iou_below_reject=1 iou_no_gain_reject=1 iou_cov_drop_reject=1 iou_pose_reject=1 iou_wrong_reason_reject=1`.
- [x] Medir no aplica; Aplicar sí aplica, remide y repropone: en el caso sintético T3 570×760 (muslo objetivo 0.7, pantorrilla 0.45) «Medir» deja `g_inf` con propuesta CP4 `(2 claves, 2 con cambio): thigh-circ-incr 0.226→0.639 · calf-circ-incr 0.128→0.385 · mejora 42.3 %` y `g_motor` sigue en base. «Aplicar propuesta (solo en memoria)» aplica, reconstruye retícula (0.982→0.997 de IoU) y remide (1299/1509 triángulos); la nueva inferencia se abstiene por `ya_alineado` (correcto, ya no hay error). En la foto real no hay propuesta por el bloqueo anterior, por lo que no hay Aplicar.
- [x] Panel muestra claves dinámicas y la segunda propuesta: el panel mostró las 2 claves reales de la propuesta CP4 con nombre, actual→propuesto y mejora; tras aplicar muestra el resultado con `IoU 0.982→0.997` y la nueva evaluación (`ya_alineado`). La secuencia de propuestas (`g_inf_seq`/`g_apply_inf_seq`) queda conectada para que el botón Aplicar siga disponible si la reevaluación vuelve a dar `status=1`; en el caso probado la reevaluación se abstuvo, así que no hubo segunda propuesta positiva que validar.
- [x] Selftest global, hashes canónicos y prueba headless del flujo real: ejecutados. Prueba headless con clics reales sobre el renderizador de la app nativa (sin CUA): la foto real no produce propuesta; el caso sintético completa Medir→Aplicar; el cambio a la foto de ejemplo y Medir devuelve las claves base en el JSON. Candidato y estado canónicos intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- **Motor, foto real 512×768:** con prior 10,0 solo en tibias (`lowerleg01.R/L`, restricciones 5 y 7), la pose inicial pasa a `ok=1`, `rms=14.280`, `max=36.657`, `depth=0.657`, con tibias ~0,061/0,060 rad (antes 1.528/1.522 rad). Con brazos+tibias a 10,0 sale `rms=13.267`, tibias ~0,071/0,070 rad. El refiner real de 6 rondas: `kept=0`, `iou=0.5493→0.5493`, `best=0.6548`, `cov=0.8557`, `rms=14.280`, `reason=rollback_iou_silueta_bajo (0.549 < 0.910)`. En la ronda 0, alfa 1,0: `iou=0.6548`, `rms=21.409`, `ok=0`, `q=0.3635`; alfa 0,5: `iou=0.5133`, `rms=44.363`, `ok=0`; alfa 0,25: `iou=0.5124`, `rms=37.049`, `ok=0`. El paso no se acepta por `rms > cur+2` y `cur.ok && !step.ok`. Con brazos+tibias (10,0) el mejor candidato es 0.6444, `rms=20.768`, `ok=0`; alfa 0,25 da `ok=1` pero `iou=0.5458` (no gana). El barrido de pesos confirma que no hay peso que conserve `pose.ok=1` con mejora de IoU.
- **App nativa headless, foto real (507×760 tras el reescalado interno):** clic «Medir esta foto»: panel `T3 alineado (3D): error medio 13.19 px · máximo 34.64 px.`, `Retícula: 85.5 % de cobertura · IoU de silueta 0.551 · 1861 triángulos.`, `Medición: 1492/1861 triángulos evaluables · contorno 13.97 px · inversiones 0.`, `Sin propuesta: reticula_iou_silueta_bajo (0.551 < 0.910).` Captura `build/host_photo_1.png` (y `build/host_photo_1_medir.png`). JSON `build/real_photo_inferencia_20261231.json`: `status=0`, `n_keys=10`, `min_entry_iou=0.580000`, `n_constraints=0`, `pose_ok=1`, `pose_rms_px=13.186704`, `pose_quality=0.912445`, `reticle_coverage=0.854595`, `reticle_mask_iou=0.551128`; las claves `current` son las base (muslo 0.22629060, pantorrilla 0.12814189, busto 1.0, etc.), luego Medir no modificó el modelo. El texto del motivo cita 0.910 porque proviene de `motor_reticula_quality_ok`; la entrada escalonada de complexión es 0.58 (JSON y `inf_entry_allowed`), y con 0.551 la abstención es correcta.
- **App nativa headless, caso sintético T3 570×760 (muslo objetivo 0.7, pantorrilla 0.45):** «Medir»: retícula 81.0 % cobertura, IoU 0.982, 1509 triángulos; propuesta CP4 mostrada dinámicamente: `Propuesta sin aplicar (2 claves, 2 con cambio): thigh-circ-incr 0.226→0.639 · calf-circ-incr 0.128→0.385 · mejora 42.3 %`. Capturas `build/host_synth_1.png` (propuesta) y `build/host_synth_2.png` (tras aplicar). Tras «Aplicar»: retícula 93.5 % cobertura, IoU 0.997; medición 1299/1509; nueva inferencia `status=0 ya_alineado`; panel `Aplicado y validado solo en memoria: contorno 1.51→0.81 px, IoU 0.982→0.997, mejora 46.5 %`; toast `Aplicado, validado y remedido en memoria; no se guarda el blend`. JSON tras aplicar: claves actuales 0.63909715 y 0.38548899, `reticle_mask_iou=0.997239`, `reticle_coverage=0.935214`, `contour_rms_before_px=0.570435`, `status=0 ya_alineado`.
- **Restauración de claves base en la app:** tras aplicar (0.639/0.385), abrir opciones avanzadas, «Usar foto de ejemplo» y volver a Medir: el JSON nuevo muestra `current` base de nuevo (cintura 0.23689151, hombros 0.63109547, busto 1.0, cadera 0.46178693, muslo 0.22629060, pantorrilla 0.12814189), `n_keys=10`, `min_entry_iou=0.580000`, `reason=reticula_cobertura_baja (13.0 % < 75.0 %)`. Captura `build/host_synth_5.png`. Confirma el `memcpy` de restauración en `photo_reset_analysis`.
- **Área de la foto real (medida en la revisión previa, sigue vigente):** observada B=85.041 px, T3 A=133.962 px, intersección 77.677, unión 141.326, IoU 0.5496, A/B=1.575; píxeles de B cubiertos por A 0.9134. El `obs_covered_ratio=0.8334` es cobertura de vértices, no de área. Techo rígido con A/B=1.575 ≈ 0.635. Con la pose inicial 0.551 y la entrada de complexión 0.58, la foto queda por debajo antes de poder proponer.
- **Recorte de pies (aclaración medida):** la foto está cortada en los tobillos: los dos landmarks de tobillo están exactamente en y=768.000. El T3 ajustado proyecta sus tobillos en y≈776.6 (≈8.6 px por debajo del encuadre); 810 de 13.380 vértices del cuerpo proyectan bajo y=768 y el máximo proyectado es y≈838, así que los pies del T3 quedan fuera y no entran en la máscara ni en el área A=135.082 px con el prior actual. El pipeline no tiene máscara de visibilidad: usa los 15 puntos con el mismo peso, incluidos esos dos tobillos del borde. Efecto medido: IoU global 0.5493; banda y=740..768: obs 4.647, T3 2.770, IoU 0.367; excluir las 28 filas finales da IoU 0.557; excluir y≥600 da 0.580; en y<600 el T3 mide 114.901 px frente a 71.546 observados (1.61×) y el IoU es 0.580. En una prueba rápida sustituyendo los dos tobillos por la proyección del propio T3 (para que no tiren del borde) y reajustando: IoU 0.5493→0.5477 y RMS de los 13 puntos visibles 14.93→15.51. El candidato del refiner de 0.6548 tiene RMS total 21.409 y RMS sin tobillos 22.566 (tobillos 8.45/13.55), así que excluir pies/tobillos no lo vuelve plausible. Conclusión: el recorte de pies no explica el área sobrante ni el bloqueo; el exceso está en tronco y muslos, y el candidato falla por la pose del cuerpo. Falta una máscara de visibilidad para landmarks fuera de imagen/borde; sería una limpieza legítima que no desbloquea por sí sola la foto real.
- **Hashes finales:** app instalada `d1c41211f40f0696c366ebc6cd3eacf3f3d07ebce2342ae5785e548b35e25437` (955.925 bytes); anterior `44025a5dc22bf42920209e73acde5ea904d55861602202acc716c5d5f464a5cc` en `dist/AvatarTrainingSuite.exe.viejo33-20261231` (950.681). `motor_t3.c` `2e9cb4ae2d99c237d316b775525afeacd0797b9628618a132e610ca8e8bf7551` (68.096); `motor_refina_pose.c` `56111a0d3576f81ce082dcbc6dcb63d5e8b6993ebf855818aa0514252d548125` (33.382); `screens_photo.c` `71129975384f558e0d0c92a4907cf65530ec4c3acadc638287bb4c1effe720b8` (73.587). Sin cambios: `motor_t3.h` `63bef6fb…`, `motor_refina_pose.h` `19543c46…`, `motor_inferencia_morfos.c` `467a725b…`, `.h` `2ce099fd…`, `motor_medida_triangulos.c` `9bb493b2…`. Candidato `68704706d99a647f42c0322636ee77d20639ec6dec29b2bdbe0a5f11dd77fb06` (10.784.495) y estado `35d29a8a027b4287bc77ef123684fcdb32412793a703fa86fb24e4c34871276a` (3.810) intactos.
- **Regresión o fallo residual:** el flujo real sigue bloqueado en la plausibilidad de la pose refinada: el único candidato que sube el IoU a 0.60–0.66 tiene `pose.ok=0` (RMS > 18 px) y la guarda de paso del refiner lo descarta. La puerta intermedia no puede abrir algo que nunca llega a `cur`. Además, la rama complexión aún no ha producido una propuesta positiva en ningún caso: el banco sintético de 10 claves se abstiene (`ya_alineado`) y la foto real queda en 0.551 < 0.58. El caso positivo validado es CP4 de 2 claves. No se han bajado más umbrales ni se ha tocado `pose.ok`.

## Resultado y decisión

- **Qué queda aplicado y pendiente:**
  - Aplicado: prior 10,0 en tibias; puerta intermedia del refiner con su autotest ampliado; copia y restauración de `key_values` base; rama complexión/default por IoU; cadena explícita Aplicar→retícula→medida→repropuesta con `g_apply` restaurado y secuencia de propuestas; panel con claves dinámicas; app instalada `d1c41211…`.
  - Pendiente/bloqueado: la aceptación 2 (refiner real con `pose.ok=1` e IoU ~0,64) no se cumple; la foto real no tiene propuesta ni botón Aplicar. La propuesta positiva de complexión de 10 claves sigue sin validar. El texto del motivo de abstención indica 0.910 (calidad base) aunque la entrada escalonada sea 0.58; es solo diagnóstico.
- **Porcentaje de éxito medido:** 5/6 = 83,3 % de la prueba de aceptación definida antes de editar. Falla el criterio 2 (refiner real); los otros 5 se cumplen. No se cambia el denominador.
- **Decisión de pulido o avance:** no declarar cerrado el flujo real ni avanzar de fase. El fallo del criterio 2 es crítico para la foto real y el porcentaje queda por debajo del 90 %. No se bajan más umbrales ni se relaja `pose.ok` por cuenta propia.
- **¿Avanza la fase?** No.
- **Siguiente paso:** decisión del usuario sobre el bloqueo de plausibilidad: (a) reformular la búsqueda del refiner para que el candidato de silueta ~0,60–0,66 sea aceptado con `pose.ok=1`, sin relajar la calidad de pose; (b) autorizar explícitamente una «pose hipótesis» con `pose.ok=0` solo como diagnóstico no validado y marcado; o (c) atacar primero la diferencia de área T3 1.575× antes de seguir con la pose. No se auto-aplica ni se guarda el blend.
- **¿Necesita revisión/aprobación del usuario?** Sí para (b) y para cualquier cambio de política de pose; la implementación actual queda a revisión.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras la de inferencia de morfos.

## Registro de alcance

- Capa PRODUCTO: conexión real de la cadena y visualización; no es desviación.
- Capacidad disponible: propuesta de complexión desde pose refinada y ciclo manual de aplicación/medición/repropuesta.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
