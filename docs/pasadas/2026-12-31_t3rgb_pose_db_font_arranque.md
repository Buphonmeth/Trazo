# Reporte — 2026-12-31 — pose_db_load, límites de font.c y recompilación del harness de arranque

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — arranque y carga de recursos; corrección de `pose_db_load` y límites de `font.c`.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** el usuario encontró que `pose_db_load` deja `fields[]` sin inicializar con líneas incompletas, que `font.c` puede desbordar `first + count`, y que el harness que abortó seguía enlazando el `photo.c` viejo. Pidió revisar `gfx`/`plat_asset` y recompilar.
- **Entrega verificable:** `pose_db_load` exige 6 campos y no lee punteros sin inicializar; `font_load` valida rangos sin desbordar enteros; `font_glyph` acota el índice; harness `host_click_photo_silueta.exe` recompilado con el `photo.c` actual; prueba de estrés con resultado real.
- **Prueba de aceptación:** (1) prueba con una línea `pose=` truncada no crashea ni lee basura; (2) `--selftest`, `--tests` y app RC0; (3) la cadena T3 conserva 0,910380 / 97.825 / 5.020; (4) harness recompilado con las fuentes actuales; (5) estrés de 20 cadenas con registro de resultado; si falla, se guarda el log/traza disponible; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest/app y harness headless; sin CUA.
- **Método de medición:** prueba C de `pose_db_load` con línea truncada; prueba C de `font_load` con rango `first/count` que desborda; `--selftest`/`--tests`; cadena T3 de 4 clics con el diagnóstico; 20 ejecuciones del harness recompilado; hashes.
- **Diseño de la prueba:** un caso de línea `pose=` incompleta, un `font.bin` inválido con `first/count` desbordado, una cadena T3 y 20 cadenas headless de 4 clics. Denominador: 7/7 comprobaciones; el estrés se mide por número de procesos sin aborto.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `pose_db.c`, `font.c`, `gfx_soft.c`, `platform_host.c`, `build_win.py`, harness `host_click_photo.c`, suites `--selftest`/`--tests`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> En pose_db.c hay una lectura de puntero no inicializado ante líneas malformadas... En font.c hay dos puntos críticos en font_load() y font_draw()... El binario host_click_photo_silueta.exe sin recompilar aún enlazaba el photo.c viejo.

## Cambio único

- **Qué se cambia:** `pose_db_load` inicializa `fields[6] = {0}` y cuenta campos; si no hay 6, ignora la línea. `font_load` valida `nglyphs` y `first/count` sin suma de 32 bits; `font_glyph` calcula un final acotado y valida el índice contra `nglyphs`. Se añadieron marcas opcionales `APP_LOAD_*` en `app_load` (solo con `TRAZO_BOOT_TRACE`) y marcas `BOOT_*` en el harness.
- **Qué no se toca:** `gfx_set_font_texture` (en `gfx_soft.c` es solo `g_tex = alpha`; no hay OpenGL, RGBA ni `GL_UNPACK_ALIGNMENT`), `build_mask`, el T3, la máscara, el umbral 0,91 ni el flujo de inferencia.
- **Copia de seguridad:** `build/backup_pose_db_font_20261231/` antes de editar.

## Verificación

### Bugs corregidos

- `pose_db_load` (actual línea 34): antes `fields[6]` no se inicializaba; con menos de 5 `|` se leían `fields[1..5]` como punteros basura. Ahora `fields[6] = {0}`, `nfields++` por campo y `if (nfields < 6) continue;`. El `poses_db.txt` actual tiene 38 líneas y todas con 6 campos; el bug no se disparaba con esos datos.
- `font_load`: se rechaza `nglyphs == 0 || nglyphs > 1000000`, `first > nglyphs` o `count > nglyphs - first` (sin suma de 32 bits) y `px_size == 0`.
- `font_glyph`: se calcula `end = first + count` tras validar y se comprueba `lo < end`; no se usa la suma sin acotar.
- **Regresión detectada y corregida:** la primera versión de `font_glyph` usaba `if (lo < hi ...)` al final; tras la búsqueda binaria `lo == hi` cuando el glifo se encuentra, por lo que `font_glyph` devolvía NULL para todos los glifos. La captura mostró la UI sin texto y el T3 quedó en el estado inicial. Se corrigió a `lo < end`; la cadena T3 vuelve a 0,910380 y la UI vuelve a dibujar texto.
- Prueba `POSE_DB_TEST`: línea `pose=malformada|solo_dos_campos` + línea válida → `ok=1 count=1 first=ok` (RC0).
- Prueba `FONT_BAD_RANGE_TEST`: `font.bin` sintético con `first=0xFFFFFFF0,count=0x20` → `loaded=0` (RC0); el font válido carga sin cambios.

