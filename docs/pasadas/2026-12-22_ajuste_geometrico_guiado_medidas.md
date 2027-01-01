# Reporte de pasada — 2026-12-22 — Ajuste geométrico iterativo guiado por medidas del video

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — geometría de base y su calibración; consume T2–T7 como evidencia, sin abrir exportación de producto.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Genera la pieza que falta para usar las medidas del video y corregir la geometría. El protocolo debe reconocer que es una aproximación que se comprueba y corrige con el proceso de la aplicación.»
- **Entrega verificable:** `tools/trazo_geometry_fit.py` + script Blender de lectura/aplicación/render; candidato `assets/blender/video_hull_frame0_measured_fit_v01_candidate.blend` y GLB desde el hull visual del frame0 con escala suave por altura en X/Y ajustada contra anchuras de las máscaras del video (frente/perfil); verificación iterativa con render local + TrazoMeasure/TrazoCompare y **espalda reservada para holdout**; registro de entrenamiento, métricas antes/después, aceptación/rechazo y límites; protocolo §25 que formaliza la aproximación comprobada/corregida.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 base elegida y fuentes fijadas: hull frame0 remesh v2, máscaras `build/ref000_{front,side,back_flip}_mask.png` del tríptico original; frente+perfil para ajustar, espalda como holdout; se declara que incluyen vestido/pose y no son anatomía interna;
  C2 motor de campo de escala por altura (X=ancho, Y=profundidad) con regularización/suavizado y límites; no cambia la topología ni las marcas; aplicar/exportar en copia segura;
  C3 línea base medida por render+TrazoMeasure/TrazoCompare (IoU y error de anchura); se registra antes de corregir;
  C4 iteraciones de ajuste reducen el error objetivo de anchura en frente/perfil bajo la regla predefinida (≥10 % relativo en MAE de anchura exterior en el conjunto de entrenamiento, sin empeorar IoU de frente/perfil);
  C5 candidato renderizado y re-medido: IoU frente/perfil no baja y el holdout de espalda no baja más de 0.5 puntos de IoU; si falla, se rechaza y no se promueve;
  C6 registro reproducible: perfil de escalas, iteraciones, métricas de anchura/IoU/borde, hashes de entrada/salida, BLEND+GLB y manifiesto con estado `CANDIDATO_APROXIMACION / NO APROBADO`; sin tocar la base existente;
  C7 estado/DB/UI-Revisión/Protocolo §25/AGENTS: formaliza que es una aproximación inicial comprobada y corregida con la app, con límites (sin verdad real, vestido/pose, no 3D anatómico/R1–R6/R7, gates false);
  C8 `check_scope`, compilación/tests/selftest; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado.
  Éxito alto ≥90 % (8/8). Si una mejora no se demuestra, el caso de aceptación es falso y se registra; no se falsea.
