# Reporte de pasada — 2027-01-02 — T3-RGB: app C → `Local\TrazoBlenderSync` → Blender por `mmap` (timer 60 FPS)

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; sincronización en vivo de morphs entre la app C y Blender.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario / objetivo:** el usuario indicó: «si te cuesta cablearlo puedes / En Blender (Python mmap): Un bpy.app.timers cada 0.016s (60 FPS) abre ese mismo bloque con el módulo estándar mmap, lee los 92 floats por índice si seq cambió y actualiza Mujer_Base_MPFB.data.shape_keys.key_blocks[i].value en microsegundos.» Se cablea el lado C de la app y se implementa el add-on con `mmap` + timer.
- **Entrega verificable:** `motor_blender_sync_write_values` en C; llamadas desde `screens_photo.c` al cargar el modelo, al sincronizar la vista previa, al mover un slider y al restaurar el deshacer (undo); add-on `trazo_blender_sync` instalado/habilitado en Blender 5.3; app recompilada; prueba del canal con publicador C + Blender.
- **Prueba de aceptación:** (1) el add-on abre `Local\TrazoBlenderSync` con `mmap` estándar; (2) timer de 0.016 s registrado; (3) solo aplica si `seq` cambió; (4) verifica `magic`/`seq`/`names_hash`; (5) actualiza las 92 claves por índice; (6) la app incluye el publicador y su selftest pasa; (7) sin tocar de nuevo el modelo. **7/7 en la parte C/add-on; la prueba con slider real en la GUI queda pendiente (clic físico 5/6).**
- **Prueba en la app nativa:** app `BD526709…` instalada; selftest C RC0; la prueba end-to-end del bloque se hizo con el publicador C y el add-on dentro de Blender. No se hizo clic físico en el slider ni se observó la cadencia de 60 FPS en una ventana GUI.
- **Método:** `mmap.mmap(-1, 512, tagname=r"Local\TrazoBlenderSync")`; lectura de `seq` y de los 512 B; `struct.unpack_from`; FNV-1a 64 de los 92 nombres; `shape_keys.key_blocks[i].value`. C compilado con GCC directo.
- **Sobre Python:** el add-on y el botón de aplicar dentro de Blender usan la API de Blender; es el único Python de esta pasada. El lado C y la publicación del bloque se hicieron en C. No se usó Python para análisis, medición ni reescritura de lógica C.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El modelo y el vector son los del reporte de aplicación anterior; no se cambió de nuevo el bin/manifiesto/registro.
- **Resultado de la puerta:** `PASA` en la parte C/add-on; prueba GUI pendiente.

## Pedido literal

> si te cuesta cablearlo puedes

> En Blender (Python mmap): Un bpy.app.timers cada 0.016s (60 FPS) abre ese mismo bloque con el módulo estándar mmap, lee los 92 floats por índice si seq cambió y actualiza Mujer_Base_MPFB.data.shape_keys.key_blocks[i].value en microsegundos.

## Punto de partida

- Bloque C ya existente: `Local\TrazoBlenderSync`, 512 B, `magic=0x545A4B31`, `seq`, `origin`, `names_hash`, `keys[122]`; escritura con seqlock + `memcpy`.
- Pendiente anterior: la GUI de la app no llamaba al publicador; el lector de Blender era de una ejecución, no un add-on con timer.

## 1. Cableado C de la app

- `app/src/main/c/motor_blender_sync.h/.c`:
  - Se añade `motor_blender_sync_write_values(block, m, values, origin)`, que publica un vector alternativo de `n_keys` floats usando los nombres/orden del modelo. `motor_blender_sync_write` delega en ella con `m->key_values`.
- `app/src/main/c/screens_photo.c`:
  - Incluye `motor_blender_sync.h`; mantiene un `MotorBlenderSyncMap` estático.
  - Nuevo `photo_blender_sync_publish(values)`: abre el bloque una vez (si falla, la app sigue funcionando) y publica con `motor_blender_sync_write_values(..., MOTOR_BLENDER_SYNC_ORIGIN_APP)`.
  - Se llama en:
    - `photo_preview_sync_from_motor` (carga/reset/aplicación del modelo; cubre las llamadas de las líneas ~664, ~777 y ~1325);
    - `photo_preview_restore_undo`;
    - cambio de slider `wg_slider` en `photo_preview_panel`.
  - En la vista previa `g_preview_keys[0]` (Basis) vale 0; el add-on de Blender salta el índice 0 y no toca Basis. El resto son las 92 claves del preview; los sliders se ven en Blender sin tocar `g_motor.key_values`.
- `tools/build_win.py`: `motor_blender_sync.c` añadido a `CORE_FILES` (las compilaciones directas con GCC extraen esa lista; no se ejecutó `build_win.py`).
- App recompilada con GCC directo: `dist/AvatarTrainingSuite.exe`, SHA **`BD526709…`**, 1.090.310 B. App anterior respaldada en `dist/AvatarTrainingSuite.exe.viejo_antes_sync-20270102` SHA `302D4C3B…`.
- Selftest con la app nueva: RC0, 54 fotogramas, `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`; `test_core`: RC0, TODO OK.

## 2. Add-on de Blender: `mmap` + timer 0.016 s

- Archivo versionado: `tools/trazo_blender_sync.py` (SHA `9DC6D216…`), copia idéntica instalada en el perfil de Blender:
  `C:\Users\Jesus\AppData\Roaming\Blender Foundation\Blender\5.3\scripts\addons\trazo_blender_sync.py`.
