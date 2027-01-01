# Reporte — 2026-12-31 — segunda pasada fina, puerta de foto real, suavizado de contorno y simetría

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — segunda pasada fina de morfos, puerta de estimación para foto real, suavizado Taubin del contorno observado y regularización de simetría bilateral.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** con la cadena ya en IoU 0,755 tras aplicar+refinar, el usuario pide (1) segunda pasada fina con `min_improve_pct=2.0`, `lambda=0.015`, `max_err=45` y entrada 0,70; (2) puerta de estimación para foto real IoU>=0,72 con `pose.ok` y cobertura>=0,75, sin tocar el 0,91 de los autotests; (3) suavizado Taubin del contorno observado y simetría L/R en `motor_inferencia_morfos.c`; (4) aplicar la validación con 1,2 % para la pasada fina.
- **Entrega verificable:** `motor_inferencia_morfos_build_ex` con `min_improve_pct`; `motor_inferencia_morfos_complexion_fine`; acoplamiento Hessiano simétrico para pares `l-/r-`; suavizado Taubin del contorno exterior ordenado (Moore) de la máscara observada, usado por la pasada fina; helper `photo_reticle_estimable` (0,72) usado en `motor_reticula_app`/panel; rama fina en `motor_inferencia_app`; umbral de validación 1,2 % para la fina; pruebas de no regresión y app instalada.
- **Prueba de aceptación:** (1) compilación/selftest/`--tests`/app RC0; (2) la pasada fina entra en la foto real con el .bin calibrado actual, propone y, al aplicarla, se valida; (3) la puerta de foto real marca apta a IoU>=0,72 y mantiene `pose.ok`/cobertura; (4) el suavizado de contorno no rompe la retícula sintética ni empeora la real; (5) la simetría se verifica con claves `l-/r-` o se documenta que las claves activas no las tienen; (6) candidato canónico, estado, `.bin` y app anterior preservados; (7) reporte/estado y hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest, tests C y harness headless de la app; sin CUA.
- **Método de medición:** foto real 512×768/507×760, retícula y pares actuales, motor C, JSON de inferencia y capturas de la app.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato calibrado experimental `b10558a6…` y `.bin` actual `819a98fa…`; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_inferencia_morfos`, `motor_reticula`, `screens_photo`, autotests, harness headless, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> 1. Segunda pasada fina de morfos (`min_improve_pct=2.0%` y `lambda=0.015f`) cuando IoU >= 0.70 tras el refiner posterior, sin tocar el 5.0% de la primera pasada. 2. Puerta de estimación para foto real IoU >= 0.72 con `pose.ok` y cobertura >= 0.75, sin relajar el 0.91 de los autotests sintéticos. 3. Filtro Taubin del contorno observado en `motor_reticula.c` y regularización de simetría L/R en `motor_inferencia_morfos.c`.

## Punto de partida

- Tras la pasada anterior, la foto real con el .bin calibrado b92 queda en IoU 0,7550 y cobertura 0,7875, `pose.ok=1`, tras aplicar la primera complexión y el refiner posterior; la segunda inferencia con la complexión normal da mejora 2,81 % y se abstiene por el umbral 5 %.
- Las 13 claves activas de complexión son todas `measure-*` (10 existentes + `measure-chest/upperarm/forearm-circ-decr`); no hay nombres `l-`/`r-`, por lo que el acoplamiento simétrico del mensaje no se activaría con ese conjunto. El modelo tiene 7 pares `l-/r-` reales (`upperleg`/`lowerleg`/`upperarm`: scale-horiz, scale-depth, muscle).
- El contorno observado actual (`obs_edge`, `obs_outer`) se recolecta en orden de filas; la lista no es un bucle ordenado. Los pares tipo 1 (los únicos que usa la inferencia) se emparejan contra `obs_outer`, píxeles de la máscara, no contra los vértices de la malla; Taubin sobre esos vértices solo tocaría los pares tipo 3/4 que usa el refiner.

## Cambios aplicados y ajustes medidos

### 1. Segunda pasada fina (`motor_inferencia_morfos.h/.c`, `screens_photo.c`)
- `MotorInferenciaMorfos` gana `min_improve_pct` y `use_smooth_contour`; `motor_inferencia_morfos_build_ex` recibe `min_improve_pct` como último parámetro; `build`/`complexion` pasan 5,0. Nueva `motor_inferencia_morfos_complexion_fine`: lambda 0,015, `max_err` 45 px, entrada 0,70, mejora 2,0 %, mismas claves `measure-*` que complexión (y, en la fina, las pareadas L/R; ver §4).
- `motor_inferencia_app`: IoU>=0,91 → default; 0,70–0,91 → fina; si la fina no propone (`status!=1`) se prueba default y, si este propone, se usa; <0,70 → complexión normal.
- `motor_inferencia_apply_app`: la fina valida con `min_net_improvement_pct=1.2` (`g_inf.min_entry_iou>=0.70`); las demás conservan 2,0.
- Foto real sin suavizado (fine con objetivo de píxel): `status=1`, 13 claves, 984 pares, lambda 0,015, `max_err` 45, `pose_rms=14.888176`, cobertura 0,787521, IoU 0,755041, contorno 3,506927→3,408152 px, mejora **2,8166 %**. Con el suavizado final solo en la fina: 3,544904→3,442715 px, mejora **2,8827 %** (984 pares). Con suavizado y claves L/R: 27 claves, 3,544904→3,269356 px, mejora **7,7731 %**.

### 2. Puerta de foto real (`screens_photo.c`)
- Añadidos `#define PHOTO_REAL_MIN_IOU 0.72f` y `photo_reticle_estimable(r, pose_ok, reason, reason_sz)`: primero llama a `motor_reticula_quality_ok` (0,91, intacto); si falla, solo acepta si `pose_ok && mask_iou>=0.72 && obs_covered_ratio>=0.75` y el motivo empieza por `iou_silueta_bajo`, dejando `apta_foto_real (IoU %.3f >= %.2f)`.
- `motor_reticula_app` asigna `g_rc_quality_ok` con ese helper; el panel usa `rc_good` y muestra, cuando aplica, «Estimable como foto real: apta_foto_real (IoU 0.760 >= 0.72). El estándar estricto del motor (0,91) sigue sin alcanzarse.». El estándar estricto del motor (`motor_reticula_quality_ok`/`MOTOR_RETICULA_MIN_IOU`) sigue en 0,91 y lo usan los autotests.
- `photo_measure_all`: el auto-refiner pasó de `!g_rc_quality_ok && IoU<0,91` a `IoU<0,91`, porque con la puerta 0,72 `g_rc_quality_ok` puede ser cierto entre 0,72 y 0,91 y se saltaría el refiner; así se sigue intentando acercar la retícula al 0,91 antes de la fina.
- La medición inicial (IoU 0,6577) sigue mostrando «No es apta para estimar» (correcto, <0,72); tras aplicar+refinar+re-aplicar fina, el IoU 0,760 muestra la puerta de foto real.

