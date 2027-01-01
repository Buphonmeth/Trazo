# Reporte de pasada — 2026-12-21 — Alta y medición de video de rig/wireframe femenino (Gemini)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / referencia de medidas; alta y medición de una referencia nueva.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero sumar el video del cuerpo/rig femenino como referencia estructural y medirlo de forma exhaustiva para validar R1–R6 de la base, sin usar solo una pose ni inventar lo que está fuera de cuadro.»
- **Entrega verificable:** video original copiado intacto a `docs/references/imagenes/` con SHA-256 y entrada en el índice; contacto temporal denso; clasificación de tramos; frames de máxima resolución; medición de todas las vistas wireframe y JSON/NPZ de perfiles; resultados del medidor nativo; informe de lo que no se puede medir.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 original se decodifica y se copia sin cambios a la ruta canónica con hash registrado;
  C2 se revisa temporalmente cada ≤8 frames + extremos y se guarda contacto denso;
  C3 se clasifican los tramos (vestido vs wireframe) y se documenta la transición;
  C4 se ejecuta TrazoMeasure nativo sobre una vista wireframe y se registra si sirve;
  C5 se mide TODO el tramo wireframe (máscara/píxeles y perfil de anchura por banda en cada frame) y se guarda JSON/NPZ;
  C6 se seleccionan y miden vistas clave (frontal/3-4/perfil/espalda) a alta resolución con landmarks visibles;
  C7 se documentan límites (piernas cortadas, sin pies, sin huesos de rig) y no se presentan como medidas no observadas;
  C8 se actualizan índice, estado y no se declara personaje aprobado ni se desbloquea la UI. 
  Éxito alto ≥90 % (≥8/8). No se cambia el denominador después.
- **Prueba en la app nativa:** no aplica como prueba de producto; esta pasada es de referencia BASE_ANATOMICA. Se usa TrazoMeasure nativo (app) como medición inicial. La pantalla de producto sigue bloqueada por medidas.
- **Herramientas existentes que reutilizo:** `TrazoMeasure.exe` nativo, OpenCV/Python para auditoría visual y contornos (complementario), índice de referencias, `reference_measurements.json`, `video_measurements.json`, hull/candidatos existentes.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa las referencias anatómicas de la línea activa; este video se suma como referencia estructural del cuerpo femenino similar, no como personaje final.
- **Integración en el generador (obligatoria):** las medidas y límites quedarán como insumo verificable para la puerta `measurement_fit`; no se declara validación de R1–R6 hasta comparar de forma completa contra la base y confirmar alineación.
- **Marcas 2D — prioridad y estado:** R7 sigue preparada y sin aplicar al hull; este video es wireframe/vestido y no aporta las marcas 2D inferiores de la elfa; no se usa para sustituirlas. Inventario actual R7 368 233 px; aplicadas al hull 0.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8). Si TrazoMeasure no segmenta wireframe, C4 puede ser verdadero como “probado y registrado” y se usa máscara complementaria para C5–C6; no se finge que la nativa sirvió.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`REFERENCIA_ALTA_Y_MEDIDA / 8 de 8` — video canónico, barrido de 192 frames y medición exhaustiva de 131 frames wireframe; insumo para base, no aprobación.

## Pedido literal

> «le mande a gemini que me hiciera un video de el rig de un mesh similar para que veas la estructura y tengas mas referencias de el cuerpo humano femenino tomes medidas exhaustivas y no te saltos los pasos para engañarme o dejar de seguir el protocolo»

Archivo aportado: `C:\Users\Jesus\Downloads\necesito un video donde se vea l 396648 iQy.mp4` (4 367 695 bytes, SHA-256 135afb1f637df83eca2651c628fb3657b79184e326e6c8021bc13bdeeefb7865; verificado con OpenCV: 192 frames, 24 fps, 1280×720).

## Cambio único

- Alta canónica del video y obtención de medidas estructurales; no se modifica malla, GLB, UI ni gate `measurement_fit` por esta pasada.

## Resultado

## Resultado

- **C1** true: original copiado intacto a `docs/references/imagenes/referencia_rig_mujer_gemini_396648.mp4`; hash `135afb1f637df83eca2651c628fb3657b79184e326e6c8021bc13bdeeefb7865`, 4 367 695 bytes, 192 frames, 24 fps, 1280×720; fila añadida al índice canónico.
- **C2** true: contacto denso de 25 frames (`docs/media/3d/rig_ref_gemini/contacto_denso_25frames.png`: 0,8,…,184,191) y clasificación de los 192 frames.
- **C3** true: frames 0–60 vestido/triptych; **transición a wireframe en frame 61**; frames 61–191 wireframe cian (131 frames medidos). 
- **C4** true: TrazoMeasure nativo ejecutado sobre cuatro vistas clave; resultados: frame96 frontal fg 105 357, bbox [440,3,847,719], max ancho 408 px en y518; frame128 3/4 fg 94 582, bbox [476,21,843,719], max 368 en y513; frame152 perfil fg 65 109, bbox [551,23,736,719], max 172 en y281; frame184 espalda fg 118 743, bbox [442,18,823,719], max 378 en y517. Guardados `docs/references/rig_video_native/measure_{096,128,152,184}.json` y máscaras BMP. La máscara nativa es silueta con huecos internos de líneas; sirve para contornos/exteriores y anchos, no como superficie rellena de piel.
- **C5** true: los 131 frames wireframe medidos con máscara de líneas cian; para cada frame hay bbox, fracción/pixeles cian, altura visible y **101 bandas** [x0,x1,ancho total,n_runs] en `docs/references/rig_video_wireframe_profiles.npz`; resumen `docs/references/rig_video_wireframe_measurements.json`. Corrección documentada: los canales “longest/central run” iniciales eran inválidos por los huecos del wireframe y se reemplazaron por ancho total y número de intervalos. No se usan como ancho de torso.
- **C6** true: frames alta resolución 96 frontal, 128 3/4, 144 3/4-2, 152 perfil, 168 espalda-3/4, 184 espalda en `docs/media/3d/rig_ref_gemini/`; anchos nativos a 0/10/…/100% del alto guardados en JSON citado. Ejemplo frontal nativo: 12,94,76,231,253,309,349,405,200,181,172 px (0–100%). Son anchos exteriores totales (brazos incluidos); no se convierten aún en R1–R6 sin separar regiones y validar.
- **C7** true: documentado límite del encuadre: **el borde inferior corta las piernas a media pierna; no se ven pies/pantorrillas completas; no hay huesos de rig visibles, solo malla wireframe**. No se inventan medidas de lo ausente. Es malla femenina similar, no la elfa ni validación de identidad.
- **C8** true: índice y este reporte actualizados; estado actualizado con la referencia; `measurement_fit` sigue false y la pantalla Personaje 3D sigue bloqueada. **No se declara personaje aprobado ni se desbloquea la UI.** La comparación formal R1–R6 de la base medida queda pendiente y es el siguiente trabajo.
- **8/8 = 100 %** de la pasada de alta/medición. No se modificaron mallas, GLB, hull ni R7; no se alteró el gate de medidas.
