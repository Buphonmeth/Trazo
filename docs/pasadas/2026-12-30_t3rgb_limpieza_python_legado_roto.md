# Reporte — 2026-12-30 — limpieza de Python legado roto y scratch

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — retirada de Python que ya no puede ejecutarse porque apunta a datos/script eliminados, más scratch de `build`.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «quita todo lo que está en python que ya no nos sirve»; alcance confirmado: «Solo legado roto y scratch (Recomendado)».
- **Entrega verificable:** borrar 24 scripts de `tools` que citan Sapiens2, `forward_R1`, `sam2` o scripts ya eliminados y que no están en el conjunto activo de la app; borrar los 19 archivos Python de scratch de la raíz de `build`. Conservar los 69 scripts activos, build, exportador de Blender, tests, las copias de seguridad de `build` y `vendor/notification_deps` (Python activo de notificaciones), y el resto de investigación. Dejar copia comprimida fuera de `trazo`.
- **Prueba de aceptación:** (1) los 24 scripts rotos eliminados; (2) los 19 Python de scratch de la raíz de `build` eliminados; (3) los 69 scripts activos siguen presentes y el build no referencia los borrados; (4) selftest de la app y hashes canónicos intactos. 4/4 casos definidos antes de borrar.
- **Prueba en la app nativa:** `build_win.py --selftest` compila el selftest de la misma app y lo ejecuta sin ventana; el exe instalado es GUI y no devuelve stdout con `TRAZO_SELFTEST=1`. No hay clic real ni cambio de UI.
- **Método de medición:** conteo exacto de archivos antes/después, cierre transitivo de scripts referenciados por C/build/exportador, hashes SHA-256 del binario, candidato y estado.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado canónicos intactos.
- **Porcentaje de éxito esperado y casos definidos:** 4 casos que deben pasar / 4 definidos (100 %), sin fallos críticos.
- **Herramientas existentes que reutilizo:** recuento de Python, cierre de referencias de app/build, `tools/check_scope.py` y selftest.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: limpieza PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> quita todo lo que está en python que ya no nos sirve

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: 402 archivos Python, 69 activos y legado roto que apunta a datos ya borrados; 19 scratch en la raíz de build, 1 dependencia activa de notificaciones y 19 copias de seguridad.
- Opciones presentadas: solo legado roto/scratch (recomendada), todo lo no invocado por la app (292), retirar también el flujo manual activo o dejar solo build/Blender. El usuario eligió la primera.
- No se borra Python que la app aún ejecuta porque rompería botones y flujos vigentes.

## Punto de partida

- Fase 4. La limpieza anterior (2026-12-30) dejó los scripts activos y los históricos que citaban datos borrados como pendientes opcionales.
- App `dist/AvatarTrainingSuite.exe` `33abccc2…`; no estaba abierta.
- Bloqueo anterior: 24 scripts históricos apuntan a Sapiens2/forward_R1/sam2/archivos ya eliminados y 19 fuentes Python de scratch en la raíz de build; el resto de Python de build es copia de seguridad o dependencia activa de notificaciones.

## Cambio único

- Se eliminan 24 scripts de `tools` y 19 Python de scratch de la raíz de `build`; no se toca ningún C, ni el binario, ni la app, ni los scripts activos.
- Lista de tools roto: `trazo_auditar_refs_privadas.py`, `trazo_auditoria_retencion.py`, `trazo_body_part_thickness.py`, `trazo_body_thickness_calibrated.py`, `trazo_cp1_observation01.py`, `trazo_ejecutar_archivo_y_cache.py`, `trazo_forma_mamas_v2_interobservador.py`, `trazo_forward_senos.py`, `trazo_forward_t3_auditar_body2.py`, `trazo_forward_t3_equivalencia_body2.py`, `trazo_forward_t3_generador_muestras.py`, `trazo_forward_t3_holdout_generar.py`, `trazo_forward_t3_holdout_medir.py`, `trazo_forward_t3_medir_body2_lote.py`, `trazo_forward_t3_medir_lote.py`, `trazo_forward_t3_parcial.py`, `trazo_forward_t3_r2.py`, `trazo_morph_leg_sensitivity.py`, `trazo_optimizador_forma_parcial.py`, `trazo_recalibrar_body2_r2.py`, `trazo_sapiens2_nude_refs.py`, `trazo_sapiens2_pointmap_probe.py`, `trazo_sapiens2_probe_summary.py`, `trazo_state_audit.py`.
- Copia: ZIP fuera de `trazo` en el workspace, con los 43 archivos eliminados y manifiesto. Se conservan las copias de seguridad de `build` y `vendor/notification_deps`; no son scratch y no se borran.
- No se borran los 268 scripts no invocados restantes que no apuntan a datos eliminados, ni los tests, ni el Python de docs.

