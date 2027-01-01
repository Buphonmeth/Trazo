# Reporte de pasada — 2027-01-01 — Vista previa de morfos en Foto con promoción por archivo

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — ampliación opcional expresa: vista previa paramétrica de morfos en la pantalla Foto y promoción controlada al flujo de archivos. No sustituye ni cierra T2 v2, T3 ni T4; no abre la cola principal.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador (capacidad aislada de desarrollo, no aprobación de la base).
- **Historia de usuario / objetivo anatómico:** «Quiero mover morfos del T3 con sliders y ver la respuesta en la proyección del cuerpo sin contaminar el modelo oficial ni la retícula observada; si decido guardar, quiero una propuesta que pase por el flujo JSON con respaldo.»
- **Entrega verificable:** `screens_photo.c` con `g_preview_keys` aislado, overlay evaluado con claves explícitas, panel de sliders con filtro measure-*/todas y Deshacer, y promoción que escribe `MEDICION_FOTO_T3_PROPUESTA.json` desde la vista previa y lanza el flujo existente. `tools/trazo_aplicar_medicion_c.py` distinguirá el origen `vista_previa_sliders` para no etiquetarlo como medición de foto.
- **Prueba de aceptación:** compilar y ejecutar `--tests` y `--selftest`; cargar el motor T3 y comprobar que el panel aparece con las 92 claves (Basis fuera/0); mover un slider y verificar que solo cambia la vista previa y el overlay, no `g_motor.key_values` ni `g_reticula.obs_vx/obs_vy`; Deshacer restaura; la promoción produce un JSON con las claves cambiadas, no modifica el estado hasta lanzar el puente y conserva la tubería de respaldo/rollback. Captura headless de la pantalla.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** se compilará la app y se verificará el panel en preview headless; **no** se ha autorizado CUA en esta pasada, por lo que el clic real en la ventana se declarará pendiente y la pasada no se presentará como producto aprobado.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica; esta pasada no mide ni cambia la base anatómica. No se toca R1–R6/R7 ni `measurement_fit`.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO. La nueva vista previa es una herramienta de desarrollo claramente etiquetada, no una pantalla de personaje aprobado ni una validación anatómica.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos con umbral 7/7 (100 %) para considerar suficiente esta ampliación:
  1. `--tests` termina `TODO OK`.
  2. `--selftest` RC0 con los autotests que ya pasan.
  3. El panel de vista previa compila y aparece en preview headless con las claves cargadas.
  4. Cambiar un slider modifica solo `g_preview_keys` y la malla proyectada de vista previa, sin modificar `g_motor.key_values` ni `g_reticula`.
  5. Basis permanece en 0, el filtro measure-* funciona y Deshacer restaura el snapshot.
  6. La promoción escribe la propuesta desde la vista previa y la lanza por el flujo existente, conservando respaldo y sin sobrescribir la base.
  7. Clic real en la ventana nativa y promoción observada en la app instalada.
- **Herramientas existentes que reutilizo:** `wg_slider`, `ui_button`, `ui_text*`, `motor_t3_eval_kept_pose`, `motor_pose_update_overlay`, `motor_pose_project`, `photo_guardar_medicion_t3` como referencia, `trazo_aplicar_medicion_c.py` y `trazo_laboratorio_acciones.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Es vista previa de morphs sobre el activo de desarrollo existente; no usa referencias ni altera la base.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — VISTA PREVIA AISLADA; NO APROBADO`

## Pedido literal del usuario

> «Decidí esta ruta. Aquí tienes los tres bloques listos para integrar en screens_photo.c sin alterar g_motor.key_values ni g_reticula, y manteniendo la separación estricta entre vista previa y estado oficial.»

Y antes:

> «Tu MotorReticula actual es estática… En screens_photo.c solo hay hit-testing para los 15 puntos… El puente con Blender es por archivo/subproceso.»

## Qué herramienta/producto mejora esta pasada

- Capacidad que faltaba: no había forma de previsualizar morfos del T3 con sliders en la ventana nativa sin modificar el modelo medido ni la retícula observada.
- Opciones consideradas y decisión del usuario: se descartó implementar por ahora el arrastre interactivo de triángulos y el socket UDP; el usuario decidió la ruta de sliders con estado de vista previa separado y promoción por archivo. La vista previa se mantiene aislada y no usa red.
- Relación con el plan: T2 v2 sigue abierto y T3/T4 en pausa; esta es una ampliación T10 expresamente solicitada, no un cierre de la cola principal.

