# Reporte de pasada — 2027-01-01 — Paso 4B: freno de profundidad oculta

> **Actualización posterior (2027-01-01):** el cierre experimental calibra
> `alpha_depth=0,5` y sustituye el valor inicial `1,0` de esta pasada. Ver
> [cierre experimental](2027-01-01_t3rgb_paso4b_cierre_experimental.md).
> Los resultados de abajo se conservan como registro histórico de la primera
> activación.

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — mejora del solver de morfos acordada por el usuario. No cambia el modelo, la retícula, los umbrales de pose ni las puertas de aceptación.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Aplicar la Fase 4B: penalizar en la diagonal del Hessiano las claves cuya energía se concentra en el eje oculto de la vista, manteniendo la recuperación de las claves visibles.»
- **Entrega verificable:** `rho_depth(j)` calculado desde `body_key_deltas`; penalización `H[j][j] += lambda * alpha_depth * rho_depth(j)` según el eje oculto deducido de `cam_forward`; diagnóstico JSON por clave; prueba sintética mixta de una clave visible y una clave de profundidad pura.
- **Prueba de aceptación:** la prueba mixta debe recuperar la dosis visible con error absoluto < 0,05 y mantener la clave de profundidad pura a menos de 0,05 de su valor base 0; el eje oculto debe ser Y en frontal/trasera y X en perfil; deben seguir pasando identidad, dosis conocida, apply, rollback, gate de pose, `--tests` y selftest; no deben cambiar `lambda`, umbrales, R1–R6 ni la Fase 4A. Clic nativo: pendiente si no se usa CUA.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** inferencia/harness C headless y app instalada. El clic real nativo queda pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos definidos:
  1. Cálculo de `rho_depth(j)` desde `body_key_deltas` sobre kept, con `ε=1e-12 m²`.
  2. Eje oculto correcto: Y para 2D, frontal y trasera; X para perfil; tres cuartos por componente dominante de `cam_forward`.
  3. Penalización aditiva exacta en la diagonal, con `lambda`, base y 4A intactos.
  4. Prueba sintética mixta: clave visible recupera su dosis y clave de profundidad pura permanece cerca de 0.
  5. Pruebas sintéticas existentes y foto de prueba sin regresiones críticas.
  6. Clic real nativo.
  Se exige 6/6 para cerrar la puerta de producto; sin CUA el máximo es 5/6 y se declara pendiente.
- **Herramientas existentes que reutilizo:** `body_key_deltas`, `motor_inferencia_morfos_build_ex`, `motor_inferencia_morfos_key`, `motor_reticula_build`, `inf_build_ex_impl`, la normal de pose y el peso direccional 4A, el autotest sintético y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`FASE 4B IMPLEMENTADA Y VERIFICADA — 5/6; FRENO DE PROFUNDIDAD OCULTA ACTIVO`

## Pedido literal del usuario

> «Ahora que la Fase 4A está consolidada, cuando quieras activar la Fase 4B para evitar que claves con mucha energía en profundidad (Y) y poca huella en la silueta frontal (X, Z) se sobreajusten: […] E_depth(j) se calcula directamente desde los deltas en reposo del .bin (m->key_deltas sobre kept_xyz) […] H[j][j]+=lambda·alpha_depth·rho_depth(j) […] Y si la cámara fuera de perfil fwd.x dominante, el eje oculto sería X en lugar de Y, intercambiando Δy² ↔ Δx² […] Añadir una prueba sintética de dosis mixta (1 clave visible + 1 clave de profundidad pura en vista frontal) para verificar que la clave de profundidad pura permanece cerca de 0 mientras la visible recupera su dosis exacta.»

## Punto de partida

- Fase 4A consolidada en el commit `297a596`; app instalada con SHA `0863E677…`.
- `MotorT3` ya guarda `body_key_deltas` con layout `[clave][vértice kept][3]` en metros, y `key_values` con el estado base.
- `inf_build_ex_impl` ya construye `H`, `g`, aplica Huber y el peso direccional 4A, y regulariza la diagonal con `H[j][j] *= (1 + lambda) + 1e-12`.
- La Fase 4B no está implementada: no hay `rho_depth`, `alpha_depth` ni penalización anisótropa.

## Cambio único

