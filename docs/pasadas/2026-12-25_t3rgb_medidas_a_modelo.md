# Reporte de pasada — 2026-12-25 — Traducir medidas tomadas a modificaciones del modelo

> Nota de integración posterior: `2026-12-25_t3rgb_integrar_traductor_app.md` conectó este traductor a menús, selector JSON, estado de Resultado y aplicación en background de la app nativa. El CLI y las pruebas de esta pasada siguen vigentes; donde decía «sin integrar a la app» ha quedado superado por dicha pasada.


## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — consumo de mediciones para editar el cuerpo T3 y renderizar el resultado.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «ahora necesitamos poder traducir las medidas tomadas en modificaciones al modelo». Se requiere una vía explícita medidas→dosis de sliders→estado→modelo, sin presentar como válidas medidas fuera del dominio del forward.
- **Entrega verificable:** nuevo traductor CLI `tools/trazo_medidas_a_modelo.py` que acepte un archivo de medición BODY2 tomado (u hoja JSON de anchos normalizados), valide las claves medidas, use el jacobiano J_COMPLETO y su confianza graduada, resuelva dosis acotadas de los14 controles, reporte error esperado y limitaciones, genere borrador de estado y pueda aplicar la propuesta explícitamente con respaldo y regeneración del jiggle. Prueba numérica con muestra holdout medida real del banco BODY2 y render aislado de la propuesta.
- **Prueba de aceptación (MDM-1–MDM-8):**
  - MDM-1: formato de entrada explícito y soporte directo de `widths_by_key`/`valid_by_key` BODY2; no inventar medidas ausentes/inválidas. Listar las8 salidas con etiqueta humana, unidad normalizada, confianza y valor baseline.
  - MDM-2: traducir sólo con el forward existente y sus predictores; sin tocar el modelo ni crear coeficientes nuevos. Ignorar peso cero; usar confianza como peso de evidencia y regularización declarada.
  - MDM-3: salida JSON y resumen legible con objetivo, predicción antes/después, residuo, dosis canónica/propuesta/delta, controles en límite, hashes de entrada/modelo/estado y estado explícitamente `NO_APLICADA`.
  - MDM-4: dosis siempre dentro del rango soportado [0,1]; claves nativas no controladas y claves manuales nuevas se preservan en el borrador; no se modifica el estado principal al traducir.
  - MDM-5: aplicar sólo por orden explícita, validando que el modelo y estado no hayan cambiado desde la propuesta; respaldar estado previo, escribir dosis y usar el flujo real `trazo_laboratorio_acciones.py aplicar` (incluye jiggle). Si está desactualizada, rechazar. Probar el rechazo y probar la aplicación sobre copia aislada/borrador.
  - MDM-6: validar con una medición holdout existente BODY2: comparar residual antes/después y contra dosis conocidas de la muestra sintética. Reportar que la inversión es aproximada, no exacta, y que confianza baja/cero no debe sostener cambios.
  - MDM-7: render real de la propuesta aislada u otra evidencia de que las dosis se traducen en malla; no modificar el modelo estático principal ni el estado del usuario en la prueba. Revisar que no se logre mejora falsa por copiar el estado objetivo.
  - MDM-8: documentar límites: las medidas son anchos normalizados 2D por sqrt(área torso), no perímetros3D; sólo ocho salidas y confianza desigual; nuevas escalas de busto/glúteos, formas nuevas y jiggle no tienen forward/calibración para medidas; T3 NO APROBADO, measurement_fit=false, R1–R6 no validados, R7 0/368233. Actualizar ESTADO_ACTUAL y reporte. CUA inoperativo se declara pendiente.
- **Prueba en la app nativa:** el traductor será herramienta de consumo local y dejará estado/manifiesto legibles; no se inventa formulario de ingreso de medidas ni se declara interfaz nativa completa en esta pasada. Si no se integra a la app, estado de producto `PROTOTIPO_EXTERNO_NO_INTEGRADO`.
- **Método de medición de precisión:** comparación de residuales del forward en unidades normalizadas y dosis conocidas de holdout sintético; render de inspección cualitativa. No es medida antropométrica real ni validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos sin fallo crítico: fallo si usa medidas inválidas como si existieran, dosis fuera de rango, o borra controles manuales.
- **Herramientas existentes que reutilizo:** `J_COMPLETO.json`, `trazo_optimizador_forma_completo.py` como referencia de modelo/regularización, `blender_t3_editor_apply.py`, `trazo_laboratorio_acciones.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** traductor de mediciones a dosis y borrador de estado T3; no reentrena ni cambia el forward.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PROTOTIPO_EXTERNO_MEDIDAS_A_MODELO_NO_INTEGRADO_EN_UI`

## Plan

1. Crear traductor con subcomandos `listar`, `traducir`, `aplicar`.
2. Probar estado sin medidas/medidas parciales/inválidas y rango.
3. Validar con muestra BODY2 holdout y render aislado de dosis propuestas.
4. Documentar y actualizar estado.

## Verificación

