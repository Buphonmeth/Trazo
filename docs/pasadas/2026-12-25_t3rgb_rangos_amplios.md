# Reporte — 2026-12-25 — Rangos de morphs muy amplios en UI y aplicador

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición de controles del cuerpo.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «corrige los límites porque está muy lejos de cualquier medida normal. Dale un margen muy amplio en todas las medidas». Se amplían los rangos de edición de todos los morphs, incluidos nativos, custom y escala global. No implica que los resultados sean anatómicamente válidos.
- **Entrega verificable:** UI permite−3…+3 para los43morphs;aplicador Blender asigna slider_min/max y valida−3…+3 en nativos y custom;escala global0.5…2.0 en ambos. Mantener el estado actual sin cambios. Build/selftest y prueba UI. 
- **Prueba de aceptación:** RG-1 UI rangos;RG-2 Blender rangos/validaciones;RG-3 rango global;RG-4 build/selftest y app real;RG-5 docs y aviso de extrapolación. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir binario final,observar sliders y valores actuales;no guardar cambios de prueba.
- **Método de medición de precisión:** no aplica precisión; cambio de cotas de control. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5;fallo si slider llega a valor y Blender lo rechaza/clampa. Avance:rangos exploratorios,no validación.
- **Herramientas reutilizadas:** screens_modules.c,blender_t3_editor_apply.py.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`RANGOS_AMPLIOS_APLICADOS / MORPHS -3..+3 / ESCALA GLOBAL 0.5..2.0`

## Verificación
- [x] RG-1:`screens_modules.c` SHA`pending`:todos los43morphs usan TRAZO_MORPH_UI_MIN=-3.0,MAX+3.0;size_is_signed ya no excluye nativos;size_load_state acepta valores amplios;notas UI actualizadas. Prueba nativa visual con binario final:valores actuales aparecen en nuevas posiciones de pista;clic dirigido sobre Busto escala independiente movió **0.63→1.65**,mostró «Slider local editado;pulsa Guardar cambio».No se guardó;captura `docs/media/ui/20261225_rangos_amplios_busto_1p65_prueba.png` SHA`9f2651bf…99db`. Instancia cerrada para descartar prueba y reabierta final con valores reales.
- [x] RG-2:`tools/blender_t3_editor_apply.py`:constantes TRAZO_MORPH_MIN=-3,MAX3;asigna slider_min/max de todos los shape keys nativos antes de asignar dosis;valida nativos y custom en[-3,3];custom scale/masked depth/forma huso creados con esos rangos y metadata. Prueba aislada en `build/prueba_rangos_amplios_state.json`→`prueba_rangos_amplios.blend/.glb` con `--samples1`,salida0. Solicitados/retained:morphs_unchanged_from_requested=True. Casos:trazo_breast_scale_v1=1.75 guardado;breast-dist-decr1.4;breast-point-decr−1.0;trazo_muslo_forma_huso_v1=2.0;trazo_thigh_depth_sin_cadera_lateral_v1=−1.5.21morphs cambiados;reopen86keys;GLBimportOK[86];metadata rangos custom[-3,3]. Es copia de prueba con deformación extrema;no es candidato principal.
- [x] RG-3:escala global UI y aplicador ampliadas de0.8–1.2 a **0.5–2.0**;prueba aislada GS=1.35 releída1.35000002 en armature/mesh world scale;extents world≈×1.35. size_load_state acepta rango. 
- [x] RG-4:buildrc0,binario final`c0c9b36ad1e11205e4ff225899f1d116c5fe667447fd7895fa578d600d7da0d3`,selftest **OK**. App final relanzada sobre estado real;no se guardó la edición1.65. Evidencia logs`build/prueba_rangos_amplios_blender.log`,manifiesto`build/prueba_rangos_amplios_apply.json`.
- [x] RG-5:estado modelo principal no modificado por pruebas;hash debe permanecer el estado guardado previo. Los rangos amplios son exploratorios:ir más allá de dosis de diseño0..1 extrapola linealmente morphs nativos/custom y puede producir deformaciones exageradas,autointersecciones, mal aspecto o fallos;no es precisión anatómica ni validación. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:** `RANGOS_EXPLORATORIOS_AMPLIOS_OPERATIVOS_EN_UI_Y_BLENDER`.
- **Logrado:** todos los morphs de−3a+3 y escala global0.5–2.0,demostrado con UI nativa a1.65 y Blender con valores negativos/>1 conservados al reabrir. Modelo principal intacto;extremos experimentales.

## Registro de alcance
- `PRODUCTO`: cotas de edición amplias exploratorias; no validación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
