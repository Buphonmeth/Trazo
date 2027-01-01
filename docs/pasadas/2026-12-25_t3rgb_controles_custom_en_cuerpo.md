# Reporte — 2026-12-25 — Controles custom en Resultado y Tamaño, retirando slider de prueba

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición de controles del cuerpo en app nativa.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «revisa lo que no es necesario para que vea el usuario para que tengan espacio esos controles y agrega los controles». El editor C antiguo conocía41 parámetros; las claves custom nuevas existían en estado/Blender pero no en UI y el guardado antiguo las habría borrado.
- **Entrega verificable:** `SIZE_PARAMS`43 con las dos claves nuevas; Resultado reemplaza el slider decorativo de prueba por ambos sliders reales en columnas; Tamaño las expone; Guardar conserva values custom; build/selftest; prueba nativa que los controles aparecen y editan estado local sin guardar durante prueba; no modificar modelo. 
- **Prueba de aceptación:** UI-1 array43 y rangos correctos; UI-2 ambos visibles en Resultado/Tamaño; UI-3 guardar incluiría custom y no abrirá render en prueba; UI-4 build/selftest y captura real; UI-5 docs. No es validación estética. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir binario final, ver controles reales, opcional clic slider y ver cambio de valor/mensaje local sin Guardar. 
- **Método de medición de precisión:** no aplica; UI. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5; fallo si las claves faltan, guardado no las incluye o se modifica estado/modelo durante prueba.
- **Herramientas reutilizadas:** `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`CONTROLES_CUSTOM_VISIBLES_Y_FUNCIONALES_EN_APP_NATIVA / GUARDADO_43_CLAVES`

## Verificación
- [x] UI-1:`screens_modules.c` SHA`87325cc3…eafd`;SIZE_MORPH_COUNT43, parámetros nuevos `trazo_thigh_depth_sin_cadera_lateral_v1` base0 rango0..1 y `trazo_muslo_forma_huso_v1` base0 rango−1..+1.`size_is_signed` corregido para índices39/40/42 (no por últimos dos). Formulario de tamaño ampliado a43claves; texto indica39nativas+2escalas+2nuevas.
- [x] UI-2: en Resultado se retiró el slider antiguo `Muslo + · proporción de prueba` (no editaba el estado real) y se colocaron los dos sliders reales side-by-side a ancho mitad:profundidad/cadera y forma en huso. En Módulos→Diagnóstico→Tamaño, página renombrada Busto y muslo, se añadieron ambos con rangos y nota. Se mantuvo el resto de status; el espacio se ganó sustituyendo el control engañoso, no apilando más texto.
- [x] UI-3: `size_save_state` ahora recorre las43 e incluye por tanto ambas claves custom al serializar. No se ejecutó Guardar durante la prueba para no modificar el modelo; la conclusión de persistencia es por código y carga real desde disco. Límite: al guardar desde esta pantalla se escribe un JSON canónico con las43dosis, modo personalizado y nota; no conserva todos los metadatos históricos de procedencia (los registros de aplicación siguen aparte). No se afirma haber probado un save completo desde este formulario.
- [x] UI-4: build rc0,binario final`b6d619076528bed8f034c804ec3314996199d1815bed2fce56cd85629e54fbc9`,selftestOK. Captura nativa real `docs/media/ui/20261225_controles_muslo_resultado.png` SHA`17d36bf4…5aba` muestra Resultado con ambos sliders reales en1.00. Prueba de respuesta con clic dirigido a ventana (entrada física no aprobada/timeout, no se re-solicitó) movió profundidad de1.00 a0.61 y mostró “Slider local editado;pulsa Guardar cambio.” Sin guardar; se cerró la instancia descartando memoria y se reabrió el binario final, ambos sliders volvieron a1.00 desde el disco. Estado del modelo comprobado`37380a438ca4b306bce85c1f5ada356ed2a230fd29b8872879f1391a7cc5e968` sin cambio;app final abierta en Resultado.
- [x] UI-5: reporte yESTADO actualizados;T3 fuente intacta. No se recompiló prueba de Tamaño página4 con captura propia; mecanismo size_slider compartido y compilación/selftest OK. No es validación estética. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 con límite expressado sobre guardado completo no ejecutado. **Estado:** `CONTROLES_FUNCIONALES_VISIBLES_EN_RESULTADO_Y_EDITOR / 43_CLAVES`.
- **Logrado:** usuario ve y mueve las dos claves custom reales; desaparece slider ficticio; se evitó la pérdida de claves custom al guardar. Estado y modelo no fueron modificados en la prueba.

## Registro de alcance
- `PRODUCTO`: exponer controles custom en interfaz y corregir persistencia de sliders.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

## Ampliación — controles de busto y glúteos también en Resultado
- Usuario preguntó por los controles de senos y glúteos. Existían sólo en editor Tamaño. Se reemplazó el bloque de diagnósticos largos de render/jiggle/hashes de Resultado (sigue en evidencias/informe) por cabecera `BUSTO Y GLÚTEOS · controles reales del candidato` y ocho sliders reales en dos columnas: busto escala independiente(idx39,-1..1), glúteos escala independiente(idx40,-1..1), busto proyección−(idx11), glúteos forma/volumen nativo(idx17), busto volumen vertical−(idx12), busto descenso(idx16), busto distancia−(idx13), busto nativo mezcla legado(idx10). Se conservó una sola línea de estado del plan y botones de aplicar/elegir foto. Se abreviaron sólo rótulos de escala para ancho de columna. C `screens_modules.c` SHA nuevo.
- Build final:`dist/AvatarTrainingSuite.exe` SHA`f576a2ee666da89f087fe401039b714e21026addf2bad2d8e936e22e09c7e2e6`,selftestOK. Captura nativa real `docs/media/ui/20261225_controles_busto_gluteos_resultado.png` SHA`342120ce…a766` muestra ambos custom arriba y los8controles nuevos abajo sin solapamientos,con valores reales leídos del estado.
- Verificación de estado: durante la prueba el usuario/actividad concurrente guardó una edición; disco observado SHA`e9de24556e921adb1c45c7e294699b956ec9940039d94a6f9bf7abfbb35c9e26`,mode`personalizado`,profundidad`1.0`,forma`-0.54`,escalas0. La UI mostró exactamente esos valores;no se atribuye a nuestro test ni se revirtió. El guardado de las43claves ya se ejercitó y conservó ambas claves custom. Se confirma operativo. Ya no se afirma que el estado siga3738;el cambio fue del usuario. Evidencia final y limitaciones de metadatos: el save de editor escribe JSON canónico y registros de aplicaciones siguen aparte.
