# Reporte de pasada — 2026-12-25 — Elegir una foto y medirla con un botón

> Actualización posterior: `2026-12-25_t3rgb_r2_prioridad_conectada.md` sustituyó el medidor R1 por BODY2 calibrado R2 y activó el forward recalibrado R2. Los resultados R1 descritos aquí siguen como historia; el flujo activo ya lo describe la pasada R2.


## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — flujo simple de medición2D a modificación T3 en la app.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «ahora genera que en el ui el usuario selecione la foto que quiere medir y con un boton lo capture en lugar de muchas opciones que no sabe que significan».
- **Entrega verificable:** botón nativo visible `Elegir foto y medir` en Resultado; selector de imagen; nuevo pipeline local que normaliza la foto, ejecuta Sapiens2+RTMW/BODY2 existentes, guarda ocho anchos con validez, ejecuta automáticamente el traductor y deja plan listo; botón contextual `Aplicar propuesta al modelo`. Submenú reducido a tres acciones claras; opciones JSON técnicas salen de la UI.
- **Prueba de aceptación (MFU-1–MFU-8):**
  - MFU-1: nuevo `trazo_medir_foto.py` procesa una sola foto local sin Internet: normaliza orientación/alfa, Sapiens2, RTMW, `measure_body2`; no inventa medidas inválidas.
  - MFU-2: genera `MEDICION_FOTO_ACTUAL.json` con esquema, hashes, dimensiones, confianza/puntos, anchos, validez y motivo; progreso `ULTIMA_CAPTURA_FOTO.json` con MIDIENDO_FOTO/PROPUESTA_LISTA/SIN_SENAL/ERROR.
  - MFU-3: al terminar invoca el traductor existente para producir `TRADUCCION_MEDIDAS.json` y borrador; la UI refleja `MIDIENDO_FOTO`, `LISTA_PARA_APLICAR`, `SIN_SEÑAL` o error.
  - MFU-4: Resultado muestra botón primario claro para escoger foto y, cuando hay plan listo, botón para aplicarlo; el submenú de medidas se reduce a acciones comprensibles. Acciones usan selector de imagen y pipeline real en segundo plano; no bloquean la ventana.
  - MFU-5: se conserva el flujo de aplicación respaldada y la regeneración de render+jiggle; no se eliminan capacidades avanzadas del traductor CLI.
  - MFU-6: prueba real con una imagen PNG: medir→traducir→plan por defecto→UI lista→aplicar probado o reutilizado el contrato ya verificado; restaurar estado del usuario y retirar plan de prueba. Revisar que errores de foto sin detección no rompan la app.
  - MFU-7: compilar app final y selftest; previews de resultado vacío/listo/ocupado y menú. CUA fue reparado y verificado (captura+clic real); usarlo si es posible para probar el botón/selector, sin aceptar avisos de seguridad ni forzar. Si el diálogo nativo no puede automatizarse, declararlo y validar CLI/previews.
  - MFU-8: documentar límites: medición sobre imagen de prueba T3 es sintética, no valida cuerpo humano real ni R1–R6; una foto completa frontal con una persona y extremidades visibles es necesaria; no es circunferencia3D, no jiggle/formas nuevas. T3 NO APROBADO; measurement_fit=false; R7 0/368233. Actualizar estado/reportes.
