# Reporte — 2026-12-27 — Contraste con render RGBA real de propuestas Pareto

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — cotejo 3D↔2D del motor de proporciones; contraste visual/alfa experimental, no se abre T4 ni se declara producto terminado.
- **Fase del PLAN_PRODUCTO:** `3` — motor de proporciones y variante editable en desarrollo.
- **Historia de usuario / objetivo anatómico:** usuario dice «continua con el proceso» tras la campaña corregida. El siguiente paso registrado es contrastar un subconjunto representativo del frente mediante render RGB/alfa real y las referencias privadas existentes, sin volver a aplicar dosis ni medir de nuevo la foto.
- **Entrega verificable:** nuevo renderizador local headless que carga la copia aplicada sin guardar, fija en memoria dosis de inicio y propuestas representativas y produce PNG RGB/RGBA reales en frente y lateral; nuevo analizador de alfa y registro JSON con métricas de borde/anchuras frente a máscaras privadas, cámara registrada, artefactos y hashes. Capturas y hojas sólo en `build/.../privadas` o build de trabajo, nunca en docs público.
- **Prueba de aceptación técnica:** (1) Blender5.3 termina RC0; (2) renderiza inicio+subconjunto no vacío de propuestas, dos vistas RGBA con canal alfa real y RGB guardado; (3) SHA del blend aplicado y estado no cambian y no hay guardado; (4) el borde alfa se mide y compara con la geometría visible real y con la máscara lateral privada existente; (5) se informa exactamente la calibración de cámara y los límites de vista/pose; (6) no se aplica ninguna dosis y no se declara aprobación estética o anatómica. La aceptación es de completitud técnica, no un veredicto booleano de calidad.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se modifica la app ni se afirma clic CUA. Es render headless del candidato experimental, núcleo externo en desarrollo; la suficiencia nativa sigue pendiente y no se contabiliza.
- **Método de medición de precisión:** cámara ortográfica explícita derivada de las escalas registradas (lateral611.669px/m, 426×720; frontal447.42254517px/m, 512×768), película transparente y alfa real del render. Se analiza el contorno de la malla visible renderizada; referencia lateral privada `lateral_izquierdo_mask_fg.png` y frontal foreground/torso existentes, sin nueva IA ni segmentación. El alfa del render es verdad de silueta del propio render, no anatomía. RGB se conserva privado para revisión visual de artefactos.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se cambia esta condición por obtener un render.
- **Porcentaje esperado y casos definidos antes de probar:** 6/6 controles técnicos listados; no define porcentaje de realismo ni exactitud anatómica. Subconjunto inicial declarado: inicio, `624` (extremo lateral), `709` (intermedio que mejora ambos train/holdout), `718` (extremo frontal). Si la prueba técnica falla por cámara, se registra y corrige el script, no se reinterpreta como éxito clínico.
- **Herramientas existentes que reutilizo:** `blender_t3_turnaround.py` como referencia de ajustes Cycles/luces, `blender_t3_editor_apply.py`/`blender_t3_validar_pareto.py` para lectura de claves y evaluación, `CAMPANA_PARETO_MALLA_REAL_ULTIMA.json`, `AJUSTE_GEOMETRICO_APP_ULTIMO.json`, máscaras privadas existentes. No se sobreescriben originales ni render entregados.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. Usa activo T3 experimental y referencias privadas ya medidas; no hay copia de textura ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras ejecutar `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / CONTRASTE_RENDER_PRIVADO / PROPUESTAS_NO_APLICADAS`

## Punto de partida y límites declarados antes de renderizar
- La campaña corregida ya validó vértices y métricas frente a evaluación Blender real; esta pasada da el contraste siguiente: representación RGB/alfa producida por el motor de render y lectura de la máscara resultante.
- El render frontal de la malla completa incluye brazos, pelo/auxiliares y contexto; el objetivo frontal regional histórico se midió sobre una malla de torso puro. No se fingirá que la anchura total del alfa equivale al relieve mamario regional. Se comparará geometría renderizada contra alfa y se publicará el límite de la vista frontal.
- El lateral ortográfico alineado a la calibración sí permite borde anterior de silueta; el alfa renderizado incluye la malla visible que Blender dibuja. Puede haber antialias, luces, oclusiones o piezas auxiliares. No se corrige el contorno de referencia a mano para forzar coincidencia.
- El subconjunto se elige por posición en el frente ya calculado, no por una nueva verdad. No se modifica ni se aplica ninguna dosis al estado o a la app.

## Registro de alcance
- `PRODUCTO` en desarrollo: verificación de render del candidato experimental. No sustituye prueba nativa, no desbloquea medidas de base, no cambia R1–R6/R7 ni `measurement_fit`.

