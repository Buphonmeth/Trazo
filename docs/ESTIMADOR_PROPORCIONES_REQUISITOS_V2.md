# Estimador de proporciones T2 v2 — capacidades exigidas y plan de diagnóstico

**Fecha:** 2026-12-23. **Origen:** precisión del usuario después de la Parte 3/T2 v1:
«hay que tomar en cuenta que necesitamos un estimador con mejores capacidades».

**Estado:** línea activa de diagnóstico/diseño. No es una aprobación de resultados
ni cambia los umbrales ya fallados por T2 v1. La base T3 sigue siendo activo de
desarrollo NO APROBADO (`measurement_fit=false`, R1–R6 sin validar, R7 0/368233).

## 1. Lectura correcta de la decisión A

La opción A cerró **T2 v1**, el prototipo concreto de la Parte 3:
optimizador Powell, observación de una sola silueta binaria por vista y 12
morphs, que obtuvo 4/6. Ese prototipo no se promueve, no se pule a ciegas y sus
umbrales no se tocan.

La opción A **no cierra la necesidad del estimador**. El usuario requiere ahora
un estimador con mejores capacidades. T2 v1 queda como primera línea base y
fuente de diagnóstico; T2 v2 es la siguiente línea de trabajo. T3 real y la
integración en app siguen en pausa hasta que exista un estimador suficiente.

## 2. Qué se aprendió de T2 v1

- Pasaron 4/6 estados: S00, S01, S04 y S05.
- **S02 caderas/glúteos falló en forma y en silueta:** error geométrico máximo
  18,84 mm, holdout mínimo 0,979021. El control `measure-hips-circ-incr` terminó
  en 0,9996 frente a 0,92 verdadero. Es el fallo principal de capacidad.
- **S03 piernas quedó cerca pero no suficiente:** holdout mínimo 0,994204 frente
  a 0,995; su error geométrico máximo 2,156 mm sí habría pasado.
- El estimador observó **solo la silueta**, perdiendo información interna que
  distingue volúmenes y proporciones que se solapan en el contorno.
- La optimización Powell con rasterizado ×4 era gruesa y de presupuesto
  limitado: parte del error pudo ser de mínimos locales o de una función
  objetivo mal alineada con la evaluación ×8, no solo falta de información.
- Seis estados sintéticos sirven de primera prueba, pero **no demuestran
  capacidad general** de estimación ni de extrapolación a vídeo.
- No devolvía incertidumbre, cobertura de observación ni abstención controlada.

### Resultado medido del Paso 0 (2026-12-23)

El diagnóstico reproducible (`tools/trazo_diagnose_t2_v1.py`, informe
`docs/references/motor_proporciones/diagnostico_t2_v1/INFORME_DIAGNOSTICO.md`)
precisó las causas:

- **S02 y S03 fallaron por optimización subóptima respecto a la propia función
  de v1:** la verdad obtiene mayor IoU fit ×4 que el estimado (S02 0,993707 vs
  0,988846, brecha +0,004860; S03 0,993933 vs 0,993050, brecha +0,000883). La
  silueta fit sí contiene señal para acercarse; Powell no la encontró.
- **El objetivo ×4 estaba desalineado con la evaluación fina ×8:** en los cuatro
  estados aprobados (S00, S01, S04, S05), el estimado supera a la verdad en ×4
  pero pierde frente a ella en ×8. El «éxito» dentro de umbral no equivale a
  recuperar la forma exacta.
- **Hay cruce de controles:** S02 empeoró `measure-waist-circ-incr` +0,7352
  respecto a la verdad e intentó compensar caderas con otras claves. S05 aprobó
  con errores +0,2304/+0,2515 en dos controles opuestos que se compensan.
- **Los seis Powell terminaron con presupuesto agotado**, no convergieron.
- Auditoría de 16 componentes: **7 CUMPLE, 3 PARCIAL, 6 NO CUMPLE**. Se
  conservan banco, T1, base lineal de morphs, validación real en Blender,
  aislamiento de verdad, criterio predefinido e integridad. Se reemplazan como
  base del estimador: observación solo-silueta, objetivo ×4, Powell con ese
  presupuesto, recuperación sin regularización, ausencia de incertidumbre y
  falta de generalización a estados nuevos.

