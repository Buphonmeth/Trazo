# Reporte de pasada — 2026-12-23 — T3-RGB: detalles y valores reutilizables entre personajes

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3/T4`, rama B; requisito transversal de reutilización de parámetros entre personajes.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Además debemos hacer que los detalles y valores los podamos usar entre diferentes personajes para generar personajes nuevos.»
- **Entrega verificable:** registrar el contrato de **biblioteca de presets/recetas reutilizables** en `ESTANDAR_TRANSVERSAL_T3_RGB.md`, `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`;sin implementar todavía UI ni mutar activos.
- **Prueba de aceptación (REC-1–REC-4):**
  - REC-1: separar identidad de un personaje concreto (CharacterSpec3D) de **recetas reutilizables** con id/version/kind/values/constraints/provenance/confidence/license.
  - REC-2: permitir reutilizar valores por tipo: morphs corporales proporcionales, apariencia (piel/ojos/pelo/colores), materiales/patrones, prendas/cortes, accesorios, poses;no píxeles de identidad.
  - REC-3: operaciones futuras: extraer/registrar/listar/aplicar/componer sobre otro personaje con comprobación de compatibilidad de base,reglas de clamp/conflicto y trazabilidad de receta;poder generar personajes nuevos combinando recetas de varias fuentes.
  - REC-4: límites: no copiar biometría/identidad ni usar fotos de personas reales sin permiso;no aplicar morphs ajenos sin mapa de compatibilidad;no promediar como verdad;no implica UI/aprobación;T3/app/R3 intactos.
  Se exige4/4 documental.
- **Prueba en la app nativa:** no aplica;contrato de arquitectura.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** CharacterSpec3D existente (`tools/trazo_character.py`). **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] REC-1: separación CharacterSpec3D ↔ recetas reutilizables con esquema mínimo documentado. PASS.
- [x] REC-2: tipos reutilizables definidos: cuerpo/morfos,apariencia,materiales/patrones,prenda,cortes,accesorios,poses;no píxeles de identidad. PASS.
- [x] REC-3: operaciones futuras y reglas de compatibilidad/clamp/trazabilidad/composición documentadas. PASS.
- [x] REC-4: límites de privacidad/compatibilidad y estado técnico intacto. PASS.

## Resultado
- **REC PASA4/4 como requisito registrado.** Quedó en `ESTANDAR_TRANSVERSAL_T3_RGB.md`, `PLAN_ACCION_T3_RGB.md` y `ESTADO_ACTUAL.md`. La siguiente implementación de software debe añadir una biblioteca versionada de recetas (p.ej.`RecetaDetalle`/`DetailPreset`) y hacer que `CharacterSpec3D` la referencie y se puedan componer personajes nuevos. No se modificaron activos,app ni R3 en esta pasada documental.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
