# Pasada — 2026-12-21 — Relieve v2 desde referencia 04 con máscara nativa y bordes alfa

## Estado

`INVALIDO/NO PROMOVIDO` — v2 mantiene IoU frontal pero no elimina peines del girado; se conserva v1 como candidato frontal.

## Pedido literal

> «ahora revisa todos tus errores, analiza la razon, mejora el protocolo con lo que encontraste y despues usa el protocolo para mejorar el modelo»

## Auditoría y protocolo

Se escribió `docs/AUDITORIA_ERRORES_PROTOCOLO.md` con E1–E18 y causas raíz; se añadieron reglas 13–16 al protocolo. Esta pasada las aplica: usa la herramienta nativa TrazoMeasure primero, no rehace la silueta en Python, no toca píxeles/color, y valida antes/después con las mismas métricas.

## Cobertura de referencias

- 04 sin ropa: maestra de forma/UV.
- Otras 7 poses, tres vistas, azul, rosa: revisadas en índice/auditoría; control de forma/volumen, no se proyectan.
- Video: `video_measurements.json` registrado; sin uso directo en este relieve.

## Entrada

- `build/native_mask_ref04.bmp` del worker nativo (709602 px, 1371 filas; IoU .99967 vs BiRefNet Python) — es la máscara que se usará.
- `build/ref04_depth.npy` Depth Anything V2 Small (1371×920).
- Referencia original canónica `docs/references/imagenes/elfa_poses/04_sentada_frontal_brazos_abajo.jpg`, SHA-256 registrado en índice.
- Candidato anterior v1: `assets/blender/ref04_relief_candidate.blend` (IoU frontal .9853; girado con peines en bordes).

## Cambio único

Construir relieve v2 usando la máscara **nativa** y una textura RGBA original+máscara con transparencia real en los bordes (Shading Emission + Transparent mezclados por alpha), eliminando los peines de la rejilla en la vista girada. No se toca el RGB ni se filtran marcas; la máscara es la silueta nativa. Profundidad/UV igual que v1.

## Criterio de aceptación y rollback

- Mantener IoU frontal ≥0.97 y MAD interior comparable a v1; comparar render girado 32° antes/después (reducir peines/estelas del borde).
- Si v2 no mantiene la métrica frontal o no reduce artefactos, se descarta y se mantiene v1. No se denomina cuerpo 3D ni se aprueba por el agente.


## Resultado v2 (rollback)

- Escena v2: `assets/blender/ref04_relief_v2_candidate.blend` (no promovida). Render frontal `docs/media/3d/ref04_relief_v2_front.png`; girado `docs/media/3d/ref04_relief_v2_threequarter.png`.
- Métricas: IoU frontal **0,9847** contra máscara nativa, MAD interior **0,48/255**. V1 tenía IoU 0,9853 y MAD 0,48.
- La vista girada 32° de v2 **sigue mostrando peines y estelas en bordes/oclusiones**. La transparencia alfa sirve para el borde de la textura, pero no corrige la discontinuidad de profundidad en brazos/pelo/pierna. No cumple el criterio de reducir artefactos.
- **Rollback:** v2 no se promueve; se mantiene `assets/blender/ref04_relief_candidate.blend` (v1) como candidato frontal 2.5D, no aprobado como cuerpo 3D. No se tocó ningún MPFB.
- Cuello de botella identificado: no es el alfa de la textura; es la discontinuidad de profundidad monocular en oclusiones y la falta de superficie lateral/trasera. Resolverlo requiere reconstrucción multicapa/multivista, no más filtros.

> **CORRECCIÓN 2026-12-21 — FUERA DE ALCANCE / INVALIDO:** el usuario aclaró que las referencias desnudas se dieron para extraer detalles anatómicos faltantes, no para reconstruir un cuerpo 3D. Este relieve `ref04_relief*` no es candidato del modelo; el 3D se trabaja con el video y las referencias vestidas. No presentarlo como resultado.
