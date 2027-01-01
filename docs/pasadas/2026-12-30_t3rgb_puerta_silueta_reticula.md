# Reporte — 2026-12-30 — T3-RGB: puerta de silueta de la retícula

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — usar la silueta de la retícula para rechazar poses/correspondencias que pasan RMS pero no representan el contorno real.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «pues ve construyendo eso»; continuación del banco sintético de pose.
- **Entrega verificable:** `MotorReticula` con `mask_iou` calculado en C comparando la máscara observada y la silueta T3 renderizada con z-buffer; `motor_reticula_quality_ok` exige cobertura >=75 % y IoU de máscara >=0,91; inferencia, aplicar y app heredan el rechazo; JSON de retícula y UI muestran el IoU.
- **Prueba de aceptación:** compilación RC0; banco sintético con umbral 0,91: en train acepta 24/24 limpios 2D y rechaza 12/12 corruptos; en holdout acepta 8/8 limpios 2D y rechaza 4/4 corruptos; retícula sintética y foto real se evalúan; casos reales se rechazan si IoU <0,91; selftest nativo. Se define 6/6 casos de integridad.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** selftest de `AvatarTrainingSuite.exe`; la app muestra ACEPTADO/RECHAZADO y cobertura; no se declara clic real ni persistencia.
- **Método de medición de precisión:** IoU de máscara observada frente a silueta geométrica T3 a la resolución de trabajo; umbral elegido sobre train del banco con verdad y comprobado en holdout; no es validación anatómica ni sustituye CP2.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado canónicos intactos.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6: (1) `mask_iou` se calcula en retícula sintética, (2) umbral 0,91 acepta limpios/rechaza corruptos en train, (3) holdout confirma, (4) foto real rechazada por IoU, (5) inferencia/apply heredan el rechazo, (6) app compila y selftest pasa. Sin fallo crítico.
- **Herramientas existentes que reutilizo:** `motor_t3_render_silhouette`, `MotorReticula`, `motor_reticula_quality_ok`, banco de pose, inferencia y app.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> pues ve construyendo eso

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: la puerta actual mira torso/RMS/profundidad y en el banco acepta 7/12 corruptos de train y 4/4 de holdout en 3D; la silueta no participa.
- Opciones: (a) bajar RMS a ciegas, (b) añadir IoU de máscara con umbral calibrado, (c) usar solo cobertura. Se elige (b), porque en el banco separa limpios/corruptos y no depende solo de la reproyección de juntas.
- El banco de pose (pasada anterior) es la fuente de verdad para fijar el umbral; no se usa la foto real para ajustarlo.

## Punto de partida

- Fase 4; pose/cámara 2D/3D, calidad provisional y banco sintético ya integrados.
- App de referencia `dist/AvatarTrainingSuite.exe` `41226ec9…`; banco con 48 casos en `docs/references/motor_proporciones/t3_rgb_v2/pose_bench_R1`.
- Bloqueo anterior: la cobertura del 75 % no impedía aceptar poses cuya silueta no coincidía.

## Cambio único

- Se añade el IoU observado/T3 a la retícula y se exige 0,91 en la puerta de calidad de retícula.
- No se toca el solver de pose, la máscara clásica ni el candidato/estado canónicos.
- Parámetros: IoU >=0,91, cobertura >=0,75 (ya existente), resolución de trabajo de la retícula; no se cambia a la foto real.
- Copia de seguridad/rollback: se conservan las fuentes y binario anteriores; no se modifica el estado del personaje.

## Verificación

### Si PRODUCTO
- [x] Ejecutar banco sintético y retícula sintética: banco 48/48, retícula sintética con IoU 1,0000.
- [x] Comprobar train/holdout con IoU 0,91: resultados abajo; sin calibrar con holdout.
- [ ] Guardar, cerrar y reabrir: no aplica; no se persiste estado.
- [ ] Exportar/comprobar fuera: no aplica.
- [x] No se ha perdido otra propiedad: T3 base y binario del modelo intactos.
- [x] Pruebas automáticas: banco, retícula, inferencia, apply/rollback y selftest nativo. No hubo clic real.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: puerta de retícula solo cobertura >=0,75; banco 3D acepta 7/12 corruptos train y 4/4 holdout.
- Después: `mask_iou` se calcula dentro de `motor_reticula_build` con silueta T3 z-buffer. Train: 2D limpios 24/24, corruptos 0/12; 3D limpios 23/24, corruptos 0/12. Holdout: 2D limpios 8/8, corruptos 0/4; 3D limpios 8/8, corruptos 0/4. Con la puerta actual de pose: 2D limpios 24/24 train y 8/8 holdout, 0 corruptos; 3D limpios 23/24 train y 7/8 holdout, 0 corruptos.
- Regresión o fallo residual: la retícula sintética conserva `mask_iou=1,0000` y `covered_ratio=0,9939`; el IoU no identifica correspondencias por sí solo ni corrige la pose. La foto real tiene IoU 0,5533/0,5496 y cobertura 87,75/83,34 %, por lo que la retícula se declara no apta; la inferencia sigue abstrayéndose por pose rechazada.

