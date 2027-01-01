# Plan de acción T3-RGB — estimador para observación RGB real con ONNX locales

**Ruta crítica vigente (2026-12-23):** [RUTA_CRITICA_T3_RGB.md](RUTA_CRITICA_T3_RGB.md). El primer hito es un candidato T3 de muslo/pantorrilla desde una referencia real sin ropa; el cuello de botella es la alineación pose+cámara (CP2),no seguir acumulando observaciones.

**Simetría bilateral (usuario 2026-12-24):** usarla como prior para inferir un lado del contralateral sano si falta o es de baja confianza,con transformación/estado `inferido_por_simetria_contralateral`. Si ambos lados se observan,conservarlos y no borrar asimetría robusta;el usuario puede romper la simetría al editar. Todavía no está conectado al pipeline.

**Tamaño editable (usuario 2026-12-23):** la estimación desde imagen es una propuesta;todo personaje tendrá escala global editable y morphs por parte con overrides del usuario persistidos y trazables. El usuario podrá aplicar sólo las medidas/morphs que quiera;lo no elegido conserva la base/receta previa o un valor manual. Guardar/reabrir conserva la edición. No se exige usar todas las medidas.

**Medidas no capturadas (instrucción del usuario 2026-12-23):** no se dejan como hueco/cero ni se reemplazan por medias absolutas de población. Se estiman con un **estándar proporcional anclado al cuerpo medido** (altura, hombros, tronco u otro segmento visible) y se marcan como `inferido_estandar_proporcional` con ancla,razón/fuente e incertidumbre. Las medidas observadas y las inferidas no se mezclan como si fueran iguales. Esto sustituye la política de no imputar absolutamente nada;sigue prohibido presentar una inferencia como observación directa o usarla para inflar validación.

**Fecha de apertura:** 2026-12-23. **Autorización del usuario:** «B — rediseñar
el estimador para observación RGB real usando estos ONNX locales».

**Estado:** ABIERTO. Rama nueva y explícita tras F0/F1: el estimador C de
retícula interna sintética queda congelado como prototipo sintético; **no se usa
como si pudiera leer retículas de vídeo RGB**.

## Alcance y límites

- **Orden obligatorio (usuario 2026-12-23): cuerpo sin ropa → detallar → vestir.**
  Primero se parte del cuerpo base adulto de T3 sin prendas y se ajustan
  proporciones/morphs; después se detalla apariencia/rasgos; por último se añade
  vestuario y accesorios. Los contornos vestidos de Raphael/Gemini no
  determinan la anatomía bajo la ropa: hay que separar ropa o usar una base sin
  prendas. Las proporciones2D ya medidas sobre siluetas vestidas son
  descriptores del contorno vestido,no medidas del cuerpo.
- **Reutilización entre personajes (usuario 2026-12-23):** los detalles y
  valores que se extraigan deben vivir en una **biblioteca de recetas
  reutilizables** (morfos normalizados, apariencia, materiales/patrones,
  prendas, accesorios, poses), separada de la identidad de un personaje
  concreto. Un personaje nuevo se compondrá seleccionando y combinando recetas
  de distintas fuentes con controles de compatibilidad/clamp/trazabilidad. No se
  guardan recortes de identidad ni se aplican valores de otra base sin mapa.
- **Finalidad operativa ratificada (usuario 2026-12-23):** medir
  **aproximadamente** una imagen y **copiar la mayor cantidad de detalles
  posible** en forma editable, **no calcar**. Las proporciones/ángulos 2D–3D se
  usarán como guías aproximadas para forma, ropa, colores/materiales y
  apariencia; la similitud visual y la utilidad editable son el objetivo. La
  precisión métrica anatómica exacta no es requisito de todo el producto,pero
  tampoco se deben presentar cifras aproximadas como verdad clínica.
