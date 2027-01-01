# Reporte de pasada — 2026-12-22 — Muestra de cambios globales T3 v02 para decisión

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1`/`T2` — medir y probar morphs de la base; no `T8`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «el cambio es demasiado sutil, necesitamos una muestra de cambios en todo el modelo para poder medir cómo vamos y poder tomar decisiones.»
- **Antecedente:** candidato v01 (`measure-thigh-circ-incr` .35→.50) midió solo +1,50 mm de muslo, IoU .9957/.9963/.9956; es una prueba de pipeline, no una muestra útil para decidir forma. §30 dejó cotas espaciales de malla y acoplamientos R4; §29 dejó proxies/objetivos parciales. Tolerancia R4≤0.1 mm no está aprobada.
- **Entrega verificable:** `tools/blender_t3_showcase_v02.py` sobre T3 fuente: 7 variantes de dosis alta, cada una sobre copia en memoria con cotas de malla §30: `bust_sag`, `glutes`, `hips`, `thighs`, `calves`, `waist_decr`, `global_showcase` (combinación de las cinco regiones sin cintura). Mide antes/después (geometría mesh-guided: width/proyección de busto, cintura, cadera/glúteo, muslo, pantorrilla); renderiza frente/perfil/espalda de cada variante; `tools/trazo_showcase_app_metrics.py` ejecuta `TrazoCompare.exe` nativo contra baseline v01 y crea hoja de contacto matriz + GLB/BLEND del `global_showcase`; salidas `docs/references/morph_candidates/T3_SHOWCASE_V02.json`, `docs/references/app_candidate_metrics/t3_morph_v02_showcase/`, `docs/media/3d/candidates/t3_morph_v02_showcase/`, `assets/models/candidates/t3_morph_v02_showcase/`. Estado UI/DB enlazado.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 partir de T3 fuente SHA y baseline v01; definir variantes/dosis altas explícitas; solo shape keys MPFB sobre copia en memoria; no tocar T3 canónica.
  C2 medir cada variante en las cotas z de malla §30, registrar cambios en mm/% para cintura/busto/glúteo/cadera/muslo/pantorrilla; sin NaN ni clamp silencioso; verificar restauración exacta de keys/vértices.
  C3 registrar guards R4 (cintura≤0.1 mm) y R5/R6 proxies sin ocultar fallos; una muestra global que falle se etiqueta `MUESTRA_EXPERIMENTAL_NO_CANDIDATA`, no aprobada.
  C4 renderizar las 7 variantes ×3 vistas y comparar cada una contra baseline con `TrazoCompare.exe` nativo; guardar IoU/borde/bandas por vista. La referencia es baseline, no verdad anatómica.
  C5 crear hoja de contacto matriz legible (variantes × vistas) y guardar BLEND/GLB solo de la muestra global; reimportar GLB en Blender y verificar shape keys/valores; registrar hashes.
  C6 estado `MUESTRA_EXPERIMENTAL_PARA_DECISION / NO APROBADA` en DB/UI/estado; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado; explicar qué comparación sirve para decidir y qué no valida.
  C7 `check_scope`, compilación/tests/selftest; originales intactos; protocolo §32/estado.
  Éxito ≥90 % (7/7). Si una variante falla guards, se conserva su resultado y se informa; no se cambia el criterio tras ver cifras.
- **Método de medición de precisión:** geometría: malla T3 evaluada, bandas congeladas de §30, cluster central y unilateral derecho, mm en mundo; cero repetibilidad conocido; app: `TrazoCompare.exe` nativo contra render baseline 900×1200 de v01, por vista. Dosis altas = modificación de keys existentes, no nuevas morphs; sin escala de aprobación R1–R6.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233 px; T8 bloqueado. La muestra global es para decidir dirección/dosis, no candidata final.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3 y cotas de su malla; no toca originales/marcas.
- **Integración en el generador:** muestra y métricas nativas enlazadas en DB/UI/estado para revisión; no se expone como producto/Personaje 3D.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`MUESTRA_EXPERIMENTAL_PARA_DECISION / NO APROBADA / 7 de 7 casos` — 7 variantes dosis alta ×3 vistas, mesures malla+TrazoCompare nativo; global visible pero falla R4/R5; ningún candidato aprobado.

## Pedido literal

> «el cambio es demasiado sutil, necesitamos una muestra de cambios en todo el modelo para poder medir como vamos y poder tomar decisiones»

## Cambio único

- Pasar de una prueba sutil de muslo a una muestra multirregión de dosis alta, medida con malla+app, sin declarar candidato aprobado.

## Resultado

## Resultado

- **C1** true: fuente SHA 48455da3… coincide; 7 variantes definidas con dosis altas; shape keys aplicadas en memoria sobre T3 fuente; T3 canónica/rigada intactas; restauración de keys y vértices diff 0.
- **C2** true: medidas mesh-guided en cotas §30; cambios globales: cadera +27.37mm, glúteo +13.19mm, muslo +11.41mm, pantorrilla +1.63mm, busto proyección −5.60mm, cintura ancho −0.34/depth +8.81mm; regionales registradas; sin NaN/clamp.
- **C3** true: guards R4/R5 registrados sin ocultar fallos. `thighs` y `calves` R4/R5 limpios; `bust_sag` R4 fail (waist depth+11.47mm); `glutes` R4 fail (depth+.889) y R5 hip mayor; `hips` R4 fail (ancho+2.19) y R5 hip mayor; `waist_decr` R4 fail por diseño (control); `global_showcase` R4 fail (depth+8.81) y R5 hip mayor. Etiquetada NO candidata.
- **C4** true: 7 variantes×3 vistas renderizadas; TrazoCompare nativo contra baseline v01: IoUs por variante (mean) bust_sag .99230, glutes .97260, hips .97703, thighs .98580, calves .99073, waist_decr .99233, global .94703 (frente .9702/perfil .9050/espalda .9659; p95 máx4.414 px). Informes nativos por variante/vista guardados. Baseline v01 12 muestras/variantes8 (limitación de render registrada).
- **C5** true: hojas `showcase_matrix.png` y `baseline_vs_global.png` legibles; BLEND/GLB global guardados; Blender reimportó GLB `FINISHED`,4mallas,82 shape keys, valores de las seis keys correctos.
- **C6** true: estado `MUESTRA_EXPERIMENTAL_PARA_DECISION / NO APROBADA`; DB/UI 135 campos enlazan registro, hojas, IoUs y deltas; `measurement_fit=false`, R1–R6 no validados, R7 0, T8 bloqueado.
- **C7** true: check_scope PASA, pycompile OK, tests65/selftest54 previos OK; originales intactos; protocolo §32.
- **Resultado 7/7**. **Ya hay muestra visible en todo el modelo y métricas nativas para decidir.** La muestra global no es candidata aprobada: falla R4/R5; evidencia que dosis altas y cambios de cadera/glúteo/busto producen acoplamientos no aceptables. Próxima decisión/dosis debe partir de esta matriz; no promover la global.
