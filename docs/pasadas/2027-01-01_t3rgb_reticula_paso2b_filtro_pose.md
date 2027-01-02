# Reporte de pasada — 2027-01-01 — Retícula T3 paso 2b: filtro estático + normal de pose y tolerancia de horizonte

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — integración del contrato de filtro confirmado por el usuario. No cambia el solver, los umbrales de pose ni la validación anatómica.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Usar la condición estática de la máscara, la normal de la pose actual y una tolerancia de horizonte para no abrir huecos; pasar el registro explícitamente a `motor_reticula_build` y actualizar todos sus llamadores.»
- **Entrega verificable:** firma de `motor_reticula_build` con `const MotorRegistroReticula *reg`; sin estado global de filtro; tipos 1 y 4 filtrados por `view_mask` del vértice y normal de pose del vértice; tipo 3 por máscaras de sus tres vértices y normal de cara en pose. Rechazo dinámico solo si `normal_pose · fwd > +tau_silueta`; se elige tau verificada en [0,05; 0,15].
- **Prueba de aceptación:** la app y todos los builds de producción reciben el registro explícitamente; la compilación pasa; en la foto de prueba no queda ningún objetivo `RET_BACK`; la cobertura se mantiene alrededor de 84 % (sin segunda caída por el filtro de horizonte); con cámara no frontal el filtro no se activa; `--tests` y selftest pasan; R1–R6 no cambian.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** harness C headless; clic real nativo pendiente, sin CUA.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Firma explícita con registro; sin setter/estado global de filtro; todos los llamadores actualizados.
  2. Filtro estático + dinámico en tipos 1/4 y 3/4/3; tipo 3 usa 3 vértices y normal de cara; no indexa `tri_view_mask` contra `m->tris`.
  3. Cero objetivos `RET_BACK` en la foto de prueba.
  4. Cobertura de la foto de prueba en torno a 84 % con la tau elegida en [0,05; 0,15]; se reportan valores de la prueba.
  5. Cámara girada: filtro inactivo. Tests/selftest y R1–R6 sin cambios.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** registro v3, `motor_reticula_build`, `raster_t3`, `motor_t3_eval_kept_pose`, `MotorRegistroReticula`, aplicadores de inferencia/ajuste/refina y harness C.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — FILTRO DE RETÍCULA CON NORMAL DE POSE; CLIC NATIVO PENDIENTE`

## Pedido literal del usuario

> «Confirmo: usa el test dinámico con tolerancia de horizonte (normal_pose · fwd <= +τ_silueta, rechazando solo cuando normal_pose · fwd > +τ_silueta), nunca con < 0 estricto. […] Firma explícita: Pasar const MotorRegistroReticula *reg (o los punteros de view_mask) directamente a motor_reticula_build y actualizar todos sus llamadores para eliminar dependencia de estado global.»

## Cambio único

- Se elimina el estado global de filtro de `motor_reticula` y se recibe `const MotorRegistroReticula *reg` en `motor_reticula_build`. Los aplicadores de inferencia, ajuste de silueta y refinamiento reciben el registro y lo pasan al build; los autotests sin registro pasan `NULL`.
- Se calculan normales de pose actual desde la geometría evaluada del T3: por vértice (área ponderada) para tipos 1 y 4, y por cara para tipo 3.
- Condición estática sin cambios: `(mask & RET_BACK)==0 && (mask & (RET_FRONT|RET_LEFT|RET_RIGHT)) != 0`.
- Condición dinámica: se rechaza solo si `normal_pose · fwd > +MRET_HORIZON_TAU`. `fwd` se normaliza; en 2D es `{0,1,0}` y en 3D es `cam_forward`.
- Tipo 1 y 4: máscara del vértice + normal del vértice en pose. Tipo 3: máscaras de los tres vértices + normal de cara en pose. No se usa `tri_view_mask` por índice.
- No se cambian umbrales de aceptación, pesos, geometría, modelo ni estado persistente.

## Verificación

- **C1 PASA — registro explícito y sin estado global.** `motor_reticula_build` recibe `const MotorRegistroReticula *reg`; se eliminaron `motor_reticula_set_view_filter`, `motor_reticula_clear_view_filter` y los punteros globales. Los llamadores de producción (foto, inferencia, ajuste de silueta y refinador de pose) pasan el registro persistente cargado con el modelo; los autotests sin registro pasan `NULL`. La compilación pasa con todos los llamadores actualizados.
- **C2 PASA — estático + normal de pose.** El filtro se activa en vista frontal estricta (`cam_forward.y` normalizado ≥ 0,9848; 2D `{0,1,0}`). Tipos 1 y 4: `view_mask` del vértice y normal de vértice en pose. Tipo 3: `view_mask` de los tres vértices del triángulo y normal de cara en pose; no se indexa `tri_view_mask` contra `m->tris`. La condición dinámica rechaza solo si `normal_pose · fwd > +τ`; no se usa `< 0` estricto.
- **C3 PASA — cero objetivos `RET_BACK`.** Con τ = 0,10, el verificador sobre la foto de prueba da 1.029 objetivos de nodo, **0 con `RET_BACK`** y 0 fuera de máscara; 1.500 objetivos de triángulo, **0 con `RET_BACK`** y 0 fuera de máscara. RESULTADO `FILTER_PASS`. Total de pares: **4.058 (sin filtro) → 3.853 (estático) → 3.622 (estático + pose)**.
- **C4 PASA — cobertura y barrido de τ.** Cobertura de superficie **84,32 %** con τ = 0,05, 0,10 y 0,15; `mask_iou` 0,5553 sin cambios. Pares de contorno T3: 706 / 750 / 807; pares de superficie 1.500 y respaldos 279 en los tres casos. El barrido completo está en [VERIFICACION_FILTRO_POSE.json](../references/motor_proporciones/t3_rgb_v2/filtro_pose_R1/VERIFICACION_FILTRO_POSE.json). Se elige **τ = 0,10**.
- **C5 PASA — cámara girada, tests y medidas.** Con `cam_forward` girado a 26° (`(0, 0.9, 0.43589)`), el build termina con `filter=0` y no aplica el filtro. Build normal RC0, `--tests TODO OK`, selftest RC0 con `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS` y 54 fotogramas. R1–R6 de la retícula no cambian; no se tocan umbrales de pose, pesos, geometría ni registro v3.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La app instalada es [AvatarTrainingSuite.exe](../../dist/AvatarTrainingSuite.exe), SHA-256 `e60cc7b66aaa5a843ddf94f8d384ad3e1699bcc46c7df7106f72a3b3f3d93e16`, 1.055.262 B; la anterior `07486962…` está en `dist/AvatarTrainingSuite.exe.viejo60-20270101`. Resultado de la pasada: **5/6**; no se declara suficiente PRODUCTO.
- **Evidencia:** [VERIFICACION_FILTRO_POSE.json](../references/motor_proporciones/t3_rgb_v2/filtro_pose_R1/VERIFICACION_FILTRO_POSE.json), [correspondencias τ=0,10](../references/motor_proporciones/t3_rgb_v2/filtro_pose_R1/correspondencias_tau010.csv) y [log de compilación](../references/motor_proporciones/t3_rgb_v2/filtro_pose_R1/build.log).

## Resultado y decisión

- **Resultado del paso 2b:** el filtro definitivo combina la máscara estática y la normal de la pose actual, con tolerancia de horizonte; está integrado con registro explícito en todos los builds de producción. La cobertura se mantiene en 84,32 % y no queda ningún objetivo `RET_BACK` en la foto de prueba.
- **Decisión:** se mantiene τ = 0,10 y no se toca ningún umbral del solver. No se implementó todavía la regla específica para perfiles/tres cuartos ni el uso de `RET_FRONT`/`RET_BACK` como anclajes de grosor. Cualquier ajuste posterior de la tolerancia debe justificarse con más casos; el barrido actual está documentado.

## Registro de alcance

- Capa PRODUCTO: filtro de correspondencias del motor; no valida anatomía ni pose. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: retícula con filtro de superficie frontal + pose, explícito y auditable.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
