# Reporte de pasada — 2026-12-25 — Simetría como inferencia etiquetada y calidad visible

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — medidas de foto más informativas y menos engañosas dentro del editor T3.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «continúa con simetría como inferencia etiquetada y controles de calidad visibles».
- **Entrega verificable:** módulo de inferencia por simetría contralateral sobre BODY2 R2 para la foto; estados directo/inferido/no utilizable; fiabilidad .35 para inferidos; traductor pondera confianza×fiabilidad; UI muestra cobertura directa/inferida, pose, puntos fuertes y aviso de confianza baja sin llamar «válida» a una inferencia; pruebas unitarias reales y de casos faltantes; foto real→plan archivado.
- **Prueba de aceptación (SQC-1–SQC-8):**
  - SQC-1: módulo `trazo_simetria_foto.py` reutiliza umbrales SIMPL existentes y sólo infiere un lado si el opuesto es directo R2, la pose es simétrica, anclas torso fuertes; asimétrias robustas no se promedian.
  - SQC-2: si ambos lados faltan no se usa simetría ni prior proporcional automático; queda no utilizable. Pose asimétrica/sin marco bloquea relleno.
  - SQC-3: cada salida lleva `direct_valid_by_key`, `inferred_widths_by_key`, `measurement_state_by_key`, `measurement_reliability_by_key`, `usable_widths_by_key`; nunca se mezcla un inferido como observado.
  - SQC-4: traductor consume usable+fiability, peso efectivo=confianza_modelo×fiabilidad (.35 inferido contralateral), conserva correspondencia de estados en resumen y MD; backward-compatible con docs sin esos campos. No aplica dosis ni toca estado en pruebas.
  - SQC-5: control de calidad calculado y guardado: cobertura directa, inferida, puntos RTMW fuertes, error simétrico, asimetrías robustas, estado BUENA_COBERTURA/LIMITADA/INSUFICIENTE_y avisos; no es probabilidad de acierto.
  - SQC-6: UI lee los campos y muestra un mensaje claro y coloreado; con inferidos el plan queda en color de advertencia y texto explica que son inferidos; en verde sólo si todas directas y cobertura buena. No recompilar si el mensaje se resuelve en datos existentes; si se cambia C, compilar/selftest/preview.
  - SQC-7: pruebas unitarias: caso real sin faltantes; un lado faltante con pose simétrica→1 inferido .35; pose asimétrica→0 relleno; ambos faltantes→0 relleno; asimetría robusta observada se conserva. Prueba traductor con inferencia produce peso conf×.35. Foto real T3→R2→simetría→traductor sigue OK y se archiva; limpiar plan activo sintético.
  - SQC-8: documentar límites: es heurística no validada, inferido no es observación, no validación anatómica/humana; T3 NO APROBADO, measurement_fit=false, R1–R6 no validados, R7 0/368233. Estado usuario/modelo intacto. Actualizar estado/reportes.
- **Prueba en la app nativa:** CLI real, tests y previews de UI con datos reales; CUA no se fuerza con avisos de Windows. Si sólo cambian Python/UI data, binario actual sigue siendo el mismo y se valida preview.
- **Método de medición de precisión:** reglas geométricas SIMPL existentes (error simétrico medio≤.12, anclas score≥.6, asimetría relativa>.20 robusta); fiabilidad .35 es ponderación heurística de cobertura, no calibración de acierto. 
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: presentar un valor inferido como directo, rellenar en pose asimétrica o dar peso completo a inferencia.
- **Herramientas existentes que reutilizo:** `trazo_simetria.py` (`pose_check`, `pair_resolution`, umbrales); `trazo_body2_calibrado.py`; `trazo_medir_foto.py`; `trazo_medidas_a_modelo.py`; `trazo_ui_status.py`; `screens_modules.c` si hace falta presentación.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** etapa explícita medición→inferencia etiquetada→dosis ponderadas→propuesta; no reentrena modelo con inferencias.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`SIMETRIA_ETIQUETADA_Y_CALIDAD_VISIBLE_CONECTADAS`

## Verificación

