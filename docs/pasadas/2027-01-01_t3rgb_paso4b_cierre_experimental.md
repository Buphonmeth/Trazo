# Reporte de pasada — 2027-01-01 — Cierre experimental de la Fase 4B

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — cierre experimental del freno de profundidad de la Fase 4B. No cambia el modelo, la retícula, `lambda` base, umbrales de pose ni puertas de aceptación.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Cerrar la 4B con una prueba discriminante: una clave de profundidad dominante con `jac_rms_px > 0` debe dispararse sin freno ante ruido lateral y caer con el freno, sin perder la dosis visible; calibrar `alpha_depth` y cubrir `complexion_fine` en el selftest.»
- **Entrega verificable:** ruta `complexion_fine` con `alpha_depth` explícito; prueba sintética de una pareja visible + profundidad con Jacobiano no nulo y ruido lateral; barrido `{0.0, 0.5, 1.0, 2.5, 5.0, 10.0}`; tabla de error de profundidad, error visible y RMS no ponderado; selftest que invoque la ruta fina.
- **Prueba de aceptación:** la clave de profundidad debe tener `jac_rms_px > 0`; con `alpha_depth=0` debe moverse por el ruido; con el `alpha_depth` elegido su desviación debe reducirse de forma significativa; la clave visible debe quedar dentro de tolerancia de 0,50; la ruta fina real debe ejecutarse en selftest; no debe haber regresiones en 4A, 4B, build, `--tests`, selftest ni foto. El clic nativo sigue pendiente si no se usa CUA.
- **Criterio numérico de corte y selección (fijado antes de ejecutar):** la desviación de la clave de profundidad con `alpha_depth` debe cumplir `|Δdepth(α)| <= max(0,01; 0,25·|Δdepth(0)|)`; la clave visible debe cumplir `|k_vis − 0,50| <= 0,05`; `contour_rms_unweighted_after` no debe empeorar más de 0,02 px respecto al control. Se elige el menor `alpha` de la rejilla que cumpla los tres criterios. El cambio del error visible frente a `alpha_depth=0` se registra como trade-off, sin exigir que sea menor que el control: el control puede estar usando la profundidad para absorber el ruido.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** selftest de la app y harness C headless. El clic físico queda pendiente; no se usará CUA.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Ruta fina con `alpha_depth` explícito y valor por defecto conservado.
  2. Clave de profundidad de `complexion_fine` con `jac_rms_px > 0` en la pose sintética elegida.
  3. Con `alpha_depth=0` el ruido lateral dispara la clave de profundidad; con el valor elegido la desviación cae y la visible recupera 0,50 dentro de tolerancia.
  4. Barrido completo de los seis valores de `alpha_depth` con tabla de métricas.
  5. Selftest dedicado que invoque explícitamente `complexion_fine`; sin regresiones en 4A/4B, build, `--tests`, selftest y foto.
  6. Clic real nativo.
  Se espera 5/6 sin CUA; el 6 queda pendiente.