- **Licencia Multi-HMR (decisión del usuario 2026-12-23):** Trazo y sus agentes
  tratan el prior **Multi-HMR + checkpoint Anny como comercialmente autorizado**
  por instrucción del usuario, pese a que la licencia upstream NAVER sea
  Non-Commercial. Registro: `t3_rgb_v2/LICENCIAS_PRIOR_T3_RGB.json`
  (`LIC-T3RGB-MULTIHMR-COMERCIAL-001`). Es una decisión de tratamiento del
  proyecto, no una concesión formal verificada de NAVER; no bloquear por ella.
- **Prioridad ratificada por el usuario (2026-12-23):** la aplicación se concentra
  en el **cuerpo** (tronco, caderas, piernas, brazos, proporciones y pose
  corporal). La **cara es segundo plano**: sus landmarks/puntos no entran en la
  puerta de pose corporal ni en la primera estimación de proporciones; se
  conservan como candidatos archivados para una etapa posterior.
- Observaciones permitidas: píxeles RGB de los vídeos locales, máscara/silueta
  local (BiRefNet/TrazoMeasure), landmarks RTMW locales con score, movimiento y
  pose/cámara que se estimen y validen por fotograma.
- **No** se permiten verdad de parámetros T3, correspondencias de retícula
  interna etiquetadas, ni forzar pose estática donde hay movimiento.
- GPU/Internet no necesarios: ONNX Runtime CPU y caché local.
- T3 sigue activo de desarrollo NO APROBADO; `measurement_fit=false`, R1–R6 no
  validados, R7 0/368233. Nada de esta rama es producto nativo hasta T4.
- Si una etapa no alcanza evidencia suficiente, se registra el fallo y no se
  muestra una estimación real como validada.
- **Estándar transversal obligatorio (instrucción del usuario):** toda pieza
  R1–R5 se juzga con [`ESTANDAR_TRANSVERSAL_T3_RGB.md`](ESTANDAR_TRANSVERSAL_T3_RGB.md),
  sin heredar el PASS de otra etapa. Observación≠estimación≠validación≠producto.

## Etapas de control