- **Prueba en la app nativa:** compilación, selftest, previews; intentar botón/selector con CUA reparado. CLI del pipeline y estado real de UI. 
- **Método de medición de precisión:** inferencia local existente Sapiens2/RTMW+BODY2; evaluación de salida y de validez; no nueva validación antropométrica.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: botón no conectado al pipeline, no genera plan o sobrescribe estado sin confirmación.
- **Herramientas existentes que reutilizo:** `trazo_forward_t3_equivalencia_body2.py` (Sapiens2/RTMW/measure_body2), `trazo_medidas_a_modelo.py`, `plat_pick_image`, `menu_modules.c`, `screens_modules.c`, `trazo_ui_status.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** flujo local usuario→foto→medidas→dosis→modelo; no reentrena ni modifica forward.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`FOTO_MEDIDA_Y_PLAN_GENERADO_INTERACCION_FINAL_PENDIENTE_POR_AVISO`

## Plan

1. Implementar pipeline de foto con Sapiens2/RTMW/measure_body2 y estado de progreso.
2. Publicar estado en UI status y simplificar acciones/visibles del submenú.
3. Añadir botón contextual en Resultado.
4. Probar con render T3, compilar/selftest/previews; intentar interacción CUA; limpiar datos sintéticos.

## Verificación

- [x] MFU-1: nuevo `tools/trazo_medir_foto.py` SHA `4a3ab91a…41d4`, probado real con `docs/media/3d/candidates/t3_editor_state/after_custom_front.png` SHA `141aa56e…8336`: normaliza orientación/alfa a PNG RGB900×1200, ejecuta Sapiens2 0.4B seg local CPU (salida0, `_seg.npy` generado) y RTMW Wholebody ONNX local. No descarga modelos: usa los checkpoints locales existentes. 
- [x] MFU-2: genera `MEDICION_FOTO_ACTUAL.json` con BODY2 real de la foto:1 detección, score medio RTMW0,8644,23/23 landmarks con score≥0,6;8/8 anchos válidos (los geométricamente válidos: presencia, lado correcto, ancho>0 finito). Valores: brazos sup .091888/.173566; antebrazos .040839/.059557; muslos .411793/.408390; pantorrillas .204195/.205897. Documento incluye hashes de foto original/normalizada, forma del mapa, razones de validez y límites. `ULTIMA_CAPTURA_FOTO.json` registra `MIDIENDO_FOTO`→`PROPUESTA_LISTA`, fase y tiempo. Evidencia archivada `build/prueba_medir_foto/MEDICION_FOTO_ACTUAL.json` SHA `1c189cd4…434b`.
- [x] MFU-3: el pipeline llama automáticamente al traductor existente y produce plan `TRADUCCION_MEDIDAS.json` con8 medidas,7 con peso,7 controles cambiados, mejora esperada de error ponderado **35,07 %**. `ULTIMA_CAPTURA_FOTO.json` final: `PROPUESTA_LISTA`, completo, `elapsed_s=45,95` en la repetición archivada; `TRADUCCION_MEDIDAS.json` copia `build/prueba_medir_foto/` SHA `0140acba…d81b`; resumen MD copia SHA `9613deaa…d60f`. `trazo_ui_status.py` SHA `d0a57323…78be` publica482 campos incluyendo foto/estado/fase/nombre/validas/error y pasó a `LISTA_PARA_APLICAR` con el plan real.
- [x] MFU-4: `menu_modules.c` SHA `697b56d9…62c4`, `menu.h` SHA `8c8fb67c…a284`, `screens_modules.c` SHA `8bf716f5…f7bd`. Resultado muestra botón primario grande **`Elegir foto y medir`** cuando no hay plan; al haber plan muestra **`Aplicar propuesta al modelo`** y **`Elegir otra foto`**. El submenú se redujo a tres acciones: `Elegir foto y medir · proponer cambios...`, `Aplicar plan de medidas al modelo`, `Ver última medición y propuesta`. Se retiraron de la UI las opciones técnicas de JSON; el CLI avanzado sigue disponible. Preview inicial `docs/media/ui/20261225_foto_medir_inicial.png` SHA `1f0c9224…a54`; con plan `..._foto_medida_resultado_listo.png` SHA `2a3feed0…5ca`; menú `..._foto_medida_menu_simple.png` SHA `12335007…a721`. Sin solapes.
- [x] MFU-5: `Elegir foto y medir` usa `plat_pick_image` (diálogo de imagen existente) y lanza el pipeline en segundo plano; `Aplicar` conserva respaldo, protección de sliders sin guardar, despachador real y regeneración de render+jiggle. Probar plan aislado y flujo aplicar ya documentado; esta pasada no aplicó el plan de la foto T3 sobre el modelo principal.
- [x] MFU-6: prueba real CLI dos veces: primera52,4s de reloj, segunda45,95s; ambas `FOTO_MEDIDA_Y_TRADUCIDA_OK`,8 válidas, plan7 controles, mejora35,07 %. Se archivaró evidencia bajo `build/prueba_medir_foto/` y staging `build/medicion_foto_actual/`(segmentación/rtmw/logs). Después se eliminó el directorio activo sintético `docs/.../medidas_R1` y UI status volvió a `medidas_plan_exists=0/SIN_TRADUCIR`, `foto_status=""`. El estado del usuario cambió durante la pasada por edición propia en la app (`851f…`→`bbd161fc…ab4fd` a las23:59:19, con apply/jiggle propios); se preservó. Candidato estático `9725ecb5…f63e` y jiggle actual SHA `34a9be31…f373` están sincronizados con ese estado del usuario. La prueba de foto no escribió estado/candidato.
- [x] MFU-7: app final `dist/AvatarTrainingSuite.exe` SHA `6bef56de43ecec41f0d041f68f0660e557f43243400e372c734837fbc796dbf2`,780581 bytes; backup `build/AvatarTrainingSuite_pre_foto_simple_20261225.exe` SHA `3fe247de…21cb`. Selftest **OK,54 fotogramas**. CUA fue reparado y verificado en la pasada previa (captura real + clic de sistema). Para esta app nueva, `cua.launch()` devolvió `LAUNCH_FAILED` Win32 1223 al cambiar el ejecutable —probable aviso de seguridad para el binario nuevo—; no se reintentó ni se aceptó ningún aviso. Por tanto **el clic del botón/selector en la ventana final no pudo verificarse automáticamente en esta pasada**; se validó por compilación, selftest, previews reales y CLI. App cerrada al final, sin proceso de prueba.
- [x] MFU-8: `docs/ESTADO_ACTUAL.md` actualizado. Límites visibles: la prueba usó un render T3 sintético, no persona real; una foto real necesita una sola persona completa, frontal, sin oclusiones; Sapiens/RTMW pueden fallar o dar falsos anchos, y la validez geométrica no equivale a calidad antropométrica. Siguen siendo anchos normalizados2D→14 controles con forward; no perímetros3D, no formas nuevas/escalas/jiggle. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico verificado:**8/8 del pipeline y la UI compilada; **interacción del botón en el binario nuevo pendiente por el aviso de lanzamiento de Windows**. Estado honesto: `FLUJO_FOTO_CONECTADO_Y_CLI_VERIFICADO / CLIC_FINAL_PENDIENTE`.
- **Entregado:** un botón grande para elegir foto y medir; submenú simplificado; medición local Sapiens2+RTMW+BODY2; plan de dosis automático; estados de progreso/resultado; plan sintético de prueba retirado.
- **Pendiente:** abrir el nuevo binario respondiendo el aviso de Windows, probar su botón y selector con una foto real adecuada y revisar críticamente las medidas; el modelo del usuario queda intacto.

## Registro de alcance

- `PRODUCTO`: simplificación de captura/medición de foto; sigue siendo prototipo experimental de medidas2D.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