- Se añade un helper que calcula `rho_depth(j)` desde `body_key_deltas` sobre kept: `Σ Δy² / (Σ(Δx²+Δz²)+ε)` en vista frontal/trasera; en perfil se intercambian X e Y (`Σ Δx² / (Σ(Δy²+Δz²)+ε)`).
- Se fija `α_depth = 1,0` como valor inicial documentado, porque el usuario no especificó otro; `ε = 1e-12 m²`. Ambos quedan registrados en el resultado, no se cambia `lambda` base.
- Se añade a la diagonal `H[j][j] += lambda * alpha_depth * rho_depth(j)` después de la regularización base, sin modificar `g` ni la Fase 4A.
- Se añade una prueba sintética mixta con `measure-thigh-circ-incr` (visible) y `trazo_mama_retraer_polo_inferior_v1` (profundidad pura, valor base 0), con y sin 4B para diagnóstico.
- No se toca el modelo `.bin`, la retícula, los umbrales de pose, `lambda`, la geometría, R1–R6 ni la app fuera de `motor_inferencia_morfos.c/.h`.
- Copia de seguridad: `build/backup_paso4b_20270101/`.

## Verificación

- **C1 PASA — `rho_depth` desde los deltas del `.bin`.** `inf_rho_depth` recorre `body_key_deltas` sobre los 13.380 vértices kept y calcula `rho_depth = Σ(hidden²) / (Σ(plano visible²) + ε)`, con `ε=1e-12 m²`. En frontal/trasera/2D el eje oculto es Y: `ΣΔy² / (Σ(Δx²+Δz²)+ε)`. En perfil es X: `ΣΔx² / (Σ(Δy²+Δz²)+ε)`. El valor queda en el JSON por clave como `rho_depth`.
- **C2 PASA — selección de eje oculto.** `inf_depth_hidden_axis` normaliza `cam_forward`: si `|fwd.x| > |fwd.y|` oculta X; en el resto, incluido 2D `(0,1,0)`, oculta Y. La prueba `MOTOR_INFERENCIA_DEPTH_AXES` da **9/9 PASS**: frontal, trasera, perfil izquierdo/derecho, cuatro tres cuartos y 2D. Para una clave con `Δy=0`, `rho_shoulder_y=0` y `rho_shoulder_x=7,93704207e11`, lo que comprueba el intercambio X/Y.
- **C3 PASA — penalización aditiva sin tocar `lambda` base.** En la diagonal se conserva `H[j][j] = H[j][j] * (1 + lambda) + 1e-12` y después se suma `H[j][j] += lambda * alpha_depth * rho_depth(j)`. No se modifica `g`, la Fase 4A, `lambda` ni los umbrales. Se fija `alpha_depth=1,0` como valor inicial documentado, porque el diseño no indicó otro; el valor y `ε` quedan en el JSON. La regularización base del código actual es multiplicativa, no `+= lambda`; no se cambió.
- **C4 PASA — prueba sintética mixta.** Clave visible `measure-thigh-circ-incr` (objetivo 0,5) y clave de profundidad pura `trazo_mama_retraer_polo_inferior_v1` (base 0, `Δx=Δz=0`, `rho_depth=171.800.112`, `jac_rms_px=0`). Resultado con 4B: `status=1`, visible **0,46839416** (error 0,03160584 < 0,05), profundidad **0,00000000** (delta 0), `rho_vis=0,765698135`, `penalty_depth=1.718.001,12`, eje Y, `alpha_depth=1,0`. La visible conserva una mejora de RMS no ponderado 0,962108 → 0,552689 px y `d3_mean_m=0,00009055`.
  - Control con `alpha_depth=0`: visible 0,46839458, profundidad 0, `penalty_depth=0`. La 4B cambia la visible en `-4,2e-7` y no cambia la profundidad.
  - **Límite de la prueba:** la clave de profundidad pura tiene `jac_rms_px=0`, así que el solver sin 4B también la deja en 0. La prueba verifica que la penalización no induce movimiento en profundidad no observable y que la visible se recupera; no demuestra por sí sola una reducción en una clave con sensibilidad 2D no nula.