## Punto de partida

- Fase, capa y archivos afectados: `screens_photo.c` (UI/estado de foto), `tools/trazo_aplicar_medicion_c.py` (etiquetado de origen para propuesta de sliders), `docs/ESTADO_ACTUAL.md` y este reporte.
- Escena/archivo base: T3 v01 `d2d1d05d…`, candidato actual `39f2dbf0…`, modelo binario `75a0b29e…`, estado `35d29a8a…`.
- Estado en `docs/ESTADO_ACTUAL.md`: última fila de estado de la app en línea 99; T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Bloqueo o intento anterior conocido que se evita: no se reabre el puente por archivo ni se toca el solver; no se reintroduce la retícula observada como si fuera malla viva.

## Cambio único

- Qué se cambia: nueva vista previa de morphs (buffer estático separado, sincronizado desde `g_motor` al cargar y después de cambios oficiales) y panel de sliders en Foto; overlay con parámetro explícito de claves; promoción que escribe una propuesta desde la vista previa y lanza el flujo de aplicar con respaldo. El puente Python distinguirá el origen para no llamar «medición de foto» a una edición de sliders.
- Qué **no** se toca y por qué: `g_motor.key_values`, `g_motor_base_keys`, `g_reticula.obs_vx/obs_vy`, `g_reticula.pairs`, los datos `.bin`, el candidato, el estado JSON existente, la base, R1–R6/R7, el solver y el puente UDP no se modifican por esta UI. No se copia la vista previa al modelo en memoria. La única escritura persistente es la promoción explícita por archivo a través del flujo existente.
- Parámetros: 92 claves del modelo actual (se admite hasta 128 en el buffer); Basis excluida de sliders y forzada a 0; filtro `measure-*` en [0,1] por defecto; filtro todas en [-3,3] con advertencia; slider con paso 0,001; snapshot de Deshacer al sincronizar; página de 6 filas.
- Copia de seguridad/rollback: `build/backup_vista_previa_morfos_20270101/` con `screens_photo.c`, `trazo_aplicar_medicion_c.py`, `screens.h`, `build_win.py`, app instalada, estado editable y candidato. La promoción conserva el respaldo del estado y el lock del flujo de aplicar; esta pasada no sobrescribe entregables aprobados.

## Verificación

