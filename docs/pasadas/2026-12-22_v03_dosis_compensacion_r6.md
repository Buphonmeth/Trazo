# Reporte de pasada — 2026-12-22 — v03: escalera de dosis, compensación R4/R5 y límite R6

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1`/`T2` — medir, morphs y validación progresiva; no `T8`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «siguiendo el protocolo y sin trampas haz todo lo recomendado». La recomendación: v03 de dosis con muslo/pantorrilla (únicas palancas limpias), compensación controlada para cadera/glúteo/busto, medir R6 homogéneo y revisar R1–R3 antes de candidato; R7 después de estabilizar geometría.
- **Antecedente:** §30 cotas de malla y acoplamientos; §32 muestra global: thighs .70 (+3.50mm) y calves .35 (+1.63mm) R4/R5 limpios; hips/glutes/global fallan R4/R5; global no candidata. R6 referencia sep/shoulder .759 vs sep/torso discrepante; no validado.
- **Entrega verificable:** `tools/blender_t3_v03_experiments.py` con: (a) escalera de dosis muslo (.70,.80,.90,1.00) y pantorrilla (.35,.45,.55,.70) en malla guiada; (b) barrido de compensación `measure-waist-circ-decr` (.24→.30,.36,.44,.52,.60,.70,.80,.90,1.00) para las variantes de dosis alta hips/glutes/bust_sag; (c) selección del máximo limpio R4/R5 de piernas; (d) salida `docs/references/morph_experiments/T3_V03_DOSE_COMPENSATION.json` + CSV. Si hay candidato de piernas limpio: BLEND/GLB experimental + renders + TrazoCompare nativo en `assets/models/candidates/t3_morph_v03_legs/` y `docs/references/app_candidate_metrics/t3_morph_v03_legs/`. Registro R6 de homogeneidad y límites sin inventar. DB/UI/estado.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 escalera de muslo y pantorrilla evaluada en la malla T3 con cotas §30, cada dosis aislada; registrar deltas mm y R4 (cintura≤0.1mm)/R5 (cadera no es el mayor crecimiento); no NaN/clamp.
  C2 elegir el máximo de muslo y máximo de pantorrilla que sigan R4/R5 limpios; si no hay ninguno, no candidato; si existe, dosis elegida con datos.
  C3 candidato v03 de piernas: BLEND+GLB experimental (T3 + dosis elegidas de muslo y pantorrilla; ninguna otra key), renders frente/perfil/espalda, TrazoCompare nativo vs baseline v01; GLB reimport verificado; no aprobado.
  C4 compensación R4: para high-dose hips/glutes/bust_sag, barrer `measure-waist-circ-decr`; buscar una dosis de compensación que deje cintura ancho/profundo ≤0.1mm y preserve los proxies de destino (crecimiento cadera/glúteo/busto). Si no existe, registrar compensación FALLIDA y no promover esos morphs.
  C5 R6 homogéneo: documentar las dos normalizaciones existentes y que la medición de areola del candidato T3 actual no está homogéneamente disponible; no validar R6 con datos no equivalentes; marcar pendiente para cualquier candidato que cambie busto. No usar breast-dist-incr positivo.
  C6 R1–R3: para el candidato v03 piernas, reportar proxies antes/después (busto/glúteo/muslo/pantorrilla) y hoja visual; no declarar R1–R3 validado sin revisión del usuario. R7 no se aplica en esta pasada: 0/368233 px, pendiente hasta geometría aprobada.
  C7 protocolo §33 y estado/cola/AGENTS/DB/UI; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado.
  C8 `check_scope`, compilación, tests/selftest; originales intactos; hashes.
  Éxito ≥90 % (8/8). Resultados fallidos se reportan; no se cambian umbrales tras ver cifras.
- **Método de medición de precisión:** Blender headless, malla T3 evaluada, cotas z §30 congeladas, cluster central/gap .015 (cadera .030), pierna unilateral derecha, mm en mundo; repetibilidad 0 de §30. R6: dos referencias existentes .759/.707–.843 sep/shoulder y .560/.394–.637 sep/torso; discrepancia no resuelta; no validar. App: TrazoCompare.exe nativo baseline-v01 vs render candidato. Dosis/valores en CSV/JSON; sin Internet.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233 px; T8 bloqueado. Candidato v03 será experimental/no base aprobada.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3 y su malla como guía espacial; no modifica originales ni marcas.
- **Integración en el generador:** resultados/candidato experimental en DB/UI/estado; no se expone como producto aprobado.
- **Marcas 2D — prioridad y estado:** R7 0 aplicadas de 368 233 px inventariados; se aplicará cuando geometría esté aprobada; se registra el motivo.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CANDIDATO_EXPERIMENTAL_V03_PIERNAS_NO_APROBADO / 8 de 8 casos` — escalera de piernas hasta muslo1.0/pantorrilla.7; compensación R4 falló para hips/glutes/bust; R6 pendiente; R7 no aplicada.

## Pedido literal

> «siguiendo el protocolo y sin trampas has todo lo recomendado»

## Cambio único

- Pasar de una muestra visual a una pasada de decisión: dosis limpias de piernas, compensación de cintura y registro explícito de R6 pendiente.

## Resultado

## Resultado

- **C1** true: escalera muslo .70/.80/.90/1.00 → anchos +3.50/+4.50/+5.50/+6.50 mm, cintura/cadera 0, todos R4/R5 limpios; pantorrilla .35/.45/.55/.70 → +1.633/+2.423/+3.213/+4.398 mm, cintura/cadera0, R4/R5 limpios; sin NaN/clamp. Restauración diff0.
- **C2** true: máximos limpios muslo **1.00**, pantorrilla **.70**. Cualquier dosis superior no se probó dentro de la malla por límite de slider1.0; no se inventó.
- **C3** true: candidato v03 de piernas BLEND/GLB `assets/models/candidates/t3_morph_v03_legs/`; solo dos keys (.muslo1.0,pantorrilla.7); guards combinados: cintura0/0, cadera0, muslo+6.50, pantorrilla+4.398, busto/glúteo0; todos OK. GLB reimport FINISHED,82 keys. Renders3 y TrazoCompare nativo vs baseline: IoU front .9701/side .9735/back .9702, borde mediano0,p953, bandas max .0176px.
- **C4** true: compensación R4 con waist-decr .24–1.0 **falló** para hips high, glutes_depth, glutes_combo y bust_sag (ningún valor con cintura≤.1mm y target preservado; valid_values[]); no se promueven. Se registran rows y mejor candidato de cada barrido.
- **C5** true (límite): R6 no validado; v03 no cambia busto (deltas0). No hay nueva medición homogénea de areola; no se usa para aprobar. Pending para cualquier cambio de busto.
- **C6** true: proxies R1–R3 medidos en v03 y hoja visual; no se declara R1–R3 validado. R7 **no aplicada**: 0/368233 px; motivo registrado: geometría aún no aprobada. `measurement_fit=false`, T8 bloqueado.
- **C7** true: protocolo §33, AGENTS, reporte, estado/cola, DB/UI145 campos enlazan registros y candidato.
- **C8** true: check_scope PASA; py_compile; tests65/selftest54; originales intactos.
- **Resultado 8/8** de ejecución: piernas logran dosis visible limpia R4/R5 y candidato experimental; cadera/glúteo/busto no son compensables con este barrido; R6/R1–R7 siguen pendientes. Próximo: revisar hoja v03 y decidir si se aprueba como referencia de piernas; antes de T7 medir R6 y aprobar forma.
