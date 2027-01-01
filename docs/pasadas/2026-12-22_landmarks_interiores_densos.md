# Reporte de pasada — 2026-12-22 — densificación de landmarks interiores de la rejilla 2D

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 adaptación de referencias; correspondencias para base anatómica.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «entonces agrega los landmarks faltantes». Añadir correspondencias interiores entre vértices reales de la rejilla 2D de referencia y vértices reales de T3, porque las264 actuales son casi todas de contorno.
- **Entrega verificable:** `tools/trazo_dense_interior_landmarks.py`; CSV/NPZ de candidatos interiores con `ref_vertex_id`,`t3_vertex_id`,coordenadas,error de predicción TPS inversa y error de ida y vuelta; correspondencias combinadas264+N; registro con hashes y límites.
- **Prueba de aceptación (6 casos):** C1 puerta; C2 leer6166 vértices y filtrar interiores reales; C3 emparejar uno-a-uno a vértices T3 frontales reales con umbral predefinido; C4 registrar error/residuo y duplicados; C5 declarar que es correspondencia automática no verificada y no validar anatomía; C6 docs/protocolo/estado/auditoría.
- **Método de medición de precisión:** TPS inverso ref→T3 ajustado con264 pares actuales (λ.01); vecino más cercano entre vértices T3 frontales con emparejamiento uno-a-uno; umbral≤10px; error de ida y vuelta contra ref vertex y verificación de unicidad. Es error de registro, no verdad anatómica; R6/R7 no validados; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; `measurement_fit=false`; T8 bloqueado.
- **Integración en el generador:** correspondencias candidatas para un futuro ajuste TPS/rejilla no rígido; no se aplican aún a malla.
- **Usa relieve/hull/marcas de las referencias o no:** usa la rejilla 2D anotada y landmarks existentes; no textura ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6 casos,≥90%; los recuentos reales se reportan.
- **Resultado de la puerta:** `PASA`.

## Resultado

## Resultado ejecutado

`trazo_dense_interior_landmarks.py` ejecutó exit0 con TPS inverso λ=.01 y umbral10px, uno-a-uno.

- Referencia: 6.166 vértices; interiores a contorno:3.951 (el resto son boundary).
- Correspondencias existentes:264 (23 RTMW +241 contorno).
- **Añadidas automáticamente:989 candidatos interiores.**
- **Total combinado:1.253 correspondencias.**
- Cobertura:19,95% de todos los vértices de referencia;25,03% de los interiores.
- Error de predicción TPS inversa:mediana1,723px,p95 6,879px.
- Error de ida y vuelta:mediana2,801px,p95 8,978px.
- Archivos nuevos en `reference_adaptation/giro_front_t3_v01/interior_dense/`: `interior_landmark_candidates.csv`, `all_dense_landmark_correspondences.csv`, `.npz`, `interior_dense_registry.json`.

Añadido campo `anatomical_region_ref` por altura de referencia: interiores519 torso_upper,204 abdomen_pelvis,266 legs_feet (combinado618/250/385);`anatomical_label_verified=false`. Los989 son **correspondencias automáticas inducidas por el TPS actual**, no landmarks anatómicos verificados ni verdad independiente. El error mide consistencia de registro; no se aplicaron aún a la malla. No se modificó T3;R6/R7 siguen no validados; measurement_fit=false.


## Regla de medición

Tras la comprobación inversa se excluyeron de mediciones los interiores con error >5px en inverso o ida-vuelta: **670 interiores válidos** (tier A≤2px:307;tier B:363),**319 excluidos** conservados. Total de medición:264 previos+670=934. Archivos `landmarks_measurement_set.csv` y `landmarks_excluded_from_measurement.csv`; la exclusión no borra correspondencias ni valida los264 previos.
