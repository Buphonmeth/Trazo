# Reporte de pasada — 2027-01-02 — enmienda R5: no evaluable con el motor y metas actuales

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO` / gobernanza de medición.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — corrección del contrato de targets; no cambia el motor.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «la regla r5 no es posible con el motor y metas actuales». Se verifica la objeción, se corrige el contrato y se registra el bloqueo.
- **Entrega verificable:** contratos de targets y de herramienta en versión 1.1 con R5 marcado **NO EVALUABLE / BLOQUEANTE**; actualización de `RASGOS_DUROS.md`; este reporte y estado.
- **Prueba de aceptación:** (1) confirmar la limitación del motor; (2) no borrar ni rebajar R5; (3) marcar R5 como no evaluable con el motor/meta actuales; (4) declarar que bloquea la validación de T3; (5) sin cambios de código/modelo. **5/5.**
- **Prueba en la app nativa:** no aplica; pasada documental. App `BD526709…` sin cambio.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Resultado de la puerta:** `PASA` documental.

## Pedido literal

> la regla r5 no es posible con el motor y metas actuales

## Verificación de la objeción

- R5 exige una **prueba multicurva** (curvas 6x/8x/10x/12x) que compare el crecimiento del ancho/contorno de pelvis con busto, glúteos, muslos y pantorrillas; la cadera no puede ser el mayor crecimiento, y glúteos/muslos/pantorrillas no pueden bajar >0,1 mm.
- El motor C de foto actual:
  - trabaja con una foto, 15 puntos manuales y una silueta frontal ortográfica;
  - ajusta un único vector de morphs para esa foto; no genera ni evalúa curvas;
  - considera claves `measure-*` y claves simétricas de brazos/piernas; **no** busca `buttocks-volume-incr`, `hip-scale-horiz/depth-incr` ni `trazo_glute_scale_v1`;
  - para la cadera usa `measure-hips-circ-incr`, pero no mide por separado volumen/proyección de glúteo en 3D ni el crecimiento entre curvas.
- El vector actualmente aplicado sube `measure-hips-circ-incr` de 0,489 a 0,926 y deja `buttocks-volume-incr` en 1,0; es un ajuste de contorno de una foto, no evidencia de R5. No se puede declarar R5 cumplido ni incumplido sin la medición multicurva/3D.
- La meta actual (medición aproximada de una foto + detalle editable) no incluye el validador multicurva/3D que R5 exige.

## Corrección aplicada

- `docs/CONTRATO_TARGETS_R1_R6.md` pasa a **v1.1**: R5 se conserva como regla dura, pero queda **NO EVALUABLE con el motor C y las metas actuales** y **BLOQUEA la validación de la base** hasta disponer de un validador multicurva/3D y un protocolo aprobado. No se borra ni se rebaja la regla.
- `docs/CONTRATO_HERRAMIENTA_T3_RGB_C.md` pasa a **v1.1**: declara explícitamente que R5 no es evaluable con esta herramienta de foto.
- `docs/RASGOS_DUROS.md`: añade la enmienda; R5 sigue siendo restricción no negociable, pero no evaluable con el motor actual.
- `R1_R6_TARGETS.json` queda como evidencia histórica; no se modifica.

## Consecuencias

- R5 no puede recibir PASS ni FAIL con el motor C actual; no cuenta como validado ni como fallido.
- **T3 sigue NO APROBADO**; además de R6 y R7, R5 es ahora un bloqueo explícito de la validación de la base.
- No se cambió código, app, bin, manifiesto, registro ni candidato en esta pasada.

## Qué haría falta para evaluar R5

1. Un **validador multicurva/3D** con pose y cámara fijas que genere/evalúe las curvas 6x–12x y mida por separado busto, glúteo, muslo, pantorrilla y pelvis.
2. Controles/geometría que permitan mover glúteo y cadera de forma independiente, y medir su crecimiento; `buttocks-volume-incr`, `hip-scale-*` y los controles de glúteo existen en T3, pero la inferencia C no los usa.
3. Un protocolo aprobado de R5 (la regla actual se conserva) y su versión de contrato; si se quiere que el motor de foto infiera R5, requiere una versión nueva del motor y de su contrato.

## Evidencia

- `docs/CONTRATO_TARGETS_R1_R6.md` §1.b (enmienda 1.1).
- `docs/CONTRATO_HERRAMIENTA_T3_RGB_C.md` v1.1.
- `docs/RASGOS_DUROS.md` (enmienda R5).
- `app/src/main/c/motor_inferencia_morfos.c`: filtros de claves; propuesta `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/inferencia_R2/propuesta_2/propuesta_morfos_c.json` (24 claves, sin glúteo/hip-scale).
- `build/list_all_keys.exe` sobre el bin actual: claves de glúteo/cadera y valores actuales.

## Registro de alcance

- Capa PRODUCTO: corrección honesta del contrato; R5 permanece como restricción del usuario, no se sustituye por un proxy ni se declara validada.
- Activo reutilizable: contratos v1.1 y bloqueo documentado.
- ¿Se abandonó alguna parte necesaria del flujo? No.

## Nota posterior (v1.2)

El usuario precisó después: «r4 5 y 6 eran para cuando la figura se movia en varias regiones al mismo tiempo no son validas». La enmienda 1.1 queda superada: **R4, R5 y R6 se retiran del contrato vigente** por ser reglas de curvas multi-región; no reciben PASS/FAIL y **no bloquean** la validación de la base en esta versión. La regla que sigue vigente es R1–R3 (cualitativa); R7 sigue separado. Ver `docs/pasadas/2027-01-02_r4_r5_r6_retiradas_motor_actual.md` y `CONTRATO_TARGETS_R1_R6.md` v1.2.
