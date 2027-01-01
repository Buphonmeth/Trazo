# Reporte de pasada — 2026-12-24 — T3-RGB: primer resultado visible y editable en la app

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; resultado visible del cuerpo editable, no una nueva medición.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo a la entrega del personaje editable; primer resultado acotado al cuerpo base T3.
- **Historia de usuario / objetivo:** «comienza» tras acordar que se necesitan resultados visibles y no más herramientas de medición, informes o copias de laboratorio.
- **Entrega verificable:** pestaña **Resultado** dentro de Módulos, con render real embebido del candidato editable, control rápido de proporción, guardar→render automático, exportación GLB+PNG a carpeta estable y persistencia al reabrir.
- **Prueba de aceptación (RES-1–RES-8):**
  - RES-1: sustituir la pestaña de calibración-investigación por **Resultado** (misma posición de pestaña), mostrando dentro de la app el render frontal real `after_custom_front.png`, no sólo una ruta o un informe.
  - RES-2: ofrecer un control de proporción en la misma pestaña que edite el estado existente (por ejemplo Muslo +); Guardar debe usar el mismo `EDITOR_TAMANO_STATE.json` y lanzar en segundo plano el `aplicar` ya existente, sin tocar T3 fuente.
  - RES-3: cuando el render termina, la imagen embebida se recarga automáticamente si cambia el archivo, sin reiniciar la app.
  - RES-4: añadir exportación explícita del resultado a `exports/resultado_t3/` con GLB, PNG y manifiesto de hashes; el export es para revisar, no aprobado.
  - RES-5: cerrar y reabrir la app debe conservar la proporción guardada y el render. El estado de resultado debe ser visible y persistente.
  - RES-6: probar con CUA real el recorrido abrir→Resultado→cambiar Muslo+ de0,35 a0,70→Guardar→esperar render→ver imagen actualizada→Exportar→cerrar→reabrir y comprobar0,70 + render persistente.
  - RES-7: comprobar que el render después difiere del anterior, que el manifiesto de aplicar registra el cambio y reimporta GLB con estructura esperada; no declarar aprobación ni calidad anatómica.
  - RES-8: compilar app, selftest, capturas; T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233. Ninguna medición nueva.
  Se exige8/8 técnicos; si el render o export fallan, se informa el punto exacto y no se presenta como resultado terminado.
