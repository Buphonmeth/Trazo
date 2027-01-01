# Reporte — 2026-12-31 — diagnóstico rápido sobre la foto real en IoU 0,760: bandas de área y sensibilidad de las 96 claves

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — diagnóstico de la retícula y de la sensibilidad de morfos.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** sobre `time_huge_titis` ya ajustada a IoU 0,760 (cobertura 0,808), el usuario pide (1) desglose de píxeles B/T3 por bandas y (2) la lista de claves ordenada por `jac_rms` en ese estado, usando las 96 claves del `.bin` y excluyendo las `$md-$as/$ca/$af` de etnia/edad.
- **Entrega verificable:** salida del diagnóstico (bandas y CSV de sensibilidad), función de sensibilidad de todas las claves y harness que la invoca tras los tres clics; sin cambiar la conducta de la app.
- **Prueba de aceptación:** (1) el estado global reproduce IoU 0,760383 y cobertura 0,807757; (2) las bandas suman el total B/T3; (3) la sensibilidad usa 906 pares y coincide exactamente con el `jac_rms` del JSON final para las 27 claves; (4) se excluyen las 6 claves `$md-$as/$ca/$af`; (5) compilación/selftest/`--tests`/app RC0; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** harness que ejecuta Medir → Aplicar → Aplicar fina y llama al diagnóstico sobre el estado final; sin CUA.
- **Método de medición:** máscara observada `g_reticula.mask` y silueta `motor_t3_render_silhouette` a 507×760; pares type 1 con `MINF_BODY_SECTION_MASK`, `max_err` 45 px y `use_smooth_contour=1`, pesos Huber del solver.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_reticula`, `motor_t3`, `motor_medida_triangulos`, `motor_inferencia_morfos`, autotests, harness headless, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Sobre la foto `time_huge_titis` ya ajustada a IoU = 0.760 (cobertura = 0.808), imprimir (1) desglose de error de área por región y (100..500, 500..760) y (2) lista de claves ordenada por sensibilidad `jac_rms` en ese estado, sobre las 96 claves del `.bin` excluyendo `$md-$as/$ca/$af` de etnia/edad.

## Estado medido

- IoU global recomputado: **0,760383** (igual que `reticle_mask_iou`), B=80.902 px, T3=95.550 px, intersección=76.217 px, B fuera de T3=4.685 px, T3 fuera de B=19.333 px; `pose_rms`=14,888176; cobertura=0,807757. El estado coincide con el final de la cadena.

## 1. Desglose por bandas de y

| Banda (y) | B (px) | T3 (px) | Intersección | B fuera de T3 (px) | % de B fuera | T3 extra (px) | % de T3 extra | IoU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0..100 (cabeza/pelo) | 4.379 | 3.098 | 2.776 | **1.603** | 36,61 % | 322 | 10,39 % | 0,5905 |
| 100..500 (torso/brazos) | 56.624 | 67.423 | 55.045 | **1.579** | 2,79 % | **12.378** | 18,36 % | 0,7977 |
| 500..760 (piernas) | 19.899 | 25.029 | 18.396 | **1.503** | 7,55 % | **6.633** | 26,50 % | 0,6934 |
| Global | 80.902 | 95.550 | 76.217 | 4.685 | 5,79 % | 19.333 | 20,23 % | 0,760383 |

- Cabeza/pelo: **1.603 px de B quedan fuera de T3** (36,6 % del B de la banda); el sujeto tiene pelo/volumen que T3 no cubre. Es el IoU más bajo (0,5905), aunque solo 322 px de T3 sobran.
- Torso/brazos: lo dominante es **T3 de más: 12.378 px** (18,4 % del T3 de la banda); B fuera de T3 solo 1.579 px (2,8 %). Es la mayor contribución absoluta al sobrante global.
- Piernas: **T3 de más 6.633 px** (26,5 % del T3 de la banda), B fuera de T3 1.503 px (7,6 %); IoU 0,6934.
- El sobrante global de T3 (19.333 px) está concentrado en torso/brazos (64,0 %) y piernas (34,3 %); el faltante de B (4.685 px) está repartido casi por tercios entre cabeza (34,2 %), torso/brazos (33,7 %) y piernas (32,1 %).

## 2. Sensibilidad jac_rms de las 96 claves

- Se calcularon las **96 claves** con los **906 pares type 1** de la fina en el estado final (sección cuerpo, `max_err` 45 px, objetivo suavizado, pesos Huber). Las 27 claves del JSON final coinciden **exactamente** (`maxdiff` 0,0) con sus `jac_rms_px`; eso valida el cálculo.
- Se excluyen de la lista las 6 claves `$md-$as/$ca/$af` de etnia/edad: sus jac_rms son enormes (114,648; 50,571; 105,894; 27,029; 95,879; 15,837), pero no son claves de forma corporal. `Basis` (índice 0) tiene jac_rms 0 y no es un morph.
- Quedan **89 morphs** ordenados: 40 con jac_rms > 0 y 49 con 0 en ese estado. La lista completa está en `diagnostico_iou076_20261231/diag_076_sensibilidad_ordenada.csv` y la tabla sin ordenar con las 96 claves en `diag_076_sensibilidad.csv`.

### Top 20 (excluidas las 6 de etnia/edad y Basis)

| # | Clave | jac_rms | Grupo |
|---:|---|---:|---|
| 1 | `torso-scale-vert-incr` | 32,723351 | other |
| 2 | `$md-$fe-$yn-$av$mu-min$wg-$id$pr` | 5,251140 | md |
| 3 | `$md-$fe-$yn-$av$mu-$av$wg-$id$pr` | 5,248173 | md |
| 4 | `$md-$fe-$yn-min$mu-min$wg-$id$pr` | 5,248083 | md |
| 5 | `$md-$fe-$yn-min$mu-$av$wg-$id$pr` | 5,243983 | md |
| 6 | `$md-$fe-$ch-min$mu-min$wg-$id$pr` | 5,052543 | md |
| 7 | `$md-$fe-$ch-$av$mu-$av$wg-$id$pr` | 4,936312 | md |
| 8 | `$md-$fe-$ch-$av$mu-min$wg-$id$pr` | 4,936308 | md |
| 9 | `$md-$fe-$ch-min$mu-$av$wg-$id$pr` | 4,927407 | md |
| 10 | `$md-universal-$fe-$yn-min$mu-min$wg` | 4,323429 | md |
| 11 | `measure-chest-circ-decr` | 4,078669 | measure |
| 12 | `measure-shoulder-dist-decr` | 3,932342 | measure |
| 13 | `trazo_base_humano_real_v1` | 3,415160 | trazo |
| 14 | `hip-scale-horiz-incr` | 2,920574 | other |
| 15 | `$md-universal-$fe-$ch-min$mu-min$wg` | 2,565480 | md |
| 16 | `measure-hips-circ-incr` | 2,317003 | measure |
| 17 | `$md-universal-$fe-$yn-$av$mu-min$wg` | 2,240711 | md |
| 18 | `r-upperleg-scale-horiz-incr` | 1,668622 | lr |
| 19 | `$md-universal-$fe-$yn-min$mu-$av$wg` | 1,616984 | md |
| 20 | `measure-forearm-circ-decr` | 1,531810 | measure |

- El mayor impacto real es **`torso-scale-vert-incr` (32,72)**, que no está en la lista de 27 claves que usa el solver; es una palanca fija del modelo calibrado. Le siguen las `$md-$fe...$id$pr` (~4,9–5,25), que son morphs de identidad/expresión y tampoco entran en la inferencia de complexión; luego `measure-chest-circ-decr` (4,08) y `measure-shoulder-dist-decr` (3,93), que sí están en la fina.
- `trazo_base_humano_real_v1` (3,42) es la clave de calibración base, fija en 1,0; no es una variable del solver.
- Entre las 27 claves del solver, las de mayor jac_rms en el estado 0,760 son: `measure-chest-circ-decr` 4,0787, `measure-shoulder-dist-decr` 3,9323, `measure-hips-circ-incr` 2,3170, `r-upperleg-scale-horiz-incr` 1,6686, `measure-forearm-circ-decr` 1,5318, `measure-upperarm-circ-decr` 1,4840, `l-upperleg-scale-horiz-incr` 1,2924, `measure-thigh-circ-incr` 1,2430, `measure-knee-circ-decr` 0,9518, `measure-calf-circ-decr` 0,9033, `measure-calf-circ-incr` 0,9032, `measure-thigh-circ-decr` 0,8123, `r-upperleg-muscle-incr` 0,5754, etc.
- Las claves de pecho/mama (`breast-*`, `trazo_mama_*`), cabeza (`head-scale-*`), boca/cejas y varias `$md-$fe...maxcup` tienen jac_rms **0** en esta configuración: no afectan al contorno observado del cuerpo en los pares usados (por eso no explican el residual de 4,20 px).
- Aclaración del residual: el `4,20 px` de la pantalla es el RMS de **todos** los pares type 1 en la validación de aplicar la fina (5,0133→4,1974 px). La sensibilidad anterior se evalúa en el mismo estado final con los **906 pares de la fina** (max_err 45), cuyo RMS es 2,968302 px antes y 2,953418 px después; las 27 claves coinciden con el JSON final.

## Verificación

- [x] El estado global recomputado coincide: IoU **0,760383**, cobertura **0,807757**, `pose_rms` 14,888176; B=80.902, T3=95.550, intersección=76.217.
- [x] Bandas: 1.603 + 1.579 + 1.503 = 4.685 px de B fuera de T3; 322 + 12.378 + 6.633 = 19.333 px de T3 extra; B 4.379 + 56.624 + 19.899 = 80.902; T3 3.098 + 67.423 + 25.029 = 95.550.
- [x] Sensibilidad: 96 claves, 906 pares; las 27 claves del JSON final coinciden exactamente (`maxdiff` 0,0); 6 claves `$md-$as/$ca/$af` excluidas; Basis 0; 89 morphs ordenados.
- [x] Funciones de diagnóstico añadidas: `motor_inferencia_morfos_key_sensitivity` en `motor_inferencia_morfos.c/.h` y `trazo_photo_debug_dump_076` en `screens_photo.c`; no se cambia el flujo normal de la app.
- [x] `--selftest` RC0 (`MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54`); `--tests` `TODO OK`; app `--app --selftest` RC0.
- [x] Evidencia en `docs/references/motor_proporciones/t3_rgb_v2/diagnostico_iou076_20261231/`: `diag_076_bandas.csv`, `diag_076_sensibilidad.csv`, `diag_076_sensibilidad_ordenada.csv`, `host_diag076.log`.
- [x] Integridad: candidato canónico `68704706…`, estado `35d29a8a…`, `.bin` `819a98fa…` (24.130.544 bytes) y manifiesto `fd7e8f05…` intactos.
- [x] App instalada `ad17ddabe398c7f8151acb249742d00f23cb3becff07bb2ae335886f2653a5ec` (991.934 bytes); la anterior `2be6d4d8…` en `.viejo41-20261231` y `d01e4b0b…` en `.viejo40-20261231`.
- [x] Reporte y `docs/ESTADO_ACTUAL.md` actualizados; fila nueva tras la de ENDURECIMIENTO DE MEMORIA EN MOTOR_RETICULA.

## Resultado y decisión

- **Medido:** en el estado 0,760, el error está dominado por **T3 de más** (19.333 px, sobre todo 12.378 en torso/brazos y 6.633 en piernas) frente a B fuera de T3 (4.685 px, con 1.603 en cabeza/pelo). IoU por bandas: cabeza 0,5905, torso/brazos 0,7977, piernas 0,6934.
- **Sensibilidad:** `torso-scale-vert-incr` (32,72) domina el Jacobiano y no está en el solver; entre las claves del solver, `measure-chest-circ-decr` (4,08), `measure-shoulder-dist-decr` (3,93) y `measure-hips-circ-incr` (2,32) lideran. Las claves de mama/cabeza/boca no afectan al conjunto de pares usado (jac 0).
- **Lectura:** para bajar el residual de 4,20 px, la palanca más fuerte sería incluir/ajustar `torso-scale-vert-incr` o los morphs de identidad `$md-$fe...`, no las claves de mama. Es un hallazgo de diagnóstico; no se ha cambiado el conjunto de claves del solver en esta pasada.
- **Límite:** el diagnóstico es descriptivo y no valida R1–R6/R7 ni `measurement_fit`. T3 sigue NO APROBADO; el IoU 0,760 sigue bajo 0,91.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila final tras la de ENDURECIMIENTO DE MEMORIA EN MOTOR_RETICULA.

## Registro de alcance

- Capa PRODUCTO: diagnóstico de área y sensibilidad; no se cambia la base canónica ni el flujo de inferencia.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
