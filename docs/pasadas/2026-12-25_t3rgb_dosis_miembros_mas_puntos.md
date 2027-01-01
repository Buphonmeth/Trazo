# Reporte — 2026-12-25 — Más puntos de dosis: parejas simétricas de miembro superior y pantorrilla

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — modificación de candidato mediante dosis simétricas.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «entonces cambia que las dosis sean en más puntos y vemos si la dosis es suficiente». Ampliar de14 controles forward a controles nativos de músculo de brazos y pantorrillas en pares L/R idénticos y medir desplazamiento real.
- **Entrega verificable:** nuevo aplicador de dosis de ampliación simétrica con guardia; candidato ampliado y render/jiggle; medición original→anterior→nuevo por zona; decisión cuantitativa si +.25 es suficiente para visibilidad. La simetría geométrica no debe romperse.
- **Prueba de aceptación:** sensibilidad read-only muestra efecto; nuevos4controles cambian juntos L/R; aplicación rc0; estado/render/jiggle sincronizados; RMS simetría≤.01mm; desplazamientos comparados con umbral operativo10mm max o≥5mm amplio. No es aprobación anatómica. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** el motor de render/estado es el despachador de la app; prueba geométrica con Blender. No se afirma clic UI nuevo. 
- **Método de medición de precisión:** perturbación de shape keys en Blender para sensibilidad; desplazamiento euclídeo por vértice mm entre mallas evaluadas; RMS/mm por banda/zona y simetría por reflexión X.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5; fallo si dosis unilateral o no hay desplazamiento de magnitud útil.
- **Herramientas reutilizadas:** despachador `trazo_laboratorio_acciones.py aplicar`, backups, `medir_simetria_geometria.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`DOSIS_MIEMBROS_AMPLIADA_EN_4_PUNTOS / BRAZOS_Y_PANTORRILLAS_CON_DESPLAZAMIENTO_SUFICIENTE_EXPLORATORIO`

## Verificación
- [x] DM-1: `tools/trazo_ampliar_dosis_miembros.py` SHA final `7a2fea87…bcf`. Añade dosis idénticas L/R a controles nativos `upperarm-muscle-incr` y `lowerleg-muscle-incr`. Rechaza estado previo L/R desigual, respalda estado y usa despachador de render/jiggle. Primera ampliación: los4 controles de.20→.45,delta+.25.
- [x] DM-2: ensayo1 rc0,43.67s,previo854→`04490d2cb0ce88d352fa577b5bac70011ee240eb94a5fbde43b2f9b3089981c4`,render`2560782d…2266`,GLB reimportOK. Sólo pantorrillas fueron suficientes: desplazamiento medio1.953mm,máx10.143mm,234vértic>1mm,56>5mm,2>10mm. Brazos:medio1.068mm,máx4.532mm,230>1mm,**ningún vértice>5mm**→dosis insuficiente. Ecuación sensibilidad read-only `build/probar_sensibilidad_miembros.py`;+ .25 en original produjo máx5.094mm brazo y9.209mm pantorrilla.
- [x] DM-3: segunda pasada sólo brazos `.45→.95` con `--upperarm-delta .50 --lowerleg-delta0`, rc0,41.69s. Backup previo044 `build/backup_pre_biceps_mas_dosis_20261225/`38archivos,manifiesto SHA`c506a83a…0611`. Una vez alcanzado músculo .95,brazos:medio1.358mm,máx**14.673mm**,288vértic>1mm,120>5mm,28>10mm→dosis suficiente con umbral operativo escogido(max≥10mm y amplia población>5mm). Pantorrillas siguen.45/medio1.953/máx10.143/56>5. 
- [x] DM-4: **estado final `7c1bdcda71db7c4df0d64d25062f3d5003dbb365948ba4efd029502bbe4a357d`**,render final SHA`60f0950129023b65fce73400350def3511e67c0aa3897fd5ae55421529a77e25`,blend`ed8b2669faf742fce03cfab2990c9754533c3e41159e4b123cff3b837c2ab784`,GLB`361e8a38f56881dce0ce5fd4c5e3274f2c8a3353f11a0ebb2bcebb45d2e45400`,importOK. Jiggle sincronizado estado7c1,blend`f0ba2674…473b`,GLB`41fb6d4e…e290`,84claves169huesos. `ULTIMA_AMPLIACION_MIEMBROS.json` final almacena ambos ensayos por registro sobrescrito;mediciones de ensayos en log de ejecución. 
- [x] DM-5: original→final13.380vértices:RMS**1.477mm**(previo1.019,+.45mm),medio.761mm,p95 2.813mm,máximo**14.673mm**,2099vértic>1mm,190>5mm,30>10mm (previo0>10). Render original→final:media abs.591/255,8115píxeles>20niveles(.751%,previo6492/.601%),3717>50 (previo2465). Mejora de visibilidad modesta en imagen completa pero desplazamientos locales ya milimétricos alcanzables a simple vista en brazos y pantorrillas. Simetría espejo final RMS**0.003661mm**,p95.000123mm,máx.094894mm,0vértic>1mm,extensiónX±.490478m;cumple. T3 fuente intacta;app cerrada,sin capturaUI nueva. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:** `MÁS_PUNTOS_CON_DOSIS_SUFICIENTE_EN_BRAZOS_Y_PANTORRILLAS`.
- **Decisión cuantitativa:** +.25 simultáneo a ambos grupos → pantorrillas sí,brazos no. Reforzar sólo brazos +.50 hasta.95 → brazos sí. Conservar pantorrillas.45. La dosis ya produce cm en zonas antes casi inmóviles; render completo sigue siendo cambio moderado,no transformación dramática. Reversible con backup pre_dosis (854) y pre_biceps (044). 

## Registro de alcance
- `PRODUCTO`: dosis adicionales locales simétricas para visibilidad; experimental, reversible.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.


## Aclaración posterior — muslos independientes de caderas laterales
- Usuario aclaró que muslos sí pueden afectar pelvis central, no caderas laterales. Sensibilidad refinada `build/sensibilidad_cadera_lateral_refinada.json` sobre backup original+0.25: `l/r-upperleg-scale-depth-incr` muslo1.205mm medio/máx6.225,caderas laterales.082mm medio/máx1.775,pelvis central.073mm medio/máx2.35. Se eligió ese control,no upperleg-muscle (lateral.418 medio/máx2.844).
- `tools/trazo_ampliar_dosis_miembros.py` SHA final `b3f0908b…902e` añade grupo `thigh_scale_depth` y permite `--thigh-delta`. Backup previo `build/backup_pre_muslos_independientes_20261225/`39archivos SHA`ef374812…6938` estado7c1. Aplicado sólo muslos +.25 con brazos/pantorrillas explícitamente sin cambio:rc0,45.61s,previo7c1→**estado final73b416fedf434ce9742a8fe80614c1a033c179e3b63c9d486fc5119ab51b02aa**. Dosis `l/r-upperleg-scale-depth-incr`.129333→.379333;brazos.95,pantorrillas.45 conservados. Render SHA`4d75e320…da93`,blend`b5839fc5…4431`,GLB`34edfaa9…60ba`,jiggle estado73b…blend`2847dd87…6f3b`,GLB`a879762a…bbd0`,84keys169bones,reimportOK.
- Medición aislada prev7c1→final73b mm: muslos320v mean2.4097,max6.225,232>1mm; pelvis central227v mean.1467,max2.35,14>1mm; caderas laterales z.75-.92,|x|≥.15:140v mean.165,max1.775,**132≤1mm,8>1mm,0>2mm**. Brazos3076v exactamente0. Pantorrillas efecto secundario pequeño mean.077,max1.7,10>1mm. Simetría final RMS.0036606mm,máx.094894mm,0>1mm→conservada. Render front prev→final mean abs.0455/255,max canal7,0píxeles>20→cambio de muslo es principalmente profundidad,no visible como silueta frontal; se requiere perfil para verlo. No es independencia matemática cero; si se exige tolerancia0mm en caderas laterales haría falta morph local enmascarado. Estado quedó aplicado72?→73b; no se revirtió.
