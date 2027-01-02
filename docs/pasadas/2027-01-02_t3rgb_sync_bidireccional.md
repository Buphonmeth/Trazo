# Reporte de pasada — 2027-01-02 — T3-RGB: sincronización bidireccional C ↔ Blender por `Local\TrazoBlenderSync`

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; sincronización en vivo de morphs entre la app C y el add-on de Blender.
- **Fase del PLAN_PRODUCTO:** `4` — pose, edición y comprobación externa.
- **Historia de usuario / objetivo:** el usuario aporta un wrapper bidireccional con control estricto de autoría (`origin`) y número de secuencia (`seq`) para evitar ecos entre C y Blender, manteniendo el aislamiento de los cambios de Blender sobre `g_preview_keys` y sin tocar `g_motor.key_values` ni la retícula hasta promover.
- **Entrega verificable:** lectura en C de paquetes nuevos de Blender; publicación de la app actualizada para fijar el `seq` aplicado; gancho en `scr_photo`; add-on de Blender con vuelta Blender→C y anti-eco; app recompilada; pruebas C y Blender.
- **Prueba de aceptación (definida antes de probar):**
  1. `pull` en C solo acepta `origin=BLENDER`, `seq` nuevo, seqlock estable, `magic` y `names_hash` válidos.
  2. Un paquete `origin=APP` no se aplica como cambio de Blender; repetir el mismo `seq` no reaplica.
  3. Los valores de Blender se recortan a `[-3,3]`, `Basis` queda en 0 y no se escriben en `g_motor.key_values`.
  4. El add-on aplica paquetes `origin=APP`, guarda el estado aplicado y, si el usuario mueve una shape key local, publica `origin=BLENDER` con `seq` nuevo y seqlock.
  5. No hay eco: C no reenvía lo que recibe de Blender; Blender no reenvía lo que recibe de C.
  6. Pruebas C, pruebas Blender (idle y con publicación local), selftest de 54 fotogramas y `test_core` pasan; app recompilada; modelo/registro intactos.
  **6/6.**
- **Prueba en la app nativa:** selftest de la app con 54 fotogramas y `test_core`; prueba del bloque con procesos C y Blender reales. **No se hizo clic físico en la GUI** ni se cronometraron 60 FPS reales en ventana.
- **Método:** GCC directo para C; Blender 5.3 headless con el add-on instalado, la prueba existente `test_trazo_sync_addon.py` y una prueba puntual de la vuelta Blender→C llamando a la API del add-on dentro de Blender. Todo el Python ejecutado corrió dentro de Blender y es parte del add-on/prueba; no se usó Python externo para análisis, edición ni compilación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 0/368233; ninguna base aprobada. Esta pasada no toca el modelo ni R7.
- **Herramientas existentes que reutilizo:** `motor_blender_sync.c/.h`, `screens_photo.c`, `tools/trazo_blender_sync.py`, `assets/models/motor/t3_modelo_motor_v1.bin` y la prueba existente del add-on.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador:** el canal es la edición en vivo de shape keys entre la app y Blender; no cambia el T3 oficial de vídeo ni T4.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — sincronización C ↔ Blender integrada, compilada y probada a nivel de bloque; clic físico GUI y cadencia real pendientes.

## Pedido literal del usuario

> Aquí tienes la versión bidireccional completa del wrapper de memoria compartida, con control estricto de autoría (origin) y número de secuencia (seq) para evitar ecos entre C y Blender, manteniendo el aislamiento sobre g_preview_keys. [sigue el código C y Python del wrapper]

## Punto de partida

- Ya existía `Local\TrazoBlenderSync`: bloque de 512 B, `magic=0x545A4B31`, `seq` con seqlock (impar = escribiendo), `origin` en 1 byte (1 = app C, 2 = Blender), `names_hash` FNV-1a 64 y `keys[122]`; el add-on de Blender solo leía de C.
- `screens_photo.c` publicaba `g_preview_keys` con `origin=1` al cargar, en cada slider y al deshacer; no leía de vuelta.
- El wrapper aportado usa otro bloque (`Local\TrazoMujerBaseMPFB`, `magic TRZB`, 536 B sin seqlock). Se adaptó su semántica al bloque real ya probado, para no romper la app, el add-on ni los hashes actuales.
- La app instalada al iniciar esta pasada era `E9270BB4…` (tras el cambio anterior de IoU visible). Se respaldó en `build/backup_sync_bidir_20270102/dist__AvatarTrainingSuite.exe`.
- El add-on instalado previo era `9DC6D216…`; el nuevo es `40AA36CA…`.

## Cambio único

- `motor_blender_sync.c/.h`: nueva `motor_blender_sync_pull`, que lee por `motor_blender_sync_read` (seqlock + magic + hash), exige `origin=Blender` y `seq` distinto del último aplicado, aplica `Basis=0`, recorta a `[-3,3]`, no modifica el modelo y actualiza `*last_seen_seq`. `motor_blender_sync_write_values` clampa y fija Basis 0 también en C.
- `screens_photo.c`: `g_blender_sync_last_seq` propio; `photo_blender_sync_publish` fija el `seq` recién publicado para no reaplicar su propio paquete; nuevo `photo_blender_sync_pull`; gancho al inicio de `scr_photo` solo si `g_preview_ready && !u->down`, escribiendo exclusivamente en `g_preview_keys`, con `g_preview_dirty=1` y `motor_pose_update_overlay(a, g_preview_keys)`.
- `tools/trazo_blender_sync.py` v1.2.0: lectura C→Blender como antes; guarda `last_vals`; si no hay paquete nuevo de C y detecta cambio local, publica `origin=2` con `seq` impar→par (seqlock); marca el `seq` publicado para no reenviarse; el panel muestra `aplicadas` y `publicadas`.
- **No se toca:** firmas existentes de `motor_blender_sync_*`, el layout/512 B/`Local\TrazoBlenderSync`, umbrales de medición, `g_motor.key_values`, retícula observada, bin, manifiesto, registro, candidato, R7.
- Copia idéntica del add-on instalada en el perfil de Blender 5.3.