### Resultado del Paso 1 — observaciones enriquecidas (2026-12-23)

- `tools/trazo_build_observations_v2.py` generó `observaciones_v2/` para las72
  vistas: cobertura alpha sin binarizar, contornos densos ×4, 256 landmarks
  anónimos de frontera por vista (18 432) y barrido completo por intervalos.
- Validación **6/6 O1–O6**. Reconstrucción por contorno: IoU mínimo
  **0,99997254**, medio0,99999731. Landmarks a ≤1,4 px de la frontera (umbral
  1,5). Intervalos por fila reconstruyen exactamente la máscara.
- Esto reemplaza la **entrada binaria de una sola máscara** por una observación
  de contorno más rica. **C1 sigue parcial:** faltan landmarks semánticos con
  score y retícula interna visible; todavía no hay estimador v2.

### Revisión de módulos existentes (2026-12-23)

Se revisaron186 scripts de `trazo/tools/`; el informe está en
`docs/references/motor_proporciones/REVISION_MODULOS_REUTILIZABLES_T2V2.md`.
- **Reutilizar directamente:** `trazo_fit.detect_landmarks` (RTMW local)
  devolvió23/23 landmarks score≥0,5 e in_frame en3/3 vistas nuevas de T3;
  `trazo_fit.compare_landmarks` para error semántico por regiones y
  `trazo_coordinate_contract` (self-test3/3) para separar2D de3D.
- **Método adaptable:** TrazoConsensus (aceptar solo mejoras LOO y no contar
  derivados como independientes), auditorías de mediciones, quality tiers de
  landmarks y anotaciones de triángulos para construir aristas visibles.
- **No usar como verdad:** `trazo_multiview_calibrate` (in-sample),
  correspondencias TPS/referencias rechazadas, `inverse_wireframe_check`
  circular, wireframes2D como3D, línea anatómica congelada.
- **Siguiente uso:** añadir landmarks semánticos RTMW a las72 vistas de
  `observaciones_v2`; después objetivo alineado×8 y arquitectura nueva.

### Resultado A1 — landmarks semánticos RTMW (2026-12-23)

- Se registró antes el plan de control [`PLAN_ACCION_T2V2.md`](PLAN_ACCION_T2V2.md).
- `tools/trazo_add_semantic_landmarks_rtmw.py` cargó Wholebody local una sola
  vez (offline, onnxruntime CPU) y procesó las72 vistas:
  **72/72 disponibles, 1656/1656 puntos con score≥0,5 e in_frame**, 23 por
  cada vista; score mínimo0,56771, máximo1,03167 crudo. Se guardaron72 NPZ
  crudos de133 keypoints/scores, manifiesto y validación **PASA6/6**.
- Archivos: `docs/references/motor_proporciones/observaciones_v2/semantic_landmarks/`.
- **C1 semántico**: ya existe observación semántica con score; no es aún verdad
  anatómica. Queda pendiente A2 retícula interna visible, después B/C/D/E.

### Resultado A2 — retícula interna visible (2026-12-23)

- `tools/trazo_build_visible_reticle_v2.py` construyó la retícula interna visible
  desde el banco del T3 rigado actual: z-buffer de ids a2×, caras frontales/
  traseras y aristas visibles/internas ocluidas. **PASA6/6 R1–R6.**
-72/72 vistas; recall z-buffer vs GT≥0,998411; IoU≥0,983078;0 píxeles visibles
  fuera de GT+1. Aristas internas visibles entre3636 y6868 por vista; ≥99,958 %
  de sus píxeles dentro de silueta y0 fuera de GT+1.
