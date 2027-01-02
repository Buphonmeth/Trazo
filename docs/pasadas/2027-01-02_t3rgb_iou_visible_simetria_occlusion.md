# Reporte de pasada — 2027-01-02 — T3-RGB: IoU visible, lado oculto y simetría bilateral en el motor C

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB (motor C de foto); contrato de herramienta [`CONTRATO_HERRAMIENTA_T3_RGB_C.md`](../CONTRATO_HERRAMIENTA_T3_RGB_C.md) v1.3.
- **Fase del PLAN_PRODUCTO:** `4` — pose, inferencia/ajuste y comprobación externa.
- **Historia de usuario / objetivo:** el usuario aporta un cambio concreto para integrar en el motor C actual: detectar el lado oculto por la dirección de cámara, calcular un IoU solo de la parte visible (`mask_iou_vis`), aumentar el acoplamiento de simetría bilateral cuando hay un lado oculto para que la extremidad oculta herede la dosis del lado visible y no quede en 0, y exportar `mask_iou_vis`, `inferred_by_symmetry`, `occluded_side` y `sym_delta_max` sin romper firmas ni umbrales existentes.
- **Entrega verificable:** cambios en `motor_reticula.h/.c`, `motor_t3.h/.c` y `motor_inferencia_morfos.h/.c`; campos nuevos en las estructuras y en los JSON de propuesta/resumen; binarios recompilados; sonda C con misma ruta que la app y pruebas de regresión.
- **Prueba de aceptación (definida antes de medir):** (1) compila con GCC sin errores; (2) `mask_iou`, `MOTOR_RETICULA_MIN_IOU`, cobertura, pose, IoU de entrada y demás umbrales/firmas existentes quedan intactos; (3) la detección de lado oculto responde a `cam_forward` con el umbral 0,35; (4) `mask_iou_vis` se calcula excluyendo el lado oculto y coincide con `mask_iou` cuando no hay lado oculto; (5) el acoplamiento de simetría se refuerza con lado oculto y se informa `sym_delta_max`; (6) los 4 campos nuevos salen en el JSON; (7) selftest y test_core pasan; (8) app recompilada; (9) el modelo, manifiesto, registro y candidato no se tocan. **9/9.**
- **Prueba en la app nativa:** se recompila la app y se ejecuta su selftest; no se hace clic físico de GUI en esta pasada (se declara pendiente).
- **Método de medición:** sonda C que replica `screens_photo.c` (pose 3D, retícula, registro v3, rama fina y `apply_validate`), con GCC directo. No se ejecutó Python. La medición de IoU se hace sobre la máscara observada y la silueta T3 del mismo ancho/alto; `mask_iou` global se conserva y `mask_iou_vis` es diagnóstico nuevo.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados del contrato vigente; R7 0/368233; ninguna base aprobada. Esta pasada no cambia nada de eso.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **9/9**, umbral por defecto ≥90 % sin fallo crítico.
- **Herramientas existentes que reutilizo:** `motor_t3.c`, `motor_reticula.c`, `motor_inferencia_morfos.c`, `motor_refina_pose.c`, `motor_registro_reticula.c`, registro `assets/models/motor/reticula_modelo_registro.bin`, bin `assets/models/motor/t3_modelo_motor_v1.bin`, foto `build/time_huge_titis.bmp` y puntos `build/time_huge_titis_joints.txt`, sonda base `build/probe_inferencia_arm.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; es motor de inferencia sobre la foto de prueba ya usada en la línea T3-RGB.
- **Integración en el generador:** el motor C y su JSON de propuesta son el camino que consume la app de foto; no cambia el T3 oficial de vídeo ni T4.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` porque el usuario prohibió usar Python en esta pasada.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — motor C con IoU visible y simetría reforzada integrado y compilado; pendiente clic nativo y validación en pose perfil/3-4 real.

## Pedido literal del usuario

> Aquí tienes los cambios exactos, listos para integrar sobre tus archivos actuales sin romper ninguna firma ni umbral existente: [campos `mask_iou_vis`/`occluded_side`/`inferred_by_sym`, detección desde `cam_forward`, raster visible, acoplamiento de simetría y exportación de los 4 campos].

## Punto de partida