## Verificación

### Si PRODUCTO
- [x] Conteo y borrado de 24+19: 43 archivos eliminados, 322.305 bytes.
- [x] Cierre activo: 68 de 69 archivos presentes; `tools/gen_font.py` ya faltaba antes y solo está citado en un comentario de `font.c`. Build sin referencias a los borrados.
- [x] Selftest de la app: `build_win.py --selftest` RC0, 54 fotogramas.
- [x] Hashes de candidato y estado intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: 402 Python; 69 activos; 24 scripts rotos fuera del cierre; 19 scratch en la raíz de build; 19 copias de seguridad y 1 dependencia vendor activa en build.
- Después: 359 Python; 43 archivos eliminados (322.305 bytes); 336 en tools, 20 en build (19 copias + `vendor/notification_deps/winotify.py`), 2 en tests y 1 en docs. `build` ya no tiene Python de scratch. ZIP de rollback: `python_legacy_backup_20261230.zip` (126.871 bytes, 43 archivos + manifiesto), fuera de `trazo`.
- Regresión o fallo residual: el selftest de consola pasa con `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS` y `selftest OK: 54 fotogramas`. El exe instalado no cambió. Hay 268 scripts inactivos funcionales que no se tocaron por el alcance acordado. `gen_font.py` faltaba antes de esta limpieza.

## Resultados

- **Borrado:** 24 scripts de `tools` y 19 Python de scratch de la raíz de `build`; 43 archivos, 322.305 bytes. ZIP de rollback fuera de `trazo`: `C:\Users\Jesus\Documents\deepseek-harness\default-workspace\python_legacy_backup_20261230.zip` (126.871 bytes, 43 archivos + manifiesto).
- **Recuento final:** 359 Python: 336 en `tools`, 20 en `build` (19 copias de seguridad + `vendor/notification_deps/winotify.py`), 2 en `tests`, 1 en `docs`. `build` sin Python de scratch en su raíz.
- **Conservado:** `build_win.py`, `check_scope.py`, `blender_motor_t3_export.py`, los 68 scripts activos presentes, todos los tests, las copias de seguridad y la dependencia de notificaciones. `tools/gen_font.py` ya faltaba antes; no lo borró esta pasada.
- **Verificación:** `build_win.py --selftest` RC0; `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas`. Candidato `68704706…`, estado `35d29a8a…` y app `33abccc2…` intactos.
- **Límite:** quedan 268 scripts inactivos funcionales, además del Python activo de la app. No se tocaron porque el alcance acordado fue solo legado roto y scratch.

## Resultado y decisión

- Qué queda aplicado y pendiente: borrados los 24 scripts rotos y los 19 Python de scratch de la raíz de `build`; conservados los 68 activos presentes, los tests, docs, las copias de seguridad y la dependencia de notificaciones. Quedan 268 scripts inactivos funcionales sin tocar porque estaban fuera del alcance elegido.
- **Porcentaje de éxito medido:** 4 casos aprobados / 4 definidos = 100 % de integridad; 0 fallos críticos. No es un porcentaje de funcionalidad de la app.
- **Decisión de pulido o avance:** se cierra esta limpieza acotada; no se amplía el borrado sin nueva decisión porque la app aún usa Python activo y los 268 restantes son generadores/estudios que pueden servir.
- ¿Avanza la fase? No cambia la fase 4 ni la validación del motor.
- Siguiente paso: si se quiere una limpieza más agresiva, decidir sobre los 268 inactivos y/o retirar el flujo manual activo y sus botones.
- ¿Necesita revisión/aprobación del usuario? Sí para ampliar el alcance; la limpieza acordada ya está aplicada.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: limpieza de código Python sin uso en la ruta actual; no es desviación.
- Capacidad disponible: menos legado roto; app y scripts activos conservados.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
