# Reporte de pasada — 2026-12-23 — T3-RGB: orden obligatorio cuerpo sin ropa → detalles → vestir

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3/T4`, rama B; requisito de flujo de creación de personajes.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «El proyecto siempre debe comenzar con el personaje sin ropa para modificarlo y en los siguientes pasos detallarlo y vestirlo.»
- **Entrega verificable:** registrar el orden obligatorio en `ESTANDAR_TRANSVERSAL_T3_RGB.md`, `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`;sin modificar activos.
- **Prueba de aceptación (ORD-1–ORD-4):**
  - ORD-1: etapa1 **cuerpo base técnico sin ropa**,adulto,en pose neutra,A-pose/T-pose o referencia controlada; se modifican proporciones/morphs primero.
  - ORD-2: etapa2 detalle/apariencia sobre ese cuerpo ya ajustado (piel,ojos,cabello,anatomía visible,diseño); luego etapa3 vestuario/accesorios. Nunca ajustar el cuerpo usando la ropa como si fuera su forma.
  - ORD-3: las siluetas vestidas de Raphael/Gemini sólo sirven como referencia de vestuario/pose/apariencia;para estimar el cuerpo deben separarse o excluirse las zonas de ropa (p.ej.Sapiens2 clothing classes) o usar una base/observación sin ropa. Un vestido no puede determinar la cintura/cadera anatómica.
  - ORD-4: mantener personaje adulto y consentimiento para referencias reales;no biometría/copia de identidad;pueden existir recetas reutilizables por etapas;no se cambia T3/app/R3 ni se inventan medidas debajo de la ropa.
  Se exige4/4 documental.
- **Prueba en la app nativa:** no aplica;requisito de arquitectura.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** CharacterSpec3D,biblioteca de recetas,Sapiens2 seg. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] ORD-1: etapa cuerpo base sin prendas primero documentada;T3 técnico adulto como punto de partida. PASS.
- [x] ORD-2: orden cuerpo→detalle/apariencia→vestuario registrado;la ropa se adapta al cuerpo,no al revés. PASS.
- [x] ORD-3: separación ropa/cuerpo obligatoria;PROP/EST vestidos quedan como contorno vestido,no anatomía. PASS.
- [x] ORD-4: límites de consentimiento/no biometría;T3/app/R3 intactos. PASS.

## Resultado
- **ORD PASA4/4 como requisito obligatorio.** Registrado en `ESTANDAR_TRANSVERSAL_T3_RGB.md` (punto16),`PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`. El flujo de producto queda: **cuerpo adulto base T3 sin prendas → ajustar proporciones/morphs → detallar apariencia → vestir y añadir accesorios**. Las mediciones tomadas sobre siluetas vestidas no se usarán como forma anatómica;Sapiens2/ropa debe separar esas zonas o usarse una base sin ropa.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