- Archivos: `docs/references/motor_proporciones/observaciones_v2/internal_reticle/`.
- **C1 observacional queda cubierto en el banco sintético:** cobertura suave,
  contornos, landmarks anónimos de frontera,23 landmarks semánticos RTMW con
  score y retícula interna visible con profundidad/oclusión. Sigue pendiente
  demostrar que un estimador v2 usa esas señales y generaliza; el paso activo
  es B (objetivo alineado×8).

### Resultado B — objetivo fino×8 alineado (2026-12-23)

- `tools/trazo_objective_v2.py` implementa `ObjectiveV2.evaluate/loss` con
  cobertura×8+alfa suave: pérdida soft Dice fina y métrica hard IoU×8.
- **B1–B6 PASA6/6.** En los6 estados la verdad supera a v1 en soft Dice y en
  hard IoU×8; en los5 estados no base también supera a la base. S00
  base=verdad>v1. `hard_iou8` de la verdad coincide exactamente (diff0,0) con la
  evaluación real auditada del banco.
- La verdad solo se lee en el CLI de auditoría; `ObjectiveV2.evaluate/loss` no
  reciben ni consultan verdad. El viejo objetivo×4 de `trazo_proportion_estimate.py`
  queda como legado congelado de v1; las pasadas nuevas usarán `ObjectiveV2`.
- **Sigue:** C arquitectura estimadora nueva usando A1/A2+B. B por sí solo no es
  capacidad del estimador.

### Resultado C — arquitectura inversa regularizada anclada en retícula (2026-12-23)

- `tools/trazo_reticle_inverse_estimator.py` implementa la arquitectura C:
  inverso lineal regularizado en caja[0,1] usando puntos medios de aristas
  internas visibles A2 de las6 vistas fit. No usa Powell ni×4; λ se selecciona
  por discrepancia de entrenamiento. Condición≈1,27–1,29e6: params no únicos.
- **A1 RTMW no se usó como término de forma:** su desplazamiento medio entre
  estados es1,5–2,3 px (articulaciones/jitter); queda para pose/calidad.
- **Resultado C1–C6 PASA6/6; estados T2 v2 6/6 (100 %) sobre los6 originales.**
  Error geom real máximo **0,004257 mm**; holdout36/36≥0,995, mínimo
  **0,99649884**. S02 pasa de18,84 mm→0,004232 mm; S03 holdout
 0,994204→0,996545. v1 sigue archivado como4/6 NO SUFICIENTE.
- Evidencia en `docs/references/motor_proporciones/estimador_v02/`:
  estimaciones, diseño/identificación, validación geométrica real Blender,
  proyecciones holdout, grader original y `AUDITORIA_C.json`.
- **Matiz B:** S02 soft Dice del estimado supera a la verdad por3,38e-7
  (empate numérico sub-ulp); hard IoU×8 favorece a la verdad por8,48e-6.
- **Límites:** es prueba sintética en6 estados originales con correspondencias2D
  dadas por A2 y proyecciones del banco; no demuestra generalización nueva,
  extracción de retícula en vídeo real ni capacidad nativa. Sigue D
  incertidumbre/abstención y E corpus fresco. T3 NO APROBADO,
  `measurement_fit=false`.

### Resultado D — incertidumbre, calidad y abstención (2026-12-23)

- `tools/trazo_uncertainty_d.py` añade cobertura/calidad, SVD/identificabilidad,
  proxy de SE solo en subespacio fuerte, LOVO geométrico y de predicción, tiers
  A/B y decisión. No reescribe estimados C.
- **D1–D6 PASA6/6; estrés7/7.** Originales:6/6 `ESTIMADO_CONFIANZA_ALTA`
  (tier A); LOVO geom desviación máx0,00271964 mm; predicción vista dejada
  fuera máx0,00248372 px; residuo≤9,587e-5 px. Seis controles emparejados
  waist/thigh/calf incr/decr se marcan `NO_IDENTIFICABLE_INDIVIDUALMENTE` y no
  reciben intervalo gaussiano; los otros6 son observables estables (SE proxy).
