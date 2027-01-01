# Reporte de pasada — 2026-12-22 — Opción A: control de volumen mamario editable (plenitud medial + proyección interna) guiado por referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` morfos/control geométrico guiado por medidas; preparación T3/T4.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** usuario elige **opción A**: nuevo control de volumen mamario con raíz/asiento real, que pueda ser **modificable por el usuario y las referencias**. Elección conservada pose04/areola04_1 (targets .777/.637/.7211). Serie v01–v03 sin candidato; v03 dosis .25 es la única positiva que pasa R4 (cleft .3110, lejos de .7211).
- **Hipótesis nueva:** separar dos parámetros: `medial_dose` (base v03 .25, ya R4-pass) y una nueva key `breast_inner_projection_v1` que solo desplaza hacia delante el cuadrante interno, con caída z centrada en busto (1.070 σ.030) y máscara de areola; no mueve x ni la areola. Puede profundizar el pliegue sin empeorar sep/h ni R4 como v03 a dosis altas.
- **Entrega verificable:** `tools/blender_t3_breast_volume_control.py` sobre seed v03 (T3 canónica intacta): fija `breast_root_medial_incr_v03=.25`, crea `breast_inner_projection_v1` (MY .024m a key1) sobre Basis+mezcla; grid anterior 0,.25,.50,.75,1.0 con renders y métricas malla; `tools/trazo_breast_volume_samples.py` mide R6 y targets; registros nuevos `docs/references/breast_volume_control/v1/*`; `tools/trazo_breast_volume_control.py` interfaz usuario `<list/show/set>` con referencias de las7 formas y config local `refs_privadas/r6_breast_volume_config.json` (default `medial_dose=.25`, `anterior_dose=0`, sin aplicar); si una dosis cumple, candidato v04 experimental; si no, no se promueve.
- **Prueba de aceptación (definida antes de probar):** **8 casos**:
  C1 conservar T3/v01–v03; crear nueva key en seed build, documentar 2 parámetros, activos/pesos/restauración/Basis completa; no canónica.
  C2 grid anterior 0,.25,.50,.75,1.0 con medial .25 fijo; render front y mediciones homogéneas R6/RTMW/torso/pliegue.
  C3 misma regla sin cambiar denominadores: targets pose04 .777/.637/.7211, tolerancias |sep/h-.777|≤.03, |sep/torso-.637|≤.03, |cleft-.7211|≤.05; R4 cintura ancho/prof≤.1mm; R5 cadera no mayor; glúteo/muslo/pantorrilla no bajar>.1mm. Si hay dosis válida elegir la menor; si no, sin candidato.
  C4 interfaz de usuario `trazo_breast_volume_control.py list|show|set --medial <0..1> --anterior <0..1> [--pose ... --areola ...]` escribe config local validada y cita referencias; por defecto medial.25/anterior.0 (sin elección automática de forma); no toca malla al escribir config.
  C5 si hay dosis válida, construir v04 experimental = v03 piernas + parámetros elegidos (medial/anterior) y verificarlo con render/TrazoCompare si time; si no, no v04.
  C6 R7 sigue0/368233 sin aplicar; actualizar prereq con nuevo control; no filtrar.
  C7 protocolo§45/estado/cola/AGENTS/DB/UI + overlay; auditar.
  C8 check_scope,py_compile,tests/selftest; gates false; sin tocar malla canónica.
  Éxito≥90%(8/8), fallos reales reportados.
- **Método de medición de precisión:** Blender headless; mismo pipeline §34/§39/§41 (Lab-a* areolas, RTMW hombros, run central torso, cleft gris8); máscara areola radial .045-.075; campo anterior gaussiano gx centro.080 σ.035, gz centro1.070 σ.030, fy .035-.09; MY .024m; render front900x1200; mallas guiadas §30. Proxy no verdad clínica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3, seed v03 y referencias de la app; no originales.
- **Integración en el generador:** control configurable + registros DB/UI/overlay; no se aplica a canónica.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90%(8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONTROL_VOLUMEN_V1_CONFIGURABLE / SIN_DOSIS_VALIDA / 8 de 8 casos` — mejor cleft .3449 (R4 fail); mejor R4-pass .3110; usuario puede configurar/renderizar, no validado; sin v04.

## Pedido literal

> «entonces opcion A que pueda ser modificable por el usuario y las referencias»

## Cambio único

- Nueva key de proyección interna y parámetros de usuario sobre seed v03; registro y medición; no canónica.

## Resultado

## Resultado

- **C1** true: T3/v01–v03 conservados; seed v03 orig T3 hash match; nueva key `breast_inner_projection_v1` (MY .024, solo Y anterior,553 activos,max peso.7814,restore diff0); medial fijo .25 key v03; no canónica.
- **C2** true: grid anterior 0/.25/.5/.75/1 con medial .25; 5 renders/mediciones completas en registros v1.
- **C3** false: targets .777/.637/.7211; row sep/h .7819,.7819,.7875,.7875,.7875; sep/torso .6619,.6619,.6667,.6667,.6667; cleft .3110,.3182,.3327,.3375,.3449 (lejos .7211); R4 .25 anterior depth+.216mm> .1 fail; ninguna válida; no se relaja.
- **C4** true: CLI `trazo_breast_volume_control.py list/show/set/preview` valida pose/areola/rangos; set de prueba en build/test_breast_volume_config.json pose04/04_1 medial.25/anterior.25; default real sin config; preview real render build/test_breast_volume_preview.png .25/.25 OK. No autoasignación.
- **C5** true(no procede): sin dosis válida, **no v04**; seed build no candidato; T3 intacta.
- **C6** true: R7 0/368233 sin aplicar; nada filtrado; prereqs sin desbloquear.
- **C7** true: protocolo§45, AGENTS, reporte, estado/cola, DB/UI248 campos, overlay17/DB44/SQLite sync, LOCAL audit; gates false.
- **C8** true: check_scope PASA,py_compile, tests/selftest/evaluate verificados al cierre.
- **Resultado 8/8 de ejecución, C3 fallido**: el control A es configurable por usuario y referencias, pero ninguna dosis cumple R6/R4; no candidato. La mejora .311→.3449 es insuficiente y acopla cintura; se requiere otro método de volumen/raíz, no escalar éste a ciegas.
