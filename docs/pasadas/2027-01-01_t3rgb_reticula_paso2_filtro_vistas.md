# Reporte de pasada — 2027-01-01 — Retícula T3 paso 2: filtro estricto por vista frontal

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — filtro de candidatos de `MotorReticula` expresamente confirmado por el usuario. No cambia la geometría, el modelo, los umbrales de pose ni la validación anatómica.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Si la foto es frontal, `motor_reticula_build` solo permite emparejar vértices con `RET_FRONT | RET_LEFT | RET_RIGHT` y descarta de forma estricta cualquier vértice con `RET_BACK`, incluso `BACK+LEFT` o `BACK+RIGHT`.»
- **Entrega verificable:** filtro en `motor_reticula_build` que, con cámara frontal y las máscaras v3 del registro, excluye del emparejamiento todo vértice/triángulo con `RET_BACK`. Se aplica a los pares de tipo 1, 3 y 4; los tipos 0 (articulaciones) y 2 (contorno observado sin `t3_idx`) quedan fuera del filtro de superficie. El filtro se alimenta del registro v3 cargado y verificado por la app.
- **Prueba de aceptación:** comparar los pares actuales antes del filtro (línea base) con los generados después; verificar que no queda ningún par de tipo 1/3/4 cuyo vértice o triángulo tenga `RET_BACK`. Comprobar que el filtro no se activa cuando la cámara no es frontal. Comprobar que `motor_reticula_build` sigue terminando y que no cambian el solver, los umbrales ni R1–R6. Reportar los pares y la cobertura antes/después sin ocultar una posible pérdida.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** la app cargará el registro v3 y aplicará el filtro en su build de retícula; se verificará por harness C headless. El clic físico en la ventana nativa queda pendiente y no se usará CUA.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Filtro activo en cámara frontal; no se emparejan vértices/triángulos con `RET_BACK`.
  2. Tipos 1, 3 y 4 filtrados; los tipos 0 y 2 no se alteran por esta regla.
  3. Línea base con pares `RET_BACK` > 0 y resultado posterior con 0; conteos antes/después reportados.
  4. Cámara no frontal: el filtro no se activa (el caso de perfil/tres cuartos queda sin la exclusión estricta hasta definir su regla).
  5. Tests/selftest y R1–R6 sin cambios.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** `motor_reticula_build`, `MotorPair`, registro v3 (`view_mask`, `tri_view_mask`), `motor_reticula_write`, harness C, `motor_reticula`/`motor_t3` actuales y build/selftest.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — FILTRO FRONTAL DE MOTORRETICULA; CLIC NATIVO PENDIENTE`

## Pedido literal del usuario

> «Sí, confirmo: un punto RET_BACK | RET_LEFT (o RET_BACK | RET_RIGHT) debe quedar fuera de forma estricta en vista frontal. […] Los vértices que forman el verdadero contorno exterior en vista frontal tienen n_depth ≥ −τ y |nx| > τ, por lo que caen en RET_LEFT, RET_RIGHT, RET_FRONT | RET_LEFT o RET_FRONT | RET_RIGHT (ninguno lleva RET_BACK). Descartar todo lo que contenga RET_BACK limpia la frontera sin dejar huecos en la silueta.»

## Cambio único

- `motor_reticula_build` recibe el estado del filtro desde el registro v3 cargado por la app: punteros de `view_mask` y `tri_view_mask`.
- El filtro se activa solo si la cámara es frontal estricta según `cam_forward`: en 2D `fwd={0,1,0}`; en 3D se normaliza `cam_forward` y se exige `fy >= 0,9848` (≈10°). En perfiles o tres cuartos no se activa en esta pasada.
- Regla de candidato: `(mask & RET_BACK) == 0` y `(mask & (RET_FRONT|RET_LEFT|RET_RIGHT)) != 0`. Se aplica a nodos (tipos 1 y 4) y a triángulos (tipo 3). El tipo 3 rechazado cae al respaldo de vértice permitido; el tipo 4 elige el vértice permitido más cercano, no simplemente elimina el par.
- Los pares de tipo 0 (articulaciones) y 2 (contorno observado sin `t3_idx`) no usan esta máscara de superficie.
- No se tocan geometría, máscaras, anclas, umbrales de pose ni gates.

## Verificación

- **C1 PASA — filtro frontal activo.** La app escribe `view_filter_active=1` en `correspondencias_c_resumen.json`. El verificador final da `FILTER_PASS`: **0** pares de nodo con `RET_BACK` y **0** triángulos con algún vértice `RET_BACK`. La cámara medida es frontal: `cam_forward=(0,001023, 0,997556, 0,069861)`.
- **C2 PASA — tipos filtrados.** Los 15 pares de articulación (`tipo 0`) y los 1.078 de contorno observado sin `t3_idx` (`tipo 2`) quedan intactos. Se filtran los tipos 1 y 4 por la `view_mask` del vértice T3 y el tipo 3 por las máscaras de sus tres vértices. El motor tiene 36.972 triángulos totales y el registro v3 26.756 del cuerpo; 16 triángulos difieren de conjunto respecto a la anotación, por eso el tipo 3 se comprueba sobre los vértices reales del triángulo del motor y no por el índice de `tri_view_mask`.
- **C3 PASA — antes/después.** Pares totales: **4.058 → 3.853**. Tipo 1: 1.186 → 981; tipo 3: 1.576 → 1.500; tipo 4: 203 → 279 (los respaldos pasan a vértices permitidos o no se añaden). Verificador sobre los pares: nodos comprobados 1.389 → 1.260; nodos con `RET_BACK` **182 → 0**; nodos fuera de la máscara permitida 230 → 0. Triángulos comprobados 1.576 → 1.500; triángulos con algún vértice `RET_BACK` **2 → 0**; triángulos fuera de la máscara permitida 76 → 0. La cobertura de superficie baja de **88,59 % → 84,32 %** (sigue por encima del 75 % provisional); `mask_iou` no cambia (0,5553 en esta foto, ya por debajo del 0,91 de la pasada). La caída adicional se debe a que la regla estricta exige FRONT/LEFT/RIGHT en cada vértice del triángulo y descarta también los triángulos cuyos vértices son solo TOP/BOTTOM. No se cambia el umbral.
- **C4 PASA — fuera de frontal no se activa.** Con la misma retícula e imagen y `cam_forward` girado a 26° (`(0, 0.9, 0.43589)`), el build termina con `filter=0` y pares 4.173; no se aplica la exclusión estricta fuera de la vista frontal.
- **C5 PASA — sin regresión.** Build normal RC0, `--tests TODO OK`, selftest RC0 con `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS` y 54 fotogramas. R1–R6 de la retícula y el registro v3 no cambian; no se tocan umbrales de pose, pesos, geometría ni el solver.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La app instalada es [AvatarTrainingSuite.exe](../../dist/AvatarTrainingSuite.exe), SHA-256 `07486962b042392fa5829f98979ae18504c0fedf9d8b3a71fd42ba5bc24d0360`, 1.052.842 B; la anterior `f1b57d51…` está en `dist/AvatarTrainingSuite.exe.viejo59-20270101`. Resultado de la pasada: **5/6**; no se declara suficiente PRODUCTO.
- **Evidencia:** [VERIFICACION_FILTRO_VISTAS.json](../references/motor_proporciones/t3_rgb_v2/filtro_vistas_R1/VERIFICACION_FILTRO_VISTAS.json), [correspondencias antes](../references/motor_proporciones/t3_rgb_v2/filtro_vistas_R1/correspondencias_antes.csv), [correspondencias después](../references/motor_proporciones/t3_rgb_v2/filtro_vistas_R1/correspondencias_despues.csv) y [log de compilación](../references/motor_proporciones/t3_rgb_v2/filtro_vistas_R1/build.log).

## Resultado y decisión

- **Resultado del paso 2:** el filtro frontal estricto está integrado en `motor_reticula_build` y activo en la app; elimina todos los pares y triángulos que tocaban geometría `RET_BACK` en la foto de prueba. Los tipos 0 y 2 no se alteran. El filtro se apaga fuera de la vista frontal.
- **Decisión:** se mantiene la regla confirmada por el usuario. No se ha implementado todavía la regla para perfiles/tres cuartos ni el uso de `RET_FRONT`/`RET_BACK` como anclajes de grosor. La bajada de cobertura se registra para que el usuario decida si la regla de tipos permitidos debe excluir solo `BACK` o mantener también la exclusión de TOP/BOTTOM-only. No se toca el umbral de 75 %.

## Registro de alcance

- Capa PRODUCTO: filtro de correspondencias del motor; no valida pose ni anatomía. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: `MotorPair` deja de emparejar superficie trasera en cámara frontal.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