- **Abstención:**0/2/3 vistas → `ABSTENER_INSUFICIENTE_COBERTURA`; ruidoσ2px,
  outliers5 %±20px o una vista desplazada10px → `ABSTENER_INCONSISTENCIA_RESIDUAL`;
  control4vistas sanas → `ESTIMADO_CONFIANZA_MEDIA` (tier B). No hay falsa
  confianza en los controles.
- Evidencia: `estimador_v02/{INCERTIDUMBRE_D.json,ESTRES_ABSTENCION_D.json,AUDITORIA_D.json}`.
- **Límite:** confianza categórica condicional al banco/sensor sintético, no
  probabilidad calibrada. Sigue E estados nuevos; no es T3 real ni app.

### Resultado E — corpus fresco E01 y generalización (2026-12-23)

- Se generó con Blender real un corpus nuevo de **12 estados F01–F12×12
  vistas=144** con el mismo T3/morphs/render/proyecciones. Ningún estado es
  idéntico a los6 de diseño; fueron preregistrados. Evidencia
  `benchmark_fresco_E01/FRESH_CORPUS_MANIFEST.json`.
- Su retícula interna visible fresca pasó144/144: recall mínimo0,99824615,
  IoU mínimo0,98236422, internas dentro de GT≥0,99932356,0 spill.
- **C congelado** (mismos λ/caja/tolerancias, sin leer overrides/verdad) estimó
  **12/12**; residuo máx1,11632e-4 px. En Blender real: error geométrico
  máximo **0,00438687 mm**; holdout **72/72≥0,995**, mínimo **0,99593377**;
  **12/12 estados PASA** el umbral heredado T2 (≥11/12 requerido).0 fallos
  críticos.
- **D en nuevos:**12/12 `ESTIMADO_CONFIANZA_ALTA`, tierA,0 falsas confianzas;
  LOVO geom max0,00277296 mm; pred max0,00170649 px.
- **E1–E7 PASA7/7**; determinista; originales intactos. Evidencia
  `estimador_v02_fresco_E01/AUDITORIA_E.json`.
- **Alcance:** confirma generalización a combinaciones nuevas de los morphs del
  mismo T3 con sensor sintético de retícula. **No demuestra** extracción/asociación
  real de retícula, otros cuerpos o capacidad nativa. F/T3 vídeo real/Parte4
  queda pendiente de abrir alcance; T3 NO APROBADO, `measurement_fit=false`.

### F0 — auditoría de observabilidad en vídeo real (2026-12-23)

- Se abrió el vídeo real local:192 frames,24 fps,1280×720. La auditoría
  `video_real_f0/AUDITORIA_F0_OBSERVABILIDAD.json` PASA6/6 como inspección,
  pero **T3 real queda INSUFICIENTE/BLOQUEADO** por
  `INSUFICIENTE_POR_OBSERVACION_REAL_NO_DISPONIBLE`.
- Pose real disponible RTMW2D23 con media16,385417 válidos/frame (10–23), pero
  estado `FASE_NO_VALIDADA`, `phase_validated=false`; movimiento
  `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO` (flujo piernas lateral2,6226 px).
- **Brecha de transferencia:**0/67 NPZ reales con retícula etiquetada
  `internal_visible_edge_indices`;216 NPZ sintéticos con ella. El vídeo RGB no
  trae correspondencias internas de aristas ni pose/cámara3D validada por
  frame; C congelado no puede alimentarse con él. No se creó `.blend/.glb`, no
  se aplicó C al vídeo, no se inventaron datos.
- **Decisiones abiertas:** A fuente/registro con retícula real etiquetada;
  B rediseñar estimador para RGB real (silueta densa/RTMW+pose-cámara);
  C vídeo controlado (no resuelve la retícula sola); D cerrar en sintético.
  Recomendación: B o A. No se abre otra arquitectura sin decisión del usuario.

### F1 — revisión de los3 vídeos candidatos (2026-12-23)

