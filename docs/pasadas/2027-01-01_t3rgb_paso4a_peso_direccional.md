# Reporte de pasada — 2027-01-01 — Paso 4A: peso direccional en el solver de morfos

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — mejora del solver de morfos acordada por el usuario. No cambia el modelo, la retícula, los umbrales de pose ni las puertas de aceptación.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Añadir a Fase 4A el peso direccional al contorno, usando normal proyectada en pose y la dirección del error, sin activar todavía la regularización anisótropa de profundidad (Fase 4B).»
- **Entrega verificable:** `row_w[i] *= peso_dir * peso_dir` en `inf_build_ex_impl` y en `motor_inferencia_morfos_key_sensitivity`; guarda `peso_dir=1.0` si `||n2D||<1e-5` o `||Δp||<1e-3 px`; registro de `contour_rms_unweighted` y `contour_rms_weighted` sin cambiar los gates actuales.
- **Prueba de aceptación:** comparar identidad, dosis conocida y rollback sintéticos existentes; comprobar que no cambian los umbrales ni las métricas no ponderadas de aceptación; registrar el diagnóstico ponderado en el JSON; comprobar que la Fase 4B no está activa. Clic nativo: lo habitual si no se usa CUA.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** inferencia/harness C headless. El clic real nativo queda pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Peso direccional correcto en `inf_build_ex_impl` (H/g) y `key_sensitivity`.
  2. RMS ponderado y no ponderado registrados; gates siguen usando el no ponderado.
  3. Autotest sintético existente (identidad, dosis conocida, rollback) sin regresiones.
  4. Diagnóstico de la foto de prueba (o, si no hay propuesta, del caso sintético) con valores ponderados/no ponderados y efecto observado.
  5. Sin cambios en `lambda`, umbrales, `MotorT3`, retícula ni Fase 4B.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** `inf_build_ex_impl`, `motor_inferencia_morfos_key_sensitivity`, `motor_t3_eval_kept_pose`, `motor_t3_pose_project`, normales por vértice del motor, autotest de inferencia y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`FASE 4A IMPLEMENTADA Y VERIFICADA — 5/6; FASE 4B INACTIVA`

## Pedido literal del usuario

> «Convención en el Hessiano y gradiente: Usa row_w[i] *= peso_dir * peso_dir […] Si ||n2D|| < 10^-5 o ||Δp|| < 10^-3 px, asigna peso_dir = 1.0f […] Sincronía obligatoria: Aplicar exactamente el mismo factor en inf_build_ex_impl y en motor_inferencia_morfos_key_sensitivity, registrando tanto contour_rms_unweighted (para los gates actuales sin modificar) como contour_rms_weighted (diagnóstico del solver). […] puedes implementar la Fase 4A primero y verificar las pruebas sintéticas antes de activar la Fase 4B.»

## Cambio único

- Se calculan normales de vértice de la pose actual desde `body_base` y la topología del T3 y se proyectan a 2D con `motor_t3_pose_project` (diferencias de proyección).
- En cada par type 1 se calcula `peso_dir=max(0.1, |n2D·Δp|/(||n2D||·||Δp||))`, con guarda 1.0 si el residuo o la normal son casi nulos; `row_w[i] *= peso_dir*peso_dir`.
- El mismo cálculo se replica en `motor_inferencia_morfos_key_sensitivity`.
- `MotorInferenciaMorfos` y su JSON incorporan RMS no ponderado y ponderado. El RMS no ponderado coincide con los campos históricos y alimenta los gates; el ponderado es solo diagnóstico. La fórmula registrada es `sqrt(Σ row_w[i]·r_i² / (2M))`, con `row_w` = Huber × `peso_dir²` y los mismos pesos del estado base antes y después; no se normaliza por la suma de pesos.
- No se añade la penalización anisótropa de profundidad (4B). No se cambian umbrales, `lambda`, geometría, retícula ni modelo.

## Verificación

