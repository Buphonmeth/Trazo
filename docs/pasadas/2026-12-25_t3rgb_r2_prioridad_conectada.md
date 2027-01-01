# Reporte de pasada — 2026-12-25 — Prioridad 1: BODY2 calibrado R2 y forward recalibrado

> Actualización posterior: `2026-12-25_t3rgb_simetria_etiquetada_calidad.md` conectó la inferencia contralateral etiquetada (fiabilidad .35) y controles de calidad visibles; R2/forward R2 descritos aquí siguen activos.


## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — mejora de calidad de medidas consumidas por el editor T3.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «comienza por prioridad» tras revisar que faltaba conectar el BODY2 calibrado R2 y recalibrar el forward antes de usarlo.
- **Entrega verificable:** función R2 reutilizable equivalente a la aprobada; recalibración R2 de70 entrenamientos+6 holdouts; forward R2 reentrenado completo con CV; validación holdout y promoción explícita; foto y traductor usando R2 activo; R1 original conservado.
- **Prueba de aceptación (PR2-1–PR2-8):**
  - PR2-1: extraer `measure_calibrated` reutilizable y comprobar equivalencia exacta con los R2 existentes en las8 poses de referencia.
  - PR2-2: recalibrar las70 muestras T3 train y6 holdout con máscaras/landmarks existentes, sin redes nuevas ni sobrescribir R1; reportar validez directa con side_match.
  - PR2-3: reentrenar TODAS las salidas R2 con CV agrupada y baseline fijo; no heredar J R1; generar modelo/validación nuevos.
  - PR2-4: comparar R1/R2 en T3 limpios y holdout; declarar si hay mejora predictiva real o sólo cobertura. No afirmar superioridad sin evidencia.
  - PR2-5: promover R2 al traductor y al medidor de foto si es coherente; actualizar hash de modelo esperado en UI status; mantener optimizador de imagen R1 sin cambios.
  - PR2-6: prueba real del traductor R2 con holdout R2 y prueba real foto→R2→plan; archivar resultados, luego retirar plan sintético activo y dejar estado del usuario intacto.
  - PR2-7: no romper app/selftest ni estado; CUA/avisos no se fuerzan. Guardar estado limpio `SIN_TRADUCIR`.
  - PR2-8: documentar límites: R2 mejora cobertura geométrica en8 referencias reales con oclusión, no es verdad anatómica; T3 sigue NO APROBADO; R1–R6/R7 sin validar. Simetría y perspectiva quedan como prioridades posteriores no conectadas.