- **C5 PASA — sin regresiones en lo existente.** Build RC0; `--tests`: `TODO OK`; selftest RC0 con 54 fotogramas. `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`; `MOTOR_INFERENCIA_DEPTH_AXES ... result=PASS`, `MOTOR_INFERENCIA_MIXED ... result=PASS`.
  - Identidad: `status=0`, `ya_alineado`, RMS 0,501285 → 0,501285; deltas 0.
  - Dosis conocida: `status=1`; muslo 0,46839416 (objetivo 0,5; error 0,03160584) y pantorrilla 0,30273411 (objetivo 0,3; error 0,00273411). Frente a 4A, muslo 0,46839458 → 0,46839416 y pantorrilla 0,30273530 → 0,30273411; el RMS no ponderado después pasa de 0,568340 a 0,568339.
  - Apply: `applied=1`, RMS 1,429 → 0,749, neto 47,6 %. Rollback: `applied=0 rollback=1`, RMS 1,429 → 2,800, restaurado. Gate de pose rechazada: PASS.
  - Complexión: `ran=1 status=0 nkeys=10 ncons=906 reason=ya_alineado`; no se rompe la abstención existente.
  - Foto de prueba: sigue `status=1`, 10 claves, 413 restricciones, `alpha_depth=1,0`, `depth_regularization_enabled=1`, eje `Y`. La única propuesta que cambia es `measure-hips-circ-incr`: 0,72543144 → 0,72542876 (-0,00000268); las otras nueve no cambian. RMS no ponderado 15,471306 → 13,709135 (11,3899 %) y ponderado 11,355224 → 9,822671 (13,4965 %) quedan iguales a 4A. `d3_mean_m` pasa de 0,00345595 a 0,00345594; `d3_max_m` sigue 0,02190685.
  - Valores `rho_depth` / `depth_penalty_diag` en la foto: waist-decr 11,5874872 / 0,463499486; bust-incr 2,66323376 / 0,10652934; hips-incr 0,537484288 / 0,0214993712; thigh-incr 0,765698135 / 0,0306279249; calf-incr 1,41288531 / 0,0565154143; shoulder-decr 0 / 0. El efecto sobre claves con sensibilidad 2D es pequeño con `alpha_depth=1`.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA ni se hizo clic físico. La pasada queda **5/6** y no se declara cumplida la puerta de producto nativo.

Evidencia local: `docs/references/motor_proporciones/t3_rgb_v2/inferencia_morfos_c_paso4b_R1/VERIFICACION_PASO4B.json`, con copias de los JSON de identidad, dosis, complexión, mixta, control sin 4B y foto antes/después. La app compilada e instalada es `dist/AvatarTrainingSuite.exe`, SHA `D4C14C4A19D22C9800FF8A79460EAAE36ECD641C73CD1DF221556D226025B146`, 1.064.360 B; la versión 4A `0863E677…` quedó en `dist/AvatarTrainingSuite.exe.viejo63-20270101`.

## Resultado y decisión

- **Fase 4B implementada y activada.** La diagonal del Hessiano incorpora el freno anisótropo y el JSON registra `rho_depth`, `depth_penalty_diag`, `alpha_depth`, `depth_regularization_enabled` y el eje oculto. Se conserva la 4A y el freno no altera la base multiplicativa de `lambda`.
- **Prueba mixta:** la clave visible recupera 0,46839416 frente a 0,5 y la clave de profundidad pura permanece en 0; con `alpha_depth=0` la visible da 0,46839458 y la profundidad sigue en 0. La prueba cumple el criterio, pero no puede demostrar reducción de sobreajuste en una clave con `jac_rms_px` no nulo porque la clave pura no tiene huella 2D. En la foto el único cambio es -0,00000268 en cadera y las métricas de contorno no cambian.
- **Decisión:** mantener `alpha_depth=1,0` como valor inicial conservador y no ajustar `lambda` ni umbrales con esta evidencia. Antes de subir el freno o aplicarlo a claves de profundidad con sensibilidad visible, hace falta un caso sintético con una clave de `rho_depth` alto y `jac_rms_px` no nulo que muestre una reducción medible sin perder la dosis visible.
- **Pendiente:** clic físico nativo (6/6). `measurement_fit=false`; R1–R6 no validados; R7 0/368233; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: mejora del solver de morfos; no valida pose ni anatomía. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: propuestas de morfos con freno de profundidad oculta y diagnóstico por clave.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