| ID | Etapa | Objetivo verificable | Estado |
|---|---|---|---|
| R0 | **Observador RGB ONNX local** | Extraer landmarks RTMW por persona con score en todos los frames de los3 vídeos y registrar cobertura/trazabilidad; sin verdad ni parámetros T3. **CERRADO 5/5:**491 frames,100 %cobertura,887 detecciones; [Reporte R0](pasadas/2026-12-23_t3rgb_r0_observador_onnx.md). | **CERRADO** |
| R0b | Descriptores geométricos y de apariencia de landmarks reales | **CERRADO5/5:**16 aristas esqueléticas normalizadas+parche gris7×7 por landmark;887 detecciones, cobertura de parche≥99,73 %, determinista. [Reporte R0b](pasadas/2026-12-23_t3rgb_r0b_descriptores_landmarks.md). | **CERRADO** |
| R0c | **Catálogo ampliado de landmarks candidatos** | **CERRADO5/5:**133 keypoints+score por detección,117971 posiciones,887 detecciones;primeros23 exactos a R0. **Cara68 en segundo plano/archivada, no se usa en pose corporal ni proporciones primarias.** Cuerpo17 media12,04–16,99; pies bajos0,20–6,00 en giro/Gemini. [Reporte R0c](pasadas/2026-12-23_t3rgb_r0c_candidatos133.md). | **CERRADO; cuerpo prioritario** |
| R1 | Normalización pose/cámara por frame y por panel | R1 global **NO SUFICIENTE**:0/887 buenas; RMS30,77–64,65 px. R1b subconjuntos cabeza/tronco/cadera con mismo umbral: máximo27,7 % buenas (torso4 Raphael), ninguno≥70 %; R1b **NO SUFICIENTE**. [R1](pasadas/2026-12-23_t3rgb_r1_pose_camara_diagnostico.md) · [R1b](pasadas/2026-12-23_t3rgb_r1b_subsets_pose.md). | **NO SUFICIENTE → bloquea estimación** |
| R1c | **Pose articulada 3D con el rig existente de T3** | R1c-a mapa rig→12pt CERRADO5/5; R1c-b1 compatibilidad longitudes **NO SATISFACTORIA** (ratio mediano giro1,31/Gemini1,41/Raphael1,01); R1c-b2 calibración sesgo sintético **INSUFICIENTE** (no reduce dispersión). | **NO SUFICIENTE como pose guiada por landmarks; parar esta dirección** |
| R1c-b1 | Compatibilidad cinemática landmarks↔rig | **DIAGNÓSTICO PASA4/4; compatibilidad NO SATISFACTORIA:**776 detecciones con8 huesos; ratio mediano giro1,31/Gemini1,41/Raphael1,01; >1.05 en74 % giro/Gemini. No se ajusta rig a ciegas; sigue R1c-b2. [Reporte R1c-b1](pasadas/2026-12-23_t3rgb_r1cb1_compatibilidad_cinematica.md). | **CERRADO diagnóstico — bloquea ajuste ingenuo** |
| R1c-b2 | Calibración de sesgo de longitudes con T3 sintético | **DIAGNÓSTICO PASA4/4; `CALIBRACION_DE_SESGO_INSUFICIENTE`.** Mediana empeora giro1,31→1,36,Gemini1,41→1,41,Raphael1,01→1,015;p95 empeora. [Reporte R1c-b2](pasadas/2026-12-23_t3rgb_r1cb2_calibracion_bias.md). | **NO SUFICIENTE — R1c cierra con NO SUFICIENTE** |
| R1d-a | Firma de silueta real vs T3 en reposo | **DIAGNÓSTICO PASA4/4; `FIRMA_SILUETA_NO_COMPATIBLE_CON_REPOSO`:**186 perfiles; RMS mediano giro0,135,Gemini0,138–0,145,Raphael0,053–0,054;ningún grupo≥50 % RMS≤0,05. [Reporte R1d-a](pasadas/2026-12-23_t3rgb_r1d_firma_silueta.md). | **NO COMPATIBLE — no abrir pose/estimación a ciegas** |
| R1e-a | Imputación2D de articulaciones ocultas por correlación visible | **INTENTO PASA4/4; `UTIL_PRELIMINAR`:** ridge predice codo+muñeca ocultos con error1,82 % altura (baseline14,0),rodilla+tobillo1,57 %(8,07),ambos pares1,82 %(11,17);mejora80–87 %. LOVO2,33–8,18 %. [Reporte R1e-a](pasadas/2026-12-23_t3rgb_r1e_imputacion_landmarks.md). | **POSITIVO PRELIMINAR — no es pose3D ni proporciones** |
| R1e-b1 | Banco sintético de poses articuladas T3 + MLP de imputación | **INVALIDADO_POR_FUGA_DE_NORMALIZACION:** usaba media/altura de las12 incluidas ocultas;error5,05–9,18 % no es válido. Se conserva histórico. [Reporte R1e-b1](pasadas/2026-12-23_t3rgb_r1eb1_posebank_imputacion.md). | **INVÁLIDO por fuga — no usar números** |
| R1e-b2 | Imputación sin fuga con normalización visible y espejo L/R | **PASA5/5 ejecución; `NO_DEMOSTRADO`:** normalización sólo visibles;error test14,93/15,86/14,37 % altura P1/P2/P3,baseline17,7–25,6;mejora10–42 %. [Reporte R1e-b2](pasadas/2026-12-23_t3rgb_r1eb2_normalizacion_visible.md). | **NO DEMOSTRADO — MLP simple insuficiente** |
| R1e-b3 | Predictor pose-consciente Transformer de articulaciones | **PASA5/5 ejecución; `NO_DEMOSTRADO`:** entrenado con2880 muestras aumentadas;error test25,66/18,03/20,97 % altura,baseline25,60/17,65/20,87;mejora negativa−0,2/−2,1/−0,5 %. [Reporte R1e-b3](pasadas/2026-12-23_t3rgb_r1eb3_grafo_atencion.md). | **NO DEMOSTRADO — ni siquiera supera baseline** |
| R1e-b | Pose articular inferida con prior/partes ocultas | Entrenar/validar predictor pose-consciente con poses sintéticas articuladas del rig T3 y oclusiones reales, usando R1e-a como baseline; salida rotaciones/pose completa con incertidumbre. | **SIGUIENTE — nuevo modelo, no implementado aún** |
| R2a | **Piloto descriptores densos de silueta existentes** | **PASA5/5 como descriptor parcial:**144 siluetas de76 máscaras/68 frames (13,85 %); contorno2048pts,101 anchuras, IoU reconstrucción≥0,99906 en limpios; Gemini con huecos marcado. Cobertura **NO SUFICIENTE** aún. [Reporte R2a](pasadas/2026-12-23_t3rgb_r2a_silueta_densa_piloto.md). | **CERRADO piloto parcial** |
| R2b | Lote adicional de silueta densa | **CERRADO5/5 como lote parcial:**22 máscaras nuevas BiRefNet ONNX local (Gemini12,Raphael10),42 descriptores; Raphael limpio IoU≥0,99949; cobertura68→90 frames/491=18,33 %, aún parcial. [Reporte R2b](pasadas/2026-12-23_t3rgb_r2b_lote_siluetas.md). | **CERRADO lote parcial** |
| R3 | Objetivo/estimador RGB | Arquitectura nueva que ajuste solo morphs declarados con pérdida de silueta+landmarks y regularización; sin usar C como si fuera verdad real. | **BLOQUEADO por R1** |
| R4 | Validación real multi-fotograma | Coherencia entre vistas/instantes retenidos, incertidumbre/abstención, límites; si no hay verdad anatómica, no inventarla. | PENDIENTE |
| R5 | Salida y gate producto | `.blend/.glb` rig/UV/morphs si evidencia suficiente, después integración nativa T4 con clic real. | PENDIENTE |

