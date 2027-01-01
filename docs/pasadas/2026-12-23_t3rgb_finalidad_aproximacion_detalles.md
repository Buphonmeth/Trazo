# Reporte de pasada — 2026-12-23 — T3-RGB: finalidad operativa de medición aproximada y transferencia de detalles

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; aclaración de finalidad del producto,sin nueva estimación.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «La aplicación tiene la finalidad de medir aproximadamente una imagen y poder copiar la mayor cantidad de detalles que se pueda; no de calcar.»
- **Entrega verificable:** registrar la finalidad en `ESTANDAR_TRANSVERSAL_T3_RGB.md`, `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`; ajustar el criterio de éxito hacia similitud geométrica aproximada y transferencia de detalles editables,sin afirmar precisión anatómica ni calco de píxeles.
- **Prueba de aceptación (FIN-1–FIN-4):**
  - FIN-1: dejar explícito que el objetivo es aproximado y orientado a similitud/detalles;no exigir circunferencias exactas ni verdad de cinta métrica como requisito de todo el producto.
  - FIN-2: aclarar qué significa copiar detalles aquí: parámetros de forma, proporciones relativas, silueta, prendas, colores/materiales/texturas, cabello/apariencia editable;no calcar píxeles ni reconstrucción métrica exacta.
  - FIN-3: mantener distinción de calidad: las cifras 2D actuales son guías aproximadas con incertidumbre,no medidas clínicas; la validación de similitud visual/silueta es un objetivo válido distinto de R1–R6/R7.
  - FIN-4: no cambiar activos,T3,app,R3 ni declarar capacidades nuevas; este cambio reorienta prioridades de ingeniería,no inventa verdades.
  Se exige4/4.
- **Prueba en la app nativa:** no aplica;aclaración de alcance.
- **Método de medición de precisión:** no aplica;definición de objetivo.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** estado del proyecto. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] FIN-1: finalidad aproximada registrada;se retira la exigencia de precisión métrica clínica como condición universal. PASS.
- [x] FIN-2: «copiar detalles» definido como parámetros/activos editables de forma,ropa,color/materiales,texturas,apariencia;no calco de píxeles. PASS.
- [x] FIN-3: se mantiene distinción entre guía aproximada con incertidumbre y validación anatómica;similitud visual/geométrica y utilidad editable como criterios de producto. PASS.
- [x] FIN-4: sin cambios de T3/app/R3 ni afirmación de nueva capacidad;prioridades reorientadas. PASS.

## Resultado
- **FIN PASA4/4.** Queda registrado en `ESTANDAR_TRANSVERSAL_T3_RGB.md`, `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`. La brújula cambia de “demostrar medidas exactas” a “aproximar suficientemente y transferir máxima riqueza de detalles editables sin calcar”. Los activos previos (R0/R0b/R2,fusión,solver,Sapiens2) se conservan por su utilidad para ese fin.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
