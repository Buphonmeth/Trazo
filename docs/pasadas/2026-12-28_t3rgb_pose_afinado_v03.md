# Reporte — 2026-12-28 — Afinado de pose y cámara general sobre rig limpio v03

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; siguiente paso tras el rig limpio v03: afinar brazos/piernas/tronco y recalibrar cámara general en copia, sin aplicar al candidato.
- **Fase del PLAN_PRODUCTO:** `4` — prototipo experimental de pose/cámara; T3 y la base siguen NO APROBADOS.
- **Historia de usuario / objetivo:** el usuario dice «continua con el sigueinte paso» después de cerrar el rig limpio. Se parte de `TrazoRigLimpio_v03` en build y se busca una pose/cámara que mejore la silueta completa frontal y lateral respecto al reposo y a la hipótesis de hombros.
- **Entrega verificable:** nuevo script de afinado que carga el blend rest v03 sellado sin modificarlo, aplica en memoria una hipótesis de brazos+piernas/tronco con los pivotes limpios, guarda una copia de trabajo y renders privados en `build/pose_afinada_v03/`; evaluación de IoU con cámara registrada y similitud ortográfica general; manifiesto con hashes y límites. No se modifican candidato ni estado.
- **Prueba de aceptación técnica:** (1) blend rest v03 y fuente/estado sin cambios; (2) pose aplicada sólo por canales de armadura, sin mover vértices de rest ni shape keys; (3) render frontal y lateral reales; (4) medir si mejora IoU crudo y ajustado sobre la pose de hombros v03; (5) registrar parámetros, hashes y límites. No se exige que una hipótesis gane: un empeoramiento se publica y se descarta. La aprobación es de ejecución/registro, no estética/anatómica.
- **Prueba en la app nativa:** no se toca la UI; sigue sin declararse prueba nativa.
- **Método de medición de precisión:** armadura limpia v03 ya verificada; rotaciones articuladas en hombros/caderas/otras, render RGBA real Cycles CPU y máscaras foreground privadas existentes. IoU crudo con cámara registrada y similitud ortográfica global2D (escala,traslación,rotación) como en V02. Sin nueva segmentación ni IA.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI de producto sigue bloqueada.
- **Porcentaje y casos:** controles técnicos de integridad,render,evaluación; se publican todos los candidatos probados,incluidos los que empeoran. No se convierte un IoU en porcentaje de aprobación anatómica.
- **Herramientas existentes:** `t3_rig_limpio_v03_rest.blend`, `blender_t3_rig_limpio_v03.py`, `blender_t3_render_contraste_pareto.py`, `trazo_evaluar_pose_camara_general.py`, máscaras/landmarks privados. No se rehace el rig limpio ni se toca el rig fuente.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** R7 0/368233 sin tocar.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / AFINADO_POSE_SOBRE_RIG_LIMPIO_V03 / NO_APLICADO`

## Límites declarados antes de probar
- Sólo es una pose 2D de desarrollo; el IoU completo incluye pelo/auxiliares/forma distinta y no es medida anatómica. La cámara ortográfica general es una similitud2D, no una cámara3D validada.
- Los pivotes limpios son estimaciones por pesos. Se permite rotar `upperarm01`, `upperleg01`, `lowerleg01`, `spine05`/`spine01` como impulsores, no huesos01 antiguos ni auxiliares02.
- Se probarán pocas combinaciones seleccionadas a partir del error por bandas; no barrido ciego. Todo en build y reversible.

## Registro de alcance
- `PRODUCTO` en desarrollo: refinamiento de pose/cámara sobre rig experimental en copia. No es aplicación al activo, ni R1–R6/R7, ni entrega nativa.

## Error inicial por zonas y barrido acotado
- Sobre el render de hombros v03 (frontal0.5056,lateral0.7624 de IoU crudo), el error se concentra en extremidades inferiores: banda frontal500–700px IoU0.2212 y700–768px0.0; banda lateral500–700px IoU0.6791 con el render más estrecho que la referencia. Las bandas de torso/brazos eran sensiblemente mejores. Esto justificó probar aducción de caderas con el pivote limpio y no seguir deformando el hombro antiguo.
- Nuevo `tools/blender_t3_pose_afinar_v03.py` SHA-256 `76b288bee037d7c3bd5ec871f834954e0dc9580550fecadcff98005197e512fc`. Carga `build/rig_limpio_v03/t3_rig_limpio_v03_rest.blend` (SHA`76de9f8c…1e6611`) en modo sólo lectura, no toca morphs y aplica matrices de mundo a `upperarm01.L/R` y `upperleg01.L/R` sobre los pivotes reconstruidos. Los ensayos se conservan en `build/pose_afinada_v03/pruebas/` y los renders/hoja son privados.
- **Barrido de caderas** manteniendo brazos en Y±35° y retroceso X25°. IoU crudo frontal/lateral:

| Aducción de cadera L+ / R− | Frontal | Lateral |
|---:|---:|---:|
| 0° (sólo hombros) |0.5056|0.7624|
| 8° |0.6196|0.7636|
| **12°** |**0.6942**|**0.7639**|
|16°|0.6634|0.7638|
|20°|0.6235|0.7634|

  12° es el mejor del barrido: acerca rodillas/ tobillos sin cruzarlos ni colapsar la silueta. La ganancia grande es frontal; lateral casi no cambia porque la rotación Y es principalmente en el plano frontal.
- Con cadera12° se probaron giros de brazo `upperarm01` Y±38–50° y retrocesos X15–30°. El máximo de IoU crudo fue a Y±48°, X20° (frontal0.7645,lateral0.7702), pero la revisión visual privada mostró las manos demasiado pegadas/superpuestas al contorno de la cadera desde Y≈44–46°, y no se acepta sólo porque suba el número. Se elige la hipótesis más contenida **brazos Y±40°, retrocesoX20°, caderas Y±12°**, con manos visibles junto al cuerpo y sin el acodamiento antiguo.

## Hipótesis elegida y cámara general
- Script de pose RC0. Copia `build/pose_afinada_v03/t3_pose_afinada.blend` SHA-256 `4a86f9ddff27bec9583e1b4166a1c69db784c367b4c7d21f33a240c9d4371b69`; reabierta con Blender5.3: `TrazoRigLimpio_v03` sigue siendo única armadura y padre/modificador; `upperarm01.L/R` y `upperleg01.L/R` conservan `matrix_basis` no identidad, tronco/cuello apagados. Se movieron12042vértices>1mm, máximo392.2212mm. Manifiesto `build/pose_afinada_v03/POSE_AFINADA_MANIFEST.json` SHA-256 `33f4056eadaaae7e5ac870c6f26b962be8a0a62cec7da79e1ba141d4552c4f89`.
- Renders reales privados: frontal `pose_afinada_front.png` SHA`4c74f5b54afbff32a50c592d9e663e15f585e55c2528a5475708513f31db7329`; lateral `pose_afinada_lateral.png` SHA`db637fbd0aaabac0f7566b8c657aa613245baea7a2e29b0f7fab1be7f878eafc`. Hoja de comparación privada `pruebas/hoja_afinada_privada.png`. La malla visible no muestra el acodamiento anterior; los brazos caen a los lados, piernas casi juntas en frontal.
- Evaluador actualizado `tools/trazo_evaluar_pose_camara_general.py` SHA-256 `d213334da590bee4ac3d554f57be8e570ad2c6481d7966c60f1e47dcc03f26fb`; resultado nuevo `build/pose_afinada_v03/EVALUACION_POSE_CAMARA_V03.json` SHA-256 `75ba2229447e4d87463b2e2531d5989bb221cd2598e5b60360e4b26009c245e7`. Se conserva V02 previo.

| Caso | Frontal crudo → ajustado | Lateral crudo → ajustado |
|---|---:|---:|
| Reposo |0.4792→0.5576|0.7374→0.7937|
| Rig limpio v03, sólo hombros |0.5056→0.5818|0.7624→0.8180|
| **Pose afinada: hombros40°/X20°, caderas12°** |**0.7448→0.7556**|**0.7709→0.8238**|

- **Mejora:** frente al reposo, IoU crudo +0.2656 frontal y+0.0335 lateral; frente a sólo hombros v03 +0.2392 frontal y+0.0085 lateral. Con mejor similitud general: +0.1980 frontal/+0.0301 lateral vs reposo, y+0.1738/+0.0058 vs hombros v03. Precisión/recall del render elegido: frontal precisión0.9386/recall0.7829; lateral0.9339/recall0.8154. No se esconde que el ajuste de cámara añade poco al frontal porque la pose ya se acerca al encuadre registrado.
- **Cámara óptima para la pose afinada:** frontal escala relativa×1.0273 (459.65px/m frente a447.42 registrada), traslación(1.68,2.72)px, rotación−0.544°; lateral escala×1.1468 (701.44px/m frente a611.67), traslación(8.60,15.18)px, rotación1.088°. La cámara frontal ya está casi alineada con el registro mamario (×1.027), gran mejora frente a×1.26 del reposo; lateral aún necesita×1.147, indicando que la proporción/volumen lateral de T3 no coincide y no se corrige con rotar sólo articulaciones. Ninguna cámara ni compensación de escala se aplica al candidato.
- **Límites:** el IoU sigue~0.756 frontal y~0.824 lateral con ajuste; incluye pelo/pose/proporción no idénticos y no valida mama ni anatomía. No se probó aún rotación de codo/ rodilla/tronco para refinar más; no hay perspectiva ni pose3D validada. La copia es experimental en build; fuente aplicada/estado intactos y no se han aplicado dosis ni exportado al editor.

## Resultado
- **Completado:** nueva pose afinada real sobre rig limpio v03, elegida tras barrido acotado y revisión de artefactos; bloque de caderas y brazos corregido, render privado y recalibración general2D. Mejora simultánea en ambas vistas respecto a reposo y hombros v03.
- **Pendiente:** afinar codo/rodilla/tronco y perspectiva si se busca más IoU; evaluar el frente morfológico después de pose/cámara; no aplicar al candidato/app ni declarar validación. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