- **Prueba en la app nativa:** la app compilada no cambia de binario; scripts que invoca se prueban por CLI real y estado UI. CUA seguiría requiriendo confirmación del nuevo exe; no se prueba clic final aquí.
- **Método de medición de precisión:** equivalencia numérica R1/R2 en banco T3, cobertura R2 en referencias existentes, CV y RMSE holdout; no nueva verdad humana.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: usar salida R2 con forward incompatível o declarar mejora no demostrada.
- **Herramientas existentes que reutilizo:** `trazo_body_thickness_calibrated.py`, máscaras Sapiens2/RTMW de las70 y holdouts, `trazo_forward_t3_completo.py` como referencia metodológica, `trazo_medir_foto.py`, `trazo_medidas_a_modelo.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** reemplazo de la fórmula de medida activa y del forward consumido por el traductor de medidas; no se reentrena con fotos del usuario.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`R2_CALIBRADO_ACTIVO_EN_MEDIDAS_Y_FORWARD_EXPERIMENTAL`

## Verificación

- [x] PR2-1: `tools/trazo_body2_calibrado.py` SHA `ff24fe3b…3dfe` implementa `measure_calibrated` y `widths_from_body2` con la fórmula R2: verificación de lado por centroide de clase frente al punto medio RTMW, salto al núcleo `DT>=0.6 DTmax`, ancho perpendicular continuo. Contra `espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json` en8 poses:64/64 campos comparados sin discrepancias. El script original R2 no se modificó.
- [x] PR2-2: `tools/trazo_recalibrar_body2_r2.py` SHA `2344c7de…4abc` leyó las máscaras y npz ya guardados; generó70 mediciones en `forward_R2/medicion_BODY2_R2/measurements` y6 en `forward_R2/holdout_R2/measurements`. Validez R2 directa (presente, lado correcto, ancho finito>0): **560/560** en train y **48/48** en holdout. R1 original intacto. Registro `forward_R2/RECALIBRACION_BODY2_R2.json` SHA `4bfd8b25…db82`.
- [x] PR2-3: `tools/trazo_forward_t3_r2.py` SHA `a1fca712…9142` reentrenó desde cero las8 salidas con Ridge baseline fijo, lambda por CV5-fold agrupada por morph/rango de dosis. No se heredó `J_PARCIAL` R1. Modelo `forward_R2/forward_completo_R2/J_COMPLETO_R2.json` SHA `a2075c4b…ecea2`,20883 bytes; validación `VALIDACION_FORWARD_R2.json` SHA `e0e3e402…3131`.
- [x] PR2-4: en los T3 limpios R2 y R1 difieren como máximo **4.98×10⁻⁷** en train y **4.99×10⁻⁷** en holdout (redondeo a6 decimales); no hay mejora predictiva real atribuible en este banco. Holdout6: RMSE R2 muslo izq .003468, der .003659, pantorrilla izq .004897; brazos siguen con skill débil/negativa. CV confianza R2: muslo izq .847, der .823, pantorrilla izq .745 (en R1 estaban fijadas a1); resto .340/.058/.049/.004/0. R2 es más conservador y honesto, no “más preciso” por artefacto. La ganancia real documentada de R2 es de cobertura en las8 poses reales con oclusión: R1 consideró21 anchos válidos, R2 produce55 mediciones geométricas y54 con side_match (no verdad anatómica).
- [x] PR2-5: promoción registrada `forward_R2/PROMOCION_FORWARD_R2.json` SHA `bf19b26c…b0b7`: `PROMOVER_FORWARD_R2_PARA_CONSUMO_DE_MEDIDAS`. `trazo_medidas_a_modelo.py` SHA `1b44009a…2f66` ahora lee `J_COMPLETO_R2.json`; `trazo_ui_status.py` SHA `5e47984c…ec93` valida frescura contra R2. `forward_R1/J_COMPLETO.json` SHA `9ee3f52e…6078` permanece intacto y el optimizador de imagen antiguo sigue con R1. `trazo_medir_foto.py` SHA `08660f62…3262` usa `measure_calibrated` + `widths_from_body2`; la descripción de instrumento y límites indica R2/side_match.
- [x] PR2-6: traductor R2 sobre holdout R2 `hold_000`: salida0, modelo R2 SHA a207…,8 válidas,7 con peso, error ponderado .001553883→.001077074 (**30,69 %**), residuos de muslo −.030781→−.025671 y −.030038→−.024906. Evidencia `build/prueba_r2/TRADUCCION_R2_HOLD000.json` SHA `96689d05…d8b9`. Foto real T3→R2→plan: salida0,46000ms, modeloR2,`BODY2_CALIBRADO_R2` grabado,8/8 válidas con lado correcto, mismos anchos que R1 dentro del redondeo,14 controles con cambio>1e−4, mejora esperada **30,75 %**. Evidencia archivada `build/prueba_medir_foto_r2/`: medición SHA `0eb0c441…678a`, plan SHA `46644e87…049e`, progreso SHA `f865d551…017f`. Después se retiró el plan sintético activo `docs/.../medidas_R1`; UI final `plan_exists=0/SIN_TRADUCIR`. No se modificó estado/modelo principal.
- [x] PR2-7: app compilada sigue siendo `dist/AvatarTrainingSuite.exe` SHA `6bef56de43ecec41f0d041f68f0660e557f43243400e372c734837fbc796dbf2`; no fue necesario recompilar por cambios sólo Python. Selftest previo54 OK. CUA no se usó para lanzar en esta pasada; el nuevo binario sigue pendiente de confirmación de Windows y el clic del botón no se declara validado. Estado del usuario `bbd161fc…ab4fd` y candidato estático `9725ecb5…f63e` preservados.
- [x] PR2-8: documentado en `docs/ESTADO_ACTUAL.md`. R2 mejora cobertura en referencias con oclusión, no precisión anatómica ni real; holdout sólo sintético. Siguientes prioridades siguen sin conectar: simetría como inferencia etiquetada, controles de calidad visibles y perspectiva experimental. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**8/8 (100%). **Estado:** `PRIORIDAD_1_R2_CONECTADA_Y_FORWARD_PROMOVIDO / SIN_VALIDACION_HUMANA_REAL`.
- **Entregado:** R2 reutilizable, banco T3 recalibrado, forward R2 completo validado y activo en foto/traductor, evidencia y rollback lógico conservando R1.
- **Pendiente:** validación con fotos humanas reales; simetría inferida, gating de calidad y perspectiva experimental. La promoción es de coherencia/consumo conservador, no de superioridad predictiva demostrada.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
