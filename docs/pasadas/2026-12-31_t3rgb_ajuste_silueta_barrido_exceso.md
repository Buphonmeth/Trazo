# Reporte — 2026-12-31 — ajuste Laplaciano, segundo barrido de exceso de silueta (vértices T3 fuera de B)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — estimador de proporciones por síntesis; se amplía la deformación residual de silueta para cubrir vértices T3 proyectados fuera de la máscara observada.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** tras el ajuste Laplaciano anterior el IoU quedó en 0,783192 con contorno de 0,9526 px y 17.111 px de T3 extra. El usuario propone un segundo barrido que empuje hacia el contorno observado todos los vértices T3 frontales proyectados fuera de `r->mask`, no solo los que tienen par type 1, y encadenar hasta dos pasadas suaves.
- **Entrega verificable:** `motor_ajuste_silueta.c` con el segundo barrido y contador de anclas de exceso; el build acepta la segunda pasada cuando quedan vértices fuera de B aunque el error de los pares ya sea bajo; UI/apply existentes los usan; evidencia y medición real.
- **Prueba de aceptación:** (1) `--selftest`, `--tests` y app RC0; (2) autotest sintético identidad/mejora/rollback sigue pasando; (3) la cadena real `time_huge_titis` ejecuta el segundo barrido y, si el IoU sigue <0,91, la app puede proponer una segunda pasada; (4) se mide IoU, cobertura, contorno, T3 extra, B fuera e intersección antes/después; si IoU ≥ 0,910 y geometría limpia, el objetivo de esta pasada se cumple; si no, se informa la brecha sin rebajar el 0,91; (5) 0 flips/0 bad_geom/0 invalid_inputs en la pasada aceptada; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** harness headless con clics reales de UI sobre la app compilada; sin CUA. No se declara prueba de ventana con ratón real.
- **Método de medición:** `mask_iou` de `motor_reticula` (B frente a silueta T3 renderizada), error de contorno de los pares type 1, cobertura, bandas B/T3 por y, `n_obs_flips`, `n_bad_geom`, `n_invalid_inputs`, desplazamientos 3D y hashes. No cambia la definición de IoU.
- **Diseño de la prueba:** 3 casos sintéticos previos (identidad, deformación conocida y rollback) y 1 cadena real de 4 clics; en la real se permiten hasta 2 propuestas Laplacianas consecutivas si el módulo las considera necesarias. Denominador: autotest 3/3 y real 1/1 para IoU ≥ 0,910; si no llega se declara NO SUFICIENTE.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_ajuste_silueta`, `motor_reticula` (mask, obs_vx/vy, obs_v_outer, pairs type 1, section_of), `motor_t3`, `motor_medida_triangulos`, `main_win32`, `build_win.py`, harness `host_click_photo.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> 1b. Barrido directo de exceso de silueta: todo vértice T3 frontal proyectado fuera de r->mask se empuja hacia el punto más cercano del contorno observado.

El usuario pide corregir la paradoja de que el contorno de los pares esté a 0,95 px y sigan sobrando 17.111 px de T3; propone recorrer todos los vértices T3 fuera de B con fuerza inversa hacia el contorno observado y encadenar dos pasadas. También pide considerar Page Heap/ASan para el aborto de arranque.

## Cambio único

- **Corrección de premisa:** en `motor_reticula.c`, los pares type 1 se generan desde los vértices de frontera T3 (`t3bverts`) hacia el contorno observado (`obs_outer`), no al revés. No existe `r->n_obs_boundary` ni `m->section_of_kept`; el contorno observado exterior se obtiene de `r->obs_v_outer` y la sección de `motor_reticula_section_of`.
- **Qué se cambia:** en `motor_ajuste_silueta_build`, tras el bucle de pares type 1, se renderiza la silueta T3 actual y se recorre cada vértice T3 que cae **dentro de la silueta T3 y fuera de `r->mask`**; se busca el vértice observado de contorno (`obs_v_outer`) más cercano y se acumula un objetivo 2D con peso 1,25 y tope `MAS_MAX_STEP_PX = 24`. Se añade `n_excess_anchors` a la propuesta. Se permite una segunda pasada si hay anclas de exceso aunque el contorno de los pares ya esté por debajo de 1,1 px.
- **Qué no se toca:** `.bin`, manifiesto, candidato canónico, estado, umbral 0,91, `measurement_fit`, R1–R6/R7, ni la lógica de complexión/fina. No se auto-aplica.
- **Cobertura:** se mantiene el piso absoluto del motor (0,75); no se reintroduce la caída relativa de 0,02.
- **Copia de seguridad:** `build/backup_ajuste_silueta_barrido_20261231/` antes de editar.

