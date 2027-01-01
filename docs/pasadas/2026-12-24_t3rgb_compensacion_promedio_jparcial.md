# Reporte de pasada — 2026-12-24 — T3-RGB: compensación por promedio del J parcial

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; añadir compensación de discrepancias mediante el promedio de residuos por salida, sin usar el holdout para aprenderla.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «La aplicación debe poder compensar las discrepancias con un promedio».
- **Entrega verificable:** `trazo_forward_t3_parcial.py` calcula y persiste `compensacion_promedio` por salida (media de residuos OFAT), predicción cruda y compensada; `VALIDACION_HOLDOUT_PARCIAL.json` incluye error antes/después; UI/app muestra el sesgo medio y el RMSE compensado.
- **Prueba de aceptación (CPJ-1–CPJ-6):**
  - CPJ-1: calcular `sesgo_medio = mean(y_medido − y_predicho_crudo)` por salida usando sólo las 70 OFAT de ajuste; guardar n, media, desviación y error estándar/IC95 aproximado.
  - CPJ-2: mantener J crudo intacto y definición clara `pred_cal = pred_cruda + sesgo_medio`; no modificar los datos de entrenamiento ni usar holdout para estimar el promedio.
  - CPJ-3: reevaluar el holdout de seis estados sin reajustar: reportar RMSE/MAE/máximo/signos crudos y compensados por salida; si la compensación empeora una salida, decirlo y conservarla como opcional graduada.
  - CPJ-4: UI/app publica los sesgos medios y RMSE compensados; la línea de J parcial deja claro que se aplicó compensación media. No se convierte en una nueva puerta ni se borra el resultado crudo.
  - CPJ-5: ejecutar el ajuste/evaluación y comprobar hashes/integridad de T3 y de las mediciones.
  - CPJ-6: recompilar app, selftest y revisar captura; CUA real pendiente. T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
  Se exige6/6 técnicos; el resultado científico de la compensación puede ser mixto.
- **Prueba en la app nativa:** campos nuevos en T3-RGB y selftest; clic real CUA pendiente.
- **Método de medición de precisión:** promedio aritmético de residuos de las70 OFAT; posterior prueba ciega sobre6 estados combinados ya generados. Es calibración de sesgo, no verdad anatómica y no resuelve la falta de cobertura informativa de la pierna izquierda.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 técnicos; fallo crítico: usar holdout para calcular el promedio o borrar el error crudo.
- **Herramientas existentes que reutilizo:** `tools/trazo_forward_t3_parcial.py`, `J_PARCIAL.json`, `VALIDACION_HOLDOUT_PARCIAL.json`, `trazo_ui_status.py`, `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** el solver podrá consumir la predicción compensada por sesgo medio con su incertidumbre y, si no ayuda, usar la cruda; no se fuerza una perfección.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> la aplicacion debe poder compenzar las discrepancias con un promedio

## Cambio

- Añadir `compensacion_promedio` al modelo con media de residuos OFAT, error estándar e intervalo aproximado.
- Evaluar crudo vs compensado en el mismo holdout; la métrica cruda permanece.
- Mostrar en la app el sesgo medio y RMSE compensado; actualizar prueba/build.

## Verificación

- [x] CPJ-1: `compensacion_promedio` calculada sólo con las 70 OFAT. Sesgo medio (EE de la media; IC95 aprox.): muslo izquierdo **+0,0010175** (0,000353; +0,000326…+0,001709); muslo derecho **−0,0010580** (0,000310; −0,001665…−0,000451); pierna inferior izquierda **+0,0007974** (0,000305; +0,000200…+0,001395). Ajuste OFAT RMSE crudo→compensado: 0,003103→0,002931; 0,002781→0,002572; 0,002654→0,002531.
- [x] CPJ-2: J crudo intacto (coeficientes sin cambios) y `formula_compensada = y_cruda + sesgo_medio_por_salida`; `fuente` guardada como «solo 70 OFAT de ajuste; holdout no usado».
- [x] CPJ-3: holdout de6 estados reevaluado sin reajustar. RMSE crudo→compensado: muslo izquierdo 0,004059→**0,003883** (mejora −0,000176); muslo derecho 0,003607→**0,003717** (empeora +0,000110); pierna inferior izquierda 0,005309→**0,004960** (mejora −0,000349). Signos compensados: 6/6, 5/5 informativos y 4/4 informativos respectivamente. Veredicto global crudo y compensado sigue `J_PARCIAL_NO_SUFICIENTE` por la cobertura informativa de pierna izquierda; los muslos siguen pasando. No se oculta que la compensación empeora levemente muslo derecho ni se cambia el criterio.
- [x] CPJ-4: UI publica **418 campos** con tres sesgos medios, tres RMSE compensados y bandera `t3rgb_forward_parcial_compensacion_promedio=1`. T3-RGB muestra «J parcial piernas: 2/3 salidas aptas en criba · RMSE holdout con compensación media: muslos 0.0039/0.0037 · pierna izq 0.0050 (signos 4/4)». Captura `docs/media/ui/20261224_t3rgb_compensacion.png` SHA `13459e6c…f70c`. Sin nueva puerta; la predicción cruda permanece en JSON.
- [x] CPJ-5: ajuste y evaluación ejecutados con salida 0; T3 fuente conserva SHA `d2d1d05d…f3e6`; no se usó holdout para estimar el promedio. `VALIDACION_HOLDOUT_PARCIAL.json` guarda `stats_por_salida` y `stats_por_salida_compensada`.
- [x] CPJ-6: app recompilada `dist/AvatarTrainingSuite.exe` 746 558 bytes SHA `9f074c64be13aefe95553b6bbe37b75957608d42e6fdec6fec4ca5a97fab3523`; selftest OK 54 fotogramas. CUA real pendiente. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje de éxito medido:** 6/6 técnicos =100%; compensación científica mixta y no convierte el J en suficiente.
- **Lectura:** la app ya puede compensar cada salida con el promedio de sus discrepancias OFAT. Mejora dos salidas en holdout; empeora ligeramente muslo derecho. Queda como corrección opcional calibrada, mostrada junto al error crudo; no se aplica a las cinco salidas sin modelo ni se usa el holdout para entrenar la compensación.
- **Siguiente paso:** usar la predicción compensada en el submodelo de muslos y considerar la de pierna izquierda sólo con su cobertura informativa limitada; generar más holdout de pantorrilla o mejorar medición antes de ampliar el optimizador.

## Registro de alcance

- Capa `BASE_ANATOMICA`: calibración estadística de un modelo de forma de desarrollo; no modifica la malla ni valida el activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
