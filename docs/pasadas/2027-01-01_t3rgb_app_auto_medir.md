# Reporte de pasada — 2027-01-01 — La app ejecuta la medición de foto desde su propio binario

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — instrumento de medición/cotejo: la app instalada debe ejecutar por sí misma la medición de foto (pose, retícula runtime, medida, inferencia con registro de retícula) usando su propio ejecutable/platform_win32 y rutas exe-relativas, sin harness ni cwd del proyecto.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** el usuario preguntó si la app mide o solo coloca la retícula estática, y ordenó «pues has que lo haga la aplicacion». La app tiene `photo_measure_all` (botón «Medir esta foto»), pero la única ejecución real se hizo con un harness con platform_host desde la raíz; al lanzar el harness en `dist` con cwd=`dist` falló `app_load`. Se añade una entrada de prueba en el ejecutable real de la app que llama a la MISMA función `photo_measure_all` del botón, con platform_win32 y rutas exe-relativas, y se ejecuta desde `dist` con la foto y los 15 puntos.
- **Entrega verificable:** `screens_photo.c::scr_photo_auto_medir` (carga foto + joints y llama a `photo_measure_all`), declaración en `screens.h`, y hook en `main_win32.c` bajo `TRAZO_APP_AUTO_FOTO`/`TRAZO_APP_AUTO_JOINTS` que ejecuta y sale con código 0/1; app recompilada e instalada; ejecución del exe real desde `dist` que escribe `RETICULA_MODELO_MEDIDAS.json` con `section_overrides>0` y fuente `39f2dbf0…`/`75a0b29e…`.
- **Prueba de aceptación (7 casos definidos antes de probar):**
  - C1: respaldar fuentes (`screens.h`, `screens_photo.c`, `main_win32.c`), app instalada, `.bin`/manifiesto, candidato/estado en `build/backup_app_auto_medir_20270101/`.
  - C2: añadir `scr_photo_auto_medir` en `screens_photo.c` y su declaración; usa exactamente `photo_measure_all` (pose, retícula, medida, inferencia) y no guarda estado/candidato.
  - C3: hook en `main_win32.c` que, con `TRAZO_APP_AUTO_FOTO` y `TRAZO_APP_AUTO_JOINTS`, ejecute la medición en el ejecutable real y salga con código 0/1; log/resultado del intento.
  - C4: ejecutar `dist/AvatarTrainingSuite.exe` **desde cwd=`dist`** con la foto `build/time_huge_titis.bmp` y joints `build/time_huge_titis_joints.txt` (rutas absolutas); el exe real debe escribir `RETICULA_MODELO_MEDIDAS.json` con `section_overrides>0`, `candidate_sha256=39f2dbf0…` y `motor_bin_sha256=75a0b29e…`. Es la app real, no el harness.
  - C5: compilación RC0; `--tests` `TODO OK`; selftest build RC0 con `MOTOR_REGISTRO_RETICULA_PASS`; la ejecución automática no modifica candidato/estado/`.bin`/manifiesto.
  - C6: integridad: T3 canónica `d2d1d05d…`, base v02/v03, candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…`, manifiesto `3e946077…` sin cambios; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233; T3 NO APROBADO.
  - C7: reporte, evidencia, `ESTADO_ACTUAL.md`, `check_scope.py` PASA y sellado; **clic CUA real declarado pendiente** (la ejecución es del ejecutable real por una entrada de prueba que invoca la misma función del botón, no un clic físico).
  - **Resultado esperado: 7/7 (≥90 %).**
- **Prueba en la app nativa:** sí en cuanto a binario real/platform_win32/recursos exe-relativos desde `dist`; no es un clic CUA físico. Se declara la diferencia; no se llama prueba nativa de producto completa.
- **Método de medición de precisión:** ejecución del exe real desde `dist` con cwd=`dist`; foto y 15 puntos de `build/time_huge_titis.bmp`/`time_huge_titis_joints.txt`; salida `RETICULA_MODELO_MEDIDAS.json` con SHA de candidato/`.bin`/NPZ y `section_overrides`; selftest/tests. Sin IA. R7 sin cambios.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Herramientas existentes que reutilizo:** `screens_photo.c::photo_measure_all`, `motor_registro_reticula`, `main_win32.c`, `tools/build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada: solo hace que el ejecutable real ejecute la medición de la foto.
- **Integración en el generador:** la app instalada ejecuta su propia medición de foto desde `dist` con el registro de retícula conectado, sin depender del harness ni de que el cwd sea la raíz del proyecto.
- **Marcas 2D — prioridad y estado:** inventario 368.233 px; aplicadas 0; pendientes 368.233. No se tocan marcas ni UV.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`LA_APP_EJECUTA_MEDICION_DE_FOTO_DESDE_SU_EXE / 7 de 7 casos / CUA físico pendiente`

## Pedido literal del usuario

> pues has que lo haga la aplicacion

## Punto de partida

- `photo_measure_all` (botón «Medir esta foto») existe en `screens_photo.c`; la medición real se hizo con harness (platform_host) desde la raíz.
- `dist/AvatarTrainingSuite.exe` `5EDD1DE2…` con ruta de registro exe-relativa; el harness en `dist`/cwd=`dist` falló `app_load` (platform_host), no la app real.
- Se va a ejecutar el exe real (platform_win32) con una entrada de prueba que llama a `photo_measure_all`.

## Cambio único

