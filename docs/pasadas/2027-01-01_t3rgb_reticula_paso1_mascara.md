# Reporte de pasada — 2027-01-01 — Retícula T3 paso 1: clasificación por máscara de bits

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — corrección expresamente indicada por el usuario del registro de orientación de la retícula. No cambia el solver, los umbrales de pose ni la validación anatómica.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Clasificar cada vértice/triángulo sin ambigüedades usando la pose neutra y normales, con máscara de bits y sin un enum excluyente.»
- **Entrega verificable:** registro v3 de la retícula T3 con `view_mask` (uint8) por vértice y por triángulo, con bits `RET_FRONT`, `RET_BACK`, `RET_TOP`, `RET_BOTTOM`, `RET_LEFT`, `RET_RIGHT`; normales en reposo y ancla al vértice T3. Sin clasificación principal excluyente.
- **Prueba de aceptación:** 13.380 vértices y 26.756 triángulos con al menos una bandera; conteos por bandera y multibandera; casos concretos (talón trasero, punta frontal, planta inferior, cabeza superior, hombro frontal+superior, brazo frontal+lateral); verificación de anclas y pose; tests y selftest; medidas R1–R6 sin cambios. Clic nativo pendiente si no se usa CUA.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** carga del registro v3 y escritura de medidas en harness C headless; sin CUA. La app instalada se actualizará por renombrado.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Registro v3 con vértices, triángulos, normales y anclas; sin enum de dirección principal.
  2. Todos los vértices y triángulos tienen `view_mask` distinta de cero; suma de cada bandera y multibandera registrada.
  3. Casos concretos y transiciones multi-bandera correctos.
  4. La pose sigue moviendo los vértices anclados con error <= 1e-5 m.
  5. Tests/selftest y medidas R1–R6 sin cambios.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** `tools/trazo_registro_reticula_bin.py`, `motor_registro_reticula.c/.h`, `motor_t3_eval_kept_pose`, `motor_t3_pose_fit_3d`, `motor_registro_reticula_autotest`, harness C y build/selftest.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — RETÍCULA T3 CON MÁSCARA DE BITS; CLIC NATIVO PENDIENTE`

## Pedido literal del usuario

> «1. Cómo clasificar cada vértice/triángulo sin ambigüedades… Usa la pose neutra (kept_xyz / Basis) y las normales de superficie… Representación por máscara de bits (uint8_t view_mask): En lugar de un solo enum excluyente, usa una máscara de bits (RET_FRONT, RET_BACK, RET_TOP, RET_BOTTOM, RET_LEFT, RET_RIGHT), porque los vértices de transición (como el borde lateral del torso o los hombros) pertenecen simultáneamente a frontal + lateral o frontal + superior.»

## Cambio único

- Se sustituye el registro v2 con `primary` + `direction` por un registro v3 que guarda únicamente `view_mask` por vértice y por triángulo. Las banderas son las definidas por el usuario.
- Convención: pose neutra y normal exterior media por vértice/triángulo. En T3, `X` es lateral (izquierda de imagen frontal = -X), `Z` es altura, y el frente es `-Y`, por lo que `n_depth = -n_y` (positivo hacia delante).
- Reglas: `FRONT` si `n_depth > τ`, `BACK` si `n_depth < -τ`; `TOP/BOTTOM` si `|n_z|` es la componente dominante y supera τ; `LEFT/RIGHT` si `|n_x|` supera τ y domina sobre `|n_depth|`, con el signo del vértice/centroide `x` respecto a `x=0`. τ = 0,35.
- No se tocan geometría, anclas, solver, umbrales de pose ni gates.

## Verificación

- **C1 PASA — registro v3.** [`reticula_modelo_registro.bin`](../../assets/models/motor/reticula_modelo_registro.bin) mide 1.231.152 B y tiene SHA-256 `74c358cdedf62afe…`. Carga 13.380 nodos, 40.134 aristas, 26.756 triángulos, 13.380 anclas únicas y `view_mask` por vértice y por triángulo. La verificación C contra el `.bin` del motor dio `geom_err_m=0.000000715`. El metadato v3 está en [RETICULA_MODELO_REGISTRO_V3.json](../references/motor_proporciones/t3_rgb_v2/reticula_mascara_R1/RETICULA_MODELO_REGISTRO_V3.json) y ya no contiene `primary` ni una dirección principal excluyente.
- **C2 PASA — cobertura de la máscara.** Vértices (13.380 marcados): **FRONT 5.466, BACK 3.130, TOP 1.060, BOTTOM 1.318, LEFT 3.319, RIGHT 3.321**; **4.027** con más de una bandera. Triángulos (26.756 marcados): **FRONT 10.856, BACK 6.262, TOP 2.165, BOTTOM 2.719, LEFT 6.611, RIGHT 6.620**; **8.093** con más de una bandera. La regla usada es τ = 0,35; `TOP/BOTTOM` exige que la componente vertical sea dominante sobre X y profundidad; `LEFT/RIGHT` exige que |n_x| supere τ y domine sobre |n_depth|, con el signo de la posición `x` del vértice (o del centroide del triángulo).
- **C3 PASA — casos y transiciones.** Talones `TV05846` y `TV12443`: `BACK`; punta `TV04934`/`TV11552`: `FRONT`; planta `TV06267`/`TV12864`: `BOTTOM`; cabeza `TV00882`: `TOP`; espalda `TV03931`: `BACK`; pecho `TV08473`: `FRONT`; muslo `TV04313`: `BACK|LEFT` y `TV10943`: `BACK|RIGHT`; `TV06712`: `FRONT|TOP`; `TV03570`: `FRONT|LEFT`; `TV10238`: `FRONT|RIGHT`. Cada caso conserva normal y `anchor_kept`.
- **C4 PASA — el anclaje sigue funcionando.** Con la pose real de la foto de prueba: `fitted=1`, `ok=1`, `cam_3d=1`, RMS **14,2799 px**, máximo **36,6575 px**. Se movieron **12.993 de 13.380 nodos**; desplazamiento máximo **0,575271 m**, medio **0,156142 m**. La comparación de los 13.380 nodos con `motor_t3_eval_kept_pose` en su vértice anclado dio **error 0,000000 m**. La máscara no cambia con la pose.
- **C5 PASA — sin regresión.** `--tests TODO OK`; selftest RC0 con `MOTOR_T3_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `version=3 anchors=13380` y 54 fotogramas. Las medidas R1–R6 de la retícula no cambian (R1 0,306785; R2 0,312270; R3 muslo 0,187775; R4 cintura 0,249359; R6 0,013697). El harness de la app escribió `RETICULA_MODELO_MEDIDAS.json` con `registry_version=3` y el bloque `views` con conteos de vértices y triángulos.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La app instalada es [AvatarTrainingSuite.exe](../../dist/AvatarTrainingSuite.exe), SHA-256 `f1b57d5148520b8c78986cd8ec05cb9f30678559d5b6ea6d1e6f8b3752da61bb`, 1.052.486 B; la anterior `f6ad74f7…` está en `dist/AvatarTrainingSuite.exe.viejo58-20270101`. Resultado de la pasada: **5/6**; no se declara suficiente el criterio de producto.
- **Evidencia visual:** [máscara de orientación](../references/motor_proporciones/t3_rgb_v2/reticula_mascara_R1/reticula_mascara_orientaciones.png) y [anclaje reposo/pose](../references/motor_proporciones/t3_rgb_v2/reticula_mascara_R1/reticula_mascara_anclaje_reposo_posado.png). Resumen y CSV: [RETICULA_MODELO_ETIQUETADA.json](../references/motor_proporciones/t3_rgb_v2/reticula_mascara_R1/RETICULA_MODELO_ETIQUETADA.json) y [RETICULA_MODELO_ETIQUETADA.csv](../references/motor_proporciones/t3_rgb_v2/reticula_mascara_R1/RETICULA_MODELO_ETIQUETADA.csv).
- **Nota de fuente.** El `.blend` actual cambió después de la anotación, pero el `.bin` del motor sigue siendo el mismo y el registro se verificó contra él con error 7,15e-7 m. Copia del registro v2 anterior en `build/backup_reticula_mascara_20270101/`.

## Resultado y decisión

- **Resultado del paso 1:** la retícula T3 usa una máscara de bits sin etiqueta principal; vértices y triángulos están clasificados y anclados al T3. Se verificó el movimiento con una pose real sin modificar la geometría.
- **Decisión:** este paso queda cerrado en lo verificado en C; no se ha escrito todavía el paso 2 ni el emparejamiento retícula-foto. No se tocarán umbrales, pesos ni gates hasta que el usuario indique el siguiente paso.

## Registro de alcance

- Capa PRODUCTO: datos y clasificación de la retícula; no valida pose ni anatomía. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: retícula T3 con máscara de orientación sin ambigüedad y anclas a vértices.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
