# Reporte de pasada — 2026-12-22 — landmarks densos de contorno T3↔malla2D giro frontal

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 adaptación referenciada §67; ampliación de landmarks/correspondencias.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «entonces continua y registra los nuevos landmarks y todo con el protocolo». Tras ver que 23 landmarks son insuficientes (13 flips y área mediana .595), generar landmarks adicionales de contorno usando la máscara/silueta proyectada de T3 y los vértices de borde de la malla anotada 2D del panel giro frontal, con correspondencia uno-a-uno, distancia y confianza. Registrar también los puntos internos T3 disponibles sin emparejar cuando la referencia vestida no los muestre; no inventar correspondencias internas.
- **Entrega verificable:** `tools/trazo_dense_contour_landmarks.py`; entradas `t3_triangle_projection.npz`, `t3_reference_alignment.npz` y NPZ de malla2D giro p1; salida `docs/references/reference_adaptation/giro_front_t3_v01/dense_contour/` con CSV de candidatos y aceptados `CL00001…`, JSON de recuentos/percentiles/método, overlay PNG. Cada punto nuevo: `t3_nearest_vertex_id`, coords originales T3 y warped, `ref_boundary_vertex_id`, coords ref, distancia, confianza. Registrar areolas T3 conocidas como T3_ONLY/no emparejadas.
- **Prueba de aceptación (6 casos):** C1 puerta PASA; C2 muestrear contorno de la máscara T3 warped y extraer boundary de malla2D real (no puntos internos arbitrarios); C3 correspondencias uno-a-uno por vecino más cercano con umbral de distancia registrado; cada aceptada tiene IDs únicos de T3 y de referencia; C4 guardar recuentos por región (torso/abdomen/piernas) y distancia, cobertura y percentiles; no llamar anatómicos internos a puntos de contorno; C5 registrar aparte landmarks internos T3-only (areolas) y dejar explícito que faltan landmarks internos homólogos del torso/mama; no inventarlos; C6 docs/estado/ORDEN/AGENTS, overlay revisado, snapshot/audit/tests y gates intactos; no geometría nueva.
- **Método de medición de precisión:** entradas §66/§67.5 ya auditadas; contorno T3 desde `pred_mask_tps` de287×1024; contorno/verts de borde desde `referencia_giro_3vistas_8bf6850033_panel_1.npz` (`boundary_edges`, `vertices_xy`, `vertex_ids`); muestreo por longitud de arco, KDTree y asignación greedy uno-a-uno, umbral de aceptación en píxeles registrado. Distancia = píxeles de imagen287×1024; 2D, no z3D. R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** deja un registro ampliado de correspondencias 2D para el futuro solver regularizado de T3; no candidato/producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa malla2D/contorno de referencia; no aplica marcas ni modifica malla. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, ≥90 % (6/6); se informa el número real de correspondencias aceptadas aunque sea bajo.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`241 NUEVOS LANDMARKS DE CONTORNO REGISTRADOS / 23 SEMILLAS RTMW / INTERNOS T3-ONLY PENDIENTES` — 6/6 documentado; sin deformación nueva.

## Pedido literal

> «entonces continua y registra los nuevos landmarks y todo con el protocolo»

## Cambio único

- Generar y registrar correspondencias densas de contorno y landmarks internos T3-only; no modificar geometría.

## Resultado

## Resultado

- C1 PASA: puerta PASA.
- C2 PASA: muestreados contornos externos de `pred_mask_tps` (T3 warp §67.5, 287×1024); vértices de borde de malla2D giro p1 desde `boundary_edges` del NPZ. No se usaron vértices internos arbitrarios.
- C3 PASA: primera asignación por píxel de contorno dio sólo9 por reutilizar vértices T3 (282 conflictos); se corrigió a **un landmark por vértice T3 real de frontera** y asignación greedy uno-a-uno. Resultado **241 aceptados de 722 vértices T3 de frontera candidatos**; 481 rechazados (443 distancia>10px,38 ref ya usada); IDs `CL00001…CL00241`;241 T3 IDs únicos,241 ref boundary IDs únicos; todos distancia≤10px. NO se ocultó el primer intento.
- C4 PASA: distancia media5.03496px,mediana5.3352,p959.4289,máx9.8988; regiones: torso_upper88,abdomen_pelvis44,legs_feet109. Confianza heurística por distancia (≤4 alta,≤7 media,≤10 baja). Overlay revisado: correspondencias verdes a lo largo de silueta, algunas zonas con vestido/pelo/tacones quedan fuera o se rechazan.
- C5 PASA: interno T3-only `internal_landmarks_t3_only.csv`: areolas T3 (381,400),(520,400) sin homólogo verificado por vestido; ombligo interno PENDIENTE. No se inventaron puntos internos; los nuevos son de contorno2D.
- C6 PASA: protocolo §67.6, AGENTS/estado/ORDEN actualizados; snapshot57,STATE_AUDIT PASS20/20; test_core65; check_scope PASA; geometry_changed=false; checkpoint008 intacto; R6/R7 no validados,gates false.

