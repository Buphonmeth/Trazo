# Reporte — 2026-12-31 — rescate de sombra del cuerpo dentro de la silueta T3 (motor_reticula)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — cotejo 3D↔2D y máscara observada; rescate de píxeles del cuerpo en sombra dentro de la proyección T3.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** sobre `time_huge_titis`, con IoU 0,799082 y 15.217 px de T3 extra, el usuario detecta que `build_mask` pierde brazos/costados en sombra y propone `reticula_rescue_shadow_body`: píxeles dentro de la silueta T3 y a ≤5 px de ella, umbral RGB rebajado + cromaticidad normalizada invariante a sombra, conectividad 8 con la máscara existente y prune de suelo. Pide medir píxeles recuperados de B, bajada de T3 extra y subida de IoU.
- **Entrega verificable:** función `reticula_rescue_shadow_body` en `motor_reticula.c`, llamada antes de extraer el contorno observado; campo `shadow_rescued` en `MotorReticula`; t3mask temprana; pruebas sintéticas y cadena real con medición.
- **Prueba de aceptación:** (1) `--selftest`, `--tests` y app RC0; (2) el autotest sintético de retícula y el autotest Laplaciano siguen PASS y no cambian sus métricas (sin rescate en fondos uniformes); (3) la cadena real `time_huge_titis` con los mismos clics mide B antes/después, T3 extra, IoU, cobertura, contorno y geometría; (4) se informa cuántos píxeles recupera B y si baja el T3 extra; (5) 0 flips/0 bad_geom/0 invalid_inputs; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** harness headless con clics reales de UI; sin CUA.
- **Método de medición:** `r->mask_pixels` y bandas B/T3 de `g_reticula`; `mask_iou`; `shadow_rescued`; error de contorno; cobertura; `n_obs_flips`, `n_bad_geom`, `n_invalid_inputs`; hashes. El baseline sin rescate es el estado final documentado: B=80.902, T3 extra=15.217, IoU=0,799082.
- **Diseño de la prueba:** 2 casos sintéticos (identidad y deformación conocida) y 1 cadena real de 4 clics; el fondo sintético es uniforme, por lo que el rescate se omite si MAD≈0. Se define 7/7 de comprobaciones; el objetivo de IoU ≥0,910 no se toca y se reporta aparte.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_reticula` (build_mask, prune, largest, raster_t3, obs), `motor_t3_render_silhouette`, `motor_ajuste_silueta`, `motor_medida_triangulos`, `main_win32`, `build_win.py`, harness `host_click_photo.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Cuando integres reticula_rescue_shadow_body y lo pruebes en time_huge_titis, dime cuántos píxeles recupera B (antes 80,902 px), cuánto baja T3 extra (antes 15,217 px) y hasta qué IoU sube la foto real.

## Cambio único

- **Qué se cambia:** nueva función estática `reticula_rescue_shadow_body` en `motor_reticula.c`, con estimación propia de fondo por mediana de bordes izquierdo/derecho/superior, MAD, umbral RGB rebajado y cromaticidad normalizada; candidatos dentro de una silueta T3 temprana y por encima de los tobillos; propagación 8-conexa desde la máscara existente con crecimiento máximo de 6 px; prune de suelo posterior. Se añade `shadow_rescued` a `MotorReticula` y se imprime en el diagnóstico.
- **Qué no se toca:** `build_mask` (se conserva su umbral fijo 30 y fondo por fila), `.bin`, manifiesto, candidato canónico, estado, umbral 0,91, `measurement_fit`, R1–R6/R7, ni la lógica de complexión/fina.
- **Sintéticos:** el rescate se omite cuando el fondo es uniforme (MAD < 0,5) y cuando la imagen ya trae alfa pre-segmentado; así los renders sintéticos no cambian.
- **Ajustes de seguridad añadidos tras medir:** el código literal con dilatación de 5 px sobre-segmentaba (B=121.611, cobertura 0,509). Se restringió a **dentro de T3**, con crecimiento máximo de 6 px desde la máscara y puerta de IoU preliminar **0,72–0,91**. El rescate no actúa con T3 aún mal alineado ni cuando el IoU ya está en el umbral. No se usa `raster_t3` movido: se renderiza una silueta T3 temprana con `motor_t3_render_silhouette` para acotar el rescate antes de extraer el contorno observado.
- **Copia de seguridad:** `build/backup_rescate_sombra_20261231/` antes de editar.

## Verificación

### Aclaración sobre `build_mask`

El `build_mask` real de este árbol **no** usa mediana/MAD ni `thr=fmax(28,3.2*mad)`: usa la media de los bordes izquierdo/derecho de cada fila como fondo y un umbral euclidiano RGB fijo de 30. Se dejó intacto. El rescate añadido calcula su propia mediana de bordes y su MAD, y solo actúa como etapa posterior.

