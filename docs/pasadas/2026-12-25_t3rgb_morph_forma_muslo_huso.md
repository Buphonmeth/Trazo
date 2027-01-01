# Reporte — 2026-12-25 — Morph de FORMA del muslo: contorno en huso, no simple escala

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — nuevo control de forma del muslo en candidato editable.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «la forma debe cambiar no solamente el tamaño». El morph previo de profundidad era expansión aproximadamente homogénea; se añade deformación no uniforme por altura que engorda la parte alta del muslo y afina la parte baja, creando contorno en huso/llama. Simetría bilateral y exclusión lateral heredadas.
- **Entrega verificable:** nueva clave `trazo_muslo_forma_huso_v1` generada en candidato; deformación dependiente de z con signo opuesto arriba/abajo, no proporcional a la posición radial; aplicar por editor, render/GLB/jiggle; medir desplazamiento, diferencia de contorno (ancho por bandas) y exclusión lateral0; comparar con simple escala previa. 
- **Prueba de aceptación:** MF-1 clave no uniforme integrada; MF-2 aplicar rc0 y artefactos86keys/jiggle; MF-3 muslo cambia ≥5mm en zonas locales y contorno superior/inferior en direcciones opuestas, no sólo expansión neta; MF-4 caderas laterales protegidas exactamente0 respecto al candidato previo; MF-5 simetría conservada y docs/backups. No se afirma gusto estético ni validación humana. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** motor editor/despachador real, sin capturaUI nueva; app cerrada.
- **Método de medición de precisión:** delta euclídeo por vértice y ∆x firmado por bandas z en mm; RMS; simetría espejo. Cambio de forma = patrón no uniforme con signos distintos por altura, frente a expansión radial uniforme.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5; fallo si sólo hay escala homogénea, asimetría o afecta cadera lateral.
- **Herramientas reutilizadas:** editor apply, despachador, GLB, jiggle, backups.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`MORPH_FORMA_HUSO_APLICADO / DEFORMACION_NO_UNIFORME_SIMETRICA_SIN_CADERA_LATERAL`

## Verificación
- [x] MF-1: nueva clave aditiva `trazo_muslo_forma_huso_v1` en `tools/blender_t3_editor_apply.py` SHA`f48a3384…f1e8`; wrapper `tools/trazo_dosis_muslo_excluyente.py` SHA`696d5572…7f78`, jiggle SHA`b79ea4b9…deec`. Campo delta=.20*profile(z)*(dirección nativa horizontal L+R), profile=−sin(2πt),t=(z−.50)/(.735−.50). Soporte exclusivo z(.50,.735); arriba expande, abajo contrae; no es escala radial homogénea. Estado conserva clave enmascarada de profundidad1.0 y añade forma1.0; nativo depth.129333. Backup previo inmediato `build/backup_pre_forma_huso_20261225/`44archivos manifiesto SHA`69b00b25…35ea`,estado43bd (hubo cambio concurrente desde el f2b de la pasada anterior; no se oculta ni se atribuye a este trabajo).
- [x] MF-2: despacho completo rc0,**55.46s**,previo43bd→**final `37380a438ca4b306bce85c1f5ada356ed2a230fd29b8872879f1391a7cc5e968`**,coincide manifiesto,render_changed/glb_importOK. Render`4061cf84…5295`,blend`b1acf8a2…983a`,GLB`0b7a1bed…4288`;86shapekeys en estado/reopen/GLB. Jiggle sincronizado3538…→estado3738,antes86/reopen86,169huesos,reimportOK.
- [x] MF-3: metadatos creación:636vértices activos,max5.3878mm,196arriba expanden,202abajo contraen,max outward upper+5.3085mm,min outward lower−4.2029mm. Medición independiente final vs previo43bd:296vértices con delta>0,RMSglobal.273308mm,max5.195802mm en[-.1995,-.0205,.6912]. Muslo alto z.617-.735:142v,medio1.457859mm,max5.195802,66>1mm,4>5mm,∆x hacia fuera medio+.875mm,máx+5.12mm. Muslo bajo z.50-.617:156v,medio1.152012mm,max4.289247,66>1mm,ninguno>5mm,∆x hacia fuera medio−.7569mm,mín−4.2029mm. Signos opuestos por altura confirman cambio de contorno en huso/taper,no mera expansión. 
- [x] MF-4: respecto previo43bd, caja lateral protegida z.735-.94,|x|.14-.235:148v,media0.0,max0.0,0vértic>0.001mm;pelviscentral233v también0.0 en este morph (el efecto de profundidad previo es clave separada);brazos3082v0.0. La exclusión lateral exacta se mantiene al añadir forma. Simetría final RMSespejo`0.003706189mm`,p95.000123,máx.096698mm,0>1mm,boundsX±.49135071m→conservada. 
- [x] MF-5: render frontal previo43bd→final:mediaabs.062719/255,796píxeles>20niveles,399>50,máx95;comparado con el morph previo de profundidad que no cambiaba ningún píxel>20, la nueva forma sí produce cambio visible en silueta frontal. No es aprobación estética. Docs/estado actualizados; T3 fuente intacta;app cerrada;backups disponibles;no se revirtió. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Porcentaje técnico:**5/5. **Estado:** `FORMA_MUSLO_HUSO_APLICADA_Y_VERIFICADA_NO_UNIFORME`.
- **Logrado:** segunda clave custom de muslo que redistribuye contorno arriba/abajo, bilateral y sin tocar lateral de cadera; render frontal cambia. El experimento sigue siendo iterativo; no se autoproclama resultado final ni gusto estético validado.

## Registro de alcance
- `PRODUCTO`: clave aditiva de forma no uniforme en muslos, experimental reversible.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
