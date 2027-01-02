# Reporte de pasada — 2027-01-02 — R4, R5 y R6 retiradas del contrato vigente

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO` / gobernanza de medición.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — corrección del contrato de targets; no cambia el motor.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «r4 5 y 6 eran para cuando la figura se movia en varias regiones al mismo tiempo no son validas». Se retiran R4–R6 del contrato vigente para el motor/meta actual y se conservan como histórico de la línea de curvas multi-región.
- **Entrega verificable:** `CONTRATO_TARGETS_R1_R6.md` v1.2, `CONTRATO_HERRAMIENTA_T3_RGB_C.md` v1.2, `RASGOS_DUROS.md` actualizado, este reporte y el estado.
- **Prueba de aceptación:** (1) R4–R6 retiradas del contrato vigente; (2) no se borra su histórico; (3) no se usan como PASS/FAIL ni bloqueo en la versión actual; (4) R1–R3 siguen vigentes y sin validar; (5) R7 sigue separado en 0/368233; (6) sin cambios de código/modelo. **6/6.**
- **Prueba en la app nativa:** no aplica; pasada documental. App `BD526709…` sin cambio.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R3 no validados; R4–R6 retiradas del contrato vigente; R7 0/368233.
- **Resultado de la puerta:** `PASA` documental.

## Pedido literal

> r4 5 y 6 eran para cuando la figura se movia en varias regiones al mismo tiempo no son validas

## Verificación

- R4, R5 y R6 se definieron en la línea de **curvas con movimiento simultáneo de varias regiones** (6x/8x/10x/12x): R4 comparaba independencia de cintura frente a curvas de busto/cadera/glúteos/piernas; R5 comparaba el crecimiento entre curvas de pelvis frente a busto, glúteos, muslos y pantorrillas; R6 se medía por curva y por normalización frente a las referencias.
- El motor C y la meta actual son **una foto, 15 puntos y un ajuste de silueta por foto**: no generan curvas ni mueven varias regiones simultáneamente. Por tanto R4–R6 no son criterios válidos para esta versión.
- La enmienda 1.1 (R5 no evaluable/bloqueante) queda superada por la 1.2: R5 no bloquea porque la regla completa se retira del contrato vigente junto con R4 y R6.

## Cambios

- **[CONTRATO_TARGETS_R1_R6.md](<C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo\docs\CONTRATO_TARGETS_R1_R6.md>) → v1.2:** el contrato vigente queda limitado a **R1–R3** (cualitativos). R4–R6 pasan a una sección histórica: no se evalúan, no reciben PASS/FAIL y no bloquean en la versión actual.
- **[CONTRATO_HERRAMIENTA_T3_RGB_C.md](<C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo\docs\CONTRATO_HERRAMIENTA_T3_RGB_C.md>) → v1.2:** declara R4–R6 retiradas/ no evaluables con la herramienta; R7 sigue separado.
- `docs/RASGOS_DUROS.md`: el contrato vigente solo incluye R1–R3; R4–R6 se mantienen arriba como rasgos históricos de la línea multi-región; se registra la enmienda 1.2.
- `docs/pasadas/2027-01-02_r5_no_evaluable_motor_actual.md`: nota posterior que remite a esta corrección.

## Consecuencias

- En la versión actual **R4–R6 no bloquean**; no se declaran validadas ni incumplidas.
- **R1–R3** siguen vigentes como targets cualitativos, sin medición validada sobre la geometría final.
- **R7** sigue siendo un gate separado: 0/368233.
- **T3 sigue NO APROBADO; `measurement_fit=false`.** La retirada de R4–R6 no aprueba la base ni la herramienta.
- La meta de la herramienta C sigue su contrato v1.2: pose/RMS, cobertura/IoU, `apply_validate`, holdout, exportación GLB/reimportación y prueba nativa pendientes.

## Qué queda vigente para R1–R3

- R1: busto grande, lleno y con caída natural; revisión frontal y lateral contra referencias adultas sin ropa; sin target numérico inventado.
- R2: glúteos llenos y con proyección; volumen y proyección sagital en perfil; referencias sin ropa.
- R3: muslos y pantorrillas con masa/volumen; contorno y anchos en varias alturas y perfil.
- Aceptación cualitativa y aprobación del usuario; sin evidencia → `INSUFICIENTE`.
- Deben medirse sobre la geometría final congelada; la geometría actual no está elegida ni validada.

## Evidencia

- `docs/CONTRATO_TARGETS_R1_R6.md` v1.2.
- `docs/CONTRATO_HERRAMIENTA_T3_RGB_C.md` v1.2.
- `docs/RASGOS_DUROS.md` (contrato vigente y enmienda 1.2).
- `docs/pasadas/2027-01-02_r5_no_evaluable_motor_actual.md` (nota posterior).
- Sin cambios de código, app, bin, manifiesto, registro ni candidato.

## Registro de alcance

- Capa PRODUCTO: retirada documentada de reglas de una línea multi-región que no aplican al motor/meta actual; R1–R3 y R7 se conservan.
- Activo reutilizable: contrato de targets v1.2 y contrato de herramienta v1.2.
- ¿Se abandonó alguna parte necesaria del flujo? No.

## Nota posterior (v1.3)

El usuario precisó después: «r1 a r3 son reglas para cuando la aplicacion no media fotos ni tenia un modelo base 3d como el actual creo que tambien estan arcaicas». La v1.3 retira también **R1–R3** del contrato vigente: R1–R6 completos quedan como **histórico** y ninguno es criterio activo de la herramienta C ni de la validación de la base. **R7 sigue separado** (0/368233) y la puerta de base/`measurement_fit` queda pendiente de nueva definición del usuario. Ver `docs/pasadas/2027-01-02_r1_r3_retiradas_motor_actual.md` y `docs/CONTRATO_TARGETS_R1_R6.md` v1.3.
