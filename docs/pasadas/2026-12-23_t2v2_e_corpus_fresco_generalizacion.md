# Reporte de pasada — 2026-12-23 — T2 v2 E: corpus sintético fresco y generalización

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 paso activo E del [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md): confirmar el estimador C/D congelado en estados nuevos no usados en el diseño.
- **Fase del PLAN_PRODUCTO:** `0` (núcleo motor sintético; no es vídeo real T3 ni integración T4).
- **Historia de usuario / objetivo:** «Quiero saber si el estimador realmente generaliza y no solo memorizó los seis estados conocidos: crear estados nuevos, observarlos por su retícula y medir en Blender real geometría y holdout sin cambiar el estimador ni los umbrales.»
- **Entrega verificable:** nuevo corpus `docs/references/motor_proporciones/benchmark_fresco_E01/` generado con T3 real en Blender (12 estados nuevos ×12 vistas=144 pares), observaciones de retícula `observaciones_frescas_E01/internal_reticle/`, evaluador congelado del C en `estimador_v02_fresco_E01/` con estimaciones, validación Blender real, holdout, incertidumbre/abstencion D y `AUDITORIA_E.json`; reporte/estado/progreso.
- **Prueba de aceptación (E1–E7, definida ANTES de generar/ver resultados; se exige6/6? Se fijan7 checks y umbral de generalización):**
  - E1 **Corpus nuevo trazable:**12 estados `F01…F12` con overrides definidos abajo, ninguno igual a los6 antiguos; 144 renders/proyecciones/topologías/geometrías reales, resolución512×768, fuente T3 mismo SHA sin guardar; manifiesto/hashes. PASS si144/144 vistas y12 estados,0 duplicados.
  - E2 **Sensor de retícula fresco:** para las144 vistas se reconstruye retícula interna visible con el método A2 congelado (z-buffer ids×2/triángulos reales por estado) y se valida cobertura GT recall≥0,99, IoU≥0,97,0 spill, aristas internas>0. PASS si144/144.
  - E3 **Estimador C congelado sin fuga:** se ejecuta la misma arquitectura/inversión regularizada (mismos parámetros λ, tolerancias y caja) usando solo retícula+proyecciones2D fit de cada estado nuevo (6 vistas fit:0,60,…300); no lee verdad/override/holdout. PASS si12/12 estimados con solver success y residuo≤1,5e-4 px, parámetros en[0,1]; y0 overrides/verdad leídos por el solver.
  - E4 **Generalización geométrica real:** evaluar cada estimado en la malla T3 real con Blender y comparar con la verdad del estado nuevo; el error máximo por vértice≤3,0 mm. Se exige≥90 % de12→al menos11/12. Un fallo crítico (malla/validación rota, error>10 mm o estado sin resultado) invalida el éxito. PASS si≥11/12 y0 críticos.
  - E5 **Generalización holdout real:** para cada estado que pase E4, las6 vistas holdout (30,90,…330) tienen IoU≥0,995 con la malla estimada real. Éxito por estado = E4 y todas sus holdout≥0,995 y parámetros[0,1]. PASS global si≥11/12; se reportan los12. No se cambian umbrales.
  - E6 **Capa D en estados nuevos:** ejecutar la misma política de calidad/abstención D sobre los12: no debe abstenerse ni bajar de confianza alta en un estado que luego pasa E4/E5; si un estado nuevo falla E4/E5 pero D lo marca suficiente, queda **falsa confianza** y E6 falla. PASS si0 falsas confianzas (estados `ESTIMADO_CONFIANZA_ALTA` que no pasan T2) y todos los válidos quedan alta; si algún estado falla T2 por margen se reporta y se evalúa E6 con la regla de falsa confianza. LOVO≤1 mm, pred≤0,10 px se aplican a estados válidos.
  - E7 **Integridad/determinismo/originales:** hashes de T3, banco original, observaciones originales, C/D/AUDITORIA original, app y v1 intactos; C/D corridos dos veces en fresco reproducen digest/cases; E no modifica T3 ni app. PASS.
  **Denominador de generalización:**12 estados nuevos; éxito T2 requiere≥11/12=91,67 %. No se sustituyen estados fallidos ni se ajusta el estimador tras ver E. Si<11/12, E=NO SUFICIENTE y se registra la brecha sin abrir T3 real/app.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica aún: E es núcleo sintético; T4/app pendiente. No se declara capacidad nativa.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica; se usa geometría real Blender mm, IoU×8 holdout y cobertura/residuo de retícula sintética; no R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**12 estados nuevos; ≥11/12 (91,67 %) para generalización T2; E1–E7 checks documentales se exigen7/7.0 critical failures.