- **C1 PASA — tests.** `tools/build_win.py --tests --selftest --app --app-name AvatarTrainingSuite_vistaprevia.exe` terminó RC0; `TODO OK` en [build_final.log](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/build_final.log). Log completo local en `build/vista_previa_build_final.log`.
- **C2 PASA — selftest.** El mismo build terminó `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, con `MOTOR_T3_PASS` y `MOTOR_REGISTRO_RETICULA_PASS` entre los autotests. Compilación normal, sin `TRAZO_TESTS`.
- **C3 PASA — panel visible.** El harness headless con `platform_host` ejecutó `scr_photo_auto_medir` y abrió «Opciones avanzadas» con clics simulados. El panel mostró 92 claves cargadas, Basis fuera, filtro measure-* con 10 claves, filtro todas con 91 claves y página 1/16. Capturas: [panel](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/preview_panel_sin_cambios.png), [slider](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/preview_slider_medida.png), [todas](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/preview_filtro_todas.png), [página 2](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/preview_siguiente_pagina.png).
- **C4 PASA — aislamiento.** Sonda de test (`TRAZO_TESTS`, sólo en el harness) con FNV-1a: el hash de `g_motor.key_values` fue `559426ce722e8723` antes, tras mover el slider y tras Deshacer; el de `g_reticula.obs_vx/obs_vy` fue `28d95f0aed8a7412` en los tres puntos. El hash de `g_preview_keys` cambió `c7f5c6da7ef25b7e → b0e58d97db596c1a → c7f5c6da7ef25b7e`. Log [hashes_slider_undo.log](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/hashes_slider_undo.log).
- **C5 PASA — filtro, Basis y Deshacer.** El filtro measure-* mostró 10 claves; «todas» mostró 91 (92 claves del `.bin` menos `Basis`); la paginación pasó a 2/16. El slider `measure-waist-circ-decr` pasó de 0,232 a 0,520 solo en la vista previa y Deshacer devolvió el hash de vista previa al valor inicial. Basis queda forzada a 0 por código y no aparece en la lista. Log [hashes_filtro.log](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/hashes_filtro.log).
- **C6 PARCIAL — escritura de promoción y flujo de fondo.** Se pulsó «Promover a propuesta y aplicar» en modo de prueba (`TRAZO_PROPOSAL_TEST_OUT`) y se escribió la propuesta: `schema=trazo.photo_t3_measurement/1`, `source.type=vista_previa_sliders`, `preview_only=true`, una sola clave cambiada (`measure-waist-circ-decr=0.520000041`) y el modelo oficial siguió con los mismos hashes. El puente Python, ejecutado en staging con `--no-apply`, aceptó el origen, escribió `mode=personalizado_vista_previa` y la fusionó en `build/evidencia_estado_staging.json`; el estado real quedó intacto (`35d29a8a…`). **No se ejecutó el aplicador/render real** para no modificar el estado y el candidato del usuario; por tanto no está verificado el lanzamiento de fondo con respaldo/rollback ni el `aplicar` posterior. Ver [propuesta de prueba](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/propuesta_vista_previa_sliders.json), [resultado de staging](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/resultado_staging.json).
- **C7 PENDIENTE — clic real.** No se usó CUA ni se pulsó la ventana nativa. El harness headless no equivale a la puerta de producto; el botón y los sliders en la ventana instalada no están verificados con clic físico.
- **Compilación/app.** Se instaló [AvatarTrainingSuite.exe](../dist/AvatarTrainingSuite.exe) con SHA `936dd86d9a1c22262fb65fd4b17d7d508ab7b3a76893ae22464cd3d0e14decf8` (1.046.034 B); la anterior `95014f94…` quedó como `AvatarTrainingSuite.exe.viejo54-20270101`. El estado `35d29a8a…`, el candidato `39f2dbf0…` y el `.bin` `75a0b29e…` no cambiaron. La anulación de `Aplicar propuesta` mientras hay vista previa sin promover se comprobó con clic simulado y toast; los hashes permanecieron iguales.
- Resumen estructurado local: [RESUMEN_VISTA_PREVIA.json](../references/motor_proporciones/t3_rgb_v2/vista_previa_morfos_R1/RESUMEN_VISTA_PREVIA.json).

## Resultado y decisión

- **Aplicado:** vista previa aislada de morfos en `screens_photo.c`, con panel de sliders, filtro measure-*/todas, Basis excluida, Deshacer, overlay explícito y promoción por JSON con origen `vista_previa_sliders`. El puente Python distingue el origen y conserva el flujo de estado/aplicación.
- **Verificado:** C1–C5. **Parcial:** C6 (escritura y puente en staging; no aplicar real). **Pendiente:** C7 (clic nativo) y el lanzamiento real del aplicador desde la app instalada.
- **Porcentaje de éxito medido:** **5/7 = 71,4 %** (casos estrictamente aprobados); 1 parcial, 1 pendiente; sin fallo crítico de las piezas nuevas compiladas. El umbral fijado era 7/7, así que **no se declara suficiente**.
- **Decisión:** se conserva como función experimental utilizable en el harness y en la app compilada; no se aprueba como producto ni se avanza T2/T3/T4. No se ejecutó `trazo_aplicar_medicion_c.py` en modo aplicar real ni se tocó el estado/candidato.
- **Siguiente paso:** con autorización de uso/CUA, pulsar en la ventana nativa el botón de vista previa, mover un slider y promover una edición de prueba con respaldo; verificar que el render y el estado se actualizan y que el botón de la app oficial sigue bloqueado hasta promover. Antes, decidir si se acepta el rango «todas» para claves internas `$md-*`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: herramienta de desarrollo T10, no reemplaza la ruta T2 v2/T3 ni valida la base. El resultado no cambia `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: panel de vista previa de morphs aislado y promoción por archivo con trazabilidad.
- ¿Se abandonó alguna parte necesaria del flujo? No. Se conserva la retícula observada, la medición, el solver, el flujo JSON y los respaldos. Drag interactivo y UDP se posponen, no se fingen.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
