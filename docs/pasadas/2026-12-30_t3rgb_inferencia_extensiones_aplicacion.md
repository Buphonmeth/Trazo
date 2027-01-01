# Reporte — 2026-12-30 — extensiones de la inferencia de morfos: subconjunto, aplicar/validar y rollback

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; extensión de la inferencia de shape keys.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «@C:\Users\Jesus\Desktop\addition1.txt ... addition5.txt revisa esas extensiones de lo que acabas de hacer para motor de inferencia morfos y aplicalas».
- **Entrega verificable:** `motor_inferencia_morfos.c/.h`: `section_mask` en el resultado, tipo `MotorInferenciaApplyResult`, función `motor_inferencia_morfos_apply_validate` que aplica una propuesta aprobada en memoria, reconstruye la retícula y hace rollback si el RMS de contorno no mejora el mínimo; evaluación del Jacobiano solo sobre los vértices únicos de los pares activos usando los arrays reales de `MotorT3` (sin campos inexistentes), con fallback seguro; autotest ampliado con aplicación válida y rollback forzado; botón de aplicar/validar en la app en memoria, con aviso de que no guarda el blend.
- **Prueba de aceptación:** compilación RC0; `MOTOR_INFERENCIA_MORFOS_PASS`, identidad con deltas 0, dosis conocida recuperada, `MOTOR_INFERENCIA_APPLY applied=1 rollback=0` con mejora real, rollback forzado con `applied=0 rolled_back=1` y valores restaurados; el solver debe dar las mismas dosis que antes del cambio a subconjunto; foto real se abstiene por pose; selftest con 54 fotogramas; instalación de la app.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** botón de aplicar/validar y estado; compilación y selftest; no hago clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…` intactos.

## Método

- **Subconjunto:** se identifican los vértices T3 únicos de los pares de contorno activos; se añade a `motor_t3.c/.h` una evaluación por subconjunto que reproduce exactamente shape keys + matriz de malla + skinning + pose. El solver la usa en cada columna del Jacobiano y mantiene el fallback a la evaluación completa si la función falla.
- **Aplicar/validar:** se aplica `proposed` a `m->key_values` solo si `inf->status == 1`; se reconstruye la retícula observada con la misma imagen/articulaciones y la pose; se compara el RMS de contorno en las secciones de pierna usando `section_mask`; si no mejora el mínimo indicado o empeora, se restauran los valores base y se devuelve `rolled_back=1`. Es en memoria: no guarda el blend ni cambia el estado canónico.
- **Prueba de rollback:** se fuerza una propuesta inválida (valores 1,0/1,0) y se verifica que se revierte y que los valores base quedan restaurados.
- **Límites:** sigue siendo CP4 acotado a dos claves y una vista frontal; `apply_validate` es CP5 incipiente en memoria, sin exportación, guardado, rerender externo, holdout CP6 ni prueba con clic real.

## Resultados

- **Código:** `motor_t3.c` `3df70e59…` (28.516 bytes) y `motor_t3.h` `8ac64c8a…` (6.111): nueva `motor_t3_eval_kept_subset_pose`, que evalúa solo los vértices pedidos con la misma secuencia shape keys + matriz de malla + skinning + pose. `motor_inferencia_morfos.c` `1d6bfa46…` (29.761) y `.h` `a2a6f2a7…` (5.270): `section_mask`, `MotorInferenciaApplyResult`, `motor_inferencia_morfos_apply_validate`, subconjunto de vértices únicos del Jacobiano y autotest ampliado. `screens_photo.c` `2c16f527…` (53.301) guarda la imagen y articulaciones de trabajo y añade el botón «Aplicar y validar (C, memoria)» con estado de aplicar/rollback.
- **Adaptación de `addition2`:** usaba `m->verts`, `m->deltas` y `motor_t3_pose_xform_point`, que no existen en el `MotorT3` actual. Se implementó la evaluación por subconjunto con los arrays reales (`body_rest`, `body_key_deltas`, `body_skin_idx`, `body_skin_w`, `mesh_mw` y `pose->bone_mats`). Verificación directa: `SUBSET_CHECK ok=1 n=256 max_abs_diff_m=0`; el solver da las mismas dosis que antes del cambio (0,55634 / 0,35108, errores 0,04366 / 0,04892).
- **Autotest de inferencia:** identidad `ya_alineado` con deltas 0/0 y RMS 0,515; dosis conocida 0,6/0,4 recuperada 0,55634/0,35108, contorno 1,266→0,604 px (52,3 %), 3D medio 0,169 mm y máximo 7,007 mm; `MOTOR_INFERENCIA_MORFOS_PASS`.
- **Aplicar/validar:** `MOTOR_INFERENCIA_APPLY applied=1 rollback=0 rms_before=1.791 rms_after=0.826 net=53.9% reason=aplicado_y_validado`. Reconstruye la retícula con la propuesta y conserva los valores en memoria. No guarda blend ni estado.
- **Rollback forzado:** propuesta inválida 1,0/1,0 → `MOTOR_INFERENCIA_ROLLBACK applied=0 rollback=1 rms_before=1.791 rms_after=2.305 net=-28.7% reason=rollback_sin_mejora_real restored=1`; los valores base quedan restaurados.
- **Selftest final de la app:** `MOTOR_T3_PASS`, `MOTOR_T3_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; compilación RC0.
- **App:** instalada `dist/AvatarTrainingSuite.exe` SHA `e65a582e40ed11a1899f3d3f8865600d280c862c3cbdf28fc22f4351c379603c` (anterior `2c724053…` en `.viejo20-20261230`); no estaba abierta al instalar. El binario contiene «Aplicar y validar (C, memoria)», «Aplicado y validado en memoria» y «ROLLBACK: RMS». No hice clic real.
- **Límites:** aplicar/validar es en memoria y solo compara el RMS de contorno de las secciones de pierna; no persiste en `.blend`, no toca el candidato ni el estado canónicos y al cerrar la app se pierde. `apply_validate` es CP5 incipiente, sin exportación, guardado, rerender externo ni validación retenida CP6. La inferencia sigue acotada a dos claves y vista frontal; umbrales de pose 15 px, `ya_alineado` 0,9 px, atípicos 25 px y mejora mínima 5 % siguen provisionales. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
