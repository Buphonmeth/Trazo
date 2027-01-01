# Reporte de pasada — 2026-12-25 — Aplicar propuesta R2 desde la UI, de punta a punta con respaldo y restauración

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — cierre del flujo foto→propuesta→aplicación en editor T3 nativo.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «adelante con el plan» tras quedar pendiente aplicar un plan R2 de punta a punta desde la UI. Se prueba con render sintético y se revierte; no se valida anatomía humana.
- **Entrega verificable:** respaldo íntegro del estado actual del usuario; plan R2 generado en la app por medición real; clic real en `Aplicar propuesta al modelo`; evidencia de despachador real, cambio de estado, render, GLB y jiggle; UI final mostrando APLICADA sin reiniciar; restauración byte-exacta del usuario y eliminación de artefactos sintéticos activos.
- **Prueba de aceptación (E2E-1–E2E-8):**
  - E2E-1: crear respaldo nuevo en `trazo/build/backup_pre_aplicar_R2_main_20261225/` de estado usuario, editor_aplicar, laboratorio, candidato estático (blend/glb/backup), jiggle (blend/glb/manifest), renders/medios candidatos, exports jiggle; registrar hashes originales. No reutilizar el respaldo antiguo R1.
  - E2E-2: con app final abierta y limpia, medir render T3 desde CUA en la UI hasta plan listo; no aceptar ni tocar ajustes del usuario fuera de la prueba. La medición no debe cambiar estado.
  - E2E-3: clic real de sistema en `Aplicar propuesta al modelo`; verificar que se inicia el mismo aplicador real en segundo plano y que la UI muestra progreso/en espera; no usar CLI para sustituir el clic. CLI/archivos sólo para evidencia.
  - E2E-4: al terminar comprobar `ULTIMA_APLICACION_MEDIDAS.json`/`EDITOR_APPLY_STATE.json`: rc0, estado nuevo distinto del previo, coincidencia manifiesto, changed_count>0, render_changed=true, glb_import_ok=true, reopen sin error; jiggle actualizado Input=estado nuevo y sincronizado; UI muestra APLICADA y calidad/conteos correctos sin reiniciar.
  - E2E-5: si el flujo falla, registrar el fallo con evidencia, corregir sólo lo implicado si es seguro y volver a probar con backup; nunca dejar el estado sintético aplicado.
  - E2E-6: restaurar byte-exacto todos los respaldos incluyendo `.blend1` si existían; comparar SHA de estado bbd161fc…, candidato9725ecb5…, jiggle manifest34a9be31… y demás; eliminar `medidas_R1` de prueba; regenerar UI status final limpia. Verificar que app abierta vuelve a `sin foto medida`; estado/modelo usuario intactos.
  - E2E-7: documentar qué se probó con render sintético T3 y qué sigue pendiente: foto humana real, validación de precisión, aplicar plan de usuario real. No declarar R1–R6/R7/measurement_fit.
  - E2E-8: actualizar `docs/ESTADO_ACTUAL.md`, reporte; `check_scope --write-approved`. Evidencia en build/reportes/capturas. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Prueba en la app nativa:** obligatoria; usar CUA real sobre el binario final; los avisos de Windows no se fuerzan. La evidencia principal será la ventana tras el clic y los registros del mismo aplicador.
- **Método de medición de precisión:** no se declara nueva precisión anatómica; se comprueban integridad, transición de estados, render/GLB/jiggle y restauración. 
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje esperado y fallos críticos:**8/8 técnicos; fallo crítico: pérdida de estado usuario, no restaurar, UI no refleja final, o aplicar datos sintéticos sin consentimiento de reversión. 
- **Herramientas reutilizadas:** medición R2/simetría/calidad ya verificada; `trazo_medidas_a_modelo.py aplicar`, `trazo_laboratorio_acciones.py aplicar`, despachador Blender/render/jiggle existente; CUA activo.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`APLICAR_R2_UI_E2E_VERIFICADO_Y_RESTAURADO_USUARIO`

## Verificación

