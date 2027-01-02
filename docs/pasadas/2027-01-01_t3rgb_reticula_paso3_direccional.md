# Reporte de pasada — 2027-01-01 — Retícula T3 paso 3: filtro direccional generalizado

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — generalización del filtro de candidatos acordada por el usuario. No cambia el solver, los umbrales de pose ni la validación anatómica.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Aplicar dos máscaras allow/forbid por vista deducida de `cam_forward`, con TOP/BOTTOM permitidos pero nunca como comodín, y aplicar el filtro uniformemente a tipos 1, 3 y 4 junto con la normal de pose.»
- **Entrega verificable:** `MotorReticula` guarda la vista deducida y las máscaras allow/forbid; los candidatos de tipos 1, 3 y 4 se aceptan solo si pasan allow/forbid y la normal de pose con τ de horizonte. Tipo 1 no añade preferencia/restricción lateral extra.
- **Prueba de aceptación:** comprobar por código/prueba las reglas de vista frontal, trasera, perfiles y tres cuartos; comprobar en la foto de prueba que no hay objetivos prohibidos y medir la cobertura antes/después; `--tests` y selftest; cámara girada; R1–R6 sin cambios. Clic nativo pendiente.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** harness C headless; clic real nativo pendiente, sin CUA.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. `allow_mask`/`forbid_mask` separadas; `forbid` se comprueba antes que `allow`.
  2. Tabla de vistas correcta para frontal, trasera, perfil izquierdo/derecho y cuatro tres cuartos.
  3. Mismo filtro + normal de pose en tipos 1, 3 y 4; tipo 1 sin filtro lateral extra; tipo 3 con tres vértices y normal de cara; sin usar `tri_view_mask` por índice.
  4. Cobertura y conteos en la foto de prueba, sin objetivos prohibidos.
  5. Cámara girada no frontal funciona con su máscara; tests/selftest y R1–R6 sin cambios.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** registro v3, `motor_reticula_build`, `motor_reticula_view_for_pose`, `raster_t3`, normales de pose, harness C y verificación de correspondencias.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — FILTRO DIRECCIONAL GENERALIZADO; CLIC NATIVO PENDIENTE`

## Pedido literal del usuario

> «Estas cuatro reglas fijadas (allow_mask/forbid_mask, TOP|BOTTOM habilitados con exclusión estricta de cara opuesta, tres cuartos por cuadrante de cam_forward, y filtro uniforme en tipos 1, 3 y 4 sin amputar cabeza/hombros), ya puedes integrarlo en motor_reticula.c. Comparte los resultados de --tests y cobertura en la foto de prueba cuando lo ejecutes.»

## Cambio único

- Se añade la deducción de vista a partir de `cam_forward` normalizado (2D `{0,1,0}`) y se almacenan en `MotorReticula` el id de vista y las máscaras `view_allow_mask` / `view_forbid_mask`; no se duplican arrays de nodos.
- Reglas: TOP/BOTTOM en allow de todas las vistas; forbidden de la cara opuesta; perfiles con umbral 0,707; tres cuartos por signos de `fwd.x`/`fwd.y`; el caso exacto de empate se resolverá de forma determinista y documentada.
- Se elimina la activación solo-frontal y se aplica el filtro direccional a todas las vistas. El filtro estático deja de ser una máscara única: `view_candidate_ok = !(mask & forbid) && (mask & allow) != 0`.
- Tipos 1, 3 y 4: condición estática del vértice (o tres vértices en tipo 3) + normal de pose con `normal_pose · fwd > τ` (τ = 0,10). Tipo 1 no tiene prioridad lateral extra.
- No se tocan umbrales de pose, pesos, geometría, registro v3 ni solver.

## Verificación

- **C1 PASA — allow/forbid separadas.** El filtro comprueba primero `forbid` y después `allow`; `MotorReticula` guarda `view_id`, `view_allow_mask` y `view_forbid_mask`, sin duplicar los 13.380 nodos. En la vista frontal (`allow=61`, `forbid=2`) se rechazan `BACK` (máscara 2), `BACK|LEFT` (18) y `BACK|TOP` (6); se aceptan `FRONT|TOP` (5), `TOP` (4), `BOTTOM` (8) y `LEFT` (16). TOP/BOTTOM no actúan como comodín de espalda.
- **C2 PASA — tabla de vistas.** La prueba de clasificación da `FILTRO_DIRECCIONAL_PASS` en 9 casos: frontal, trasera, perfil izquierdo, perfil derecho, los cuatro tres cuartos y la ruta 2D. La foto de prueba da `view_id=FRONT`, `view_name=FRONT`, `allow=61`, `forbid=2` y `view_filter_active=1`.
- **C3 PASA — filtro uniforme.** Tipos 1, 3 y 4 usan la misma condición de vista y la normal de pose con `normal_pose · fwd <= +0,10`; tipo 3 exige los tres vértices del triángulo y su normal de cara, sin indexar `tri_view_mask` contra `m->tris`. Tipo 1 no recibe una restricción lateral extra ni pesos nuevos.
- **C4 PASA — cobertura y conteos.** En la foto de prueba, vista frontal con τ=0,10: cobertura **88,48 %**, `mask_iou` 0,5553, pares totales **3.655** (tipo 0: 15; tipo 1: 783; tipo 2: 1.078; tipo 3: 1.574; tipo 4: 205). El verificador independiente da 988 objetivos de nodo, **0 con `RET_BACK`** y 0 fuera de máscara; 1.574 objetivos de triángulo, **0 con `RET_BACK`** y 0 fuera de máscara. Comparación: sin filtro 4.058 pares y 88,59 %; paso 2b 3.622 pares y 84,32 %; ahora 3.655 pares y 88,48 %. La cobertura recuperada viene de permitir TOP/BOTTOM manteniendo la exclusión estricta de BACK.
- **C5 PASA — pruebas y límites.** La tabla de vistas no frontal (perfiles y tres cuartos) está probada a nivel de clasificación; no hay una foto real de perfil en esta pasada para medir cobertura. Build RC0, `--tests TODO OK`, selftest RC0 con `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS` y 54 fotogramas. R1–R6 de la retícula no cambian; no se tocan umbrales de pose, pesos, geometría ni registro v3.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La app instalada es [AvatarTrainingSuite.exe](../../dist/AvatarTrainingSuite.exe), SHA-256 `c0b70644d78616a52b4422ba9fd870529740607a1f6e67923d626baaea07c13f`, 1.057.005 B; la anterior `e60cc7b6…` está en `dist/AvatarTrainingSuite.exe.viejo61-20270101`. Resultado de la pasada: **5/6**; no se declara suficiente PRODUCTO.
- **Evidencia:** [VERIFICACION_FILTRO_DIRECCIONAL.json](../references/motor_proporciones/t3_rgb_v2/filtro_direccional_R1/VERIFICACION_FILTRO_DIRECCIONAL.json), [correspondencias](../references/motor_proporciones/t3_rgb_v2/filtro_direccional_R1/correspondencias_despues.csv), [prueba de tabla de vistas](../references/motor_proporciones/t3_rgb_v2/filtro_direccional_R1/view_table_probe.log) y [build](../references/motor_proporciones/t3_rgb_v2/filtro_direccional_R1/build.log).

## Resultado y decisión

- **Resultado del paso 3:** filtro direccional generalizado integrado con `allow_mask`/`forbid_mask`, TOP/BOTTOM permitidos sin comodín de la cara opuesta, tres cuartos por cuadrante y filtro uniforme en tipos 1, 3 y 4 junto con la normal de pose. La foto de prueba queda en 88,48 % de cobertura y 0 objetivos `RET_BACK`.
- **Decisión:** se mantiene τ = 0,10 y no se toca ningún umbral del solver. No se implementó todavía el uso de `RET_FRONT`/`RET_BACK` como anclajes de grosor. Antes de extender la validación a perfiles reales falta una foto de perfil/tres cuartos con puntos de control; la tabla de vistas y el filtro ya están preparados para ella.

## Registro de alcance

- Capa PRODUCTO: filtro de correspondencias del motor; no valida anatomía ni pose. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: filtro de retícula coherente para cualquier ángulo horizontal de cámara.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