## Resultados

- **Código:** `motor_t3.c` `6e239b93…` (54.477) y `.h` `cd7e4b79…` (9.478) aportan la silueta z-buffer; `motor_reticula.c` `d79f25a5…` (62.606) y `.h` `981b1b6f…` (4.317) añaden `mask_iou` y la puerta 0,91; `motor_inferencia_morfos.c` `22b17388…` (33.298) y `.h` `9b0fd043…` (5.813) guardan `reticle_mask_iou`, heredan la abstención y la prueban; `screens_photo.c` `38c99523…` (58.373) muestra el IoU. App final `90ea736d…` (914.333 bytes), anterior `41226ec9…` en `.viejo24-20261230`.
- **Selección del corte:** sobre train, el máximo corrupto de `iou2` es 0,905872 y el mínimo limpio 0,922564; se fija 0,91 sin usar holdout para elegirlo. El holdout confirma 8/8 limpios y 0/4 corruptos en 2D.
- **Banco:** train 2D limpio 24/24, corrupto 0/12; holdout 2D limpio 8/8, corrupto 0/4. En 3D: train limpio 23/24, corrupto 0/12; holdout limpio 8/8, corrupto 0/4. Al añadir la puerta actual de pose: 2D 24/24 y 8/8 limpios con 0 corruptos; 3D 23/24 y 7/8 limpios con 0 corruptos.
- **Reticula sintética:** `MOTOR_RETICULA_OK ... covered_ratio=0.9939 mask_iou=1.0000`; `MOTOR_RETICULA_PASS`.
- **Inferencia:** `MOTOR_INFERENCIA_SIL_GATE status=0 reason=reticula_iou_silueta_bajo (0.500 < 0.910) result=PASS`; dosis 0,55634/0,35108, mejora 52,3 %, apply 1,791→0,826 y rollback `restored=1`; `MOTOR_INFERENCIA_MORFOS_PASS`.
- **Foto real 512×768:** 2D `coverage=0,8775`, `mask_iou=0,5533`, retícula rechazada por `iou_silueta_bajo`; inferencia `pose_rechazada` por RMS 52,8 px. 3D `coverage=0,8334`, `mask_iou=0,5496`, rechazada por IoU; inferencia `pose_rechazada` por profundidad 1,53 rad. La puerta de silueta también rechazaría la retícula si la pose pasara.
- **App:** `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, con `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`; RC0, sin advertencias en los archivos modificados. No hubo clic real.
- **Límites:** el IoU es global, no por correspondencia; la máscara real sigue siendo clásica y la foto real no es válida para inferir. El corte 0,91 se calibró en 48 casos sintéticos con una sola pose por caso y sin oclusión fotográfica; no es un gate CP2 aprobado. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

## Resultado y decisión

- Qué queda aplicado y pendiente: `mask_iou` en retícula, puerta 0,91 en `motor_reticula_quality_ok`, herencia en inferencia/apply y display en la app. Quedan pendientes calibrar con fotos reales, refinar pose con el contorno, resolver visibilidad/oclusión y ampliar máscara.
- **Porcentaje de éxito medido:** 6 casos aprobados / 6 definidos = 100 % de integridad; 0 fallos críticos. No es validación anatómica ni de pose real.
- **Decisión de pulido o avance:** se conserva el corte provisional 0,91 y se pasa al refinamiento de pose con silueta, no a más ajustes de umbral a ciegas.
- ¿Avanza la fase? No se cierra CP2; el gate mejora el rechazo, pero la pose real y la máscara real siguen pendientes.
- Siguiente paso: usar el IoU/contorno como término del solver y probar con fotos reales positivas; después holdout/CP6.
- ¿Necesita revisión/aprobación del usuario? Sí para fijar el contrato final de error y el gate CP2.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: mejora del gate y del diagnóstico de la retícula; no es desviación.
- Capacidad disponible: retícula con IoU diagnóstico y abstención; sin validación real aprobada.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
