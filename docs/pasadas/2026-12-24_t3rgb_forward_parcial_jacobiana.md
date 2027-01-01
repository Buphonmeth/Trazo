# Reporte de pasada — 2026-12-24 — T3-RGB: jacobiana parcial de piernas y holdout combinado

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; construir un forward parcial con las tres secciones que pasaron la auditoría de sensibilidad y validarlo en estados combinados retenidos.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo:** «Empieza con los siguientes pasos»: jacobiana parcial + validación en estados combinados + error esperado por sección.
- **Entrega verificable:** `tools/trazo_forward_t3_parcial.py`; `forward_R1/forward_parcial_R1/J_PARCIAL.json`; estados combinados retenidos generados y medidos con BODY2; `VALIDACION_HOLDOUT_PARCIAL.json` y resumen. Se conservan todas las medidas de las 70 OFAT.
- **Prueba de aceptación (FJP-1–FJP-7):**
  - FJP-1: entrenar sólo con las 70 muestras OFAT+BASE existentes, sin usar ningún holdout combinado; salidas `upper_leg:left`, `upper_leg:right`, `lower_leg:left` (las 3/8 con señal directa verificada). No se usan las otras cinco salidas.
  - FJP-2: modelo lineal con baseline observado obligatorio, `y = y_base + Σ J_j·(dosis_j−baseline_j)`. Controles activos predeclarados: muslos ← `measure-thigh-circ-incr`, `measure-thigh-circ-decr`, `hip-scale-horiz-incr`; pierna inferior izquierda ← `measure-calf-circ-incr`, `measure-calf-circ-decr`, `hip-scale-horiz-incr`. `hip-scale-horiz-incr` entra por acoplamiento monotónico observado en los muslos; no se añaden las otras nueve claves ruidosas a este J parcial.
  - FJP-3: reportar coeficientes J, R², RMSE de ajuste, error absoluto máximo, N=70 y método OLS con baseline fijo; los coeficientes que no corresponden a la salida son cero por diseño y no se presentan como medidos.
  - FJP-4: generar **6 estados combinados retenidos** con dosis dentro de [0,1], no vistos en ajuste, variando simultáneamente controles activos; conservar 19 158 vértices, 82 claves, 163 huesos, 1 UV y sha T3. Estados: H01 thigh_incr=.65/hip=.35; H02 thigh_decr=.60/hip=.50; H03 calf_incr=.65/hip=.40; H04 calf_decr=.60/hip=.50; H05 thigh_incr=.55/calf_incr=.60/hip=.30; H06 thigh_incr=.55/thigh_decr=.45/calf_decr=.40/hip=.25. El resto de claves queda en baseline.
  - FJP-5: medir los 6 holdouts con el mismo pipeline BODY2 (Sapiens2 seg + RTMW + ancho perpendicular normalizado) y comparar con la predicción del J parcial usando la dosis real aplicada, sin reajustar con holdout. Reportar por sección RMSE/MAE/máximo y signos respecto a baseline.
  - FJP-6: criterio de cribado predeclarado por salida: RMSE holdout≤0,01, error máximo≤0,02 y signo correcto en ≥5/6 estados donde el cambio medido supere 0,005. Si pasa, `J_PARCIAL_UTIL_PRELIMINAR`; si no, reportar `J_PARCIAL_NO_SUFICIENTE` y no optimizar con ella. No es validación anatómica.
  - FJP-7: integrar el estado y primera predicción en `trazo_ui_status.py`/app como evidencia de desarrollo, con confianza graduada y sin bloquear; actualizar informe. T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
  Se exige 7/7 técnicos; el resultado científico puede ser parcial/negativo.
- **Prueba en la app nativa:** mostrar avance y error/criterio del J parcial; si se compila, selftest; clic real CUA pendiente.
- **Método de medición de precisión:** BODY2 real ya usado (Sapiens2 0.4B seg + RTMW Wholebody + ancho perpendicular al hueso con salto al núcleo, normalizado por sqrt(área torso)). Holdout sintético de los mismos controles; no verdad anatómica. Se limita a 3 secciones con sensibilidad directa auditada.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 técnicos; fallo crítico: filtrar holdout al ajustar, fabricar valores o declarar uso fuera de las tres salidas.
- **Herramientas existentes que reutilizo:** `MEDICION_BODY2_R1/measurements/*`, `COLA_MUESTREO.jsonl`, `PROTOCOLO_MUESTREO.json`, `blender_t3_editor_apply.py` (o variante), `trazo_forward_t3_equivalencia_body2.py` (funciones Sapiens2/RTMW/BODY2), `trazo_cierre` de integrity.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** el J parcial permitirá estimar sólo dosis de muslo/pierna izquierda con incertidumbre; las otras salidas quedan en confianza reducida y el optimizador sólo podrá usar estas tres.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> entonces empieza con los siguientes pasos

