# Reporte — normalización pose-consciente de vistas lateral y espalda (2026-12-22)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 reconstrucción multi-vista desde video.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «hazlo todo ssiguiendo el protocolo». Obtener pose propia de vistas lateral/espalda, normalizarlas y medir coherencia para el futuro carving.
- **Entrega verificable:** `tools/trazo_pose_sideback_normalize.py`; extrae tres componentes del tríptico, ejecuta RTMW en recortes de video por componente, calcula similitud torso de lateral/espalda, guarda matrices, máscaras normalizadas y coherencia; sin tocar malla.
- **Prueba de aceptación (6 casos):** C1 gate PASA; C2 extraer3 componentes por frame; C3 detectar torso lateral/espalda; C4 normalizar y registrar válidos; C5 medir IoU vs consenso por vista; C6 registros/protocolo/auditoría, no afirmar3D.
- **Método de medición de precisión:** máscaras build/video_mask_*.npy + frame original video; componentes conectados; RTMW Wholebody XL local; hombros5/6,caderas11/12; similitud a torso canónico; IoU2D por vista; proxy, no ground-truth; R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** máscaras normalizadas de tres vistas para carving pose-consciente.
- **Usa relieve/hull/marcas de las referencias o no:** usa video/máscaras/landmarks existentes; no aplica texturas ni marcas; R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6 casos,≥90%; resultado real se reporta.
- **Resultado de la puerta:** `PASA`.
