# Reporte de pasada — 2027-01-02 — T3-RGB: relieve foto 2D → desplazamiento 3D en vértices y Shape Key `trazo_relieve_foto`

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; edición de forma a partir de la foto alineada.
- **Fase del PLAN_PRODUCTO:** `4` — pose, edición y comprobación externa.
- **Historia de usuario / objetivo:** el usuario aportó el diseño y código de un relieve 2D→3D: muestrear contraste local de luminancia en la foto sobre los vértices visibles de T3, convertir ese contraste en desplazamiento normal (máx. ~4,5 mm), suavizarlo en la malla y llevarlo a Blender como Shape Key dedicado `trazo_relieve_foto`, con una DLL C aplicando los deltas sobre el buffer de coordenadas y un wrapper mínimo de Blender.
- **Entrega verificable:** `trazo_relieve_anatomico.h` (C), `trazo_relieve_bridge.c` → DLL, `trazo_relieve_wrapper.py`, exportación automática de los binarios desde `screens_photo.c`, prueba C, prueba DLL, prueba en Blender y actualización del add-on de sync para no romper la sincronización de las 92 claves.
- **Prueba de aceptación (definida antes de probar):** (1) extracción C compila con GCC y produce deltas/kept para los 13.380 vértices kept mapeados a los 19.158 originales; (2) deltas finitos, acotados a ±4,5 mm y con vértices no nulos; (3) la DLL valida archivos y aplica exactamente sobre el buffer de 19.158 vértices sin tocar los no-cuerpo; (4) el wrapper crea/actualiza `trazo_relieve_foto` en Blender con coordenadas Basis+delta y valor 1.0; (5) el add-on de sync, con la clave nueva presente, sigue calculando el hash de las 92 claves sincronizadas; (6) app y selftest compilan/pasan (54 fotogramas) y `test_core` pasa; (7) bin, manifiesto, registro y candidato no cambian. **7/7.**
- **Prueba en la app nativa:** app recompilada e instalada y selftest de 54 fotogramas; la exportación automática se conectó al final de `motor_reticula_app`. **No se hizo clic físico ni observación visual de la GUI** en esta pasada; la misma función C de extracción se probó por sonda con la foto de prueba.
- **Método:** GCC directo para C y DLL; sonda C con la foto `build/time_huge_titis.bmp` y sus 15 puntos; Blender 5.3 headless para el wrapper mínimo y el add-on. Todo el Python ejecutado corrió dentro de Blender y corresponde al wrapper/add-on que el usuario definió; no se usó Python externo para análisis, edición ni compilación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 **0/368233**; ninguna base aprobada. Esta pasada no aplica R7 ni la textura UV.
- **Herramientas existentes que reutilizo:** `motor_t3`, `motor_reticula`, `motor_registro_reticula`, `motor_refina_pose`, `tools/trazo_blender_sync.py`, `build/time_huge_titis.bmp` y `build/time_huge_titis_joints.txt`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; usa la foto de prueba ya usada por el motor T3-RGB.
- **Integración en el generador:** la app genera los binarios del relieve; Blender crea un Shape Key editable de 0 a 1 que puede combinarse con las 92 claves existentes.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — pipeline de relieve foto→vértices integrado y probado en C/DLL/Blender; observación GUI de la exportación automática pendiente; R7 sigue 0/368233.

## Pedido literal del usuario

> Cómo funciona el proceso (Foto 2D → Relieve 3D en vértices) … [mapa de relieve local 2D en C, desplazamiento normal, suavizado Laplaciano, Shape Key `trazo_relieve_foto`; DLL `trazo_relieve_bridge.dll`; wrapper `trazo_relieve_wrapper.py`].

## Cambio único

- **`app/src/main/c/trazo_relieve_anatomico.h`:** función `trazo_extraer_relieve_malla`. Usa la pose alineada, evalúa reposo y pose, calcula normales de reposo, muestrea luminancia local (anillo de radio 14 px, ganancia 6) solo en vértices visibles/cuerpo y dentro de la máscara observada, suaviza el escalar con dos pasadas de vecinos y lo proyecta a deltas 3D por normal de reposo. Acepta RGB o RGBA y salida en metros.
- **`tools/trazo_relieve_bridge.c`:** DLL nativa `trazo_c_aplicar_relieve_buffer`; lee `kept_indices` (uint32 n_kept + int32 índices originales) y deltas (float n_kept*3), valida tamaños y suma sobre el buffer `coords` de Blender.
- **`tools/trazo_relieve_wrapper.py`:** wrapper mínimo de Blender; reserva buffer `ctypes`, copia `Basis`, llama a la DLL, escribe/crea `trazo_relieve_foto` y fija `value=1.0`. No abre archivos ni recorre vértices en Python.
- **`app/src/main/c/screens_photo.c`:** incluye la cabecera y añade `photo_relieve_export_bin()`. Al construir la retícula C con retícula/pose válidas, escribe en `build` (relativo a `dist/..`):
  - `trazo_relieve_foto_deltas.bin` — float deltas[13380*3], 160.560 B;
  - `trazo_relieve_foto_kept.bin` — uint32 13.380 + int32[13.380], 53.524 B;
  - `trazo_relieve_foto_meta.json` — n_kept, n_verts, no nulos, profundidad máxima, radio, ganancia, pose/RMS e IoU de retícula.
  No modifica `g_motor.key_values` ni la malla.
