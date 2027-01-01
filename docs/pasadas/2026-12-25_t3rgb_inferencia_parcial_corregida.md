# Reporte de pasada — 2026-12-25 — Permitir propuestas con evidencia parcial, simetría y prior proporcional etiquetados

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — comportamiento del traductor foto→modelo cuando faltan medidas.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «¿qué hace que las fotos no pasen la prueba si no se pidió que tengan todos los datos, ya que se infieren muchos y se obtienen otros por proporción?». El usuario cuestiona con razón el gate total impuesto por el agente.
- **Reconocimiento:** el requisito «23/23 puntos fuertes y pose simétrica para siquiera proponer» fue añadido por el agente tras la auditoría; no formaba parte del pedido original. El sistema SIMPL existente ya contemplaba relleno contralateral y estándar proporcional con procedencias separadas. El gate convirtió controles de calidad en veto total y bloqueó tres fotos reales con evidencia directa (8,6,2 anchos).
- **Entrega verificable:** gate no veta por pose asimétrica ni puntos<23 si existe al menos una medición directa; permite relleno contralateral desde un lado directo fiable con fiabilidad .35 aun con pose asimétrica (se advierte); usa estándar proporcional R2 cuando ambos lados faltan con fiabilidad .15 y etiqueta `inferido_estandar_proporcional`; no usa el prior si no hay ninguna evidencia directa en toda la foto; sigue rechazando múltiples personas; calidad LIMITADA/avisos visibles y peso efectivo confianza×fiabilidad; pruebas actualizadas y verificación en fotos reales.
- **Prueba de aceptación (IP-1–IP-6):**
  - IP-1: retirar NO_APTA como veto; no hay exigencia de cobertura completa ni confianza alta para proponer.
  - IP-2: `infer_contralateral` rellena lado faltante desde el directo sin condicionar a pose simétrica; mantiene aviso de pose; no promedia asimetría robusta bilateral.
  - IP-3: `infer_estandar_proporcional` cuando ambos lados inválidos usando `simetria_R1/MEDIDAS_SIMETRIA.json::proportional_standard`; ambos lados etiquetados y fiabilidad .15; pesos traductor resultantes < directos y contralaterales.
  - IP-4: si directas observadas=0 no se propone usando sólo prior. INSUFICIENTE. Multi-persona sigue error. Foto T3 sintética sigue produciendo plan.
  - IP-5: tests unitarios actualizados pasan; re-medir las tres fotos reales que antes tenían directas>0 (r_a080,r_d70,ref_002) debe producir plan LIMITADA con cobertura directa/contralateral/prior y pesos etiquetados, no números presentados como directos. Si falla algo, documentarlo y no aplicar al modelo.
  - IP-6: no tocar estado/modelo/config usuario; retirar plan sintético activo,UI final limpia; actualizar estado/reporte/gate. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** estado consume Python actualizado; ya está verificada visualización de calidad y planes. Esta corrección de lógica se prueba con los mismos comandos CLI reales; no se requiere recompilar binario C.
- **Método de medición de precisión:** fiabilidad heurística: directo1.0, contralateral.35, prior.15; no es probabilidad de acierto ni validación humana. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**6/6 técnicos; fallo si se presenta un inferido como directo, si prior sustituye toda evidencia, si se rompe T3 bueno conocido o se modifica estado.
- **Herramientas reutilizadas:** `trazo_simetria.py` (`MEDIDAS_SIMETRIA.json`,proportional_standard),`trazo_simetria_foto.py`,`trazo_medir_foto.py`,`trazo_medidas_a_modelo.py`,`tests/test_simetria_foto.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EVIDENCIA_PARCIAL_GRADUADA_PERMITE_PROPUESTA / DIRECTO_LATERAL_PRIOR_ETIQUETADOS`

## Verificación

