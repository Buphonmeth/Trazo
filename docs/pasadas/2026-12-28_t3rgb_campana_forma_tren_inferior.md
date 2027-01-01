# Reporte — 2026-12-28 — T3-RGB: campaña acotada de forma/volumen del tren inferior

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; aplicar la recomendación aceptada por el usuario: campaña acotada de forma/volumen de glúteo y muslo sobre rig limpio/pose afinada, con guardas R4/R5 antes de puntuar siluetas.
- **Fase del PLAN_PRODUCTO:** `4` — variante experimental en desarrollo; T3 NO APROBADO.
- **Historia de usuario:** tras descartar más giros de rodilla por ganancia despreciable, el usuario dice «pues tu recomendacion suena bien, aplicala». Se ejecuta una campaña nueva en copia de build, no se aplica al estado ni a la app.
- **Entrega verificable:** script de campaña que carga la pose afinada v03 sellada, prueba un conjunto acotado de morphs nativos/custom de glúteo y muslo en memoria, calcula guardas geométricas R4/R5 y renderiza frontales/laterales privados; analizador de alfa con IoU crudo respecto a las referencias privadas; resultados y, si procede, copia de trabajo de la variante más prometedora en build. Nada se promete aprobado.
- **Prueba de aceptación técnica:** (1) baseline y todas las variantes usan mismo rig/pose/cámara, sólo cambian valores de shape keys autorizados; (2) cada variante tiene dos renders reales privados y métrica de silueta; (3) R4 y R5 se evalúan geométricamente antes de recomendar; (4) se candidatos que violen R4/R5 o empeoren glúteo/muslo se marcan y no se promocionan; (5) estado/fuente/pose base sin cambios; (6) documentar aunque ningún candidato sea útil. No es aprobación anatómica.
- **Prueba en la app nativa:** no se toca UI; prototipo experimental en build, no suficiente producto.
- **Método de medición de precisión:** pesos/shape keys reales de la copia candidata; vértices evaluados para proxies geométricos de cintura, cadera, glúteo/muslo; renders RGBA reales con la cámara registrada y máscaras foreground privadas existentes. R4/R5 se tratan como invariantes duros predeclarados; el IoU de silueta es sólo guía, no verdad anatómica. Sin IA ni nueva segmentación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI de producto bloqueada.
- **Porcentaje/casos:** todos los controles y combinaciones acotados se evalúan; no hay % de éxito anatómico. Se publican todos los resultados incluidos negativos; una ganancia de IoU con violación R4/R5 es rechazada.
- **Herramientas existentes:** `t3_pose_afinada.blend` pose v03, `t3_rig_limpio_v03_rest.blend`, morphs nativos/custom ya existentes en la copia aplicada, renders y evaluación previa, `RASGOS_DUROS.md`. No se generan claves nuevas ni se aplican dosis desde estado.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / CAMPANA_FORMA_TREN_INFERIOR_EN_BUILD / NO_APLICADA`

## Guardas y candidatos predeclarados antes de medir
- **Radio de acción:** sólo glúteo/muslo/pantorrilla; se mantienen intactos pecho, cintura directa (no se usan controles waist), hips-scale y tobillos. Pares L/R de muslo se cambian juntos para conservar simetría.
- **R4 cintura independiente:** proxy de ancho y profundidad de banda de cintura (z≈0.94–1.00m según malla de reposo) no puede cambiar más de **0.25mm** respecto a la pose base. Si supera, candidato etiquetado R4_FAIL y no promocionado.
- **R5 cadera no crece como otras partes:** proxy de ancho frontal de cadera (banda z≈0.76–0.86m) no puede ganar más de **0.50mm** y, si gana algo, su crecimiento debe ser ≤25% del crecimiento del proxy de proyección glútea o de ancho/profundidad de muslo. Si no, R5_FAIL y no promocionado. Se reportan por separado los deltas de cadera, glúteo y muslo.
- **R2/R3 no empeorar:** un candidato que reduzca la proyección glútea o el volumen proxy de muslo por debajo de la pose base queda etiquetado y no se recomienda, aunque suba IoU.
- **Capa de silueta:** IoU frontal y lateral completos con cámara registrada (sin nueva calibración por candidato), frente al baseline de pose afinada v03 (0.7448 frontal/0.7709 lateral). Se exige mejora simultánea de ambos para recomendar.
- **Candidatos OFAT (máximo 13 renders-pareja):** baseline; `trazo_glute_scale_v1` +0.15,+0.30 (actual0); `buttocks-volume-incr` +0.15,+0.30 (actual1.0); `trazo_thigh_depth_sin_cadera_lateral_v1` +0.20,+0.40 (actual1.0); `l/r-upperleg-scale-depth-incr` +0.08,+0.16 (actual.1293); `l/r-upperleg-muscle-incr` +0.10 (actual.2); `measure-thigh-circ-incr` +0.10 (actual.34); `measure-calf-circ-incr` +0.07 (actual.1567). Si una dirección es favorable y no viola guardas, se permite una única combinación acotada de hasta dos controles; no búsqueda abierta ni más de una ronda de combinación sin nueva revisión.
- **Qué no se hace:** no se tocan hips-scale/waist/pecho/pose/cámara, no se sube nada al estado editor, no se exporta GLB ni se afirma R1–R6/R7.

## Registro de alcance
- `PRODUCTO` en desarrollo: campaña morfológica experimental en build con invariantes duros. No es entrega final nativa ni validación de medidas de la base.

## Ejecución y guardas
- `tools/blender_t3_campana_forma_tren_inferior.py` SHA-256 `b185245ef0510d1d305adda8dbad282637f74c86505f833f120a73bbad5f4dd1`; `py_compile` OK. Carga `build/pose_afinada_v03/t3_pose_afinada.blend` SHA`4a86f9dd…371b69` en memoria y no lo guarda. El bug propio inicial de buscar `head` como shape key se detectó antes de medir y se corrigió; las mediciones válidas son la campaña final. Cambia sólo las nueve claves de tren inferior autorizadas; no toca pose/cámara/rig/pecho/cadera/waist.
- 13variantes en un único proceso Blender (baseline,10 OFAT y una combinación permitida),28 renders RGBA privados. `CAMPANA_FORMA_GEOMETRIA.json` SHA-256 `0184ec9586c5bd827152378a28e7fecd16d12ace99e31eafea3bca7f0aa803bc`. Cada variante registra claves finales, proxys por bandas, desplazamiento RMS/máx y deltas frente a baseline. El pose input y estado no cambiaron.
- `tools/trazo_evaluar_campana_forma_tren_inferior.py` SHA-256 `c43568a72c9c49bba6914471ed8bf8ef9f70e124c3c48ef5a71a27207a7091f5`; resultado `build/campana_forma_tren_inferior/RESULTADO_CAMPANA_FORMA.json` SHA-256 `05d5761869ff7d940cffcc6c359f5c7e5eab680d961765fcaf08f2b7d699df1c`. Comprueba SHA de los renders, calcula IoU frente a máscaras privadas y aplica guardas predeclaradas.

| Candidato | IoU frontal | IoU lateral | Δ frontal | Δ lateral | R4 | R5 | Decisión |
|---|---:|---:|---:|---:|---|---|---|
| base pose afinada |0.74478|0.77089|—|—|—|—|referencia|
| glúteo local +0.15/+0.30 |0.74479|0.77107/0.77127|~0|+.00018/+.00038|pasa|pasa|efecto ~1px, dentro del ruido de antialias; insuficiente|
| glúteo nativo +0.15/+0.30 |0.74525/0.74549|0.77177/0.77238|+.00047/+.00071|+.00088/+.00148|**FALLA** (+1.24/+2.49mm ancho cintura)|pasa|NO promocionar por R4|
| profundidad muslo enmascarada +0.20/+0.40 |0.74478|0.77252/0.77413|0|+.00163/+.00324|pasa|pasa|mejora sólo lateral|
| profundidad muslo bilateral +0.08/+0.16 |0.74478|0.77358/0.77643|0|+.00269/+.00554|pasa|pasa|mejora sólo lateral|
| músculo muslo bilateral +0.10 |0.74607|0.77249|+.00129|+.00160|pasa|**FALLA** (+2.261mm ancho cadera)|NO promocionar por R5|
| circunferencia muslo +0.10 |0.74725|0.77347|+.00246|+.00258|pasa|**FALLA** (+1.023mm ancho cadera)|NO promocionar por R5|
| pantorrilla +0.07 |0.74513|0.77092|+.00035|+.00003|pasa|pasa|mejora frontal mínima, lateral no|
| **combo profundidad muslo +.16 y pantorrilla +.07** |**0.74513**|**0.77646**|**+.00035**|**+.00557**|**pasa**|**pasa**|**única recomendada para copia build**|

- La guarda R4 falló en volumen nativo de glúteo: ancho de cintura +1.243mm(+.15) y+2.486mm(+.30), profundidad+3.240/+6.480mm. R5 falló en músculo/circunferencia de muslo porque el ancho de cadera subió2.261/1.023mm frente al máximo permitido0.50. No se reinterpretaron las guardas tras ver el IoU.
- Los candidatos de profundidad de muslo y pantorrilla no mueven ancho/profundidad de cintura ni ancho de cadera: deltas **0.0mm**. En la combinación recomendada, proxies: glúteo medio y +.651mm (no reduce), profundidad de muslo +10.320mm, pantorrilla +.810mm; R2/R3 no empeoran. La mejora lateral es real pero **pequeña**: +0.00557 IoU (0.77646 frente0.77089) y591px de máscara cambian; frontal +0.00035 y111px. No resuelve el gran déficit lateral descrito; es un avance conservador y compatible con no ensanchar cadera.
- Observación de sensibilidad: `trazo_glute_scale_v1` sí mueve vértices (RMS glúteo .443/.886mm,máx1.17/2.35mm), pero los proxies de máximo contorno no cambian y el efecto en máscara queda en~1px/ruido de antialias; no se recomienda. Se añadieron después del primer barrido proxies de desplazamiento RMS/máx para no confundir “sin efecto en máximo” con “sin deformación”.

## Copia experimental sellada
- `tools/blender_t3_forma_candidata_tren_inferior_v01.py` SHA-256 `19fcfed89c4f8d74643e23226e4f9541caa4ddd6f4eb1ed585fb5ed6c44a9623`; Blender5.3 RC0. Sobre la pose afinada cambia únicamente:
  - `l-upperleg-scale-depth-incr` 0.129333→**0.289333** (+.16)
  - `r-upperleg-scale-depth-incr` 0.129333→**0.289333** (+.16)
  - `measure-calf-circ-incr` 0.156675→**0.226675** (+.07)
- Copia `build/campana_forma_tren_inferior/t3_pose_afinada_forma_tren_v01.blend` SHA-256 `29f74833cb3e517666b01bba4c728c787af35fd7de174657bf302ac0e1399afe`. Reabierta por Blender: `TrazoRigLimpio_v03`,90 shape keys, pose de hombros/caderas persiste, valores de las tres claves coinciden. Manifiesto `build/campana_forma_tren_inferior/FORMA_TREN_CANDIDATO_V01.json` SHA-256 `ed5d0b0aeb2afafacbf019340e7bd20d3ffa506174e39221c6d3ee0817d1b7b5`. Geometría:632vértices>1mm,desplazamiento máximo6.160mm,RMS0.499mm. Renders privados de la campaña con prefijo`privadas/combo_upperleg_depth016_calf007_{front,lateral}.png`; revisión visual privada no muestra artefactos gruesos, sólo cambio sutil de volumen.
- **No aplicado:** estado editor, candidato en`assets/models`, GLB, app. SHA estado`8c2a3dba…14bec`, pose base`4a86f9dd…371b69`, fuente`6246ee2c…d82c` intactos. La copia nueva es sólo un candidato experimental en build para revisión.
- **Límites:** la ganancia de silueta es modesta; no demuestra mejora anatómica, R2/R3/R4/R5 no validados formalmente, R7 0/368233 y R1–R6 no validados. `measurement_fit=false`; T3 NO APROBADO. Se recomienda revisar el candidato en build y no aplicarlo al modelo principal sin nueva validación morfológica/anatómica y decisión del usuario.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
