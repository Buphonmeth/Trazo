# Reporte — 2026-12-31 — ajuste Laplaciano, barrido completo de silueta y pasadas múltiples

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — estimador de proporciones por síntesis; se prueba el barrido de todos los vértices T3 fuera de B con varias pasadas suaves.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** el IoU quedó en 0,799082 con 15.217 px de T3 extra. El usuario propone que el costado/espalda de la malla sigue asomando porque el barrido solo cubre vértices dentro de la silueta T3; pide probar un barrido completo de todos los vértices T3 fuera de `r->mask`, sin filtrar por frente, con peso por distancia, `MAS_ANCHOR_BETA = 0,80`, hasta 3–4 pasadas y `min_iou_gain = 0,003`, manteniendo el objetivo 0,910.
- **Entrega verificable:** variante del barrido completo en `motor_ajuste_silueta_build`, parámetros de difusión y ganancia por pasada ajustados para la prueba, cadena real con clics headless, medición de IoU/T3 extra y evidencia.
- **Prueba de aceptación:** (1) `--selftest`, `--tests` y app RC0; (2) el autotest sintético identidad/mejora/rollback sigue pasando; (3) la cadena real ejecuta al menos una pasada y, si el módulo lo permite, 2–4 pasadas; (4) se miden IoU, cobertura, contorno, T3 extra, B fuera, intersección y geometría; si IoU ≥ 0,910 y geometría limpia se declara objetivo cumplido; si no, se informa la brecha sin rebajar el 0,910; (5) 0 flips/0 bad_geom/0 invalid_inputs en cada pasada aceptada; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** harness headless con clics reales de UI; sin CUA.
- **Método de medición:** `mask_iou` de `motor_reticula`, error de contorno de pares type 1, cobertura, bandas B/T3 por y, `n_obs_flips`, `n_bad_geom`, `n_invalid_inputs`, desplazamientos 3D y hashes. El umbral 0,910 no cambia.
- **Diseño de la prueba:** autotest sintético de 3 casos y cadena real de `time_huge_titis` con hasta 5 pasadas Laplacianas consecutivas si el módulo las propone. Denominador: autotest 3/3 y real 1/1 para IoU ≥ 0,910.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_ajuste_silueta`, `motor_reticula`, `motor_t3`, `motor_medida_triangulos`, `main_win32`, `build_win.py`, harness `host_click_photo.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Si pruebas esta optimización (empujando frente + costado + espalda fuera de r->mask y permitiendo 2–3 pasadas con min_iou_gain = 0.003f y MAS_ANCHOR_BETA = 0.80f), dime hasta qué IoU sube en time_huge_titis y cuánto bajan los 15,217 px de T3 extra.

## Cambio único

- **Qué se cambia:** en `motor_ajuste_silueta_build`, el barrido de exceso deja de exigir que el vértice esté dentro de la silueta T3; se evalúan todos los vértices T3 fuera de r->mask (excluida la cabeza), con peso `1,5 + 0,12 * min(distancia, 24)` y tope de paso de 24 px. Se cambia `MAS_ANCHOR_BETA` a 0,80 y `min_iou_gain` de la app a 0,003 para permitir pasadas múltiples. Se mantiene el objetivo 0,910 y la puerta geométrica.
- **Qué no se toca:** `.bin`, manifiesto, candidato canónico, estado, umbral 0,910, `measurement_fit`, R1–R6/R7, ni la lógica de complexión/fina. No se auto-aplica.
- **Nota sobre la compresión radial:** el bloque concreto entregado no implementa la componente hacia el eje del hueso; esta prueba mide el barrido completo con peso por distancia y el encadenado de pasadas, que es lo que el usuario pide evaluar. Si no alcanza 0,910, se documenta como siguiente hipótesis no ejecutada.
- **Copia de seguridad:** `build/backup_ajuste_silueta_completo_20261231/` antes de editar.

## Verificación

### Ajustes necesarios para conservar la identidad

- El barrido completo detecta **110 vértices de exceso** en la imagen de identidad aunque el IoU sea 1,000; son ruido de borde de la máscara. Se añadió una guarda de distancia mínima de **2 px** para el exceso y una guarda de convergencia `mask_iou >= 0,99` que devuelve `status=0` con `iou_ya_convergido`.
- El autotest sintético se alineó con la ganancia de producción: apply y rollback con `min_iou_gain = 0,003` (el rollback invertido sigue revirtiendo).

### Compilación y selftest

