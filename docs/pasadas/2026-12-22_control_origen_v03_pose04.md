# Reporte de pasada — 2026-12-22 — Control origen mamario v03: z más alto/estrecho + más excursión

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` control experimental guiado por medidas; preparación T3/T4.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua siguiendo el protocolo y agregando los datos a los registros». Tras v02 (§42): pliegue máximo válido .3394 a dosis .5 vs target pose04 .7211; cintura depth+.342/.684mm a dosis .25/.5; dosis .75–1 deforman y colapsan lecturas. Usuario mantiene pose04/04_1.
- **Entrega verificable:** `tools/blender_t3_breast_origin_control_v03.py` (nuevo, conserva v01/v02): shape key `breast_root_medial_incr_v03` sobre T3, gz centro1.080 σ.030 (vs v02 1.075/.038), MX .042/MY .025 (vs .026/.018), gx .085 σ.060, misma máscara areola; seed build. `tools/trazo_breast_origin_samples_v03.py` mide 5 dosis con targets pose04 y guards; registros nuevos `docs/references/breast_origin_control/v03/*`. Si hay dosis válida se prepara v04; si no, no se promueve.
- **Prueba de aceptación (definida antes de probar):** 7 casos:
  C1 conservar v01/v02 y T3; crear v03 en copia/seed build con parámetros declarados; documentar activos/pesos/restauración/mezcla completa Basis.
  C2 dosis .0,.25,.50,.75,1.0, render front900x1200 y métricas malla/pliegue/ratio homogéneos.
  C3 misma regla: targets pose04 .777/.637/.7211; |sep/h-.777|≤.03, |sep/torso-.637|≤.03, |cleft-.7211|≤.05; R4 cintura ancho/profundidad≤.1mm; R5 cadera no mayor; glúteo/muslo/pantorrilla no bajar>.1mm. No cambiar tolerancias tras ver.
  C4 registrar todas las dosis y hoja; si hay varias válidas elegir la menor; si no, sin dosis válida.
  C5 si existe dosis válida, construir v04 experimental = v03 piernas (keys muslo1.0,pantorrilla.70) + key v03 al valor elegido, BLEND/GLB/renders/TrazoCompare nativo; si falla guard o no hay dosis, no construir.
  C6 R7 0/368233 sin aplicar; prerequisitos actualizan v03; no filtrar.
  C7 protocolo§43/estado/cola/AGENTS/DB/UI; check_scope,py_compile,tests/selftest; gates false.
  Éxito≥90%(7/7) incluyendo fallos reales reportados.
- **Método de medición de precisión:** mismo pipeline §34/§39/§41: Lab-a* areola ROI, RTMW hombros, run central torso, cleft gris8; malla guiada §30; renders front. Proxy no verdad clínica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3/target pose04; no originales.
- **Integración en el generador:** registros/seed experimental; no canónica.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONTROL_ORIGEN_V03_SIN_DOSIS_VALIDA / NO_APROBADO / SERIE v01-v03 SIN CANDIDATO` — dosis.25 R4 pass con cleft .3110 vs target .7211; .5+ colapsa; no v04.

## Pedido literal

> «continua sigueindo el protocolo y agregando los datos a los registros»

## Cambio único

- Control origen mamario v03 como nueva hipótesis; v01/v02 conservados; sin tocar T3/R7.

## Resultado

## Resultado

- **C1** true: v01/v02/T3 conservados; v03 key nueva MX.042/MY.025, gz1.080/.030, gx.085/.060, máscara igual; 846 activos, max peso.8763, restore diff0.
- **C2** true: 5 dosis render/medidas en v03 JSON; hoja v03.
- **C3** false: sep/h .7693/.7819/.4049/.4106/.4106; sep/torso .6619/.6619/.3429/.351/.351; cleft .1502/.3110/.0301/.0039/−.0014. Dosis.25 R4-pass pero cleft .3110 vs .7211 (error .4101) y sep/torso no llega target; .5+ colapsa forma/lectura. Target no cumplido.
- **C4** true: todas las dosis registradas, ninguna válida; R4 pass solo .25 (depth+.062mm/ancho−.035), proj+4.704, busto ancho−.796, resto0.
- **C5** true(no procede): no v04; v03 seed build no candidato; T3 intacta.
- **C6** true: R7 0/368233; prereqs actualizados con serie v01–v03 sin dosis válida; no filtra.
- **C7** true: docs §43, DB/UI/estado/cola/AGENTS; scope PASA, pycompile/tests/selftest; gates false.
- Resultado7/7 de ejecución, C3 fallido: v03 logra la mejor composición R4-pass (.3110) pero no R6; serie v01–v03 concluye sin candidato. No seguir escalando a ciegas; R6 no validado.
