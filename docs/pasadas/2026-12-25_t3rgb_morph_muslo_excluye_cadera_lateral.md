# Reporte — 2026-12-25 — Morph bilateral de muslo con exclusión de caderas laterales

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — nuevo control localizado de muslo en candidato editable.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «genera un morph que excluya esa región»: los muslos pueden afectar pelvis central, nunca caderas laterales. Se reemplaza la dosis nativa de profundidad por una clave custom bilateral que excluye exactamente la zona lateral protegida.
- **Entrega verificable:** nueva shape key creada en candidato (no en fuente T3), estado con dosis custom; editor apply la reconoce, renderiza, guarda GLB y jiggle sincronizado; medir delta frente al candidato previo en muslos/pelvis/caderas laterales; pesos exactamente cero en protección; simetría conservada. 
- **Prueba de aceptación:** MC-1 clave existe y sólo en candidato; MC-2 dosis nativas depth vueltas a.129333 y nueva clave1; MC-3 candidato/render/GLB/jiggle correctos; MC-4 desplazamiento muslo≥5mm, lateral hips exactamente0 en región z[.735,.94],|x|[.14,.235]mm, pelvis central permitida; MC-5 simetría y docs/backups. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** motor editor/despachador de la app usado con Blender; no nueva captura UI. 
- **Método de medición de precisión:** delta euclídeo por vértice en mm entre estado previo73b y nuevo; región lateral protegida definida sobre coordenadas, reporte de cero exacto/n≤epsilon; simetría por reflexión X.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5; fallo si el nativo sigue aportando en lateral o si el custom produce más de0mm en la protección.
- **Herramientas reutilizadas:** `blender_t3_editor_apply.py`, despachador, render, export GLB, jiggle.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`MORPH_CUSTOM_MUSLO_SIN_CADERA_LATERAL_APLICADO_Y_VERIFICADO_CERO_EXACTO`

## Verificación
- [x] MC-1: nueva clave aditiva `trazo_thigh_depth_sin_cadera_lateral_v1` creada por `tools/blender_t3_editor_apply.py` SHA final `e084689e…8bff`, sólo en copia candidata. Reproduce delta bilateral de+.25 en ambas claves nativas de profundidad; máscara: protegida caja z[.735,.940]m,|x|[.140,.235]m→peso0 exacto,transición smoothstep a25mm. Metadatos `custom_morphs.keys` la registran.
- [x] MC-2: wrapper `tools/trazo_dosis_muslo_excluyente.py` SHA`0c1cdda2…11db`. Estado no lleva dosis nativa incrementada: l/r-upperleg-scale-depth-incr vuelven a.129333 ambos; nueva clave valor1.0. Backup previo al morph `build/backup_pre_morph_muslo_excluyente_20261225/`40archivos manifiesto SHA`ce1a8cdb…9d81`,estado73b. No se tocó fuente T3.
- [x] MC-3: primer despacho generó candidato/render/GLB pero falló jiggle por exigir len(kb)==84; nueva clave deja85. Corregido `tools/blender_t3_jiggle_rig.py` SHA`5e025759…1db`: acepta84 normal o85 sólo si existe la nueva clave; informa el conteo real. Reaplicado wrapper completo rc0,**50.63s**,previo6ac→**estado final `f2b23ffdfcd188160f0b8b61ceed374cdeceaa65c3f58c5503ac2fd152f42bb6`**. `ULTIMA_DOSIS_MUSLO_EXCLUYENTE.json` status`MUSLO_EXCLUYENTE_APLICADO_Y_RENDERIZADO_EXPLORATORIO`,coincide manifiesto,render_changed=true,glb_import_ok=true. Render`fefc5fc6…4332`,blend`108286c9…ced2`,GLB`e39490e6…8f9d`,shape keys85 en estado/reopen/GLB. Jiggle `TRAZO_JIGGLE_MANIFEST.json` estado sincronizado f2b,antes85/reopen85,blend`808ccd1a…1a91`,GLB`68b692d7…6a2c`,169huesos,reimportOK.
- [x] MC-4: metadatos creación:959vértices afectados,max9.625mm;caja protegida302vértices,delta crudo habría hasta3.474999mm,enmascarado0.0mm medio/máx. Medición independiente del cambio geométrico **contra7c1 previo a la dosis de muslo**:muslos320v,310positivos,medio2.295864mm,máx6.224998mm,222>1mm,36>5mm;región lateral protegida154v,media0.0,máx0.0,cero exacto,ningún vértice>0.001mm;pelvis central227v,media.098155,máx2.350003,8>1mm;brazos3076v exactamente0;pantorrillas efecto secundario medio.077,max1.7,10>1mm. La comparación prev7c1 es la decisiva para aislar la acción del morph. 
- [x] MC-5: simetría geométrica final RMS**0.003660605mm**,p95.000123mm,máx.0948938mm,0vértic>1mm,extensiónX±.490478m→conservada. Acumulado original→final:RMS1.560mm,medio.811,max14.673,2251>1mm,256>5mm,30>10mm. Render prev73b→final maxcanal3,mediaabs.00763,0píxeles>20; cambio morph es principalmente profundidad de muslo,visible en perfil no silueta frontal. Estado final/dossiers actualizados;T3 fuente SHA`d2d1d05d…3e6e` intacta;app cerrada sin capturaUI nueva. Backup/rollback disponibles;no se revirtió. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Porcentaje técnico:**5/5. **Estado:** `MORPH_BILATERAL_MUSLO_EXCLUYE_CADERA_LATERAL / CERO_EXACTO_EN_154_VERTICES_PROTEGIDOS`.
- **Logrado:** crear, integrar, renderizar, exportar y sincronizar jiggle de un shape key nuevo que conserva efecto de muslo y elimina por máscara el acoplamiento lateral; el control nativo volvió a su dosis base. No se reemplazó por una aproximación documental: la exclusión se verificó en geometría real. Límite: cambia principalmente profundidad del muslo,no silueta frontal; no validación anatómica.

## Registro de alcance
- `PRODUCTO`: clave nueva de muslo, candidato experimental reversible; no referencia ni validación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
