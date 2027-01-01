# Reporte de pasada — 2026-12-23 — T3-RGB: tamaño editable, corrección posterior y uso parcial de medidas

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; requisito de edición del personaje:el tamaño debe poder corregirse después y el usuario no tiene por qué aplicar todas las medidas.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «¿Cómo se podrá modificar el tamaño? ¿Se puede corregir después por el usuario? Lo más probable es que no use todas las medidas porque quiere algo a la medida.»
- **Entrega verificable:** registrar el contrato de edición no destructiva y aplicación parcial en `ESTANDAR_TRANSVERSAL_T3_RGB.md`,`PLAN_ACCION_T3_RGB.md`,`RUTA_CRITICA_T3_RGB.md`;sin implementar aún UI ni cambiar código/activos.
- **Prueba de aceptación (EDIT-1–EDIT-4):**
  - EDIT-1: separar **tamaño global** (escala uniforme) de **proporciones/forma** (morphs locales). La escala global modifica altura/tamaño conservando relaciones;los morphs cambian partes relativas.
  - EDIT-2: todo valor estimado desde la imagen es una **propuesta inicial**,no un candado. Cada parámetro guarda `valor_inicial`, `confianza/incertidumbre`, `valor_usuario`, `bloqueado`, `origen`;el usuario puede sobrescribir,cambiar o dejar como estaba,uno por uno.
  - EDIT-3: **aplicación parcial**: el usuario elige qué medidas/morphs usar;los no seleccionados quedan en la base/plantilla/receta previa o en un valor manual. No se obliga a aceptar las82 claves ni todas las medidas inferidas. El resultado se marca `personalizado` y se conserva su linaje.
  - EDIT-4: lo guardado/exportado es el estado editado del personaje;la referencia/receta original permanece reutilizable. Cambiar el tamaño después no invalida el personaje ni obliga a repetir el análisis. No se confunde “parecido a referencia” con “edición válida”;no se cambian gates por esta regla.
  Se exige4/4 documental. La implementación real de sliders/editor se planifica para CP7+;no se declara hecha.
- **Prueba en la app nativa:** no aplica todavía;es contrato de arquitectura. La futura prueba de edición real será obligatoria para declarar producto.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** CharacterSpec3D,biblioteca de recetas,regla proporcional. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] EDIT-1: separadas escala global uniforme (tamaño) y morphs locales (forma). PASS.
- [x] EDIT-2: estimación como propuesta inicial;cada parámetro guarda valor inicial/confianza/valor usuario/bloqueo/origen;corrección posterior libre. PASS.
- [x] EDIT-3: aplicación parcial obligatoria;lo no elegido conserva base/receta/valor manual;resultado personalizado con linaje. PASS.
- [x] EDIT-4: guardado conserva overrides;receta/referencia original reutilizable;no cambia gates ni se confunde parecido con edición. PASS.

## Resultado
- **EDIT PASA4/4 documental.** Registrado como punto18 del estándar y en plan/estado: el tamaño y las proporciones serán siempre editables después;la estimación desde imagen no es un candado y el usuario podrá aplicar sólo las medidas que desee. La implementación de sliders/overrides/importación parcial queda en CP7+;no se declara UI hecha.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