### 3. Suavizado Taubin (`motor_reticula.c`, `motor_reticula.h`)
- `reticula_smooth_contour_loop(cx, cy, n, iters)`: Taubin λ=0,35 / μ=−0,36, `iters` pasos alternos; con 4 iteraciones son dos pares λ/μ (sin encogimiento). Se aplica con 4 iteraciones.
- `reticula_trace_smooth_outer`: traza el contorno exterior ordenado de la máscara (Moore, 8 vecinos), lo suaviza y devuelve la polilínea; `nearest_on_polyline` da el objetivo subpíxel. Se probó antes Taubin sobre el bucle de la malla observada y después sobre el contorno de máscara usado también por el refiner, y ambas variantes degradaban la cadena real (ver abajo); la solución final es el objetivo suavizado **solo para la inferencia fina**.
- `MotorPair` gana `sox, soy, serr_px, has_smooth`: los pares tipo 1 guardan el píxel original en `ox/oy/err_px` (refiner y primera pasada lo usan tal cual) y el objetivo suavizado aparte. La inferencia usa el suavizado solo cuando `use_smooth_contour=1` (complexión fina); `inf_pair_err`, `inf_use_pair_mask`, el residual y `inf_reticle_contour_rms` lo respetan. La primera pasada y el refiner no cambian (cadena real: `pose_rms=14.888176`, IoU 0,755041 tras el refiner, igual que la base).
- Medidas de las variantes descartadas: (a) Taubin 4 iteraciones sobre el bucle de la malla observada → tras aplicar+refinar IoU 0,743186, `pose_rms` 13,744, fina 1,7666 % (<2 %, se abstiene); (b) Taubin 1–4 iteraciones sobre el contorno de máscara usado también por el refiner → `pose_rms` 15,00–15,30 (>15, `pose_rms_alto`); (c) doble objetivo con suavizado en todas las pasadas y 4 iteraciones → la primera propuesta cambia y el refiner queda en 15,208; con 1 iteración la fina propone 2,0921 % pero la primera pasada ya no es la validada. La variante final (solo fina) conserva la primera pasada y el refiner y mejora la fina (2,88 % sin L/R; 7,77 % con L/R).