- Inventario `video_real_f0/INVENTARIO_VIDEOS_CANDIDATOS.{md,json}`, F1 PASA5/5.
- Además del giro hay **Gemini rig/wireframe** (192frames,24fps,1280×720;
  wireframe cian visible; umbral≥5000px desde frame60/132 frames; clasificación
  visual previa transición61/131) y **Raphael** (107frames,24fps,640×640;
  estilizado con vestido/tacones, sin retícula).
- **Ninguno de los3 calibra directamente C:** Gemini es una malla generada
  distinta de T3, sin correspondencias etiquetadas a T3, cámara/pose calibrada
  ni verdad de morphs; piernas cortadas. Sólo sirve como prueba cualitativa de
  un futuro extractor de líneas/wireframe, no como ground truth. Raphael es
  referencia cualitativa de silueta vestida/estilo. Giro sigue F0 insuficiente.
- **Decisión abierta:** B rediseño para RGB real o A fuente con misma malla/rig
  o correspondencias auditables; C/D alternativas. No se modifica app/T3.

### Rama T3-RGB autorizada — R0 observador ONNX (2026-12-23)

- El usuario eligió **B**; plan [`PLAN_ACCION_T3_RGB.md`](PLAN_ACCION_T3_RGB.md).
  C sintético queda congelado; nueva arquitectura deberá usar observaciones RGB
  disponibles (silueta BiRefNet local, landmarks RTMW ONNX, pose/cámara/movimiento).
- **R0 CERRADO5/5:** `t3_rgb_v2/observaciones_R0/`: Wholebody/YOLOX local una
  carga offline,491/491 frames de los3 vídeos,100 % frames con≥1 persona,
  887 detecciones multi-persona con hasta3 slots×23 landmarks/score.
- **Límite:** es observación/cobertura, no estima proporciones ni resuelve
  pose/cámara3D/sincronía. Sigue **R1 pose/cámara por frame/panel**, R2 silueta
  densa RGB, R3 objetivo/estimador RGB, R4 validación real, R5 salida/app.

### Rama T3-RGB R1 — diagnóstico pose/cámara2D (2026-12-23)

- `tools/trazo_rgb_pose_camera_r1.py`: similitud2D Umeyama de883/887
  detecciones R0 a plantillas RTMW T3 S00_base en12 azimuts. Evidencia
  `t3_rgb_v2/pose_camara_R1/`.
- Criterio previo bueno: ncomunes≥8,RMS≤4 px,fracción≤6px≥0,80; **0/887**.
  RMS mediano giro63,25,Gemini64,65,Raphael30,77 px; inliers0. Auditoría
  PASA5/5 como reporte, **capacidad `POSE_CAMARA_2D_NO_SUFICIENTE_PARA_R2`**.
- No se relaja el umbral ni se pasa a R2/R3. Siguiente dentro de B: rediseñar
  normalización de pose (articulada/regiones o pose3D con rig). T3/app intactos.

## 3. Capacidades mínimas de un estimador mejor

| Capacidad | Qué significa |
|---|---|
| **C1. Observar más que una silueta** | Combinar silueta/contorno, landmarks corporales con score, contorno y aristas visibles de la retícula y coherencia multi-vista. La intensidad o normales pueden añadirse si se valida que aportan. Cada fuente con su espacio y calidad; no inventar landmarks ausentes. |
| **C2. Recuperar proporciones donde v1 falla** | No basta mejorar la media global: debe recuperar S02 caderas/glúteos y S03 piernas, y estimar sin sesgo los controles de espalda, profundidad y volumen observables. |
| **C3. Generalizar, no memorizar seis casos** | Debe validarse en estados sintéticos nuevos no usados para diseñar o ajustar, con combinaciones de morphs desconocidas y cámaras/vistas retenidas. Después en pose/vista real y vídeo. |
| **C4. Decir cuándo no sabe** | Devolver incertidumbre por parámetro, cobertura de información y abstención (`INSUFICIENTE`) si la evidencia no identifica la forma. Un falso dato seguro es peor que una negativa motivada. |
| **C5. Mantener el activo** | Solo parámetros/morphs declarados dentro de rango; conservar topología, rig, UV y apariencia. Controlar colisiones o deformaciones no plausibles en vez de perseguir solo IoU. |
| **C6. Ser reproducible y eficiente** | Ejecución local, determinista o controlada, presupuesto de cómputo acotado y salida auditable (parámetros, error, overlays, confianza). |
| **C7. Integrable después** | Interfaz definida y estable para que T3 real y T4 app la usen sin acoplarse a un script suelto. |

