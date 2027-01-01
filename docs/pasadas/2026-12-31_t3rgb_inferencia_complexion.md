# Reporte — 2026-12-31 — inferencia de morfos: modo complexión multi-parte

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — ampliar `motor_inferencia_morfos` con un modo de complexión multi-parte compatible con el CP4 existente.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** petición de revisar y aplicar la propuesta de [morfos1.txt](<C:\Users\Jesus\Desktop\morfos1.txt>) y [morfos 2.txt](<C:\Users\Jesus\Desktop\morfos 2.txt>): solver multi-sección, más claves, umbral de error configurable y entrada escalonada por IoU.
- **Entrega verificable:** `MINF_MAX_KEYS=16`; `motor_inferencia_morfos_build_ex` con `section_mask`, `max_err_px` y `min_entry_iou`; wrapper `build` con los valores CP4; `motor_inferencia_morfos_complexion` con búsqueda automática de claves reales de torso/cintura/cadera/pecho/hombros/muslos/pantorrillas; gating escalonado probado; validación de salida con IoU y RMS; `write` y autotest completos conservados. El `.c` recibido está truncado al final de `apply_validate`, y la lista de claves propuesta contiene nombres que no existen en el modelo; se corrigen ambos al portar.
- **Prueba de aceptación:** (1) compilación RC0; (2) CP4/default sin regresión; (3) `build_ex` permite sección/error/IoU configurables y `build` conserva piernas 11..14, 25 px y puerta estándar; (4) la entrada escalonada solo aplica con pose.ok, cobertura >=0,75 e IoU >= min_entry_iou; (5) complexion produce propuesta o abstención coherente sin modificar m; (6) selftest global y hashes canónicos. 6/6 definidos antes de editar.
- **Prueba en la app nativa:** autotest del módulo y selftest de consola; no se usa CUA.
- **Método de medición:** comparación con el módulo actual, lista real de claves del modelo, compilación aislada, autotest CP4, prueba del gate y selftest global.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_inferencia_morfos.c/.h`, `motor_t3`, `motor_reticula`, autotest y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Al revisar motor_inferencia_morfos.c, se ven exactamente las cuatro razones por las que no puede ajustar la silueta de tu foto real ... Diseño de la actualización ... @C:\Users\Jesus\Desktop\morfos1.txt @"C:\Users\Jesus\Desktop\morfos 2.txt"

## Qué herramienta/producto mejora esta pasada

El motor de morfos actual solo ajusta dos claves de aumento de pierna y usa una puerta de retícula de 0,91. La propuesta añade un solver parametrizable por secciones/error/IoU, claves de complexión y una puerta escalonada para una futura pasada de hipótesis. Es una mejora de motor; no se declara todavía que desbloquee la foto real.

## Punto de partida

- `motor_inferencia_morfos.c` actual: 740 líneas, 2 claves por defecto, sección de piernas, max_err 25 px, `strcmp` en módulo; `motor_inferencia_morfos_default` exige pose.ok y `motor_reticula_quality_ok` con IoU>=0.91.
- `morfos 2.txt` propuesto: 572 líneas, termina en `apply_validate`; faltan `write` y autotest. Tiene `strcmp(ret_reason, "iou_silueta_bajo")` exacto cuando el motivo real lleva importes entre paréntesis; la entrada escalonada quedaría inactiva.
- De 16 nombres de claves propuestos solo existen 8 en `t3_modelo_motor_v1.bin`; no existen `measure-chest-circ-*`, `measure-upperarm-*`, `measure-forearm-*`, `measure-hips-circ-decr` ni `measure-shoulder-dist-incr`.
- La foto real de control sigue con `pose.ok=0`; `complexion` y el flujo actual no podrán usarla hasta resolver la puerta de pose. No se cambia el gate en esta pasada.

## Cambio único

- Portar `build_ex`, `complexion`, wrapper `build`, campos nuevos y validación IoU; conservar `default` CP4 y el autotest actual. Corregir el truncado y el `strcmp`, y buscar las claves reales por prefijos medidos, no por nombres ausentes. Actualizar el JSON con los campos nuevos sin falsear el alcance.
- No se toca `motor_t3`, la pose, el refiner, `motor_reticula`, la UI ni el flujo de la app. No se baja el 0,91 del flujo aprobado.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: módulo, app y `--tests` RC0; `--tests` termina en `TODO OK` y el selftest en `selftest OK: 54 fotogramas`.
- [x] CP4/default sin regresión: `MOTOR_INFERENCIA_MORFOS_PASS`; `MOTOR_INFERENCIA_DOSE ... thigh=0.55634 calf=0.35108 ... mejora=52.3%`, `MOTOR_INFERENCIA_APPLY applied=1 net=53.9%`, `MOTOR_INFERENCIA_ROLLBACK ... rollback=1 restored=1`, `MOTOR_INFERENCIA_GATE PASS`. Los números son idénticos a los del módulo anterior.
- [x] `build_ex` configurable y wrapper `build` compatible: `build` conserva `MINF_LEG_SECTION_MASK`, `25 px` y `min_entry_iou=-1`; `build_ex` publica `section_mask`, `max_err_px` y `min_entry_iou`; el wrapper `default` sigue usando las dos claves de pierna.
- [x] Entrada escalonada y validación IoU probadas: `MOTOR_INFERENCIA_STEP_GATE step_ok=1 low_iou_reject=1 low_cov_reject=1`; se corrigió el `strcmp` exacto del propuesto a comparación de prefijo `iou_silueta_bajo`; `apply_validate` exige `r_after.mask_iou > r_before.mask_iou + 0.002` en modo complexión además del RMS.
- [x] `complexion` con claves reales, propuesta/abstención coherente: encuentra **10** claves reales (`measure-waist-circ-decr/incr`, `measure-shoulder-dist-decr`, `measure-bust-circ-incr`, `measure-hips-circ-incr`, `measure-thigh-circ-incr/decr`, `measure-knee-circ-decr`, `measure-calf-circ-incr/decr`), usa 914 pares y devuelve `status=0 reason=ya_alineado` en el banco sintético. No hay claves `measure-chest-circ-*`, `measure-upperarm-circ-*`, `measure-forearm-circ-*`, `measure-hips-circ-decr` ni `measure-shoulder-dist-incr` en el modelo; la búsqueda automática por prefijos evita inventarlas.
- [x] Selftest global y hashes canónicos: `MOTOR_T3_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS` y `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; candidato `68704706…` y estado `35d29a8a…` intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: `motor_inferencia_morfos.c` con 740 líneas, 33.298 bytes; `MINF_MAX_KEYS=8`; solo `default` de dos claves de pierna; sin campos `max_err_px/min_entry_iou`, sin IoU en `MotorInferenciaApplyResult` y sin `complexion`.
- Después: `motor_inferencia_morfos.c` `467a725b…` (39.848 bytes) y `.h` `2ce099fd…` (7.600 bytes). Se portó el bloque completo del propuesto (sustituyendo su final truncado por `write` y autotest actuales), se añadió `motor_inferencia_morfos_build_ex`, `complexion`, `MINF_MAX_KEYS=16`, `MINF_BODY_SECTION_MASK`, `MINF_MIN_COMPLEXION_IOU=0.58`, campos de error/IoU de entrada, `reticle_iou_before/after`, y schema JSON `/2` con `max_err_px`/`min_entry_iou`. El autotest añade `MOTOR_INFERENCIA_STEP_GATE` y llama a `complexion`.
- Regresión o fallo residual: `complexion` **no está conectada al flujo UI**; el botón actual sigue llamando a `motor_inferencia_morfos_default`. Tampoco destraba por sí sola la foto real: ésta sigue con `pose.ok=0` y el refiner actual solo admite retícula estándar (0,91) o la excepción de cobertura. Para usar `complexion` en la foto real faltan la separación de profundidad/prior de pose y decidir el paso del refiner a una puerta de 0,58, cambios que no se hicieron en este pase. En el banco sintético `complexion` devolvió `ya_alineado` (no una propuesta), así que la parte de mejora multi-clave no ha sido validada todavía con un caso que proponga cambios.