- [x] MDM-1: `tools/trazo_medidas_a_modelo.py` SHA `9f2a7316…88d3` ofrece `listar`, `traducir`, `aplicar`. `listar` exit0 muestra las8 salidas reales con etiqueta humana, baseline y confianza: muslo izquierdo/derecho y pantorrilla izquierda confianza1 (verificadas); antebrazo izquierdo0,340; antebrazo derecho0 sin señal; brazo izquierdo0,004; brazo derecho0,058; pantorrilla derecha0,049. Unidad: `ancho_medio_px/sqrt(área_torso_px)`, adimensional; no cm ni perímetro3D. Acepta BODY2 con `widths_by_key`/`valid_by_key` o JSON `{"medidas":{...}}`; ausente/null/inválido se registra y no se imputa.
- [x] MDM-2: usa J_COMPLETO existente SHA `eb418df3…6374d`, sin reentrenar ni coeficientes nuevos. Objetivo: Σ medidas válidas con confianza>0 de `confianza_modelo*(pred_forward−medida)² + λΣ(dosis−baseline_modelo)²`, dosis acotadas[0,1], optimizador `scipy.optimize.least_squares` TRF. `--ridge` configurable, por defecto0,10. Confianza cero no impulsa; resultados de baja confianza se reportan aunque no dominen. Pruebas: 1 medida válida/7 ausentes → propuesta con3 controles cambiados; sólo `lower_arm:right` con confianza0 → `SIN_SENAL_SUFICIENTE_NO_APLICADA`,0 cambios; valores negativos se marcan inválidos.
- [x] MDM-3: salida `build/prueba_medidas_a_modelo/TRADUCCION_HOLD_000.json` SHA `1ee5e011…5115` y resumen `TRADUCCION_HOLD_000.md` SHA `6621725c…e514`: medida, unidad, validez, confianza, peso, predicción antes/después, residuos, dosis canónica/actual/propuesta, deltas, límites, hashes de entrada/modelo/estado. Estado `PROPUESTA_DESDE_MEDIDAS_NO_APLICADA`, `no_aplicado=true`. No es dosis de imagen encubierta: la entrada es una medición BODY2 concreta.
- [x] MDM-4: las14 dosis propuestas son finitas y están en[0,1]. Controles con cambio menor que1e−4 vuelven al baseline canónico; no se modifican las2 claves nuevas de escala, las25 formas fuera de J ni el jiggle. Borrador `TRADUCCION_HOLD_000_estado_borrador.json` SHA `fd7bb968…fbdb`,41 claves; `mode=borrador_medidas_no_aplicado`, `applied_to_mesh=false`. Estado principal conserva SHA `851f2b58…a01`; candidato estático principal conserva `9725ecb5…f63e`.
- [x] MDM-5: subcomando explícito `aplicar --propuesta ...` valida schema/modelo/estado, respalda el estado, escribe sólo los controles con forward y ejecuta el `trazo_laboratorio_acciones.py aplicar` real. Prueba de rechazo: copia con hash de estado obsoleto → salida3 «APLICACION_RECHAZADA_ESTADO_CAMBIO», estado sin modificar y sin registro de aplicación. Aplicación positiva comprobada sobre el borrador aislado con `blender_t3_editor_apply.py`; no se ejecutó `aplicar` positivo sobre el estado principal para no sustituir los valores manuales del usuario en una prueba con holdout sintético.
- [x] MDM-6: muestra real del banco sintético BODY2 `holdout/mediciones_BODY2/measurements/hold_000.json` SHA `a52d2e2e…4189`:8 válidas,7 con peso>0,1 con peso cero. Error cuadrático ponderado por confianza **0,001838739→0,001197088 = −34,90 %**. Muslo izquierdo residual −0,030015→−0,024133; derecho −0,030403→−0,024533; pantorrilla izquierda +0,003244→+0,003013. Antebrazo derecho confianza0 queda en baseline; otras salidas de confianza baja no empeoran mucho pero pueden no mejorar. Dosis inferidas principales: thigh-incr .350→.390117, thigh-decr .133333→.103163, hip-horiz .129333→.147751; el holdout sintético se generó con thigh-incr .65 e hip-horiz .35, así que **la inversión acierta dirección pero subestima y no recupera exactamente la dosis real**: no es identificación única ni medida antropométrica validada.
- [x] MDM-7: render real aislado desde base canónica T3 + sólo dosis traducidas (holdout sintético): `MANIFIESTO_MEDIDAS_HOLD000_BASE.json` SHA `1fa883ce…8e8c`, estado de prueba coincide, `changed_count=7` claves nativas, render antes `a5e26e3c…536a` → después `9da87111…c906` (distintos),84 shape keys, GLB reimportado84 claves, `reopen_error=null`. Render revisado: cuerpo cambia sin artefactos graves aparentes; es inspección cualitativa, no validación estética. Hoja antes/después `docs/media/ui/20261225_medidas_a_modelo_holdout000.png` SHA `11c2ddb0…8206`; sólo es ejemplo sintético, no el cuerpo del usuario. No se tocó estado/modelo principal.
- [x] MDM-8: `docs/ESTADO_ACTUAL.md` actualizado. Límites: estas medidas son anchos2D normalizados, no perímetros3D ni estatura/peso/grasa; sólo14 controles nativos tienen forward, con confianza desigual; las25 formas extra, las2 escalas nuevas de busto/glúteos y el jiggle no tienen modelo de medidas; el traductor queda como herramienta CLI, sin formulario ni acciones nativas en la app → `PROTOTIPO_EXTERNO_NO_INTEGRADO`. CUA inoperativo se declara pendiente. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico verificado:**8/8 en el traductor/prueba aislada. **Producto nativo:** `PROTOTIPO_EXTERNO_MEDIDAS_A_MODELO_NO_INTEGRADO_EN_UI`.
- **Entregado:** herramienta real medidas tomadas→dosis de sliders con confianza graduada, borrador de estado y aplicación respaldada; ejemplo holdout trazable y render aislado.
- **Pendiente para uso de producto:** que existan mediciones reales del usuario en el formato soportado y, si debe operarse desde la ventana, integrar acciones/estado en la app. Para perímetros, grasa/músculo o nuevas formas del busto/glúteos hace falta calibrar nuevas salidas; no se pueden inventar desde este forward.

## Registro de alcance

- `PRODUCTO`: traductor local medidas→dosis→borrador/aplicación; experimental y no validación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