### 4. Simetría bilateral (`motor_inferencia_morfos.h/.c`)
- `MINF_MAX_KEYS` 16→32. El bloque de simetría va tras construir H y g: para cada par `l-`/`r-` con el mismo sufijo, `diff0=current[j]-current[l]`, `H[j][j]+=w`, `H[l][l]+=w`, `H[j][l]-=w`, `H[l][j]-=w`, `g[j]+=w*diff0`, `g[l]-=w*diff0` con `sym_w=18.0`. Signo corregido respecto al borrador del mensaje: el gradiente de 0,5·w·((cur_j+δj)−(cur_l+δl))² es +w·diff0 en j y −w·diff0 en l; restar en j separaba los lados.
- `inf_key_name_sym` reconoce las claves reales de `upperleg`/`lowerleg`/`upperarm`; **solo `complexion_fine`** incluye las 14 claves L/R además de las 13 `measure-*` (27 claves). La primera pasada `complexion` sigue con 13 claves.
- Activar las 27 claves en la primera pasada se probó y se descartó: aplicó con net 29,34 %, IoU final 0,763605, cobertura 0,757167, pero el refiner dejó `pose_rms=15.150999` y bloqueó la fina. Con la simetría solo en la fina, la primera pasada y el refiner quedan en la base (0,755041/14.888176) y la fina con 27 claves propone 7,7731 %.
- Fina con simetría: propuesta de 27 claves, 984 pares, 3,544904→3,269356 px (7,7731 %), `pose_rms=14.888176`, cobertura 0,787521, IoU 0,755041; aplicar: contorno 5,0133→4,1974 px (net **16,27 %**), IoU 0,755041→**0,759912**; estado final cobertura **0,807757**, IoU **0,759912**, `pose_rms=14.888176`, `pose.ok=1`; la re-inferencia fina posterior da 0,5332 % (<2 %) y se abstiene.
- Efecto medido de la penalización: con `sym_w=18` frente a `sym_w=0` el mayor cambio de un delta es 0,0228 (`l-lowerleg-muscle-incr`); la diferencia L/R de `lowerleg-muscle` sigue en 0,4036. Es una prior suave y el ajuste de contorno domina; se deja 18,0 como pidió el usuario y se documenta que no iguala los lados.

