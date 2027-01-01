# Reporte — carving de rejilla 3D con tres siluetas normalizadas (2026-12-22)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 carving multi-vista.
- **Fase del PLAN_PRODUCTO:** `1`.
- **Historia de usuario / objetivo anatómico:** «hazlo todo ssiguiendo el protocolo». Fusionar siluetas consenso frontal,lateral,espalda normalizadas en rejilla3D por intersección y medir reproyección.
- **Entrega verificable:** `tools/trazo_carve_normalized.py`; rejilla voxel,ocupación, IoU reproyección por vista,registro `docs/references/pose_carving/carving_norm_v01/`; no malla3D aún si falta extractor.
- **Prueba de aceptación (6 casos):** C1 gate; C2+3+4 siluetas cargadas; C3 voxeles=frente&espalda&lateral; C4 registrar ocupación e IoU; C5 no es base aprobada; C6 docs/protocolo/estado.
- **Método de medición de precisión:** máscaras consenso normalizadas1280×720; grid step2px,x/y±240,z filas; back reflejada; IoU reproyección vs cada consenso; proxy3D silueta, no R1–R7; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; T8 bloqueado.
- **Integración en el generador:** volumen candidato experimental para retopología/validación; no producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa siluetas normalizadas; notextura/marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6 casos,≥90%; resultados reales.
- **Resultado de la puerta:** `PASA`.