## Verificación

- **Prueba C del módulo (`build/test_sync_bidir.c`, GCC directo, RC0):**
  - paquete APP: `SYNC_TEST_APP_PULL=0` (no se acepta);
  - paquete BLENDER con `Basis=2.5`, `k1=-5.5`, `k2=7.25`: `SYNC_TEST_BL_PULL=1`, `basis=0.0`, `k1=-3.000`, `k2=3.000`;
  - repetir con el mismo `seq`: `SYNC_TEST_REPEAT=0`;
  - paquete APP posterior al de Blender: `SYNC_TEST_APP_AFTER_BL=0`;
  - hash con nombres distintos: `SYNC_TEST_HASH_MISMATCH=0`;
  - `SYNC_TEST_RESULT=PASS`. Log: `build/sync_bidir_test/run.log`.
- **Blender → C (add-on instalado + add-on real en Blender 5.3 headless + observador C):** se cambió `measure-shoulder-dist-decr` a 0,75 en Blender; el observador C leyó `WATCH_BLENDER seq=2 origin=2 n_keys=92 shoulder=0.750000 basis=0.000000`, `WATCH_RESULT=PASS`; Blender registró `[TrazoSync] seq=2 origin=2 cambios locales publicados (total 1)`. Logs: `build/sync_bidir_test/watch.log`, `blender_bidir.log`.
- **C → Blender (publicador C + `test_trazo_sync_addon.py` existente en Blender):** publicador `PUB_READY name=Local\TrazoBlenderSync seq=2 origin=1 n_keys=92 hash=0x13e9c6c3bc7c5afc`; el add-on aplicó `TEST_POLL True seq 2 origin 1 ... applied_total 1`, dejó `measure-shoulder-dist-decr=1.0` y `measure-hips-circ-incr=0.925636351108551`; `TEST_TIMER_REGISTERED True`; segunda lectura con el mismo `seq`: `TEST_SECOND_POLL_NOOP False`. Logs: `build/sync_bidir_test/publisher.log`, `blender_read_test.log`.
- **Selftest de la app (compilado con GCC, `TRAZO_SELFTEST=1`):** RC0, 54 fotogramas, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `selftest OK`. Log: `build/sync_bidir_test/selftest_root.log`.
- **test_core:** RC0, `TODO OK`. Log: `build/sync_bidir_test/test_core.log`.
- **Compilación:** app y selftest compilan sin errores con GCC directo. Logs: `build/sync_bidir_test/build_app.log`, `build_selftest.log`.
- **App nueva instalada:** `dist/AvatarTrainingSuite.exe` SHA-256 `EDE3DEF106D14406DE9B8135854771825A2FB0AAF198662F25616D76FABF3115`, 1.093.165 bytes.
- **Add-on:** `tools/trazo_blender_sync.py` SHA-256 `40AA36CAEFA10B584FC284AEAA2951B0C04BA80A33FA2DFD9257BA8A9A0A19BD`; copia instalada con el mismo SHA.
- **Activos protegidos:** bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…` y blend fuente `D5E2787F…` sin cambio en esta pasada.
- **Límites:** no se hizo clic físico en la GUI de la app; no se cronometraron 60 FPS reales; no se probó la promoción de una vista previa movida desde Blender en la app nativa (queda pendiente). El add-on solo modifica `Mujer_Base_MPFB.data.shape_keys.key_blocks[i].value` en memoria; no guarda el blend.

**Cumplimiento:** 6/6 de los casos definidos. No se ejecutó Python externo; se usó el add-on de Blender y su prueba dentro de Blender, la excepción autorizada.

## Adaptación al código real

- Se conservó `Local\TrazoBlenderSync`, 512 B, `magic 0x545A4B31`, `origin` de 1 byte, `names_hash` en offset 16 y `keys[122]` en offset 24, además del seqlock de `seq` impar/par. El paquete propuesto de 536 B con `TRZB` y `Local\TrazoMujerBaseMPFB` habría exigido cambiar a la vez app, add-on y herramientas; no se usó.
- El `origin` y el `seq` cumplen la misma función anti-eco; C y Blender escriben con seqlock; ambos recortan `[-3,3]` y fijan `Basis=0`.
- `inferred_by_symmetry` y los demás campos de esta pasada anterior no se tocan.

## Evidencia

- Reporte: este archivo.
- C: `app/src/main/c/motor_blender_sync.c/.h`, `app/src/main/c/screens_photo.c`.
- Add-on: `tools/trazo_blender_sync.py`; copia instalada en el perfil de Blender 5.3.
- Pruebas y logs: `build/test_sync_bidir.c`, `build/sync_watch_blender.c`, `build/sync_publish_app.c`, `build/sync_bidir_test/`.
- App: `dist/AvatarTrainingSuite.exe` `EDE3DEF1…`; respaldo de la app anterior: `build/backup_sync_bidir_20270102/dist__AvatarTrainingSuite.exe` `E9270BB4…`.

## Registro de alcance

- Capa PRODUCTO: sincronización bidireccional de shape keys entre la app C y Blender, aislada en la vista previa.
- Activo reutilizable: `motor_blender_sync_pull` en C, gancho de lectura en `scr_photo` y add-on bidireccional instalado.
- ¿Se abandonó alguna parte necesaria del flujo? No; quedan pendientes el clic físico y la promoción nativa.
