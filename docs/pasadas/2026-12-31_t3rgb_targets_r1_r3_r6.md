# Reporte de pasada — 2026-12-31 — Targets métricos R1–R3 y medición R6 del candidato actual

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — instrumento de medición/cotejo 3D↔2D: fijar el contrato numérico de R1–R3 y medir R6 sobre la geometría y el render del candidato actual. No se construye ni ejecuta T2 (no se estiman ni aplican morphs).
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (perfil de medidas R1–R6 de la base; puerta de medidas).
- **Historia de usuario / objetivo anatómico:** «Definir los targets métricos de R1–R3 y cerrar R6»: pasar R1–R3 de cualitativos sin target a un contrato numérico con instrumento, fuente, normalización, rango de referencia y límites, y medir R6 en el candidato actual para decidir si se puede cerrar.
- **Entrega verificable:** `tools/trazo_r123_r6_anatomia.py` + `docs/references/anatomy_targets/R1_R3_TARGETS_PROPUESTA.json` (targets propuestos, pendientes de aprobación del usuario) + `docs/references/anatomy_targets/R1_R3_R6_MEDICION_ACTUAL.json` (medición real del candidato actual) + overlays en `docs/references/anatomy_targets/evidencia_R1/`.
- **Prueba de aceptación:** 7 casos definidos antes de medir:
  - C1: R1–R3 definidos con métrica, instrumento, fuente/SHA, normalización, n, mediana y rango de referencia, y límites; lo que no tiene referencia desnuda se declara pendiente y no se inventa.
  - C2: R1 medido en el candidato actual con el mismo instrumento 2D que las referencias (caída del pezón respecto al eje hombro–cadera) y comparado con el rango de referencia.
  - C3: R2 medido en el candidato actual (proxy frontal cadera/hombro) y comparado; la proyección sagital se declara pendiente por no haber perfil desnudo de referencia.
  - C4: R3 representado por el espesor 2D calibrado de muslo (BODY2); pantorrilla declarada insuficiente si la cobertura/valores no sirven; baseline 3D del candidato medido con cotas fijas, sin inventar target de perfil.
  - C5: R6 medido en el render del candidato actual: centros de areola (Lab a*, DoG), hombros RTMW, ancho de torso, sep/hombro, sep/torso y `cleft_depth_ratio`; comparado con los tres rangos de referencia y overlay revisado visualmente.
  - C6: integridad: T3 canónica, base v03, candidato BLEND/GLB, estado, `.bin` y manifiesto sin cambios; ningún morph aplicado; `measurement_fit=false`; R7 0/368233; T3 NO APROBADO; R1–R6 no validados; solo el usuario aprueba.
  - C7: reporte, propuesta, medición y evidencia escritos; `ESTADO_ACTUAL.md` actualizado; `check_scope.py` PASA y sellado; hashes registrados.
  - **Resultado esperado: 7/7 (≥90 %).** Las limitaciones de referencia no cuentan como logro: se registran como pendientes explícitos.
