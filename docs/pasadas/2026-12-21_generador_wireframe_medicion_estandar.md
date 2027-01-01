# Reporte de pasada — 2026-12-21 — Generador de wireframe y medición estandarizada de referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / medición estandarizada de referencias.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Necesito un generador de wireframe para medir las fotos con las mismas definiciones siempre, de modo que la información se pueda traducir en datos confiables y comparables, y que todos los procesos estén en el protocolo con lógica, sin pasos arbitrarios.»
- **Entrega verificable:** `docs/references/WIREFRAME_MEASUREMENT_PLAN.json` (plan canónico versionado: landmarks, segmentos, estaciones, bandas, normalización, reglas de validez); `tools/trazo_wireframe.py` (genera overlay wireframe + JSON de mediciones para una foto/panel); `--all` procesa todos los paneles de la base de referencias; integración en `trazo_reference_db.py` tras construir la DB; sección de wireframe en TrazoReview; protocolo §20 y AGENTS con el proceso completo y su lógica.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 plan canónico contiene landmarks RTMW usados por las herramientas existentes, segmentos esqueléticos, 5 estaciones por segmento, 21 bandas de silueta, normalización y reglas de validez/missing;
  C2 `trazo_wireframe.py` genera overlay visual y JSON para una imagen con máscara; las medidas usan IDs y fórmulas del plan, no nombres ad hoc;
  C3 el generador maneja landmarks ausentes/score bajo sin inventar: `valid:false`/null y motivo, no cero falso;
  C4 `--all` procesa los **16 paneles** de las 12 referencias admitidas (o registra fallo explícito por panel) y escribe `WIREFRAME_MEASUREMENTS.json` y overlays;
  C5 el botón único / `trazo_reference_db.py` ejecuta el wireframe automáticamente después de la DB y actualiza el estado/review;
  C6 TrazoReview muestra el wireframe (métricas, validez y overlays) y es local/sin Internet;
  C7 protocolo §20 + AGENTS documentan todo el proceso: imagen→ingesta→wireframe→medidas→DB/review→posible uso para corregir base; qué significa cada número y qué NO se puede concluir; IA local válida, sin Internet; no 3D/R1–R6/R7 sin puerta;
  C8 `check_scope`, pruebas/selftest/build siguen OK; `measurement_fit` sigue false, R7 0 y T8 bloqueado.
  Éxito alto ≥90 % (8/8).
- **Prueba en la app nativa:** el botón único ya existente lanza el worker; tras la DB se ejecuta el wireframe. Para esta pasada la verificación es por worker/CLI + estado + `preview home`; ratón real sigue pendiente por CUA.
- **Método de medición de precisión:** por panel, usar la máscara elegida de la admisión (BiRefNet local + refinamiento adaptativo) y RTMW Wholebody XL local en 23 puntos. Plan fijo: puntos con score≥0.55 e in-frame; segmentos y estaciones fijos; normalización por `reference_scale_px` = ancho de hombros si es válido, si no caderas, si no altura bbox/3 (se registra cuál); 21 bandas de silueta; incertidumbre/validez explícita; no coordenadas 3D ni identidad.
- **Medidas de la base:** base bloqueada por `measurement_fit=false`; R1–R6 no validados y R7 0 aplicadas. Esta pasada añade datos de referencia para corregir la base, no la valida.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Procesa los paneles ya admitidos de todas las referencias locales (incluidas las poses de la elfa); no modifica la malla ni aplica marcas.
- **Integración en el generador (obligatoria):** el botón único alimenta DB→wireframe→datos para corrección; los datos quedan en `docs/references/wireframe/` y enlazados desde la DB/review.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas. El wireframe no sustituye R7.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`WIREFRAME_ESTANDAR_GENERADO / 8 de 8` — plan canónico + 16/16 paneles con wireframe/medidas; integrado en botón único; 2D, no validación R1–R6/R7.

## Pedido literal

