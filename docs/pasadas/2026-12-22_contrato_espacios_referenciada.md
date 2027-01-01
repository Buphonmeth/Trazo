# Reporte de pasada — 2026-12-22 — contrato de espacios de coordenadas y adaptación referenciada T3

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 (referencias, base anatómica y medición); soporte transversal al catálogo, sin abrir T8.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** usuario: «agrega lo que necesites para no volver a equivocarte al protocolo y continua con el protocolo actualizado». Corregir la confusión que negó TrazoWireMesh v3: sus 16 paneles son mallas trianguladas 2D anotadas (`vertices_xy`), no una malla 3D de referencia; T3 sí es 3D. Fijar contrato ejecutable y estado de adaptación usando los datos existentes, sin pedir otra malla ni deformar a ciegas.
- **Entrega verificable:** sección §65 del protocolo + regla AGENTS; `tools/trazo_coordinate_contract.py` que comprueba coordenadas de las 16 referencias y de T3, y emite `docs/references/reference_adaptation/REFERENCE_ADAPTATION_REGISTRY.json`; actualización estado/ORDEN/snapshot/audit; prueba de que el guard rechaza `vertices_xy` como si fuera malla 3D y acepta T3 3D. No se modifica geometría ni se declara adaptación 3D hecha.
- **Prueba de aceptación (6 casos definidos antes de probar):** C1 protocolo/AGENTS contienen regla inequívoca y enlace al contrato; C2 auditor de 16 paneles devuelve 16 `MESH_ANOTADA_2D` y los campos reales `vertices_xy/triangles/IDs`, sin `z`; C3 auditor de T3 detecta `x,y,z` (checkpoint008) y lo declara 3D; C4 prueba negativa: un objeto con solo `vertices_xy` NO pasa guardia como 3D; C5 registro `REFERENCE_ADAPTATION_REGISTRY.json` con estado de adaptación bloqueado por pose/cámara/correspondencias, siguiente acción concreta y sin deformación nueva; C6 overlay/snapshot/audit/tests y ventana intacta. Éxito 6/6; ninguna adaptación geométrica se aprueba en esta pasada.
- **Método de medición de precisión:** lectura directa de NPZ de los 16 paneles (`vertices_xy` shape/misfinite/hash; contar campos con z real); lectura de vértices de T3 checkpoint008 mediante Blender background con `mesh.vertices[e].co` xyz y conteos; no es medición R1–R6/R7. La salida es auditoría de coordenadas, no validación anatómica. R7 0/368233; measurement_fit=false.
- **Medidas de la base:** R1–R6 no validados; R7 0/368233; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** deja contrato consumible por los adaptadores futuros (declaración obligatoria de espacio 2D vs 3D antes de cualquier afirmación para no perder datos al mezclar proyecciones con superficie); no se integra candidato ni producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa las mallas anotadas existentes; no aplica marcas nuevas. Inventario R7 0/368233 aplicadas; pendientes todas; no es pasada de aplicación de marcas.
- **Marcas 2D:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONTRATO_COORDENADAS_APLICADO / 16 PANELES ANOTADOS 2D / T3 3D CONFIRMADA / ADAPTACION_3D_NO_INICIADA` — guard ejecutable y auditoría 17/17; sin deformación nueva.

## Pedido literal

> «entonces agrega lo que necesites para novolver a equivocarte al protocolo y continua con el protocolo actualizado»

## Cambio único

- Añadir frontera obligatoria 2D/3D al protocolo y un validador/report que la compruebe; continuar el camino de adaptación de T3 con las referencias anotadas sin falsas correspondencias 3D.

## Resultado

## Resultado

- C1 PASA: protocolo §65 añadido; regla dura §65 en AGENTS; estado/ORDEN actualizados.
- C2 PASA: `trazo_coordinate_contract.py audit` recorre 16/16 paneles: `MALLA_ANOTADA_2D_IMAGEN`, 114.944 vértices `vertices_xy` finitos, 177.642 triángulos, ningún campo z; `can_be_3d_target=false`, `guard_as_3d.allowed=false`.
- C3 PASA: probe Blender sobre checkpoint008: Mujer_Base_MPFB, 19.158 vértices, co xyz OBJECT_LOCAL_3D, todo finito, `z_present=true`, bbox min/max en JSON; T3 aceptada como3D.
- C4 PASA: `self-test` PASS: xy-only y vacío RECHAZADOS como3D; xyz ACEPTADO como3D; código 0.
- C5 PASA: `docs/references/reference_adaptation/REFERENCE_ADAPTATION_REGISTRY.json` con estado `ADAPTACION_NO_INICIADA`, `geometry_changed_this_pass=false`, y requisitos pendientes reales: pose emparejada, cámara/escala, correspondencias T3↔V, profundidad ausente en referencia. No se deformó T3.
- C6 PASA: snapshot 32 archivos, STATE_AUDIT PASS17/17; py_compile de contrato/auditoría PASS; test_core65 OK; check_scope PASA. Sin cambios de malla/UV/R7; ventana no tocada. R6/R7 siguen no validados, measurement_fit=false,T8 bloqueado.