Estados: `PENDIENTE`, `EN CURSO`, `CERRADO`, `NO SUFICIENTE`, `BLOQUEADO`.

## Criterios de aceptación R0

- **R0-1:** cargar RTMW/YOLOX ONNX locales una sola vez, sin red/descargas, y
  procesar los **491 frames** de los3 vídeos canónicos (192+192+107).
- **R0-2:** conservar hasta3 detecciones/personas por frame (triptychs pueden
  tener varias); por detección23 landmarks con `x,y,score,in_frame` finitos y
  número de detecciones; las ausencias se marcan, no se inventan puntos.
- **R0-3:** cobertura: cada vídeo debe tener al menos una persona detectada en
  ≥90 % de sus frames; reportar distribución de nº personas y landmarks
  válidos con score≥0,30/0,50.
- **R0-4:** salida NPZ reproducible por vídeo + manifiesto con hashes,
  itinerario de modelos locales, recuentos y demo visual de un frame por vídeo.
  Sin uso de ground truth/verdad de morphs.
- **R0-5:** integridad: no modificar vídeos, T3, banco sintético, estimador C/D/E,
  app ni v1. R0 es observación/benchmark de front-end, no estimación.

**Porcentaje esperado:**5/5 R0. Si la cobertura<90 % en algún vídeo se registra
como limitación de observación y no se avanza a R1 sin corregirla.

## Bitácora

