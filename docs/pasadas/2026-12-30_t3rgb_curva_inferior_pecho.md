# Reporte — 2026-12-30 — T3-RGB: curva inferior del pecho en todos los ángulos

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — forma mamaria del candidato editable.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «las medidas de los senos por debajo no siguen la curvatura ni tampoco en otros ángulos, arréglalo». El perfil a 90° mostraba el pecho como una esfera con el polo inferior retraído respecto a la curva del T3 base y el pliegue demasiado brusco; el problema también se veía en 45°/135°.
- **Entrega verificable:** diagnóstico medido del perfil sagital; barrido de variantes de las claves mamarias; selección de valores que devuelven la curva inferior del T3 base; actualización del estado; regeneración de candidato/render/órbitas/animación; verificación visual a 0°/45°/90°/135°; reporte y estado.
- **Prueba de aceptación:** (1) perfil sagital del pecho con la combinación elegida cercano al del T3 base en 1,10–1,24 m (diferencias ≤~4 mm y polo inferior sin el retranqueo de 10,6 mm que tenía el estado previo); (2) revisión visual en frontal, 45°, 90° y 135° con curva inferior continua y sin artefactos; (3) estado actualizado y cadena RC0 con manifiesto/GLB/órbitas/animación frescos; (4) accesorios faciales siguen atados a la armadura; (5) sin tocar la T3 canónica.
- **Prueba en la app nativa:** se reconstruye el candidato/render/órbitas/animación; no se hace clic con CUA. El visor de la app ya está corregido para detectar los archivos nuevos.
- **Método de medición:** perfil sagital real de la malla evaluada (vértice más adelantado en Y por banda de Z, lado derecho), sobre `breast.L/R` y la región frontal; Blender 5.3, Cycles CPU para las variantes; comparación contra el T3 base `trazo_base_t3_v02_medial_pose_v03.blend`.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No es validación anatómica ni estética.
- **Herramientas existentes que reutilizo:** `tools/blender_t3_editor_apply.py`, `tools/blender_t3_turnaround.py`, `tools/blender_t3_base_gira_jiggle.py`, `tools/trazo_laboratorio_acciones.py`, estado `27647d…`, claves `breast-trans-down`, `breast-volume-vert-down`, `trazo_mama_retraer_polo_superior_v1`, `trazo_mama_retraer_polo_inferior_v1`, `trazo_mama_proyeccion_local_v1`, `trazo_mama_apice_anterior_v1`, `trazo_breast_scale_v1`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas 2D:** no se tocan.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`CURVA_INFERIOR_PECHO_RESTAURADA / RETRACCIONES_DE_POLOS_REDUCIDAS / CADENA_A_VERIFICAR`

## Diagnóstico (medido)
- Perfil sagital (Y del frente por Z, m; más negativo = más adelante), base T3 vs estado `27647d`: en 1,10 m la base está en -0,2200 y el estado en -0,2094 (retranqueo de **+10,6 mm**); en 1,22–1,24 m casi coinciden. El polo inferior estaba retraído y el pliegue quedaba brusco.
- El estado tenía `trazo_mama_retraer_polo_inferior_v1=0,587` (retrae hasta 15 mm los 36 vértices del polo inferior), `trazo_mama_retraer_polo_superior_v1=0,854` (hasta 20 mm), `trazo_mama_proyeccion_local_v1=0,808` (hasta 30 mm al frente), `trazo_mama_apice_anterior_v1=0,233`, `trazo_breast_scale_v1=0,55`, `breast-trans-down=0,918`, `breast-volume-vert-down=0,698`.
- Barrido de 17 variantes en Blender (0°/45°/90°/135°). La combinación **B** —`breast-trans-down=1,0`, `breast-volume-vert-down=1,0`, `retraer_polo_inferior=0,0`, `retraer_polo_superior=0,30`— deja el perfil en 1,10 m en -0,2188 (Δ +1,2 mm vs base), 1,12 m -0,2305 (Δ -3,1 mm), 1,16–1,24 m dentro de ±4 mm, y hace el polo inferior más lleno y continuo (1,08 m -0,1962 vs -0,1751 de la base, sin retranqueo). A 90° el pliegue inferior ya no forma la esfera retraída; a 0°/45°/135° la curva es continua.

## Ejecución y resultados
- **Estado:** `27647d37…7f459` → **`b912c57a92564a84d001af80c9edd26afd4512c1b4401eadb408b9136c065239`**; cambios `breast-trans-down 0,918→1,0`, `breast-volume-vert-down 0,698→1,0`, `trazo_mama_retraer_polo_superior_v1 0,854→0,30`, `trazo_mama_retraer_polo_inferior_v1 0,587→0,0`; se conservan `trazo_mama_proyeccion_local_v1=0,808`, `apice_anterior=0,233`, `trazo_breast_scale_v1=0,55`, plenitud 0, y las claves nativas restantes. Se añadió `mama_curva` al estado con los cambios y el motivo. Respaldo en `build/backup_pre_curva_pecho_20261230/` (5 archivos).
- **Cadena:** `trazo_laboratorio_acciones.py aplicar` → **RC0, TERMINADO_OK, 237,47 s**; recetas 0,11; informe 0,22; review 0,29; jiggle_ligero 15,49; orbitas 70,62; jiggle_periodico 11,57; animacion_giratoria 95,28. Manifiesto con estado `b912c57a…`, 92 claves, GLB OK y 3 accesorios faciales atados. Candidato BLEND SHA `671c1615…74ee0`, GLB `614d79d8…880d64`, render frontal `d4c28f76…e9473` (02:34:40); órbitas 02:35:24–02:36:14; animación 02:38:01. Perfil sagital final verificado de nuevo sobre el candidato: polo inferior en 1,10 m -0,2188 (base -0,2200), 1,12 m -0,2305 (base -0,2274), 1,16–1,24 m dentro de ±4 mm.
- **Revisión visual final:** `turn_045`, `turn_090` y `turn_135` muestran el pecho con curva inferior continua y sin la esfera retraída del estado anterior; frontal sin artefactos. La animación/órbitas se regeneraron y los accesorios faciales siguen atados.
- **Protección para próximas fotos:** `tools/trazo_foto_perfil_completo.py` SHA `f5b6cf96…25b8c1` conserva `breast-trans-down` y `breast-volume-vert-down` en su valor actual cuando el estado tiene `mama_curva.version=2026-12-30`, para que el flujo de foto no rehaga la curva; las claves `retraer_polo_*` ya eran claves preservadas fuera de los 44 sliders y no las toca. El resto de claves mamarias sigue su curso normal.
- **Límites:** ajuste estético/exploratorio de la forma mamaria; no es validación anatómica ni estética final. T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se tocó la T3 canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
