# Reporte — máscaras frontales normalizadas para carving pose-consciente (2026-12-22)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 reconstrucción multi-vista desde video; normalización de máscaras por pose.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua usando el protocolo». Aplicar las matrices del normalizador §68 a los componentes frontales de las máscaras del tríptico y registrar coherencia; no afirmar3D.
- **Entrega verificable:** `tools/trazo_pose_mask_carve.py` aísla componente del torso, aplica M2x3, guarda silueta media/consenso y coherencia IoU entre frames; registro JSON/CSV/PNG en `docs/references/pose_carving/`; no toca malla.
- **Prueba de aceptación (6 casos):** C1 puerta PASA; C2 seleccionar componente frontal por punto torso; C3 aplicar transformación a todos los frames con máscara y torso válido; C4 registrar coberturas e IoU promedio contra silueta consenso; C5 limitaciones2D/no3D; C6 registros/protocolo/auditoría.
- **Método de medición de precisión:** máscaras `build/video_mask_*.npy`720x1280 + matrices §68; componente conectado que contiene/interseca torso medio; warp afín nearest; IoU por frame vs silueta mayoría≥50% frames; proxy2D, no ground-truth; R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** siluetas frontales normalizadas para el futuro carving pose-consciente; no candidato/producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa video/landmarks/máscaras existentes; no textura ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6 casos,≥90%; números reales se reportan.
- **Resultado de la puerta:** `PASA`.