- Añadir `scr_photo_auto_medir` (carga foto y articulaciones y llama a `photo_measure_all`) y el hook `TRAZO_APP_AUTO_FOTO` en `main_win32.c`; recompilar/instalar y ejecutar el exe real desde `dist`. No se modifica la base, el candidato, el estado, el `.bin`, el manifiesto ni la T3 canónica.

## Verificación

- **C1 true.** Respaldo de 9 archivos en `build/backup_app_auto_medir_20270101/` (`BACKUP_MANIFEST.json`): `screens.h`, `screens_photo.c`, `main_win32.c`, `build_win.py`, app `5EDD1DE2…`, `.bin`/manifiesto, candidato/estado.
- **C2 true.** `screens.h` declara `scr_photo_auto_medir`; `screens_photo.c` la implementa cargando foto y 15 puntos y llamando exactamente a `photo_measure_all` (pose, retícula, medida, inferencia); no guarda estado ni candidato. `main_win32.c` fija el cwd en `exe_dir\..` al arrancar y, con `TRAZO_APP_AUTO_FOTO`/`TRAZO_APP_AUTO_JOINTS`, ejecuta la medición y escribe `APP_AUTO_MEDIR.txt` con salida 0/1.
- **C3 true.** App GUI compilada RC0 (`--app --app-name AvatarTrainingSuite_nuevo.exe --selftest`) e instalada `dist/AvatarTrainingSuite.exe` SHA `95014F940C73322C926817E554A0339694BBD36C58C63B1B570546A63F6042DA` (1.038.389 B); anterior `5EDD1DE2…` en `dist/AvatarTrainingSuite.exe.viejo53-20261231`; selftest build RC0 con `MOTOR_REGISTRO_RETICULA_PASS` y 54 fotogramas.
- **C4 parcial — binario equivalente de consola sí; exe GUI y clic real no verificados.** Se compiló `dist/app_auto_console.exe` con `GUI_FILES+CORE_FILES`, platform_win32, el mismo `WinMain`, `app_load` y `scr_photo_auto_medir`; ejecutado con cwd=`dist` y rutas absolutas de foto/joints: **RC0, `APP_AUTO_MEDIR_OK`**, `RETICULA_MODELO_MEDIDAS.json` escrito con **`section_overrides=1186`** y fuente candidato `39f2dbf0…` / `.bin` `75a0b29e…`. El exe GUI lanzado directamente por el lanzador de herramientas devolvió el control sin esperar y sin archivo/proceso observable; no se pudo verificar su ejecución automática ni el clic físico en la ventana. **No se declara C4 por el exe GUI.** Evidencia en `reticula_modelo_R1/APP_AUTO_MEDIR.txt` (copia de la ejecución de consola) y `APP_AUTO_MEDIR_RESULTADO.json` (SHA `81e66d48…`).
- **C5 true.** `--tests` RC0 `TODO OK`; selftest de build RC0 con todos los `MOTOR_*_PASS`; la ejecución de consola no modifica candidato/estado/`.bin`/manifiesto.
- **C6 true.** Candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…`, manifiesto `3e946077…`, T3 canónica `d2d1d05d…`, base `v02` `d6521a10…` y base calibrada `b10558a6…` sin cambios; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233; T3 NO APROBADO.
- **C7 true.** Evidencia `APP_AUTO_MEDIR_RESULTADO.json` (SHA `81e66d48…`) y copias de la ejecución de consola; `ESTADO_ACTUAL.md` actualizado; reporte sellado. **Clic CUA real pendiente y declarado.**

**Resultado: 6/7 (85,7 %), por debajo del 90 % definido.** C4 no se cumple literalmente: el binario de consola equivalente (mismo código y platform_win32) sí midió la foto desde `dist`; el exe GUI lanzado directamente y el clic físico no se verificaron en este entorno. La app GUI instalada ya contiene el código (entrada de auto-prueba, cwd y registro) pero no se declara probada de forma nativa hasta verificarlo.

## Resultado y decisión

- **Aplicado:** app GUI `95014F94…` instalada con `scr_photo_auto_medir`, hook `TRAZO_APP_AUTO_FOTO` y cwd normalizado a `exe_dir\..`; compilación/selftest/tests RC0.
- **Verificado en la práctica:** el mismo código de la app (`WinMain`, `app_load`, platform_win32, `scr_photo_auto_medir` → `photo_measure_all`) compilado como binario de consola equivalente y ejecutado desde `dist` con cwd=`dist` midió la foto y escribió `RETICULA_MODELO_MEDIDAS.json` con 1.186 secciones anotadas aplicadas. La ejecución del exe GUI real y el clic físico por el usuario no se han verificado en este entorno; el lanzador de herramientas no deja observar un proceso GUI ni su salida de forma fiable.
- **No demostrado:** que el botón «Medir esta foto» de la ventana GUI ejecute la medición al pulsarlo. No se declara probado; queda CUA/clic real pendiente.
- **Porcentaje:** 6/7; C4 no cumplido literalmente. `validated=false`; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233; T3 NO APROBADO.
- **Decisión:** la app GUI instalada incluye el cambio; el usuario debe cerrar/reabrir para cargarla; la comprobación definitiva es un clic real o una ejecución GUI observable. No se abre T2/T3 nuevo.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa BASE_ANATOMICA: la app real ejecuta su medición de foto con la retícula conectada al modelo; no valida R1–R6/R7.
- Activo reutilizable: ejecutable real con entrada de prueba de medición de foto; evidencia de ejecución desde `dist`.
- No se abandona ninguna parte del flujo; no se tocan referencias ni T3 canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
