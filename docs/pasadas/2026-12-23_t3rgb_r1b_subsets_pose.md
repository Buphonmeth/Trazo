# Reporte de pasada — 2026-12-23 — T3-RGB R1b: ¿mejora la pose usando regiones estables?

## COMPROBACIÓN DE ALCANCE (antes de ejecutar la comprobación reproducible)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; continuación de R1: comprobar si el fallo se debía sólo a brazos/piernas en pose distinta.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo anatómico:** «Si R1 falló por incluir brazos y piernas con postura distinta, probar subconjuntos de cabeza/tronco/cadera estables; mantener exactamente el mismo criterio de buena pose, no bajarlo para que pase.»
- **Entrega verificable:** `tools/trazo_rgb_pose_camera_r1b.py`; `t3_rgb_v2/pose_camara_R1/POSE_SUBSETS_R1B.json`; reporte/estado. No se crea malla ni estimador.
- **Prueba de aceptación (R1b1–R1b4):** usar R0/plantillas A1; subconjuntos fijados `all23`, `head_torso9=[0,1,2,3,4,5,6,11,12]`, `torso_hips4=[5,6,11,12]`, `torso_legs13` (sin brazos), `shoulder_hips6`; misma similitud Umeyama/score≥0,5; **mismo criterio de R1** RMS≤4px y≥80%≤6px; capacidad sólo si algún subconjunto logra≥70% detecciones buenas en cada vídeo. Reportar tasas a umbrales más laxos sólo como diagnóstico de inicialización gruesa, no para promover. Integridad de R1/R0 intacta.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; R1b es diagnóstico CLI de observación, no pantalla ni capacidad nativa; T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** residual pose2D en px; no mide anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4 de comprobación; capacidad se decide por el criterio heredado, no se rebaja.
- **Herramientas existentes:** R0 NPZ, plantillas A1, `fit_similarity` de R1, filas R1; `ESTANDAR_TRANSVERSAL_T3_RGB.md`. No referencias de la elfa/línea congelada.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1b1: se probaron los5 subconjuntos predefinidos. [x] R1b2: misma similitud Umeyama, score≥0,50 y mismo criterio RMS≤4 px/inliers≤6 px≥0,80. [x] R1b3: resultados por3 vídeos guardados. [x] R1b4: no se promociona ningún subconjunto.

Resultados (detecciones buenas / ajustadas; RMS mediano):

| Subconjunto | Giro | Gemini | Raphael |
|---|---:|---:|---:|
| all23 |0/310;63,25px |0/255;64,54px |0/321;30,77px |
| head_torso9 |0/309;12,70px |10/252;9,61px |2/321;5,89px |
| torso_hips4 |1/309;10,63px |39/252;6,70px |89/321;5,45px |
| torso_legs13 |0/310;37,78px |0/253;41,17px |0/321;16,49px |
| shoulder_hips6 |0/310;28,97px |0/253;30,93px |0/321;14,99px |

**Ningún subconjunto alcanza≥70 % de detecciones buenas en cada vídeo** (máximo: Raphael torso4=89/321=27,7 %; Gemini torso4=39/252=15,5 %). Excluir extremidades reduce el RMS pero no lo suficiente. Tasas a16 px son75–100 % en algunos subconjuntos, pero **no se usan para promover R2**: sólo servirían como inicialización muy gruesa, no como pose/cámara fiable ni para medir forma.

## Resultado
- **R1b PASA como comprobación, capacidad `POSE_SUBSET_NO_SUFICIENTE_PARA_R2`.** Se mantiene R1 NO SUFICIENTE y R2/R3 bloqueados. Evidencia: `t3_rgb_v2/pose_camara_R1/POSE_SUBSETS_R1B.json`.
- **Siguiente hipótesis real:** pose articulada/3D con el rig T3 (no similitud global ni recorte de landmarks), o decidir que se necesita otra fuente/representación. No se implementa otra variante en esta pasada ni se rebaja el estándar; T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
