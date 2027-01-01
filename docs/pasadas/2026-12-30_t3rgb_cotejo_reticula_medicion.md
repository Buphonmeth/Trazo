# Reporte — 2026-12-30 — T3-RGB: cotejo de la retícula 2D de la foto con los triángulos reales del T3

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — cotejo/medición 3D↔2D con retícula por triángulo, previa al estimador de proporciones. Sin IA.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «que hace falta para que funcione la aplicacion con la reticula?» y «para que revisas nada si tu lo construiste?». La app debe medir con la retícula (triángulos reales T3 contra la retícula triangulada de la foto) sin IA y sin depender del agente.
- **Entrega verificable:** `tools/blender_t3_reticle_joints.py` exporta las 15 articulaciones T3 proyectadas con la cámara de la órbita 0; `tools/trazo_cotejo_reticula.py` construye la retícula triangular de la foto (alfa o GrabCut clásico + esqueleto manual), alinea la retícula T3 con el esqueleto manual por similitud por segmento, establece correspondencias de contorno, mide por triángulo T3 lados/ángulos/área/orientación/desplazamiento y resume por región; el trabajador manual de la app lo ejecuta tras medir y la pantalla de foto abre el resultado; overlay PNG + CSV + JSON.
- **Prueba de aceptación:** (1) identidad sintética: render del candidato con sus propias articulaciones → error de borde mediano 0,72 px, p95 2,05 px, máximo 3,89 px, IoU 0,988; cero triángulos con desplazamiento >5 px; (2) cambio conocido: variante sintética con muslos +10% en X → 32 triángulos de muslo con desplazamiento máximo >5 px (hasta 10,89 px) y 0 en brazos/torso; (3) trabajador manual en la app: retícula GrabCut 362 vértices/491 triángulos, cotejo ejecutado, borde mediano 0,83 px, IoU 0,940; (4) app compilada RC0, selftest OK, instalada; botón de apertura del overlay añadido.
- **Herramientas que reutiliza:** `trazo_trabajador_foto_manual.py` (grip_mask), anotaciones `t3_triangle_annotations/actual_candidate/angle_000` (13.380 vértices, 26.756 triángulos), esqueleto manual de 15 puntos de la app, OpenCV GrabCut clásico y Delaunay; sin Sapiens2/RTMW.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** la pantalla de foto añade «Ver retícula y cotejo de la última foto»; el botón «Medir esta foto y aplicar a T3 (manual, sin IA)» lanza el trabajador, que ahora construye la retícula 2D y el cotejo antes de traducir. App compilada RC0, selftest OK, instalada (`d5318fb4…`); estaba abierta al instalar → hace falta cerrarla y abrirla una vez. El clic real no se verificó con CUA (no solicitado).
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; el cotejo no aplica morphs ni toca el estado canónico.

## Método

1. **Retícula 2D observada.** Máscara de la foto: alfa real si la imagen lo trae; si no, GrabCut clásico de OpenCV sembrado con las cápsulas del esqueleto manual de 15 puntos. Puntos = contorno muestreado + rejilla interior + articulaciones; triangulación de Delaunay filtrada por centro dentro de máscara. Se guardan vértices y triángulos con ID.
2. **Retícula T3.** Triángulos reales del candidato anotados en la malla evaluada (13.380 vértices, 26.756 triángulos), proyectados con la cámara de la órbita 0 (900×1200).
3. **Alineación.** Las 15 articulaciones T3 proyectadas se emparejan con el esqueleto manual de la app; cada vértice T3 se lleva a la foto por mezcla de similitudes por segmento (torso, cabeza, brazos, piernas). En el caso sintético de identidad las articulaciones coinciden y la transformación es la identidad.
4. **Correspondencias y medida.** Los vértices de contorno de la superficie T3 frontal se emparejan con el punto más cercano del contorno observado (KD-tree), con error por vértice. Por triángulo T3 se miden lados, ángulos, área, orientación y desplazamiento; se resume por región (cabeza, torso, brazos, piernas) y se calcula IoU de silueta. Nada oculto o fuera de encuadre se rellena: se marca no evaluable.

## Resultados

- **Herramientas nuevas/modificadas (SHA-256):** `tools/blender_t3_reticle_joints.py` `4494d35d…`; `tools/trazo_cotejo_reticula.py` `1b3bd2c4…`; `tools/trazo_trabajador_foto_manual.py` `0b363ac4…`; `t3_manual_joints_000.json` `b612842b…`; app `dist/AvatarTrainingSuite.exe` `d5318fb4…` (anterior `03e8cef9…` guardado como `.viejo5-20261230`).
- **Identidad sintética (candidato, órbita 0, 900×1200, máscara por fondo uniforme):** retícula observada 607 vértices / 816 triángulos (CIAN sobre el render); T3 13.380 vértices / 26.756 triángulos, 13.973 frontales en encuadre y 807 vértices de contorno exterior evaluables. Correspondencia de borde: mediana **0,72 px**, media 0,86, p95 2,05, máximo 3,89; IoU de silueta **0,98794**. Por región (mediana): brazo 0,61, cabeza 0,80, pierna 0,72, torso 0,90. Triángulos con desplazamiento máximo >5 px: **0**. Seis triángulos de brazo >3 px (máx 3,89). JSON `f1895afb…`, overlay y CSV por triángulo en `cotejo_reticula_R1/identidad_sintetica/`.
- **Cambio conocido (variante sintética: muslos ensanchados +10% en X, z 0,55–0,78 m):** retícula 615 vértices / 822 triángulos; IoU 0,98529; por región (mediana) brazo 0,48, cabeza 0,72, pierna 0,54, torso 0,56. Triángulos con desplazamiento máximo >5 px: **32, todos de muslo** (máximo 10,89 px; p90 de muslo 2,13); brazos/torso >5 px: **0**. El residual se localiza en la zona deformada; JSON `9f8bd926…` en `cambio_conocido_muslos/`.
- **Ruta de la app (mismo trabajador que lanza el botón):** `--solo-medir` sobre el render con el esqueleto T3: GrabCut (675×900) → retícula 362 vértices / 491 triángulos; cotejo contra el T3 (798 vértices de contorno): borde mediano **0,83 px**, IoU **0,94028**; regiones (mediana): brazo 0,77, cabeza 0,71, pierna 1,08, torso 0,69. `COTEJO_RETICULA.json` `247efcd1…` en `cotejo_reticula_R1/ultima_foto/`; la medición manual guarda la referencia en `medidas_R1/MEDICION_FOTO_ACTUAL.json` y el overlay se abre desde la pantalla de foto.
- **Sin aplicación de morphs:** no se tocó el estado canónico (`b912c57a…`), ni el candidato (`671c1615…`), ni la T3 canónica. No hay IA (Sapiens2/RTMW no se usan; GrabCut clásico de OpenCV y Delaunay).

## Límites y siguiente paso

Este instrumento mide; no resuelve todavía la dosis de morphs ni la pose 3D del rig. La retícula T3 se proyecta con la cámara de la órbita 0; para fotos el esqueleto manual se empareja por similitud de segmentos (hipótesis 2D para poses arbitrarias, sin resolver la cámara 3D ni articular el rig). Los anchos que se aplican al T3 siguen saliendo de los anchos por hueso del trabajador; el cotejo de retícula ya se calcula y se guarda, pero aún no alimenta la dosis. La inferencia de desplazamientos 3D regularizados sobre los morphs y la validación/rollback corresponde al siguiente paso. T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