- **Prueba en la app nativa:** los renders del baseline y del candidato se miden con TrazoMeasure.exe local y se comparan con TrazoCompare.exe; resultados antes/después y holdout. La app mostrará el estado del ajuste en Módulos (preview/selftest). Clic real CUA sigue pendiente por `WINDOW_CHANGED` de la pasada UI; no se finge.
- **Método de medición de precisión:** IoU de máscara y borde de TrazoCompare; anchura exterior normalizada por altura a 101–401 alturas, comparando la máscara del render con la máscara objetivo del video. El ajuste optimiza frente/perfil; espalda no se usa. No se llama verdad geométrica 3D a una silueta vestida; no se validan R1–R6/R7.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0; T8 bloqueado. Esta pasada crea un **candidato geométrico de aproximación**, no una base aprobada.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa el hull del video original y sus máscaras. No modifica hull original, ni R7, ni malla canónica.
- **Integración en el generador:** BLEND/GLB candidato y manifiesto enlazados desde estado/UI/TrazoReview; la iteración queda reproducible por CLI; no sustituye la base.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PIEZA_AJUSTE_GEOMETRICO_CONSTRUIDA / CANDIDATO_RECHAZADO / 6 de 8` — bucle de render/medida/corrección implementado y ejecutado; reduce anchura 20.8% pero baja IoU (.9825→.9799 frente, .9848→.9844 perfil); no se promueve.

## Pedido literal

> «pues genera la pieza que falta siguiendo el protocolo y el protocolo debe tomar en cuenta que estamos siguiendo una aproximacion que se comprueba y corige con el proceso de la aplicacion»

## Cambio único

- Motor de ajuste geométrico por escalas suaves por altura, con corrección iterativa medida por la app y holdout de espalda; candidato aproximado no aprobado y protocolo §25. No se desbloquea la base.

## Resultado

## Resultado

- **C1** true: base hull frame0 remesh v2; máscaras binarias `build/ref000_front_mask.png`, `side_mask.png`, `back_flip_mask.png`; frente+perfil para ajustar, espalda holdout. Comprobado que usar los recortes fotográficos daba un baseline falso .6827; con las máscaras binarias correctas TrazoCompare vuelve a **.9825/.9848/.9802**. Se documenta que el vestido/pose están incluidos y no es anatomía interna.
- **C2** true: `tools/trazo_geometry_fit.py` + `tools/blender_geometry_fit.py`; campo suave escala X/Y por altura relativa; se corrigieron dos fallos locales propios antes de concluir (altura en % normalizada y orientación vertical top-down); versión robusta: razón objetivo/render fuera de 0.95–1.05 se ignora, suavizado ventana11, clamp 0.94–1.06, sin cambiar topología/Z. El hull original no se modificó.
- **C3** true: baseline medido por render real + TrazoCompare local con máscaras correctas: frente .9825, perfil .9848, espalda .9802; MAE de anchura exterior 2.8416/front y 2.1485/side (media 2.495 px), accuracy 98.8894/98.6945 %.
- **C4** **false**: la regla predefinida exigía ≥10 % de reducción de MAE de anchura **sin empeorar** el IoU de frente/perfil. El campo robusto reduce MAE medio a **1.9752 px (−20.83 %)** y mejora accuracy a 99.0481/99.0795 %, pero el IoU baja **.9825→.9799** frente y **.9848→.9844** perfil. No cumple la conjunción; no se acepta.
- **C5** **false**: holdout espalda .9802→.9772 (pérdida .003, dentro de tolerancia de .005), pero `train_iou_ok=false`; el candidato no se promueve. Se probaron además amortiguado α=.25,.4,.5,.6,.75: ninguno mantiene ambos IoU (perfil .979–.9794); X-only redujo 8.1 % de anchura y bajó frente a .9799. Todas las pruebas quedan registradas y no se presentan como aprobadas.
- **C6** true: `docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json` con estado `CANDIDATO_APROXIMACION_RECHAZADO`, iteraciones 0–4, MAE/IoU antes/después, regla, deltas, hashes y límites; `HEIGHT_SCALE_PROFILE.json/.npz`; BLEND+GLB candidatos `assets/blender/video_hull_frame0_measured_fit_v01_candidate.blend` y `assets/models/geometry_fit/trazo_hull_frame0_measured_fit_v01.glb` (NO promovidos); renders en `docs/media/3d/video_hull_frame0_measured_fit_v01_{front,side,back}.png`; fotografía base no tocada. Estado `CANDIDATO_APROXIMACION_RECHAZADO` en DB/UI/Review.
- **C7** true: protocolo §25/AGENTS documentan el bucle aproximación→comprobación→corrección, regla y rechazo; DB incluye `geometry_fit`, TrazoReview sección `ajuste-geometrico`, UI muestra `Ajuste geométrico: RECHAZADO · no promovido`; `UI_MODULES_STATUS.txt` con fit_status/fit_accepted/IoU. No se declara aprobado ni R1–R6/R7.
- **C8** true: compilación app/preview/selftest/tests OK; selftest 54 fotogramas, tests 65 OK; `check_scope` PASA; `measurement_fit=false`, R7 0, T8 bloqueado. Build final `dist/AvatarTrainingSuite.exe` SHA-256 `310486ca…`; CUA de clic real sigue pendiente por `WINDOW_CHANGED`. 
- **Resultado 6/8 = 75 %**, por debajo del 90 %: la **pieza de ajuste existe, se ejecuta y mide**, pero el candidato v0.1 no supera la verificación de IoU y queda **RECHAZADO / NO PROMOVIDO**. No se cambia el criterio para inflar el resultado. El hull original sigue siendo la mejor geometría candidata; los siguientes intentos deben preservar esta evidencia y plantear una regularización/región distinta.
### Actualización v0.2 — segunda hipótesis, también rechazada

Se añadió **una sola variable nueva**: desplazamiento horizontal suave por altura en X
(centro medido en frente; ventana 11; ignora saltos >4 px; límite ±4 px) además de
la escala robusta. Anchura −21.03 % pero TrazoCompare cae más: frente .9825→.9767,
perfil .9848→.9844, espalda holdout .9802→.9769 (pierde .0033, fuera del margen
.005). `train_iou_not_worse=false`, `holdout_ok=false`. **RECHAZADO**; no se
promueve. Los intentos v0.1/variantes amortiguadas/X-only están en
`docs/references/geometry_fit/PRIOR_TRIALS.json`; v0.2 es el registro vigente.
Con dos hipótesis fallidas, el protocolo manda no insistir en el mismo campo y
pasar a la ruta de morphs T3 con objetivos R1–R6 explícitos, manteniendo este hull
y su registro como línea base. La app muestra RECHAZADO v0.2; gates sin cambios.