- [x] SQC-1: `tools/trazo_simetria_foto.py` SHA `c58bcc96…15ad` reutiliza `trazo_simetria.pose_check` y `pair_resolution` con umbrales SIMPL: error simétrico medio≤.12, score fuerte≥.6, asimetría relativa>.20 robusta. Sólo copia al lado faltante si el opuesto es directo R2 y la pose es simétrica con anclas de torso fuertes. La asimetría robusta observada se conserva sin promediar.
- [x] SQC-2: si faltan ambos lados no se infiere ni se usa el estándar proporcional como sustituto. Si la pose es asimétrica o falta marco fuerte, el relleno queda bloqueado. Verificado con pruebas de pose asimétrica real (landmark desplazado) y ambos lados inválidos.
- [x] SQC-3: el manifiesto de foto separa `direct_widths_by_key/direct_valid_by_key`, `inferred_widths_by_key`, `measurement_state_by_key`, `measurement_reliability_by_key`, `usable_widths_by_key/usable_by_key`, `inference.pairs` y `pose_symmetry`. Estados posibles: `observado_directo`(fiabilidad1), `inferido_por_simetria_contralateral`(.35), `no_utilizable`(0); nunca se rotula un inferido como directo. Evidencia real `build/prueba_simetria_calidad/MEDICION_FOTO_ACTUAL.json` SHA `e0fa473a…2a77`.
- [x] SQC-4: `tools/trazo_medidas_a_modelo.py` SHA `f89ae627…6c2a` conserva procedencia/fiabilidad y pondera `peso_control=confianza_modelo×fiabilidad_medida`; el objetivo y MD muestran procedencia, fiabilidad, confianza y peso efectivo. Docs sin campos nuevos mantienen comportamiento anterior directo. Prueba unitaria de traductor con muslo izquierdo inyectado ausente: se infiere desde derecho, plan `build/prueba_simetria_calidad/plan_prueba_un_inferido.json` SHA `1976291b…3ed8`;7 directas+1 inferida; muslo izquierdo `procedencia=inferido_por_simetria_contralateral`, confianza .84698×.35=**peso efectivo .296444**; derecho directo confianza .82299=peso .822985. No se aplicó dosis.
- [x] SQC-5: `evaluate_quality` produce estado/motivo/valores visibles: directas, inferidas, utilizables, puntos fuertes, pose/error, asimetrías robustas, confianza del modelo y avisos; no se llama probabilidad de acierto. En la foto real T3:8 directas,0 inferidas,8 utilizables,23/23 puntos fuertes,pose simétrica(error.018616), pero **LIMITADA** porque detecta asimetría robusta en brazos/antebrazos (upper_arm.6154, lower_arm.3729) y el modelo tiene baja confianza allí/pantorrilla derecha. El control no oculta el resultado: explica por qué no es verde.
- [x] SQC-6: `tools/trazo_ui_status.py` SHA `ea0c7891…73fd` publica491 campos(+9): directas,inferidas,contralateral,estado,mensaje,resumen,pose,puntos fuertes,asimetrías. `screens_modules.c` SHA `b10a7856…1240` muestra línea principal y motivo en segunda línea coloreada: ámbar si LIMITADA/inferida, verde sólo con buena cobertura. Previews finales: real limitada `docs/media/ui/20261225_calidad_limitada_resultado.png` SHA `1393a4a6…ab65` («8 directas+0 inferidas», «Limitada: asimetría robusta en brazos/antebrazos; se conserva. Confianza baja…»); caso controlado con inferencia `..._calidad_un_inferido_resultado.png` SHA `b424d9a0…7e7c` («7 directas+1 inferidas», «Limitada:1 inferida por simetría(peso.35,no observada);…»); estado limpio inicial `..._calidad_inicial_resultado.png` SHA `1f0c9224…a54`. El primer preview limitado se revisó y se corrigió el texto que quedaba cortado antes del build final. Sin solapes.
- [x] SQC-7: `tests/test_simetria_foto.py` SHA `92c6c64c…17da`, **6/6 OK** en0.837s: foto real todo directo; un lado faltante en pose simétrica→1 inferido .35; pose asimétrica→bloqueo; ambos faltantes→0 sin prior; asimetría robusta observada conservada; traductor reduce peso efectivo. `tools/trazo_medir_foto.py` SHA `f0653a41…b124` ejecutó real Sapiens2+RTMW+R2→simetría→calidad→traductor: salida0,43.67s,8 directas,0 inferidas,LIMITADA,plan14 controles,mejora esperada30.75%,modeloR2. Evidencia `build/prueba_simetria_calidad/TRADUCCION_MEDIDAS.json` SHA `f10595af…e1cc`, `ULTIMA_CAPTURA_FOTO.json` SHA `ff38b85e…21d9`. Se retiró el plan sintético activo `docs/.../medidas_R1`; estado UI final `plan_exists=0/SIN_TRADUCIR`,`calidad_estado=NO_INFORMADA`. No se tocó estado/modelo del usuario.
- [x] SQC-8: app final `dist/AvatarTrainingSuite.exe` SHA `bf32342991415297b07d0272c865eedd2abec1086afcc620676573fb3a2735fb`,780581B; respaldo intermedio `build/AvatarTrainingSuite_pre_calidad_visible_20261225.exe` SHA `5e820802…dcdb77`; compiló tras corregir constante de fuente inexistente y selftest **OK**. CUA no se forzó con el nuevo hash/aviso de Windows: la interacción real del botón en este binario no se declara por CUA; se verificó por compilación/selftest/previews y CLI real. Estado usuario `bbd161fc…ab4fd` y candidato estático `9725ecb5…f63e` intactos. Límites en `docs/ESTADO_ACTUAL.md`: heurística no probabilidad; inferido no observación; no prior automático bilateral; no validación humana. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**8/8(100%). **Estado:** `SIMETRIA_CONTRALATERAL_INFERIDA_Y_CALIDAD_VISIBLE / CLIC_FINAL_CUA_NO_VERIFICADO`.
- **Entregado:** relleno contralateral sólo en pose simétrica y con fuente directa, etiquetado con procedencia y peso.35; control visible ámbar/verde que distingue directas/inferidas, puntos fuertes, asimetrías robustas y confianza baja del modelo. La foto real T3 sale LIMITADA con motivo concreto; el caso inferido se probó y previsualizó.
- **Pendiente:** validar con fotos humanas reales y revisar umbrales; no usar este control como precisión anatómica. Perspectiva sigue experimental y sin conectar.

