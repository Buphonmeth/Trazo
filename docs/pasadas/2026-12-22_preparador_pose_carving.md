# Reporte de pasada — 2026-12-22 — preparador pose-consciente para carving del video

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 reconstrucción multi-vista desde video; módulo de normalización de pose.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «pues genera lo que falte documenta y agrega al protocolo». Falta normalizar las poses distintas de los fotogramas del video antes de cualquier carving; se genera `trazo_pose_normalize.py`, se ejecuta sobre los192 fotogramas y se documenta su alcance parcial.
- **Entrega verificable:** herramienta que lee `pose_landmarks.npz`, toma hombros5/6 y caderas11/12 por frame, calcula similitud a torso vertical canónico, guarda matrices por fotograma y registro de validez; resultados en `docs/references/pose_carving/`; no modifica mallas.
- **Prueba de aceptación (5 casos definidos antes de probar):** C1 carga192 frames; C2 normaliza torso con similitud rotación+escala+traslación; C3 registra válidos/insuficientes; C4 no afirma articulación3D ni aplica a malla; C5 documento/protocolo/estado.
- **Método de medición de precisión:** RTMW2D existente `pose_landmarks.npz`; puntos hombro5/6,cadera11/12 con score≥.10; similitud desde vector torso a vertical; registro de matrices2x3 y métricas; es proxy2D, no verdad3D ni R1–R7; R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** módulo intermedio pose-consciente para futura re-proyección/carving normalizado; no candidato ni producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa poses2D del video; no aplica textura ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**5 casos,≥90%; se informa el resultado real.
- **Resultado de la puerta:** `PASA`.

## Resultado

- C1 PASA: 192 frames cargados.
- C2 PASA: similitud por frame usando hombros5/6 y caderas11/12; matrices guardadas.
- C3 PASA: **192 frames `VALIDO_POSE_TORSO`,0 insuficientes**.
- C4 PASA: solo normalización de tronco2D; **no articula brazos/piernas,no reconstruye3D,no modifica mallas**.
- C5 PASA: tool/registro/reporte/protocolo§68/estado.