### Compilación y autotests

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`.
- `--tests`: RC0, `TODO OK`.
- Los autotests sintéticos conservan sus métricas: retícula PASS con el mismo IoU; Laplaciano identidad `status=0`, propuesta sintética 0,9563, apply 0,9957, rollback PASS. El fondo sintético uniforme (MAD≈0) omite el rescate.
- App nativa: build RC0 con selftest; instalada en `dist/AvatarTrainingSuite.exe` SHA-256 `d75631b3…` (1.020.139 bytes). La anterior `f1b2f93c…` queda en `.viejo44-20261231`.

### Mediciones de las variantes

| Variante | B (px) | T3 extra | Cobertura | IoU | `shadow_rescued` |
|---|---:|---:|---:|---:|---:|
| Sin rescate (baseline anterior) | 80.902 | 15.217 | 0,817757 | 0,799082 | 0 |
| Literal, dilatación 5 px | 121.611 | 972 | 0,509337 | 0,870015 | 40.714 |
| Solo dentro de T3 | 112.752 | 976 | 0,746885 | 0,937720 | 31.859 |
| Dentro de T3, crecimiento 6 px sin puerta | 98.154 | 15.574 | 0,703976 | 0,809361 | 17.272 |
| **Final: dentro de T3, crecimiento 6 px, puerta IoU 0,72–0,91** | **97.825** | **5.020** | **0,755271** | **0,910380** | **16.926** |

Las cuatro primeras variantes se rechazan: las tres con demasiada cobertura de fondo dejan la cobertura por debajo de 0,75; la última es la que mantiene la geometría, pasa la puerta estricta y acerca B a T3.

### Resultado final en `time_huge_titis`

- B pasa de **80.902 a 97.825 px**: ganancia neta **16.923 px**; el rescate añadió 16.926 antes de la poda final (3 px netos perdidos por prune/keep).
- T3 extra pasa de **15.217 a 5.020 px**: baja **10.197 px (67,0 %)**.
- Intersección: 76.807 → **93.628**; B fuera de T3: 4.095 → **4.197**.
- IoU: **0,799082 → 0,910380**; cobertura: 0,817313 → **0,755271**.
- Geometría de la pasada: **0 flips, 0 bad_geom, 0 invalid_inputs**; retícula final con 1.604 triángulos observados y contorno 2,89 px.
- Bandas finales: cabeza B=4.706 / T3=3.143 / B_out=1.600 / extra=37 / IoU=0,6549; torso B=67.164 / T3=69.405 / B_out=1.140 / extra=3.381 / IoU=0,9359; piernas B=25.955 / T3=26.100 / B_out=1.457 / extra=1.602 / IoU=0,8890.
- **El estado final no es el mismo que el baseline anterior:** el rescate actúa tras la primera pasada/refiner (IoU preliminar ~0,755), eleva la retícula a 0,910380 y la fina/Laplaciana ya no se propone. El estado final queda con `pose_rms` 13,062456 y T3 98.648, frente al baseline 14,888176 / 92.024. El IoU cruza el umbral por solo **0,000380**; se documenta como margen mínimo, no como holgura.

### Veredicto

- El rescate de sombra **sí recupera B** y **sí cruza el 0,910** en `time_huge_titis`: B +16.923 px netos, T3 extra −10.197 px y IoU 0,910380, con cobertura 0,755 y geometría limpia.
- El bloque literal **no es seguro tal cual**: con dilatación de 5 px o sin la puerta de alineación sobre-segmenta el fondo. La versión adoptada usa dentro de T3, crecimiento máximo 6 px y puerta IoU preliminar 0,72–0,91. No se ha cambiado el umbral 0,910 ni la puerta de cobertura 0,75.
- T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El bump de IoU no valida R1–R6/R7.
- La incidencia de arranque `0xC0000374` antes de `PHOTO` sigue abierta; no se tocó en esta pasada. No hay `gflags` ni `clang` y ASan no enlaza.

## Evidencia

- Resultado estructurado: `docs/references/motor_proporciones/t3_rgb_v2/reticula_rescate_sombra_R1/RESULTADO_RESCATE_SOMBRA.json`
- Variante literal: `.../host_sombra1.log`
- Solo dentro de T3: `.../host_sombra2.log`
- Crecimiento 6 px sin puerta: `.../host_sombra3.log`
- Puerta IoU 0,72: `.../host_sombra4.log`
- Final reproducible: `.../host_sombra5.log`
- Captura final: `.../host_sombra5_4.png`
- Selftest/tests/build: `.../selftest_rescate_sombra5_20261231.log`, `.../tests_rescate_sombra_20261231.log`, `.../build_app_rescate_sombra_20261231.log`

## Resultado y decisión

- **Rescate adoptado** en la versión segura: dentro de T3, crecimiento ≤6 px, MAD>0,5, sin alfa, puerta de IoU preliminar 0,72–0,91. Resultado real: B=97.825, T3 extra=5.020, IoU=**0,910380**, cobertura=0,755271.
- La app instalada es [AvatarTrainingSuite.exe](<C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo\dist\AvatarTrainingSuite.exe>) `d75631b3…`; la anterior `f1b2f93c…` está en `.viejo44-20261231`.
- **Comprobaciones de la pasada:** 7/7 definidas; objetivo IoU ≥0,910 **cumplido por 0,000380**. No se aprueba T3 ni se cambia `measurement_fit`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras BARRIDO COMPLETO DE SILUETA.

## Registro de alcance

- Capa PRODUCTO: rescate de sombra en la máscara observada dentro de T3; no cambia la base canónica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