## Registro de alcance

- `PRODUCTO`: controles honestos de calidad; inferencia no presentada como verdad.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

## Addendum — verificación nativa real y defecto de refresco en vivo (2026-12-25T06:46Z)

- La app final ya estaba abierta en la máquina. CUA con clic real de sistema abrió **Resultado** y mostró `Elegir foto y medir`; el botón se pulsó realmente y abrió el diálogo nativo **Open**. Se seleccionó el render sintético T3 en el campo `File name` y se invocó `Open`. La app mostró el toast «Midiendo tu foto en segundo plano. El plan aparecerá cuando termine.» y el proceso Python ejecutó el pipeline real **dentro de la app**: primera vez `PROPUESTA_LISTA`,47.95s; segunda desde `Elegir otra foto`,47.69s. Evidencia nativa del toast: `docs/media/ui/20261225_nativo_midiendo_toast.png`.
- El plan y la calidad quedaron persistidos correctamente. Al cerrar y reabrir el proceso final, **Módulos→Resultado mostró el plan listo**,8 directas+0 inferidas,7 con peso,mejora esperada30.8%,Calidad **COBERTURA LIMITADA**,dos motivos en ámbar y botones `Aplicar propuesta al modelo`/`Elegir otra foto`. Captura nativa real: `docs/media/ui/20261225_nativo_plan_medido_en_app.png` (1296×899). Esto **resuelve el pendiente de clic real del botón/selector** en el binario final.
- **Defecto encontrado:** en la ventana que ya estaba abierta, tras terminar el pipeline el archivo de estado era correcto pero la UI siguió mostrando «sin foto medida»; tras reabrir se vio el resultado. Se detectó que `trazo_ui_status.py` escribía directo mientras la app lo relee y relanza cada1.2s. Se cambió a temporal único+`os.replace` atómico, SHA final de la herramienta `2748decd1be7c3a4ac324322b2730152b6ead3294e271e1195d8491d9db7edf2`. El archivo ya nunca queda a medias, pero en la prueba de la segunda medición la ventana persistente aún no reflejó el resultado automáticamente. **Refresco/repintado en vivo queda pendiente**; no se declara todo el flujo nativo como completamente pulido.
- Se retiró el plan sintético activo y el estado final de UI volvió a `SIN_TRADUCIR/NO_INFORMADA`. La app quedó abierta y respondiendo (PID28708) para inspección; puede mostrar la captura anterior hasta reabrir. No se tocó estado `bbd161fc…` ni modelo estático `9725ecb5…`; no se pulsó Aplicar/Guardar.
- **Respuesta a «¿está todo conectado y funcional dentro de la aplicación?»:** el camino principal está conectado y funciona de punta a punta dentro de la app hasta dejar la propuesta lista y persistida; la actualización en vivo de la ventana tras el trabajo en segundo plano no está totalmente resuelta. Aplicar esta propuesta R2 desde la UI tampoco se ha ejecutado de punta a punta (el aplicador real se probó antes con R1 y se restauró el estado); no debe presentarse como validación humana ni como acabado completo.

> Nota posterior: el defecto de refresco en vivo documentado arriba fue resuelto y verificado en `2026-12-25_t3rgb_refresco_automatico_nativo.md`; la app final pasó de medir→plan listo→limpio sola, sin reiniciar.

> Endurecimiento posterior: tras auditar fotos reales privadas, `2026-12-25_t3rgb_auditoria_medicion_fotos_reales.md` añadió NO_APTA_PARA_PROPONER para pose no simétrica o <23 puntos fuertes; LIMITADA sólo sigue permitiendo propuesta si pose/cobertura pasan. También se rechaza más de una persona.