- **`tools/trazo_blender_sync.py`:** el sync de las 92 claves excluye ahora de su hash las claves `trazo_relieve_*`, de modo que añadir `trazo_relieve_foto` no rompe el canal bidireccional.
- DLL compilada: `build/trazo_relieve_bridge.dll`.
- **No se toca:** modelo, bin, manifiesto, registro, candidato, UV, R7, `g_motor.key_values`, retícula observada ni umbrales de medición.

## Verificación

- **Sonda C de extracción (GCC directo, foto 507×760, 15 puntos):** `RELIEVE_OK img=507x760 n_verts=19158 n_kept=13380 n_deltas_nonzero=10441 bad=0 max_abs_mm=4.4969 max_norm_mm=4.5000 mean_norm_mm=1.2680 pose_ok=1 rms=9.5832 reg=1 files=1`. Log: `build/relieve_test/run_extract.log`. Los binarios son `build/relieve_test/trazo_relieve_foto_deltas.bin` (160.560 B) y `trazo_relieve_foto_kept.bin` (53.524 B).
- **Prueba de la DLL sobre el buffer completo (19.158 vértices):** `BRIDGE_TEST rc=0 n_verts=19158 n_kept=13380 bad=0 nonbody_changed=0 result=PASS`. Log: `build/relieve_test/run_bridge_test.log`.
- **Wrapper en Blender 5.3 headless (candidato R2 con 92 claves):** antes 92 claves; `RELIEF_RC 0`, después **93 claves**, existe `trazo_relieve_foto`, `value=1.0`, `MAX_DELTA_M=0.004496902227401733` (4,497 mm). Log: `build/relieve_test/blender_wrapper_test.log`.
- **Compatibilidad con sync:** con la clave nueva presente, `SYNC_FILTERED_KEYS 92`, `HASH 0x13e9c6c3bc7c5afc` (mismo hash que el bin C). La prueba existente C→Blender con publicador C sigue dando `TEST_POLL True seq 2 origin 1 ... applied_total 1`, `shoulder=1.0`, `hips=0.925636351108551`, `TEST_TIMER_REGISTERED True`, `TEST_SECOND_POLL_NOOP False`. Logs: `build/relieve_test/blender_wrapper_test.log`, `build/relieve_test/blender_sync_read.log`.
- **App y selftest:** app compilada con GCC; `dist/AvatarTrainingSuite.exe` SHA `5D211EF5…`, 1.098.347 B; selftest RC0, 54 fotogramas, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`. `test_core` RC0, `TODO OK`. Logs: `build/relieve_test/build_app.log`, `selftest.log`, `test_core.log`.
- **Activos protegidos:** bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…` sin cambio.

**Cumplimiento:** 7/7 de los casos técnicos definidos. Queda pendiente la observación nativa en GUI de la exportación automática (el código está conectado y compila) y no se declara R7 cumplida.

## Límites

- El relieve es una **aproximación por contraste local de luminancia**, no una reconstrucción 3D ni una garantía anatómica; solo 10.441 de 13.380 vértices kept tienen delta no nulo en la foto de prueba y el máximo está acotado a 4,5 mm.
- La colocación usa la máscara observada y el `view_mask` del registro; no se validó en varias fotos/poses.
- El Shape Key queda solo en memoria en Blender: el wrapper no guarda el `.blend`; guardar/cerrar/reabrir queda para el usuario o para una pasada posterior.
- La clave `trazo_relieve_foto` no existe en el bin C de 92 claves; el add-on la excluye del hash de sync. Para sincronizarla con C habría que exportarla con el exportador oficial y actualizar el bin.
- **R7 sigue en 0/368233.** Este relieve es una intervención geométrica nueva y podría aportar a R7, pero no aplica las 368.233 marcas a UV/malla ni verifica su conservación; no se declara R7 superada.

## Evidencia

- C: `app/src/main/c/trazo_relieve_anatomico.h`, `app/src/main/c/screens_photo.c`.
- DLL: `tools/trazo_relieve_bridge.c`; binario `build/trazo_relieve_bridge.dll` SHA `10BD9B14…`.
- Wrapper: `tools/trazo_relieve_wrapper.py` SHA `48D8C5D3…`.
- Add-on: `tools/trazo_blender_sync.py` SHA `A1000716…`; copia instalada en Blender 5.3 idéntica.
- Pruebas/sondas: `build/test_relieve_extract.c`, `build/test_relieve_bridge.c`, `build/relieve_test/`.
- App: `dist/AvatarTrainingSuite.exe` SHA `5D211EF5…`; respaldo previo `build/backup_relieve_foto_20270102/dist__AvatarTrainingSuite.exe` (hash previo `EDE3DEF1…`).

## Registro de alcance

- Capa PRODUCTO: pipeline nuevo de relieve foto 2D→3D en vértices y Shape Key editable en Blender.
- Activo reutilizable: cabecera C de extracción, DLL nativa, wrapper mínimo y binarios de deltas/kept exportados por la app.
- ¿Se abandonó alguna parte necesaria del flujo? No; quedan pendientes la observación GUI, guardado del blend y la conexión con R7/textura UV.
