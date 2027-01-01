# Reporte de pasada — 2026-12-24 — T3-RGB: forwards completos y uso extremo a extremo

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; generar las cinco salidas de forward que faltaban con los datos actuales y hacer que los 64 objetivos ponderados, incluidas las inferencias, alimenten el optimizador.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «Revisa que las use de extremo a extremo y arréglalo» y «genera los forwards con los datos que tienes ahora».
- **Entrega verificable:** `trazo_forward_t3_completo.py` con `forward_completo_R1/J_COMPLETO.json` (8 salidas y confianza graduada); `trazo_optimizador_forma_completo.py` con `PROPUESTA_DOSIS_COMPLETA.json`; ledger 64/64 conectados; UI/app actualizada.
- **Prueba de aceptación (EE-1–EE-7):**
  - EE-1: conservar J parcial verificado para muslos L/R y pierna inferior izquierda; generar forward para las cinco salidas restantes usando las 70 mediciones BODY2 y los 14 controles actuales, sin esperar datos nuevos.
  - EE-2: para las cinco salidas Ridge con baseline fijo; λ por CV 5-fold agrupada por morph y rango de dosis; reportar CV RMSE vs baseline, skill, λ, R²/RMSE de ajuste y confianza graduada. Si CV no supera baseline, reducir a J=0 y decirlo.
  - EE-3: normalizar `confianza_modelo` a [0,1] por skill CV (1 para las tres verificadas en criba) y usarla como peso de fiabilidad, no como probabilidad.
  - EE-4: el optimizador completo lee los 64 objetivos ponderados y las 8 salidas; agrupa por parte/lado con media ponderada y usa `peso_efectivo = (Σweights/8)*confianza_modelo`. Reportar por separado objetivos conectados, con peso efectivo positivo, con confianza cero y sin forward.
  - EE-5: optimizar los 14 controles dentro de [0,1] con ridge λ=0,10; generar propuesta y estado borrador no aplicado; reportar pérdida antes/después y residuos.
  - EE-6: UI/app muestra forwards conectados/peso efectivo/confianza cero, y el flujo `simetria→progreso_forma→forward_completo→propuesta_forma→informe→review` se ejecuta desde el despachador.
  - EE-7: recompilar app, selftest y captura; T3 sigue NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233; CUA real pendiente.
  Se exige7/7 técnicos; la calidad de las salidas nuevas es baja y se declara.