> «siguiendo el protocolo necesitamos un generador de wireframe para medir las fotos y que siempre siga las mismas medidas y asi poder tomar esa informacion y traducirla en mas datos para poder tener datos confiables . agrega todos los procesos al protocolo y que tengan logica para que no de hagan cosas a lo tonto»

## Cambio único

- Plan canónico de wireframe/medidas + generador local + integración automática en el botón único + protocolo §20. No se modifica la malla ni se desbloquea la base.

## Resultado

## Resultado

- **C1** true: `docs/references/WIREFRAME_MEASUREMENT_PLAN.json` v1.0, SHA-256 `7228ff3e456f…`; contiene 23 landmarks RTMW (0–4 faciales/auxiliares, no cuello dibujado), 12 segmentos SG01–SG12, estaciones [0,.25,.5,.75,1], 15 aristas, 21 bandas de silueta, normalización fija hombros→caderas→bbox/3→imagen/3, validez score≥0.55 e in-frame, missing=null y prohibición de imputar.
- **C2** true: `tools/trazo_wireframe.py` compila y ejecuta: para azul generó overlay y JSON con IDs del plan, 13/23 landmarks válidos, 8/12 segmentos válidos, 21/21 bandas, `reference_scale_px=136.23` por SG01. Los no válidos (piernas) quedaron `value_px:null`, `ratio:null` con motivo (outside_frame/score_below_0.55). Se corrigió durante la prueba el error de dibujar puntos faciales 0–4 como cuello: se quitaron esas aristas y se renombraron como rostro/auxiliares.
- **C3** true: caso azul: SG07–SG10 inválidos con motivos explícitos, sin valores cero ni interpolación; los válidos conservan px y ratio. La cobertura parcial se informa (`valid_segments`, `valid_landmarks`, filas válidas).
- **C4** true: `--all` procesó **16/16 paneles** de las 12 referencias admitidas: **0 errores**, 13–23 landmarks válidos por panel, 8–12/12 segmentos válidos, 21 bandas en todos, escala SG01 (ancho de hombros) en los 16. Archivos: `docs/references/wireframe/WIREFRAME_MEASUREMENTS.json` + 16 JSON y 16 PNG overlay; plan SHA registrado en cada panel.
- **C5** true: `trazo_reference_db.py` ahora ejecuta automáticamente `trazo_wireframe.py --all` tras construir la DB; `REFERENCE_DB.json` incluye `wireframe: {panel_count:16, valid_panels:16, error_panels:0, measurements_path, plan_path}`; estado final: `Base lista: 12/12 referencias admitidas; wireframes: 16/16`. El botón único de Inicio sigue llamando al mismo worker; no se añadió otra UI.
- **C6** true: TrazoReview regenerado (6.64 MB) incluye sección `wireframe`: plan versión/SHA, tabla de 16 paneles con landmarks/segmentos/bandas/escala/overlay, 3 overlays embebidos y enlaces al plan/medidas. Todo local, sin red.
- **C7** true: protocolo §20 añadido y AGENTS actualizado: plan canónico versionado, proceso lineal completo, reglas de normalización/validez/missing, qué puede y no puede concluirse, límites 2D/no 3D/no R1–R6/R7, IA local permitida y sin Internet; cambiar el plan exige nueva versión. Se documentó la lógica de cada paso; no hay pasos “a lo tonto”.
- **C8** true: `trazo_wireframe.py`, `trazo_review.py` y `trazo_reference_db.py` compilan; el flujo completo terminó exit 0; 16 overlay/medidas presentes; no se modificaron mallas/GLB/R7. Evaluación final sigue bloqueada por `r7_marks` + `measurement_fit`; R7 0 aplicadas; T8 bloqueado. Prueba de ratón real sigue pendiente por CUA; el worker/estado y previews nativos se verificaron.
- **Resultado 8/8 = 100 %** de la pasada. Datos nuevos: 16 paneles x (hasta 12 segmentos + hasta 23 landmarks + 21 bandas) normalizados por escala fija y con validez explícita. Sirven para TrazoFit y para corregir la base; **no la validan automáticamente**.
