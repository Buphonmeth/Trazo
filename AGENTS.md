# Reglas obligatorias para agentes que trabajen en Trazo

## REVISIÓN VIGENTE 2026-12-23 — motor de proporciones 3D↔2D (aprobada por el usuario)

El usuario aprobó reenfocar Trazo alrededor de un **motor de proporciones por
cotejo 3D↔2D**: un modelo 3D rigado se proyecta con su retícula, se coteja con
referencias 2D del mismo modelo y, tras validar el cotejo con verdad sintética
conocida, estima las proporciones de un vídeo para producir una variante 3D del
modelo base. La ruta vigente, por partes y con su puerta de parada, es
[`docs/PLAN_INICIAL_MOTOR_PROPORCIONES.md`](docs/PLAN_INICIAL_MOTOR_PROPORCIONES.md).
La cola de herramientas vigente está al inicio de
[`docs/ORDEN_HERRAMIENTAS.md`](docs/ORDEN_HERRAMIENTAS.md).

- **Activo de desarrollo vigente del motor:** `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`
  (SHA-256 `d2d1d05d…`, 19 158 vértices, 82 shape keys, 1 UV, 163 huesos).
  Es un **activo de desarrollo NO APROBADO**: `measurement_fit=false`, R1–R6 no
  validados y R7 0/368233. El usuario autorizó expresamente su uso en desarrollo
  con esa etiqueta; no constituye aprobación final del producto ni de la base.
- **Línea congelada fuera de la ruta crítica:** escultura/relieves/volumen SDF
  (checkpoints 006–014), búsqueda de R6, Crease, Grab, Boolean, inflates,
  ajustes geométricos y marcas R7. Se conserva íntegra como laboratorio; no
  bloquea el motor ni se borra.
- **Una parte por vez:** solo se ejecuta la parte expresamente aprobada. La
  Parte 0 (acta y línea base) está cerrada; la Parte 1 no empieza sin nuevo
  visto bueno.
- **Progreso demostrable:** en el motor, verdad sintética primero y vídeo real
  después; en producto, clic real y persistencia dentro de la app nativa. Un
  script, render o porcentaje no son entrega suficiente.
- **Sin esculpir a ciegas:** se ajustan parámetros/morphs declarados del modelo
  base; no se acumulan dosis ni se abren ramas alternativas tras un fallo.
- `tools/check_scope.py` sigue exigiendo un `Tn` y una fase. Las pasadas técnicas
  nuevas usarán la nueva cola T1–T10 del inicio de `ORDEN_HERRAMIENTAS.md` y las
  fases del plan aprobado.

La siguiente sección y las referencias históricas a una base anatómica activa
como ruta principal quedan **superadas** por esta revisión, sin borrar el
historial ni las evidencias.

## Antecedente histórico — alcance anterior (NO vigente desde 2026-12-23)

**Trazo es un generador de personajes editables y vestibles a gusto.** El
objetivo del usuario es crear un personaje, cambiar cuerpo/apariencia, vestirlo,
posarlo, guardarlo, reabrirlo y exportarlo.

Ese generador necesita una **base anatómica femenina completa y reutilizable**.
El **relieve, el hull y las marcas de las referencias de la elfa son trabajo
activo y necesario** para construir esa base femenina. No son el personaje final
ni reemplazan al producto, pero **no están fuera de alcance ni se archivan**.

Capas de trabajo (ambas legítimas, inseparables):

- **`BASE_ANATOMICA`** — construir/completar la base femenina reutilizable con
  relieve/hull/marcas, anatomía, textura, topología, morphs e integrarla al
  generador. Su salida debe ser un activo utilizable, no un experimento eterno.
- **`PRODUCTO`** — capacidades que el usuario ejerce en la app: crear, editar,
  vestir, posar, guardar, reabrir y exportar.

