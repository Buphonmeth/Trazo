# Reporte de pasada — 2026-12-24 — T3-RGB: más modificadores reales con sliders

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; ampliar el modelo editable del cuerpo.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable y apariencia.
- **Historia de usuario / objetivo:** «ahora conecta más modificadores al modelo con sus sliders».
- **Entrega verificable:** editor Tamaño con **39 modificadores reales T3** (14 existentes + 25 nuevos) agrupados en Básicos / Piernas y glúteos / Tronco y busto / Brazos y cabeza; persistencia JSON, aplicación real vía `blender_t3_editor_apply.py` (genérico), render y GLB; compatibilidad con la propuesta de imagen.
- **Prueba de aceptación (MD-1–MD-8):**
  - MD-1: inventariar las82 shape keys reales de T3 y clasificarlas; no inventar modificadores.
  - MD-2: añadir25 modificadores con nombre semántico claro y valor base real, total39. Excluir Basis y las42 claves internas `$md-…` por no tener etiquetado comprensible; documentar que no son sliders expuestos.
  - MD-3: los nuevos sliders usan rango real0–1, editan `g_size_values`, guardan en el mismo `EDITOR_TAMANO_STATE.json`, respetan «Guardar cambio»→aplicar/render y «Base T3».
  - MD-4: UI Tamaño con selector de páginas para que los25 nuevos quepan sin recortes ni solapes; la pestaña Resultado conserva el slider rápido existente.
  - MD-5: compatibilidad: al cargar un estado anterior de14 claves, las25 nuevas toman su valor base real; al guardar se persisten todas; `trazo_aplicar_propuesta_resultado.py` preserva valores manuales de las25 claves que no gobierna la propuesta de imagen.
  - MD-6: verificar el puente real con una copia de prueba: cambiar al menos un modificador nuevo en estado de prueba, renderizar con el puente existente y comprobar que el render/GLB cambian, que la clave se aplica y que el T3 fuente no se toca. No cambiar el resultado principal del usuario salvo que se decida.
  - MD-7: no atribuir a los nuevos sliders una correspondencia con imágenes que aún no existe. Son controles manuales reales del modelo; los forward/optimizador siguen cubriendo sus14 claves actuales. Ningún gate se desbloquea.
  - MD-8: compilar app, selftest, previews de las páginas nuevas, actualizar UI/estado/reporte. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se ejecutaron mediciones nuevas.
  Se exige8/8 técnicos; fallo crítico: slider sin efecto real en la malla o que rompa el estado existente.
- **Prueba en la app nativa:** previews de Tamaño; prueba real del puente por CLI sobre estado de prueba. CUA quedó inoperativo tras el fallo del helper en la pasada anterior; si no se recupera, se declara la prueba nativa de arrastre como pendiente.
- **Método de medición de precisión:** verificación de nombres/valores contra shape keys reales de T3 en Blender; cambio de render/GLB en prueba aislada. No es validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: sliders sin respaldo en shape keys o sin cambio aplicado.
- **Herramientas existentes que reutilizo:** `blender_t3_editor_apply.py` (sin cambios, ya acepta cualquier shape key del estado), `screens_modules.c`, `trazo_aplicar_propuesta_resultado.py`, `trazo_laboratorio_acciones.py aplicar`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** más controles reales del cuerpo T3 editables desde la app; mismo puente de render/export.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> ahora conecta mas modificadores al modelo con sus sliders

## Inventario de shape keys T3 (82 en total)

- 1 `Basis`: no es slider.
- 42 claves internas `$md-…`: combinaciones de detalle/rostro con nombres codificados; no se exponen como sliders sin semántica interpretada y verificada.
- 39 claves anatómicas con nombre: 14 ya conectadas + 25 nuevas.
- Nuevas (25): `stomach-tone-incr`, `torso-scale-vert-incr`, `breast-trans-down`, `buttocks-volume-incr`, `measure-knee-circ-decr`; `l/r-upperleg-scale-horiz-incr`, `l/r-upperleg-scale-depth-incr`, `l/r-lowerleg-scale-horiz-incr`, `l/r-lowerleg-scale-depth-incr`, `l/r-upperleg-muscle-incr`, `l/r-lowerleg-muscle-incr`; `torso-muscle-pectoral-incr`, `torso-muscle-dorsi-incr`, `l/r-upperarm-muscle-incr`; `head-scale-horiz-incr`, `head-scale-vert-incr`, `mouth-lowerlip-volume-incr`, `eyebrows-angle-up`.
- Todas existen en T3 con rango real0..1 y valores base registrados en la pasada.

## Plan de cambio

1. Añadir las25 definiciones reales a `SIZE_PARAMS` y organizar cuatro páginas.
2. Refactorizar Tamaño para dibujar por página, conservando el estado y los botones existentes.
3. Hacer que el aplicador de propuesta preserve las claves extra manuales.
4. Compilar, revisar previews y ejecutar una prueba real con shape key nueva mediante el mismo puente.

## Verificación