## Ejecución del render
- Nuevo `tools/blender_t3_render_contraste_pareto.py` SHA-256 final `cc99fc9f47d875c7aff958be489f0529f68800270cc842bd69278dc1c32c81a1`. Blender5.3 headless RC0 sobre la copia aplicada SHA`6246ee2c…d82c`, sin guardar, `CYCLES CPU`8muestras, película transparente, PNG RGBA8bits. Se renderizaron **inicio,624,709,718**, cada uno frente512×768 y lateral426×720. Salida privada `build/render_contraste_pareto_20261227/privadas/`; manifiesto `RENDER_PARETO_MANIFEST.json` SHA-256 `d49ba282e8acb1b6bdcd658e25b55388061867da472bdb2224444ff202dbe578`.
- Cada caso produjo cuatro PNG: RGB/RGBA completo de frente y lateral, más dos máscaras diagnósticas de **torso puro** renderizadas como malla independiente a partir de los vértices reales visibles y los3844triángulos de torso del atlas. Las máscaras de torso son diagnóstico derivado, no un activo nuevo ni un render completo; los RGB completos son el render real del candidato. No se copió ningún PNG privado a docs público. Hojas privadas de revisión: `hoja_contraste_privada.png` SHA`07f96ad6bf1507a784f5c061df3abd38a142fb062a5f1b9c2e37ab8e4fc122bf`; `hoja_torso_matte_privada.png` SHA`9e1b480a6b070df97693e128e41e28a4960a494a4ef0d1bf7e31c6c83ba74ce0`.
- Blend y estado no cambiaron: SHA actuales `6246ee2c…d82c` y `8c2a3dba…14bec`; registro `dosis_aplicadas_al_estado=false`. El render se hizo en memoria con los sliders mamarios fijados por caso; no se escribió ningún `.blend` ni estado.
- **Calibración de cámara:** frente `zc=0.9642580097967036m`, escala447.42254517px/m, `px=256+s·x`, `py=384−s·(z−zc)`. Lateral con cámara en Xnegativo y derecha de imagen−Y: `ycentro=−0.05079217681458438m`, `zc=1.0324892384606705m`, escala611.669px/m, `px=181.932−611.669·y`, `py=360−s·(z−zc)`. Se corrigieron durante la puesta a punto dos signos de la cámara (centro Z y ancla horizontal; `MallaT3.raw_contour` devuelve−y) antes de los PNG y métricas finales. El manifiesto final contiene las fórmulas usadas; los renders previos fueron sobrescritos por los corregidos.

## Lectura alfa cuantitativa
- Nuevo `tools/trazo_analizar_render_pareto.py` SHA-256 `3fd5cd2c7c4b62b89b36b05ba525138fff661b359c6dfe5a66b2f532591cdb71`; `py_compile` OK, ejecución RC0. Resultado `build/render_contraste_pareto_20261227/ANALISIS_RENDER_PARETO.json` SHA-256 `d19de5b32669260a5e9785542edbe2fbfac955b5a4feba780c0914a43a074060`. Comprueba SHA de cada PNG contra el manifiesto. El alfa completo es no trivial (9niveles de cobertura, RGB con señal) y las8vistas completas se revisaron privadamente: no se observó colapso o pinzamiento grueso; es inspección cualitativa limitada.
- **Diferencias de píxel físico del render frente a geometría:** con borde subpíxel por cobertura antialias, para las filas interiores238–312 del lateral (38de41), el alfa del torso reproduce el raster geométrico con RMSE máximo **0.5140px**. En frontal, el relieve de anchura subpíxel reproduce la geometría con RMSE máximo **0.5353px**. Las filas314–318 son el corte del matte de torso puro y se conservan aparte; no se ocultan. Esta comprobación demuestra que cámara, alfa y rasterización son coherentes; no valida anatomía.
- **Métricas del render real (torso puro, cobertura subpíxel):**

| id | RMSE lateral, filas interiores | RMSE relieve frontal | Diferencia vs geometría lateral | Diferencia vs geometría frontal |
|---:|---:|---:|---:|---:|
| inicio | 19.9926px | 14.6848px | 0.4564px | 0.4377px |
| 624 | 3.5547px | 15.1789px | 0.5140px | 0.5353px |
| 709 | 3.7588px | 14.5528px | 0.4150px | 0.4286px |
| 718 | 4.6005px | 13.2845px | 0.4353px | 0.4421px |

- **El render confirma el compromiso del frente:** `624` baja mucho lateral pero empeora el relieve frontal; `718` mejora el frontal y baja lateral; `709` es intermedio y mejora ambos. Las cifras de alfa difieren unas centésimas–décimas de las raster analíticas por cobertura antialias, no por cambio de geometría. Sigue sin haber un ganador único escogido.
- **Límite bloqueante de pose para el RGB completo:** el RGBA completo de la pose T3 de reposo (brazos abiertos/adelantados) no coincide con la pose de las referencias privadas. En lateral, el borde derecho del alfa completo contra la máscara foreground privada da RMSE **23.89px inicio,16.69px624,16.76px709,16.89px718**, frente a ~4px del torso aislado; además el brazo forma el borde externo en varias filas. En frontal, la anchura completa renderizada incluye brazos (media323.2px; rango268–374px) mientras el foreground de referencia mide~189.1px (rango188–190px), diferencia absoluta media134.15px; el torso puro de referencia ronda153px de media. No es una discrepancia de la mama ni un holdout independiente: demuestra que **pose/cámara general de la referencia sigue sin resolverse** y que una máscara completa no sirve para validar este recorte.
- **Decisión técnica:** la tubería de render real y la cámara ortográfica registrada funcionan y reproducen el relieve del frente; el RGB completo sirve para revisión de artefactos, no para puntuar forma. Antes de aplicar o validar anatómicamente faltan pose concordante/rig, cámara de referencia general, holdout independiente y revisión expertos/usuario. No se aplica ninguna dosis.

## Resultado
- **Completado:** render RGB/RGBA real privado de4casos×2vistas, máscaras de torso diagnósticas, manifiesto, análisis alfa y confirmación de compromiso frente a referencias existentes.
- **No completado:** coincidencia de pose/cámara general, validación anatómica, R1–R6/R7, aprobación estética, prueba nativa. `measurement_fit=false`; T3 NO APROBADO; R7 0/368233. No se toca modelo ni app.
- **Siguiente:** resolver pose/rig de T3 hacia la pose de la referencia (con landmarks ligados a articulaciones, sin deformar a ciegas) o utilizar una referencia con pose compatible; repetir sólo entonces el contraste de silueta completa y decidir si alguna propuesta merece prueba editable en copia reversible.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