- **Prueba en la app nativa:** T3-RGB y Laboratorio actualizados; selftest/captura; clic real CUA pendiente.
- **Método de medición de precisión:** BODY2 real de las70 OFAT; las tres salidas validadas conservan su J parcial. Las cinco restantes usan Ridge regularizado escogido por CV agrupada; no hay evidencia nueva de sensibilidad de brazos. Los objetivos son promedios ponderados de8 poses heterogéneas; no equivalen a forma3D.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 técnicos; fallo crítico: ocultar baja confianza o afirmar que los brazos están validados.
- **Herramientas existentes que reutilizo:** `J_PARCIAL.json`, `MEDICION_BODY2_R1/measurements`, `OBJETIVOS_PONDERADOS.json`, `trazo_ui_status.py`, `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** cadena objetivos→forward completo→ponderación de fiabilidad→propuesta de dosis; el optimizador ya consume 64/64 (56 con peso efectivo positivo) y respeta los pesos de inferencia.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> revisa que las use de extremo a extremo y arreglalo
>
> genera los forwards con los datos que tienes ahora

## Verificación

- [x] EE-1: `forward_completo_R1/J_COMPLETO.json` contiene las **ocho salidas**. Las tres verificadas conservan J parcial; las cinco restantes son Ridge con 14 controles y baseline fijo, ajustadas con las70 mediciones BODY2 existentes. T3 no se tocó.
- [x] EE-2: confianza por salida calculada. `upper_arm:left`: skill CV0,0044, λ1,00, CV RMSE0,033011 vs baseline0,033157, R² ajuste0,165, etiqueta `MINIMA_CASI_SIN_SENAL`. `upper_arm:right`: skill0,0585, λ0,50, CV0,002383 vs0,002531, R²0,247, `MINIMA_SENAL_CV_DEBIL`. `lower_arm:left`: skill0,3405, λ0,01, CV0,011094 vs0,016821, R²0,733, `BAJA_CON_SENAL_CV_APROVECHABLE`. `lower_arm:right`: skill−0,0074, J=0 (constante de media con compensación), confianza0, etiqueta `SIN_SENAL_CV_MODELO_BASELINE`. `lower_leg:right`: skill0,0488, λ1,00, CV0,016338 vs0,017177, R²0,562, `MINIMA_SENAL_CV_DEBIL`. Las tres verificadas conservan confianza1,0; muslo L R²0,952, muslo R R²0,962, pierna izquierda R²0,921.
- [x] EE-3: la confianza graduada es el skill CV acotado[0,1] para las Ridge y1,0 para las verificadas; se usa como peso de fiabilidad relativa, no como probabilidad. El modelo completo conserva sesgos medios OFAT por salida.
- [x] EE-4: `trazo_optimizador_forma_completo.py` leyó los64 objetivos: **64/64 conectados a forward** (54 directos+10 inferidos); **56 con peso efectivo positivo** (47 directos+9 inferidos; suma de pesos49,15); **8 con confianza cero** (7 directos+1 inferido de `lower_arm:right`; suma7,15); **0 pendientes sin forward**. Las inferencias con peso positivo incluyen las del estándar y la simetría según su peso original; la única inferencia con peso cero es la de `lower_arm:right` por confianza cero del modelo.
- [x] EE-5: optimizador ejecutado con14 controles, límites[0,1], pérdida ponderada por peso efectivo y ridge λ=0,10; `exito_numerico=true`. Pérdida de datos **0,033556→0,024264 (−27,69%)**; regularización0,004158; total después0,028422. Sólo `measure-bust-circ-incr` queda en límite (1,0, partía de baseline1,0; Δ≈0). Dosis propuestas destacadas: thigh-incr0,498837 (Δ+0,148837), thigh-decr0,017143 (Δ−0,116190), hip-horiz0,195158 (Δ+0,065825), calf-incr0,159145 (Δ+0,015812), calf-decr0,007726 (Δ−0,018940), shoulder-dist-decr0,420136 (Δ+0,020136), breast-dist-decr0,250293 (Δ+0,023626); el resto de cambios ≤0,003. Propuesta y estado guardados como **borrador no aplicado**.
- [x] EE-6: `trazo_ui_status.py` publica **434 campos**; T3-RGB muestra «Forma E2E: 64/64 objetivos con forward · 56 con peso efectivo (47 directos + 9 inferidos) · 8 con confianza cero (1 inferido) · pérdida −27.7%». El despachador ejecutó `simetria` y encadenó `progreso_forma:0 → forward_completo:0 → propuesta_forma:0 → informe:0 → review:0`. Captura `docs/media/ui/20261224_t3rgb_forward_completo.png` SHA `b4a70cc3…141f` revisada.
- [x] EE-7: app recompilada `dist/AvatarTrainingSuite.exe` 748 094 bytes SHA `4e5e9316995744a0b783b0835ffbed77964a70e72aa0cfbde75cd8c76f41d246`; backup `build/AvatarTrainingSuite_pre_forward_completo_20261224.exe` SHA `6922187a…95e6`; selftest **OK, 54 fotogramas**. **Clic real CUA verificado en `2026-12-24_t3rgb_cua_click_real.md`** (4/4): botón «Propuesta forma» ejecutado con código0 y línea E2E vista en T3-RGB. T3 fuente conserva SHA `d2d1d05d…f3e6`.

## Resultado y decisión

- **Porcentaje de éxito medido:** 7/7 técnicos =100%.
- **Verdad importante:** los forwards ya existen para las8 salidas y el optimizador consume los64 objetivos; **pero sólo las tres salidas verificadas tienen confianza1,0**. Las otras cinco tienen confianza ≤0,3405 y `lower_arm:right` queda sin señal (peso0); que estén conectadas no significa que sus coeficientes sean fiables.
- Los residuos siguen grandes (por ejemplo muslo L−0,1196 frente al target promedio); el promedio de poses heterogéneas no es un objetivo de forma3D validado y esta propuesta no se aplica automáticamente. Las mejoras técnicas de esta pasada son la cobertura del flujo y la gradación de confianza, no una validación anatómica.
- **Siguiente paso:** mejorar/verificar sensibilidad de brazos y pierna derecha con nuevos datos; normalizar pose antes de invertir; validar propuesta antes de aplicarla. No usar este prototipo como personaje aprobado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