### Compilación, app y cadena T3

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54`.
- `--tests`: RC0, `TODO OK`.
- Cadena T3 de 4 clics: B=97.825, T3=98.648, inter=93.628, B_out=4.197, T3 extra=5.020, IoU=0,910380, cobertura=0,755271, `pose_rms`=13,062456, `shadow_rescued`=16.926; 0 flips/0 bad/0 invalid. La UI vuelve a mostrar texto.
- App: build RC0 con selftest; instalada en `dist/AvatarTrainingSuite.exe` SHA-256 `856cf0af…` (1.021.263 bytes). La anterior `d1f7e3ea…` queda en `.viejo47-20261231`; esa anterior tenía la regresión de glifos.
- No hay `gfx.c` ni OpenGL en este árbol; `gfx_set_font_texture` es una asignación de puntero en `gfx_soft.c:64`. No puede leer `aw*ah*4` ni corromper el heap.

### Arranque: nuevo acotamiento

- **Antes:** el `0xC0000374` quedaba "antes de PHOTO", sin etapa.
- **Recompilado** `host_click_photo_silueta.exe` con `photo.c` y pose/font actuales, 20 cadenas de 4 clics: **1 fallo en el run 7**. El log del fallo:
  ```
  BOOT_0_START
  BOOT_1_APP_NEW
  ```
  El harness no llega a `BOOT_2_APP_LOAD`; por tanto el aborto ocurre **dentro de `app_load()`**, no en `photo_load`, en la foto ni en el T3.
- Con marcas `APP_LOAD_*` (activadas por `TRAZO_BOOT_TRACE`), el harness con trazas pasó **30/30** y después **20/20** cadenas sin fallo. La instrumentación cambia el layout y el fallo no se reprodujo; no se puede señalar todavía si es `font_load`, `char_load`, un slot, `library_init`, `avatar2d_init`, `photo_training_load`, `aesthetic_load` o `pose_db_load`.
- Los fixes de `pose_db_load`/`font.c` no eliminan el fallo: el `poses_db.txt` actual es válido y el `font.bin` actual es válido. El `0xC0000374` sigue abierto y es intermitente/sensible al layout. Las trazas `APP_LOAD_*` quedan en el código (sin efecto si no se define `TRAZO_BOOT_TRACE`) para capturar la próxima vez.
- No se pudo usar `gflags` ni `clang` (no están en el toolchain); ASan no enlaza.

## Evidencia

- Resultado estructurado: `docs/references/motor_proporciones/t3_rgb_v2/pose_db_font_arranque_R1/RESULTADO_POSE_FONT_ARRANQUE.json`
- Prueba pose_db: `.../test_pose_db.c`, `.../test_pose_db.log`
- Prueba font inválido: `.../test_font_bad.c`, `.../test_font_bad.log`
- Fallo run 7: `.../host_boot_7.log`
- Cadena T3 final: `.../host_fontfix.log`
- Traza final: `.../host_finaltrace_1.log`
- Selftest/tests/build: `.../selftest_apptrace_20261231.log`, `.../tests_final_pose_font_20261231.log`, `.../build_app_final_pose_font_20261231.log`

## Resultado y decisión

- **Corregidos** `pose_db_load` y los límites de `font_load`/`font_glyph`; pruebas directas PASS. La app instalada es `856cf0af…`; la cadena T3 sigue en 0,910380 y la UI vuelve a dibujar texto.
- **El `0xC0000374` no está corregido.** La evidencia nueva lo acota a **`app_load()`**; las trazas por llamada no reprodujeron el fallo (50 cadenas trazadas sin aborto), por lo que la función exacta sigue sin identificar.
- **T3 sigue NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato canónico, estado y `.bin` intactos.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras PHOTO_LOAD_META Y BUFFERS DE PHOTO.C.

## Registro de alcance

- Capa PRODUCTO: carga de poses y fuentes, más instrumentación opcional de arranque; no cambia la base canónica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
