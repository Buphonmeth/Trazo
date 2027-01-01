# Reporte de pasada — 2026-12-24 — T3-RGB: aplicar automáticamente la propuesta de imagen a una copia editable

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; puente propuesta→estado editable→modelo renderizado.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable; primer resultado automático desde parámetros derivados de imagen.
- **Historia de usuario / objetivo:** «empieza con aplicar automáticamente la propuesta actual a una copia editable y ver el resultado».
- **Entrega verificable:** `J_COMPLETO` contiene la base canónica de entrenamiento; optimizador anclado a ella; `PROPUESTA_DOSIS_COMPLETA.json` con dosis absolutas; nuevo `tools/trazo_aplicar_propuesta_resultado.py` que verifica y aplica la propuesta al estado editable con respaldo y lanza el render; botón en Resultado y recarga automática de sliders/imagen; resultado visible y exportado.
- **Prueba de aceptación (AP-1–AP-8):**
  - AP-1: `J_COMPLETO` publica `dosis_baseline_modelo` (14 claves del protocolo de entrenamiento). El optimizador predice y regulariza desde esa base canónica, nunca desde el estado editado; publica `estado_actual_editable` sólo como información.
  - AP-2: regenerar `J_COMPLETO` y la propuesta; verificar que cambiar el estado manual no altera la propuesta absoluta. La regularización parte de la base canónica; `dosis_propuesta` son valores absolutos.
  - AP-3: `trazo_aplicar_propuesta_resultado.py` exige propuesta válida, sin NaNs, 14 claves en[0,1], modelo/hash coherente; respalda el estado anterior; escribe el estado editable con dosis propuestas y procedencia; lanza `trazo_laboratorio_acciones.py aplicar` para copia candidata, render y export GLB.
  - AP-4: en Resultado, el usuario puede pulsar «Aplicar propuesta de imagen»; el trabajo pesado corre en segundo plano, el estado/los sliders se recargan al cambiar el archivo y la imagen embebida se actualiza al terminar el render. No se sobrescribe el estado manual sin que el usuario aplique.
  - AP-5: ejecutar el recorrido real: el estado actual .69 se respalda, se aplica la propuesta absoluta, se renderiza en Blender, la app muestra el nuevo cuerpo y los sliders releídos. Verificar con captura nativa.
  - AP-6: exportar el resultado aplicado y verificar hashes GLB/PNG, reimportación, reapertura y estado persistente. Comprobar que T3 fuente no cambió.
  - AP-7: distinguir honestamente: esto demuestra la cadena técnica imagen→objetivos→dosis→malla→render; no demuestra que la forma coincida con una foto real ni valida anatomía. Las dosis son experimentales, varias con confianza baja; no es activo aprobado ni MVP completo.
  - AP-8: build/selftest/capturas/documentación y ESTADO_ACTUAL; sin nuevas mediciones. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
  Se exige8/8 técnicos; si el render falla o el puente no reemplaza el estado, se reporta el fallo sin declarar resultado.
- **Prueba en la app nativa:** botón/real CUA en Resultado; comprobación de archivo de estado, render, GLB y reapertura.
- **Método de medición de precisión:** no se mide precisión nueva. Se verifican cambios de estado/render/GLB y coincidencia de hashes; no es validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: aplicar dosis ancladas al estado equivocado o no ver el cambio en la app.
- **Herramientas existentes que reutilizo:** `J_COMPLETO.json`, `PROPUESTA_DOSIS_COMPLETA.json`, `trazo_optimizador_forma_completo.py`, `trazo_laboratorio_acciones.py aplicar`, `blender_t3_editor_apply.py` (sin cambios), `screens_modules.c`, `trazo_ui_status.py`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** propuesta de parámetros de imagen→estado editable→copia candidata T3→render/GLB→resultado visible.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> empieza con aplicar automáticamente la propuesta actual a una copia editable y ver el resultado

## Plan de cambio

1. Guardar la base canónica en J_COMPLETO y corregir el anclaje del optimizador.
2. Crear el aplicador con verificación, respaldo y procedencia; reutilizar el render existente.
3. Añadir en Resultado «Aplicar propuesta de imagen» y recarga automática de sliders si cambia el estado externo.
4. Ejecutar de verdad la aplicación de la propuesta, esperar render, verlo y exportarlo; reabrir y registrar límites.

## Verificación

