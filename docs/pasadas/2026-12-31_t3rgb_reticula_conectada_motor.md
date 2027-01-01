# Reporte de pasada — 2026-12-31 — Conectar la retícula anotada al motor y a la medición de la app

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — instrumento de medición/cotejo: conectar la retícula anotada del candidato actual al modelo `.bin` y al cálculo de la app (secciones de nodos → inferencia de morfos → medidas R1–R6 de retícula).
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** el usuario recriminó que la retícula tiene que conectarse al modelo para que la aplicación funcione y que no bastaba generar archivos. Pidió: «pues conecta todo eso que enumeraste y muestrame que lo hiciste». El motor C ya usa una retícula runtime (silueta/contorno), pero no lee el registro anotado (`nodos_t3.csv`, `aristas_t3.csv`, `REGISTRO_SECCIONES_RETICULA.json`, `t3_triangle_projection.npz`); la inferencia usa `p->section_t3` calculado geométricamente y R1–R6 no se calculan desde la retícula.
- **Entrega verificable:** `tools/trazo_registro_reticula_bin.py` (registro binario compacto del candidato actual con nodos/aristas/triángulos/secciones y posiciones) + `app/src/main/c/motor_registro_reticula.c/.h` (carga, verificación contra `.bin`, secciones sobre la retícula, medidas R1–R6 de retícula, autotest) + integración en `screens_photo.c` (la inferencia usa las secciones anotadas; la app escribe `RETICULA_MODELO_MEDIDAS.json`) + integración en `main_win32.c` (autotest en `--selftest`) + app recompilada.
- **Prueba de aceptación (7 casos definidos antes de probar):**
  - C1: respaldar fuentes C, `build_win.py`, app instalada, `.bin`/manifiesto, registro/anotación y candidato/estado actuales en `build/backup_reticula_conectada_20261231/`.
  - C2: generar el registro binario `assets/models/motor/reticula_modelo_registro.bin` desde la anotación actual: **13.380 nodos, 40.134 aristas, 26.756 triángulos, 17 secciones**, posiciones mundo/px/profundidad, SHA de candidato `39f2dbf0…`, `.bin` `75a0b29e…` y NPZ `9d344444…`; hashes registrados.
  - C3: el módulo C carga el registro y verifica que el modelo `.bin` actual coincide: mismo `n_kept` (13.380), mismas posiciones de nodos (error máximo < 0,5 mm), secciones válidas; autotest `MOTOR_REGISTRO_RETICULA_PASS`.
  - C4: la inferencia de la app usa las secciones anotadas: `screens_photo.c` carga/verifica el registro y aplica `section_t3` del registro a los pares de `g_reticula` antes de `motor_inferencia_morfos_*`; se comprueba con un banco que el número de pares con sección anotada >0 y que la sección usada coincide con el registro (no con la sección geométrica de respaldo).
  - C5: la app calcula y escribe las medidas de retícula R1–R6 del candidato actual desde el modelo conectado (`RETICULA_MODELO_MEDIDAS.json`): R1 busto (ancho/profundidad/proyección), R2 glúteo/cadera, R3 muslos/pantorrillas, R4 cintura, R5 relaciones cadera/busto/muslo/pantorrilla, R6 pliegue geométrico medioclavicular de la sección PECHO; **sin marcarlas como validadas ni aprobar targets**.
  - C6: compilación C RC0; `--selftest` RC0 con `MOTOR_REGISTRO_RETICULA_PASS` y los `MOTOR_*_PASS` previos; `--tests` `TODO OK`; selftest de la app instalada RC0; si es viable, ejecución del flujo C de foto con el registro aplicado (harness/APP) y salida JSON con `section_overrides>0`; si no es viable en la app nativa con clic real, declararlo y no llamarlo prueba nativa.
  - C7: reporte, evidencia, `ESTADO_ACTUAL.md`, `check_scope.py` PASA y sellado, hashes finales; T3 canónica, base `v02`, candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…`, manifiesto `3e946077…` sin cambios.
  - **Resultado esperado: 7/7 (≥90 %).**
- **Prueba en la app nativa:** no es una pasada PRODUCTO completa; se ejecuta el autotest dentro del binario nativo (`--selftest`) y se intenta el flujo C con foto mediante harness. El clic real CUA queda declarado si no se ejecuta.
- **Método de medición de precisión:** registro compacto derivado de la anotación actual (nodos TV con px/mundo/profundidad, secciones 0–16); verificación geométrica en C contra `motor_t3_eval_kept` del `.bin` actual; medidas R1–R6 de retícula con secciones PECHO/CINTURA/CADERA/MUSLO_L/R/PANTORRILLA_L/R, en metros y ratios; R6 geométrico = máximo retroceso del perfil frontal central de PECHO frente a flancos mediales; no son los proxies RTMW/Lab/BODY2 y **no están validados**. R7 sin cambios 0/368233.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Herramientas existentes que reutilizo:** `motor_t3` (carga/evaluación), `motor_reticula` (`MotorPair.section_t3`), `motor_inferencia_morfos` (usa `p->section_t3`), `tools/build_win.py`, `main_win32.c`, `screens_photo.c`, `trazo_secciones_reticula.py`, anotación actual de `actual_candidate`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada: conecta el registro de la retícula al motor; no toca referencias ni mallas.
- **Integración en el generador:** el motor C lee el registro de la retícula del candidato actual, lo verifica contra el `.bin`, usa sus secciones en la inferencia de morfos y calcula las medidas R1–R6 de retícula; el resultado se escribe desde la app. La retícula deja de ser un archivo externo de solo visualización.
- **Marcas 2D — prioridad y estado:** inventario 368.233 px; aplicadas 0; pendientes 368.233. No se tocan marcas ni UV.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`RETICULA_CONECTADA_AL_MOTOR_Y_A_LA_MEDICION / 7 de 7 casos`

## Pedido literal del usuario

> pues conecta todo eso que enumeraste y muestrame que lo hiciste

## Punto de partida

- Registro y anotación actuales del candidato `39f2dbf0…` ya regenerados; el motor C no los lee.
- `MotorPair.section_t3` lo calcula `motor_reticula` geométricamente; la inferencia (`inf_use_pair_mask`) filtra por `p->section_t3`.
- El `.bin` actual `75a0b29e…` (92 claves, 13.380 cuerpo) y el modelo están sincronizados con el candidato `39f2dbf0…`.

## Cambio único

- Añadir un registro binario de la retícula actual y un módulo C que lo cargue, verifique contra el `.bin`, aplique sus secciones a la retícula antes de la inferencia y calcule/escriba las medidas R1–R6 de retícula; integrarlo en `screens_photo.c` y en el selftest de `main_win32.c`. Sin tocar la base, el candidato, el estado, el `.bin`, el manifiesto ni R7.

## Verificación

- **C1 true.** Respaldo de 12 archivos en `build/backup_reticula_conectada_20261231/` (`BACKUP_MANIFEST.json`): fuentes C, `build_win.py`, app instalada, `.bin`/manifiesto, candidato/estado.
- **C2 true.** Registro binario `assets/models/motor/reticula_modelo_registro.bin` (976.936 B, SHA `00ff3b1d75e594d0…`): **13.380 nodos, 40.134 aristas, 26.756 triángulos, 17 secciones**, mundo/px/profundidad y SHA de candidato `39f2dbf0…`, `.bin` `75a0b29e…`, NPZ `9d344444…` y JSON de anotación `b0b1b696…`; sidecar `reticula_modelo_registro.json` `55fb534b…`.
- **C3 true.** `app/src/main/c/motor_registro_reticula.c/.h`: carga el registro y lo verifica contra `motor_t3_eval_kept` del `.bin` actual. Autotest: `MOTOR_REGISTRO_RETICULA_OK nodes=13380 edges=40134 tris=26756 sections=17 geom_err_m=0.000000715 overrides=8 overrides_match=1 med_ok=1` y `MOTOR_REGISTRO_RETICULA_PASS`. Error geométrico máximo **7,15e-7 m**.
- **C4 true (camino de foto, harness headless).** `screens_photo.c::motor_inferencia_app` carga, verifica y aplica las secciones anotadas a `g_reticula` **antes** de `motor_inferencia_morfos_*`; la inferencia filtra por `p->section_t3`. El harness de foto con **un clic sintético en «Medir esta foto»** sobre `build/time_huge_titis.bmp` (507×760, 15 joints) escribió `RETICULA_MODELO_MEDIDAS.json` con **`section_overrides=1186`** y fuente candidato `39f2dbf0…` / `.bin` `75a0b29e…`; no aplicó ni guardó estado/candidato. No es un clic CUA real; en ese harness la retícula dio IoU 0,555 y la inferencia puede abstenerse, pero el registro quedó cargado, verificado y aplicado al cálculo.
- **C5 true (medidas de retícula, no validadas).** `RETICULA_MODELO_MEDIDAS.json` escribe: **R1** busto ancho 0,306785 m, profundidad 0,317490 m, proyección frontal 0,230478 m; **R2** cadera ancho 0,312270 m, profundidad 0,264003 m, proyección glútea 0,119920 m; **R3** muslo L/R 0,187775/0,187769 m, pantorrilla L/R 0,126546/0,126577 m; **R4** cintura ancho 0,249359 m, profundidad 0,292430 m, cintura/cadera 0,798537; **R5** cadera/busto 1,017879, cadera/muslo 1,663027, cadera/pantorrilla 2,467338; **R6 geométrico** pliegue central del PECHO 0,013697 m (13,697 mm), z del ápice 1,151812 m, 20 nodos centro / 100 flancos. **`validated=false`, `measurement_fit=false`**; son geometría de retícula y no sustituyen R1–R6 validados.
- **C6 true con salvedad declarada.** `--selftest` RC0 (`MOTOR_T3_OK keys=92`, `MOTOR_REGISTRO_RETICULA_PASS`, resto `MOTOR_*_PASS`, 54 fotogramas); `--tests` RC0 `TODO OK`; app compilada e instalada `dist/AvatarTrainingSuite.exe` SHA `7691E14163ED847991C3A674953DFBDD834B3E459BE30FA770920DEDF991A53D` (1.035.764 B; anterior `c8dcf884…` en `dist/AvatarTrainingSuite.exe.viejo51-20261231`); selftest de la app instalada RC0. **No se ejecutó clic CUA real en la ventana nativa**; la prueba del botón de foto es el harness headless con clic sintético descrito en C4.
- **C7 true.** Resumen `docs/references/motor_proporciones/t3_rgb_v2/reticula_modelo_R1/RESUMEN_RETICULA_CONECTADA.json` (SHA `4bf79552…`); `ESTADO_ACTUAL.md` actualizado; `check_scope.py` PASA y reporte sellado. Integridad: candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…`, manifiesto `3e946077…`, T3 canónica `d2d1d05d…`, base `v02` `d6521a10…` y base calibrada `b10558a6…` sin cambios.

