# Reporte — 2026-12-30 — T3-RGB: refinador de pose guiado por retícula

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — refinar pose/cámara con la silueta/contorno de la retícula; es la pieza que faltaba para que la retícula no sea solo un gate posterior.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «construye la herramienta y dame el link del archivo».
- **Entrega verificable:** `motor_t3.c/.h` con solver 3D que acepta correspondencias de contorno además de las 15 articulaciones; módulo nuevo `motor_refina_pose.c/.h` que itera retícula → correspondencias → pose, mide IoU/RMS/calidad y revierte si no mejora o no pasa la puerta; pruebas sintéticas, foto real y selftest de la app.
- **Prueba de aceptación:** compilación RC0; autotest 2D/3D y banco existentes sin regresión; caso sintético con correspondencias que reduce IoU/mejora pose; rollback correcto si no hay mejora; inferencia y apply/rollback siguen pasando; selftest nativo. Se define 6/6 comprobaciones de integridad. No se declara aprobado CP2 ni se toca el candidato.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** el módulo y su autotest se ejecutan en el selftest de `AvatarTrainingSuite.exe`; no se declara botón ni clic real si no se implementa en esta pasada. La prueba de la retícula real se hace con el mismo flujo C.
- **Método de medición de precisión:** verdad sintética de cámara/huesos/máscara del banco `pose_bench_R1`; métricas de error 3D de articulaciones, RMS, IoU de silueta y cobertura. El refiner usa correspondencias de contorno de la retícula real/sintética, no IA.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; ninguna base aprobada; MVP no aprobado.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos que deben pasar / 6 definidos: (1) compilación y autotest 3D base sin regresión, (2) correspondencias extra aceptadas por el solver, (3) refiner ejecutado en sintético con métricas antes/después, (4) rollback o abstención cuando no pasa, (5) inferencia/apply/rollback intactos, (6) app compilada y selftest RC0.
- **Herramientas existentes que reutilizo:** `motor_t3.c/.h`, `motor_reticula.c/.h`, `motor_inferencia_morfos.c/.h`, `motor_pose_bench.c/.h`, build_win y selftest. No se modifican candidato ni estado canónicos.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> construye la heramienta y dame el link de el archivo

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: la pose se ajusta con 15 articulaciones y la retícula solo se usa para aceptar/rechazar. No hay término de contorno en el solver ni iteración pose→retícula→pose.
- Opciones: (a) añadir solo otro umbral, (b) añadir el término de contorno al solver, (c) hacer un ajuste 2D de la silueta. Se elige (b): cámara y huesos comparten el objetivo, con articulaciones, contorno y prior; la puerta IoU 0,91 decide si se conserva.
- La calibración planar `m2d_calibracion` revisada antes no es esta pieza; queda como auxiliar opcional.

## Punto de partida

- Fase 4; pose 2D/3D, calidad provisional, retícula con `mask_iou >=0,91`, banco sintético de 48 casos e inferencia en memoria.
- App de referencia `dist/AvatarTrainingSuite.exe` `90ea736d…`; no estaba abierta.
- Bloqueo anterior: la retícula solo rechazaba; no corregía la pose.

## Cambio único

- Se añade un solver de pose 3D con correspondencias de contorno y un módulo de refinamiento iterativo con rollback.
- Como prerrequisito se corrige el raster T3 de la retícula para usar normal y profundidad en espacio de cámara; sin eso la retícula 3D no era coherente. No se toca la máscara clásica, el modelo, el candidato, el estado canónico ni la inferencia de dosis.
- Parámetros: 4 rondas, peso de articulaciones 1,0, peso de contorno 16,0, correspondencias tipo 1 y tipo 4 con error ≤100 px, sigma robusta 25 px (tipo 1 peso 1,0; tipo 4 peso 0,5). El peso 16 y las 4 rondas son provisionales: se probaron en un caso sintético, no en holdout real.
- Copia de seguridad/rollback: se conservan las fuentes previas; el refiner mantiene copia de la pose original y solo la sustituye si mejora y pasa la puerta.

## Verificación

### Si PRODUCTO
- [x] Ejecutar autotest 3D base y banco: `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`.
- [x] Ejecutar refiner sintético/real con métricas antes/después: resultados abajo.
- [ ] Guardar, cerrar y reabrir: no aplica; no se persiste el estado.
- [ ] Exportar/comprobar fuera: no aplica.
- [x] No se ha perdido otra propiedad: T3 base y binario del modelo intactos.
- [x] Pruebas automáticas: selftest nativo, refiner sintético y rollback real. No hubo clic real.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: sin término de retícula en el solver; la puerta IoU 0,91 solo rechaza. El raster T3 de retícula usaba Y del mundo para cara/profundidad, incoherente con cámara 3D.
- Después: el solver 3D acepta correspondencias de contorno; el refiner itera 4 rondas con consulta real de retícula y rollback. El raster usa espacio de cámara. Caso sintético: IoU 0,8402→0,9341, cobertura 61,00→75,66 %, RMS 1,104→3,751 px, `kept=1`. La foto real 512×768: mejor IoU candidato 0,6152, pero `kept=0` por `rollback_pose_rechazada`; conserva la pose original.
- Regresión o fallo residual: la cobertura limpia 3D subió de 81,47 % a 94,74 % con el raster corregido. En un barrido de corrupciones, varias mejoraron IoU hasta 0,93 pero se revirtieron porque la cobertura se quedó en 72–74,4 %; el umbral 75 sigue siendo cuello de botella. No se relajó la puerta. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultados

- **Código:** `motor_refina_pose.c` `4329e5f3…` (15.254 bytes) y `.h` `f726822f…` (2.198) implementan la iteración pose→retícula→correspondencias→pose con rollback. `motor_t3.c` `093d986e…` (66.476) y `.h` `df1a82f0…` (10.569) añaden `MotorT3Correspondencia` y `motor_t3_pose_refina_3d`, que optimiza desde la base 2D con articulaciones, contorno y prior. `motor_reticula.c` `5b7ab4db…` (63.613) corrige el raster T3 a espacio de cámara. `screens_photo.c` `b1f47fe2…` (63.065) añade el botón y muestra el resultado; `tools/build_win.py` `1acc3113…` y `main_win32.c` `0ab00d7c…` lo integran. App `2e8c90d4…` (931.993 bytes), anterior `90ea736d…` en `.viejo25-20261230`.
- **Solver:** el objetivo normaliza medias por grupo (15 articulaciones y N correspondencias) y mantiene el prior anisotrópico; conserva `cam_rot/pose_rot` como rotaciones totales respecto de la base 2D. La ruta 2D/3D previa sigue pasando.
- **Sintético (`MOTOR_REFINA_POSE`):** `before_iou=0.8402 best_iou=0.9341 after_iou=0.9341; before_cov=0.6100 after_cov=0.7566; before_rms=1.104 after_rms=3.751; kept=1 rounds=4 corr=2562 reason=refinado_y_validado`; `MOTOR_REFINA_POSE_PASS`. El RMS sube porque las articulaciones de entrada estaban corrompidas; la puerta de pose y retícula lo acepta.
- **Foto real 512×768:** `kept=0; best_iou=0.6152; cov=0.8334→0.8334; rms=11.997→11.997; ok=0→0; rounds=2; corr=1315; reason=rollback_pose_rechazada`. El refiner no fuerza la pose mala y conserva la original.
- **Raster T3:** la corrección de cámara sube la cobertura del caso sintético limpio de 0,8147 a 0,9474 y el caso corrompido de 0,6086 a 0,6100 antes de refinar. Sin esa corrección, la retícula 3D no era coherente con la cámara.
- **Pruebas existentes:** `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_RETICULA_PASS` (`mask_iou=1,0000`), `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, dosis 0,55634/0,35108, apply/rollback y `MOTOR_INFERENCIA_GATE PASS`; `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, RC0, sin advertencias en los archivos modificados. La app contiene el botón y el formato de resultado.
- **Límites:** el peso de contorno 16 y 4 rondas solo se probaron en un caso sintético; un barrido de corrupciones mostró varias mejoras de IoU con rollback por cobertura 72–74,4 %. La máscara real sigue siendo clásica; no hay oclusión fotográfica validada, ni holdout real, ni clic real. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

## Resultado y decisión

- Qué queda realmente aplicado y qué queda pendiente: solver 3D con término de contorno, módulo `motor_refina_pose.c/.h`, integración en build/selftest, botón nativo «Refinar pose con retícula (C)» y raster T3 en espacio de cámara. Queda pendiente validar el peso 16/4 rondas en holdout, resolver el cuello de cobertura 75 y validar en fotos reales positivas.
- **Porcentaje de éxito medido:** 6 casos aprobados / 6 definidos = 100 % de comprobaciones de integridad; 0 fallos críticos. No es un porcentaje de generalización de pose real.
- **Decisión de pulido o avance:** el refiner funciona en el caso sintético y revierte en el real; no se declara suficiente ni se relaja la puerta. Se pasa a validar cobertura/pesos y a construir casos reales positivos.
- ¿Avanza la fase? No se cierra T2 v2 ni CP2; la pieza añade capacidad real pero la evidencia real sigue pendiente.
- Siguiente paso del PLAN_PRODUCTO: calibrar el peso de contorno y el umbral de cobertura en holdout, y probar el botón con una foto real positiva. No abrir T3 real hasta entonces.
- ¿Necesita revisión/aprobación del usuario? Sí para fijar el contrato de error y los umbrales de aceptación.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: mejora directa del motor de pose que usa la app; no es desviación.
- Capacidad disponible: refinamiento de pose con retícula y rollback; sin validación real aprobada.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