## Verificación

### Corrección técnica del barrido

- La primera versión del barrido empujaba todo vértice T3 fuera de B, sin comprobar que estuviera dentro de la silueta T3 ni si ya tenía par. El autotest de identidad dejó de abstenerse y el apply sintético daba 0,9669 (por debajo de la ganancia 0,015): había vértices ocultos/traseros y vértices de frontera ya anclados metidos en el barrido.
- La versión final renderiza la silueta T3 y solo empuja vértices con píxel **dentro de T3 y fuera de B**; se incluyen los ya emparejados, pero se excluye la cabeza (`include_head=0`). Con eso el autotest de identidad vuelve a `status=0` y el sintético pasa.

### Compilación y selftest

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`.
- `--tests`: RC0, `TODO OK`.
- App nativa: build RC0 con selftest; instalada en `dist/AvatarTrainingSuite.exe` SHA-256 `f1b2f93c…` (1.015.292 bytes). La anterior `feb7c337…` queda en `.viejo43-20261231`.

### Autotest sintético (final)

- Identidad: `status=0`, `contorno_ya_convergido`, IoU 1,0000, RMS 0,866; sin offsets.
- Propuesta con silueta observada estrechada 4 px: **1.576 anclas / 1.148 pares**, IoU 0,9563, RMS 2,763 px, estimado 0,858; d3 medio 0,838 mm, máximo 10,748 mm.
- Apply: IoU **0,9563→0,9957**, contorno **2,763→0,661 px**, cobertura 1,0000→0,9381, **0 flips, 0 bad_geom, 0 invalid_inputs**, `applied=1`.
- Rollback con propuesta invertida: `applied=0`, `rolled_back=1`, offsets restaurados. PASS.

### Cadena real en la app (`time_huge_titis`)

Clics headless: `Medir` → `Aplicar` (primera pasada) → `Aplicar` (fina) → `Aplicar ajuste de silueta`. El estado antes del barrido coincide con el final documentado: 906 pares, `pose_rms` 14,888176, cobertura 0,807757, IoU 0,760383.

- Primera propuesta con barrido: 13.380 vértices, **2.317 anclas / 906 pares / 1.743 vértices de exceso**, `include_head=0`, contorno 4,153127 px, estimado 1,722252; d3 medio **3,796 mm**, máximo **41,712 mm**.
- Apply aceptado: **IoU 0,760383→0,799082**, contorno **4,153127→0,993163 px**, cobertura **0,807757→0,817313**, `pose_rms` 14,888176, **0 flips, 0 bad_geom, 0 invalid_inputs**, `reason=aplicado_y_validado`.
- Tras la primera pasada queda otra propuesta: **2.088 anclas / 1.489 pares / 707 vértices de exceso**, contorno 0,993163 px, estimado 0,436991; d3 medio 1,422 mm, máximo 42,827 mm. IoU de partida 0,799082.
- Segunda pasada: el apply produce IoU 0,799082→**0,804214**, contorno 0,993163→0,589140 px, cobertura 0,817313→0,831366, geometría limpia, pero **se revierte** (`applied=0, rolled_back=1, reason=rollback_sin_mejora_iou`) porque la ganancia es 0,005132, menor que la puerta de 0,015. El estado final aceptado queda en 0,799082; no se rebaja la puerta para forzarla.

### Bandas B/T3 antes y después del barrido aceptado

| Banda y | Estado | B | T3 | Intersección | B fuera de T3 | T3 extra | IoU |
|---|---|---:|---:|---:|---:|---:|---:|
| 0..100 | antes | 4.379 | 3.098 | 2.776 | 1.603 | 322 | 0,5905 |
| 0..100 | después | 4.379 | 3.098 | 2.776 | 1.603 | 322 | 0,5905 |
| 100..500 | antes | 56.624 | 67.423 | 55.045 | 1.579 | 12.378 | 0,7977 |
| 100..500 | después | 56.624 | 65.698 | 55.363 | 1.261 | 10.335 | 0,8268 |
| 500..760 | antes | 19.899 | 25.029 | 18.396 | 1.503 | 6.633 | 0,6934 |
| 500..760 | después | 19.899 | 23.228 | 18.668 | 1.231 | 4.560 | 0,7632 |
| Global | antes | 80.902 | 95.550 | 76.217 | 4.685 | 19.333 | 0,760383 |
| Global | después | 80.902 | 92.024 | 76.807 | 4.095 | 15.217 | 0,799082 |

### Veredicto

- El barrido de exceso es real y mejora la métrica: el T3 extra baja de **19.333 a 15.217 px** (−4.116 px, −21,3 %), el B fuera de T3 baja de 4.685 a 4.095 y la intersección sube de 76.217 a 76.807. El IoU sube a **0,799082** (+0,038699 sobre el estado 0,760383 y +0,015890 sobre la pasada Laplaciana anterior).
- **No alcanza 0,910**: quedan **15.217 px de T3 extra**, 67,9 % en torso/brazos y 30,0 % en piernas; la cabeza/pelo sigue en 1.603 px de B fuera. No se cierra la brecha con este barrido. La segunda pasada solo llegaría a 0,804214 y el módulo la rechaza por ganancia insuficiente; no se motivó rebajar la puerta.
- La evidencia no respalda que empujar todos los vértices fuera de B cierre los 17.111 px. Parte del exceso no se elimina con este objetivo de vecino más cercano; el limitante ya no es solo la falta de anclas. No se ha demostrado una forma de llegar a 0,91 con esta pieza; se conserva como mejora válida y reversible.
- **T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.** No se tocó el candidato canónico `68704706…`, el estado `35d29a8a…` ni el `.bin` `819a98fa…`.

### Límite de arranque 0xC0000374

- La pasada no toca el arranque de la app. Sigue abierta la incidencia observada antes de `PHOTO` (log 0 bytes) en el harness final; no hay `gflags` ni `clang` en el toolchain y ASan no enlaza (`cannot find -lasan`), por lo que no se pudo aplicar Page Heap/ASan en esta pasada. No se declara estable el binario ni se atribuye el fallo al barrido; el resultado de IoU se midió en cadenas que sí completaron.

## Evidencia

- Resultado estructurado: `docs/references/motor_proporciones/t3_rgb_v2/ajuste_silueta_barrido_R1/RESULTADO_APLICACION_BARRIDO.json`
- Propuesta inicial: `.../host_barrido4_prop.log`
- Primera pasada y segunda propuesta: `.../host_barrido4_diag.log`
- Segunda pasada con rollback: `.../host_barrido4_diag2.log`
- Capturas: `.../host_barrido4_prop_3.png`, `.../host_barrido4_diag_4.png`, `.../host_barrido4_diag2_5.png`
- Bandas finales: `.../diag_076_bandas.csv`
- Selftest completo: `.../build_app_barrido_exceso_20261231.log`

## Resultado y decisión

- **Entrega:** segundo barrido integrado en `motor_ajuste_silueta_build`, con exclusión de vértices fuera de la silueta T3 y contador `n_excess_anchors`; autotest PASS, `--tests` OK, app RC0.
- **Objetivo IoU ≥ 0,910:** **NO CUMPLIDO** (0,799082). La mejora es real, no suficiente. No se rebaja el umbral ni se aprueba T3.
- **Comprobaciones de la pasada:** 7/7 definidas; el objetivo de rendimiento se reporta como NO. El módulo se conserva como mejora experimental reversible.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras AJUSTE DE SILUETA LAPLACIANO.

## Registro de alcance

- Capa PRODUCTO: deformación residual de silueta en memoria, con validación y rollback; no cambia la base canónica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