- **C1 PASA — ponderación direccional implementada en los dos sitios.** `inf_pose_vertex_normals` calcula la normal de área ponderada de cada vértice desde `body_base` y la topología actuales. `inf_project_normal_2d` la proyecta con la cámara de la pose mediante la diferencia de dos proyecciones; `inf_directional_weight` aplica `peso_dir = max(0.1, |n2D·Δp|/(||n2D||·||Δp||))` y devuelve 1.0 si `||n2D|| < 1e-5` o `||Δp|| < 1e-3 px`. El factor entra como `row_w[i] *= peso_dir * peso_dir` en `inf_build_ex_impl` y `motor_inferencia_morfos_key_sensitivity`, conservando Huber y usando el mismo objetivo suavizado cuando corresponde.
- **C2 PASA — gates sin ponderar y diagnóstico ponderado.** `contour_rms_before_px`, `contour_rms_after_px` e `improvement_pct` siguen siendo idénticos al RMS no ponderado y son los que deciden `ya_alineado`, `sin_mejora_suficiente` y `propuesta`. Los campos `contour_rms_unweighted_*` duplican esos valores; `contour_rms_weighted_*` e `improvement_weighted_pct` registran la energía cuadrática ponderada del objetivo. El peso incluye Huber y `peso_dir²`, y se fija en el estado base tanto para el antes como para el después.
- **C3 PASA — build, tests y casos sintéticos.**
  - Build RC0; `--tests`: `TODO OK`; selftest RC0 con 54 fotogramas; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`.
  - Identidad: no ponderado 0,501285 → 0,501285 px; ponderado 0,438653 → 0,438653 px; `status=0`, `ya_alineado`, deltas 0, `d3_mean_m=0,000`.
  - Dosis conocida: no ponderado 1,010798 → 0,568340 px, mejora 43,7732 %; ponderado 0,953416 → 0,494045 px, mejora 48,1815 %; `status=1`, `propuesta`. Muslo 0,46839458 frente a objetivo 0,5 (error 0,03160542); pantorrilla 0,30273530 frente a objetivo 0,3 (error 0,00273530). `d3_mean_m=0,00012776`; `d3_max_m=0,00547976`.
  - Apply: `applied=1`, `rollback=0`, RMS no ponderado 1,429 → 0,749 px, neto 47,6 %, motivo `aplicado_y_validado`.
  - Rollback: `applied=0`, `rollback=1`, RMS no ponderado 1,429 → 2,800 px, neto -95,9 %, `restored=1`, motivo `rollback_sin_mejora_real`.
  - Gate de pose rechazada: PASS (`applied=0`, `reason=pose_rechazada_sin_aplicar`).
  - Frente al log de la fase anterior, la dosis sintética cambia de muslo 0,46570 / pantorrilla 0,28704 a 0,46839458 / 0,30273530; los errores absolutos bajan de 0,03430 a 0,03160542 y de 0,01296 a 0,00273530 respectivamente. Apply pasa de neto 47,4 % con RMS 0,753 a 47,6 % con RMS 0,749. Identidad, rollback y gate de pose se mantienen.
- **C4 PASA — foto de prueba.**

| Fase / registro | RMS no ponderado (antes→después de la propuesta) | Mejora no ponderada | RMS ponderado (antes→después de la propuesta) | Mejora ponderada |
|---|---:|---:|---:|---:|
| Antes de 4A (respaldo) | 15,471306 → 13,709095 px | 11,3902 % | — | — |
| Con 4A | 15,471306 → 13,709135 px | 11,3899 % | 11,355224 → 9,822671 px | 13,4965 % |

  - El estado sigue siendo `status=1`, `reason=propuesta`, con 10 claves y 413 restricciones; pose RMS 13,186704 px, cobertura de retícula 0,884767, `mask_iou` 0,555261.
  - La única propuesta que cambia es `measure-hips-circ-incr`: 0,73963529 → 0,72543144 (delta 0,25053781 → 0,23633398). Las otras nueve propuestas conservan su valor. Cambian 7 de los 10 `jac_rms_px`, como consecuencia de usar el mismo peso direccional en la sensibilidad.
  - `d3_mean_m` baja de 0,00346366 a 0,00345595; `d3_max_m` se mantiene en 0,02190685.
  - El empeoramiento no ponderado es de 0,00004 px y la mejora no ponderada baja 0,0003 pp; no cambia el estado ni se toca ningún gate. El RMS ponderado de 4A no tiene contraparte numérica de la fase anterior porque esos campos no existían; su comparación válida es antes/después de la propuesta dentro de esta misma ejecución.
  - Los JSON están en `docs/references/motor_proporciones/t3_rgb_v2/inferencia_morfos_c_R1/propuesta_morfos_c.json` (foto) y en los subdirectorios de `inferencia_morfos_c_selftest`; la copia de la foto previa a 4A está en `build/backup_paso4a_20270101/`. El resumen y los hashes están en `docs/references/motor_proporciones/t3_rgb_v2/inferencia_morfos_c_paso4a_R1/VERIFICACION_PASO4A.json`.
- **C5 PASA — sin cambios de umbrales ni activación de 4B.** Los `#define MINF_*` del encabezado son idénticos a los del respaldo, la línea de regularización `H[j][j] = H[j][j] * (1.0 + (double)lambda) + 1e-12;` se conserva y no hay penalización `E_depth/E_vis` ni `alpha_depth`. No se modificaron `lambda`, `MotorT3`, la retícula, R1–R6, el modelo ni los archivos de la app fuera de `motor_inferencia_morfos.c/.h`. La app compilada para 4A es `dist/AvatarTrainingSuite.exe`, SHA `0863E677A70FE9212B5E136D3C0C3E9E78AC273BFA401FD0C277B1297C702AED`, 1.060.196 B; la versión anterior `C0B70644…` quedó en `dist/AvatarTrainingSuite.exe.viejo62-20270101`.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA ni se hizo clic físico en la ventana de la app. La pasada queda **5/6**; el harness headless no sustituye la puerta de producto nativo.

## Resultado y decisión

- **Fase 4A implementada y verificada.** La ponderación direccional reduce el peso de los residuos tangenciales, se sincroniza en el solver y en la sensibilidad, y deja los gates con el RMS no ponderado. En los sintéticos existentes mejora la aproximación a la dosis objetivo y mantiene identidad, apply, rollback y gate de pose. En la foto de prueba mantiene la propuesta, cambia solo la cadera y deja la mejora no ponderada prácticamente igual (11,3902 % → 11,3899 %), con mejora ponderada de 13,4965 %.
- **Fase 4B NO activada.** No se añadió la regularización anisótropa `lambda·(1 + alpha_depth·E_depth/E_vis)` en la diagonal de `H`. No se tocaron sus umbrales ni se declaró validada la restricción de profundidad. La ponderación direccional amortigua el deslizamiento tangencial, pero no crea observación de profundidad en una vista frontal única.
- **Decisión:** cerrar esta pasada en 4A y esperar instrucción para evaluar 4B con sus propios diagnósticos y comparación sintética. Antes de activar 4B debe revisarse si la regularización de profundidad propuesta es suficiente y si sus pruebas demuestran que las claves de profundidad pura no se inflan.
- **Pendiente:** clic físico nativo (6/6). `measurement_fit=false`; R1–R6 no validados; R7 0/368233; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: mejora del solver de morfos; no valida pose ni anatomía. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: propuestas de morfos con diagnóstico del efecto ponderado por dirección en el contorno.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
