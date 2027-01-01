# Reporte — 2026-12-28 — T3-RGB: rig limpio v03, tronco, cuello y cabeza

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; extender el rig limpio v02 a la cadena espinal, cuello y cabeza usando geometría/pesos reales, dentro del objetivo activo de la ronda2.
- **Fase del PLAN_PRODUCTO:** `4` — prototipo de pose/cámara en build; T3 NO APROBADO.
- **Historia de usuario / objetivo:** continuar el rig limpio pedido; brazos y piernas ya tienen pivotes reconstruidos y aislados, falta el tronco/cuello/cabeza antes de considerar el rig limpio corporal. Se crea v03 en nueva copia y se prueba reposo y cadena.
- **Entrega verificable:** `tools/blender_t3_rig_limpio_v03.py`; blends nuevos en `build/rig_limpio_v03/`; manifiesto `RIG_LIMPIO_V03.json` con pivotes espinales, reposo exacto, pruebas de cadena de tronco/cuello y las8pruebas previas de miembros; renders privados de la pose de brazos con rig extendido. No se modifica el estado ni el candidato aplicado.
- **Prueba de aceptación:** (1) nueva armadura v03/parent/modificador; (2) reposo conserva19 158vértices; (3) las8 pruebas de brazos/piernas siguen aisladas; (4) girar huesos del tronco mueve su descendencia y no mueve piernas exclusivas; (5) girar cuello/cabeza no mueve piernas ni tronco sin esos pesos; (6) blends reabren y fuente/estado quedan intactos. El número de controles es6; no se mide aprobación anatómica.
- **Prueba en la app nativa:** no se toca la UI; prototipo externo en build, no suficiente PRODUCTO.
- **Método de medición de precisión:** pivotes por centroides ponderados de transición de pesos reales entre segmentos consecutivos; vértices evaluados Blender5.3; pruebas geométricas de desplazamiento. Sin IA ni nueva segmentación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; **R7 0/368233**; UI de producto bloqueada.
- **Porcentaje y casos:**6/6 controles técnicos previstos. El éxito no declara realismo ni exactitud anatómica.
- **Herramientas existentes que reutilizo:** `blender_t3_rig_limpio_v02.py` y sus blends/artefactos sellados; pesos reales T3; cámara/renders previos. v01/v02 se conservan.
- **¿Usa relieve/hull/marcas de la elfa?** No. Marcas2D: R7 0/368233 sin tocar.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RIG_LIMPIO_V03_TRONCO_EN_BUILD / NO_APLICADO`

## Límites declarados
- Se reconstruyen drivers espinales, cuello y cabeza; huesos faciales finos y dedos/toes mantienen herencia/pesos sin exponerse como controles limpios independientes. No se llama rig completo de producción.
- Pivotes espinales se estiman por centros de transición de pesos (por ejemplo spine05→spine04 z≈0.9571m, spine02→spine01 z≈1.2314m, spine01→neck01 z≈1.4170m), no son landmarks radiológicos.
- La pose renderizada seguirá siendo la de hombros; tronco/cuello quedan en reposo hasta medir su efecto. No se aplica el rig al candidato ni a la app.

## Registro de alcance
- `PRODUCTO` en desarrollo: nueva armadura de trabajo en build. No sustituye validación anatómica ni prueba nativa.

## Ejecución y resultados
- Nuevo `tools/blender_t3_rig_limpio_v03.py` SHA-256 `7591f210c60f118f99c9dab18b2f68b4a2f84f7097dc327b326905e89bcfd977`, `py_compile` OK. Blender5.3 RC0 sobre la copia aplicada SHA`6246ee2c…d82c`; crea la nueva armadura **`TrazoRigLimpio_v03`** de163 huesos con los mismos grupos/pesos pero pivotes reconstruidos de brazos, piernas y cadena axial; reemplaza parent/modificador Armature en la copia y no guarda la fuente.
- Pivotes axiales por centro de transición de pesos: `spine05` aprox. z0.820→0.9571, `spine04`0.9571→1.0388, `spine03`1.0388→1.1183, `spine02`1.1183→1.2314, `spine01`1.2314→1.4170; cuello `neck01`1.4170→1.4452, `neck02`1.4452→1.4919, `neck03`1.4919→1.4963, `head`1.4963→1.65m. Los valores x,y están en el manifiesto y provienen de los centroides de transición ya medidos; no se inventan articulaciones faciales.
- **Reposo:**19 158 vértices evaluados; máximo vector desplazado respecto a la fuente **0.00032423mm**, redondeo float bajo el umbral previo0.005mm. La geometría neutra de T3 permanece.
- **Pruebas de cadena de miembros:** las8 de v02 se repitieron y siguen pasando con nube contraria en **0.0mm**.
- **Pruebas de cadena axial:** cada hueso girado8° respecto de X mueve su propia nube/descendencia y deja las piernas exclusivas (5055vértices con peso de pierna y sin pesos axiales/brazos) en **0.0mm**:

| Hueso axial | Vértices movidos | Nube propia | Piernas exclusivas | Tronco sin peso cuello/cabeza |
|---|---:|---:|---:|---:|
| `spine05` |14071|35.9957mm|0.0mm|—|
| `spine04` |13564|39.6051mm|0.0mm|—|
| `spine03` |13213|35.8421mm|0.0mm|—|
| `spine02` |12900|45.1238mm|0.0mm|—|
| `spine01` |12358|49.5085mm|0.0mm|—|
| `neck01` |5880|29.0090mm|0.0mm|0.0mm (2126v)|
| `neck02` |5870|23.7158mm|0.0mm|0.0mm|
| `neck03` |5757|13.8316mm|0.0mm|0.0mm|
| `head` |5757|35.6572mm|0.0mm|0.0mm|

  Los desplazamientos máximos totales están entre35.7 y128.9mm para8°, coherentes con giros de tronco/cuello; no atraviesan piernas. El tronco sin pesos de cuello/cabeza no se mueve al girar éstos.
- **Blends reabiertos:** `build/rig_limpio_v03/t3_rig_limpio_v03_rest.blend` SHA-256 `76de9f8c7870f931cc4fd50bb44a08226bab7819a7cc61356e11ed53ac1e6611`; `t3_rig_limpio_v03_pose.blend` SHA-256 `1f1b841e087142bd827b1667eaf2957a81ce772ed5dbcee1280cfb71e827d2f7`. Se comprobaron con Blender5.3: rig `TrazoRigLimpio_v03` único, padre/modificador correctos, reposo sin canales no identidad y pose con sólo los dos hombros rotados. Manifiesto `RIG_LIMPIO_V03.json` SHA-256 `bbe2db284249eb8ad2f762e92d620266db69d1031a34c09e75420f6c6903b8d2`.
- Renders privados de la misma pose de hombros con rig v03: frontal SHA`2b7c7bbb239db8fd1251301744dea371df886877e6c439b98fc59327d757b19b`, lateral SHA`2051c978bf5aa0f86b23b751fa82d2aced7b7dcedde3d8c32d72e28e0ce3e589`. La silueta cruda coincide con v01/v02 (IoU frontal0.5056, lateral0.7624) porque tronco/cuello/piernas siguen en reposo; la evaluación de cámara general vigente sigue siendo la V02: frontal ajustado0.5818,lateral0.8180. No se creó un nuevo ajuste de cámara porque el conjunto de píxeles no cambió.
- **Integridad:** fuente aplicada`6246ee2c…d82c` y estado editor`8c2a3dba…14bec` sin cambios; todo artefacto nuevo en build. No se aplicó al editor, GLB ni app.

## Resultado
- **Completado técnicamente en el alcance del rig de controladores principales:** `TrazoRigLimpio_v03` reconstruye17 impulsores (4brazos,4piernas,9 axiales) con reposo exacto, cadena aislada en todos ellos, blends reabiertos, pose y cámara iniciales medidas. Se conservan v01/v02 como historial.
- **Límites:** dedos de manos/pies, faciales finos y huesos auxiliares02 no son controles limpios independientes; mantienen herencia/pesos. La pose aún es una hipótesis (hombros35°/25°, resto neutro) y la cámara general no está validada; IoU completo sigue~0.58 frontal/0.818 lateral. No se desbloquea `measurement_fit=false`, R1–R6 no validados, R7 0/368233 ni T3 aprobado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
