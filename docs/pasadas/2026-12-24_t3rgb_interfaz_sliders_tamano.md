# Reporte de pasada — 2026-12-24 — T3-RGB: interfaz nativa de sliders de tamaño y forma

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; construir la primera interfaz nativa de edición de tamaño/forma para personajes,según la regla EDIT de estimación como propuesta y aplicación parcial.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Entonces construye la interfaz de sliders.»
- **Entrega verificable:** octava pestaña **Tamaño** en Módulos de `AvatarTrainingSuite`:escala global uniforme y sliders de morphs corporales T3 seleccionados;lectura/escritura de estado local;botones Guardar cambio/Base T3/S0b sintético;preview nativo `build/preview/modules_tamano.png`. Estado en `docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json`;script de prueba `tools/trazo_editor_tamano_smoke.py` (si procede);validación `t3_rgb_v2/editor_tamano/VALIDACION_EDITUI.json`.
- **Prueba de aceptación (EDUI-1–EDUI-6):**
  - EDUI-1: añadir pestaña Tamaño (índice7) al hub Módulos;8pestañas visiblesapropiadas;preview nativo `modules_tamano`.
  - EDUI-2: **Escala global** uniforme (0.80–1.20,base1.0) separada de morphs locales. Sliders de morphs T3:consultar valores base reales para al menos calf incr/decr,thigh incr/decr,waist incr/decr,hips incr,hip-scale horiz/depth;rangos[0,1],etiquetas humanas y valores numéricos visibles.
  - EDUI-3: editar cualquier slider actualiza el estado en memoria;botón **Guardar cambio** escribe JSON local con valores,mode personalizado/base,nota de no aplicado aún;al reabrir/rerender se cargan los valores guardados.
  - EDUI-4: botón **Base T3** restablece valores iniciales de T3;botón **S0b sintético** aplica sólo el ejemplo conocido `measure-calf-circ-incr=0.7` (marcado sintético/no T3 real) para verificación práctica de override;no se aplica a malla.
  - EDUI-5: estado muestra si hay cambios respecto a base y aclara que guardar aún no modifica el GLB/malla en vivo (la aplicación/render es paso siguiente);ninguna medida en cm ni morph aplicada a T3.
  - EDUI-6: compilar app/preview;test_core sigue OK;verificar por preview que valores y controles aparecen;si es posible,probar persistencia cargando un valor de prueba y restaurando base;no declarar clic real CUA si no se hizo. T3/source intacto;`measurement_fit=false`.
  Se exige6/6 de ejecución. El render/export conectado a los sliders será pasada posterior.
- **Prueba en la app nativa:** captura/render con el mismo `app_render_screen` del preview y compilación;prueba de clic real CUA se intenta/reporta aparte.
- **Método de medición de precisión:** no aplica;interfaz/estado.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** shell/widgets `wg_slider`,UI Módulos,`CharacterSpec3D` como precedente,estado JSON/editor. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] EDUI-1: añadida octava pestaña **Tamaño** en Módulos;preview `modules_tamano` renderiza1280×860. PASS.
- [x] EDUI-2: **Escala global**0,80–1,20 + **10 morphs** locales(0–1):pantorrilla±,muslo±,cintura±,cadera+,cadera ancho/profundidad,hombros−;valores base reales T3 visibles. PASS.
- [x] EDUI-3: sliders modifican estado en memoria;Guardar cambio escribe JSON local con modo personalizado/base y `applied_to_mesh:false`. Se probó con escenario nativo S0b:guardó `measure-calf-circ-incr=0.70`,modo personalizado;un proceso nuevo recargó la pantalla mostrando0,70 y PERSONALIZADO. PASS de persistencia vía funciones nativas;no hubo arrastre de ratón.
- [x] EDUI-4: botones Base T3(restablece baseline) y Cargar S0b sintético(aplica sólo pantorrilla +0,70) implementados;estado restaurado a base tras la prueba. PASS.
- [x] EDUI-5: la UI muestra BASE T3/PERSONALIZADO,avisa que guardar no aplica aún a malla/GLB,y no presenta cm ni morph real aplicado. PASS.
- [x] EDUI-6: app/preview compilan;test_core **65/65**;preview base y personalizado revisados;T3 fuente intacto. Clic real CUA pendiente y declarado. PASS de ejecución.

### Evidencia

- Captura base:[modules_tamano.png](../../build/preview/modules_tamano.png) · copia `docs/media/ui/20261224_tamano_base_sliders.png`.
- Captura personalizada S0b:`docs/media/ui/20261224_tamano_s0b_personalizado.png`.
- Captura recargada:`docs/media/ui/20261224_tamano_s0b_recargado.png`.
- Estado base: `t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json`,modo base,global_scale1.0.
- Estado guardado de prueba: `docs/media/ui/20261224_EDITOR_TAMANO_STATE.personalizado.json`,modo personalizado,pantorrilla incr0.70,applied_to_mesh false.
- Validación:`t3_rgb_v2/editor_tamano/VALIDACION_EDITUI.json` → **6/6**.
- Binario nuevo instalado: `dist/AvatarTrainingSuite.exe`,725419 bytes,SHA-256 `f233c3b5…`;respaldo anterior en `build/AvatarTrainingSuite_pre_tamano_20261224.exe`.
- Informe local actualizado a40 etapas;40/40 hashes y validaciones consistentes.

## Resultado
- **EDUI PASA6/6 de ejecución.** La app nativa ya ofrece sliders reales de tamaño/forma con guardado local,reset a T3 base y carga del ejemplo sintético S0b. Es una interfaz de intención editable; **todavía no aplica los morphs a la malla/GLB ni genera un render actualizado**. La conexión sliders→copia T3→render/exportar es el siguiente paso natural. T3 fuente y gates intactos;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
