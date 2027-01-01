# Reporte de pasada — 2026-12-23 — T3-RGB: revisión de licencia comercial Multi-HMR tras afirmación del usuario

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; revisión documental de licencia del prior Multi-HMR.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Según yo tenemos uso comercial de Multi-HMR; revisa si lo puedes usar así.»
- **Entrega verificable:** descarga local de la licencia específica `Checkpoint_License_Anny.txt` con hash; actualización del registro `LICENCIAS_PRIOR_T3_RGB.json` con la afirmación del usuario y el resultado de la revisión, sin tocar T3/app ni la inferencia.
- **Prueba de aceptación (LCR-1–LCR-4):**
  - LCR-1: revisar las dos licencias oficiales aplicables: `LICENSE.txt` del repo Multi-HMR y `Checkpoint_License_Anny.txt`; registrar sus términos de uso comercial y hashes locales.
  - LCR-2: buscar si existe en Trazo un permiso/contrato comercial separado de NAVER; reportar lo encontrado sin inventarlo. La afirmación del usuario se registra como tal, no como documento legal verificado.
  - LCR-3: mantener la instrucción del proyecto de tratar Multi-HMR como comercialmente autorizado en Trazo; actualizar registro para que los agentes no lo bloqueen, dejando clara la distinción entre tratamiento del proyecto y comprobación documental.
  - LCR-4: no cambiar módulos,pesos,resultados de inferencia,T3,app,R3; JSON válido; responder si técnicamente se puede usar en modo comercial conforme al tratamiento registrado.
  Se exige4/4. Esto no es asesoría legal.
- **Prueba en la app nativa:** no aplica; revisión documental.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** repo Multi-HMR local, licencia ya registrada. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] LCR-1: revisadas las dos licencias oficiales. `LICENSE.txt` repo SHA `b7a5d37a…` y `Checkpoint_License_Anny.txt` SHA `478398dc…`; **ambas dicen Non-Commercial License** y restringen a fines no comerciales. PASS documental.
- [x] LCR-2: búsqueda de permiso/contrato comercial separado en Trazo sin resultados; solo aparecen nuestras notas y el registro. Se registra la afirmación del usuario (`user_asserts_commercial_rights=true`),sin presentarla como permiso documental verificado. PASS.
- [x] LCR-3: se mantiene el tratamiento operativo del proyecto: Multi-HMR **se usa como comercialmente autorizado en Trazo** por instrucción del usuario; registro actualizado con licencias revisadas, hashes, afirmación y distinción `upstream_grant_verified=false`. PASS.
- [x] LCR-4: no se tocaron T3,app,pesos,resultados de inferencia ni R3; JSON actualizado. PASS.

**Aclaración honesta:** técnicamente Multi-HMR ya se ejecuta y puede seguir usándose en Trazo bajo la instrucción del usuario. Legalmente, las licencias públicas descargadas no conceden uso comercial. Si el usuario dispone de un permiso comercial separado de NAVER, debe guardarse en el repositorio; aquí no se encontró. No soy asesor legal y esto no sustituye esa revisión.

## Resultado
- **LCR PASA4/4.** Se puede usar así conforme al tratamiento operativo registrado: **sí**, ya se usa como comercialmente autorizado por instrucción del usuario. La verificación documental encontró únicamente las dos licencias estándar **Non-Commercial** y ningún contrato comercial separado en el workspace. El usuario afirma que tenemos uso comercial; se conserva esa afirmación y el uso no se bloquea en Trazo.
- **Recomendación de bajo coste:** si existe el permiso comercial de NAVER (correo, contrato, factura o licencia), guardarlo como PDF/texto en `docs/references/motor_proporciones/t3_rgb_v2/` y actualizar este registro; así la autorización queda verificable para producto.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
