# Reporte — 2026-12-26 — Límite seguro para distancia de busto

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — validación de rango de edición del cuerpo.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «la distancia de busto tiene que tener un límite antes de generar una deformación imposible». Se restringe sólo `breast-dist-decr` a[0,1],dominio nativo previsto;demás controles conservan margen amplio. Se retira el−.21 actual extrayéndolo al límite inferior0.
- **Entrega verificable:** UI size_min/max especial idx13;Blender rango seguro para shape key nativo y validación específica;estado actual backed up y reaplicado con distancia0;build/selftest/prueba visual nativa si CUA;docs. 
- **Prueba de aceptación:** LD-1 UI/limits;LD-2 Blender;LD-3 estado corregido/reaplicado y artefactos;LD-4 build/test nativo;LD-5 docs. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir final,ver el slider de distancia;no modificar otros valores.
- **Método de medición de precisión:** rango del control nativo diseñado;no es validación antropométrica.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5;fallo si slider permite salir o estado queda fuera.
- **Herramientas reutilizadas:** screens_modules.c,blender_t3_editor_apply.py,despachador,jiggle,backup.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`DISTANCIA_BUSTO_RESTRINGIDA_0..1 / ESTADO_CORREGIDO_Y_REAPLICADO`

## Verificación
- [x] LD-1:`screens_modules.c` SHA`42b88a41562bab0623bba24f9416fc4f3354bf1c9345b1211fbe1059c886d7f4`:size_is_breast_distance(idx13),size_min=0.0,size_max=1.0 sólo para`breast-dist-decr`;demás morphs conservan−3…+3. size_load_state sólo acepta guardado si está dentro de rango seguro. También está en editor Tamaño pues comparten size_slider. 
- [x] LD-2:`tools/blender_t3_editor_apply.py`:BREAST_DISTANCE_KEY rango seguro0..1;asigna slider_min/max nativos especiales antes de dosis;rechaza con `BREAST_DISTANCE_OUT_OF_SAFE_RANGE` si state fuera. Define frontera explícita antes de extrapolar;no se afirma que otros controles estén en rango clínico.
- [x] LD-3:estado usuario previo29dc13ed… con breast-dist-decr**−.21** (extrapolación negativa) y otras dosis extremas breast-point3.0,breast_scale3.0,torso.542. Backup nuevo`build/backup_pre_limite_distancia_busto_20261226/`139archivos SHA`d9420ad8…be3`. Cambiado SÓLO`breast-dist-decr`−.21→**0.0**,límite inferior permitido;guardado estado`6bf8be660945b95234f04bcbb670dbd27453b2885fe42829f3646c1665103b88`;metadato limite_distancia_busto documenta. Aplicado por despachador real:salida0,laboratorioTERMINADO_OK incl.jiggle,53.91s. Nuevo blend`a170525fe95efdbabf8c00fb854ea37c3fff6c2684d989816634af8767f4fed7`,render`8e1d85ec0b9f18c833b3381296cbc1ee74dc3b2769c0048aef37d589d4e162d1`,jiggle sincronizado6bf…,GLBreimportOK[86,2,2,2]. Evidencia render copia`docs/media/3d/candidates/t3_editor_state/20261226_distancia_busto_corregida0.png` SHA`8e1d85ec…62d1`.
- [x] LD-4:binario final`da6851146b3193ee57d74ca8c894c27b19d30ef55b5473976f6ff155aa0c2a9c`,buildrc0,selftestOK. Prueba nativa abierta con ventana ampliada,clic Módulos→Resultado,captura`docs/media/ui/20261226_distancia_busto_limite_0.png` SHA`e946d3fb…412a`:slider Busto·distancia aparece**0.00** con botón extremo izquierdo de pista;otros sliders siguen amplios. App final abierta en Resultado. No se pulsó Guardar en prueba. Límite: rango0…1 es dominio nativo previsto,no certificado clínico;dosis extremas actuales restantes(proyección3.0,escala busto3.0) siguen siendo extrapolaciones fuertes y podrían también producir deformación no natural: no se tocaron porque usuario pidió límite para distancia;se recomienda reducirlas. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:**`LIMITE_DISTANCIA_BUSTO_0..1_EN_UI_Y_BLENDER / EXTRAPOLACION_NEGATIVA_RETIRADA`.
- **Logrado:**control de distancia acotado en ambos lados,rango y UI verificados,valor actual corregido a0 y candidato/jiggle regenerados. No se modificó ningún otro valor.

## Registro de alcance
- `PRODUCTO`: límite de dosis para distancia entre senos;no cambia otros controles.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
