# Reporte de pasada — 2027-01-02 — limpieza de herramientas con reemplazo completo

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — limpieza de herramientas obsoletas por reemplazo completo; no cambia el motor.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «todo lo que ya cambiaste de lenguaje de Python a C eliminalo»; al acotar el alcance, el usuario respondió: «toda herramienta que ya tenga un reemplazo completo». Se aplica el mismo criterio de la limpieza del 2026-12-30: borrar solo lo que la app ya no ejecuta y tiene reemplazo completo; conservar lo que la app aún ejecuta o no tiene sustituto completo.
- **Entrega verificable:** eliminación de `tools/blender_sync_apply.py` (lector/aplicador puntual) y `tests/host/blender_sync_publish.c` (publicador C autónomo), más sus copias de scratch en `build/`; actualización de las notas de los reportes de aplicación y de sync vivo; verificación de que no quedan referencias y de que app/selftest/modelo no cambian.
- **Prueba de aceptación:** (1) localizar herramientas con reemplazo completo; (2) borrar las dos herramientas obsoletas; (3) conservar el módulo C y el add-on que las reemplazan; (4) conservar las herramientas Python que la app aún ejecuta; (5) selftest y `test_core` siguen pasando; (6) app y modelo sin cambios. **6/6.**
- **Prueba en la app nativa:** sin cambios de código de app en esta pasada; el selftest de la app instalada sigue pasando. Clic físico nativo pendiente (5/6).
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Modelo sin cambios: bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…`.
- **Resultado de la puerta:** `PASA`.

## Pedido literal

> todo lo que ya cambiaste de lenguaje de Python a C eliminalo

> toda herramienta que ya tenga un reemplazo completo

## Criterio aplicado

Se revisó el precedente `docs/pasadas/2026-12-30_t3rgb_limpieza_python_reemplazado.md`: se borra lo que la app ya no ejecuta y ya tiene sustituto completo; se conserva el trabajador manual, el traductor, el cotejador y el exportador mientras sigan en uso. Se revisaron:
- las referencias a scripts Python en el código C de la app;
- los scripts Python que la app lanza o que importan los trabajadores activos;
- las herramientas nuevas de esta conversación y su reemplazo final;
- los archivos de `tests/host` y los restos de `build`.

Resultado: las únicas herramientas que quedaron **completamente reemplazadas** son las dos herramientas intermedias del puente de memoria compartida. El resto de Python de la cadena de foto sigue siendo invocado por la app o por los trabajadores activos, o no tiene sustituto C completo (calibración, exportación Blender, anotación/registro, documentación, pruebas).

## Eliminado

1. **`tools/blender_sync_apply.py`** (6.482 B, versionado):
   - Era el lector/aplicador de una ejecución: abría el bloque compartido, aplicaba las 92 claves y guardaba el `.blend`.
   - Su función de lectura/aplicación queda completa en el add-on vivo `tools/trazo_blender_sync.py` (`bpy.app.timers` + `mmap`, instalado y habilitado); el guardado es el guardado normal de Blender y la exportación sigue en `tools/blender_motor_t3_export.py`. No tenía ninguna función no cubierta por el add-on + Guardar + exportador.
   - No lo referencia ningún script de app, build ni test.

2. **`tests/host/blender_sync_publish.c`** (4.824 B, versionado):
   - Era el publicador C autónomo que cargaba el bin, aplicaba las 24 claves, creaba el bloque y lo mantenía abierto mientras Blender lo leía.
   - Su función queda completa en la app: `photo_blender_sync_publish` en `app/src/main/c/screens_photo.c` publica `g_preview_keys` con `motor_blender_sync_write_values` al cargar/resetear/aplicar el modelo, al restaurar el deshacer y en cada cambio de slider. La app `BD526709…` está compilada e instalada; el vector ya está persistido en bin `9BA9C4E4…` y candidato `B299A498…`.
   - No lo referencia ningún script de app, build ni test; no está en `CORE_FILES`.

3. **Copias de scratch en `build/`:** `build/blender_sync_apply.py`, `build/probe_blender_sync.c` y `build/probe_blender_sync.exe`. Se conservan los logs y el recibo en `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/inferencia_R2/` y `sync_live/` como evidencia.

## Conservado y por qué

- `app/src/main/c/motor_blender_sync.c/.h` y el cableado de `screens_photo.c`: son el publicador en uso por la app.
- `tools/trazo_blender_sync.py`: es el add-on de Blender instalado y habilitado; no está reemplazado.
- `tests/host/update_registry_for_bin.c` y `tests/host/verify_bin_keys.c`: son utilitarios de la aplicación del vector y verificación de claves; no tienen sustituto completo en la app (el app lee/verifica el registro, pero no actualiza su geometría desde un bin nuevo ni comprueba las 24 claves contra el vector).
- Herramientas Python que la app o sus trabajadores aún ejecutan:
  - `tools/trazo_trabajador_foto_manual.py`, `tools/trazo_foto_perfil_completo.py`, `tools/trazo_medidas_a_modelo.py`, `tools/trazo_cotejo_reticula.py` (ruta manual de foto; `screens_photo.c` lanza el trabajador);
  - `tools/trazo_aplicar_medicion_c.py` (promoción/aplicación desde Foto);
  - `tools/trazo_laboratorio_acciones.py` y el flujo `blender_t3_editor_apply.py` (aplicar/render);
  - `tools/blender_motor_t3_export.py` (exportación del bin; no hay exportador C equivalente);
  - `tools/trazo_secciones_reticula.py`, `tools/trazo_registro_reticula_bin.py`, `tools/blender_t3_triangle_annotations.py` (generación de anotaciones/registro; el motor C los consume, no los genera);
  - controles, referencias, UI, trabajadores de personaje 3D y demás scripts que `app/src/main/c` lanza o que los trabajadores activos importan.
- `tools/trazo_blender_sync.py` y `tools/blender_motor_t3_export.py` son el flujo activo de Blender; no se borran.

## Verificación

- `git grep` no encuentra referencias a `blender_sync_apply.py` ni a `blender_sync_publish.c` en código de app, tools ni build (solo quedan menciones históricas en documentación y el nombre `photo_blender_sync_publish` en C, que es la función que los sustituye).
- No se modifica C de producción ni el modelo en esta pasada. App instalada: `BD526709…` (sin cambio); add-on instalado: `9DC6D216…` (sin cambio); bin `9BA9C4E4…` (sin cambio).
- Se ejecutaron de nuevo con los binarios actuales:
  - selftest C (`build/trazo_selftest_sync.exe`, `TRAZO_SELFTEST=1`): RC0, 54 fotogramas, `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`;
  - `build/test_core_region.exe`: RC0, TODO OK.
- La prueba con slider real en la ventana GUI y la cadencia de 60 FPS siguen pendientes (clic físico 5/6; sin CUA), como ya constaba en el reporte de sync vivo.

## Evidencia

- Reporte de aplicación: `docs/pasadas/2027-01-02_t3rgb_aplicado_shared_memory_blender.md` (nota de limpieza añadida).
- Reporte de sync vivo: `docs/pasadas/2027-01-02_t3rgb_sync_vivo_blender.md` (nota de limpieza añadida).
- Evidencia del canal: `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/inferencia_R2/sync_live/` y `inferencia_R2/` (logs y recibos; no se borran).
- Este reporte.

## Registro de alcance

- Capa PRODUCTO: limpieza de herramientas obsoletas con reemplazo completo; no cambia el motor, el modelo ni la app.
- Activo reutilizable: el puente queda con una sola pareja viva: `motor_blender_sync` + publicador integrado en la app (`screens_photo.c`) en el lado C, y `tools/trazo_blender_sync.py` (add-on) en Blender.
- ¿Se abandonó alguna parte necesaria del flujo? No. Lo que la app ejecuta o no tiene reemplazo completo se conserva.
