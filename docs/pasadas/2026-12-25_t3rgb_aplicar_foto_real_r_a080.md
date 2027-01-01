# Reporte de pasada — 2026-12-25 — Aplicar de forma autorizada la propuesta de la foto real r_a080 al candidato T3

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — llevar una medida 2D real hasta modificación persistente del candidato T3.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** tras preguntar qué faltaba para que el modelo cambiara con fotos reales y recomendar `r_a080e20b4a.jpg` como la más sólida (8 directas), el usuario autorizó: «pues continúa con tu recomendación». Se aplicará esa propuesta a su candidato, conservando respaldo íntegro para reversión.
- **Entrega verificable:** respaldo nuevo del candidato actual (no restaurar al final, porque el cambio está autorizado); ejecutar medición real de la foto privada r_a080 desde la app nativa y aplicar su plan mediante clic real; verificar estado/dosis/cambios, render nuevo, GLB y jiggle sincronizado, UI APLICADA; documentar calidad limitada/pose asimétrica y que no es aprobación anatómica. Dejar disponibles backup/rollback.
- **Prueba de aceptación (AP-1–AP-7):**
  - AP-1: nuevo backup `trazo/build/backup_pre_aplicar_foto_real_r_a080_20261225/` con hash de todos los archivos mutables; registrar hashes originales y ruta de rollback. No usar backups antiguos como estado inicial.
  - AP-2: obtener plan real dentro de la app: abrir Resultado→Elegir foto y medir→seleccionar `default-workspace/refs_privadas/imagenes/r_a080e20b4a.jpg`; esperar auto-refresh; comprobar calidad LIMITADA,8 directas,0 inferidas,7 con peso,14 controles,mejora esperada≈20.14%. 
  - AP-3: pulsar realmente Aplicar propuesta al modelo; no usar CLI para sustituir el clic; comprobar UI APLICANDO y luego APLICADA,render nuevo.
  - AP-4: validar registro: apply_returncode0, estado nuevo, coincide manifiesto,render_changed=true,glb_import_ok=true,changed_morphs real,GLB84keys; jiggle regenerado con input estado nuevo,169bones/84keys,sin error. Evidencia archivada sin publicar la foto privada.
  - AP-5: NO restaurar estado: dejar el modelo candidato efectivamente modificado como pidió usuario; backup/historial disponibles. No tocar T3 fuente ni R7. Informar que el cambio es experimental, limitado y reversible manualmente.
  - AP-6: app final/persistencia: UI debe mostrar APLICADA al reabrir/estado file; estado usuario nuevo registrado. Verificar sin procesos temporales. Actualizar docs/ESTADO_ACTUAL;reporte;gate. 
  - AP-7: límites: r_a080 es foto real adulta del repo privado, una persona,8 anchos directos pero pose asimétrica y asimetría robusta en brazos; sólo7 pesos positivos,confianza baja en brazos/pantorrilla derecha. Estimación20.14% es del objetivo forward sintético, no precisión humana. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233. 
- **Prueba en la app nativa:** obligatoria; CUA real, capturas de estado listo/aplicada. No mostrar la foto privada cruda en informes; sólo métricas y la UI resultante.
- **Método de medición de precisión:** anchos BODY2 R2 normalizados;8 directas con side_match correcto,ninguna inferida; pose asimétrica detectada;forward R2 confianza por salida;mejora objetivo de residual no validación clínica.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**7/7 técnicos; fallo si no se hace backup, si UI no refleja final, si no se actualiza render/jiggle, o si se presenta como validado. 
- **Herramientas reutilizadas:** app final `5741afe7…`, flujo medir/aplicar real ya verificado con render sintético; `trazo_medir_foto.py` R2 con inferencia graduada; `trazo_medidas_a_modelo.py aplicar`; despachador Blender/render/jiggle.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`FOTO_REAL_APLICADA_EN_CANDIDATO_EXPERIMENTAL / CALIDAD_LIMITADA_CON_ADVERTENCIA_EXTRAPOLACION`

## Verificación

