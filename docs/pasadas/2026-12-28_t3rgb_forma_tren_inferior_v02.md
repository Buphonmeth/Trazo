# Reporte — 2026-12-28 — T3-RGB: segunda ronda acotada de forma de muslo y pantorrilla

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; continuar la campaña de forma/volumen previamente aceptada por el usuario y valorada visualmente favorable.
- **Fase del PLAN_PRODUCTO:** `4` — prototipo experimental en build; T3 NO APROBADO.
- **Historia de usuario:** tras la primera campaña el usuario indicó que el modelo experimental tiene «mucho mejor apariencia» y pidió «continua». Se amplía una ronda acotada usando sólo controles que pasaron R4/R5: profundidad de muslo bilateral y circunferencia de pantorrilla, ya presentes en el candidato experimental.
- **Entrega verificable:** nueva campaña Blender en copia sobre `t3_pose_afinada_forma_tren_v01.blend`, dosis adicionales y combinaciones pequeñas; renders privados, geometría de guardas y análisis; si mejora de forma real y no hay artefacto, nueva copia experimental en build y manifiesto. Nada al candidato principal/estado/app.
- **Prueba de aceptación técnica:** (1) baseline es la copia experimental previa sellada y misma pose/cámara; (2) sólo se modifican shape keys de profundidad de muslo/pantorrilla o controles ya aprobados en primera ronda; (3) R4/R5 se miden geométricamente con las mismas guardas duras0.25/0.50mm predeclaradas; (4) se cubre un rango pequeño de dosis y se inspeccionan renders; (5) se recomienda únicamente si mejora ambas siluetas, no reduce glúteo/muslo y no viola guardas; (6) se guarda sólo copia de build y se documenta. No se fuerza un ganador si no lo hay.
- **Prueba en la app nativa:** no se toca UI; sigue siendo prototipo externo en build.
- **Método de medición de precisión:** morfos reales de Blender5.3, geometría evaluada y proxies por bandas idénticos a primera ronda; renders RGBA reales Cycles con cámara registrada y referencia foreground privada existente. Sin IA/nueva segmentación. La valoración visual del usuario se registra como cualitativa, no como validación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI de producto bloqueada.
- **Porcentaje/casos:** todos los puntos OFAT y combinaciones acotadas se publican, incluidos negativos; no hay porcentaje de aprobación anatómica.
- **Herramientas existentes:** `t3_pose_afinada_forma_tren_v01.blend` SHA`29f74833…39afe` (baseline candidato experimental), `RESULTADO_CAMPANA_FORMA.json` primera ronda, `blender_t3_campana_forma_tren_inferior.py`, evaluación R4/R5 previa, máscaras privadas. Se conserva todo v01.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / SEGUNDA_RONDA_FORMA_TREN_INFERIOR_EN_BUILD / NO_APLICADO`

## Rango declarado antes de probar
- Base experimental: muslo profundidad bilateral `.289333` (candidato v01) y pantorrilla `.226675`. Se prueba sumar a muslo profundidad `+0.08,+0.16,+0.24` (valores finales `.369333,.449333,.529333`) y a pantorrilla `+0.07,+0.14,+0.21` (valores `.296675,.366675,.436675`), siempre uno a uno y con la otra dosis base.
- También se prueba `trazo_thigh_depth_sin_cadera_lateral_v1` +0.20,+0.40 sobre la base candidato, y como combinaciones: (a) muslo bilateral+.16 y pantorrilla+.14; (b) muslo bilateral+.16 y muslo enmascarado+.20; (c) muslo bilateral+.24 y pantorrilla+.14. Total ≤12variantes incluyendo baseline. No se cambian cintura/cadera/pecho/postura/cámara.
- Guardas duras iguales a ronda1: R4 ancho/profundidad cintura Δ≤0.25mm; R5 ancho cadera Δ≤0.50mm y, si crece,≤25% del máximo crecimiento glúteo/muslo; R2/R3 proxies no deben reducirse. Se permite mejora leve de R3 (más volumen) siempre que no haya artefacto visual ni R4/R5.
- Límite de inspección: si una dosis alta produce bultos, piernas desproporcionadas o deformación visible, se rechaza aunque IoU suba. La aprobación final estética es del usuario.

## Registro de alcance
- `PRODUCTO` en desarrollo: campaña morfológica experimental en build. No es activo aprobado ni sustituye validación anatómica.

## Ejecución de segunda ronda
- `tools/blender_t3_campana_forma_tren_inferior_v02.py` SHA-256 `6610575ea8072b547b8d27ef68d0a028627513123094d006a42788a8374ffcc9`; `py_compile` OK, Blender5.3 RC0. Lee el candidato experimental v01 SHA`29f74833…39afe` sin guardarlo, cambia sólo tres claves de muslo/pantorrilla (y el control enmascarado en dos OFAT), no toca pose/cámara/rig/estado. Geometría `build/campana_forma_tren_inferior_v02/CAMPANA_FORMA_GEOMETRIA.json` SHA-256 `42a7f71532e5bacbaf9ad0c89c24cca3b592e69d45631f782915796bb589d314`.
- `tools/trazo_evaluar_campana_forma_tren_inferior_v02.py` SHA-256 `41fc475d93cec04de2690135742d65c42a39620fb59653b4d1dbb2a7f4fb5a5a`; resultado `build/campana_forma_tren_inferior_v02/RESULTADO_CAMPANA_FORMA.json` SHA-256 `22892c08a8e2aa7997cd0f277fabdbba69ce45d1895364e2467bbb9c21691be3`. 12variantes,24renders privados, mismas guardas R4≤.25mm/R5≤.50mm y no reducción de proxies R2/R3.

| Variante adicional sobre v01 | IoU frontal | IoU lateral | Δ frontal vs v01 | Δ lateral vs v01 | R4/R5 |
|---|---:|---:|---:|---:|---|
| base v01 |0.74513|0.77646|—|—|pasa|
| muslo profundidad bilateral +.08 |0.74513|0.77924|0|+.00279|pasa|
| muslo profundidad bilateral +.16 |0.74513|0.78197|0|+.00552|pasa|
| muslo profundidad bilateral +.24 |0.74513|0.78481|0|+.00835|pasa|
| pantorrilla +.07 |0.74535|0.77648|+.00022|+.00002|pasa|
| pantorrilla +.14 |0.74544|0.77648|+.00031|+.00002|pasa|
| pantorrilla +.21 |0.74554|0.77648|+.00041|+.00002|pasa|
| muslo enmascarado +.20 |0.74513|0.77810|0|+.00165|pasa|
| muslo enmascarado +.40 |0.74513|0.77981|0|+.00335|pasa|
| combo muslo bilateral+.16, pantorrilla+.14 |0.74544|0.78199|+.00031|+.00554|pasa|
| combo muslo bilateral+.16, enmascarado+.20 |0.74513|0.78356|0|+.00710|pasa|
| **combo muslo bilateral+.24, pantorrilla+.14** |**0.74544** |**0.78483** |**+.00031** |**+.00837** |**pasa**|

- Se recomendaron dos combinaciones; se elige la de mayor mejora simultánea `combo_muscle024_calf014`. Frente a v01 gana+.00031 frontal/+ .00837 lateral; frente a la pose afinada original (sin cambios de forma) acumula+.00066 frontal/**+.01394 lateral**. Cambian215px de alfa frontal y889px lateral vs v01. La ganancia frontal sigue siendo muy pequeña; la lateral es modesta pero consistente con varias dosis OFAT monótonas.
- En la variante elegida, respecto a v01: ancho y profundidad de cintura **0.0mm**; ancho de cadera **0.0mm**; media posterior glútea recorre +0.977mm (aumento, no reducción) y profundidad de muslo **+15.480mm**; ancho de pantorrilla **+1.620mm**. Pasan R4/R5/R2/R3-proxy. No aparecen en las máscaras cambios de frente por muslo (0px de ancho frontal de muslo; el motor de profundidad es sagital); la pequeña ganancia frontal viene de pantorrilla y no de cintura/cadera.
- **Inspección visual:** se revisaron frontal y lateral privados de la dosis elegida; las piernas se ven más llenas y no se aprecian bultos, colapso ni deformación gruesa en la vista disponible. Es inspección cualitativa limitada, no validación estética ni anatómica; el usuario valoró favorablemente la dosis anterior v01, esta dosis nueva no tiene todavía su revisión.

## Copia experimental v02
- `tools/blender_t3_forma_candidata_tren_inferior_v02.py` SHA-256 `148bd807504156bac7f10e086c140ce8185c18bb47695eaeba2612114314be8a`; BlenderRC0. Suma sobre v01 `l/r-upperleg-scale-depth-incr +.24` y `measure-calf-circ-incr +.14`, sin tocar otras claves. Valores finales:
  - `l-upperleg-scale-depth-incr` **0.529333**
  - `r-upperleg-scale-depth-incr` **0.529333**
  - `measure-calf-circ-incr` **0.366675**
  - Respecto a la pose afinada original esto supone muslo bilateral `.129333→.529333` (+.40 total) y pantorrilla `.156675→.366675` (+.21 total).
- Copia `build/campana_forma_tren_inferior_v02/t3_pose_afinada_forma_tren_v02.blend` SHA-256 `39f8c9355e11cf7c5e6e4e3e66146c6d343c08398439fe48e246936b71c8a218`; reabierta con Blender: `TrazoRigLimpio_v03`,90shape keys, pose de hombros/caderas persiste y los tres valores coinciden. Manifiesto `build/campana_forma_tren_inferior_v02/FORMA_TREN_CANDIDATO_V02.json` SHA-256 `6d863d4897f9bcdb919ab6faa12c55f67eab385bbe038f84b5ec412f55a2be82`. Respecto a v01 cambian1017vértices>1mm, máximo9.240mm,RMS.769mm. Sigue siendo una copia de build, no aplicada al editor/app/GLB.
- **Decisión:** v02 es la nueva copia experimental recomendada por la campaña; v01 se conserva y sigue siendo la que el usuario inspeccionó favorablemente. La mejora sigue siendo conservadora y no resuelve el gran déficit lateral. No se tocan estado`8c2a3dba…14bec`, candidato aplicado`6246ee2c…d82c`, rig/pose base; T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