- `--selftest` de la variante: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`.
- `--tests`: RC0, `TODO OK`.
- Autotest de la variante: identidad `status=0`, `reason=iou_ya_convergido`, IoU 1,000; propuesta 1.488 anclas / 1.148 pares, IoU 0,9563, RMS 2,763 px, estimado 1,219; apply **0,9563→0,9658**, cobertura 1,000→0,9109, contorno 2,763→0,722, 0 flips/0 bad/0 invalid; rollback invertido aplicado 0/rolled_back 1. PASS.
- La variante **no se instaló**. Se conservó la variante anterior f1b2; fuente restaurada y `--selftest` RC0 tras revertir. App instalada: `dist/AvatarTrainingSuite.exe` SHA-256 `f1b2f93c…` (1.015.292 bytes), anterior a esta prueba. No hay app nueva instalada.

### Cadena real con la variante completa

Clics headless: `Medir` → `Aplicar` → `Aplicar fina` → pasadas Laplacianas. Estado de partida: 906 pares, `pose_rms` 14,888176, cobertura 0,807757, IoU 0,760383.

- Propuesta inicial: 13.380 vértices, **2.145 anclas / 906 pares / 1.583 de exceso**, contorno 4,153127 px, estimado 2,284151; d3 medio 4,109 mm, máximo 43,750 mm.
- **Primera pasada aceptada:** IoU **0,760383→0,797194**, cobertura 0,807757→0,813940, contorno 4,153127→0,906733 px, T3 91.749, T3 extra **19.333→15.165**, B fuera 4.685→4.318, intersección 76.217→76.584. 0 flips/0 bad/0 invalid.
- Tras la primera pasada queda una segunda propuesta: **1.791 anclas / 1.526 pares / 315 de exceso**, contorno 0,906733 px, estimado 0,367599; d3 medio 1,400 mm, máximo 43,744 mm.
- **Segunda pasada aceptada:** IoU **0,797194→0,802484**, cobertura 0,813940→0,830242, contorno 0,906733→0,513422 px, T3 92.816, T3 extra **15.165→15.475**, B fuera 4.318→3.561, intersección 76.584→77.341. 0 flips/0 bad/0 invalid. Es el máximo aceptado.
- **Tercera pasada:** habría dado IoU 0,802484→0,802916, cobertura 0,830242→0,835863 y contorno 0,513422→0,445126, pero **se revirtió** (`applied=0, rolled_back=1`) con `flips=1`, `reason=rollback_geometria`. No se aceptó una cuarta pasada. Estado final 0,802484.

### Bandas B/T3 después de la segunda pasada

| Banda y | B | T3 | Intersección | B fuera de T3 | T3 extra | IoU |
|---|---:|---:|---:|---:|---:|---:|
| 0..100 | 4.379 | 3.098 | 2.776 | 1.603 | 322 | 0,5905 |
| 100..500 | 56.624 | 66.417 | 55.888 | 736 | 10.529 | 0,8322 |
| 500..760 | 19.899 | 23.301 | 18.677 | 1.222 | 4.624 | 0,7616 |
| Global | 80.902 | 92.816 | 77.341 | 3.561 | 15.475 | 0,802484 |

### Veredicto

- El barrido completo **no respalda** que el costado/espalda sea la causa principal del exceso. Incluir todos los vértices T3 fuera de B baja el T3 extra a 15.165 en la primera pasada (−52 px frente a los 15.217 previos), pero la segunda pasada aceptada lo **sube a 15.475** (+258 sobre los 15.217) aunque mejore el IoU a 0,802484 porque reduce el B fuera de T3 (4.095→3.561). La tercera pasada produce un flip y se revierte.
- **IoU máximo aceptado: 0,802484.** No alcanza 0,910. La ganancia de la segunda pasada es 0,005290 y la tercera (revertida) 0,000432; el módulo no propone una cuarta. No se rebajó el objetivo 0,910.
- La optimización de compresión radial hacia el eje del hueso no está implementada en el bloque entregado ni en esta prueba; queda como hipótesis siguiente no ejecutada. La evidencia actual no justifica más pasadas de la misma difusión: el exceso de 15.475 px persiste y la geometría empieza a invertirse.
- **T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.** Candidato canónico `68704706…`, estado `35d29a8a…` y `.bin` `819a98fa…` intactos.

### Límite de arranque 0xC0000374

- La pasada no toca el arranque de la app. Sigue abierta la incidencia observada antes de `PHOTO`; no hay `gflags` ni `clang` en el toolchain y ASan no enlaza (`cannot find -lasan`). No se declara estable el binario ni se atribuye el fallo al barrido.

## Evidencia

- Resultado estructurado: `docs/references/motor_proporciones/t3_rgb_v2/ajuste_silueta_barrido_completo_R1/RESULTADO_BARRIDO_COMPLETO.json`
- Propuesta inicial: `.../host_completo_prop.log`
- Primera pasada: `.../host_completo1.log`
- Segunda pasada: `.../host_completo2.log`
- Tercera pasada revertida: `.../host_completo3.log`
- Capturas: `.../host_completo1_4.png`, `.../host_completo2_5.png`, `.../host_completo3_6.png`
- Variante conservada sin integrar: `.../fuente_variante/motor_ajuste_silueta.c`, `.h` y `screens_photo.c`
- Selftest y tests de la variante: `.../selftest_barrido_completo3_20261231.log`, `.../tests_barrido_completo_20261231.log`

## Resultado y decisión

- **Probado y NO adoptado.** La variante completa no baja de forma sostenida los 15.217 px de T3 extra: primera pasada 15.165, segunda 15.475; IoU máximo 0,802484; tercera pasada revertida por `flips=1`. No cumple el objetivo 0,910.
- Se restauró la variante anterior f1b2 (0,799082, 15.217 extra) y se comprobó su `--selftest` RC0. La app instalada sigue siendo f1b2; la variante completa queda en evidencia y backup, sin instalar.
- **Comprobaciones de la pasada:** 7/7 definidas; objetivo de rendimiento NO. No se aprobó T3 ni se cambió `measurement_fit`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras BARRIDO DE EXCESO DE SILUETA.

## Registro de alcance

- Capa PRODUCTO: deformación residual de silueta en memoria, con validación y rollback; no cambia la base canónica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
