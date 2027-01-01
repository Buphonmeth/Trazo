# Reporte de pasada — 2026-12-22 — uso obligatorio de mallas 2D y 3D en adaptación

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 referencias/anotaciones y base anatómica; normativa operativa de adaptación de T3.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «agrega el uso de las mallas 2d y 3d en el protocolo para que dejes de evitarlo». Fijar como obligatorio el uso conjunto de las mallas anotadas 2D existentes (TrazoWireMesh) y la triangulación 3D real de T3 proyectada, en lugar de usar la ausencia de pose/cámara/3D como freno. Definir el flujo de bloqueo/deformación por triángulo y criterios de validación.
- **Entrega verificable:** protocolo §67 + regla AGENTS + estado/ORDEN con flujo operativo obligatorio; lista de evasiones prohibidas y pasos concretos que deben ejecutarse; no se inventa medición ni se cambia geometría en esta pasada.
- **Prueba de aceptación (5 casos):** C1 puerta PASA; C2 protocolo contiene §67 con uso conjunto 2D↔3D, herramientas y artefactos concretos; C3 AGENTS resume la obligación y enlaza §67; C4 define métricas por triángulo y cómo pasar de deformación 2D al ajuste de T3 con validación rerender; C5 estado/ORDEN actualizados y audit/tests pasan sin tocar malla ni gates.
- **Método de medición de precisión:** no hay medición nueva; documenta métodos existentes: `tools/blender_t3_triangle_annotations.py` (T3 real evaluada, 13.380 TV/26.756 TT) y `docs/references/wireframe_mesh` (16 paneles anotados 2D); no confunde espacios. R7 0/368233; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** flujo obligatorio para adaptar la malla reutilizable T3 a las referencias y dejar de bloquear la base por falta de un objetivo3D dado.
- **Usa relieve/hull/marcas de las referencias o no:** no modifica malla/marcas en esta pasada. R7 permanece0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos, ≥90 % (5/5).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`NORMATIVA_2D_3D_OBLIGATORIA_APLICADA / 5-5 / SIN_GEOMETRIA_NUEVA`

## Pedido literal

> «agrega el uso de las mallas 2d y 3d en el protocolo para que dejes de evitarlo»

## Cambio único

- Añadir §67 y reglas obligatorias de uso conjunto de 2D y 3D; prohibir respuestas de bloqueo basadas en la ausencia de un objetivo3D ya dado.

## Resultado

## Resultado

- C1 PASA: check_scope PASA.
- C2 PASA: protocolo §67 añadido con insumos concretos (16 paneles2D anotados; triángulos reales T3§66) y flujo obligatorio en6 pasos.
- C3 PASA: AGENTS contiene regla obligatoria §67 que enlaza al protocolo y prohíbe evasiones.
- C4 PASA: §67.2 incluye métricas por triángulo (lados, ángulos, área, ratio, orientación, centroide, cobertura) y construcción de desplazamientos3D regularizados con validación rerender/rollback.
- C5 PASA: ESTADO/ORDEN actualizados; sin cambios de malla/shapekeys/UV/gates; STATE_AUDIT PASS18/18; test_core65; snapshot41; ventana intacta. R6/R7 no validados.