## Resultado y decisión

- Qué queda aplicado y pendiente: motor de morfos extendido y app instalada `44025a5d…` (950.681 bytes), anterior `3a855e8f…` en `.viejo32-20261231`. Pendiente: conectar `complexion` al flujo de pose/foto y probar una propuesta real que mejore el IoU; definir el gate de entrada/salida y el tratamiento de las claves ausentes de pecho/brazos.
- **Porcentaje de éxito medido:** 6/6 comprobaciones definidas; `MOTOR_INFERENCIA_MORFOS_PASS`, `--tests` en `TODO OK` y selftest global RC0. CP4 sin cambios numéricos. `complexion` funciona y encuentra las claves reales, pero se abstiene en el banco por `ya_alineado`.
- **Decisión de pulido o avance:** se integra la capacidad de motor; no se declara desbloqueada la foto real ni se cambia el gate del flujo. No se conecta a la UI sin una prueba de una propuesta real que aumente el IoU y sin decisión de producto sobre el umbral 0,58.
- ¿Avanza la fase? no: sigue la fase 4; `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Siguiente paso: preparar un caso sintético con complexión conocida para validar la propuesta multi-clave y, después, conectar la cadena pose/refiner a ese gate si el usuario aprueba bajar la entrada a 0,58.
- ¿Necesita revisión/aprobación del usuario? Sí para conectar el modo complexión al flujo nativo y aceptar su umbral provisional de 0,58.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras el refiner.

## Registro de alcance

- Capa PRODUCTO: ampliación del motor de inferencia de morfos; no es desviación.
- Capacidad disponible: solver multi-parte y puerta escalonada disponible para una futura integración; no desbloquea por sí sola la foto real.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
