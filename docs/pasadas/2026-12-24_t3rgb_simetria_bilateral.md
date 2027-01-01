# Reporte de pasada — 2026-12-24 — T3-RGB: simetría bilateral como prior de inferencia

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; política de uso de simetría corporal para medidas/forme faltantes.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «¿La aplicación toma en cuenta que el cuerpo en general es simétrico y se puede inferir algo de un lado por el otro?»
- **Entrega verificable:** respuesta honesta de estado e incorporación como regla en `ESTANDAR_TRANSVERSAL_T3_RGB.md`,`PLAN_ACCION_T3_RGB.md`,`RUTA_CRITICA_T3_RGB.md`,`ESTADO_ACTUAL.md`;sin cambiar activos ni declarar hecha la inferencia donde no lo está.
- **Prueba de aceptación (SIM-1–SIM-4):**
  - SIM-1: distinguir lo que ya existe (T3 base de huesos simétricos,claves/morphs bilaterales de T3,mirror en algunos entrenamientos) de lo que la app hace hoy (sliders bilaterales;mediciones L/R separadas;la inferencia contralateral aún no está conectada).
  - SIM-2: fijar política: por defecto **prior de simetría bilateral**;si un lado no se puede capturar,se infiere del contralateral observado tras normalizar pose/encuadre anatómico y espejo,con estado `inferido_por_simetria_contralateral`,ancla/lado fuente/incertidumbre.
  - SIM-3: si ambos lados están observados,se conservan por separado y se contrastan;no se promedian a ciegas ni se borra asimetría real. Diferencia pequeña=prior de simetría para regularizar;diferencia robusta=se preserva y se avisa;el usuario puede desbloquear/asimetrar en edición.
  - SIM-4: aplicar a medidas2D/3D,grosores,morphs L/R,apariencia de areolas y recetas;una inferencia por simetría no cuenta como observación directa ni valida gates. No cambia T3/R3;`measurement_fit=false`.
  Se exige4/4 documental. No se implementa todavía el operador de espejado/inferencia en el pipeline en esta pasada.
- **Prueba en la app nativa:** no aplica;respuesta de alcance/política. La implementación futura requerirá prueba nativa.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** T3 base,mirror existente en R1e,registros de medidas L/R. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] SIM-1: separado lo existente (T3 base con huesos L/R simétricos;claves de morphs bilaterales;espejo en algunos experimentos de imputación) de lo que la app hace hoy (sliders bilaterales;mediciones L/R separadas;sin relleno contralateral conectado). PASS.
- [x] SIM-2: fijado prior de simetría e inferencia contralateral con estado,transformación e incertidumbre. PASS.
- [x] SIM-3: si ambos lados se observan,se conservan por separado;no se promedia a ciegas;asimetría robusta se preserva;usuario puede romper simetría al editar. PASS.
- [x] SIM-4: aplica a medidas,controles L/R,apariencias y recetas;lo inferido no cuenta como observación directa ni valida gates;T3/R3 intactos. PASS de política;implementación pendiente y declarada.

## Resultado
- **SIM PASA4/4 documental.** El estándar y el plan incorporan simetría bilateral como prior;estado actual honesto:T3 base y sliders son bilaterales en sus claves,pero la inferencia contralateral automática todavía no está implementada en BODY2/Sapiens2/CP2. No se cambió código ni activos;R6/T3/R3 intactos;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