- **Herramientas existentes que reutilizo:** `blender_proportion_benchmark.py` (mismo render/motor/proyección, con wrapper de estados nuevos), `trazo_build_visible_reticle_v2.py` (método A2, adaptado a corpus fresco), `trazo_reticle_inverse_estimator.py` (C congelado, ejecutado con rutas frescas), `blender_proportion_validate_estimate.py`/`trazo_proportion_grade_estimate.py` (mismo criterio real/holdout adaptado a estados frescos), `trazo_uncertainty_d.py` (política D congelada), base de morphs v1.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; T3 desarrollo + estados sintéticos nuevos; línea congelada intacta.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; prototipo del núcleo, sin app.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estados frescos F01–F12 (fijados antes de renderizar)

Valores absolutos solo para las claves listadas; el resto conserva la base original. Todos∈[0,1].

| ID | Etiqueta | Overrides |
|---|---|---|
| F01 | Cintura estrecha | waist-incr .20; waist-decr .85 |
| F02 | Cadera intermedia | hips-circ-incr .40; hip-scale-horiz-incr .70; hip-scale-depth-incr .15; buttocks-volume-incr .30 |
| F03 | Piernas esbeltas | thigh-incr .15; thigh-decr .85; calf-incr .10; calf-decr .80 |
| F04 | Torso superior medio | bust-circ-incr .65; shoulder-dist-decr .20 |
| F05 | Global ancho | waist-incr .45; waist-decr 0; hips-circ-incr .55; hip-horiz .35; hip-depth .65; buttocks .55; thigh-incr .60; calf-incr .40; bust-incr .85; shoulder-decr .10 |
| F06 | Global estrecho | waist-incr .05; waist-decr .55; hips-circ-incr .15; hip-horiz .05; hip-depth .05; buttocks .15; thigh-incr .05; thigh-decr .45; calf-incr .05; calf-decr .40; bust-incr .55; shoulder-decr .65 |
| F07 | Cadera ancha, cintura media | waist-incr .35; waist-decr 0; hips-circ-incr .60; hip-horiz .80; hip-depth .25; buttocks .40; thigh-incr .25; calf-incr .20; bust-incr .90; shoulder-decr .30 |
| F08 | Hombros anchos, busto medio | bust-incr .82; shoulder-dist-decr .05 |
| F09 | Piernas mixtas | thigh-incr .88; thigh-decr 0; calf-incr .15; calf-decr .55 |
| F10 | Cadera redonda/glúteos | hips-circ-incr .68; hip-horiz .20; hip-depth .82; buttocks .90; thigh-incr .45 |
| F11 | Combinado alternativo | waist-incr 0; waist-decr .35; hips-circ-incr .85; hip-horiz .12; hip-depth .55; buttocks .35; thigh-incr .80; thigh-decr .05; calf-incr .65; calf-decr .05; bust-incr .60; shoulder-decr .30 |
| F12 | Desafío controlado de extremos | waist-incr 1; waist-decr 0; hips-circ-incr 1; hip-horiz 1; hip-depth 1; buttocks .25; thigh-incr 1; thigh-decr 0; calf-incr .95; calf-decr 0; bust-incr .90; shoulder-decr .15 |

