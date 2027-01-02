# Reporte de pasada — 2027-01-02 — T3-RGB: vector R2 aplicado al candidato T3 mediante memoria compartida C y Blender

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; aplicación del vector de morphs validado y exportación de candidato.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario / objetivo:** tras la opción A, el usuario corrigió que Blender se puede controlar y fijó el mecanismo: bloque de memoria compartida nombrada escrito desde C con `memcpy`; además eligió el **vector completo validado** (24 claves, 17 cambiadas) para aplicarlo al candidato.
- **Entrega verificable:** módulo C de sincronización `motor_blender_sync`; publicador C; script lector dentro de Blender; candidato `t3_inferencia_R2`; bin y manifiesto exportados; registro de retícula actualizado; pruebas C y medición de foto.
- **Prueba de aceptación:** (1) bloque 512 B con cabecera y 92 claves publicado y releído en C; (2) Blender lee el bloque, verifica `names_hash` y aplica las 92 claves; (3) el `.blend` fuente no cambia; (4) exportador oficial con `--blend` explícito y bin con las 24 claves exactas; (5) registro actualizado verificado contra el bin; (6) selftest, pose bench, `test_core` y harness de Foto; (7) pose intacta y mejora de BRAZO_SUP_L/global. **7/7.**
- **Prueba en la app nativa:** el harness de Foto usa la app/modelo instalados; el ejecutable nativo no cambió (`302D4C3B…`). Clic físico nativo pendiente (5/6); no se usó CUA.
- **Método de medición:** IoU de máscara global y por 17 secciones; RMS de 15 puntos; verificación de claves y geometría del bin; verificación del registro v3; selftest C. Compilación C con GCC directo.
- **Sobre Python:** el lado C (bloque, publicación, actualización de registro, verificación) se hizo en C. Para que Blender leyera el bloque se ejecutó un script mínimo dentro de Blender (`bpy` + `ctypes`) y la exportación usó el exportador oficial del repo (también dentro de Blender). No se usó Python para analizar la máscara, elegir dosis ni reescribir lógica C.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El vector es un ajuste de contorno de una foto; no valida la base ni sustituye R1–R6/R7.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` (Python prohibido por el usuario).

## Pedido literal

> mentira, pordiras controlar los movimientos de Blender por udp

> En C: Creas un bloque de memoria compartida nombrado (ej. "Local\\TrazoBlenderSync") de ~512 bytes con cabecera (magic, uint32_t seq, uint8_t origin, uint64_t names_hash, float keys) y escribes directamente en RAM con memcpy.

> Vector completo validado

## Punto de partida

- Vector R2 validado en memoria: 24 claves, 17 cambiadas; global 0,8466→0,8691 y BRAZO_SUP_L 0,6210→0,6629 en la sonda de inferencia (`2027-01-02_t3rgb_inferencia_morfos_brazo.md`).
- Modelo activo previo: bin `D6613423…`, manifiesto `602281EF…`, registro `74C358CD…`; app `302D4C3B…`.
- `.blend` fuente del bin activo: `docs/references/motor_proporciones/t3_rgb_v2/rig_facial_R1/t3_rig_facial_bin_source.blend`, SHA `D5E2787F…` (coincide con el manifiesto). Se copió a un candidato nuevo; el original no se abrió ni se modificó.
- No había puente UDP ni memoria compartida instalada; Blender no estaba abierto. Se implementó el bloque C que pidió el usuario y un lector mínimo dentro de Blender.

## 1. Bloque C `Local\TrazoBlenderSync`

Archivos: `app/src/main/c/motor_blender_sync.h` y `.c`.

- Tamaño **512 bytes** con `_Static_assert` de tamaño y offsets. Layout little-endian x64:
  - 0: `uint32_t magic` = `0x545A4B31` ("TZK1")
  - 4: `uint32_t seq` (seqlock: impar mientras se escribe, par al terminar)
  - 8: `uint8_t origin` (1 = motor C/app; 2 = Blender)
  - 9: `uint8_t reserved[7]`
  - 16: `uint64_t names_hash` = FNV-1a 64 de los nombres de shape key en orden, cada uno en UTF-8 más un separador `0x00`
  - 24: `float keys[122]` (T3 usa 92; el resto se pone a cero)
- `motor_blender_sync_write` escribe cabecera y claves en el mapeo con `memcpy`, con secuencia impar y `MemoryBarrier` antes de dejar la secuencia par.
- `motor_blender_sync_read` comprueba `seq` par y estable, `magic` y `names_hash`, y copia una instantánea.
- El publicador C `tests/host/blender_sync_publish.c` (copia de `build/probe_blender_sync.c`) carga el bin, aplica las 24 claves del vector R2, crea/mapea el bloque, publica y mantiene el mapeo abierto mientras Blender lee.
- Salida medida: `SYNC name=Local\TrazoBlenderSync bytes=512 applied_doses=24 n_keys=92 magic=0x545A4B31 seq=2 origin=1 names_hash=0x13E9C6C3BC7C5AFC readback=1 mismatch=0 finite=92`; valores `shoulder=1.00000000`, `muscle_l=0.00000000`, `muscle_r=0.00000000`, `hips=0.92563635`, `knee=0.66542906`.

## 2. Blender lee el bloque y aplica las claves

- Script `tools/blender_sync_apply.py` (copia de `build/blender_sync_apply.py`), ejecutado dentro de Blender:
  - `OpenFileMappingW("Local\\TrazoBlenderSync")` + `MapViewOfFile`, lectura de 512 B.
  - Verifica `magic`, `seq` par/estable y `names_hash` contra los 92 `key_blocks` del objeto `Mujer_Base_MPFB`.
  - Aplica las 92 claves; Basis se valida a 1,0 y no se toca. Escribe recibo JSON con antes/después.
- Blender aplicó **18 cambios**: las 17 claves del vector R2 más un redondeo de `r-lowerleg-scale-depth-incr` (0,07733333→0,07733349) que ya venía así en el bin.
- Candidato: `assets/models/candidates/t3_inferencia_R2/trazo_t3_inferencia_R2.blend`; SHA antes de aplicar `D5E2787F…` (copia del fuente), SHA guardado **`B299A498…`**.
- `.blend` fuente intacto: `D5E2787F…` antes y después.

## 3. Exportación oficial

- Exportador `tools/blender_motor_t3_export.py` ejecutado con `--blend` **explícito** al candidato nuevo. **Nota de uso:** sin `--blend`, el exportador reabre su candidato por defecto del editor y el manifiesto apunta a ese; se detectó en un intento intermedio y se repitió con `--blend`, `--out` y `--manifest` absolutos.
- Nuevo bin: `assets/models/motor/t3_modelo_motor_v1.bin`, SHA **`9BA9C4E4…`**, 23.210.688 bytes.
- Nuevo manifiesto: `assets/models/motor/T3_MODELO_MOTOR_V1.json`, SHA **`77883319…`**; `bin=assets/models/motor/t3_modelo_motor_v1.bin`; `blend` apunta al candidato `B299A498…`; counts 19.158 vértices, 36.972 triángulos, 92 claves, 163 huesos, 13.380 kept, skin_k 8; `err_eval_m=7.56e-7`; dosis de control `measure-thigh-circ-incr` 0,025806→0,275806.
- Verificación C (`tests/host/verify_bin_keys.c`): las 24 claves del vector coinciden con el bin (mismatch 0); `MOTOR_T3_KEY`/autotest: `MOTOR_T3_OK`, `MOTOR_T3_VERIFY`, `MOTOR_T3_POSE_PASS`, `MOTOR_T3_POSE3_PASS`, `MOTOR_T3_QUALITY_PASS`, **`MOTOR_T3_PASS`**.

## 4. Registro de retícula actualizado

- El registro v3 verifica `world` contra `motor_t3_eval_kept` con los morphs actuales; al cambiar los valores actuales del bin, el registro viejo quedaba invalidado.
- `tests/host/update_registry_for_bin.c` recalcula en C:
  - `world` desde las anclas del bin nuevo (`motor_t3_eval_kept`), desplazamiento máximo de ancla **0,023858830 m**;
  - normales de vértice (suma de normales de triángulo, normalizadas), normales de triángulo y máscaras de vista con el mismo algoritmo de τ=0,35; cambiaron **133 nodos y 329 triángulos** de máscara;
  - cabecera `motor_bin_sha` al bin nuevo; se conservan nodos, anclas, secciones, aristas, triángulos y procedencia de anotación.
- Registro nuevo: `assets/models/motor/reticula_modelo_registro.bin`, SHA **`44802A0A…`**, 1.231.152 bytes. Verificación C: **ok=1, max_geom_err=0,000000000**, 13.380 nodos/40.134 aristas/26.756 triángulos. Conteos nuevos: nodos multi-vista 4.037 (antes 4.027), triángulos multi-vista 8.132 (antes 8.093).
- JSON de control actualizado (`assets/models/motor/reticula_modelo_registro.json`, SHA `721E8A2D…`) con hashes, conteos y nota de actualización.
- **Deuda declarada:** la anotación original (nodos TV, anclas, secciones, ref px/depth, `npz_sha`, `annotation_json_sha`, `candidate_sha` 39f2dbf0) no se regeneró; solo se actualizó la geometría derivada al candidato/bin nuevo. La verificación C pasa, pero queda pendiente una reanotación completa desde Blender para cerrar la trazabilidad de `ref` px/depth y SHA de anotación.

## 5. Pruebas y medición

- **Selftest C** (`TRAZO_SELFTEST=1`, binario compilado con el código actual): RC0, **54 fotogramas**, `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_POSE_BENCH_PASS`. El pose bench cambia ligeramente sus cifras con la forma nueva (p. ej. clean train rms3 0,391, jerr 18,540 mm, IoU3 0,9641) y sigue pasando.
- **test_core**: RC0, **TODO OK**.
- **Harness de Foto** con el modelo instalado: RC0; `IOU_REGIONES_OK global_iou=0.868890`, ranking1 `BRAZO_SUP_L:0.662966`; BRAZO_SUP_R 0,720468; ANTEBRAZO_L 0,827980; ANTEBRAZO_R 0,793063; CABEZA 0,794935; MUSLO_L/R 0,898171/0,870489. Pose: `ok=1`, RMS **9,585262**, máximo 22,230721, `quality=0,945970`, `depth=0,689340` (idénticos al modelo anterior). La sonda de inferencia daba 0,869083/0,6629; la diferencia con el harness (0,000193) es la misma del camino de refinamiento/máscara ya conocida.
- **App:** ejecutable `dist/AvatarTrainingSuite.exe` sin cambio, SHA `302D4C3B…`; el modelo se lee de `assets/models/motor/` (ruta `dist\..\assets`), por lo que el bin nuevo queda instalado. Clic físico nativo pendiente (5/6).

## 6. Instalación y respaldos

- Respaldo en `build/backup_inferencia_R2_20270102/`:
  - bin anterior `D6613423…`; manifiesto `602281EF…`;
  - registro anterior `74C358CD…`; JSON de registro anterior `98DB28FB…`.
- Instalados: bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, JSON de control `721E8A2D…`.
- Candidato nuevo `B299A498…`; fuente `D5E2787F…` intacto; app `302D4C3B…` sin cambio.
- **Nota git:** `assets/` está ignorado por el repo; los datos de modelo instalados existen en disco pero no se versionan. El commit versiona el módulo C, los scripts/utilitarios y la documentación; los SHA quedan aquí y en la evidencia.

## 7. Límites y siguiente paso

- El modelo de medición ahora **depende de la foto usada** (vector de una foto); no es una base validada ni un candidato aprobado. T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- El módulo C y el publicador están listos y probados, pero **la GUI de la app todavía no llama al publicador**; si se quiere control en vivo desde la app (sliders/apply escribiendo el bloque), falta integrar la llamada y recompilar la app. El lector de Blender es un script de una ejecución, no un add-on instalado con temporizador.
- Blender sigue siendo la vía de exportación; no se reanotó la retícula ni se validó R6/R7.
- Para seguir reduciendo BRAZO_SUP_L (0,6629) con la inferencia actual, el hombro ya está en el tope 1,0 de la caja; haría falta autorizar extrapolación o cambiar geometría/pesos.

## Evidencia

- `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/inferencia_R2/`: `blender_sync_publisher.log`, `blender_sync_apply.log`, `blender_sync_apply_receipt.json`, `export_final.log`, `T3_MODELO_MOTOR_V1_exportado.json`, `registry_update.log`, `registry_counts_R2.log`, `verify_bin_keys.log`, `selftest_inferencia_R2.log`, `test_core_inferencia_R2.log`, `region_photo_inferencia_R2.log`, `ANTES_APLICADO_*` y `DESPUES_APLICADO_*`.
- C: `app/src/main/c/motor_blender_sync.c/.h`, `tests/host/blender_sync_publish.c`, `tests/host/update_registry_for_bin.c`, `tests/host/verify_bin_keys.c`.
- Blender: `tools/blender_sync_apply.py`; exportador oficial `tools/blender_motor_t3_export.py`.
- Candidato y salidas: `assets/models/candidates/t3_inferencia_R2/trazo_t3_inferencia_R2.blend` (`B299A498…`), `build/export_inferencia_R2/t3_modelo_motor_v1.bin` (`9BA9C4E4…`), `build/export_inferencia_R2/T3_MODELO_MOTOR_V1.json`.

## Registro de alcance

- Capa PRODUCTO: puente C de memoria compartida para publicar las shape keys T3; aplicación del vector validado a un candidato y exportación del modelo de medición, con registro actualizado y respaldo.
- Activo reutilizable: `motor_blender_sync` (C), publicador C, lector Blender, actualizador de registro y candidato `B299A498…`.
- ¿Se abandonó alguna parte necesaria del flujo? No. Quedan pendientes: reanotación completa del registro, integración del publicador en la GUI si se quiere control en vivo, y la validación de base (R1–R6/R7/measurement_fit).

## Nota posterior (misma fecha)

Se cableó la app C (`screens_photo.c`) para publicar la vista previa/sliders en `Local\TrazoBlenderSync` y se añadió el add-on `tools/trazo_blender_sync.py` con `bpy.app.timers` a 0,016 s y lectura por `mmap`. App nueva `BD526709…` (respaldo `302D4C3B…`); selftest y `test_core` en C pasan. El detalle y la prueba del canal están en `docs/pasadas/2027-01-02_t3rgb_sync_vivo_blender.md`. El lector de una ejecución (`tools/blender_sync_apply.py`) y el publicador C autónomo (`tests/host/blender_sync_publish.c`) quedaron retirados en la limpieza del 2027-01-02 por tener reemplazo completo (add-on en vivo y publicador integrado en la app); ver `2027-01-02_t3rgb_limpieza_herramientas_reemplazadas.md`.