- `motor_reticula.c` no tenía `ret_dir_cam` ni `raster_t3_mask`: usaba `reticula_camara_forward`, `raster_t3` (culling frontal) y `motor_t3_render_silhouette` (z-buffer global) para `mask_iou`.
- El registro v3 indexa `view_mask` por nodo (13.380 nodos) con `anchor` al vértice kept; el parche propuesto asumía `reg->n_verts` y acceso directo por índice kept. Se adaptó a la estructura real.
- `MotorInferenciaMorfos` usa el nombre existente `reticle_mask_iou`, no `mask_iou`; se conserva y se añaden campos nuevos, sin renombrar nada.
- Hashes antes de editar: `motor_reticula.c C4DF1197…`, `motor_reticula.h DF836929…`, `motor_t3.c E8C101A7…`, `motor_t3.h 67448393…`, `motor_inferencia_morfos.c 0E75FC96…`, `motor_inferencia_morfos.h 3DB28C71…`; app `BD526709…`.
- Respaldo: `build/backup_simetria_vis_20270102/` con manifiesto y copia de app y fuentes.

## Cambio único

- Añadir al motor C: detección de lado oculto por `cam_forward` (umbral 0,35), `mask_iou_vis` diagnóstico, refuerzo del acoplamiento de simetría bilateral cuando hay lado oculto, `sym_delta_max`, y exportación de los campos nuevos.
- No se toca `mask_iou`, ni `MOTOR_RETICULA_MIN_IOU`, ni la cobertura/pose/IoU de entrada, ni las firmas existentes de las funciones; no se toca modelo, bin, manifiesto, registro, candidato ni el T3 de vídeo.
- Valores concretos: umbral de detección 0,35; con lado oculto el peso de simetría se duplica respecto al alpha actual (0,35→0,70 en fina; 0,15→0,30 en otras pasadas) y el piso pasa de 18,0 a 25,0. El parche proponía `sym_w = 25,0` como ejemplo; se aplica como refuerzo real (multiplicador + piso), no como reducción del acoplamiento.

## Verificación

