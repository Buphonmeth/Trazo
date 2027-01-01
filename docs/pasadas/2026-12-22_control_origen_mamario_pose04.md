# Reporte de pasada — 2026-12-22 — Control geométrico experimental de origen/pliegue mamario para objetivo pose 04

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` medición + `T2` morfos/custom control + preparación T3/T4.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «sigue con el siguiente paso usando el protocolo y sin hacer trampas». Elección registrada: pose **04_sentada_frontal_brazos_abajo**, areola **04_1**; targets sep/hombros .777, sep/torso .637, pliegue interno .7211; T3 actual .1502; falta control de origen mamario.
- **Antecedente:** T3 solo tiene4 keys mama, ninguna raíz/origen (§39); no hay vertex groups de mama. No se puede seguir moviendo areola con breast-dist-decr. Se intenta un control geométrico nuevo, explícitamente experimental y no aprobado.
- **Entrega verificable:** `tools/blender_t3_breast_origin_control.py` que define región mamaria por coordenadas de la malla (sin inventar grupos semánticos), crea una nueva shape key `breast_root_medial_incr_v01` en memoria/copia `build/t3_breast_origin_control_v01.blend` con desplazamiento medial+anterior suave de tejido mamario interno excluyendo la zona de areola, manteniendo Basis+otras keys; probará dosis .0,.25,.50,.75,1.0 con render frontal y métricas malla; `tools/trazo_breast_origin_samples.py` medirá cleft corregido, sep/h, sep/torso y R4/R5 con las guías §30/§34; registro `docs/references/breast_origin_control/*` y hoja. Si una dosis logra target y guards, se podrá construir v04; si no, se informe y no se promueve. No se toca T3 canónica.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 documentar ausencia de vertex groups mama; definir región geométrica (mama frontal: rango z/x/y + máscara de areola) y número de vértices afectados; crear shape key nueva desde Basis+desplazamiento suave, no sumar dos veces otras keys; verificar restauración.
  C2 ejecutar dosis .0,.25,.50,.75,1.0 (delta interno/medial+anterior); render front 900×1200 por dosis; medir cleft_depth_ratio y sep/h, sep/torso homogéneos §34; registrar valores.
  C3 comparar contra elección pose04: cleft objetivo .7211, sep/h .777, sep/torso .637; si el control no alcanza el pliegue o cambia ratios de forma fuera de tolerancia, registrar como resultado; no inventar aprobación.
  C4 R4/R5 y proxies R1–R3 con malla: cintura ancho/profundidad≤.1mm, cadera no debe ser el mayor crecimiento, muslo/pantorrilla/glúteo sin bajar; si falla no construir v04.
  C5 si existe dosis que cumpla C3/C4, construir `CANDIDATO_EXPERIMENTAL v04` sobre v03 piernas+control de mama (solo keys v03+custom) BLEND/GLB+renders+TrazoCompare nativo vs baseline; si no existe, no construir. No aprobado.
  C6 R7 sigue 0/368233 y bloqueado por gate; actualizar prerequisitos con goal pose04/04_1 y control experimental; no filtrar marcas.
  C7 protocolo§41/estado/cola/AGENTS/DB/UI; check_scope,py_compile,tests/selftest; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado.
  Éxito ≥90 % (7/7); los fallos de control se reportan como resultado real.
- **Método de medición de precisión:** Blender headless T3 fuente; coordenadas malla reales, máscara areola por distancia al centro aproximado (x±.1325,z1.065) radio~.05; campo suave gaussianas z/x/y, desplazamiento dx hacia midline y dy anterior; render front900×1200; cleft_depth_ratio de `trazo_r6_cleft.py`; RTMW hombros/ torsión por `trazo_r6_samples.py`; cotas malla guiada §30. Es proxy experimental, no anatomía clínica ni validación.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3 y referencias para targets; no toca originales.
- **Integración en el generador:** control/seed de prueba y registros en DB/UI/estado; no se aplica canónica.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sigue pendiente de gate, no se aplica ni filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONTROL_ORIGEN_EXPERIMENTAL_SIN_DOSIS_VALIDA / NO_APROBADO / 7 de 7 casos` — pliegue máximo .3060 vs objetivo .7211; R4 falla desde dosis .25; no v04; R7 sigue 0.

## Pedido literal

> «sigue con el siguiente paso usando el protocolo y sin hacer trampas»

## Cambio único

- Control geométrico custom de plenitud/origen mamario, dose ladder y medición; sin aplicar a canónica ni R7.

## Resultado

## Resultado

- **C1** true: sin vertex groups mama; campo definido por coordenadas; corregida correspondencia Basis19.158 vs evaluada13.380 (Hide helpers); nueva key `breast_root_medial_incr_v01`=Basis+disp; 1401 activos, max peso.8807, restauración diff0; seed build.
- **C2** true: dosis0/.25/.50/.75/1 render front900×1200 + mediciones homogéneas; valores por dosis en BREAST_ORIGIN_SAMPLES.json y hoja origin_samples_sheet.png.
- **C3** false (resultado real): pliegue .1502,.1744,.2005,.2549,**.3060** vs target .7211 (mejora creciente pero insuficiente); sep/h .7693,.7692,.7693,.7692,.7819 (solo max cerca target .777); sep/torso .6619 constante vs .637; ninguna dosis dentro de tolerancias predefinidas; no se relaja regla.
- **C4** false: dosis.25 cintura depth+1.443/ancho−.434mm; dosis1 +5.773/−1.734; R4≤.1 falla desde la menor positiva; cadera/glúteo/muslo/pantorrilla0; R5 cadera no mayor; enough to reject promotion.
- **C5** true (no procede construir): **no v04**; seed build no es candidato; T3 canónica intacta; no se añadió key a entrega.
- **C6** true: R7 prerequisites actualizado con intento fallido; R7 **0/368233 sin aplicar**; elección pose04/04_1 sigue registrada; no se filtra.
- **C7** true: protocolo§41/AGENTS/reporte/estado/cola/DB/UI205; check_scope,py_compile,tests/selftest; `measurement_fit=false`, R1–R6 sin validar,T8 bloqueado.
- **Resultado7/7 de ejecución, C3/C4 fallidos**: el primer control geométrico mueve el pliegue de forma medible pero no alcanza el objetivo y rompe R4; no se promueve. Próximo si se insiste: v02 con más excursión y caída vertical más estrecha, medido de nuevo (no usar dist-decr como sustituto).