Documentos obligatorios:
[`docs/ALCANCE_PRODUCTO.md`](docs/ALCANCE_PRODUCTO.md),
[`docs/PLAN_PRODUCTO.md`](docs/PLAN_PRODUCTO.md),
[`docs/ORDEN_HERRAMIENTAS.md`](docs/ORDEN_HERRAMIENTAS.md),
[`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md), y el protocolo vigente
[`docs/PROTOCOLO_COPIA_REFERENCIAS.md`](docs/PROTOCOLO_COPIA_REFERENCIAS.md).

## Puerta obligatoria antes de editar

1. Leer `ALCANCE_PRODUCTO`, `PLAN_PRODUCTO` y `ESTADO_ACTUAL`.
2. Crear el reporte con `docs/pasadas/PLANTILLA_REPORTE.md`, rellenando primero
   **COMPROBACIÓN DE ALCANCE**:
   - **Tipo de objetivo:** `BASE_ANATOMICA` o `PRODUCTO`.
   - **Herramienta objetivo:** Tn de `docs/ORDEN_HERRAMIENTAS.md`.
   - Fase 0–5 del plan, historia/objetivo del usuario, entrega verificable,
     prueba de aceptación, herramientas que reutiliza y
     `Resultado de la puerta: PASA`.
   - Si es `BASE_ANATOMICA`: qué activo reutilizable deja (malla, morfos,
     textura, marcas, base utilizable) y cómo se integrará en el generador.
3. Ejecutar `python tools/check_scope.py <reporte.md>`. Si devuelve
   `BLOQUEADO_POR_ALCANCE` (código 2), no editar; corregir enfoque o pedir
   decisión al usuario.
4. Si la tarea no encaja en una de las dos capas o en una fase, no improvisar
   otra misión: parar y ofrecer opciones concretas al usuario.
5. Después editar, una variable por pasada, en copia segura; no sobrescribir
   resultados aprobados.

### Cola obligatoria de herramientas

La secuencia T1 → T10 de [`docs/ORDEN_HERRAMIENTAS.md`](docs/ORDEN_HERRAMIENTAS.md)
es obligatoria: se construye **solo la primera herramienta pendiente**, se prueba
con su criterio de suficiencia y se decide. Si con ella ya se logra el objetivo,
se para. Si no basta, se registra la brecha concreta y se pasa a la siguiente,
conservando lo válido. No se construyen todas de golpe ni se pule indefinidamente
la misma herramienta; no se adelanta una posterior sin haber probado la anterior
y registrado la decisión.

Antes de probar hay que definir el **porcentaje de éxito** (casos aprobados /
casos definidos; por defecto ≥90 % y sin fallo crítico es alto). Si es alto y
solo falta pulir la misma herramienta/aplicación, se pule y se vuelve a probar.
Si no es alto, o si pulir ya no da avance suficiente, se pasa a la siguiente
herramienta. No se cambia el denominador después de ver el resultado.

**Puerta de producto nativo:** en una pasada `PRODUCTO`, si la prueba de usuario no ocurre dentro de la app nativa (pantalla/menú, cambio de estado, guardar/reabrir), la herramienta NO es suficiente aunque su núcleo CLI/Blender tenga 100 %. Queda `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`; no se suma como éxito ni se pasa a Tn+1: se vuelve a integrar en la app. El porcentaje de éxito del núcleo no sustituye esta prueba.

**Puerta de medidas de la base:** ninguna base puede usarse en una pantalla `PRODUCTO` ni presentarse como personaje si su `measurement_profile` no está `VALIDADO`: R1–R6 medidos sobre ESA geometría final (después de rig/export), marcas R7 aplicadas y verificadas, alineación con referencias/video y aprobación del usuario. Una base MPFB «técnica» sin esa validación solo puede quedar como demo de desarrollo bloqueada; su UI debe impedir el acceso como producto. El gate `measurement_fit` debe ser requerido y false si falta algo.



### Cómo se demuestra progreso

- **`PRODUCTO`:** una capacidad comprobable en la app (crear, editar, vestir,
  posar, guardar, reabrir, exportar), con prueba de punta a punta.
- **`BASE_ANATOMICA`:** un activo concreto de la base femenina que queda
  utilizable o mejora su camino a integración (geometría, marcas aplicadas,
  textura, morphs, base editable). No basta con otro `.blend` bonito o un IoU
  suelto: hay que registrar qué se puede usar después.
- Un render, una métrica o un script no sustituyen por sí solos una entrega del
  generador ni una base utilizable. Distinguir aplicado / probado / pendiente.
- Solo el usuario aprueba; el agente nunca se autoproclama aprobado.
- Actualizar `ESTADO_ACTUAL.md` y el reporte al terminar.

### Reglas de las referencias y de los rasgos

- **Video y referencias vestidas:** forma, proporciones, perfil, volumen 3D.
- **Poses desnudas:** solo detalles anatómicos faltantes/tapados por ropa; no
  son plantilla 3D por sí solas (protocolo, sección 5).
- **R1–R7 son restricciones de esta línea de referencia anatómica** mientras se
  construye la base femenina. No se sacrifican rasgos para bajar un número. No
  obligan a que todos los personajes finales conserven exactamente esas
  proporciones, porque serán editables.
- **R7 es obligatorio en la base mientras se completa:** todas las marcas desde
  debajo de los senos hacia abajo se conservan sin excepción y se usan para
  modificar la malla; verificarlas contra el inventario.
- **Los detalles son información y las marcas 2D son prioridad:** cuantos más
  detalles reales se aplican a la malla, más fácil es avanzar y validar. En la
  línea `BASE_ANATOMICA`, transferir **todas las marcas 2D** a geometría/UV real
  es prioridad operativa, no un acabado pospuesto. Cada pasada debe declarar el
  inventario y cuántas marcas quedan aplicadas/pendientes; si quedan pendientes,
  justificarlo y dejarlo como siguiente acción prioritaria. No se filtran ni se
  descartan.
- El protocolo vigente (secciones 1–14) se aplica cuando se usan esas
  referencias para construir/completar la base anatómica o cuando el usuario
  pide expresamente copiar una referencia concreta. Esas referencias no
  convierten a la elfa en el personaje final del producto.

### Mejoras de app y decisiones

- Antes de iniciar cada pasada, revisar qué capacidades faltan y presentar al
  usuario opciones concretas (beneficio, coste, riesgo, recomendación) según la
  sección 4 del protocolo. No ampliar la app por cuenta propia.
- No sustituir en silencio una necesidad del producto o de la base por una línea
  lateral. Si el usuario dice «continúa», continuar la **fase vigente del
  PLAN_PRODUCTO** (base anatómica o producto según la fase), no un tema ajeno.
- Cambiar la base canónica o el plan requiere decisión explícita del usuario y
  registrarse en `PLAN_PRODUCTO.md` / `ESTADO_ACTUAL.md`.

## Ética y veracidad

No engañar sobre el estado; no presentar intentos fallidos como resultados;
proteger los originales; probar antes de afirmar; respetar licencias; no
deepfake ni usar personas reales sin permiso; no sexualizar a menores.

**Medición precisa (protocolo sección 17):** las pasadas de `BASE_ANATOMICA` deben declarar `Método de medición de precisión`. No basta un IoU: registrar fuente/SHA de máscara, capa silueta nativa, landmarks RTMW con score y error por grupo/calidad, regiones/profundidad opcionales sin inventar, y R7 por componente/banda/UV (100 % final). No mezclar métodos de máscara ni presentar 2D como 3D; usar `tools/trazo_fit.py`, `tools/trazo_marks_v2.py`, `tools/trazo_review.py`. Un PASS de TrazoFit es diagnóstico provisional y no cambia `measurement_fit`.

**Calibración local de admisión (protocolo §18):** IA local ONNX/C PU permitida; IA vía Internet prohibida. La IA local no se reentrena con sus propias salidas sin etiquetas: usar candidatos+score+perfil local y correcciones del usuario (Dice) como verdad; conservar máscara cruda y elegida y registrar todo en `local_intake`. No presentar heurística como verdad aprobada ni desbloquear `measurement_fit`.

**Interfaz y base de referencias (protocolo §19):** Inicio debe tener un solo botón primario «Preparar base de referencias». Él recorre todas las imágenes de `docs/references/imagenes`, ejecuta TrazoIntake adaptativo local sin Internet y genera `reference_database/REFERENCE_DB.json` + `.sqlite`, estado y TrazoReview. No exponer tres herramientas al usuario; las herramientas técnicas quedan como CLI/legado. La base no valida R1–R6/R7 ni desbloquea `measurement_fit`.

**Wireframe y medición estandarizada (protocolo §20):** toda foto/panel se mide con el plan canónico `docs/references/WIREFRAME_MEASUREMENT_PLAN.json` (23 landmarks RTMW locales, 12 segmentos SG01–SG12, 5 estaciones, 21 bandas, normalización fija y reglas de validez). Generador: `tools/trazo_wireframe.py`; integrado en el botón único tras `REFERENCE_DB`. Inválido/oculto = null/motivo, no cero inventado. Es 2D, no mesh 3D ni validación R1–R6/R7; cambios de plan exigen nueva versión. IA local sí; Internet no.

**Wireframe denso obligatorio (protocolo §20.4):** el esqueleto de 23 landmarks/12 segmentos NO basta como wireframe. El wireframe exigido es `TrazoWireDense` v2.0 desde la máscara: 401 filas, 9 columnas por tramo, todos los contornos remuestreados cada 2 px, aristas longitudinales con solape; guarda NPZ+JSON+PNG. Sigue la silueta real (ropa/pelo/pose), no anatomía interna; inválido=no se inventa; 2D≠3D y no desbloquea R1–R6/R7. Integrado tras TrazoWire en el botón único; plan `WIREFRAME_DENSE_PLAN.json`.

**Wireframe topológico v3 (protocolo §20.5):** el wireframe principal es `TrazoWireMesh` v3: triangulación 2D de la silueta desde contornos+grid+landmarks+eje medial, con caras/aristas/vecinos/valencias/componentes guardados en NPZ+JSON+PNG. v2 (barrido) y v1 (landmarks) son capas auxiliares, no el wireframe. Verificar interioridad/topología; no es anatomía interna/3D ni validación R1–R6/R7. Integrado tras v2 en el botón único; plan `WIREFRAME_MESH_PLAN.json`.

**Anotaciones de vértices v3.1 (protocolo §20.6):** toda malla topológica debe exportar una fila por vértice con ID estable `V00001…` por panel, x/y px y normalizados, fuente, componente, valencia, borde, IDs de aristas/triángulos incidentes y vecinos; guardar también `vertex_ids/edge_ids/triangle_ids` en NPZ y validar unicidad/completitud/incidencias (Σ incidentes=3F, 2E). Para control/corrección se cita panel+plan+vertex_id; no comparar IDs de planes distintos ni inventar correspondencias. Ver `*_vertex_annotations.csv` y `annotation_validation`. No es validación R1–R6/R7.

**Calibración sintética (protocolo §21):** usar phantom 3D local registrado (p. ej. MPFB T3, NO base aprobada) y ≥24 renders del mismo modelo/pose/escala, órbita ortográfica, alfa GT; medir con TrazoMeasure local sin usar alfa para corregir; reportar IoU/borde/anchura a401 alturas y errores de inferencia multi-vista. El registro `docs/references/synthetic_calibration/SYNTHETIC_CALIBRATION_REGISTRY.json` está enlazado a DB/TrazoReview. Resultado: IoU .9926, MAE anchura 1.07px, elipse frontal 2.42px, sagital 13.15px NO FIABLE. Condiciones controladas; no valida R1–R6/R7 ni measurement_fit; no entrenar IA con salidas sin control.

**Perchance sintético en cuarentena (protocolo §22):** autorizado solo como candidato externo en `refs_privadas/perchance/`; jamás canónico, ni admisión, ni medición, ni verdad R1–R6/R7. Consultas editables en `refs_privadas/perchance_consultas.json` (8 originales) con `tools/trazo_perchance.py` (`list/add/edit/remove/enable/disable/run`); adaptador Chrome normal y perfil temporal, sin saltar Cloudflare. Prueba: `model` generó una cámara y `studio` un estudio → editar prompts descriptivos; no presentar como referencias. Medidor local sin cambios.

**Hub de Módulos UI nativa (protocolo §23):** `SC_MODULES` accesible desde “Módulos”; pestañas Resumen/Referencias/Mallas/Calibración/Prueba 3D/Perchance; datos desde `docs/references/UI_MODULES_STATUS.txt` generado por `tools/trazo_ui_status.py`; enlaza artefactos reales y permite gestionar consultas Perchance en cuarentena. Inicio conserva un solo botón primario; no desbloquea personaje 3D/export. Capturas `docs/media/ui/20261222_modules_*.png`. Prueba de clic real CUA pendiente (`WINDOW_CHANGED`); no declarar suficiente PRODUCTO sin ella.

**Consenso cruzado §24:** corregir/probar siempre contra verdad sintética; no promediar capas derivadas como si fueran independientes ni garantizar 100 %. Ejecutar `tools/trazo_consensus.py`; experimentos en `docs/references/consensus/EXPERIMENTS.json`; solo se acepta variante que baje MAE y suba exactitud LOO (aceptada: height_bias_LOO, 1.1333→0.6420 px, 99.1909→99.5416 %). Pesos del consenso real por MAE sintético; spread y filas marcadas deben mostrarse; es estimador provisional sin verdad real, no sustituye canónico ni valida R1–R6/R7. Worker/DB/TrazoReview/UI integrados.

**Ajuste geométrico iterativo §25:** la geometría del video es una aproximación que se comprueba/corrige con la app: render+TrazoCompare local → medir → corregir campo suave → volver a medir; holdout de espalda; aceptar solo si reduce ≥10% MAE de anchura sin bajar IoU frente/perfil y holdout ≤.005 de pérdida; si falla se rechaza y no se promueve. `tools/trazo_geometry_fit.py`, registro `docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json`. Resultado v0.1: anchura −20.8% pero IoU .9825→.9799/.9848→.9844 → **RECHAZADO**; hull original sigue mejor.

**Ajuste geométrico v0.2:** segunda hipótesis con desplazamiento X por altura (centro) además de escala robusta: anchura −21.03%, pero IoU frente .9767/perfil .9844/espalda holdout .9769 → **RECHAZADO**; prior trials en `docs/references/geometry_fit/PRIOR_TRIALS.json`. No insistir en este campo: pasar a morphs T3 con objetivos R1–R6 explícitos.

**Video dinámico/marcha §26:** antes de medir forma en video, auditar movimiento con `tools/trazo_video_motion_audit.py` (flujo óptico local, todos los frames, vista/bandas, coherencia multi-frame). Un tríptico del mismo frame no es holdout temporal; no asumir pose estática. Resultado 192 frames: piernas frente flujo medio .4893px, p95 2.31, máx3.07; hull frame0 .9907 vs frame25 .9336; fase de marcha por flujo NO validada. v0.1/v0.2 **INVALIDADO_POR_MOVIMIENTO_NO_MODELADO** como forma; no promover. Próximo: pose/landmarks por frame o normalización de pose + holdout temporal. Gates false.

**Pose local/marcha §27:** antes de reajustar geometría, obtener pose local por fotograma y medir en coordenadas ligadas a pose. Resultado 2026-12-22: RTMW 192 frames; tier score≥0.30 solo 8.786/23 landmarks, 58 step_signal (todos transition, 0/96 holdout); tier 0.10 exploratorio con outliers y periodicidad débil. Estado `POSE_LOCAL_INSUFICIENTE_PARA_NORMALIZACION`; no usar para geometría/fases/R1–R6/R7. Registros en `docs/references/pose_gait_metrics/`; siguiente: mejorar pose/crop/fuente o corregir landmarks manualmente. Gates false.

**Mejora captura landmarks §28:** Wholebody local full-frame eligiendo persona frontal más a la izquierda; 192 frames, media **16.385** landmarks válidos vs8.786, pares hombros/caderas/rodillas192/192, tobillos160/192. Rechazado RTMPose bbox fijo directo: coords colapsaban x≈570 fuera del bbox desde frame~80 y scores no bastan; validar coordenadas dentro de imagen. Proxy marcha sigue **NO validado** (159 transition,1 right,32 unknown; pico8s clip; corr flujo.0578). Estado `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`; no usar para geometría/fases; gates false. Registros `pose_gait_metrics/POSE_GAIT_INDEX.json` y trials conservados.

**Objetivos R1–R6/basal T3 §29:** antes de morphs, contrato `docs/references/anatomy_targets/R1_R6_TARGETS.json` + `T3_BASELINE_AUDIT.json` (`tools/trazo_anatomy_targets.py`). R1–R3 cualitativos sin target numérico; R4/R5 proxy cadera/hombro poses válidas n7 mediana.687 rango.588–.745; R6 refs sep/shoulder mediana.759 [.707,.843], sep/torso .56 [.394,.637]; T3 curva10 hip/shoulder.738 dentro rango>mediana, sep/torso.656 fuera, sep/shoulder derivado.7813 dentro → discrepancia, R6 NO validado; curva12 hip/shoulder.787 fuera. **CONTRATO_R1_R6_PARCIAL/CALIBRACION_MORPHS_BLOQUEADA**, ningún morph aplicado; no inventar targets. Gates false.

**Pruebas morphs T3 guiadas por malla §30:** `tools/blender_t3_morph_tests.py`; cotas de la malla T3 base: busto z1.09513(u.7025), cintura z.97042(.6225), cadera/glúteo z.79894(.5125), muslo z.71320(.4575), pantorrilla z.40921(.2625), H1.5589; torso=cluster central (gap .015/.030), pierna unilateral derecha. 3 repeticiones=0mm; control cintura +.79 ancho/+1.125 depth. Acoplamientos R4: busto circ decr −.32/−.575; breast-trans-down 0/+12.354; hip-scale-horiz +.62/0; hip-scale-depth 0/+.172; sin acoplamiento hip circ/buttocks/thigh/calf. Tolerancia NO aprobada; propuesta revisión ≤.1mm. R1–R3 proxies antes/después registrados, no validados. Ningún blend guardado/modificado; registro `docs/references/morph_tests/T3_MORPH_TESTS.json`, UI/DB; gates false.

**Candidato experimental T3 v01 §31:** `blender_t3_candidate_v01.py` + `trazo_candidate_app_metrics.py`. Un solo key `measure-thigh-circ-incr` .35→.50; cribado mesh-guided cintura0/cadera0/muslo+1.50mm/pantorrilla0 todos guards OK; BLEND+GLB en `assets/models/candidates/t3_morph_v01/`; TrazoCompare nativo vs baseline: IoU frente.9957/perfil.9963/espalda.9956, borde0/1px, 21 bandas delta max.0039px; GLB reimport FINISHED 82 keys. **CANDIDATO_EXPERIMENTAL_NO_APROBADO**, forma no rigada; no base/product; gates false. Contact sheet/detalles `docs/references/app_candidate_metrics/t3_morph_v01/`.

**Muestra global T3 v02 §32:** `tools/blender_t3_showcase_v02.py`+`trazo_showcase_app_metrics.py`; 7 variantes dosis alta x3 vistas sobre T3; cotas malla §30; TrazoCompare nativo vs baseline. Cambios globales: cadera+27.37mm, glúteo+13.19mm, muslo+11.41mm, pantorrilla+1.63mm, cintura depth+8.81mm, busto proy−5.60mm; IoU global .9702/.9050/.9659 (medio.94703), regionales .9726–.9923. R4/R5: thighs y calves limpios; glutes/hips/global fallan R4/R5; bust_sag R4 fail; waist_decr control. **MUESTRA_EXPERIMENTAL_PARA_DECISION/NO APROBADA**, T3 canónica intacta, gates false; registro `morph_candidates/T3_SHOWCASE_V02.json`, hojas `app_candidate_metrics/t3_morph_v02_showcase/`; GLB global reimport FINISHED82 keys.

**v03 escalera/compensación §33:** `blender_t3_v03_experiments.py`; muslo limpio hasta1.00 (+6.50mm), pantorrilla hasta.70 (+4.398mm), cintura/cadera0; compensación waist-decr para hips/glutes_depth/glutes_combo/bust_sag FALLÓ en todo barrido (.24–1.0) → no promover. Candidato `blender_t3_candidate_v03_legs.py`: muslo1.0+pantorrilla.7, R4/R5 limpios; TrazoCompare vs baseline IoU .9701/.9735/.9702, borde mediano0/p953, bandas max .0176px; GLB reimport FINISHED82 keys. `CANDIDATO_EXPERIMENTAL_V03_PIERNAS_NO_APROBADO`; R6 pendiente/no re-medido (busto0), R7 0 no aplicada; gates false. Registros `morph_experiments/T3_V03_DOSE_COMPENSATION.json`, `morph_candidates/T3_MORPH_V03_LEGS_CANDIDATE.json`, `app_candidate_metrics/t3_morph_v03_legs/`.

**R6 homogéneo §34:** `trazo_r6_homogeneous.py` sobre render real 900x1200: areola centros (381,400),(520,400) sep139px; RTMW hombros baseline180.678/v03 183.84px (ruido1.75%), torso central fila areola210px; sep/shoulder T3 .7693/.7561 dentro ref .707–.843 mediana.759 (v03 −.0029); sep/torso .6619 fuera ref .394–.637 mediana.560. Revisión visual hueco/escote pendiente/no cuantificada. `R6_NO_VALIDADO / EVIDENCIA_HOMOGENEA_FAVORABLE_POR_HOMBROS_CON_DISCREPANCIA_POR_TORSO`; no aprobado, no breast-dist-incr. Registro `docs/references/r6_homogeneous/R6_HOMOGENEO_T3.json`; gates false.

**Paleta de areola/pezón §35:** no usar una única textura como universal. `tools/trazo_areola_palette.py` + `assets/textures/anatomy/areola_palette_v01/`: 16 candidatos de8 poses→**14 usables** (poses01–06,08) en atlas RGBA1024×1024, **07_1 flagged** fuera del atlas usable, **07_2 rechazado** (solo piel). Cada uso futuro debe declarar variante id+fuente; legacy ref04 sigue como selección única no universal y no se borra. Recortes variados iluminación/inclinación; no es verdad universal ni UV aplicada ni R7/R1–R6. Registro `AREOLA_PALETTE_V01.json`, review sheet; DB/UI; gates false.

**Más referencias Perchance (app) §36:** usar `trazo_perchance.py add/run`; q001–q008 originales conservadas, añadidas q009–q013 descriptivas (vistas adulto neutro+macro clínico areola); 5/5 OK→10 imágenes512x768 en `refs_privadas/perchance/`. Todas `synthetic:true,canonical:false,eligible_for_measurement:false`; no canónicas, no paleta real, no medición/R1–R6/R7/malla. Inventario `docs/references/perchance_batches/20261222_app_generated.json`, hoja `docs/media/references/perchance_20261222/contact_sheet.png`; DB/UI `APP_GENERATED_SYNTHETIC_QUARANTINE` 10; gates false.

**Perchance sin ropa §37:** app q014–q018 adult-only clinical nude+macro areola; q001–q013 conservadas; 5/5 OK→10 img512x768 en `refs_privadas/perchance/`; revisión 10/10 adultas visibles y 10/10 con areola/pezón; 6 torso,4 macros; q017_1 artefacto marco/texto. `synthetic:true,canonical:false,eligible:false`; no paleta real/UV/medición/R1–R6/R7. Inventario `docs/references/perchance_batches/20261222_nude_areola_app_generated.json`, hoja `docs/media/references/perchance_20261222_sin_ropa/contact_sheet.png`; DB/UI167→ new fields; gates false.

**Muestras R6 y prerequisitos R7 §38:** `blender_t3_r6_samples.py` dosis breast-dist-decr .2267/.30/.40/.50/.65/.80/1.0; `trazo_r6_samples.py` mide Lab-a*/RTMW/torso. .30=.7526/.6476 fuera; **.40=.7250/.6298 dentro ambos rangos**; .50+colapso/fuera. Dosis .40 mueve cintura depth+.607mm, busto ancho−1.075; **falla R4≤.1**; waist-decr comp .24–.32 no logra ambos≤.1 → **R6_MUESTRA_RECHAZADA_POR_MALLA**, no v04, v03 piernas sigue. R7 NO aplicado0/368233; `docs/references/r7/R7_PREREQUISITES_FROM_MEASUREMENTS.json` exige respetar todas las medidas previas/gates; no filtrar. Registros `r6_samples/*`; DB/UI185; gates false.

**R6 corregido §39:** R6 NO es mover areola con breast-dist-decr (escalera §38 INVALIDADA como solución; conservada). T3 solo4 keys mama, ninguna controla origen/raíz. `trazo_r6_cleft.py`: cleft_depth_ratio=1-min_center/flank_median (perfil gris fila areola); referencias7 válidas mediana.7211 [.5922-.7801], T3 .1502 → fuera por abajo, poco pliegue/puente central plano. Estado `R6_NO_VALIDADO / T3_POCO_PLIEGUE_INTERNO`; registros `r6_cleft/R6_CLEFT_PROFILE.json`+`R6_CORRECTION_REGISTRY.json`; R7 0/368233 gate actualizado; no usar dist-decr como fix R6. gates false.

**Selector R6 usuario §40:** `tools/trazo_r6_choices.py list|show|choose --pose <pose> [--areola <id>]`; `docs/references/r6_choices/R6_CHOICE_REGISTRY.json` con 7 formas reales + anclas mas_juntas pose02 .707/.560, mediana pose03 .759/.505, mas_separadas pose08 .843/.594; cada forma con2 areolas reales. Elección real registrada tras decisión del usuario: pose04/areola04_1 en `refs_privadas/r6_user_choice.json`; no autoasignar. Elección es target, no validación; T3 sin control origen; R7 gate la exige,0/368233; UI/DB200; gates false.

**Control origen mamario v01 §41:** custom key `breast_root_medial_incr_v01` (seed build) sobre T3, campo medial+anterior con máscara areola,19.158 Basis/13.380 evaluada,1401 activos; dosis.25–1: cleft .1744–.3060 vs target pose04 .7211; sep/torso .6619 constante vs.637; sep/h max.7819; cintura depth+1.443 a+5.773mm→R4 fail; sin dosis válida, **no v04**, T3 intacta. Registros `breast_origin_control/*`; R7 0/368233; UI/DB205; gates false. Próximo tentativa v02 si se insiste.

**Control origen v02–v03 §42–43:** v02 MX.026/MY.018 gz1.075/.038: cleft .2482,.3394 (dosis.25/.5), R4 fail (.25 depth+.342/ancho-.157), .75+colapsa. v03 MX.042/MY.025 gz1.080/.030: dosis.25 cleft.3110, sep/h.7819, sep/torso.6619, **R4 pass**(depth+.062/ancho-.035), proj+4.704; aun target .7211 lejos; .5+colapsa. Serie v01–v03 sin dosis válida, **no v04**, T3 intacta; seeds build; R6 no validado; R7 0/368233; UI/DB205; gates false. No escalar a ciegas.

**Consolidación estado §44:** `tools/trazo_preserve_db_blocks.py`+`PRESERVED_BLOCKS.json`16 bloques no reconstruidos; worker los fusiona al final en DB JSON/SQLite; no perder. `tools/trazo_state_audit.py` genera `SERIES_INDEX.json` v01–v03 sin candidato/no v04, snapshot22+SHA y `STATE_CONSISTENCY_AUDIT.json` PASS15/15. UI237 campos(v01–v03+serie). Backup `state_audit/pre_consolidation_*`. T3 SHA intacto,R7 0/368233,measurement_fit=false; §44; siguiente otro enfoque geométrico/decisión alcance, no escalar a ciegas.

**Opción A control volumen §45:** `tools/trazo_breast_volume_control.py list/show/set/preview` + `blender_t3_breast_volume_preview.py`; keys `breast_root_medial_incr_v03`(medial_dose) y `breast_inner_projection_v1`(anterior_dose) sobre seed build, config local sólo si usuario set (sin config real). Grid medial.25 × anterior0–1: cleft .3110→.3449 (target.7211); anterior.25 waist depth+.216→R4 fail; sin dosis válida/no v04. Registros `breast_volume_control/v1/*`, overlay17/DB44/UI248, §45; R7 0/368233, gates false. No validado.

**Inflado normal v1 §46:** `blender_t3_breast_normal_inflate.py`+measure; key `breast_inner_volume_inflate_v1`,527 activos,max.9415; pre-fix orientación outward.81594 conservado; outward corregido1.0. Dosis.25 R4-pass cleft.1786; max.3087 R4 fail; target.7211; sin dosis válida/no v04; overlay18/DB45/UI254; §46; R7 0/368233; gates false. No más dosis de estos métodos: nueva malla/volumen real o decisión alcance.

**Opción1 volumen real crudo §47:** `blender_t3_new_breast_volume.py` lóbulos elipsoidales bilaterales+Boolean UNION EXACT sobre v03 evaluada (piernas aplicadas, shape keys perdidas en derivado, uv1).3/3 manifold,13.46–13.63k verts. Suave no asoma cleft.1486; media/amplia bultos visibles/areola tapada, sep/h.316/.490,cleft.039/.020; sin candidato v04/v05; R4/R5delta0. Blends crudos build no candidatos; overlay19/DB46; §47; R7 0/368233; próximo esculpido/reto­pología real o decisión alcance.

**Fusión voxel+smooth §48:** `blender_t3_breast_sculpt_fusion.py` JOIN3 elipsoides/lado + Remesh.006 + Smooth mamario sobre v03; manifold58k,UV0,shape keys0; artefactos graves; cintura+9.4mm,hip+1.6,pantorrilla+4.23; R6 .0078/.0029 vs target.777/.637/.7211; sin candidato/no retopo; **parada escultura automática**, recomendar camino2 con decisión usuario o escultor real. Overlay20/DB47,§48; R7 0/368233; gates false.

**Investigación escultura §49:** `sculpt_research/SCULPT_RESEARCH_20261222.json`; protocolo§49 checklist validado (fuentes oficiales+local). Multires subdivide T3 con82 keys en memoria FINISHED; Dyntopo pierde UV/FaceSets; Remesh ignora keys/modifiers y global prohibido; Data Transfer/Shrinkwrap/shape keys para retopo; usar pinceles por máscaras/Face Sets, medir/rollback por checkpoint, stop rule. No hay validación estética/R6; sin cambios de malla; overlay21/DB48/UI271; gates false.

**Sesión escultura s01 §50:** `trazo_sculpt_session.py init/show/rollback`+`blender_t3_sculpt_session_init.py`; copy build `checkpoint_000.blend`; grupos editables480,areola360,rest18318,solape0;shapekeys82/UV1; R6 ckpt0 .7561/.6619/.1502; muslo+6.5,pantorrilla+4.398; estado `CHECKPOINT_0_MASCARA_LISTA/ESCULTURA_NO_INICIADA`; render fijo y S01_SESSION; overlay22;§50;R7 0/368233;gates false. Próximo pinceles reales §49 o rollback.

**Pincelada headless §51:** activo oficial local Clay Strips vía brush.asset_activate+FINISHED; sculpt.brush_stroke FINISHED pero0vértices; proyección real→crash EXCEPTION_ACCESS_VIOLATION sin guardar. Checkpoint0 SHA intacto. Estado `REQUIERE_UI_INTERACTIVA/PINCELADA_SCRIPT_NO_VIABLE`; no más brush_stroke auto; escultura manual UI o camino2. Overlay23; §51; R6 no validado,R7 0/368233,gates false.

**Bloqueo CUA UI §52:** Blender5.3 lanzado con CUA; screenshots ventana WINDOW_CHANGED persistentes (restore/resize/move/activate/una ventana probados); solo title bar accesible; se cerró nuestra ventana sin abrir checkpoint; checkpoint0 SHA intacto. S01 `ESCULTURA_PENDIENTE_UI/CUA_WINDOW_CHANGED`; `S01_UI_CUA_PROBE.json`; overlay24;§52; R6 no validado,R7 0/368233,gates false. Próximo operador humano UI o resolver captura.

**Reintento UI s01 §53:** CUA launch Blender; screenshots WINDOW_CHANGED; Ctrl+O/Esc/Shift+F4/Console open_mainfile dispatched sin cambio título (sigue Unsaved), sin apertura verificada. Probe+checkpoint SHA escritos/verificados **antes de cerrar**; luego Close y app no lista. Estado UI_REINTENTO_BLOQUEADO_CUA; sin escultura a ciegas. Overlay25;§53;R6 no validado,R7 0/368233,gates false; próximo operador humano UI o resolver entorno.

**SystemInput aprobación §54:** capability systemInput=true, ventana usuario abierta checkpoint0; screenshot WINDOW_CHANGED; mouseMove relativo+F4 useSystemInput→SYSTEM_INPUT_APPROVAL_TIMED_OUT, ninguna entrada; ventana NO cerrada; SHA checkpoint intacto; estado S01 SYSTEM_INPUT_APPROVAL_TIMED_OUT; probe/overlay26;§54;R7 0/368233. Próximo: usuario aprobar diálogo DSH y pedir reintento, o manual.

**SystemInput aprobado ejecuta §55:** permiso aprobado; mouseMove relativo ejecutó systemPointerMoved true; F4/typeText/paste/Enter despachados pero ui_probe_state.json ausente → consola/área no verificada. Screenshot WINDOW_CHANGED; checkpoint SHA intacto; ventana usuario abierta/no cerrada; S01 SYSTEM_INPUT_ACTIVO_SIN_CAPTURA; overlay27;§55; sin escultura a ciegas; próximo captura adjunta/indicación o manual.

**Incidente UI F3 Add Armature×4 §56:** F3+paste no entró y añadió Armature×4 en memoria; captura usuario confirmó; Ctrl+Z/Revert intentados sin verificación; disco checkpoint f96deb28 intacto; ventana abierta con *; estado S01 RECUPERACION_PENDIENTE; overlay28;§56; no usar F3+pase ciego; próximo cerrar sin guardar y reabrir checkpoint0 o confirmar con captura.

**CUA arreglada §57:** parche local WGC `ContentSize` vs DWM en exe nativo; backup/registro `default-workspace/build/cua_fix/`; `getScreenshot` real1764x962 en ventana1920x1040; usar relativos/mapear. **Escultura s01 real §58:** `.sculpt_mask`480 editables/18678 protegidos, Basis; Draw UI real SUB/ADD; ckpt001 .1506, ckpt002 .1330 RECHAZADO, ckpt003 .2023, ckpt004 .2648 mejor experimental (busto proy+34.204mm, relieve medial grande, no candidato). Areola/resto0; R4 cintura0/R5 cadera-gluteo-muslo-pantorrilla0; shape keys82/UV1; `S01_SCULPT_TRIALS.json`, sheet, overlay29/DB56, §57–58; R6 no validado,R7 0/368233,gates false; próximo revisar hoja/decidir refinar003/004 o cerrar línea, no escalar ADD a ciegas.

**Herramientas s01 §59:** `trazo_sculpt_session.py measure`+rollback registrado; R6 completo RTMW con prior de areola da ckpt004 **.2648** (sin prior, pico falso440), ckpt001 hombros180.923 jitter; R6 no validado. audit dinámico16/16, snapshot28 incluye S01/CUA, `apply_cua_wgc_patch.py` probado copia y exe instalado PATCHED a1104db2. Sin nueva geometría; R7 0; gates false.

**Opción A s01 §60:** desde ckpt003, Draw ADD34px/.28 dos trazos mediales; ckpt005 R6 completo .2095 (> .2023), proyección+7.955mm (solo+1.872 vs003), sin crestas oscuras; areola/resto0; cintura/cadera/muslos/pantorrilla0. **MEJOR EQUILIBRIO EXPERIMENTAL NO CANDIDATO**; ckpt004 mayor pliegue .2648 pero relieve+34.204. R6 no validado,R7 0; overlay29/DB56/UI305; §60. Próximo revisar sheet/cerrar línea o Clay/Smooth muy local, no ADD global.

**Tanda intensiva s01 §61:** desde ckpt005, Draw ADD60px/.60 dos trazos mediales; ckpt006 R6 completo .2482 (>.2095), proyección+21.863mm (límite25), sin crestas marcadas; areola/resto0; cintura/cadera/muslos/pantorrilla0. **MEJOR EQUILIBRIO EXPERIMENTAL NO CANDIDATO**; ckpt004 mayor proxy .2648 pero relieve+34.204. R6 no validado,R7 0; overlay29/DB56/UI305; §61. Próximo no repetir ADD sin nueva cota; cerrar s01 o Clay/Grab/Smooth local.

**Grab s01 §62:** desde ckpt006, brush_type GRAB size50/.50 dos arrastres9px hacia línea media; ckpt007 R6 completo .2529 (>.2482), proyección+21.863mm idéntica a006, sin pinzamiento; areola/resto0; cintura/cadera/muslos/pantorrilla0. **MEJOR EQUILIBRIO EXPERIMENTAL NO CANDIDATO**; ckpt004 mayor proxy .2648 pero relieve+34.204. R6 no validado,R7 0; overlay29/DB56/UI305;§62. Próximo Grab más amplio/Clay/Smooth local o cerrar; no ADD sin nueva cota.

**Grab amplio s01 §63:** GRAB sz70/strength1.0 desde007;008 .3074 equilibrio;009 .3978 máximo pero pinzamiento visible;010 .3485 RECHAZADO. Proyección+21.863mm sin cambio; areola/resto0; R7 0; no candidato; R6 no validado. overlay29/DB56/UI305; mejor equilibrio008, mayorR6 experimental009. Próximo reducir/redirigir Grab o Clay/Smooth local; no seguir a ciegas.

**Bloque rápido s01 §64:** una sesión viewport de4 Grab multinivel+1 Smooth desde009, un checkpoint/una medición; ckpt011 .2381 RECHAZADO, protección0. Mejor equilibrio008 .3074; mayor R6 009 .3978 con pinzamiento; no candidato; R6 no validado; R7 0; overlay29/DB56/UI305. El ciclo rápido funciona operativamente; no repetir Grab/Smooth a ciegas.

**Regla dura §65 — espacios de coordenadas (2026-12-22):** declarar `coordinate_space` de toda fuente. `TrazoWireMesh` v3/v3.1 (16 paneles, 114.944 vértices, 177.642 triángulos anotados) EXISTE y se conserva, pero es una malla anotada **2D de imagen** (`vertices_xy`/`vertices_norm`), NO una malla 3D. No negar su existencia ni llamarla 3D. T3 de s01 sí es 3D (`mesh.vertices[].co` xyz). No hay correspondencia implícita `V00001`↔vértice T3. Adaptar exige espacio declarado + pose/cámara o transformación + correspondencias auditables; primero ejecutar `python tools/trazo_coordinate_contract.py self-test`/`audit` y consultar `docs/references/reference_adaptation/REFERENCE_ADAPTATION_REGISTRY.json`. Estado actual: referencias 2D confirmadas/T3 3D confirmada/adaptación 3D NO_INICIADA pendiente pose-cámara-correspondencias; no deformar a ciegas ni pedir otra malla sin justificarlo. Ver protocolo §65.

**Anotaciones de triángulos reales de T3 §66 (2026-12-22):** `tools/blender_t3_triangle_annotations.py` + `tools/trazo_triangle_overlay.py` exportan la malla EVALUADA real de checkpoint008 sobre su cámara fija: 13.380 vértices TV…, 26.756 triángulos TT… con px, depth cámara, área, orientación, facing, in_frame; overlay real. Son anotaciones de T3, NO correspondencias con la foto04; `pairs_with_reference_yet=false`, pose/cámara pendientes. No confundir con TrazoWireMesh2D (§65) ni con la malla completa19.158. R6/R7 no validados,gates false.

**Regla obligatoria §67 — usar SIEMPRE las mallas 2D y 3D juntas (2026-12-22):** En adaptación de T3 no se evade el trabajo diciendo que falta una malla3D. Usar los 16 paneles `wireframe_mesh` anotados2D (V/E/T, px) como restricción observada de la foto y los triángulos reales T3 proyectados `t3_triangle_annotations` (TV/TT, px+depth) como hipótesis3D a deformar. Flujo obligatorio: cargar ambos→alinear/estimar pose+cámara con landmarks/rig (la falta de cámara perfecta no es bloqueo terminal)→correspondencias homologas con método/error→medir por triángulo lados/ángulos/área/orientación/desplazamiento→inferir desplazamientos3D regularizados sobre la superficie/controles permitidos→rerenderizar/validar y rollback si falla. Prohibido: pedir otra malla antes de agotar estas, usar falta de z como excusa, sustituir por pinceladas o inventar correspondencias. Ver protocolo§67 y registro de adaptación. R6/R7/gates no se autoprueban.

**Cotejo giro frontal §67.5 (2026-12-22):** `trazo_t3_reference_alignment.py` usó23 landmarks semánticos RTMW, TPS y16.308 triángulos front-facing de T3. IoU máscara .4195(afín)→.6171(TPS); área ratio mediana.595;13 flips. Resultado es hipótesis2D inicial, **NO ACEPTADA para deformar3D**; geometry_changed=false; siguiente regularizar warp/validar3D. Ver `docs/references/reference_adaptation/giro_front_t3_v01/alignment_summary.json`.

**Landmarks de contorno §67.6 (2026-12-22):** `trazo_dense_contour_landmarks.py` registró241 nuevos landmarks2D de contorno `CL00001…` desde722 vértices reales de frontera T3 (un landmark por vértice real; único en T3 y en borde2D), distancia≤10px (media5.035,p959.429). NO son anatómicos internos: areolas T3-only y ombligo pendientes. Con semillas RTMW264 correspondencias2D heterogéneas; aún no se reajustó TPS ni se deformó3D. Registros `reference_adaptation/giro_front_t3_v01/dense_contour/`; R6/R7 no validados,gates false.

**Banco de pruebas landmarks desnudos §67.7 (2026-12-22):** `trazo_landmark_stress_tests.py` probó8 poses×23 con espejo y rot/escala; tras corregir permutación espejo del test, PASS72/130,FAIL58,UNAVAILABLE54;37 correcciones propuestas por consenso y21 sin acuerdo. Es estabilidad geométrica, NO verdad anatómica; no aplicar propuestas a malla sin revisión. Peores caderas11/12 0/8; revisar pose07 flags. Registros `docs/references/landmark_tests/nude_poses_v01/`; geometry_changed=false.

**Consenso+holdout landmarks §67.8 (2026-12-22):** `trazo_landmark_consensus_refine.py` propuso109 RTMW refinados por consenso,21 sin consenso,0 recuperados. Holdouts nuevos: baseline71/130(.5462)→refinado78/130(.6000),+5.38pp; consenso .7156; NO validado ni≥90%. Añadidas16 areolas existentes=total146 disponibles; `accepted_for_application=false`, no aplicar a malla/T3. Registros `docs/references/landmark_tests/nude_poses_v01_refined/`.

**Regla de visibilidad/cuerpo incompleto §67.9 (2026-12-22):** en pruebas de landmarks NO contar como FAIL un punto que bajo la transformación/encuadre cae fuera de imagen o de la máscara: `NOT_EVALUABLE_ENCUADRE`, no se exige predicción. Solo aplicar test si la posición baseline transformada está dentro y en foreground; publicar denominador de evaluables. Registro por pose disponible/no_visible/no_evaluable. Reevaluación sin nuevas detecciones: banco72PASS,FAIL58→56,2NE; holdout128 evaluables,baseline71/128(.5547)→refinado78/128(.6094),Δ+5.47pp;FAIL57→50. Sigue siendo estabilidad geométrica,no verdad anatómica;`accepted_for_application=false`,sin cambios de malla.

**Piloto regularizado T3 §67.10 (2026-12-22):** ejecutado un solo grid fijo de TPS regularizado con264 landmarks; **RECHAZADO**,ningúnλ cumple0 flips+IoU≥.6171+área.med≥.75+p99≤2. MejorIoU.6746/759 flips;λ50/6 flips peroIoU.503/área.418. Mapeo eval→orig exacto comprobado pero no se aplicó;sin checkpoint012;T3 intacta. No insistir con este TPS; siguiente restricción distinta o modelo3D real. Registros `giro_front_t3_v01/regularized_pilot/`.

**App+solver restringido §67.11 (2026-12-22):** `trazo_constrained_deform.py` creado y conectado en Módulos (botón «Solver restringido», UI fields, app recompilada `dist/AvatarTrainingSuite.exe`/`TrazoSolver.exe`). Resultado CLI REAL:101 iteraciones,IoU.667967,**56 flips**,área mediana1.880,p996.144→**NO PASA**,sin checkpoint012,T3 intacta. Clic real CUA de la app nueva NO verificado; no declarar producto. Ver`constrained_pilot/constrained_solver_result.json` y protocolo§67.11.

**Barrido amortiguación §67.12 (2026-12-22):** campo solver no tiene trayectoria válida a identidad: t>0 ya introduce flips(t.05→1,IoU.431;t.8→44,IoU.615;t1→56). Sin checkpoint012/T3 intacta. No retocar λ/t; cambiar representación/rigididad o modelo3D real.

**Preparador pose-consciente §68 (2026-12-22):** `trazo_pose_normalize.py` normaliza torso2D por frame con RTMW landmarks5,6,11,12→canónico; 192/192 válidos. Solo tronco, NO articula extremidades ni ejecuta carving; no malla. Registros `docs/references/pose_carving/`; R6/R7 no validados.

**Herramientas 1–3 §69 (2026-12-22):** `trazo_pose_articulated.py`(192 landmarks normalizados,ángulos de cadenas),`trazo_multiview_calibrate.py`(calibración dilatación in-sample;IoU medio corregido.9340→.9426),`trazo_voxel_mesh_build.py`+`blender_clean_voxel_mesh.py`(OBJ→BLEND/GLB WIP16.908v,0 boundary/no-manifold,2 islas). **Error previo corregido:**IoU .49/.50/.44 y .22/.25/.20 eran bajos por huecos de muestreo al proyectar vóxeles aislados; rellenar intervalos da .9592/.9712/.8717 y sync .9007/.9672/.8275. Sigue sin base aprobada;R6/R7 no validados,T3 intacto.

**Landmarks interiores §70 (2026-12-22):** `trazo_dense_interior_landmarks.py` añadió989 correspondencias interiores automáticas(264→1253);cobertura19.95%/25.03%;error pred med1.723px,p958.98 ida-vuelta. Son inducidas por TPS,no verificadas;no aplicadas a malla;registro `giro_front_t3_v01/interior_dense/`.

**TPS denso filtrado §71 (2026-12-22):** 934→919 filas tras excluir19 colisiones de IDs;mejor IoU264 .675788/376flips vs919 .658143/646flips;ningúnλ cumple;estaba mal comparar área entre espacios, corregido da mediana~1.7–1.9 y p99>7.8;no se aplica a malla;R6/R7 no validados,T3 intacto.

**Auditoría medición §72 (2026-12-22):** `trazo_measurement_audit.py`;5 hallazgos(3 altos). Área cross-space en alignment/pilot(ratio corregido med1.711,p954.333);IoU carving antiguo falso por huecos(.49/.22→ corrig .959 base/.943 calibrado/.899 sync); colisiones IDs(medición919 filas); umbrales solver no calibrados. STATE_AUDIT no detectó fórmulas; base no validada,T3 intacto.

**Corrección auditoría §73 (2026-12-22):** corregidos MED-01…05; reauditoría postfix6/6 checks OK. Áreas en mismo espacio,reproyección con intervalos,generador IDs sin colisiones nuevas;medición918 filas;T3 intacto. Base no validada.
