# Reporte de pasada — 2026-12-21 — Alta y medición del video Raphael en tres posiciones

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / referencia de medidas; alta y medición de referencia nueva.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero sumar el video Raphael de una figura femenina en tres posiciones como referencia adicional de forma, postura y proporciones; medirlo en local y distinguir qué información aporta de verdad y qué límites tiene.»
- **Entrega verificable:** MP4 original copiado intacto a `docs/references/imagenes/` con SHA-256 y entrada en índice; contacto temporal denso (28 muestras); clasificación de timeline y consistencia de paneles; frames máximos resolución; mediciones nativas TrazoMeasure en los paneles clave (triptych inicial y repeticiones de frente/perfil/espalda) con JSON/máscaras; resumen JSON; actualización del registro maestro de medidas y del estado; sin desbloquear puertas.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 archivo decodifica y copia intacta + hash + índice;
  C2 contacto denso y revisión temporal de todo el video (107 frames) con clasificación de triptych inicial/repeticiones/transiciones;
  C3 TrazoMeasure nativo ejecutado en los paneles clave (al menos 3 orientaciones);
  C4 mediciones de bbox/altura/ancho/foreground/bandas y repetición por orientación guardadas en JSON;
  C5 se miden/registran los límites: video generado/estilizado, triptych mutante, sin escala/profundidad/rig, tacones y ropa/pelo afectan la silueta;
  C6 registro maestro actualizado con el grupo nuevo y todos los hashes verificados;
  C7 protocolo/estado actualizados; register `measurement_fit` sigue false y UI bloqueada;
  C8 no se modifica malla/GLB/R7; no se presentan las cifras como validación R1–R6 ni patrón de medidas R1–R6.
  Éxito alto ≥90 % (8/8).
- **Método de medición de precisión:** nativo TrazoMeasure (BiRefNet) sobre cada panel recortado, registrando SHA de frame/máscara; medición repetida en los tres paneles de una misma orientación para estimar dispersión; panel consistency por diferencia de imagen/píxeles entre tercios; sin inventar 3D ni escala métrica. Se declara la naturaleza generada/estilizada.
- **Prueba en la app nativa:** no es pasada de producto; TrazoMeasure es el worker nativo ya usado por la app. Personaje 3D sigue bloqueado.
- **Herramientas existentes que reutilizo:** TrazoMeasure nativo, OpenCV/PIL para auditoría temporal, `tools/measure_rig_reference_video.py` como antecedente de barrido, `tools/audit_reference_measurements.py` y registro maestro.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Es una referencia visual nueva de cuerpo femenino estilizado; no reemplaza referencias de la elfa ni se declara identidad. Sirve como insumo adicional de forma/proporciones con límites.
- **Integración en el generador (obligatoria):** las medidas quedarán en el registro maestro para la corrección de base; no se usan para declarar R1–R6/R7 validados.
- **Marcas 2D — prioridad y estado:** no aporta las marcas 2D inferiores R7 de la elfa; R7 sigue 368 233 px inventariados y 0 aplicadas a la malla.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`REFERENCIA_RAPHAEL_ALTA_Y_MEDIDA / 8 de 8` — 107 frames auditados, 12 paneles nativos clave; insumo de forma estilizado, no validación R1–R6/R7.

## Pedido literal

> «@C:\Users\Jesus\Downloads\raphael-video-video-item-0.mp4 aqui está unvideo como referencia para aumentar la cantidad de informacion para el personaje tomado en tres prosiciones»

Archivo: `C:\Users\Jesus\Downloads\raphael-video-video-item-0.mp4` (849 415 bytes, SHA-256 `bb2cdb66f5b6992e7bd82babb12e025b5a5791da6447e5050e102709010e8fca`); OpenCV: 107 frames, 24 fps, 640×640, 4.458 s.

## Cambio único

- Alta canónica, auditoría temporal y medición de los paneles del video Raphael; no se modifica la malla ni la UI.

## Resultado

## Resultado

- **C1** true: MP4 original 849 415 bytes copiado intacto a `docs/references/imagenes/referencia_video_raphael_tresposiciones_bb2cdb66.mp4`; SHA-256 `bb2cdb66…`; 107 frames, 24 fps, 640×640, 4.458 s; fila y bullet añadidos al índice canónico.
- **C2** true: contacto denso de 28 muestras (`docs/media/3d/raphael_ref_video/contacto_denso_28muestras.png`); MAD entre tercios en **todos los 107 frames** guardada en `raphael_video_measurements.json` (inicio 29.929, fin 16.155, mín 15.038, máx 31.314): convergen de tres vistas distintas a orientaciones repetidas. Fases revisadas visualmente (triptych 0–36; frente 44–54; perfil 60–75; espalda 85–106; transiciones ±2 frames). La auto-clasificación por plantilla se descartó por confundir perfil/espalda; no se usó como verdad.
- **C3** true: TrazoMeasure nativo ejecutado en **12 paneles clave**: frame0 (0_front, 1_profile, 2_back) y los tres paneles de frame48 (front), 68 (profile), 88 (back). JSON/máscaras en `docs/references/raphael_video_native/`. Ejemplos frame0: frente fg 59 284, bbox 176×604; perfil fg 42 726, bbox 112×604; espalda fg 59 367, bbox 174×599.
- **C4** true: resumen JSON con foreground, bbox, ancho/alto, centroide, ancho máximo, 21 bandas y repetibilidad. Medias foreground: frente 59 336.667 (sd 275.294; CV 0.464 %), perfil 46 734 (sd 732.164; CV 1.567 %), espalda 55 089 (sd 445.215; CV 0.808 %). Bbox width CV: .706 %, 5.334 %, 10.317 % (la espalda varía más por brazos/pose). Alturas medias 604.0 / 605.0 / 603.333. Repetibilidad = variación del video, no error de malla.
- **C5** true: límites registrados: figura femenina estilizada/animada; no fotografía métrica ni escaneo; no escala/profundidad/rig/huesos; el video muta and no es giro limpio de una malla; contornos con ropa plateada, pelo azul, tacones y pose; no anatomía desnuda ni volumen real; los paneles de 48/68/88 son variaciones del video, no tres cámaras exactas.
- **C6** true: grupo `raphael_video_reference` añadido al registro maestro → **9 grupos, 37 archivos, 14 checks true**; hashes verificados; hash encadenado a `t4_measurement_validation_audit.json`, reconstruido manifiesto y comprobado `spec_evidence_hash_matches_gate_file`.
- **C7** true: estado/índice/informe actualizados; `measurement_fit` sigue **false**, bloquean `r7_marks` + `measurement_fit`, UI Personaje 3D bloqueada, T8 bloqueado.
- **C8** true: no se modificó malla, GLB, UI ni R7; 0 marcas aplicadas. No se presenta como validación R1–R6 ni como métrica calibrada.
- **Resultado 8/8 = 100 %** de la pasada de alta/medición. Siguiente trabajo real: usar las medidas para corregir la base y validar R1–R6/R7; no T8.