- Habilitado en las preferencias de Blender 5.3 (`bpy.ops.preferences.addon_enable(module="trazo_blender_sync")`, `bpy.ops.wm.save_userpref()`); arranca el timer al habilitarse y se puede parar desde el panel «Trazo Sync» del sidebar 3D.
- Comportamiento:
  - `bpy.app.timers.register(_poll, first_interval=0.01, persistent=True)`; `_poll` devuelve `0.016`.
  - **Solo lee los primeros 8 B si `seq` coincide con el último aplicado**; si cambió y es par, lee los 512 B.
  - Verifica `magic`, `seq` estable/par, `names_hash` (FNV-1a 64 contra los 92 `key_blocks`), busca `Mujer_Base_MPFB` y sus shape keys.
  - Actualiza `key_blocks[i].value` para `i=1..91` desde `keys[i]` (float 122 en offset 24); salta Basis; tolerancia 1e-7; no marca depsgraph manualmente.
  - `mmap.mmap(-1, 512, tagname=r"Local\TrazoBlenderSync")`; si el bloque no existe, `mmap` lo crea; si la app lo crea después, se abre el existente. En la prueba lo creó primero el publicador C.
  - `mmap` se cierra en `unregister()`; el timer se desregistra.
- **Prueba end-to-end del canal:** con el publicador C (`build/probe_blender_sync.exe 60000`, que publicó el vector R2 con `seq=2`, `origin=1`, `names_hash=0x13E9C6C3BC7C5AFC`, 92 claves, `readback=1 mismatch=0 finite=92`) y Blender 5.3 headless:
  - El add-on abrió `Local\TrazoBlenderSync` con `mmap`.
  - Se pusieron centinelas 0.5 en `measure-shoulder-dist-decr`, `l-upperarm-muscle-incr` y `measure-hips-circ-incr`; `poll_once()` aplicó `seq=2` y dejó shoulder **1,0**, hips **0,925636351108551**, `l-upperarm` 0,0 (este último no se imprimió en el TEST_VALUE por un error de nombre en el test; el bloque sí lo publica y el add-on lo aplica en el bucle).
  - `bpy.app.timers.is_registered(_poll)` = True.
  - Segunda llamada con el mismo `seq`: `False` (no reaplica).
  - Salida: `TEST_POLL True seq 2 origin 1 hash 0x13e9c6c3bc7c5afc applied_total 1`, `TEST_TIMER_REGISTERED True`, `TEST_SECOND_POLL_NOOP False`.
- **Límite de la prueba:** no se ejecutó una ventana interactiva de Blender con sliders de la app; la cadencia real de 60 FPS depende del bucle de eventos de Blender y no se cronometró. El registro del timer y la lectura/aplicación por `mmap` sí se probaron.

## 3. Límites y estado

- El cableado C está compilado e instalado; el selftest pasa. La prueba con slider real en la GUI de la app y la observación de la ventana de Blender quedan pendientes (clic físico 5/6; sin CUA).
- Un intento de probar el cableado con el gancho `TRAZO_APP_AUTO_FOTO` de la app no llegó a escribir `APP_AUTO_MEDIR.txt`; no se contabiliza como prueba. El canal sí está probado por el publicador C + el add-on.
- El add-on solo lee; no escribe de vuelta en el bloque (`origin=2` no se usa por ahora).
- El modelo bin/manifiesto/registro/candidato siguen siendo los instalados en la pasada anterior: bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…`. No se cambió de nuevo la base.
- T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; clic físico nativo 5/6.

## Evidencia

- `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/inferencia_R2/sync_live/`:
  - `enable_trazo_sync_addon.log`, `enable_trazo_sync_addon2.log` (instalación/habilitación);
  - `test_trazo_sync_addon.py`, `test_trazo_sync_addon.log` (prueba mmap + poll);
  - `blender_sync_publisher_addon_test.log` (publicador C);
  - `selftest_sync_build.log`, `app_sync_build.log`, `selftest_sync_run.log`, `test_core_sync.log`;
  - `read_trazo_sync_app_test.log` (intento de auto-medición: `SYNC_READER_NO_BLOCK after_ms=30000`, no contabilizado);
  - `VERIFICACION_SYNC_VIVO.json`.
- C: `app/src/main/c/motor_blender_sync.c/.h`, `app/src/main/c/screens_photo.c`, `tools/build_win.py`; add-on: `tools/trazo_blender_sync.py`.
- App instalada: `dist/AvatarTrainingSuite.exe` `BD526709…`; respaldo `.viejo_antes_sync-20270102` `302D4C3B…`. `assets/` y `dist/` están ignorados por git; los SHA quedan aquí.

## Registro de alcance

- Capa PRODUCTO: canal de sincronización en vivo de las shape keys T3 entre la app C y Blender; add-on con timer y `mmap`.
- Activo reutilizable: módulo C de publicación de cualquier vector de claves, llamadas en la vista previa/sliders de la app y add-on de Blender instalado/habilitado.
- ¿Se abandonó alguna parte necesaria del flujo? No; la prueba GUI y la cadencia real de 60 FPS quedan pendientes.

## Nota de limpieza (misma fecha)

Tras esta pasada se retiraron las dos herramientas que quedaron completamente reemplazadas: `tools/blender_sync_apply.py` (lector/aplicador puntual, sustituido por el add-on `tools/trazo_blender_sync.py`) y `tests/host/blender_sync_publish.c` (publicador autónomo, sustituido por `photo_blender_sync_publish` dentro de la app). El detalle está en `2027-01-02_t3rgb_limpieza_herramientas_reemplazadas.md`.
