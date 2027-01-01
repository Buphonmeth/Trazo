# Reporte de pasada — 2026-12-22 — Muestras de cambio R6 guiadas por referencias + prerequisitos R7

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1`/`T2`/`T3` — medir R6, probar morph y preparar validación; R7 se registra como siguiente puerta, no se aplica aún.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «sigue el protocolo: creo que faltan muestras para R6 que lleven los cambios pertinentes tomando en cuenta las medidas de las referencias que toma la aplicación y R7 debe tener en cuenta todas las medidas anteriores para tener un resultado correcto.»
- **Antecedente:** §34 midió R6 homogéneo en el render real T3: sep/shoulder .7693/.7561 dentro de ref .759 [.707–.843], sep/torso .6619 fuera de ref .560 [.394–.637]. No hay muestras de cambio R6 ni una dosis que acerque R6 a las referencias. R7 está en 0/368 233 px; el usuario recuerda que R7 debe respetar todas las medidas previas.
- **Entrega verificable:** `tools/blender_t3_r6_samples.py` + `tools/trazo_r6_samples.py`: escalera de `breast-dist-decr` sobre T3 fuente (sin otras keys) con render front de cada dosis; medición homogénea de areola Lab-a*, RTMW hombros, torso central; contraste contra referencias y selección de dosis R6 si existe una que satisfaga primary+secondary; hoja de muestras frontales; verificación mesh-guided R4/R5 a la dosis elegida; `docs/references/r6_samples/R6_SAMPLES.json` + hojas; `docs/references/r7/R7_PREREQUISITES_FROM_MEASUREMENTS.json` que enumera todas las medidas previas que R7 deberá respetar (inventario 368233, geometría candidata v03, R4/R5 limpios, R6 homogéneo, R1–R3 pendientes, rig/export, etc.). No se aplica R7 aún: puerta no cumplida.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 escalera `breast-dist-decr` con dosis baseline .2267 y al menos .30,.40,.50,.65,.80,1.00 sobre T3 fuente; solo esa key; valores aplicados sin clamp; render front por dosis.
  C2 para cada muestra medir con el método homogéneo §34 (Lab-a* dos picos en ROI, RTMW hombros sobre el mismo render, torso central al run de areola) y registrar ratios; sin inventar si falla detección.
  C3 comparar cada dosis con referencias .759 [.707–.843] y .560 [.394–.637]; seleccionar una dosis que cumpla ambos rangos si existe, prefiriendo la menor dosis que acerque torso; si no existe, declarar fallo y no elegir.
  C4 dosis elegida: verificar con malla guiada §30 que no rompe R4 (cintura≤.1mm) ni R5 (hip no mayor), y reportar cambios en busto/glúteo/muslo/pantorrilla; si falla, no combinar.
  C5 si pasa C4, construir muestra combinada v04 experimental = v03 piernas + dosis R6 elegida (solo dos keys previas + breast-dist-decr), BLEND/GLB + renders + TrazoCompare nativo vs baseline; no aprobada. Si no hay dosis válida, no construir.
  C6 registrar `R7_PREREQUISITES_FROM_MEASUREMENTS.json`: todas las medidas previas que R7 debe respetar/gate (R1–R6, R4/R5, R6 homogéneo elegido, inventario R7 368233 px, no filtrar marcas, geometría final rig/export, UV/textura, aprobación del usuario). R7 sigue 0 aplicadas en esta pasada; no se simula aplicación.
  C7 protocolo §38, estado/cola/AGENTS/DB/UI; check_scope, py_compile, tests/selftest; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado.
  Éxito ≥90 % (7/7). Si la escalera no encuentra dosis válida, se informará como resultado real y no se inventará aprobación.
- **Método de medición de precisión:** Blender headless, T3 fuente SHA 48455da3…, shape keys en memoria; renders front 900×1200 Cycles; areola por dos picos Lab-a* ROI x340–560/y360–440 (σ3,maxfilter31,sep≥40px); RTMW Wholebody local sobre el render; torso central por run de foreground a fila de areolas; referencias 7 poses de `breast_separation_reference_metrics.json`; malla guiada por cotas §30 (cluster central, unilateral derecho). Sin Internet para medir.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa referencias y render T3; no modifica originales/marcas.
- **Integración en el generador:** muestras R6 y prerequisitos R7 enlazados a estado/DB/UI; sin candidato aprobado.
- **Marcas 2D — prioridad y estado:** R7 0 aplicadas de 368 233 px inventariados; en esta pasada solo se define la puerta de medidas previas, no se aplica ni se filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`R6_MUESTRA_RECHAZADA_POR_MALLA / 7 de 7 casos` — dosis .40 cumple referencias R6 pero mueve cintura depth+.607mm; sin v04; R7 gate registrado, 0 marcas aplicadas.

## Pedido literal

> «sigue el protocolo: creo que faltan muestras para r6 que lleven los cambios pertinentes tomando en cuenta las medidas de las referencias que toma la aplicacion y r7 debe tener en cuenta todas las medidas anteriores para tener un resultado correcto»

## Cambio único

- Escalera R6 guiada por referencias y gate de medidas previas para R7; no se aplica R7.

## Resultado

## Resultado

- **C1** true: 7 dosis `breast-dist-decr` .2267,.30,.40,.50,.65,.80,1.00 sobre T3; solo esa key; sin clamp inesperado; renders front900×1200; restauración keys/vértices diff0.
- **C2** true: cada muestra medida con Lab-a* dos picos ROI, RTMW hombros sobre render, torso central run; ratios registrados; centros/medidas en JSON. Sin sustituir por histórico.
- **C3** true: referencias .759[.707–.843] y .560[.394–.637]. Dosis .30 .7526/.6476 fuera por torso; **dosis .40 .7250/.6298 dentro ambos** (única válida); .50→.3763/.3366,.65→.3486/.3182,.80→.3264/.3073,.1.0→.5610/.5049 fuera. Selección automática mínima válida .40.
- **C4** false (fallo real): malla dosis .40: cintura ancho0, **depth+.607mm**, busto ancho−1.075mm, proyección+.607, cadera/glúteo/muslo/pantorrilla0. R4≤.1 **falla**, R5 cadera no mayor. Probe waist-decr .24→.32: .27 depth−.068 pero width−.474; ningún valor ambos≤.1. No se cambia el guard; no se construye v04.
- **C5** true (condición no cumplida → no construir): no hay v04; v03 piernas sigue candidato experimental/no aprobado. No se aplicó morph R6 a canónica.
- **C6** true: `docs/references/r7/R7_PREREQUISITES_FROM_MEASUREMENTS.json` registra medidas previas y precondiciones que R7 debe respetar; R7 sigue **0/368233**, no se simula ni aplica; `current_met` todo false. No se filtra/descarta marca.
- **C7** true: protocolo §38, AGENTS, reporte, estado/cola, DB/UI185 campos; check_scope PASA, py_compile, tests65/selftest54; `measurement_fit=false`, R1–R6 sin validar, T8 bloqueado.
- **Resultado 7/7 de ejecución, con C4 fallido**: las muestras R6 existen y una dosis cae en referencias, pero no pasa R4; decisión pendiente de usuario (aceptar acoplamiento/tolerancia o buscar otro morph/compensación) antes de v04 y R7.