- [x] AP-1: backup fresco `build/backup_pre_aplicar_foto_real_r_a080_20261225/`, manifiesto SHA `fb5237c9…0ac7`,95 archivos/7dirs verificados por SHA. Estado original usuario `bbd161fc…ab4fd`,blend `9725ecb5…f63e`,GLB `25f5f679…6637`,jiggle manifest `34a9be31…f373`,blend `cda83ea7…144c`,GLB `c399ef1f…cb61`,render `141aa56e…8336`,APPLY `c613acac…87bd`. Es rollback manual disponible; NO se restauró porque el usuario autorizó el cambio («pues continúa con tu recomendación»).
- [x] AP-2: app final abierta, `Resultado→Elegir foto y medir→Open` con ruta física `default-workspace/refs_privadas/imagenes/r_a080e20b4a.jpg` SHA `4e9ed5a4…9ac1`. UI mostró `Midiendo tu foto «r_a080e20b4a.jpg»…`; terminó en47.51s→plan listo con **8 directas,0 inferidas,0 proporcional,8/8utilizables,7con peso,14controles propuestos,mejora estimada20.1%,Calidad LIMITADA**. Captura `docs/media/ui/20261225_foto_real_r_a080_plan_listo.png` SHA `3fde266f…f06e`. Antes de aplicar estado seguía bbd. Medición guardada `build/aplicacion_foto_real_r_a080_20261225/MEDICION_FOTO_ACTUAL.json` SHA `d87e3717…080f`;normalizados: upper_armL.732761/R.401836,lower_armL.500326/R.319105,upper_legL.740640/R.890344,lower_legL.484568/R.468809. 
- [x] AP-3: clic real de sistema en `Aplicar propuesta al modelo` con plan real. Captura aplicando `docs/media/ui/20261225_foto_real_r_a080_aplicando.png` SHA `b6ad3dac…d7be`:UI mostró Muslo.88,15cambios, mensaje aplicando en segundo plano y botón `Aplicando propuesta… espera`. No se sustituyó por CLI. 
- [x] AP-4: registro final archivado `build/aplicacion_foto_real_r_a080_20261225/ULTIMA_APLICACION_MEDIDAS.json` SHA `1c2d8313…c02e`:status `PROPUESTA_MEDIDAS_APLICADA_Y_RENDERIZADA_NO_APROBADA`,rc0,apply_elapsed47.36s,inicio10:01:55Z/fin10:02:43Z,previo bbd→**nuevo `4872297ce8fdd4e2c7a0bd3be7babeae2dd976a5d65af8fa290a6e6dd772233e`**,coincide manifiesto=true,render_changed=true,glb_import_ok=true.2 controles alcanzaron límite: measure-calf-circ-decr y measure-thigh-circ-decr. APPLY archivado SHA `e520eb15…441d`:**15 controles distintos respecto a base T3**(14 controles solicitados/afectados por el plan, el estado previo ya tenía sus cambios propios); modo `personalizado_medidas`,41morphs. Blend nuevo `dbe8d8d6…257e`,GLB `2f02fec1…2079`;GLB import ok,84shapekeys. Render antes `dc9dcde7…0625`→después `f89ffeee…1b38`,changed=true. Jiggle archivado SHA `08b1694c…034f`:label auto_jiggle_tras_aplicar,sincronizado con estado nuevo,blend `6ee16e9d…afc7`,GLB `a6b57c25…7c19`,reopen84keys/169bones/1armature,acción demo84frames24fps,GLB reimport ok. Captura final `docs/media/ui/20261225_foto_real_r_a080_aplicada.png` SHA `83026ca8…989a`:15cambios,render nuevo,`APLICADA al modelo ·8directas+0inferidas ·Calidad COBERTURA LIMITADA ·14controles propuestos`,jiggleACTUALIZADO. 
- [x] AP-5: **NO se restauró**; el candidato estático, GLB,render,jiggle y estado quedan modificados de forma persistente. El backup permite devolver manualmente los95archivos si el usuario lo decide. T3 fuente SHA `d2d1d05d…3e6e` intacta;R7 no tocado. 
- [x] AP-6: UI se actualizó sola a APLICADA; `medidas_R1` queda con plan real aplicado,registro,historial/backup interno; no es residuo sintético. App final quedó abierta en Resultado con el nuevo candidato. `docs/ESTADO_ACTUAL.md` actualizado;gate aprobado. Binario final sin cambio `5741afe7…04c9`. 
- [x] AP-7: **advertencia de plausibilidad, no ocultar:** r_a080 tiene error de simetría de pose `.206469` (>tolerancia.12) y asimetría robusta en brazos/antebrazo; los8 anchos son directos R2 pero sus magnitudes normalizadas son muy superiores a las del entrenamiento T3 limpio (p.ej. brazos .733/.402 frente a ~.09/.17;muslos .74/.89 frente a ~.37). Las confidencias de modelo usadas: brazos .004/.059/.340/0,muslos .847/.823,pantorrillaI .745,pantorrillaD .049;7pesos positivos. El plan es una extrapolación fuera de rango de entrenamiento y algunos cambios son grandes (Δdosis hasta±.41,incluye mama,cadera,cintura,brazos,piernas). Que el render cambie y el GLB reimporte **no demuestra mejora estética ni precisión humana**. El20.1% es reducción del residual objetivo del forward en datos sintéticos, no validación clínica. La aplicación se hizo porque el usuario lo autorizó explícitamente; se recomienda revisar visualmente y revertir con backup si el resultado no convence. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**7/7(100%). **Estado:** `PRIMERA_APLICACION_PERSISTENTE_DESDE_FOTO_REAL_EN_CANDIDATO_EXPERIMENTAL`.
- **Logrado:** una foto real del repositorio privado ya modificó el estado/modelo candidato/render/jiggle mediante la UI. Respaldo previo íntegro disponible. No se aprobó base ni se validó anatomía; por magnitudes atípicas y pose asimétrica la salida debe considerarse experimental y sujeta a revisión/rollback.

## Registro de alcance

- `PRODUCTO`: primera aplicación persistente autorizada de una propuesta derivada de foto real; candidato experimental reversible mediante backup, T3 fuente intacta.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
