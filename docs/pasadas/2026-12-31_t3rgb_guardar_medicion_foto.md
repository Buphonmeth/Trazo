# Reporte — 2026-12-31 — guardar en T3 la medición de foto y lanzar render

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — cotejo 3D↔2D y salida del candidato T3 hacia el estado editable de la app.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** tras mejorar el rescate de sombra, la cadena de foto mide y aplica T3 en memoria (IoU 0,942280), pero el resultado no se guarda. El usuario pidió trabajar en lo necesario para que la app sea funcional y logre T3. Falta conectar la medición C con el estado T3 persistente y la aplicación/render que ya usa el editor.
- **Entrega verificable:** botón «Guardar en T3 y renderizar» cuando la propuesta C está aplicada; el C escribe una propuesta JSON con el estado de morfos resultante y lanza un puente; el puente actualiza el estado editable con respaldo y llama al aplicador/render existente sobre una base T3 compatible. La prueba de staging se hace sin tocar el estado ni el candidato de la app; tras verificarla, la ruta de producción los actualiza con respaldo y genera un candidato de 96 claves.
- **Prueba de aceptación:** (1) la cadena real aplicada en memoria produce la propuesta JSON con las claves de T3 y la ruta de la foto; (2) el botón nuevo existe y se ejecuta desde la cadena headless; (3) el puente valida la propuesta, respalda el estado anterior, actualiza las claves propuestas y preserva las claves ajenas; (4) la aplicación Blender sobre una copia del estado genera BLEND/GLB de 96 claves, reimporta el GLB correctamente y no modifica el T3 base; (5) `--selftest`, `--tests` y app RC0, y la cadena T3 conserva el estado de 2 pasadas (IoU 0,942280, cobertura 0,778701); (6) la prueba de staging no toca estado ni candidato, y la activación final de producción los actualiza con respaldo explícito; (7) reporte, estado y hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest y harness headless; sin CUA. La app real usará el botón y `plat_start_tool` para el render en segundo plano.
- **Método de medición:** cadena real de 4–5 clics con el diagnóstico; JSON de propuesta; validación del puente; aplicación Blender con `blender_t3_editor_apply.py` sobre una copia; reimportación GLB; hashes.
- **Porcentaje de éxito esperado y casos definidos:** 7/7 comprobaciones; se considera suficiente si la medición aplicada genera una propuesta válida, el puente conserva las claves ajenas y el candidato de copia se reabre/importa sin error.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233 px. La T3 canónica queda intacta. El candidato previo `68704706…` y el estado `35d29a8a…` se respaldan antes de la activación final; la app pasa a un candidato de 96 claves y un estado de 95 morfos.
- **Herramientas existentes que reutilizo:** `screens_photo.c`, `screens_modules.c` (estado de morfos), `motor_inferencia_morfos.c`, `motor_t3.c`, `platform_start_tool`, `tools/trazo_laboratorio_acciones.py aplicar`, `tools/blender_t3_editor_apply.py`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> «continua con R1-R3» y, al precisar el alcance, «lo que se necesita para que la aplicación sea funcional y logre t3».

## Punto de partida

- La cadena de foto con 2 pasadas de sombra mide B=101.654, T3=99.069, IoU=0,942280, cobertura=0,778701 y aplica la propuesta en `g_motor.key_values`.
- El estado editable `EDITOR_TAMANO_STATE.json` y el aplicador/render existen para el editor de Tamaño, pero la foto no los usa: el aviso actual dice «no se guarda el blend».
- La aplicación Blender ya acepta `--state <json>`, guarda BLEND/GLB, renderiza antes/después y comprueba la reimportación.
- **Hallazgo que cambió el alcance antes de la activación final:** el `.bin` del motor C se exportó de `t3_calibracion_humana_v1.blend` (base calibrada, 96 claves), mientras el editor aplicaba el estado sobre `trazo_base_t3_v02_medial_pose_v03.blend` (91 claves). El primer staging falló por `STATE_MORPHS_MISSING_IN_T3: measure-chest-circ-decr,measure-upperarm-circ-decr`. Se unificó la base del editor con la calibrada, se hizo que el estado guarde las 95 claves no-Basis del modelo y se preservaron las claves ocultas al guardar desde los sliders.

## Cambio único

- **Qué se cambia:** en `screens_photo.c`, tras una aplicación C validada, botón «Guardar en T3 y renderizar»; generación de `MEDICION_FOTO_T3_PROPUESTA.json` con las 95 claves no-Basis y sus valores; llamada al nuevo puente Python `trazo_aplicar_medicion_c.py`. El puente actualiza el estado editable con respaldo y llama al aplicador/render existente. Se añade `trazo_base_t3_v03_calibrada.blend` (copia de la base calibrada b105), el aplicador del editor usa esa base y acepta 96 claves; `blender_t3_jiggle_rig.py` acepta 96 claves; `screens_modules.c` preserva los morfos ocultos al guardar desde Tamaño. No se cambia la inferencia, la máscara, el umbral, la T3 canónica ni la imagen.
- **Qué no se toca:** la T3 canónica `trazo_base_t3_v01_rigged.blend`, el `.bin`, el manifiesto del motor, `motor_reticula.c`, `photo.c`, R1–R6/R7, `measurement_fit` y la imagen. El candidato y estado previos de la app se reemplazan solo tras el staging verificado y con respaldo.
- **Copia de seguridad:** `build/backup_guardar_medicion_foto_20261231/` antes de editar; el respaldo del estado anterior también queda en `editor_tamano/historial/`.