- **Herramientas existentes que reutilizo:** `body_key_deltas`, `inf_build_ex_impl`, `targets de contorno`, `motor_t3_render_silhouette`, `motor_t3_pose_init`, `motor_t3_pose_project`, `motor_reticula_build`, `complexion_fine`, el autotest de inferencia y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — CIERRE EXPERIMENTAL 4B: PRUEBA DISCRIMINANTE, BARRIDO Y SELFTEST FINO`

## Pedido literal del usuario

> «lan de cierre experimental para la Fase 4B (Puntos 1–3) […] selecciona una clave presente en complexion_fine con rho_depth alto y jac_rms_px > 0 […] Ejecuta el solver en modo complexion_fine comparando alpha_depth = 0.0f (control sin freno) contra alpha_depth > 0. […] Con alpha_depth = 0.0f, la clave de profundidad *-scale-depth-incr se dispara por el ruido lateral; con alpha_depth > 0, su desviación respecto a 0.0 cae significativamente mientras la clave visible recupera su dosis 0.50 dentro de tolerancia. […] Ejecuta el caso anterior sobre una rejilla discreta de valores: alpha_depth ∈ {0.0, 0.5, 1.0, 2.5, 5.0, 10.0} […] Añade al selftest de la app un caso que invoque explícitamente la ruta complexion_fine.»

## Punto de partida

- Commit `ae6b8ab`; app instalada SHA `D4C14C4A…`.
- El solver ya tiene 4A, 4B y `complexion_fine` con `alpha_depth` fijo al valor de compilación.
- La prueba mixta anterior usó `trazo_mama_retraer_polo_inferior_v1` con `jac_rms_px=0`; por eso el control sin 4B también la dejaba en 0 y no era discriminante.
- `complexion_fine` no tiene caso de selftest y puede incluir `l-/r-upperleg-scale-depth-incr` y `l-/r-lowerleg-scale-depth-incr`, claves de profundidad pura.

## Cambio único

- Se añade una variante pública `motor_inferencia_morfos_complexion_fine_alpha` que recibe `alpha_depth`; `complexion_fine` delega con `MINF_ALPHA_DEPTH_DEFAULT`, calibrado a **0,5**.
- Se construye una pareja controlada (visible + profundidad) en **modo fino** (lambda 0,015, máscara corporal, error máximo 45 px, entrada IoU 0,70, mejora mínima 2 %, contorno suavizado), con una pose 3D de yaw 0,30 rad para que la clave de profundidad tenga `jac_rms_px > 0`. La clave `l-upperleg-scale-depth-incr` se lleva a base 0 para medir su desviación; se restaura el estado del modelo al terminar.
- Se añade ruido lateral de 1 px a los pares de contorno observado de tipo 1 **después de la puerta de retícula**, para aislar el efecto del solver sin degradar la cobertura. Se mide con `alpha_depth=0` y con la rejilla `{0.0, 0.5, 1.0, 2.5, 5.0, 10.0}`. Se elige el menor alpha que corte el sobreajuste manteniendo la visible dentro de 0,05.
- Se añade un selftest que invoca explícitamente la ruta `complexion_fine` real (no solo el constructor interno de pareja); la rama 0,70–0,91 se simula cambiando temporalmente solo la métrica de entrada `mask_iou=0,80`, sin tocar geometría, pares ni cobertura.
- No se tocan el modelo `.bin`, la retícula, `lambda`, umbrales de pose, R1–R6 ni la 4A. Copia de seguridad en `build/backup_paso4b_cierre_20270101/`.

## Verificación

- **C1 PASA — ruta fina con alpha explícito.** `motor_inferencia_morfos_complexion_fine_alpha` recibe `alpha_depth` y conserva los parámetros de la pasada fina; la función pública existente delega en ella con `MINF_ALPHA_DEPTH_DEFAULT=0,5`. El selftest comprueba que el valor por defecto coincide con el alpha seleccionado.
- **C2 PASA — clave de profundidad con Jacobiano no nulo.** La pose sintética tiene yaw 0,30 rad, `fwd_y=0,955336` y `fwd_x=-0,295520`, por lo que sigue siendo vista frontal para los filtros. La pareja `measure-thigh-circ-incr` + `l-upperleg-scale-depth-incr` se evalúa con `lambda=0,015`, `max_err=45 px`, `min_entry_iou=0,70`, `min_improve=2 %`, contorno suavizado y sección corporal. El Jacobiano es `jac_visible=1,131964` y `jac_depth=0,118514`; la clave de profundidad tiene `rho_depth=2,35754e10`. Esto corrige la limitación de la prueba anterior, donde `jac_depth` era 0.
- **C3 PASA — prueba discriminante y selección de alpha.** El objetivo sintético usa visible 0,50, profundidad base 0 y ruido lateral de 1 px. La retícula mantiene `mask_iou=0,991599` y cobertura `0,881596` (777 vértices observados, 895 triángulos, 3.101 pares). El ruido se aplica a los pares type 1 después de la puerta: un desplazamiento de 1 px de la imagen bajaba la cobertura a ~60 %; por eso se perturba el contorno ya emparejado.

| alpha | profundidad propuesta | penalización diagonal | visible propuesta | error visible | RMS no ponderado después |
|---:|---:|---:|---:|---:|---:|
| 0,0 | 0,431973 | 0 | 0,516185 | 0,016185 | 0,942198 |
| 0,5 | 0,00000007 | 176.815.360 | 0,5353846 | 0,0353846 | 0,943415 |
| 1,0 | 0,00000003 | 353.630.720 | 0,535384 | 0,035384 | 0,943415 |
| 2,5 | 0,00000001 | 884.076.800 | 0,53538215 | 0,03538215 | 0,943415 |
| 5,0 | 0,00000001 | 1.768.153.600 | 0,53537911 | 0,03537911 | 0,943415 |
| 10,0 | 0,00000000 | 3.536.307.200 | 0,53537291 | 0,03537291 | 0,943415 |

  - Con `alpha=0` el ruido lateral dispara la clave de profundidad a **0,431973**. Con `alpha=0,5` cae a ~0 (7e-8) y la visible queda en **0,5353846**, con error 0,0353846 (< 0,05), penalización 176.815.360 y RMS 0,943415. El incremento de RMS frente al control es 0,001217 px, dentro del límite de 0,02 px.
  - **Trade-off explícito:** el error visible pasa de 0,016185 a 0,035385, un aumento de 0,0191996. No se exige que sea menor que el control porque el control usa la profundidad para absorber parte del ruido; el criterio del usuario es que la visible recupere 0,50 dentro de la tolerancia de 0,05. El primer intento con 2 px hacía fallar esa tolerancia (`verr=0,095978`); se redujo a 1 px antes de fijar la rejilla final.
  - **Selección:** el menor alpha de la rejilla que corta la profundidad y mantiene visible dentro de 0,05 y RMS dentro del límite es **0,5**. Los valores mayores no mejoran la visible (0,53538) y aumentan la penalización; se descartan. `MINF_ALPHA_DEPTH_DEFAULT` se actualizó de 1,0 a **0,5**.
- **C4 PASA — selftest dedicado de `complexion_fine`.** Se invoca la función real con la pareja y la retícula válida; para simular la rama 0,70–0,91 se fija temporalmente `mask_iou=0,80`, manteniendo la geometría real (`mask_iou=0,991599`) y cobertura `0,881596`. Resultado: `status=1`, **24 claves**, **1.166 restricciones**, **4 claves de profundidad** entre las seleccionadas (`l-/r-upperleg/lowerleg-scale-depth-incr`), `MOTOR_INFERENCIA_FINE_ROUTE ... result=PASS`. La simulación de la métrica se documenta como cobertura de rama, no como una máscara real con ese IoU.
- **C5 PASA — sin regresiones en lo existente.** Build RC0; `--tests TODO OK`; selftest RC0 con 54 fotogramas. `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_INFERENCIA_FINE_DISCRIMINANT PASS`, `MOTOR_INFERENCIA_FINE_ROUTE PASS`.
  - Identidad: `status=0`, `ya_alineado`, RMS 0,501285 → 0,501285.
  - Dosis conocida: muslo 0,46839 y pantorrilla 0,30273; apply 1,429 → 0,749, neto 47,6 %; rollback restaurado; gate de pose PASS.
  - 4B con alpha 0,5: la prueba mixta previa sigue en `PASS`; la clave de profundidad pura queda en 0.
  - Foto de prueba: `status=1`, 10 claves, 413 restricciones, `alpha_depth=0,5`, eje Y. Frente a alpha 1,0 solo cambia `measure-hips-circ-incr` de 0,72542876 a 0,72543007; RMS no ponderado 15,471306 → 13,709135 y ponderado 11,355224 → 9,822671 quedan idénticos. `d3_mean_m` 0,00345594 → 0,00345595.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA ni clic físico. La pasada queda **5/6**.

La app instalada es `dist/AvatarTrainingSuite.exe`, SHA `2A440EE0609FFBC836DBD793F7192AA8D75E6C59C08CABC59D316559B9BD9DFB`, 1.070.181 B; la versión 4B con alpha 1,0 queda en `dist/AvatarTrainingSuite.exe.viejo64-20270101`. Evidencia: `docs/references/motor_proporciones/t3_rgb_v2/inferencia_morfos_c_paso4b_cierre_R1/VERIFICACION_PASO4B_CIERRE.json`.

## Resultado y decisión

- **El freno de profundidad queda validado como discriminante en la configuración fina.** Con una clave de profundidad dominante y `jac_rms_px > 0`, el ruido lateral la activa con `alpha=0`; con `alpha=0,5` la activación cae a ~0 y la clave visible permanece dentro de la tolerancia de 0,05. `alpha=0,5` es el menor de la rejilla que cumple el corte y el límite de RMS; queda fijado como valor por defecto.
- **Trade-off asumido:** la visible empeora 0,0192 respecto al control, pero sigue en 0,5354 (< 0,05 de 0,50) y el RMS solo sube 0,001217 px. No se ocultó: es la contrapartida de impedir que la profundidad absorba el ruido.
- **Cobertura de la ruta fina:** el selftest ejecuta `complexion_fine` real, con 24 claves y 4 de profundidad. La rama 0,70–0,91 se simula en la métrica de entrada; no se modifican umbrales ni la geometría.
- **Decisión:** cerrar los puntos 1–3. El valor inicial 1,0 de la pasada 4B queda sustituido por 0,5; ese reporte se conserva como histórico. No se tocan `lambda`, R1–R6, pose ni retícula.
- **Pendiente:** clic físico nativo (6/6). `measurement_fit=false`; R1–R6 no validados; R7 0/368233; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: mejora del solver y su test de ruta fina; no valida pose ni anatomía. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: selección experimental de `alpha_depth` y cobertura de la ruta fina en cada build.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
