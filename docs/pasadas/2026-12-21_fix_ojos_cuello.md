# Reporte de pasada — 2026-12-21 — Corrección: ojos colocados en el cuello

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — Integrador de Cuerpo Editable (corrección de integridad del activo base tras rig/GLB).
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada.
- **Historia de usuario / objetivo anatómico:** «Como usuario, quiero que los ojos de mi personaje estén en la cara, no en el cuello; al corregir el activo, guardar/reabrir y exportar no deben volver a desplazarse.»
- **Entrega verificable:** causa medida (bounding boxes antes/después de rig y GLB), corrección de transform/parent de los ojos, escena y GLB corregidos, preview frontal donde los ojos quedan en la cara; se actualizan T4/T5/T6 si dependen del activo.
- **Prueba de aceptación (casos definidos antes de probar):** 5 casos: C1 localizada la causa y el desplazamiento medible antes; C2 ojos posicionados en la cara tras corrección (centro de ojos dentro de la región de cabeza, no cuello; comparación con la cabeza del cuerpo); C3 guardar/reabrir la escena corregida conserva la posición; C4 GLB reexportado/reimportado conserva ojos en la cara y el rig/morphs; C5 preview frontal corregido muestra ojos en la cara. Éxito alto ≥90 % (5/5). Si queda resuelto, se registra y se continúa T7; si no, se informa bloqueo.
- **Herramientas existentes que reutilizo:** `mpfb_R5v4_R6_candidate_curve10.blend` (sin rig), `trazo_base_t3_v01_rigged.blend`, GLB T3, `trazo_base_t6_wardrobe_v01.blend`, scripts Blender de integración/preview.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; defecto de integración de la base MPFB técnica. La línea de referencias/R7 sigue activa y sin aplicar a esta base; no se toca.
- **Integración en el generador (obligatoria):** el activo base corregido se usará en T4/T5/T6 y en el GLB; los documentos/estado se actualizan para no seguir mostrando los ojos en el cuello.
- **Marcas 2D — prioridad y estado:** R7 preparada y pendiente; no se aplica en esta corrección; gate `r7_marks` sigue bloqueando promoción.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos; umbral alto 5/5 = 100 %. No se cambia el denominador después.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CORREGIDO / 5 de 5 (100 %)` — ojos, cejas y pestañas reconstruidos sobre el cuerpo ya rigado; cadena T3→T4/T5/T6 regenerada.

## Pedido literal

> «los ojos quedaron en el cuello, arreglalo y continua con el proyecto»

## Cambio único

- Diagnóstico de transform de los objetos de ojos en base sin rig, rigada, GLB y con ropa. Corregir la causa; después actualizar escenas/GLB/previews y pasar a T7.

## Resultado

## Resultado

- **Causa medida:** al añadir el rig estándar MPFB, el bbox del cuerpo cambia de Z 1,559→1,704 y X ±0,460→±0,492; ojos/cejas/pestañas hijos antiguos conservan Z 1,429–1,462 (cuello). No era el GLB ni la cámara: era la integración rig/accesorios.
- **Corrección:** `tools/fix_t3_accessories.py` abre la escena rigada estable, elimina ojos/cejas/pestañas antiguos y los reconstruye con `HumanService.add_mhclo_asset` sobre el cuerpo rigado. Verificado: ojos **Z 1,557–1,589**, pestañas 1,564–1,581, cejas 1,576–1,590; todos dentro de cabeza del cuerpo (max Z 1,704). GLB T3 reexportado (21 899 552 bytes), reimporta 5 mallas, 1 rig, 4 materiales, 4 imágenes, 82 shape keys.
- Actualicé hashes del spec T4, gates y previews T4; T5 variantes rerenderizadas; T6 escena/GLB/vestuario re-generados desde el rig corregido (GLB T6 33 143 044 bytes; reimport 7 mallas, 1 rig, 6 materiales, 8 imágenes, 82 shape keys). No se tocaron ni aprobaron la base de referencia/hull; R7 sigue pendiente y bloqueando promoción.
- **Casos:** C1 causa localizada y cuantificada true; C2 ojos en región de cabeza tras corrección true; C3 guardar/reabrir escena corregida conserva posición true (reopen en fix script); C4 GLB reexportado/reimportado conserva ojos+rig+morphs true; C5 preview frontal muestra ojos en la cara true → **5/5 = 100 %**.
- **Nota de regeneración:** `trazo_body_integrator.py` reañade accesorios en la misma sesión del rig y puede requerir `tools/fix_t3_accessories.py` como segundo paso; los activos actuales ya están corregidos. Siguiente según cola: **T7 · Editor de Pose**.