Los nombres abreviados del cuadro corresponden a las claves exactas del manifiesto de la base. **Ningún estado repite uno de los6 de diseño**; el estimador no recibe estos overrides.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 E: generación de corpus fresco de12 estados y confirmación congelada C/D.

## Pedido literal del usuario

> continua con el siguente paso

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** demostrar (o refutar honestamente) que el estimador inverso y su abstención generalizan a combinaciones nuevas de proporciones, no solo a los6 estados de diseño.
- **Opciones presentadas:** una sola confirmación preregistrada de12 estados; no se reentrena ni se retocan λ/tolerancias tras ver resultados. Si falla, se reporta NO SUFICIENTE.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevas carpetas frescas E01 y scripts de generación/evaluación fresca; no se modifica bench_v01, observaciones_v2, estimador_v02, app ni T3.
- **Estado en `docs/ESTADO_ACTUAL.md`:** A1–D cerrados; C6/6 originales; D6/6 estrés7/7; E pendiente; T3 NO APROBADO.
- **Bloqueo que se evita:** no reutilizar los mismos datos de diseño como si fueran confirmación; no dar al estimador overrides/verdad; no bajar umbrales ni eliminar estados que fallan.

## Cambio único

- **Qué se cambia:** se añade un corpus sintético nuevo de12 estados y su confirmación congelada C/D con evaluación real en Blender. No se cambia el estimador ni su objetivo/política.
- **Qué no se toca:** T3, banco original, observaciones originales, v1, C/D validados, app. Los estados frescos son datos nuevos en carpetas nuevas.
- **Parámetros/valores concretos:** mismos ajustes de render que banco v01 (512×768,CYCLES12samples,arcilla,alfa,órbita ortográfica);12 azimuts30°;6 fit/6 holdout por estado; retícula A2 con K=2, muestras7, fracción visibilidad≥.5, distancia interna≥3px; C con base/efectos originales, caja[0,1], rejillaλ/tol resid1.5e-4, sólo fit; D con mismos umbrales cobertura/LOVO; éxito T2 por estado holdout min≥.995 y geom max≤3mm.
- **Copia de seguridad/rollback:** carpetas E01 nuevas; si menos de11/12 pasan se registra NO SUFICIENTE y no se promociona ni se toca T3/app.

## Verificación

- [x] **E1 — corpus nuevo trazable:**12 estados F01–F12 nuevos,144 vistas únicas;144/144 hashes de render/proyección/máscara verificados; T3 SHA sin cambios; ninguno de los12 es geométricamente idéntico a los6 estados de diseño. Diferencia geométrica máxima frente a la base original: mínima7,9284 mm, máxima58,5831 mm. PASS.
- [x] **E2 — retícula fresca:**144/144 vistas PASS. Recall GT mínimo **0,99824615**≥0,99; IoU mínimo **0,98236422**≥0,97; spill0; fracción interna dentro de GT mínimo **0,99932356**≥0,99;0 píxeles internos fuera de GT+1; aristas internas visibles entre **3624 y6883** por vista. PASS.
- [x] **E3 — estimador C congelado sin fuga:** **12/12 estados estimados**, solver success; residuo de entrenamiento máximo **1,11632e-4 px**≤1,5e-4; parámetros[0,1]; rango numérico12; condición≈1,27–1,31 millones. El runner fresco no carga RAW_INDEX/manifiesto de overrides/truth_geometry/holdout: sólo retícula fresca+proyecciones2D fit; conserva el build_state_data y λ/caja/tolerancias de C. PASS.
- [x] **E4 — generalización geométrica real (Blender):** **12/12 estados≤3 mm**, 0 fallos críticos. Error máximo por vértice global **0,00438687 mm**. PASS (se pedía≥11/12).
- [x] **E5 — generalización holdout real:** **12/12 estados PASA; 72/72 vistas holdout≥0,995.** Mínimo global **0,99593377** (F06); todos los demás por encima. `RESULTADO_ESTIMADOR.json` del grader fresco:12/12, `pass=true`. PASS (se pedía≥11/12).
- [x] **E6 — D en estados nuevos:** **12/12 `ESTIMADO_CONFIANZA_ALTA`, tierA**, **0 falsas confianzas**. LOVO geométrico máximo **0,00277296 mm**≤1 mm; predicción máxima en vista dejada fuera≤**0,00170649 px**≤0,10 px; cobertura mínima≥1000 aristas/vista (rango conjunto E01 3624–6883). Los seis controles emparejados waist/thigh/calf incr/decr siguen marcados no identificables; los demás estables. PASS.
- [x] **E7 — integridad/determinismo:** segunda ejecución C fresca y D fresca reproducen `cases`/digest C `012f4cf0…`; hashes de T3 `d2d1d05d…`, banco original `64eca90b…`, observaciones originales `9e074ca8…`, v1 `c273b277…`, app `48fecebb…`, auditorías originales C `33f5cb59…` y D `f169eb4c…` intactos. PASS.

