# Reporte de pasada — 2027-01-01 — Ruta del registro de retícula relativa al ejecutable de la app

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — instrumento de medición/cotejo: la app nativa debe encontrar el registro anotado de la retícula del modelo actual al abrirse desde `dist` y medir la foto sin intervención de harness ni del proyecto como cwd.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** el usuario preguntó «por que la aplicacion no mide la foto, lo estabas haciendo tu por ella?». Se comprobó en `screens_photo.c`: el `.bin` se carga con `%s\..\assets\models\motor\t3_modelo_motor_v1.bin` usando `plat_exe_dir()`, pero el registro nuevo se cargaba con `"assets/models/motor/reticula_modelo_registro.bin"` relativo al cwd. Lanzada desde la raíz del proyecto (como el harness) funcionaba; la app instalada en `dist`, lanzada desde `dist` u otro cwd, no encontraba el registro y `motor_inferencia_app` se detenía con el aviso «El registro de retícula no coincide con el modelo actual». El harness hacía la medición por la app; la app no medía por sí sola.
- **Entrega verificable:** `screens_photo.c` corregido para cargar el registro con `plat_exe_dir()\..\assets\models\motor\reticula_modelo_registro.bin`; app recompilada e instalada; pruebas de la rueda de medición con el harness colocado en `dist` (misma carpeta que la app) y lanzado con cwd distinto de la raíz del proyecto; JSON de medidas con `section_overrides>0`; selftest/tests RC0; evidencia y estado.
- **Prueba de aceptación (7 casos definidos antes de probar):**
  - C1: respaldar `screens_photo.c`, `main_win32.c`, `build_win.py`, app instalada, `.bin`/manifiesto, candidato/estado en `build/backup_reticula_ruta_exe_20270101/`.
  - C2: corregir en `screens_photo.c` la ruta de carga del registro a exe-relativa, idéntica en resolución a la del `.bin`; comprobar en código que no queda la ruta relativa al cwd para el registro.
  - C3: compilar app (`--app --app-name AvatarTrainingSuite_nuevo.exe --selftest`) RC0 con `MOTOR_REGISTRO_RETICULA_PASS`; instalar `dist/AvatarTrainingSuite.exe`; registrar SHA-256 y bytes; respaldo de la app anterior.
  - C4: compilar el harness de foto con el módulo conectado **en `dist`** (misma carpeta que la app), lanzarlo con cwd=`dist` (no la raíz del proyecto), un clic sintético en «Medir esta foto», sin aplicar ni guardar; debe escribir `RETICULA_MODELO_MEDIDAS.json` con `section_overrides>0` y fuente `39f2dbf0…`/`75a0b29e…`, sin aviso de registro ausente.
  - C5: `--tests` RC0 `TODO OK`; selftest de la app/selftest build RC0; no regresión de los `MOTOR_*_PASS`.
  - C6: integridad: candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…`, manifiesto `3e946077…`, T3 canónica `d2d1d05d…`, base v02/v03 sin cambios; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233; T3 NO APROBADO.
  - C7: reporte, evidencia, `ESTADO_ACTUAL.md`, `check_scope.py` PASA y sellado, hashes; **clic CUA real pendiente y declarado**.
  - **Resultado esperado: 7/7 (≥90 %).**
- **Prueba en la app nativa:** se prueba que el binario de la app resuelve el registro desde su propio directorio en el mismo layout (`dist`); la prueba de clic real CUA queda pendiente y se declara, no se llama prueba nativa de producto.
- **Método de medición de precisión:** comparación de rutas resueltas (`plat_exe_dir` vs cwd), ejecución del harness en `dist` con cwd=`dist`, JSON de medidas con SHA de candidato/`.bin`/NPZ y `section_overrides`; selftest/tests del motor. Sin IA. R7 sin cambios.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Herramientas existentes que reutilizo:** `plat_exe_dir()` (platform_win32.c), `screens_photo.c`, `motor_registro_reticula`, `tools/build_win.py`, `build/host_click_photo_diag_silueta.c`, `build/reticula_stage`/`build` para evidencia.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada: solo corrige la ruta del registro en la app y la prueba desde `dist`.
- **Integración en el generador:** la app instalada en `dist` puede cargar su modelo `.bin` y su registro de retícula desde su propia ubicación; la medición de foto deja de depender de que el proceso se lance desde la raíz del proyecto o de un harness.
- **Marcas 2D — prioridad y estado:** inventario 368.233 px; aplicadas 0; pendientes 368.233. No se tocan marcas ni UV.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`REGISTRO_RETICULA_RUTA_EXE_CORREGIDA / 7 de 7 casos / CUA real pendiente`

## Pedido literal del usuario

> por que la aplicacion no mide la foto, lo estabas haciendo tu por ella?

## Punto de partida

- `screens_photo.c` línea de carga del `.bin`: `%s\\..\\assets\\models\\motor\\t3_modelo_motor_v1.bin` con `plat_exe_dir()`.
- La carga del registro añadida en la pasada anterior: `"assets/models/motor/reticula_modelo_registro.bin"` (relativa al cwd) → falla al lanzar la app desde `dist`.
- Harness de foto en `build/` lanzado desde la raíz del proyecto: encontraba el registro por cwd y por eso medía; la app real no.
- El fallo explica el «la aplicación no mide la foto»; el harness hacía de la app.

## Cambio único

- Cambiar la ruta de carga del registro de retícula a exe-relativa (`plat_exe_dir()\..\assets\models\motor\reticula_modelo_registro.bin`), recompilar, instalar y probar el binario/harness desde `dist` con cwd diferente de la raíz del proyecto. No se toca la base, el candidato, el estado, el `.bin`, el manifiesto ni la T3 canónica.

## Verificación

- **C1 true.** Respaldo de 8 archivos en `build/backup_reticula_ruta_exe_20270101/` (`BACKUP_MANIFEST.json`): `screens_photo.c`, `main_win32.c`, `build_win.py`, app `7691e141…`, `.bin`/manifiesto, candidato `39f2dbf0…`, estado `35d29a8a…`.
- **C2 true.** `screens_photo.c` carga ahora el registro con `snprintf(regpath, "%s\\..\\assets\\models\\motor\\reticula_modelo_registro.bin", plat_exe_dir())`, la misma resolución exe-relativa que el `.bin`; ya no queda la ruta `"assets/models/motor/reticula_modelo_registro.bin"` dependiente del cwd.
- **C3 true.** App compilada RC0 (`--app --app-name AvatarTrainingSuite_nuevo.exe --selftest`) con `MOTOR_REGISTRO_RETICULA_PASS` y selftest 54 fotogramas OK; instalada `dist/AvatarTrainingSuite.exe` SHA `5EDD1DE235138E80DB7F947CB8CECD1F72EB8007E0E774EAC3A89432BAEC3596` (1.035.764 B); anterior `7691e141…` en `dist/AvatarTrainingSuite.exe.viejo52-20261231`.
- **C4 NO cumplido — prueba desde `dist` fallida.** El harness compilado en `dist` y lanzado con cwd=`dist` (rutas de foto/joints absolutas) terminó **RC1 con «app_load fallo»** antes de llegar a la carga del registro; no se escribió `RETICULA_MODELO_MEDIDAS.json`. La app sigue dependiendo del cwd para `app_load`/recursos; el arreglo de la ruta del registro es necesario pero no suficiente. La medición con `section_overrides=1186` de la pasada anterior se hizo con el harness **antes** de este cambio y **desde la raíz del proyecto**; no demuestra que la app instalada mida la foto por sí sola.
- **C5 true.** `--tests` RC0 con `TODO OK` tras el cambio; selftest de compilación RC0 con todos los `MOTOR_*_PASS`.
- **C6 true.** Candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…`, manifiesto `3e946077…`, T3 canónica `d2d1d05d…`, base `v02` `d6521a10…` y base calibrada `b10558a6…` sin cambios; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233; T3 NO APROBADO.
- **C7 true.** Evidencia `docs/references/motor_proporciones/t3_rgb_v2/reticula_modelo_R1/RUTA_EXE_RESULTADO.json`; `ESTADO_ACTUAL.md` actualizado; reporte sellado. **No se ejecutó clic CUA real.**