- [x] AP-1: `trazo_forward_t3_completo.py` ahora publica `dosis_baseline_modelo`; `J_COMPLETO.json` SHA `d93f1e4a…7720` incluye las14 dosis canónicas (Muslo + base0,349999994). El optimizador predice y regulariza desde ellas; publica el estado editable actual sólo como información y no como baseline.
- [x] AP-2: `PROPUESTA_DOSIS_COMPLETA.json` SHA `b692adef…c190`, generada `2026-12-25T02:11:08Z`, `no_aplicado=true`. Con estado actual Muslo+=0,69, la propuesta absoluta da Muslo+=**0,498836714** (Δ+0,14883672 desde la base canónica), Muslo−=0,017143, cadera horizontal0,195158, pantorrilla+0,159145, pantorrilla−0,007726, etc. Coincide con la propuesta anclada original, no con los0,8388 que salían al usar erróneamente el estado editado como baseline. `anclaje_modelo` queda guardado.
- [x] AP-3: `tools/trazo_aplicar_propuesta_resultado.py` SHA `a0f42909…4014`. Exige hashes modelo/propuesta coherentes, anclaje canónico,14 claves completas, valores finitos en[0,1]; respalda el estado previo, escribe las dosis absolutas con procedencia y ejecuta el `aplicar` existente. Respaldo `docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/historial/EDITOR_TAMANO_STATE_ANTES_PROPUESTA_2026-12-25T02-18-09Z.json` SHA `86dc27df…8898` (estado manual Muslo+0,69). Estado nuevo SHA `1366b1ff…d41e`, `mode=personalizado`, `source.type=propuesta_imagen`.
- [ ] AP-4 (parcial): el botón «Aplicar propuesta de imagen» está implementado en Resultado y compilado; el preview final `docs/media/ui/20261224_resultado_propuesta_controles.png` SHA `ed0679ee…602c` muestra los tres controles y el estado de propuesta aplicada. No se verificó el clic CUA posterior al build final: al lanzar la app, Windows mostró un aviso de seguridad del ejecutable y el controlador CUA nativo quedó inoperativo (`NATIVE_TIMEOUT/NATIVE_CLEANUP`). No se declara probado el botón. La misma rutina se ejecutó por CLI, que es el camino realmente verificado en esta pasada. 
- [x] AP-5: aplicador ejecutado realmente por CLI: `2026-12-25T02:18:09Z`→`02:18:36Z`, salida0. `APLICACION_PROPUESTA_RESULTADO.json` SHA `b50beeb3…aeda`: `PROPUESTA_APLICADA_Y_RENDERIZADA_NO_APROBADA`, `changed_count=13`, `render_changed=true`, `glb_import_ok=true`, `apply_returncode=0`. La cadena automática del laboratorio terminó `aplicar TERMINADO_OK`, hija `recetas:0, informe:0, review:0`. El render real nuevo está en `docs/media/3d/candidates/t3_editor_state/after_custom_front.png` y copiado a `docs/media/ui/20261224_resultado_propuesta_imagen.png` SHA `2ebfa655…9983`; se revisó visualmente: cambia la forma de cadera/muslo respecto al cuerpo base. Frente al render base `before_front.png`,167 357 píxeles distintos (~15,50 %), diferencia media absoluta0,361 y máxima133/255. No se pudo tomar captura nativa final del panel por la caída de CUA, no se finge esa captura.
- [x] AP-6: manifiesto de aplicar `2026-12-25T02:18:35Z`, `CANDIDATO_EDITABLE_PERSONALIZADO_NO_VALIDADO`,13 cambios respecto a la base canónica, GLB reimport OK, `reopen_error=null`. GLB nuevo SHA `6e1b22ac…184a`,21 899 556 bytes; BLEND `49c6b066…8cad`. Exportación actualizada por CLI `2026-12-25T02:21:09Z`: `exports/resultado_t3/trazo_resultado_t3.glb` (mismo SHA que candidato), `trazo_resultado_t3.png` SHA `2ebfa655…9983`, manifiesto `EXPORT_RESULTADO_T3.json` SHA `efd0661f…1298`, estado `RESULTADO_EXPORTADO_PARA_REVISION_NO_APROBADO`, coincide con el estado actual. T3 fuente conserva SHA `d2d1d05d…f3e6`.
- [x] AP-7: verificado que el puente convierte objetivos derivados de las mediciones ponderadas→dosis absolutas→cambios reales de malla→render/GLB. No prueba parecido con una foto concreta: los objetivos siguen siendo promedios de ocho poses heterogéneas, el forward tiene confianza alta sólo en3 salidas y baja/nula en las demás. Las13 claves modificadas incluyen cambios mínimos en parámetros de baja confianza; el resultado es exploratorio, no aprobación anatómica ni MVP.
- [x] AP-8: build final `dist/AvatarTrainingSuite.exe` SHA `2a11a64e127260df62ec931202d9b001242fddd2ffcbd9abe7d39bbbdbc92837`; selftest **OK,54 fotogramas**; `trazo_ui_status.py` publica448 campos, `t3rgb_propuesta_aplicada=1`, `t3rgb_propuesta_aplicacion_cambios=13`, `t3rgb_result_changed_count=13`, `t3rgb_result_glb_ok=1`, `t3rgb_result_reopen_ok=1`, `t3rgb_result_exported=1`. Informe automático43 etapas hashesOK. No se hicieron mediciones nuevas. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje de éxito verificado:**7/8 completos (87,5%); AP-4 queda parcial porque el botón está compilado pero el clic CUA final no pudo probarse por fallo del controlador del entorno.
- **Resultado entregado:** la propuesta de imagen anclada a la base canónica se aplicó automáticamente al estado editable; el candidato tiene13 cambios reales respecto a la base, se renderizó y exportó GLB+PNG. Estado y render actuales ya no son los manuales de Muslo+0,69, sino los de la propuesta de imagen.
- **Límite:** sigue siendo un cuerpo base de desarrollo sin ropa ni acabado final; la correspondencia con una imagen real no está validada. El botón nativo «Aplicar propuesta de imagen» queda pendiente de prueba de clic real cuando CUA esté disponible.

## Registro de alcance

- Capa `PRODUCTO`: aplicación automática de parámetros derivados de imagen a la copia editable del cuerpo T3; no aprobación ni validación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
