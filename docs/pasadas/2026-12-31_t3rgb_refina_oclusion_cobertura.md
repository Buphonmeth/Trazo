# Reporte — 2026-12-31 — refiner: oclusión z-buffer, cobertura monótona y backtracking rígido

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — integrar de forma selectiva las mejoras de `refina1.txt/refina2.txt` y las correcciones posteriores del usuario en `motor_refina_pose`.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** petición de aplicar las correcciones enviadas: mantener `cur.ok` estricto; permitir la salida con retícula en mejora de cobertura pero fallo exclusivo de cobertura; backtracking con reortogonalización; restaurar constantes base y la guarda de RMS; conservar solo filtro z-buffer y sigmas separados como cambios de ganancia; corregir la fuga del camino de retícula final fallida.
- **Entrega verificable:** `motor_refina_pose` con puerta de pose intacta, excepción acotada a cobertura (solo si IoU de retícula ya cumple y cobertura mejora), filtro de oclusión con z-buffer usando `v·cam_forward`, sigmas independientes para contorno/superficie, backtracking rígido con matrices y ejes reortogonales, constantes base y guarda `MRP_MAX_RMS_WORSEN`, liberación correcta de memoria y un helper de T3 para recalcular articulaciones/RMS/calidad de la pose mezclada. No se debilita el umbral de IoU ni se acepta una pose rechazada.
- **Prueba de aceptación:** (1) compilación RC0; (2) banco sintético del refiner pasa; (3) la foto real no se acepta si IoU/cobertura no cumplen; (4) la adaptación de compilación elimina dependencias de un `cam_pos` inexistente y conserva la métrica del z-buffer; (5) el test de cobertura solo se aplica cuando `cur.ok`, IoU de retícula≥0,91 y cobertura/IoU mejoran; (6) selftest global y hashes canónicos. 6/6 definidos antes de editar.
- **Prueba en la app nativa:** selftest de consola y banco de refiner; no se usa CUA.
- **Método de medición:** comparación del módulo actual con la propuesta, compilación aislada en copia temporal, banco sintético, foto real de control, inspección de condiciones de puerta y selftest.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_refina_pose.c/.h`, `motor_t3.c/.h`, `motor_reticula`, banco sintético, foto real de control, selftest y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> 1. El cuello de botella en foto real (retícula < 0,91) ... 2. Correcciones técnicas puntuales para integrar limpio ... @C:\Users\Jesus\Desktop\correc1.txt

## Qué herramienta/producto mejora esta pasada

El refiner ya tiene ponderación robusta y una puerta estricta, pero no filtra correspondencias ocultas ni puede salir de una retícula que falla únicamente por cobertura. La propuesta aporta z-buffer, sigmas separados, backtracking y una puerta que no debe aceptar pose rechazada. Se integran esas ideas con las correcciones de seguridad del usuario.

## Punto de partida

- `motor_refina_pose.c` actual: banco sintético `before_iou=0.8402 best_iou=0.9470 after_iou=0.9468 ... kept=1`; foto real `kept=0 best_iou=0.6150 reason=rollback_pose_rechazada`.
- [refina2.txt](<C:\Users\Jesus\Desktop\refina2.txt>) propuesto usa `pose->cam_pos`, campo inexistente en `MotorT3Pose` actual; no compila sin adaptación.
- [correc1.txt](<C:\Users\Jesus\Desktop\correc1.txt>) da una reortogonalización 3x4 que asume traslación en otras posiciones; en este motor la traslación está en `M[3]/M[7]/M[11]` y no debe borrarse.
- La propuesta de `refina2` también relaja la puerta de pose con `significant_silhouette_gain`; el usuario pide eliminarla.

## Cambio único

- Portar solo las mejoras autorizadas: z-buffer de oclusión y sigmas separados; restaurar constantes base, pesos, umbral de rechazo y `MRP_MAX_RMS_WORSEN`; añadir backtracking rígido; aplicar la excepción de cobertura con `cur.ok` estricto; corregir liberación de memoria; adaptar el `cam_pos` inexistente; no usar la puerta de ganancia de silueta que saltaba `pose.ok`.
- Añadir un helper de solo lectura en `motor_t3.c/.h` para recalcular articulaciones, RMS y calidad de una pose mezclada, de modo que la puerta use el estado real.
- No se tocan candidato, estado, retícula ni inferencia.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: refiner, T3 y app compilan; `--tests` termina en `TODO OK` y el selftest global en `selftest OK: 54 fotogramas`.
- [x] Banco sintético del refiner pasa: `MOTOR_REFINA_POSE_PASS` y `MAIN_OK`; `before_iou=0.8402 best_iou=0.9496 after_iou=0.9496 before_cov=0.6100 after_cov=0.7884 before_rms=1.104 after_rms=3.678 kept=1 rounds=6 corr=2240 occ=1818 reason=refinado_y_validado`.
- [x] Foto real no se acepta sin calidad suficiente: `REAL_REFINA ran=1 kept=0 iou=0.5496->0.5496 best=0.6446 cov=0.8334->0.8334 rms=11.997->11.997 ok=0->0 rounds=4 corr=1480 reason=rollback_pose_rechazada`. La mejora de candidato (0,6150→0,6446) no se aplica.
- [x] Sin `cam_pos` inexistente y z-buffer consistente: no se añadió `cam_pos`; `mrp_vertex_depth` usa `v·cam_forward`/`v[1]`, igual que el z-buffer de `motor_t3_render_silhouette`.
- [x] Excepción de cobertura acotada y `cur.ok` estricto: prueba unitaria del helper real `MOTOR_REFINA_POSE_GATE cover_ok=1 reticle_ok=1 low_iou_reject=1 pose_reject=1 other_reject=1 no_gain_reject=1 no_cov_reject=1`. Solo acepta con `pose.ok=1`, fallo exclusivamente de cobertura, `mask_iou≥0,91`, IoU con ganancia estricta y cobertura monótona creciente.
- [x] Selftest global y hashes canónicos: `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; candidato `68704706…` y estado `35d29a8a…` intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: sintético `after_iou=0.9468`, cobertura 0,7718, RMS 1,104→3,609, `kept=1`; real `best_iou=0.6150`, `kept=0`, `rollback_pose_rechazada`.
- Después: `motor_refina_pose.c` `d3e0bc2f…` (30.186 bytes) y `.h` `19543c46…` (2.438 bytes). Se añadió `n_occluded_filtered`, filtro z-buffer con 1.818 pares descartados en el banco, sigmas separados contorno/superficie, backtracking con alfas 1,0/0,5/0,25, reortogonalización de huesos y cámara, e interpolación de `cam_rot/pose_rot`. El guard `MRP_MAX_RMS_WORSEN` se aplica a cada paso real con `motor_t3_pose_refresh_quality`; la pose `.ok` no se fuerza. El helper público [motor_t3_pose_refresh_quality](<C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo\app\src\main\c\motor_t3.h#L154>) se añadió en `motor_t3.c` (`9582613f…`) y `.h` (`63bef6fb…`).
- `correc1.txt` se aplicó corrigiendo el layout: en este motor la traslación de hueso está en `M[3]`, `M[7]`, `M[11]`, no en `M[12..14]`; la rutina literal los ponía a cero y habría colapsado traslaciones. La versión aplicada conserva la traslación y reortogonaliza X/Y/Z.
- Regresión o fallo residual: la foto real sigue rechazada por `pose.ok=0` (`rollback_pose_rechazada`); no ha aparecido un caso real que falle exclusivamente por cobertura, por lo que esa rama se verificó con el test unitario del helper, no con una foto real. El RMS sintético sube 3,609→3,678 (dentro de la guarda de +2 px); el IoU sube 0,9468→0,9496 y la cobertura 0,7718→0,7884. La primera ejecución de `--tests` devolvió RC1 sin imprimir ningún caso; `test_core.exe` directo y la repetición de `--tests` terminaron en `TODO OK`.

## Resultado y decisión

- Qué queda aplicado y pendiente: refiner y helper T3 integrados; app instalada `3a855e8f…` (946.730 bytes), anterior `98dc4989…` en `.viejo31-20261231`. Pendiente: una foto real con retícula que falle solo por cobertura para validar de punta a punta la excepción; hoy la foto de control falla también por pose.
- **Porcentaje de éxito medido:** 6/6 comprobaciones definidas; el banco sintético pasa y la foto real hace rollback. La puerta de cobertura pasa sus 7 casos unitarios.
- **Decisión de pulido o avance:** se cierra la integración selectiva sin debilitar `pose.ok`. No se generaliza la confianza/cobertura a fotos reales ni se declara aprobado T3.
- ¿Avanza la fase? no: sigue fase 4; `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Siguiente paso: revisar en la app con una foto real que tenga `pose.ok=1` y aun así cobertura insuficiente; si aparece, comprobar que el reason sea `refinado_cobertura_en_mejora` y que el IoU de silueta sea ≥0,91.
- ¿Necesita revisión/aprobación del usuario? Sí para el nuevo contrato de salida con cobertura en mejora.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras la de medida con confianza.

## Registro de alcance

- Capa PRODUCTO: mejora del refiner nativo y su puerta; no es desviación.
- Capacidad disponible: mejor filtrado de correspondencias y salida acotada por cobertura; no valida R1–R6/R7.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
