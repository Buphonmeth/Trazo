# Reporte de pasada — 2026-12-22 — anotaciones de triángulos reales de T3 proyectados a cámara fija

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 referencias/medición anatómica; soporte de adaptación de base.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «entonces hazlo, sigue el protocolo y genera las anotaciones». Generar por primera vez anotaciones de la malla 3D real de T3 (triángulos originales, no nueva malla2D) proyectada a la cámara del render, para poder observar y medir deformación por triángulo. Dejar explícito que aún no está emparejada con foto04 hasta resolver pose/cámara.
- **Entrega verificable:** `tools/blender_t3_triangle_annotations.py` abre checkpoint008 en solo lectura, evalúa la malla renderizada, usa cámara fija del medidor y guarda bajo `docs/references/t3_triangle_annotations/checkpoint_008_front/` CSV de vértices y triángulos, NPZ, JSON de contrato/recuentos y overlay PNG sobre el render; `tools/trazo_triangle_overlay.py` produce el overlay. Incluye `source_sha256`, cámara, resolución, IDs `TV…/TT…`, recuento/finitud, validación de filas. No guarda ni modifica el blend.
- **Prueba de aceptación (6 casos):** C1 puerta PASA y protocolo §65/§66 aplicados. C2 salida derivada de los triángulos reales de la malla evaluada de T3 (13.380 vértices; conteo de triángulos registrado), no de Delaunay2D de foto. C3 CSV/NPZ coherentes: filas únicas, IDs de triángulo existen en vértices, coordenadas/depth finitos; pixel en frame; área no degenerada. C4 cámara/resolución/`source_sha` registrados y blend no cambiado. C5 overlay real revisado y estado de emparejamiento con referencia = NO_EMPAREJADO / sin correspondencias inventadas; no se declara adaptación lograda. C6 docs/estado/audit/snapshot/tests y gates intactos.
- **Método de medición de precisión:** proyección exacta `world_to_camera_view` con la cámara del medidor: `Camara`, loc (0,−5.092,.779), centro (0,0,.779), resolución 900×1200; vértices de malla evaluada con `evaluated_get().to_mesh()`; triangulación real con loop_triangles. Espacio: `IMAGE_2D_PROJECTED_FROM_T3_3D` con depth de cámara; no es una correspondencia con el panel04. No se cambia `measurement_fit`; R7 0/368233.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** entrega insumo por triángulo para el adaptador T3↔foto (observar deformación de lados/ángulos/área e inferir desplazamientos); no candidato ni producto.
- **Usa relieve/hull/marcas de las referencias o no:** no modifica malla ni aplica marcas; usa T3 checkpoint008 como objeto a anotar. R7 pendiente 0/368233.
- **Marcas 2D:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`ANOTACIONES_TRIANGULOS_REALES_T3_GENERADAS / VALIDADAS / FOTO04 PENDIENTE_DE_EMPAREJAR` — 6/6; sin cambio de geometría.

## Pedido literal

> «entonces hazlo, sigue el protocolo y genera las anotaciones»

## Cambio único

- Exportar anotaciones auditables de la triangulación real de T3 en su cámara fija, sin confundirlas con correspondencias a la foto de referencia.

## Resultado

## Resultado

- C1 PASA: puerta PASA; protocolo §65/§66, AGENTS, estado/ORDEN actualizados.
- C2 PASA: exportadas anotaciones de la malla evaluada real de T3 (no Delaunay de foto): 13.380 vértices `TV00001…`, 26.756 triángulos `TT00001…`; malla completa19.158 se conserva sin cambios y se anota la evaluada que renderiza.
- C3 PASA: CSV vértices13.380 y triángulos26.756; IDs únicos; índices de triángulo válidos; coords/depth finitos; todos en frame;16.308 front-facing no degenerados;0 área degenerada; `all_checks_pass=true`.
- C4 PASA: cámara `Camara` ORTHO, ortho_scale1.71479, loc(0,−5.092,.779), centro(0,.0,.779),900×1200; `source_sha256=59d51f…`, `source_unchanged_after=true`; no se guardó/modificó blend.
- C5 PASA: overlay real revisado (torso/areola/todo el cuerpo con triángulos de T3); `pairs_with_reference_yet=false`, referencia `NO_EMPAREJADO_REFERENCIA_POSE04`; no se inventan correspondencias ni se declara adaptación3D.
- C6 PASA: docs/estado actualizados; snapshot41 archivos; STATE_AUDIT PASS18/18; test_core65 OK; check_scope PASA. R6/R7 no validados,gates false; ventana no tocada.