- [x] MD-1: inventario real de T3 en Blender (`build/t3_shape_keys.json`): **82 shape keys** = Basis1 +42 internas `$md-…` +39 claves anatómicas con nombre. No se inventó ningún modificador.
- [x] MD-2: `SIZE_MORPH_COUNT=39` en `screens_modules.c`; se añadieron25 entradas a `SIZE_PARAMS` con nombre legible y valor base real. Verificación automática de código contra las claves reales:39/39 existen,39 únicas,25 nuevas y diferencia de base≤1e-4. Se excluyen Basis y42 internas por no tener etiqueta semántica verificada.
- [x] MD-3: todos los sliders usan rango0–1 y `size_slider` compartido; editan `g_size_values`, marcan `g_size_dirty`, guardan por `size_save_state` en `EDITOR_TAMANO_STATE.json` y «Guardar cambio» conserva el enlace existente a `aplicar`. «Base T3» llama a `size_reset_base` para las39. Prueba real de guardado con `preview.exe modules_tamano_s0b_save`: escribió **39 morphs**, incluyó las nuevas claves (p.ej. `eyebrows-angle-up`) y `Pantorrilla +=0.70`; luego se restauró byte a byte el estado principal y se comprobó hash.
- [x] MD-4: Tamaño tiene cuatro botones de página: **Básicos (14)**, **Piernas y glúteos**, **Tronco y busto**, **Brazos y cabeza**. Previews finales revisados: `docs/media/ui/20261224_modules_tamano_nuevos.png`, `20261224_modules_tamano_piernas_nuevos.png`, `20261224_modules_tamano_tronco_nuevos.png`, `20261224_modules_tamano_cabeza_nuevos.png`; no hay solapes ni recortes. La advertencia visible dice que valores altos de los nuevos controles pueden producir artefactos.
- [x] MD-5: compatibilidad probada. El estado principal de la propuesta (14 claves) se muestra con Muslo +=0.50 y las25 nuevas en sus bases reales. El aplicador `trazo_aplicar_propuesta_resultado.py` actualizado preserva claves extra; se ejecutó de nuevo con un estado de39 claves y el resultado conservó las25 nuevas en base (`all_new_at_base=true`, `preserved_count=25`) mientras reemplazaba sólo las14 de imagen. Estado principal actual SHA `260c18e4…52e5`, **39 claves**, `source.type=propuesta_imagen`; `APLICACION_PROPUESTA_RESULTADO.json` SHA `c6ce4757…5a26`: `PROPUESTA_APLICADA_Y_RENDERIZADA_NO_APROBADA`, `changed_count=13` respecto a T3 base, `claves_manuales_preservadas=25`, inicio02:41:44 fin02:42:11 UTC. Aplicar una propuesta no borra los ajustes manuales de los nuevos controles.
- [x] MD-6: prueba real del puente en carpeta aislada `build/prueba_mas_modificadores/` con `ESTADO_PRUEBA.json` (39 claves). Se cambiaron tres modificadores nuevos: `torso-scale-vert-incr` 0.20→0.65, `l-upperleg-muscle-incr` 0.20→0.65 y `eyebrows-angle-up` 0.16→0.50. Blender ejecutó `blender_t3_editor_apply.py` sin cambios: salida0, `state.morph_count=39`, `changed_count=16` (13 cambios ya presentes de la propuesta frente a la fuente + las3 nuevos), los tres aparecen en `applied.changed_morphs` con antes/solicitado/delta y `morphs_unchanged_from_requested=true`; estructura reabierta82 shape keys/163 huesos/1 UV; GLB reimport OK; T3 fuente `unchanged=true`; render antes/después cambió. Manifiesto `build/prueba_mas_modificadores/MANIFIESTO_PRUEBA.json`; imágenes `antes.png` y `despues.png`. La prueba usó dosis altas como estrés: el render mostró artefactos visibles en cejas/ojos y recorte de cabeza, así que **estar conectados no implica que sean estéticamente seguros**; el resultado principal no fue modificado por esta prueba y las25 nuevas quedan en base.
- [x] MD-7: límites declarados en UI y reporte: los25 nuevos son controles manuales reales de la malla; no tienen todavía objetivo/forward desde imagen ni validación de rango estético. Los forwards y el optimizador siguen usando las14 claves anteriores. Ninguna clave nueva desbloquea aprobación.
- [x] MD-8: app final `dist/AvatarTrainingSuite.exe` SHA `cb7068f2f1e2757db28c3ff2abdf6757590f80cb57f13a3fe22bab1a2234a0ec`; selftest **OK,54 fotogramas**; `screens_modules.c` SHA `32d68d11…1bb4`, `screens.h` SHA `13bededa…909f`. El preview host no carga PNG (limitación del host), pero el puente Blender y el manejador Win32 ya validados cargan el render en la app. No hubo clic CUA de arrastre en esta pasada porque el helper nativo quedó inoperativo en la pasada anterior; la persistencia y la aplicación real se probaron por preview y Blender. Informe automático tras la aplicación:43 etapas, hashesOK; export actualizado `2026-12-25T02:42:18Z`, PNG SHA `6aed590e…34fb`, GLB SHA `6e1b22ac…184a`, coincide con estado actual. T3 fuente SHA `d2d1d05d…f3e6`; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; ninguna medición nueva.

## Resultado y decisión

- **Porcentaje de éxito verificado:**8/8 técnicos =100%.
- **Entregado:** editor con **39 modificadores reales T3**: los14 que ya existían y25 nuevos, en cuatro páginas. Todos se guardan y llegan a Blender; la propuesta de imagen sólo gobierna sus14 claves y ahora preserva los25 controles manuales adicionales. La prueba real con tres nuevos modificadores confirmó cambios de malla/render y persistencia; también mostró que valores altos en cejas/tronco pueden causar artefactos, por lo que se muestran como manuales experimentales y el resultado principal los mantiene en su base.
- **Pendiente:** validar visualmente dosis y combinaciones de los25 nuevos; no hay aún estimación desde imagen para ellos. La prueba de arrastre CUA en la app final sigue pendiente por el fallo del helper del entorno.

## Registro de alcance

- Capa `PRODUCTO`: ampliación del editor manual de cuerpo T3; no validación ni aprobación del activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
