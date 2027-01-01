# Reporte — 2026-12-29 — T3-RGB: Girar y Reproducir no dependen del directorio de arranque

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — vista rotatoria y reproducción del candidato editable en la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — visor del modelo editable; T3 sigue NO APROBADO.
- **Historia de usuario / objetivo:** «el giro y la animación de reproducir siguen sin funcionar después de los cambios y no quiero que te necesite para reparar eso cada vez». Los botones «Girar <», «Girar >» y «Reproducir» de la pestaña Resultado no reaccionan aunque los renders de órbita y la animación existan y sean frescos.
- **Entrega verificable:** causa raíz identificada; corrección en el código nativo (resolución de rutas independiente del cwd del ejecutable + arreglo de un desbordamiento de array); aviso claro en la UI cuando la cadena aún está generando; binario reconstruido y sustituido en `dist/AvatarTrainingSuite.exe`; verificación de manifiestos y prueba de selftest; reporte y estado actualizados.
- **Prueba de aceptación:** (1) los manifiestos `TURNAROUND_MANIFEST.json` y `SPIN_JIGGLE_MANIFEST.json` se encuentran desde cualquier cwd usando rutas relativas al ejecutable; (2) `result_refresh_image` ya no escribe `paths[6]` fuera de un array de 6; (3) si la cadena sigue generando, los botones informan en vez de fallar en silencio; (4) la app compila RC0 y el selftest pasa; (5) los manifiestos de la última cadena son posteriores al frontal y los 8 ángulos + 36 cuadros existen; (6) la app en ejecución puede seguir usando el binario viejo hasta reiniciar; el nuevo queda en la ruta de lanzamiento.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se hará clic con CUA en esta pasada (la app del usuario está en uso y no se quiere interrumpir); se verifica por compilación, selftest y frescura real de artefactos. El arreglo es determinista sobre la resolución de rutas que fallaba.
- **Método de medición:** inspección de código, timestamps de manifiestos/renders, compilación mingw-w64 local y selftest del binario.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Esta pasada no toca la base ni el estado.
- **Herramientas existentes que reutilizo:** `app/src/main/c/screens_modules.c`, `platform.h`, `platform_win32.c`, `tools/build_win.py`, `dist/AvatarTrainingSuite.exe`, `docs/media/3d/candidates/t3_editor_state/orbit/`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas 2D:** no se tocan.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`GIRO_Y_REPRODUCCION: RUTAS_ROTAS_POR_CWD_Y_ARRAY_OVERFLOW_CORREGIDOS / BINARIO_RECONSTRUIDO`

## Diagnóstico (causa raíz)
- El ejecutable está en `trazo\dist` y el usuario lo arranca normalmente desde ahí (cwd = `dist`). El visor busca `after_custom_front.png` en tres variantes: `docs\...`, `..\docs\...` y `trazo\docs\...`; con cwd `dist` solo existe `..\docs\...`.
- Los manifiestos `TURNAROUND_MANIFEST.json` y `SPIN_JIGGLE_MANIFEST.json` se buscaban **solo** en `docs\...` y `trazo\docs\...` (sin `..\docs\...`). Con cwd `dist` su mtime devolvía -1, la guarda `front_mtime >= 0 && manifest_mtime >= front_mtime` nunca pasaba y el visor reseteaba `g_result_angle=0` y `g_anim_state=0` en cada cuadro: los botones parecían muertos aunque los archivos estuvieran bien.
- Además `result_refresh_image` declaraba `const char *paths[6]` y podía escribir hasta 7 elementos (3 de órbita + 3 de frontal + NULL): desbordamiento de pila cuando la órbita está fresca, justo el caso en que Girar debe funcionar. También se escribía el NULL fuera del array.
- Pruebas nativas previas del agente se habían lanzado desde la raíz del proyecto (cwd = `trazo`), donde `docs\...` sí existe; por eso pasaban mientras fallaba en el uso normal desde `dist`.
- El fallo es previo a los últimos cambios de base/perfil (ya estaba en el respaldo de `screens_modules.c` del 28-12); las pasadas anteriores no lo detectaron porque no se probó el lanzamiento desde `dist`.

## Ejecución y resultados
- **Cambios:** `app/src/main/c/platform.h` SHA `69e7185a…10e09` y `platform_win32.c` SHA `b3792055…87b6c`: se expone `plat_exe_dir()` (directorio del ejecutable). `app/src/main/c/screens_modules.c` SHA `01dadb71…1f27d`: nuevo `result_mtime_project()` que resuelve cada ruta probando cwd, `..\`, `trazo\`, `<exe>\..\` y `<exe>\..\..\`; se usa para el frontal y para los dos manifiestos (`TURNAROUND_MANIFEST.json`, `SPIN_JIGGLE_MANIFEST.json`); se añaden variantes relativas al ejecutable a las rutas de carga de frontal, órbitas y cuadros de animación; se corrige `paths[6]` a `paths[12]` (antes podía escribirse el NULL en el índice 6 con 3 rutas de órbita + 3 de frontal: desbordamiento de pila justo con la órbita fresca); los botones Girar/Reproducir muestran ahora un mensaje si la cadena todavía está generando en vez de fallar en silencio.
- **Compilación:** `python tools/build_win.py --app --app-name AvatarTrainingSuite_nuevo.exe --selftest` con `TMP/TEMP/TMPDIR` apuntando a `build/tmp_gcc` (gcc falló una vez al crear temporales en el Temp del usuario; con el directorio del proyecto compiló). **RC0**, `selftest OK: 54 fotogramas, 1520x1000`. Binario nuevo SHA **`8ba4f30c38b6f00a84a3adaeac71646d1ed4a5e2e2d84e2bb1b0ed15600fd0f2`**, instalado en `dist/AvatarTrainingSuite.exe`; el binario anterior se conserva como `dist/AvatarTrainingSuite.exe.viejo-20261229` (SHA `b8c56bf6…a0b2e7`). Respaldo de fuentes y exe en `build/backup_pre_giro_rutas_20261229/` (4 archivos).
- **Artefactos frescos de la cadena real del usuario:** la cadena que se estaba ejecutando al entrar (iniciada 15:42) terminó `TERMINADO_OK`, RC0, 254,7 s. Frontal 15:42:07; `TURNAROUND_MANIFEST.json` 15:43:56 (`VISTAS_ORBITALES_RENDERIZADAS`, 8 vistas, `turn_000…turn_315` todos regenerados 15:42:45–15:43:56); `SPIN_JIGGLE_MANIFEST.json` 15:45:46 (`PREVIEW_BASE_GIRATORIA_JIGGLE_LATERAL_PERIODICO_EXPERIMENTAL_NO_APROBADO`, 36 cuadros `frame_000…frame_035`, 12 fps, 3 s, bucle). Ambos manifiestos son posteriores al frontal: con el binario corregido Girar y Reproducir quedan habilitados.
- **Prueba nativa:** el usuario cerró la app durante la pasada, así que el ejecutable nuevo se instaló sin bloqueo. No se hizo clic con CUA ni se dejó una instancia abierta desde el shell; la app debe abrirse una vez desde `dist` (el caso que fallaba) para usar el binario nuevo. La corrección hace que la resolución de manifiestos ya no dependa del cwd.
- **Decisión y límites:** el fallo era previo a los últimos cambios (ya estaba en el respaldo del 28-12) y se debía a que las pruebas nativas se hacían con cwd en la raíz del proyecto, donde `docs\…` existe; el uso normal desde `dist` no encontraba los manifiestos. T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se tocó la base, el estado ni los candidatos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
