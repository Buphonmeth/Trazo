# Reporte de pasada — 2026-12-21 — Anotaciones individuales de vértices de la malla topológica

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / medición estandarizada de referencias.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero que cada punto donde conectan los triángulos tenga una anotación/identificador estable para poder llevar control preciso de la malla y corroborar los resultados. Si no estaba, hay que incluirlo y agregarlo al protocolo.»
- **Entrega verificable:** plan de malla v3.1 con identificación de vértices; `tools/trazo_wireframe_mesh.py` ampliado para asignar **IDs estables V00001… por panel** ordenados por (y,x), guardar IDs en NPZ, y exportar por panel `*_vertex_annotations.csv` con coordenadas px/normalizadas, fuente, componente, valencia, borde, aristas/triángulos incidentes y vecinos; validación de anotaciones (una fila por vértice, IDs únicos, referencias existentes); agregado/DB/review actualizados; protocolo §20.6 y AGENTS.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 plan v3.1 define ID estable, orden, campos mínimos y correspondencia con NPZ/CSV;
  C2 cada vértice de la malla tiene exactamente una anotación con ID único y coordenadas; todos los vértices están referenciados por al menos un triángulo;
  C3 cada anotación contiene aristas y triángulos incidentes correctos, vecinos, valencia, borde y componente; referencias verificadas contra los arrays de la malla;
  C4 `--all` genera 16 tablas de anotaciones y actualiza agregado/DB/review; 0 errores;
  C5 conteos topológicos siguen iguales (v3.1 no cambia triangulación; solo IDs/orden/anotaciones) y checks PASS;
  C6 protocolo §20.6 + AGENTS documentan estas anotaciones como obligatorias para corroborar resultados; no se inventan puntos ni se validan R1–R6/R7;
  C7 check_scope, tests/selftest; measurement_fit false, R7 0, T8 bloqueado.
  Éxito alto ≥90 % (7/7).
- **Prueba en la app nativa:** worker del botón único se reejecuta y TrazoReview muestra las anotaciones; no se requiere UI nueva; ratón real pendiente por CUA.
- **Método de medición de precisión:** la malla v3.1 conserva el plan v3 de triángulación; añade IDs determinísticos y anotaciones por vértice derivadas de los arrays reales (no valores estimados). Se audita integridad y correspondencia anotación↔NPZ. Sin Internet.
- **Medidas de la base:** base bloqueada por `measurement_fit=false`; R1–R6 no validados; R7 0 aplicadas. Las anotaciones no validan la base por sí solas.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Los vértices provienen de los mismos paneles ya admitidos de todas las referencias; no se modifica la malla ni R7.
- **Integración en el generador (obligatoria):** anotaciones en `docs/references/wireframe_mesh/` enlazadas en DB/review, para control preciso y correcciones.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`ANOTACIONES_VERTICES_V31 / 7 de 7` — 16 tablas CSV, 114 944 filas==vértices, IDs V/E/T e incidencias validadas; integrado en DB/review; no validación R1–R6/R7.

## Pedido literal

> «a esa malla le pusiste anotaciones a cada punto donde conectan los triangulos para poder llevar un control preciso? si no lo hiciste es necesario incluirlo y agregar al protocolo esas anotaciones para poder corroborar los resultados»

## Cambio único

- IDs y tabla de anotaciones por vértice en la malla topológica v3.1; sin cambiar la geometría de la triangulación. No se modifica la malla base ni se desbloquea el gate.

## Resultado

## Resultado

- **C1** true: `WIREFRAME_MESH_PLAN.json` v3.1, SHA-256 `626fb4e5…`; define IDs `V%05d` por panel ordenados por (y,x redondeados), `E%05d`, `T%05d`, 13 campos CSV, arrays NPZ `vertex_ids/edge_ids/triangle_ids/vertex_is_boundary`, reglas y validaciones; v3.1 no cambia triangulación v3.0.
- **C2** true: **114 944 filas CSV == 114 944 vértices** en los 16 paneles; IDs únicos; lectura independiente de los 16 CSV: 114 944 filas, 0 filas básicamente inválidas, cada una con `incident_triangles` no vacío. Azul: 5 179 filas==5 179 vértices; todos con ≥1 triángulo.
- **C3** true: azul `V00001`=(166,0), normalizado (1.21853,0), borde, componente 12, valencia 2, aristas E00001|E00002, triángulo T00013, vecinos V00002|V00066. Validaciones: incidencias de triángulos suman **25 023 == 3×8 341**, incidencias de aristas **27 212 == 2×13 606**; cada triangular/edge/neighbor referenciado existe en NPZ. Todos los CSV tienen columnas x_px,y_px,x_norm,y_norm,source,component,valence,is_boundary,boundary_edges,incident_edges,incident_triangles,neighbor_vertices.
- **C4** true: `--all` generó **16/16 paneles, 0 errores**, 16 CSV `*_vertex_annotations.csv` + NPZ/JSON/PNG; `annotation_validation_all_pass=true`; `REFERENCE_DB.json` guarda `plan_version 3.1`, `total_annotation_rows 114944`, `annotation_files 16`, `annotation_validation_all_pass true`; TrazoReview sección malla topológica tiene columna “Anotaciones” con enlace CSV por panel y “Anno. válida: sí” (9 560 027 bytes).
- **C5** true: topología v3.1 igual a v3.0: **114 944 vértices, 177 642 triángulos, 294 140 aristas**, checks PASS, 0 no-manifold; la fila/orden no cambia geometría. Plan v3.1 SHA nuevo registrado en todos los paneles.
- **C6** true: protocolo §20.6 y AGENTS documentan las anotaciones como obligatorias para corroborar resultados: citar panel+plan+vertex_id, no mezclar IDs entre planes ni inventar correspondencias; campos, validación y uso. Las anotaciones no son anatomía interna/3D ni validan R1–R6/R7. No se inventan vértices.
- **C7** true: `check_scope` PASA; worker completo exit0; scripts compilan; no se modificaron mallas/GLB/R7; `measurement_fit` sigue false, bloquean `r7_marks`+`measurement_fit`; R7 0 aplicadas; T8 bloqueado. La app no cambió C: usa el worker actualizado. Ratón real pendiente por CUA.
- **Resultado 7/7 = 100 %**. **Sí había topología e índices internos, pero faltaba la anotación individual explícita por vértice; ya está** en 16 CSV, NPZ y TrazoReview, con pruebas de integridad y protocolo §20.6.