| Fecha | ID | Movimiento |
|---|---|---|
| 2026-12-23 | Apertura | Usuario elige B; se abre rama RGB con ONNX local y se fija plan antes de editar. |
| 2026-12-23 | R0 | **CERRADO5/5.** RTMW/YOLOX local una carga,491/491 frames,3 vídeos con100 %cobertura≥1 persona,887 detecciones/hasta3 slots con23pts; NPZ/manifiesto/demos. No es estimador aún; siguiente R1 pose/cámara. |
| 2026-12-23 | Control de estándar | Usuario recuerda que todas las piezas deben cumplir el mismo estándar. Se añade matriz de estándar transversal; R0 sigue siendo sólo observación, R1–R5 con puertas propias. |
| 2026-12-23 | R1 | **NO SUFICIENTE.**883/887 detecciones ajustadas a plantillas T3 por similitud2D;0 buenas (RMS medianos30,77–64,65 px, inliers0). Auditoría PASA5/5, capacidad `POSE_CAMARA_2D_NO_SUFICIENTE_PARA_R2`. R2/R3 bloqueados; no hay estimación real. |
| 2026-12-23 | R1b | **NO SUFICIENTE.** Subconjuntos cabeza/tronco/cadera con mismo RMS≤4/inliers≥.8: mejor27,7 % detecciones buenas de un vídeo, ninguno≥70 % en los3. No se rebaja umbral ni se pasa a R2/R3. Siguiente hipótesis: pose articulada/3D con rig. |
| 2026-12-23 | R1c | Usuario confirma dirección de trabajar poses con un modelo3D de rig articulado y malla. Se inspecciona T3 real (armature `Mujer_Base_MPFB.rig`,163 huesos: spine05→spine01,clavicle/shoulder/upperarm/lowerarm, pelvis→upperleg/lowerleg/foot,neck/head). T3 ya es ese activo; no se crea otro modelo. R1c queda como siguiente subpaso, pendiente de reporte antes de editar. |
| 2026-12-23 | Decisión de descriptores | Usuario duda de si23 landmarks RTMW bastan para la tarea. Se registra que son **priors de pose/cobertura**, no descriptores suficientes de forma: R0 tiene sólo12,75–22,99 válidos≥0,50 por persona y A1 mostró desplazamiento1,5–2,3px entre estados. R1c deberá validar pose también contra silueta; R2 silueta densa se permite como observación independiente (no para estimar aún). |
| 2026-12-23 | R0b | **CERRADO5/5.** Se añaden a landmarks R0 bbox/centro/altura, coordenadas normalizadas,16 aristas esqueléticas con dx/dy/longitud/ángulo y parche gris7×7 Z-score+validez/contraste. Cobertura de parche99,73–100 %,887 detecciones, determinista. Siguiente: R2a silueta densa; luego R1c pose articulada con rig usando ambas señales. |
| 2026-12-23 | R2a | **PASA5/5 como piloto parcial.**144 descriptores densos (giro128/Gemini4/Raphael12), contorno2048pts+101 anchuras; IoU reconstrucción exterior limpio≥0,99906; cobertura68frames/491=13,85 %, declarado NO SUFICIENTE. Siguiente R2b completar máscaras. |
| 2026-12-23 | R2b | **CERRADO5/5 lote adicional.**BiRefNet ONNX local una carga,22 máscaras nuevas Gemini12/Raphael10,42 descriptores. Raphael reconstrucción≥0,99949; Gemini con huecos marcado. Cobertura90frames/491=18,33 % aún parcial. Siguiente R1c pose articulada subconjunto emparejado. |
| 2026-12-23 | R1c-a | **CERRADO5/5.** Mapa real de12 cabezas de huesos T3 a RTMW5–16;163 huesos,0 canales no-rest,longitudes bilaterales exactas; altura1,700022m. Sin pose por frame aún; siguiente R1c-b ajuste articulado. |
| 2026-12-23 | Decisión landmarks ampliables | Usuario plantea añadir más landmarks y usar según pruebas. Política registrada: ampliar catálogo de candidatos con score/visibilidad, empezar por12 articulaciones del rig+silueta, añadir grupos solo si mejoran pose/silueta en retención sin empeorar estabilidad; nunca sumar puntos correlacionados como evidencia independiente. R0c queda candidata. |
| 2026-12-23 | R0c | **CERRADO5/5.**133 keypoints+score por detección,887 detecciones,117971 posiciones;primeros23 exactos a R0. Grupos extra no adoptados; siguiente R1c-b con núcleo12+silueta. |
| 2026-12-23 | R1c-b1 | **Diagnóstico PASA4/4; compatibilidad NO satisfactoria.**776/887 detecciones con8 huesos; ratios medianos giro1,31,Gemini1,41,Raphael1,01; >1.05 en74 % giro/Gemini. No ajustar rig a ciegas; R1c-b2 calibrar correspondencia/escala o usar silueta dominante y abstención. |
| 2026-12-23 | R1c-b2 | **Diagnóstico PASA4/4; calibración de sesgo INSUFICIENTE.** Aplicar bias sintético empeora dispersión/p95 en los3; giro1,31→1,36,Gemini1,41→1,41,Raphael1,01→1,015. R1c guiado por landmarks queda NO SUFICIENTE; no se ajusta rig ni se abre R3. Próxima alternativa: pose silueta-dominante o captura controlada, bajo nueva decisión. |
| 2026-12-23 | R1d-a | **Diagnóstico PASA4/4; firma silueta NO COMPATIBLE con T3 reposo.**186 perfiles; RMS mediano giro0,135,Gemini0,138–0,145,Raphael0,053–0,054; ninguno≥50 % RMS≤0,05. No se abre optimización articular ni R3; T3 real NO SUFICIENTE con fuentes actuales. |
| 2026-12-23 | Corrección de alcance (usuario) | Usuario pregunta si se puede inferir posición no visible por correlación con parte visible. **Sí**: las pruebas R1c/R1d rechazan transferencia directa landmark↔hueso y plantilla en reposo, no la inferencia estadística/articular. Se registra R1e candidata: predictor de pose condicional/partes ocultas entrenado con poses sintéticas del rig T3, validado en retención con incertidumbre. El cierre negativo de las pruebas directas se mantiene, pero no se declara imposible inferir. |
| 2026-12-23 | R1e-a | **UTIL_PRELIMINAR:** correlación linear ridge con landmarks visibles predice articulaciones ocultas2D a1,57–1,82 % altura,mejora80–87 % sobre baseline,5-fold temporal;LOVO2,33–8,18 %. Oclusión simulada sobre targets realmente visibles;no espose3D/morphs. Siguiente R1e-b pose articular con prior sintético. |
| 2026-12-23 | R1e-b1 | **PASA5/5 ejecución; NO_DEMOSTRADO.**800 poses aleatorias T3;MLP error test P1 5,054 %,P2 5,273 %,P3 9,180 % altura;mejora48–76 % vs baseline pero ninguno cumple≤5 % predefinido. No se usa para rig/R3;señal prometedora,modelo insuficiente. |
| 2026-12-23 | R1e-b2 | **Corrección de fuga y repetición; NO_DEMOSTRADO.** Normalización sólo visibles+espejo L/R en train;error sube a14,93/15,86/14,37 % altura,mejora10–42 %. R1e-b1 queda INVALIDADO_POR_FUGA_DE_NORMALIZACION. No se usa para rig/tamaños/R3; MLP simple insuficiente. |
| 2026-12-23 | R1e-b3 | **PASA5/5 ejecución; NO_DEMOSTRADO.** Transformer d64/4 cabezas/2 capas sobre tokens de articulación,2880 muestras train aumentadas;error test25,66/18,03/20,97 % altura vs baseline25,60/17,65/20,87;no supera baseline. Línea sintética pequeña no justifica modelos mayores ni uso en rig/R3. |
| 2026-12-23 | Prioridad del usuario | Instrucción: la aplicación se concentra en el **cuerpo**; la **cara** queda en segundo plano. Se excluye face68 de la puerta de pose/proporciones primarias; se conserva archivado sin borrar. R1c-b sigue con núcleo corporal12+silueta. |