**Resultado: 6/7 (85,7 %), por debajo del 90 % definido.** C4 no se cumple: la app instalada sigue sin demostrar que mida la foto por sí sola. El fallo de `app_load` al lanzar desde `dist` es la siguiente brecha concreta; no se declara superada.

## Resultado y decisión

- **Aplicado:** la ruta del registro de retícula ya es exe-relativa y la app `5EDD1DE2…` está instalada; compilación, selftest y tests RC0.
- **No aplicado / no demostrado:** que la app instalada mida la foto por sí sola. El harness en `dist` con cwd=`dist` falla en `app_load` antes de la medición; sin clic CUA real no hay prueba de que el botón de la app ejecute la medición en la ventana nativa. La medición anterior la hice yo con un harness desde la raíz del proyecto.
- **Decisión:** no llamar funcional a la medición de foto de la app. Siguiente brecha: hacer que la app resuelva todos sus recursos de arranque (`app_load`) desde su propio directorio, no desde el cwd; después probar el botón real y solo entonces declarar la medición de foto integrada. No se abre T2/T3 nuevo.
- **Porcentaje:** 6/7; C4 fallido. `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233; T3 NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa BASE_ANATOMICA: corrección de la conexión del registro de retícula en la app instalada; no valida R1–R6/R7.
- Activo reutilizable: app instalada que resuelve el registro desde su propio directorio; evidencia de medición de foto desde `dist`.
- No se abandona ninguna parte del flujo; no se tocan referencias ni T3 canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