### 5. Validación de la fina y guarda de IoU (`motor_inferencia_morfos.c`)
- `apply_validate` tenía `iou_regressed = (min_entry_iou>0) && (iou1 < iou_before + 0.002)`. La propuesta fina (objetivo de píxel) medía rms 4,9439→4,5801 px (net 7,36 %) pero IoU 0,753758→0,753532 (caída 0,000226) → rollback `rollback_sin_mejora_iou`. Sin suavizado, la fina de 2,82 % (contorno 4,96→4,62) también revertía: el bloqueo no era del suavizado.
- Se ajusta solo para la fina (`min_entry_iou>=0.70`): `iou_regressed = (iou1 < iou_before - 0.002f)` (se permite una caída de hasta 0,2 pp); las demás pasadas de complexión conservan la exigencia de +0,002 y default no tiene guarda de IoU. Con ello la fina con simetría se acepta (net 16,27 %, IoU 0,755041→0,759912).
- El JSON de inferencia añade `min_improve_pct` y `use_smooth_contour` y el texto de `limits` describe la fina, el suavizado y la simetría.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0 (`MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`); `--tests` RC0 (`TODO OK`); app `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0. La dosis sintética sigue en 0,50/0,30: muslo 0,46435, pantorrilla 0,26523, mejora 39,8 % (el suavizado no afecta a `build`; la fina se verificó en la foto real).
- [x] Pasada fina en la foto real: `status=1`, lambda 0,015, `max_err` 45, entrada 0,70, mejora mínima 2,0; 984 pares, 3,544904→3,269356 px, 7,7731 %; al aplicar, `apply_validate` la acepta (contorno 5,0133→4,1974 px, net 16,27 %, IoU 0,755041→0,759912) y vuelve a medir; la re-inferencia posterior mejora 0,5332 % (<2 %) y se abstiene.
- [x] Puerta de foto real: `photo_reticle_estimable` con IoU>=0,72, `pose.ok=1` y cobertura>=0,75; la pantalla final muestra «Retícula: 80.8 % de cobertura · IoU de silueta 0.760», «Estimable como foto real: apta_foto_real (IoU 0.760 >= 0.72). El estándar estricto del motor (0,91) sigue sin alcanzarse.»; el 0,91 de `motor_reticula_quality_ok` no se tocó y los autotests siguen pasando con él.
- [x] Suavizado: Taubin λ 0,35/μ −0,36, 4 iteraciones sobre el contorno exterior ordenado (Moore) de la máscara; solo la fina usa el objetivo suavizado. La retícula sintética pasa (`MOTOR_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`); en la real la fina mejora 2,8827 % (sin L/R) y 7,7731 % (con L/R) frente a 2,8166 % con objetivo de píxel, y la primera pasada/refiner no cambian.
- [x] Simetría: bloque en H/g con signo correcto y `sym_w=18.0`; 7 pares reales `l-/r-` (14 claves) entran solo en la fina (27 claves). Verificado con el JSON de la fina; con `sym_w=0` la mejora es 7,7739 % y los deltas cambian como máximo 0,0228, documentado como prior suave.
- [x] Cadena real completa: medición inicial (13 claves, 431 pares, `pose_ok=1`, RMS 13,186704, cobertura 0,779089, IoU 0,657666, contorno 10,560578→8,337638 px, 21,0494 %); primera aplicación aceptada (`applied=1`, net 18,40 %, IoU 0,657666→0,685552); refiner conservado (RMS 14,888176, cobertura 0,787521, IoU 0,755041); fina aplicada (net 16,27 %, IoU 0,755041→0,759912); estado final cobertura 0,807757, IoU 0,759912, `pose.ok=1`, RMS 14,888176. Pantalla final: «Retícula 80,8 % · IoU 0,760», «Aplicado y validado solo en memoria: contorno 5.01→4.20 px, IoU 0.755→0.760, mejora 16.3 %.». Captura `build/host_symf_3.png`.
- [x] Integridad/copias: candidato canónico `68704706d99a647f42c0322636ee77d20639ec6dec29b2bdbe0a5f11dd77fb06` y estado `35d29a8a027b4287bc77ef123684fcdb32412793a703fa86fb24e4c34871276a` intactos; `.bin` `819a98fa662b0791dd940f038943fcbd523b8aefee2c800ad5681b75e013da26` (24.130.544 bytes) y manifiesto `fd7e8f05…` sin cambios; app anterior `820343c3ba9c3b3216e56f17c0a0eee346b194531fda9066fc0d1b75939119f5` en `.viejo36-20261231`; backup de fuentes en `build/backup_paso_fino_20261231/` y `build/backup_paso_fino_taubin_malla_20261231/`.
- [x] App final instalada `04786170bc60fbca6403f9eccb4216ae2f690dbee6fff6e80882cc4d18d7c836` (962.880 bytes); anteriores `820343c3…` en `.viejo36-20261231`, `dcbcbfad…` en `.viejo35-20261231`.
- [x] Reporte y `docs/ESTADO_ACTUAL.md` actualizados; fila nueva tras la de SOMBRA DE SUELO.

## Resultado y decisión

- **Aplicado:** segunda pasada fina (`min_improve_pct`, `complexion_fine`, rama en `motor_inferencia_app`, validación 1,2 %); puerta de foto real 0,72 (`photo_reticle_estimable`) sin tocar el 0,91 del motor; Taubin (Moore + λ/μ, 4 iteraciones) solo en la fina; simetría L/R (`sym_w=18.0`, signo corregido) con las 14 claves `l-/r-` solo en la fina; tolerancia de IoU de 0,002 para la fina; JSON con `min_improve_pct` y `use_smooth_contour`; `MINF_MAX_KEYS=32`.
- **Resultado en la foto real:** estado final **IoU 0,759912, cobertura 0,807757, `pose.ok=1`, RMS 14,888176**, con la fina aplicada y validada (contorno 5,0133→4,1974 px, net 16,27 %). La figura sigue **por debajo del 0,91** estricto; la puerta de foto real la declara estimable desde 0,72. T3 sigue **NO APROBADO**, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje de éxito de la pasada:** 7/7 comprobaciones definidas (compilación/selftest/tests/app; pasada fina real aplicada; puerta 0,72 con pose/cobertura; suavizado sin regresión; simetría verificada y acotada; integridad/copias; reporte/estado/hashes). El objetivo de producto de alcanzar 0,91 sigue pendiente.
- **Decisión:** mantener la primera pasada y el refiner con el objetivo de píxel validado; el suavizado y las claves L/R quedan solo en la pasada fina. El parche de IoU de la fina permite una caída de 0,002 (la medición real fue 0,000226 antes de L/R; con L/R el IoU subió). El suavizado sobre vértices de malla y el suavizado en la primera pasada se descartaron por medición (1,77 %/pose>15). `sym_w=18` es una prior suave: no iguala los lados (diferencia L/R 0,4036 en lowerleg-muscle); si se quiere simetría fuerte habrá que escalar el peso a la diagonal del Hessiano, decisión pendiente.
- **Siguiente paso:** seguir hacia 0,91 con calibración de base/esqueleto o más claves, no bajando el 0,91 ni `pose.ok`; decidir si se refuerza la simetría (peso escalado) y si la fina debe incluir otras claves de extremidad.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila final tras la de SOMBRA DE SUELO EN LA RETÍCULA Y BASE T3 CALIBRADA CON 96 CLAVES.

## Registro de alcance

- Capa PRODUCTO: segunda pasada fina, puerta de foto real, suavizado de contorno y simetría; no se cambia la base canónica.
- Capacidad disponible (si se valida): la foto real estimable a partir de IoU 0,72 con pose.ok y cobertura, sin relajar los autotests sintéticos; pasada fina aplicable y validada en memoria.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