## Cambio

- Añadir el fitting J parcial sobre las 70 OFAT.
- Generar y medir 6 holdouts combinados; predecir y evaluar sin reajustar.
- Mostrar en la app el resultado y la confianza graduada; sin booleanos de veto.

## Verificación

- [x] FJP-1: ajuste sólo con 70 OFAT. `J_PARCIAL.json` guarda `n_muestras=70`, `n_base=1`, `n_ofat=69`, `holdout_usado_en_ajuste=false`; sólo tres salidas auditadas.
- [x] FJP-2/3: modelo con baseline fijo `y=y_base+ΣJ·Δ`; predictores activos según diseño. Coeficientes: muslo L (thigh-incr +0,081159; thigh-decr −0,063342; hip-horiz +0,038807), muslo R (+0,083801/−0,061056/+0,036131), pierna inferior L (calf-incr +0,042432; calf-decr −0,040272; hip-horiz −0,007281). Ajuste 70 OFAT: R² 0,9465/0,9557/0,9128; RMSE 0,00310/0,00278/0,00265. Baseline fijo, OLS, sin usar holdout.
- [x] FJP-4: 6 estados combinados `hold_000…hold_005` generados con `trazo_forward_t3_holdout_generar.py`, dosis del diseño predeclarado. `HOLDOUT_GENERADO_OK` 6/6; cada manifiesto comprobó T3 fuente intacto, 19 158 vértices, 82 shape keys, 163 huesos, 1 UV y dosis aplicadas. Config SHA `f5265e17…c943`.
- [x] FJP-5: los 6 holdouts se midieron con BODY2 real (Sapiens2 161,437 s, RTMW6, medición total167,353 s); `HOLDOUT_BODY2_MEDIDO`, 6/6 con las tres salidas válidas. Predicciones del J guardado sin reajustar; evaluación en `VALIDACION_HOLDOUT_PARCIAL.json`.
- [x] FJP-6: veredicto global **`J_PARCIAL_NO_SUFICIENTE`** por el criterio predeclarado, aunque **2 de 3 salidas pasan**: muslo L R² holdout0,9008, RMSE0,004059, MAE0,003161, máx0,008386, signos6/6 → pasa; muslo R R²0,9089, RMSE0,003607, MAE0,002805, máx0,007327, signos informativos5/5 (6 totales) → pasa; pierna inferior L R²0,9216, RMSE0,005309, MAE0,003579, máx0,011618, signos informativos **4/4** pero sólo4 estados superaron el umbral de cambio informativo0,005, y el criterio exigía ≥5 → no cumple por cobertura informativa, no por signo incorrecto. No se cambió el criterio tras ver el resultado.
- [x] FJP-7: UI publica 411 campos, incluidos `t3rgb_forward_parcial_status=J_PARCIAL_NO_SUFICIENTE`, `pass_n=2`, `total=3`, RMSE de las tres salidas y signos `4/4` de pierna izquierda. T3-RGB muestra la línea «J parcial piernas: 2/3 salidas aptas en criba · RMSE holdout muslos 0.0041/0.0036 · pierna izq 0.0053 (signos 4/4)». Captura `docs/media/ui/20261224_t3rgb_jparcial.png` SHA `19b94fa4…d934` revisada. App recompilada `dist/AvatarTrainingSuite.exe` SHA `7f14abb18ef82a63b5d1d144f033799b87036d09242d923ff34d649e9c776408`; backup `build/AvatarTrainingSuite_pre_jparcial_20261224.exe` SHA `8ffafdb2…61c1`; selftest54 OK; CUA real pendiente.
- [x] Informe/diagnóstico final y ESTADO_ACTUAL actualizados.

## Resultado y decisión

- **Porcentaje de éxito medido:** 7/7 técnicos =100%; criterio científico global **NO suficiente** (2/3 salidas pasan).
- **Lectura:** hay un forward lineal útil como criba para los dos muslos (RMSE≤0,0041, máximo≤0,0084, signos correctos). La pierna inferior izquierda predice con error bajo y signos correctos4/4, pero el holdout no contiene suficientes estados con cambio >0,005 para satisfacer el criterio predeclarado: no se cambia el criterio a posteriori. Las cinco salidas restantes siguen fuera por confianza insuficiente. No se declara un solver de cuerpo completo.
- **Siguiente paso:** usar sólo los muslos como submodelo preliminar (o generar un segundo holdout predeclarado con más señal de pantorrilla) y continuar el optimizador para ellos; mejorar la medición de las cinco salidas restantes. Pose07 sigue calidad BAJA y la app no la usa como verdad directa.

## Registro de alcance

- Capa `BASE_ANATOMICA`: modelo de respuesta de formas del activo T3 de desarrollo; no modifica la malla base ni valida el activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
