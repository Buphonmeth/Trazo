# Reporte de pasada — 2026-12-23 — T3-RGB: estándar proporcional al cuerpo para medidas no capturadas

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; requisito de política de medición y modelado.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Las medidas que no puedas capturar tienen que tener un estándar proporcional al cuerpo que se está midiendo.»
- **Entrega verificable:** registrar la regla en `ESTANDAR_TRANSVERSAL_T3_RGB.md`, `PLAN_ACCION_T3_RGB.md`, `RUTA_CRITICA_T3_RGB.md` y contratos;sin cambiar activos,app ni acreditar medidas nuevas.
- **Prueba de aceptación (ESTPROP-1–ESTPROP-4):**
  - ESTPROP-1: toda medida no capturada se estima con una razón/estándar proporcional **anclado a una medida observable del mismo cuerpo**(altura,ancho de hombros,torso,u otro ancla disponible),no con un promedio absoluto de población ni un cero.
  - ESTPROP-2: separar estado `observado` vs `inferido_estandar_proporcional`;guardar ancla,razón/estándar,rango/incertidumbre y origen. La cifra inferida sirve para reconstrucción aproximada,no cuenta como evidencia directa ni verdad.
  - ESTPROP-3: si la incertidumbre/rango es demasiado grande,se da rango o abstención de esa medida;pero el hueco no se deja sin estándar cuando se puede anclar. Evitar inventar precisión.
  - ESTPROP-4: reconciliar la regla con el principio de no inventar mediciones:se permite imputación proporcional etiquetada para forma aproximada,prohibido presentarla como observada;no cambia gates por sí misma. 
  Se exige4/4 documental.
- **Prueba en la app nativa:** no aplica;política de medición.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** ESTANDAR/PLAN/ruta/contratos. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] ESTPROP-1: estándar anclado a altura/hombros/tronco/segmento observable del mismo cuerpo;no media absoluta. PASS.
- [x] ESTPROP-2: separación observado/inferido con ancla,razón/fuente,incertidumbre;lo inferido no cuenta como observación directa. PASS.
- [x] ESTPROP-3: rango/abstención permitida por incertidumbre;si hay ancla,se aplica y etiqueta en lugar de dejar null. PASS.
- [x] ESTPROP-4: reconciliada la política anterior:imputación proporcional etiquetada permitida para forma aproximada;prohibido presentarla como medida observada o inflar validación. PASS.

### Texto aplicado

Registrado como punto17 en `ESTANDAR_TRANSVERSAL_T3_RGB.md`,y en `PLAN_ACCION_T3_RGB.md`,`RUTA_CRITICA_T3_RGB.md` y `ESTADO_ACTUAL.md`. No se cambió código ni activos;no cambia gates R1–R6/R7.

## Resultado
- **ESTPROP PASA4/4 documental.** Toda medida no capturada llevará estándar proporcional al cuerpo medido,con estado `inferido_estandar_proporcional` y trazabilidad de ancla/razón/fuente/incertidumbre. La regla aplica a reconstrucción aproximada;no convierte lo inferido en observación directa ni abre T3/R3.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