- **Prueba en la app nativa:** CUA real sobre la app recompilada; revisión visual de capturas y archivos persistidos.
- **Método de medición de precisión:** no se mide precisión nueva; se comprueba que existe cambio de render/estado/export y que los archivos son legibles. No valida anatomía ni producto completo.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: no ver el cambio dentro de la app o perder el estado al reabrir.
- **Herramientas existentes que reutilizo:** `EDITOR_TAMANO_STATE.json`, `trazo_laboratorio_acciones.py aplicar`, `blender_t3_editor_apply.py` (sin cambios), render `after_custom_front.png`, candidato y GLB actuales, `trazo_ui_status.py`, `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** primer recorrido de resultado visible → proporción → render → exportación → reapertura; las mediciones no son la entrega.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> comienza

## Plan de cambio

1. Sustituir la pestaña Calibración (investigación ya retirada de botones) por Resultado.
2. Cargar y dibujar el render real dentro de la ventana, con recarga por cambio de archivo.
3. Añadir slider rápido Muslo + y Guardar→aplicar compartido con Tamaño.
4. Añadir exportación explícita GLB+PNG con manifiesto a `exports/resultado_t3/`.
5. Compilar y probar el recorrido real con CUA, incluyendo cierre y reapertura.

## Verificación

- [x] RES-1: la pestaña **Resultado** sustituye en la misma posición a la antigua Calibración; también se corrigió la tarjeta del Resumen. Captura nativa `docs/media/ui/20261224_resultado_antes_nativo.png` (SHA `5ef0f5ac…cc41`): el render frontal real se ve embebido dentro de la app.
- [x] RES-2: slider real **Muslo +** arrastrado con CUA de0,35 a **0,69** (el redondeo de píxel dio0,69). Al pulsar **Guardar y actualizar**, `EDITOR_TAMANO_STATE.json` pasó a `mode=personalizado`, `measure-thigh-circ-incr=0.690000`, SHA `86dc27df…8898`. El mismo helper de guardado se usa en Tamaño; T3 fuente conserva SHA `d2d1d05d…f3e6`.
- [x] RES-3: el render automático terminó en~32 s; la imagen embebida cambió sola de hash `685e6e3d…5bee` a `097160d9…0c62` y la captura `docs/media/ui/20261224_resultado_render_actualizado.png` muestra el nuevo render junto a «Último render: measure-thigh-circ-incr=0.690» y reapertura/GLB OK. La vista recarga por cambio de archivo; en el build final además actualiza el mensaje a «Resultado actualizado y visible» (compilado/selftest; no se hizo una segunda edición de prueba).
- [x] RES-4: clic real en **Exportar GLB + PNG**. `exports/resultado_t3/` contiene `trazo_resultado_t3.glb` (21 899 552 bytes, SHA `12b900af…7da`), `trazo_resultado_t3.png` (1 080 459 bytes, SHA `097160d9…0c62`) y `EXPORT_RESULTADO_T3.json`; estado `RESULTADO_EXPORTADO_PARA_REVISION_NO_APROBADO`. El PNG/GLB exportados coinciden con el render y candidato actuales. 
- [x] RES-5: se cerró la app y se abrió de nuevo el build final (`e8f4784c…9d74`); la captura `docs/media/ui/20261224_resultado_reabierto.png` (SHA `161010a0…b569`) muestra **Muslo + 0,69**, «Estado cargado: 1 cambio(s) respecto a T3 base», render actualizado, reapertura del blend OK, GLB reimportado OK y «Exportación para revisión: realizada · exports/resultado_t3».
- [x] RES-6: recorrido CUA real completado: abrir→Módulos→Resultado→arrastrar Muslo+→Guardar→render→ver cambio→Exportar→cerrar→reabrir→comprobar. El estado final persiste en `EDITOR_TAMANO_STATE.json` y la ventana de prueba se cerró.
- [x] RES-7: manifiesto de aplicar `2026-12-25T02:02:49Z`: `changed_count=1`, `measure-thigh-circ-incr` antes0,35→solicitado0,69 (Δ0,34), `renders.changed=true`, GLB reimport OK, `reopen_error=null`. El render base `before_front.png` SHA `d9425882…0721` frente al nuevo `after_custom_front.png` SHA `097160d9…0c62`: 64 483 píxeles distintos (~5,97 %), diferencia media absoluta0,225 y máxima109/255. El GLB pasó de SHA `c6d1847d…8c5d` a `12b900af…7da`. Evidencia estructurada: `docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/RESULTADO_VISIBLE_PRUEBA.json`, SHA `e05f56c2…7bbf`.
- [x] RES-8: app final `dist/AvatarTrainingSuite.exe` SHA `e8f4784c5ebab687d94109825bb2e15fa83cfec03292a793df3ce3a451d09d74`; selftest **OK, 54 fotogramas**. Se corrigieron dos defectos encontrados en la prueba: (a) el informe local fallaba porque exigía el hash de un estado histórico de sliders ya mutable; se retiró esa etapa obsoleta y el informe regenerado da43 etapas, hashes OK, consistencia OK, `measurement_fit=false`; (b) el estado publicaba `changed_morphs` como diccionarios y el render no actualizaba el texto de espera; ambos corregidos. No se hicieron mediciones nuevas; T3 NO APROBADO, R1–R6 no validados, R7 0/368233. Estado del laboratorio tras la reapertura: `simetria TERMINADO_OK`, mantenimiento automático OK.

## Resultado y decisión

- **Porcentaje de éxito medido:** 8/8 técnicos =100%.
- **Resultado entregado:** primer resultado visible del cuerpo T3 en la app: ver → cambiar Muslo + 0,35→0,69 → renderizar → exportar → reabrir conservando el cambio. Está en `docs/media/ui/20261224_resultado_reabierto.png` y `exports/resultado_t3/`.
- **Límites:** es el cuerpo base de desarrollo **sin ropa ni acabado final**, no el MVP completo; no existe validación anatómica ni aprobación del activo. Las mediciones quedaron fuera de esta pasada.

## Registro de alcance

- Capa `PRODUCTO`: entrega visible del cuerpo editable T3, aún sin ropa ni acabado final; no elude las puertas de aprobación ni declara validación.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