- [x] IP-1: retirado el veto `NO_APTA_PARA_PROPONER` añadido por el agente. `tools/trazo_simetria_foto.py` SHA `95db27d4…3fe5` sólo clasifica INSUFICIENTE si no hay ninguna observación directa en toda la foto; con evidencia parcial produce LIMITADA y avisos visibles. Ya no exige 23/23 ni pose simétrica para proponer.
- [x] IP-2: un lado directo válido rellena el contralateral con `inferido_por_simetria_contralateral` y fiabilidad .35 aunque la pose sea asimétrica; el aviso de pose se conserva y las inferencias quedan marcadas. Asimetría robusta bilateral se conserva sin promediar. 
- [x] IP-3: si ambos lados son inválidos se usa `proportional_standard` de `simetria_R1/MEDIDAS_SIMETRIA.json` (medianas R2 normativas por sqrt área torso) para llenar ambos como `inferido_estandar_proporcional`, fiabilidad .15. El traductor ya soportaba ese estado/peso y ahora recibe estas medidas; `trazo_medidas_a_modelo.py` no requirió cambio (SHA `f89ae627…6c2a`). 
- [x] IP-4: prior nunca sustituye toda evidencia: prueba con8/8 inferidos por proporción y0 directas→INSUFICIENTE. Multi-persona sigue ERROR_MEDICION_FOTO. T3 sintético conserva plan LIMITADA. `tools/trazo_medir_foto.py` SHA `ef357369…91d1` carga proportional_standard, suma procedencias en informe y sólo omite traducir si estado INSUFICIENTE. 
- [x] IP-5: `tests/test_simetria_foto.py` SHA `e0e8bfb5…de63`:**8/8 OK** (real directo, contralateral.35, asimétrica no veta y avisa, prior bidireccional.15,etiquetas,ausencia prior→no utilizable,puro prior sin directa→INSUFICIENTE,asimetría robusta conservada,pesos traductor .35/.15). Evidencia `build/test_simetria_inferencia_graduda.log` SHA `7fccc902…c193`.
- [x] Re-medición real con `trazo_auditar_refs_privadas.py --max3`, `build/auditoria_refs_privadas_graduda_20261225/AUDITORIA_REFS_PRIVADAS.json` SHA `99869c6a…a2b`: **r_a080** pose asimétrica,directas8,inferidas0,LIMITADA→plan8utilizables,7con peso,14controles,mejora estimada20.14%; **r_d70** pose asimétrica,directas6+2contralaterales.35,LIMITADA→plan8utilizables,7conpeso,14controles,mejora6.42%; **ref002** sólo20/23fuertes,poseasimetrica,directas2+2contralaterales.35+4prior.15,LIMITADA→plan7conpeso,14controles,mejora4.40%. Las tres vuelven a `PROPUESTA_DESDE_MEDIDAS_NO_APLICADA`; ninguna se aplicó. Son propuestas de calidad limitada, con muchas inferencias en ref002; mejora estimada del forward no es precisión real. El resumen guardado se generó antes de corregir sólo la redacción del aviso de pose; estados/conteos/pesos son válidos y la versión final dice «pose no simétrica (inferencias con menor confianza)» en vez de «no se rellenó».
- [x] IP-6: sin cambio de binario (sólo Python); app final sigue `5741afe74799ecc0a0ffdd2e7b64a9b3db961242d1fa0108a9c24008270604c9`,selftest previo OK. Plan sintético activo retirado; auditó y limpió,UI final SIN_TRADUCIR/NO_INFORMADA,jiggle ACTUALIZADO. Estado usuario `bbd161fc…ab4fd` y candidato estático `9725ecb5…f63e` intactos. No se tocó el modelo. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**6/6(100%). **Estado:** `GATE_TOTAL_SOBRE_RESTRICTIVO_CORREGIDO / INFERENCIA_GRADUADA_ACTIVA`.
- **Causa de los rechazos:** una regla añadida por el agente en la pasada de auditoría, no el diseño original. Exigía inconscientemente cobertura completa y landmarks perfectos antes de proponer, pese a que SIMPL ya prevé relleno contralateral y prior proporcional.
- **Entregado:** evidencia parcial ahora genera propuestas con procedencia y peso visibles. Directo1.0, contralateral.35, proporcional.15. Sin evidencia directa no se propone. No se autoproclama precisión anatómica ni se aplicó nada.
## Registro de alcance

- `PRODUCTO`: corregir sobre-restricción del gate; usar toda la evidencia disponible con procedencia y peso graduado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