- **Prueba en la app nativa:** no aplica (pasada de medición BASE_ANATOMICA; no se modifica la app).
- **Método de medición de precisión:** R1–R3 desde las 7 poses adultas sin ropa válidas (01–06 y 08; 07 excluida por `POSE_IMPLAUSIBLE_HIP_SHOULDER`) y desde el registro BODY2 de espesores 2D calibrados (máscaras Sapiens2, semilla y SHA registrados en su JSON); R1/R6 usan RTMW local (hombros 5/6, caderas 11/12, con score) y centros de areola Lab a* (DoG σ=2/8, pico máximo, separación mínima 40 px) verificados en overlay; R2 usa distancia entre articulaciones de cadera/hombro RTMW; R3 usa ancho perpendicular al hueso normalizado por `sqrt(área torso)` de BODY2; baseline 3D del candidato con bandas z fijas de `T3_MORPH_TESTS.json` (Blender, malla evaluada). Todo es 2D o 3D declarado; no se mezclan como verdad 3D. R7 por componente/banda/UV: sin cambios, 0/368233.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7). El éxito mide ejecución y rigor del contrato/medición, no que el candidato cumpla las reglas.
- **Herramientas existentes que reutilizo:** `trazo_r6_cleft.py` (fórmula del pliegue), `trazo_r6_homogeneous.py` (ROI, Lab a*, RTMW, run central), `breast_separation_reference_metrics.json`, `elfa_poses_auto.json`, `espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json`, `T3_MORPH_TESTS.json` (cotas y baseline 3D); RTMW local con modelos ONNX en caché (sin Internet en inferencia); `tools/check_scope.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí: medición sobre las 8 poses sin ropa (7 válidas) y sus landmarks; no se modifican referencias ni mallas.
- **Integración en el generador:** la propuesta de targets es la base del `measurement_profile` de la base y de la puerta `measurement_fit`; hasta aprobación del usuario, todo target queda con estado `PROPUESTO_PENDIENTE_APROBACION` y no autoriza calibrar morphs ni desbloquear R7. R6 conserva la definición corregida (plenitud interna/pliegue) y su resultado se reporta para decisión.
- **Marcas 2D — prioridad y estado:** inventario 368.233 px; aplicadas en esta pasada 0; pendientes 368.233 (R7 sigue bloqueado por la puerta de medidas). La pasada no toca marcas ni UV.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`TARGETS_R1_R3_PROPUESTOS / R6_MEDIDO_NO_VALIDADO / 7 de 7 casos`

## Pedido literal del usuario

> creo que ya toca Definir los targets métricos de R1–R3 y cerrar R6

## Punto de partida

- R1–R3 figuran en `R1_R6_TARGETS.json` como `CUALITATIVO_SIN_TARGET_NUMERICO` (`numeric_target:null`).
- R6 tiene dos definiciones: la de separación por hombros (T3 antiguo dentro de rango, torso fuera) y la corregida por pliegue interno (`cleft_depth_ratio`; referencias 7 válidas mediana 0,7211 rango 0,5922–0,7801; T3 antiguo 0,1502 → `T3_POCO_PLIEGUE_INTERNO`).
- Candidato actual: `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend` SHA `e3b4cf6a…`, render frontal `…/after_custom_front.png`; estado `234fa280…`; T3 canónica `d2d1d05d…`.
- El render actual tiene areolas pequeñas y poco saturadas; el ROI antiguo (areolas en y=400, x=381/520) no sirve. Se midió con ROI de busto y DoG de a* verificado en overlay.

## Cambio único

- Se añade una pasada de medición/contrato: dos scripts (medición R1–R3/R6 y baseline 3D en Blender), propuesta, medición, baseline 3D, overlays y fila de estado. No se modifica ninguna malla, estado T3, candidato, `.bin`, manifiesto, app ni T3 canónica. No se aplican morphs.

## Verificación

- **C1 true.** `docs/references/anatomy_targets/R1_R3_TARGETS_PROPUESTA.json` define R1–R3 con métrica, fórmula, instrumento, espacio de coordenadas, normalización, fuente/SHA, n, mediana y rango de referencia, y límites. R1/R2/R3 quedan marcados `PROPUESTO… PENDIENTE_APROBACION`; el contrato vigente `R1_R6_TARGETS.json` no se sobrescribe hasta que el usuario apruebe. Lo que no tiene perfil desnudo de referencia (proyección sagital de busto/glúteo, pantorrilla) queda declarado pendiente, sin target inventado.
- **C2 true.** R1 en el candidato actual (`after_custom_front.png`): centros de areola (419, 419) y (483, 418), y de areola 418,5; hombros RTMW y=279,24 y caderas y=550,15; `areola_drop_over_torso` = **0,5140** frente a referencias n=7 mediana **0,3257** rango **[0,2261, 0,4528]** → `POR_ENCIMA_DEL_MAXIMO`. El pezón del candidato queda más bajo respecto al eje hombro–cadera que cualquiera de las 7 referencias.
- **C3 true.** R2 en el candidato: hombros 167,8468 px, caderas 117,7872 px → `hip_over_shoulder_rtmw` = **0,7018** frente al proxy archivado n=7 mediana **0,687** rango **[0,588, 0,745]** → `DENTRO_DE_RANGO`. Es solo proxy frontal de pelvis/cadera; la proyección sagital del glúteo sigue pendiente por falta de perfil desnudo de referencia (el perfil vestido 322 no se usa).
- **C4 true con límites.** R3 desde BODY2 (espesor 2D calibrado): muslo izquierdo n=8 mediana **0,5325** rango **[0,3927, 0,6227]**; muslo derecho n=8 mediana **0,4589** rango **[0,2809, 0,5933]**; combinado n=16. Pantorrilla: izquierda n=3 rango **[0,3171, 0,4235]**; derecha n=6 con valores 0,0019–0,3694 y anchos de 1,0–57 px → **no usable**; no se define target de pantorrilla. El candidato no tiene medición 2D con el instrumento Sapiens2/BODY2 en esta pasada (las dependencias Sapiens2 no están en disco; no se imita con otra máscara). Baseline 3D del candidato en `T3_CANDIDATO_3D_BASELINE.json`: altura **1,694744 m**; busto ancho **0,3911 m**, proyección frontal **0,1706 m**, cintura ancho **0,2414 m**, cintura profundidad **0,2195 m**, pantorrilla ancho **0,0828 m** (bandas auditables: busto, cintura, pantorrilla). Bandas **no auditables**: cadera (cluster central n=20, x ±0,018 m: cae en entrepierna) y muslo (cluster x −0,068…+0,068 m: ambos muslos fusionados, no ancho unilateral). Por tanto R3 candidato queda **pendiente de medición 2D** y su baseline 3D es solo diagnóstico.
- **C5 true (R6 no cerrable en verde).** R6 en el candidato actual: areolas (419, 419) y (483, 418), separación **64 px**; hombros RTMW **167,8468 px** (scores 0,900/0,899); run central del torso a la fila de areolas **136 px** (limpio, brazos separados); `sep_over_shoulder` = **0,3813**; `sep_over_torso` = **0,4706**; `cleft_depth_ratio` = **0,0467**. Referencias: sep/hombro **[0,707, 0,843]** mediana 0,759 → **por debajo del mínimo**; sep/torso **[0,394, 0,637]** mediana 0,560 → **dentro**; pliegue **[0,5922, 0,7801]** mediana 0,7211 → **por debajo del mínimo**. Estado `R6_NO_VALIDADO / PLIEGUE_INTERNO_FUERA_DE_RANGO_POR_DEBAJO`; `cerrable_en_verde_con_este_candidato=false`. Overlay revisado visualmente: los círculos caen sobre ambas areolas y la recta verde marca el torso sin brazos. Diagnóstico del render previo (base calibrada antes de la medición C): pliegue 0,0444 y sep/hombro 0,4470 (también por debajo); su sep/torso 0,3227 **no es comparable** porque su run central incluye brazos (marcado `torso_run_clean=false`).
- **C6 true.** Integridad verificada tras la pasada: candidato BLEND `e3b4cf6a…` (10.951.917 B), GLB `501f025d…` (23.833.040 B), estado `234fa280…` (13.471 B), T3 canónica `d2d1d05d…`, base v03 `b10558a6…`, base v02 `d6521a10…`, `.bin` `819a98fa…`, manifiesto `fd7e8f05…`, render `after_custom_front.png` `07bdb606…`, `before_front.png` `ffcea68d…`: todos sin cambios. Ningún morph aplicado; `measurement_fit=false`; R7 **0/368233 px**; T3 **NO APROBADO**; R1–R6 **NO VALIDADOS**; sin autoaprobación.
- **C7 true.** Escritos: `tools/trazo_r123_r6_anatomia.py`, `tools/blender_t3_candidato_3d_baseline.py`, `R1_R3_TARGETS_PROPUESTA.json`, `R1_R3_R6_MEDICION_ACTUAL.json`, `T3_CANDIDATO_3D_BASELINE.json` y overlays `evidencia_R1/{after,before}_overlay.png` y `_bust_crop.png`. `ESTADO_ACTUAL.md` actualizado; `check_scope.py` PASA y reporte sellado; hashes en el JSON de medición.

**Resultado 7/7 (100 %).** El 7/7 mide ejecución y rigor del contrato/medición; no significa que el candidato cumpla R1–R6 ni que los targets estén aprobados.

## Resultado y decisión

- **Aplicado:** propuesta numérica R1–R3 y del criterio corregido de R6; medición real del candidato actual; baseline 3D diagnóstico; evidencia y overlays. **No aplicado:** ningún morph, cambio de malla, app, estado, T3 canónica o candidato.
- **R1:** candidato 0,5140 vs rango [0,2261, 0,4528] → fuera por arriba. **R2:** proxy frontal 0,7018 vs [0,588, 0,745] → dentro; sagital pendiente. **R3:** solo se propone target de muslo (BODY2); candidato sin medición 2D comparable en esta pasada; baseline 3D auditable solo en busto/cintura/pantorrilla.
- **R6:** no se puede cerrar en verde con este candidato: pliegue interno **0,0467** muy por debajo del mínimo de referencia **0,5922**; sep/hombro **0,3813** por debajo de 0,707; sep/torso **0,4706** dentro. Recomendación: fijar `cleft_depth_ratio` [0,5922, 0,7801] como criterio numérico corregido de R6 (pendiente de aprobación del usuario); mantener R6 **NO VALIDADA** mientras no cambie la geometría; no usar `breast-dist-decr` como arreglo; no abrir R7.
- **Porcentaje de éxito medido:** 7/7 = 100 % de ejecución; fallos críticos de ejecución: 0. Incumplimientos del candidato: R1 fuera por arriba; R2 proxy dentro con sagital pendiente; R3 sin medición 2D; R6 fuera por abajo en pliegue y sep/hombro.
- **Decisión de pulido o avance:** no se pule ni se aplica nada más sin decisión del usuario. Siguiente paso: que el usuario apruebe o ajuste los rangos propuestos de R1/R2/R3 y el criterio de R6; después registrar la versión aprobada del contrato en `R1_R6_TARGETS.json` y usarla como perfil de medidas. Para cerrar R2 en sagital y R3 en pantorrilla hacen falta referencias de perfil desnudo y restaurar Sapiens2, respectivamente; para R6, geometría/control de plenitud interna.
- ¿Avanza la fase? No: la fase 1 sigue abierta; solo queda definido el contrato numérico propuesto y la medición R6 del candidato. `measurement_fit=false`; R7 0/368233.
- ¿Necesita revisión/aprobación del usuario? **Sí**: targets R1–R3 y criterio numérico/cierre de R6. Solo el usuario aprueba.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa BASE_ANATOMICA: mide el perfil R1–R6 de la base; no valida producto ni desbloquea R7.
- Activo reutilizable: contrato numérico propuesto para R1–R3 y evidencia reproducible de R6 sobre el candidato actual.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