**Resultado 7/7 (100 %) con la salvedad de C6:** la conexión está hecha y ejecutada en el motor/selftest y en el camino de foto por harness; falta el clic CUA real en la app para llamarlo prueba nativa de producto.

## Resultado y decisión

- **Aplicado:** registro binario de la retícula actual; módulo C `motor_registro_reticula`; integración en `screens_photo.c` (secciones anotadas a los pares antes de la inferencia y escritura de medidas de retícula); integración en `main_win32.c` (autotest); compilación e instalación de la app `7691E141…`.
- **Conectado de verdad:** el motor verifica los 13.380 nodos contra el `.bin` actual; la foto del harness aplicó **1.186** secciones anotadas a los pares de la retícula antes de la inferencia; la app escribe R1–R6 geométrico de retícula. El registro ya no es un archivo externo de solo visualización.
- **No aplicado:** la malla, el candidato, el estado, el `.bin`, el manifiesto y la T3 canónica no se tocaron; no se guardó ningún candidato de esta prueba; `validated=false`; R1–R6 no validados; R7 0/368233; `measurement_fit=false`; T3 NO APROBADO.
- **Porcentaje:** 7/7 con la salvedad de C6; fallos críticos de ejecución: 0. **Decisión:** la retícula anotada queda conectada al cálculo del motor y de la app; la prueba nativa con clic real CUA queda pendiente y se declara.
- **Necesita aprobación del usuario:** para validar targets R1–R6/R7 o para llamar producto a la app. No se abre T2/T3 nuevo.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa BASE_ANATOMICA: conexión de la retícula anotada al modelo y al cálculo de la app; no valida R1–R6/R7.
- Activo reutilizable: registro binario + módulo C + medidas de retícula escritas por la app.
- No se abandona ninguna parte del flujo; no se tocan referencias ni T3 canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