- **Compilación C directa (sin Python):** GCC del toolchain del workspace compiló el motor y la sonda sin errores ni avisos en los archivos tocados. Log: `build/simetria_vis_test/build_probe.log`.
- **Regresión con el bin previo (pre-R2, `D6613423…`) y registro previo (`74C358CD…`):** se reproduce la línea anterior exactamente: base `mask_iou=0,846612`, `pose RMS=9,583162`, `quality=0,945995`, `depth=0,689213`, 128.875 px observados, 2.752 pares; vuelta 1 `status=1`, contorno `6,4039→5,9397 px (+7,248 %)`; `apply_validate` `0,846612→0,861506`; vuelta 2 `status=1`, contorno `6,1302→5,8000 px (+5,387 %)`; `apply_validate` `0,861506→0,869083`. Log: `build/simetria_vis_test/run_preR2.log`.
- **Bin actual (`9BA9C4E4…`) y registro actual (`44802A0A…`):** base `mask_iou=0,869083`, `mask_iou_vis=0,869083`, `occluded_side=0`, `inferred_by_sym=0`, `pose RMS=9,583162`; la pasada fina devuelve abstención motivada (`status=0`, `sin_mejora_suficiente`) porque el estado ya está ajustado. Log: `build/simetria_vis_test/run_current2.log`.
- **Detección de lado oculto (prueba sintética cambiando solo `cam_forward`):** `fx=+0,5 → occluded_side=32 (MRET_VIEW_DERECHA), inferred_by_sym=1`; `fx=-0,5 → occluded_side=16 (MRET_VIEW_IZQUIERDA), inferred_by_sym=1`; `fx=0 → occluded_side=0, inferred_by_sym=0` y `mask_iou_vis == mask_iou` (0,869083). Con exclusión (fx=±0,5) `mask_iou_vis` baja a 0,781984/0,785974 en el bin actual (0,764095/0,772180 en el pre-R2). Es una prueba de ruta, no una pose de perfil real: **pendiente medir `mask_iou_vis` en fotografías reales de perfil/3-4 con pose girada.**
- **Refuerzo de simetría:** en el bin pre-R2 `sym_delta_max` pasa de `0,247018` (sin refuerzo) a `0,174770` con `inferred_by_sym=1`, conservando `status=1`; en el bin actual pasa de `0,218750` a `0,155312` (aquí `status=0` por estar ya ajustado). En ambos casos se propaga `occluded_side=32`, `inferred_by_symmetry=1` y `mask_iou_vis=0,777000` (valor de prueba). Logs: `run_preR2.log`, `run_current2.log`.
- **JSON de propuesta:** `build/simetria_vis_test/preR2/propuesta_1/propuesta_morfos_c.json` contiene `reticle_mask_iou=0,846612`, `mask_iou_vis=0,846612`, `occluded_side=0`, `inferred_by_symmetry=0`, `sym_delta_max=0,247018`; `current2/propuesta_occ/…` contiene `reticle_mask_iou=0,869083`, `mask_iou_vis=0,777`, `occluded_side=32`, `inferred_by_symmetry=1`, `sym_delta_max=0,155312`. El JSON de retícula `correspondencias_c_resumen.json` incluye `mask_iou_vis`, `occluded_side` e `inferred_by_sym` y parsea correctamente.
- **Selftest de la app (compilado con GCC, `TRAZO_SELFTEST=1`):** RC=0, 54 fotogramas, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `selftest OK`. Log: `build/simetria_vis_test/selftest.log`.
- **test_core:** compilado y ejecutado con GCC; RC=0, `TODO OK`. Log: `build/simetria_vis_test/test_core.log`.
- **App recompilada e instalada:** `dist/AvatarTrainingSuite.exe` SHA-256 `E9270BB4ED65C616237DCA9DFF0FEF64B94EFFD5A904254CAA1CE34ADFFB21E5`, 1.091.972 bytes. **No se hizo clic físico de GUI**; la prueba nativa de pantalla sigue pendiente.
- **Activos protegidos sin cambio:** bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…`, blend fuente `D5E2787F…`.
- **Umbrales y firmas:** no se modificó `MOTOR_RETICULA_MIN_IOU` (0,91), cobertura (0,75), `MINF_POSE_RMS_LIMIT` (15), IoU de entrada (0,52/0,70/0,91), `MINF_MIN_PAIRS`, `alpha_depth`, ni las firmas existentes. `mask_iou` sigue siendo el único IoU que usan las puertas; `mask_iou_vis` es diagnóstico nuevo.

**Cumplimiento de la prueba de aceptación:** 9/9 de los casos definidos antes de probar. **No** se declara validada la herramienta ni la base: T3 sigue NO APROBADO, `measurement_fit=false`, R7 0/368233. No se ejecutó Python en esta pasada; `tools/check_scope.py` no se ejecutó por la prohibición vigente.

## Adaptación al código real

- El parche del usuario nombraba `ret_dir_cam`, `raster_t3_mask` y `reg->n_verts`; el código actual tiene `reticula_camara_forward`, `raster_t3`, `motor_t3_render_silhouette` y `reg->n_nodes`/`reg->anchor`. Se integró el mismo comportamiento adaptado a esas estructuras; se añadió `motor_t3_render_silhouette_ex` (omite triángulos) y la función existente conserva su firma y comportamiento.
- `occluded_side` usa los bits reales `RET_LEFT`/`RET_RIGHT`, expuestos como `MRET_VIEW_IZQUIERDA`/`MRET_VIEW_DERECHA`, compatibles con `view_mask` del registro.
- El parche proponía `sym_w = 25,0f` como ejemplo. En el motor real el peso es `alpha * diag_orig` (normalmente mucho mayor que 25); fijarlo a 25 habría *reducido* el acoplamiento. Se implementó como refuerzo real: alpha ×2 (0,35→0,70 en fina; 0,15→0,30 en otras) y piso 25,0 cuando `inferred_by_sym=1`.
- `inferred_by_symmetry` se informa como 1 solo si hay lado oculto **y** al menos un par `l-*`/`r-*` activo recibió el acoplamiento; en pasadas solo `measure-*` no se afirma una inferencia L/R que no ocurrió.

## Evidencia

- Respaldo: `build/backup_simetria_vis_20270102/BACKUP_MANIFEST.json`.
- Sonda: `build/probe_simetria_vis.c` (copia adaptada de `probe_inferencia_arm.c`), binario `build/simetria_vis_test/probe_simetria_vis.exe`.
- Salidas y logs: `build/simetria_vis_test/` (`run_preR2.log`, `run_current2.log`, `selftest.log`, `test_core.log`, `build_probe.log`, `build_selftest.log`, `build_app.log`, `propuesta_1`, `propuesta_occ`, `preR2`, `current2`).
- Fuentes nuevas: hashes completos en el commit; app `E9270BB4…`, `motor_reticula.c` `0A8DA9C7…`, `motor_reticula.h` `1C28DF61…`, `motor_t3.c` `7868B1EF…`, `motor_t3.h` `43E34051…`, `motor_inferencia_morfos.c` `ECCD77DA…`, `motor_inferencia_morfos.h` `FB8D54F8…`.

## Registro de alcance

- Capa PRODUCTO: mejora del motor C de inferencia de morphs en la rama T3-RGB.
- Activo reutilizable: campos y métricas diagnósticas en retícula/inferencia; JSON con procedencia.
- ¿Se abandonó alguna parte necesaria del flujo? No; no se cambian gates ni se promueve candidato.