- [x] E2E-1: respaldo nuevo `build/backup_pre_aplicar_R2_main_20261225/`, manifiesto SHA `c821cab3…d8dbb`:7 directorios, **95 archivos** copiados y verificados por SHA (no se reutilizó el respaldo R1). Originales usuario: estado `bbd161fc…ab4fd`, candidato blend `9725ecb5…f63e`, estático GLB `25f5f679…6637`, jiggle manifest `34a9be31…f373`, jiggle blend `cda83ea7…144c`, GLB `c399ef1f…cb61`, APPLY editor `c613acac…87bd`, render original `141aa56e…8336`; también .blend1, exports, logs/laboratorio.
- [x] E2E-2: en la app final verificada `0e788720…` se pulsó realmente Elegir foto y medir→Open→render T3 `after_custom_front.png`; auto-refresh mostró progreso y al terminar `PROPUESTA_LISTA`, tiempo de pipeline **47.2s**. Antes de aplicar el estado seguía siendo exactamente `bbd161fc…ab4fd`. Plan R2: modelo `a2075c4b…ecea2`,SHA previo a aplicar `b051bcaf…1d4f`, estado entrada bbd…,8 directas+0 inferidas,7conpeso,14 controles cambiados, calidad LIMITADA.
- [x] E2E-3: clic real de sistema en `Aplicar propuesta al modelo` (botón izquierdo del plan listo). La app mostró sola «Medidas tomadas a modelo: aplicando el plan en segundo plano…», toast «Aplicando la propuesta en segundo plano; luego se actualizarán el modelo, el render y el jiggle.», candidato transitorio Muslo+.40/14 cambios y botón gris. Captura nativa `docs/media/ui/20261225_nativo_r2_aplicando.png` SHA `92a278fd…aa82`. Se usó el mismo despachador real de la UI, no se sustituyó por CLI.
- [x] E2E-4: registro final archivado `build/prueba_aplicar_R2_UI/ULTIMA_APLICACION_MEDIDAS.json` SHA `b616a3ec…d4e7`: `PROPUESTA_MEDIDAS_APLICADA_Y_RENDERIZADA_NO_APROBADA`,returncode **0**,apply_elapsed **46.61s**,inicio07:43:17Z/fin07:44:04Z,estado previo bbd→nuevo `49c24b78a6310affc002b9eca181aac6831730773e1633ba2a3583e99a62e6ce`,estado_coincide_manifiesto=true,render_changed=true,glb_import_ok=true,propuesta después `c554d892…44ec`. Estado aplicado archivado SHA `49c24b78…e6ce`;APPLY state archivado SHA `54bbbfaf…f491`;manifiesto jiggle aplicado SHA `d9657ab4…7703`:label auto_jiggle_tras_aplicar,estado fuente nuevo,blend nuevo `4422375b…a22b`,GLB nuevo `c53a4600…4cad`,GLB reimport ok,84 shape keys,169 huesos,acción demo84frames,reopen_error None. Candidato estático aplicado blend `18b1a54b…5bb4`,GLB `e993159f…6710`,22,074,372B;14 cambios aplicados. Captura nativa tras terminar,sín entrada:`docs/media/ui/20261225_nativo_r2_aplicada.png` SHA `7f153fec…c197a`:render nuevo visible,slider Muslo.40/14 cambios,`Medidas tomadas a modelo: APLICADA · 8 directas + 0 inferidas · Calidad COBERTURA LIMITADA · 14 controles propuestos`,jiggle ACTUALIZADO. La app se actualizó sola en vivo, sin reiniciar.
- [x] E2E-5: no se encontró fallo funcional de aplicación. Detalle cosmético observado en captura: durante APLICANDO el botón gris decía «Midiendo foto… espera». Se corrigió en `screens_modules.c` SHA `4e45b32d…e583` para mostrar «Aplicando propuesta… espera»; final recompilado `0c73391b1e8cf5c479b2246acee0009986267543f78bb76fb20fb3b7387313cc`,781689B,selftest OK. El E2E completo se realizó sobre `0e788720…` (idéntico salvo esa etiqueta); build verificado guardado `build/AvatarTrainingSuite_e2e_verificado_0e788720.exe` SHA0e788720…; no se repitió otro apply real sólo por el texto cosmético.
- [x] E2E-6: restauración byte-exacta de los7 directorios/95archivos desde respaldo y verificación individual de hashes. La primera comprobación detectó que `medidas_R1` de prueba seguía existiendo (pues no se había borrado aún); se eliminó después de archivar evidencia. Estado final usuario `bbd161fc…ab4fd`,blend `9725ecb5…f63e`,GLB `25f5f679…6637`,jiggle manifest `34a9be31…f373`,jiggle blend `cda83ea7…144c`,GLB `c399ef1f…cb61`,APPLY `c613acac…87bd`,render `141aa56e…8336`. `medidas_R1` activo ausente. `trazo_ui_status.py` final:plan SIN_TRADUCIR,calidad NO_INFORMADA,jiggle ACTUALIZADO. Captura nativa real restaurada `docs/media/ui/20261225_nativo_r2_restaurado_usuario.png` SHA `ea79063d…1ed4`:Muslo+1.00,13cambios usuario,render original y botón Elegir foto y medir. App final quedó abierta respondiendo(PID31208).
- [x] E2E-7: evidencia sintética archivada `build/prueba_aplicar_R2_UI/` (plan aplicado, estado nuevo,APPLY,jiggle,record; backups separados). La prueba demuestra el flujo técnico de producto y su reversibilidad, **no** precisión en humanos reales ni aprobación anatómica. No se ha aplicado un plan de medición real del usuario. T3 sigue NO APROBADO.
- [x] E2E-8: `docs/ESTADO_ACTUAL.md` actualizado y gate `check_scope --write-approved`. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**8/8(100%). **Estado:** `APLICAR_R2_UI_E2E_VERIFICADO / REVERSIÓN_BYTE_EXACTA_OK / PRECISIÓN_HUMANA_NO_VALIDADA`.
- **Entregado y comprobado:** recorrido nativo completo foto→plan R2→aplicar→modelo/render/jiggle; ahora realmente funciona de punta a punta en la app. Estado usuario restaurado byte-exacto y sin plan sintético activo.
- **Límite:** la foto usada fue un render T3 sintético; no evidencia exactitud antropométrica real. Próximo trabajo válido sería usar una foto humana real autorizada y revisar críticamente medidas/dosis antes de aplicar; o mejorar controlled acquisition. No se autoproclama precisión ni aprobación.

## Registro de alcance

- `PRODUCTO`: verificación nativa reversible de aplicar propuesta R2; no conservar cambios sintéticos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