**Resultados por estado fresco (Blender real):**

| Estado | Geom máx. mm | Holdout mínimo | T2 E4/E5 | D |
|---|---:|---:|---|---|
| F01_cintura_estrecha | 0,003090 | 0,996547 | PASA | alta |
| F02_cadera_intermedia | 0,000610 | 0,996577 | PASA | alta |
| F03_piernas_esbeltas | 0,001370 | 0,996689 | PASA | alta |
| F04_torso_superior_medio | 0,001000 | 0,996475 | PASA | alta |
| F05_global_ancho | 0,003060 | 0,996814 | PASA | alta |
| F06_global_estrecho | 0,002270 | 0,995934 | PASA | alta |
| F07_cadera_ancha_cintura_media | 0,004390 | 0,996644 | PASA | alta |
| F08_hombros_anchos_busto_medio | 0,000510 | 0,996600 | PASA | alta |
| F09_piernas_mixtas | 0,000860 | 0,996454 | PASA | alta |
| F10_cadera_redonda_gluteos | 0,004310 | 0,996804 | PASA | alta |
| F11_combinado_alternativo | 0,003980 | 0,996635 | PASA | alta |
| F12_desafio_controlado_extremos | 0,001750 | 0,996948 | PASA | alta |

Los valores de la tabla son los redondeos publicados por el grader real; el máximo/mínimo exacto global es **0,00438687 mm /0,99593377**.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado el corpus nuevo E01 (12 estados,144 vistas con render/proyecciones/geometría/máscaras), su retícula fresca144, estimaciones C12/12, evaluación real Blender/holdout, D12/12 y auditoría E. **Confirma generalización dentro de los12 estados nuevos del mismo T3/morphs/sensor sintético.** No es generalización a personas/vídeo real ni capacidad nativa. La extracción/asociación de retícula desde imagen real sigue pendiente (T3 real).
- **Porcentaje de éxito medido:** **12/12=100 %** de estados nuevos (umbral≥11/12=91,67 %), 72/72 holdout≥0,995, geom máx0,00438687 mm,0 fallos críticos. **E1–E7 PASA7/7.** 
- **Decisión:** **E PASA**; A1–E cerrados. T2 v2 queda confirmado como prototipo sintético en18 estados en total (6 diseño+12 nuevos). Se valora **cierre de T2/Parte3 en sintético**. No se abre automáticamente T3 vídeo real ni T4/app: requieren el siguiente acuerdo de alcance y resolver la extracción de retícula/correspondencias reales; `measurement_fit=false`, T3 NO APROBADO.
- **Siguiente paso propuesto:** registrar cierre T2/Parte3 sintético y presentar al usuario la decisión de abrir T3 real/Parte4 (pose/cámara, retícula real por fotograma, movimiento) o consolidar antes. No se toca aún la app ni se presenta como producto.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 E, Fase0: confirmación de generalización del motor sintético.
- **Activo reutilizable o capacidad de usuario que queda disponible:** corpus E01 y auditoría de generalización del prototipo T2 v2; no UI ni producto final.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se prueba en estados nuevos antes de vídeo real.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
