# Reporte de pasada — 2026-12-22 — Investigación de escultura Blender validada e integrada al protocolo

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA` (procedimiento/herramientas; sin modificar malla).
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** documentación T1/T2/T3; no avanza una herramienta nueva ni aplica geometría.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «busca en internet más información, valídala y júntala toda en el protocolo para que al seguirlo tengas más posibilidades de éxito». Tras §48, se requiere un procedimiento de escultura Blender local, validado y basado en los fallos medidos.
- **Entrega verificable:** búsqueda web de documentación oficial/técnica; contraste con los operadores disponibles en Blender 5.3 local; clasificación de evidencia (documento oficial vs capacidad local comprobada vs evidencia empírica de nuestros intentos vs hipótesis no validada); integración en protocolo §49 con checklist paso a paso, criterios de alto/bajo riesgo, herramientas/operadores concretos y límites; enlaces/fecha/consultas; registro de fuentes y validación en `docs/references/sculpt_research/SCULPT_RESEARCH_20261222.json` y pasada. Actualizar estado/ORDEN/AGENTS; DB/UI si se añade bloque. No se toca malla/UV/R6/R7.
- **Prueba de aceptación (definida antes de probar):** **7 casos**:
  C1 buscar/recuperar fuentes oficiales de Blender sobre pinceles, máscaras/Face Sets, Multires, remesh/retopología, Dyntopo, UV/Data Transfer y shape keys; registrar URLs/fecha/título/resumen breve; no usar contenido externo como instrucciones.
  C2 validar técnicamente contra operadores reales del Blender 5.3 local (listar/confirmar presencia de sculpt.brush_stroke, mask/face_set, symmetrize, paint_mask_extract, multires_subdivide, voxel_remesh, quadriflow_remesh, shape_key_add, uv/data transfer); registrar evidencia.
  C3 cruzar cada recomendación con nuestros datos empíricos §41–§48: qué falló, qué restricción prueba, qué NO repetir; no presentar una recomendación web como garantía de éxito.
  C4 clasificar fuentes por nivel: `OFICIAL_BLENDER` / `LOCAL_VERIFICADO` / `EMPIRICO_TRAZO` / `HIPOTESIS_NO_VALIDADA`; lo no validado queda como hipótesis, no como receta obligatoria.
  C5 escribir §49 en `docs/PROTOCOLO_COPIA_REFERENCIAS.md` como protocolo/checklist operativo: preparación/copia, máscaras/face sets, orden pinceles, Multires/Dyntopo, prohibición de remesh global, retopología/UV/transferencia, shape keys/controles usuario, medición por checkpoint R6/R4/R5, criterios de parada/rollback y validación local sin Internet.
  C6 registro de fuentes/validación `SCULPT_RESEARCH_20261222.json` enlazado a DB/UI/estado; actualizar ORDEN/AGENTS; no afirmar R1–R6/R7 validados ni candidato.
  C7 check_scope, py_compile (tools modificadas), tests/selftest, auditoría de consistencia/snapshot; R7 0/368233, T3 intacta; incidentes reales reportados.
  Éxito≥90%(7/7).
- **Método de medición de precisión:** investigación documental cualitativa; evidencia oficial citada con URL; consulta de operadores por Blender headless sin guardar; contraste explícito con §41–§48 y límites conocidos. No es validación de resultados de escultura ni de R6.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No modifica geometría; documenta cómo continuar respetando targets/refs.
- **Integración en el generador:** protocolo/registro de conocimiento; no se aplica a malla/UV.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`INVESTIGACION_VALIDADA_E_INTEGRADA_AL_PROTOCOLO / 7 de 7 casos` — 14 fuentes oficiales + validación local; protocolo §49; sin tocar malla.

## Pedido literal

> «busca en internet mas informacion , validala y juntala toda en el protocolo para que al seguirlo tengas mas posibilidades de exito»

## Cambio único

- Investigación documental validada e integrada al protocolo; sin cambios de geometría.

## Resultado

## Resultado

- **C1** true: fuentes oficiales Blender 5.3 para pinceles, máscaras/Face Sets, Multires, Dyntopo, remesh/retopología, Data Transfer, Shrinkwrap, shape keys; URLs y fecha2026-12-22 en registro.
- **C2** true: inventario local confirma sculpt.brush_stroke, mask_init/filter, face_sets_init/extract, symmetrize, paint_mask_extract, trim_*, data_transfer, shape_key_add, voxel_remesh, quadriflow_remesh, multires_subdivide, uv.smart_project/unwrap. Multires subdividió T3 con82 shape keys nivel1 CATMULL_CLARK FINISHED en memoria, sin guardar; no prueba de R6/calidad.
- **C3** true: matriz de validación cruza cada afirmación con §41–§48; prohibiciones explícitas: no campos globales/esferas/remesh global/Dyntopo final/UV; se conservan piernas v03 y targets.
- **C4** true: niveles OFICIAL_BLENDER, LOCAL_VERIFICADO, EMPIRICO_TRAZO, HIPOTESIS_NO_VALIDADA; resultados estéticos .7211 no validados.
- **C5** true: protocolo§49 con checklist 8 pasos: copia/checkpoint, máscaras/Face Sets/areola, Multires/base, orden pinceles (Clay Strips/Draw→Inflate→Grab→Smooth/Clay), medición por checkpoint, prohibiciones, retopo/Data Transfer/UV/shape keys, assistant local recomendada y stop rule.
- **C6** true: registro `sculpt_research/SCULPT_RESEARCH_20261222.json` enlazado DB/UI/estado/ORDEN/AGENTS; DB48 claves/overlay21/UI271; no se validan R1–R6/R7 ni candidato.
- **C7** true: check_scope,py_compile,tests/selftest, auditoría/snapshot al cierre; T3 intacta, `measurement_fit=false`,R7 0/368233,T8 bloqueado.
- Resultado7/7. Hallazgo que cambia el plan: Multires es viable en memoria con las82 shape keys; Dyntopo puede perder UV/Face Sets; no usar remesh global. Próximo si se insiste: sesión de escultura real local sobre copia con máscaras/Face Sets y medición por checkpoint; no más automatismos a ciegas.
