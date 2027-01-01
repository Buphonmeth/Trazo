# Reporte de pasada — 2026-12-22 — Control origen mamario v02: más excursión, caída vertical estrecha

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` control/morph experimental guiado por medidas; preparación T3/T4.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua siguiendo el protocolo y agregando los datos a los registros». Continuación del intento §41: v01 mejoró pliegue .1502→.3060 pero no alcanzó target pose04 .7211 y falló R4 desde dosis .25 por cintura (+1.443mm depth/−.434 ancho). Usuario mantiene elección pose04/areola04_1.
- **Entrega verificable:** `tools/blender_t3_breast_origin_control_v02.py` (copia segura, no sobrescribe v01): nueva shape key `breast_root_medial_incr_v02` sobre T3, con **MX .026m, MY .018m** (más excursión que v01 .010/.010) y **gz centro1.075, σ.038** (caída más estrecha que v01 centro1.055,σ.065) para limitar cintura; gx centro.085 σ.060; máscara areola radial similar. Seed solo build. `tools/trazo_breast_origin_samples_v02.py` mide dosis 0,.25,.50,.75,1 con targets pose04 y guards; registros nuevos `docs/references/breast_origin_control/v02/*`. Si ningún resultado cumple, no v04; si cumple, se podrá preparar candidato v04 solo tras guard.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 conservar intactos v01 y T3 canónica; crear v02 en copia/seed build con campos declarados (MX .026, MY .018, gx centro.085 σ.060, gz centro1.075 σ.038, máscara areola igual); documentar activos/pesos/restauración; mezcla completa Basis+keys.
  C2 dosis .0,.25,.50,.75,1.0 con renders front900×1200 y métricas malla; medir pliegue, sep/h, sep/torso con método homogéneo.
  C3 misma regla predefinida que v01: objetivo pose04 .777/.637/.7211; tolerancias |sep/h−.777|≤.03, |sep/torso−.637|≤.03, |cleft−.7211|≤.05; R4 cintura ancho/profunción≤.1mm; R5 cadera no mayor; glúteo/muslo/pantorrilla no bajar >.1mm. No cambiar denominadores tras resultado.
  C4 registrar datos por dosis y hoja visual; si hay dosis válida, elegir la menor que cumpla; si no, estado sin dosis válida.
  C5 si hay dosis válida, construir candidato experimental v04 combinando v03 piernas+key v02 (BLEND/GLB + renders + TrazoCompare nativo) y medir guard; si no, no construir ni afirmar mejora válida.
  C6 R7 sigue0/368233 sin aplicar; prerequisitos actualizan intento v02; no filtrar.
  C7 protocolo§42/estado/cola/AGENTS/DB/UI; check_scope,py_compile,tests/selftest; `measurement_fit=false`, R1–R6 sin validar, T7? T8 bloqueado.
  Éxito≥90% (7/7) incluyendo fallos reales reportados.
- **Método de medición de precisión:** mismo pipeline §34/§39/§41: Lab-a* ROI para areolas, RTMW hombros locales, run central torso, cleft_depth_ratio gris8; malla guiada §30; renders front. Proxy no verdad clínica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3/pose04 target; no toca originales.
- **Integración en el generador:** registros/seed experimental; no se aplica a canónica.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90% (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONTROL_ORIGEN_V02_SIN_DOSIS_VALIDA / NO_APROBADO / 7 de 7 casos` — mejor cleft válido .3394 a dosis.5; R4 falla desde .25; .75+ colapsa; no v04.

## Pedido literal

> «continua sigueindo el protocolo y agregando los datos a los registros»

## Cambio único

- Control origen mamario v02 como nuevo intento; v01 conservado; sin tocar T3/R7.

## Resultado

## Resultado

- **C1** true: v01/T3 intactos; v02 key nueva MX.026/MY.018, gz1.075/.038, gx.085/.060, máscara igual; 1007 activos, max peso.8749, restore diff0; mezcla completa Basis.
- **C2** true: 5 dosis render front; mediciones completas en v02 JSON; hoja v02.
- **C3** false: sep/h .7819/.7816 a .25/.5 cerca target; sep/torso .6619 constante vs.637; cleft .2482/.3394 vs.7211 (mejor valid .3394 lejos); .75/1.0 colapso .4105/.351/.0081 y .4106/.351/.0083. No cambian guards.
- **C4** true: todas las dosis registradas; ninguna válida.
- **C5** true(no procede): no v04; v02 seed build no candidato; T3 intacta.
- **C6** true: R7 0/368233 sin aplicar; prereq actualizado v02; pose04/04_1 conservada.
- **C7** true: docs §42, UI/DB estado; scope PASA, pycompile/tests/selftest; gates false.
- Resultado7/7 de ejecución, C3 fallido: mejora vs v01 y menor cintura, pero sin dosis válida. Próximo v03 (z1.080/.030, más excursión) si se insiste, documentado en pasada siguiente.