## 4. Plan T2 v2, por pasos

### Paso 0 — Diagnóstico de v1 y de la observabilidad

Con los datos ya existentes y sin tocar el Powell v1:
1. medir qué controles son observables desde silueta y cuáles dejan de serlo;
2. separar error de optimización (presupuesto/mínimos locales) de ambigüedad de
   los datos;
3. generar para cada estado de verdad sintética un conjunto de señales más rico:
   contornos ordenados, landmarks 2D obtenidos de vértices semánticos del modelo
   y aristas visibles de la retícula proyectada, con visibilidad y oclución
   registradas.

**Salida:** informe de observabilidad por control/estado. Si S02 no es observable
ni con estas señales, no se le puede exigir recuperación y debe declararse.

### Paso 1 — Corpus de desarrollo y banco de confirmación separado

- Ampliar el generador sintético para producir estados de morphs nuevos
  (combinaciones y valores intermedios que no sean los seis originales), con su
  verdad geométrica y parámetros guardados aparte.
- Separar un **conjunto de confirmación** que el estimador no verá durante su
  diseño. Los seis estados actuales quedan como diagnóstico/piloto, no como
  única prueba.
- Cada muestra incluye vista, cámara, visibilidad, señales de contorno/landmarks
  y ground truth geométrico. Todo cotejo sigue siendo sintético y local.

**Salida:** banco v2 con identidad/SHA y límites declarados.

### Paso 2 — Elegir una sola arquitectura nueva y justificarla

No se trata de correr Powell con otros hiperparámetros. T2 v2 debe basarse en
una de estas hipótesis, elegida tras el Paso 0 por el diagnóstico:

- **Regresión inversa local con verdad sintética:** aprender un mapeo
  multi-vista/multiseñal de observaciones a parámetros de forma, entrenado con
  Todo en local y validado en el banco de confirmación;
- **Ajuste por análisis-síntesis incrementado:** modelo directo exacto de T3 con
  landmarks + aristas visibles + silueta y optimización más informada y regular
  (mejor inicialización, continuación gruesa→fina, restricciones anatómicas).

Se documentará por qué se elige una; la otra no se abre automáticamente si falla.

**Salida:** estimador v2 con contrato de entrada/salida, parámetros y confianza.

### Paso 3 — Validación con puerta previa

- Mismos principios que la Parte 3: verdad solo para evaluar, nunca como entrada
  del ajuste; holdout geométrico y de vistas real; denominador definido antes.
- Exigir en el conjunto de confirmación ≥90 % de casos sin fallo crítico,
  incluyendo S02/S03 como regresión conocida. Publicar IoU, error geométrico,
  error por parámetro y abstención.
- Si no alcanza, no se integra ni se pasa a vídeo real: se registra la brecha
  y se decide, sin abrir tres variantes más.

### Paso 4 — Solo si v2 es suficiente

Entonces sí aplicar a un vídeo local real controlado (T3/Parte 4), con pose y
cámara por fotograma y validación temporal retenida. La integración nativa
(T4/Parte 5) mantiene su puerta de clic real y persistencia.

## 5. Lo que NO se hará

- No declarar bueno el 4/6 ni bajar el listón de 0,995 IoU / 3 mm.
- No seguir ejecutando Powell v1 como si fuera un estimador nuevo.
- No usar los seis estados de prueba como único criterio de éxito.
- No llamar «estimador» a una plantilla que elige entre seis verdades.
- No abrir vídeo real ni la app como si el motor estuviera validado.
- No modificar T3, el banco original, la app ni la línea congelada sin su pasada
  y su reporte.
