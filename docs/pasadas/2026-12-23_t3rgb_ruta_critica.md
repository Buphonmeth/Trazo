# Reporte de pasada — 2026-12-23 — T3-RGB: ruta crítica

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; planificación de la ruta crítica desde el estado actual hasta el primer candidato T3 real y hasta producto utilizable.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Genera la ruta crítica.»
- **Entrega verificable:** `docs/RUTA_CRITICA_T3_RGB.md` con cadena de dependencias,entregables,gates,riesgos,paralelizables y criterio de parada;enlazado desde `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md` si procede. Sin cambios de código ni de activos.
- **Prueba de aceptación (RC-1–RC-5):**
  - RC-1: definir el primer hito útil:un candidato T3 de2 morphs de pierna estimado desde una referencia real sin ropa,validado en una vista/pose retenida y guardado como copia rigada/UV/morphs;distinguir que el cierre sintético no equivale a T3 real.
  - RC-2: identificar la cadena crítica concreta y sus dependencias:nombres de fase,prerrequisitos y resultado;marcar cuál es el cuello de botella actual (pose+cámara y correspondencia real→T3,no más observación).
  - RC-3: por cada eslabón crítico dar salida verificable y gate de salida que impida avanzar con señal invalidada;incluir validación sintética previa como peldaño de bajo riesgo.
  - RC-4: separar trabajo paralelizable/no crítico (detalle,ropa,recetas,notificaciones,UI) y cuello de botella;incluir riesgos,kill criteria/fallback y qué no hacer.
  - RC-5: estimar esfuerzo relativo/orden,sin prometer fechas;mantener cuerpo primero,aproximación y detalles reutilizables;guards T3/R3/measurement_fit.
  Se exige5/5 documental.
- **Prueba en la app nativa:** no aplica;planificación. Los hitos de producto exigen prueba nativa cuando correspondan.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5. **Reutiliza:** informe36 etapas,SILLEG,MORPHLEG,referencias sin ropa,app nativa. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] RC-1: primer hito delimitado:candidato T3 de muslo/pantorrilla desde referencia real sin ropa,copia rigada/UV/morphs validada en retenido;se distingue del bucle sintético S0. PASS.
- [x] RC-2: cadena CP0→CP1→CP2→CP3→CP4→CP5→CP6→CP7 identificada;cuello de botella **CP2 pose+cámara**;se indica qué evidencia ya está hecha. PASS.
- [x] RC-3: cada tarea crítica tiene salida verificable y gate de salida;incluye S0 sintético previo/paralelo. PASS.
- [x] RC-4: paralelizables,riesgos,kill criteria/fallback,qué dejar de hacer;identifica que sin pose fiable no se estiman morphs. PASS.
- [x] RC-5: esfuerzo relativo orientativo8–15 sesiones si CP2 converge,sin fechas prometidas;cuerpo primero/aproximación/recetas;guards intactos. PASS.

### Entrega

`docs/RUTA_CRITICA_T3_RGB.md`:incluye cadena crítica visual,tabla de tareas/entregables/gates,puntos de parada,plan de referencia05/04 con cautela de identidad,paralelizables y siguiente acción concreta. Enlazada desde `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`.

## Resultado
- **RC PASA5/5 documental.** La ruta crítica va de la evidencia existente a un **primer candidato T3 de muslo/pantorrilla**;el cuello real es CP2 (pose+cámara),no la falta de más observaciones. S0 puede construir el bucle sintético en paralelo;detalles,ropa y recetas quedan después de CP7. No se tocó código,activos,T3 ni R3.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
