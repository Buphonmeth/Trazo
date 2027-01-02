# Reporte de pasada — 2027-01-02 — R1–R3 retiradas del contrato vigente

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO` / gobernanza de medición.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — corrección del contrato de targets; no cambia el motor.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «r1 a r3 son reglas para cuando la aplicacion no media fotos ni tenia un modelo base 3d como el actual creo que tambien estan arcaicas». Se retiran R1–R3 del contrato vigente para el motor/meta actual y se conservan como histórico de la línea anatómica anterior.
- **Entrega verificable:** `CONTRATO_TARGETS_R1_R6.md` v1.3, `CONTRATO_HERRAMIENTA_T3_RGB_C.md` v1.3, `RASGOS_DUROS.md` actualizado, reporte y estado.
- **Prueba de aceptación:** (1) R1–R3 retiradas del contrato vigente; (2) R1–R6 completos quedan como histórico; (3) no se usan como PASS/FAIL ni bloqueo; (4) R7 sigue separado en 0/368233; (5) la puerta de base/`measurement_fit` queda pendiente de nueva definición; (6) sin cambios de código/modelo. **6/6.**
- **Prueba en la app nativa:** no aplica; pasada documental. App `BD526709…` sin cambio.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 retiradas del contrato vigente; R7 0/368233.
- **Resultado de la puerta:** `PASA` documental.

## Pedido literal

> r1 a r3 son reglas para cuando la aplicacion no media fotos ni tenia un modelo base 3d como el actual creo que tambien estan arcaicas

## Verificación

- R1–R3 se fijaron el 2026-12-21/22 como rasgos cualitativos de la línea de referencia anatómica anterior: busto, glúteos y muslos/pantorrillas. No tenían target numérico aprobado.
- El motor C de foto, el modelo base 3D actual y el contrato de herramienta son posteriores; R1–R3 no son las metas de esa herramienta ni de su validación por foto.
- La retirada de R4–R6 en v1.2 y la de R1–R3 en v1.3 dejan **R1–R6 sin reglas activas** en el contrato vigente. Se conservan como histórico; no se declaran cumplidas ni incumplidas.

## Cambios

- **[CONTRATO_TARGETS_R1_R6.md](<C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo\docs\CONTRATO_TARGETS_R1_R6.md>) → v1.3:** R1–R6 pasan a ser históricos retirados; no se evalúan, no reciben PASS/FAIL y no bloquean. R7 sigue separado.
- **[CONTRATO_HERRAMIENTA_T3_RGB_C.md](<C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo\docs\CONTRATO_HERRAMIENTA_T3_RGB_C.md>) → v1.3:** declara R1–R6 retirados/históricos y que la herramienta no los valida; R7 sigue separado.
- `docs/RASGOS_DUROS.md`: nota de vigencia y contrato vigente actualizados; R1–R6 se conservan en la tabla original como histórico.
- `docs/pasadas/2027-01-02_r4_r5_r6_retiradas_motor_actual.md`: nota posterior hacia esta enmienda.

## Consecuencias

- **R1–R6 no bloquean** la versión actual ni se presentan como validados.
- **R7** sigue siendo un gate separado y vigente: **0/368233**. No se retira.
- **T3 sigue NO APROBADO; `measurement_fit=false`.**
- La puerta de aprobación de la base y el significado de `measurement_fit` **deben redefinirse** porque la redacción anterior exigía R1–R6. No se declara ninguna base aprobada por inercia.
- El contrato de herramienta C v1.3 sigue vigente con sus propios pendientes: matriz/holdout, GLB/reimportación, prueba nativa, cadencia y cierre de anotación del registro.

## Evidencia

- `docs/CONTRATO_TARGETS_R1_R6.md` v1.3.
- `docs/CONTRATO_HERRAMIENTA_T3_RGB_C.md` v1.3.
- `docs/RASGOS_DUROS.md`.
- Sin cambios de código, app, bin, manifiesto, registro ni candidato.

## Registro de alcance

- Capa PRODUCTO: retirada documentada de targets anatómicos de una línea anterior; R7 y el contrato de herramienta se conservan.
- Activo reutilizable: contratos v1.3 y registro histórico.
- ¿Se abandonó alguna parte necesaria del flujo? No; queda pendiente redefinir la nueva puerta de base.