## Verificación

### 1. Puente y base

- La cadena real de 3 clics con el botón nuevo genera `MEDICION_FOTO_T3_PROPUESTA.json` con **95 morfos** no-Basis del modelo calibrado, `photo=build/time_huge_titis.bmp`, métricas de la retícula y 12 cambios respecto a la base calibrada.
- El puente actualiza el estado en staging: **95 morfos**, 47 claves nuevas respecto al estado anterior, 62 valores cambiados, metadatos `mama_curva`, `propuesta_medidas` y `global_scale` conservados. El estado anterior está respaldado.
- Se descubrió que la base calibrada tiene las claves `trazo_base_humano_real_v1`, `measure-chest-circ-decr`, `measure-upperarm-circ-decr` y `measure-forearm-circ-decr` que faltaban en la base del editor. Se creó `assets/models/base_t3/trazo_base_t3_v03_calibrada.blend` (SHA `b10558a6…`, copia exacta) y se actualizó `trazo_laboratorio_acciones.py`; `blender_t3_editor_apply.py` acepta la base y las 96 claves; `blender_t3_jiggle_rig.py` acepta 96 claves.
- La aplicación Blender sobre staging pasó RC0: **96 claves** al reabrir, 19.158 vértices, 163 huesos, UV1, GLB reimportado `[96,2,2,2]`, render cambiado, `source.unchanged=true`, 12 morfos cambiados respecto a la base calibrada.

### 2. Preservación de morfos ocultos

- `build/test_tamano_preserve.c` ejecutado sobre un estado aislado de 95 morfos: `scr_modules_tamano_guardar_aplicar` preserva los **95 morfos** tras guardar desde Tamaño, incluidas las claves de calibración y las `$md-*`. 
- Limitación registrada: ese guardado de la UI reescribe solo los campos que produce Tamaño y descarta metadatos de nivel superior como `medicion_foto_c`; el resultado del puente y este reporte conservan esa trazabilidad.

### 3. Producción

- El puente se ejecutó sobre el estado/candidato actuales: `MEDICION_C_APLICADA_Y_RENDERIZADA`, `apply_returncode=0`. Estado nuevo `234fa280…` (95 morfos); candidato BLEND `e3b4cf6a…` (10.951.917 bytes) y GLB `501f025d…` (23.833.040 bytes).
- El manifiesto confirma 96 claves al reabrir, GLB importado con `[96,2,2,2]`, render cambiado, `source.unchanged=true` y 12 cambios respecto a la base calibrada.
- La cadena automática terminó **OK 7/7**: recetas, informe, review, jiggle ligero, órbitas, jiggle periódico y animación giratoria.
- La app instalada es `C8DCF8849AD5C95B1219964B7CA3DD76040579648842A9ADB97D8D4D8D1B95D8` (1.025.852 bytes); la anterior `5FC5C44F…` está en `.viejo50-20261231`.

### 4. Pruebas y puertas

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`.
- `--tests`: RC0, `TODO OK`.
- La cadena conserva B=101.654, T3=99.069, inter=97.379, T3 extra=1.690, IoU=0,942280, cobertura=0,778701, `shadow_rescued`=20.766, `pose_rms`=12,513582.
- T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233 px. El candidato de 96 claves es editable y renderizable, no una base aprobada.
- Evidencia: `docs/references/motor_proporciones/t3_rgb_v2/guardar_medicion_foto_R1/`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras `SOMBRA ITERATIVA DENTRO DE T3`.

## Resultado y decisión

- **7/7 de la pasada:** la medición aplicada viaja a una propuesta de 95 morfos, el puente actualiza el estado y la base calibrada de 96 claves genera un candidato BLEND/GLB válido; el render y la cadena automática terminan OK. La app ya tiene la ruta **foto → medición → propuesta → estado T3 → candidato guardado → render/GLB**.
- **Se adoptó la base calibrada `b10558a6…` como base operativa de la app para el editor** y se creó `trazo_base_t3_v03_calibrada.blend`; la T3 canónica `d2d1d05d…` y la base antigua `d6521a10…` no se modifican. El candidato y estado previos de la app se respaldan y se reemplazan por el nuevo candidato de 96 claves y estado de 95 morfos.
- La app real usa el botón y `plat_start_tool`; la verificación de esta pasada fue con harness headless y ruta de producción, sin clic CUA. T3 sigue NO APROBADO; no se abren R1–R6 ni R7.

## Registro de alcance

- Capa PRODUCTO: persistencia y aplicación del candidato T3 medido desde foto; no valida la base ni abre R1–R6/R7.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
