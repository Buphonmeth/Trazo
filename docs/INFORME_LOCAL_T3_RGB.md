# Informe local consolidado — T3-RGB

Generado automáticamente en local por `tools/trazo_rgb_informe_local.py` · UTC `2027-01-01T05:16:45+00:00`.

Este documento se reconstruye leyendo las validaciones y recalculando sus hashes. **No ejecuta modelos pesados, no usa red y no modifica evidencia.** Un `PASA` de la tabla significa que la auditoría/hito se ejecutó y sus checks se cumplieron; **no significa que la capacidad de estimación esté validada**.

## Estado de base y guardas

| Comprobación | Valor | Estado |
|---|---|---|
| SHA T3 | d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6 | OK |
| `measurement_fit` | False | Debe seguir false |
| Hashes de artefactos | 43/43 | OK |
| Consistencia de validaciones | 43/43 | OK |
| Validación de capacidad R3 | BLOQUEADO | No abrir sin pose/forma real validada |

> T3 sigue **NO APROBADO**; R1–R6 no validados; R7 0/368233. La prioridad es **cuerpo**; cara en segundo plano. No se promedian tamaños como sustituto de medir.

## Etapas y dictamen

| ID | Etapa | Checks | Auditoría | Dictamen/capacidad | Validación |
|---|---|---|---|---|---|
| R0 | Observador landmarks ONNX | 5/5 | PASA | PASA_DIAGNOSTICO | `observaciones_R0/VALIDACION_R0.json` |
| R0b | Descriptores geométricos/apariencia | 5/5 | PASA | PASA_DIAGNOSTICO | `descriptores_R0b/VALIDACION_R0B.json` |
| R0c | Catálogo133 candidatos (cara archivada) | 5/5 | PASA | PASA_DIAGNOSTICO | `landmarks_R0c/VALIDACION_R0C.json` |
| R2a | Silueta densa piloto (máscaras existentes) | 5/5 | PASA | COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3 | `silueta_densa_R2a/VALIDACION_R2A.json` |
| R2b | Silueta densa lote22 framas ONNX local | 5/5 | PASA | PARCIAL_18_33_PCT_NO_SUFICIENTE_PARA_R3 | `silueta_densa_R2b/VALIDACION_R2B.json` |
| R1c-a | Mapa real de12 articulaciones T3↔RTMW | 5/5 | PASA | PASA_DIAGNOSTICO | `pose_articulada_R1c/VALIDACION_R1C_A.json` |
| R1c-b1 | Compatibilidad cinemática landmarks↔rig | 4/4 | PASA | COMPATIBILIDAD_NO_SATISFACTORIA | `pose_articulada_R1c/VALIDACION_R1CB1.json` |
| R1c-b2 | Calibración de sesgo sintético | 4/4 | PASA | CALIBRACION_DE_SESGO_INSUFICIENTE | `pose_articulada_R1c/VALIDACION_R1CB2.json` |
| R1d-a | Firma de101 anchuras real vs T3 reposo | 4/4 | PASA | FIRMA_SILUETA_NO_COMPATIBLE_CON_REPOSO | `pose_articulada_R1c/VALIDACION_R1D.json` |
| R1e-a | Imputación2D de articulaciones ocultas | 4/4 | PASA | UTIL_PRELIMINAR | `imputacion_R1e/VALIDACION_R1E.json` |
| R1e-b1 | Banco800 poses+MLP (histórico) | 5/5 | PASA | INVALIDADO_POR_FUGA_DE_NORMALIZACION | `pose_inferencia_R1e_b/VALIDACION_R1E_B1.json` |
| R1e-b2 | Imputación sin fuga normalización visible | 5/5 | PASA | NO_DEMOSTRADO | `pose_inferencia_R1e_b/VALIDACION_R1E_B2.json` |
| R1e-b3 | Transformer de articulaciones | 5/5 | PASA | NO_DEMOSTRADO | `pose_inferencia_R1e_b/VALIDACION_R1E_B3.json` |
| Upscaled Raphael | Evaluación de vídeo derivado | 5/5 | PASA | PASA_DIAGNOSTICO | `upscaled_eval_Raphael/VALIDACION_EVALUACION_UPSCALED.json` |
| Anny probe | Anny local CPU: probe de rig/fenotipos | 5/5 | PASA | PROBE_LOCAL_OK | `anny_probe/VALIDACION_ANNY.json` |
| Anny 1D | Identificabilidad Anny1vista sintetica | 5/5 | PASA | AUN_NO_IDENTIFICABLES | `anny_fit_R1/VALIDACION_ANNYF.json` |
| Anny 2V | Identificabilidad Anny2vistas sintetica | 5/5 | PASA | AUN_NO_IDENTIFICABLES_2VISTAS | `anny_fit_R2/VALIDACION_ANNY2V.json` |
| Multi-HMR Anny | Probe Multi-HMR local sobre lamina generada | 5/5 | PASA | PROBE_LOCAL_OK | `multihmr_anny_probe/VALIDACION_MHMR.json` |
| MHR Raphael | Multi-HMR sobre Raphael original | 5/5 | PASA | NO_CONSISTENTE_INTER_VISTAS | `multihmr_raphael_R0/VALIDACION_MHR.json` |
| MHR pose-silueta | Reproyeccion Multi-HMR vs silueta nativa | 5/5 | PASA | POSE_SILUETA_NO_SUFICIENTE | `multihmr_pose_silueta_R1/VALIDACION_MHRP.json` |
| MHR landmarks | Multi-HMR vs landmarks RTMW | 5/5 | PASA | NO_COHERENTE | `multihmr_landmarks_R1/VALIDACION_MHRL.json` |
| Raphael Ext1 | Lamina generada1:5 poses | 5/5 | PASA | SINTETICA_CANDIDATA | `raphael_extension_R0/VALIDACION_RX.json` |
| Raphael Ext2 | Lamina generada2:7 poses | 5/5 | PASA | SINTETICA_CANDIDATA | `raphael_extension2_R0/VALIDACION_RX2.json` |
| Estado unificado | Estado comun R0c+R2 con vinculos | 5/5 | PASA | OBSERVACION_UNIFICADA | `estado_unificado_R2/VALIDACION_UEST.json` |
| Fusion R2 | Consumidor multimodal landmarks+silueta | 5/5 | PASA | OBSERVACION_MULTIMODAL | `fusion_R2_evidencia/VALIDACION_FUS.json` |
| Solver align | Alineacion global2D de propuesta Multi-HMR | 5/5 | PASA | SOLVER_MEJORA_ALINEACION | `solver_align_R1/VALIDACION_SOL.json` |
| PROP 2D | Proporciones2D por partes sobre53 A | 5/5 | PASA | DESCRIPTORES_2D_APROXIMADOS | `proporciones2d_partes_R1/VALIDACION_PROP.json` |
| EST 2D | Estabilidad intra-frame de ratios2D | 5/5 | PASA | INESTABLE_EN_MAYORIA | `estabilidad_R1/VALIDACION_EST.json` |
| Sapiens2 probe | Sapiens2 seg0.4B sobre panel vestido | 5/5 | PASA | SEGMENTACION_ANATOMICA_DISPONIBLE_PRELIMINAR | `sapiens2_seg_probe/VALIDACION_SAP.json` |
| Sapiens2 nude | Sapiens2 seg sobre8 referencias sin ropa | 5/5 | PASA | COBERTURA_CORPORAL_8DE8 | `sapiens2_nude_refs_R1/VALIDACION_SNU.json` |
| BODY1 espesores | Espesores2D por partes en sin ropa | 5/5 | PASA | OBSERVACION_CANDIDATA | `espesores_cuerpo_R1/VALIDACION_BODY1.json` |
| BODY2 calibrado | Ancho perpendicular calibrado al nucleo | 5/5 | PASA | OBSERVACION_CANDIDATA_55 | `espesores_cuerpo_R2/VALIDACION_BODY2.json` |
| Pointmap probe | Sapiens2 pointmap0.4B en2 poses sin ropa | 5/5 | PASA | PROFUNDIDAD_DENSA_PRELIMINAR | `pointmap_nude_probe_R1/VALIDACION_PMP.json` |
| App T3-RGB | Pestaña nativa T3-RGB y limpieza de dist | 6/6 | PASA | INTEGRACION_NATIVA_PARCIAL | `app_integracion_t3rgb_R1/VALIDACION_APPT3.json` |
| MORPHLEG semántica | Sensibilidad de morphs pierna con Sapiens2 (negativa) | 6/6 | PASA | SIN_SENSIBILIDAD_SEMANTICA | `morph_leg_signal_R1/VALIDACION_MORPHLEG.json` |
| SILLEG silueta | Sensibilidad muslo/pantorrilla silueta+RTMW | 6/6 | PASA | SENSIBILIDAD_SILUETA_LOGRADA | `morph_leg_signal_R2/VALIDACION_SILLEG.json` |
| S0a bucle muslo+calf | Bucle sintético rigado (rechazado por cadera) | 5/6 | FALLA | RECHAZADO_POR_ACOPLAMIENTO_CADERA | `s0_synthetic_loop/VALIDACION_S0.json` |
| S0b bucle pantorrilla | Bucle sintético rigado con pantorrilla limpia | 6/6 | PASA | SINTETICO_NO_APROBADO_NO_T3_REAL | `s0_calf_loop/VALIDACION_S0B.json` |
| CP1 obs01 | Observación real01: RTMW+pointmap;tren inferior incompleto | 3/4 | FALLA | CP1_FALLA_CP2_BLOQUEADO | `cp1_observacion01_R1/VALIDACION_CP1.json` |
| Rescate senos | Biblioteca de formas/areolas y 4 sliders nativos de busto | 6/6 | PASA | RESCATE_RECETAS_Y_SLIDERS_BUSTO_NO_VALIDADO | `editor_tamano/RESCATE_SENOS_VALIDACION.json` |
| Paralelo bridge+CP2 | Puente sliders→render T3 y CP1/CP2 con07;CP2 no logrado | 5/5 | PASA | PUENTE_EDITOR_LISTO_CP1_07_PASA_CP2_NO_LOGRADO | `parallel_integration_20261224/VALIDACION_PARALELA.json` |
| Simetría contralateral | Relleno L/R y asimetría en BODY2,pose y areola;4 rellenos en medidas,pose asimétrica sin espejo | 6/6 | PASA | SIMETRIA_IMPLEMENTADA_CLI_NO_APP | `simetria_R1/VALIDACION_SIMETRIA.json` |
| Simetría en app | T3-RGB muestra conteos L/R y abre resumen de simetría | 5/5 | PASA | SIMETRIA_VISIBLE_EN_APP_NO_APLICADA_A_SOLVER | `simetria_R1/VALIDACION_SIMETRIA_APP.json` |

## Detalle numérico extraído de las validaciones

### R2a — cobertura de silueta densa piloto

| Máscaras | Descriptores | Frames únicos por vídeo sumados | Total frames | Cobertura | Declaración |
|---|---|---|---|---|---|
| 76 | 144 | 68 | 491 | 13.85 % | COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3 |

IoU reconstrucción exterior mínima en140 limpios: **0.99906245**; IoU contra máscara cruda: **0.96081222**. Intento previo N256 fallido: None.

### R2b — lote adicional de siluetas

| Máscaras nuevas | Descriptores nuevos | Frames únicos antes | Frames únicos después | Total frames | Cobertura |
|---|---|---|---|---|---|
| 22 | 42 | 68 | 90 | 491 | 18.33 % |

### R1c-b1 — compatibilidad de longitudes de extremidades vs T3

| Detecciones completas8 | Ratio mediano | p05 | p95 | Fracción>1,05 | Fracción<0,70 |
|---|---|---|---|---|---|
| 776 | 1.099496 | 0.218772 | 1.593103 | 0.58779 | 0.146263 |

### R1c-b2 — calibración de sesgo sintético (antes → después)

| Vídeo | Mediana antes | Mediana después | p95 antes→después | Fracción>1,05 antes→después |
|---|---|---|---|---|
| referencia_video_giro.mp4 | 1.31 | 1.3597 | 1.641 → 1.916 | 0.7449 → 0.6996 |
| referencia_rig_mujer_gemini_396648.mp4 | 1.4078 | 1.4125 | 1.6209 → 1.9252 | 0.7441 → 0.7482 |
| referencia_video_raphael_tresposiciones_bb2cdb66.mp4 | 1.0105 | 1.0148 | 1.1382 → 1.3191 | 0.3657 → 0.4899 |

Decisión: `CALIBRACION_DE_SESGO_INSUFICIENTE`.

### R1d-a — firma de101 anchuras real vs plantillas T3 en reposo

| Grupo | n | RMS mediano | RMS mínimo | RMS p90 | Fracción RMS≤0,05 |
|---|---|---|---|---|---|
| giro_R2a | 128 | 0.13517 | 0.074928 | 0.1607 | 0.0 |
| gemini_R2a | 4 | 0.144715 | 0.046166 | 0.157633 | 0.25 |
| raphael_R2a | 12 | 0.053662 | 0.030441 | 0.055313 | 0.333333 |
| gemini_R2b | 12 | 0.137885 | 0.047417 | 0.179709 | 0.083333 |
| raphael_R2b | 30 | 0.053459 | 0.029904 | 0.055635 | 0.366667 |

Capacidad: `FIRMA_SILUETA_NO_COMPATIBLE_CON_REPOSO`.

### R1e-a — imputación2D por correlación (landmarks reales casi estáticos)

| Patrón | n | Error ridge % altura | Baseline % altura | Mejora % |
|---|---|---|---|---|

Capacidad: `UTIL_PRELIMINAR` — preliminar, oclusión simulada sobre landmarks observados; no es pose3D.

### R1e-b2 — MLP sin fuga, normalización sólo visible

| Patrón | Error test % altura | Mediana | p95 | Baseline | Mejora % |
|---|---|---|---|---|---|

Capacidad: `NO_DEMOSTRADO`; criterio: None.

### R1e-b3 — Transformer de articulaciones

| Patrón | Error test % altura | Mediana | p95 | Baseline | Mejora % |
|---|---|---|---|---|---|

Capacidad: `NO_DEMOSTRADO`; criterio: None.

### Evaluación del vídeo Raphael escalado (derivado IA)

| Métrica | Original | Escalado |
|---|---|---|
| Detecciones/personas | None | None |
| Válidas≥0,50 de23 medio | None | None |
| Score medio | None | None |
| Ratio longitud mediano vs rig | None | None |
| Ratio p95 | None | None |

Dictamen: `NO_MEJORA_OBSERVACION_LOCAL`. Es derivado visual, no nueva verdad anatómica.

## Cadena reciente T3-RGB: observacion, fusion, solver y cuerpo

- **Estado unificado:** 887 detecciones, 186 siluetas, 186 emparejamientos uno-a-uno; 701 detecciones sin evidencia densa de silueta.
- **Fusion multimodal:** A_dual_limpia=53, B_solo_landmarks=701, C_dual_dudosa=133. Son categorias heuristica de observacion, no pose validada.
- **Solver de alineacion:** 12 paneles; IoU 0.678936 -> 0.722029; error landmarks 25.0653 -> 17.3933 px. Dictamen SOLVER_MEJORA_ALINEACION; forma y rotaciones internas fijas, no valida3D.
- **Propiedades2D:** 53 observaciones A con longitudes y anchuras locales; ratios inestables por vista/pose en su mayoria. **EST:** grupos repetidos=14; solo muslo/pierna de landmarks pasa la criba, tronco/pierna estable intra-Raphael pero no entre dominios.
- **Sapiens2:** segmentacion por partes disponible en local CPU; **SNU:** 8/8 poses sin ropa con torso, brazo y pierna observables. **BODY2:** anchuras calibradas al nucleo; cobertura agregada=55 de partes presentes; dispersion alta, observaciones candidatas.
- **Pointmap:** 2 poses sin ropa procesadas en CPU; profundidad densa finita. El rango Z por parte incluye la pose (no es espesor ni circunferencia); util como senal para secciones locales futuras.

**Lectura de la cadena:** hay una cadena tecnica local de observacion multimodal y una senal de profundidad; **no hay aun morphs aplicados, forma3D validada ni estimacion de proporciones reales**. La regla de producto sigue: cuerpo adulto sin ropa -> detalles -> vestir;los datos vestidos (PROP/EST) son del contorno vestido,no anatomia bajo tela. Los PASA de esta seccion son de ejecucion/cobertura,no de suficiencia de producto.

### Launcher de barridos: estado de uso

Estas pasadas fueron sondas deterministas de una sola ejecucion/validacion y **no usaron** `tools/trazo_local_sweep.py`; el unico sweep registrado es el selftest sintetico. El launcher no se usa para simulacros ni se presenta como integrado: su siguiente uso sera un barrido real con config y worker predeclarados (p.ej. `DT>=k*DTmax` / calibracion de secciones),presupuesto,ranking por validacion y test final. Hasta entonces su estado es **INFRA_DISPONIBLE_NO_USADA_EN_T3_REAL**.

## Barridos locales registrados

| Run | Dictamen | Cobertura | Seleccionado | Test final | Acepta | Índice |
|---|---|---|---|---|---|---|
| forward_t3_muestras_20261224 | ACEPTA_CRITERIO_CONFIGURADO | 70 plan/70 reg/70 proc | t0001_sample_id-base_000_seed-1 | 1 | True | `docs/references/motor_proporciones/t3_rgb_v2/sweeps/forward_t3_muestras/forward_t3_muestras_20261224/SWEEP_INDEX.json` |
| prioridad1_referencia_20261224_R2 | ACEPTA_CRITERIO_CONFIGURADO | 1 plan/1 reg/1 proc | t0001_run-analizar_referencia_seed-1 | 1 | True | `docs/references/motor_proporciones/t3_rgb_v2/sweeps/priority1_referencia/prioridad1_referencia_20261224_R2/SWEEP_INDEX.json` |
| ntf_selftest_20261224T021456Z | ACEPTA_CRITERIO_CONFIGURADO | 6 plan/6 reg/6 proc | t0004_x-2_y-2_seed-7 | 0.00046608 | True | `docs/references/motor_proporciones/t3_rgb_v2/sweeps/selftest_quadratic/ntf_selftest_20261224T021456Z/SWEEP_INDEX.json` |
| selftest_20261223 | ACEPTA_CRITERIO_CONFIGURADO | 6 plan/6 reg/6 proc | t0004_x-2_y-2_seed-7 | 0.00046608 | True | `docs/references/motor_proporciones/t3_rgb_v2/sweeps/selftest_quadratic/selftest_20261223/SWEEP_INDEX.json` |
| selftest_hardened_20261223 | ACEPTA_CRITERIO_CONFIGURADO | 6 plan/6 reg/6 proc | t0004_x-2_y-2_seed-7 | 0.00046608 | True | `docs/references/motor_proporciones/t3_rgb_v2/sweeps/selftest_quadratic/selftest_hardened_20261223/SWEEP_INDEX.json` |

Los barridos de autoprueba son sintéticos y **no** son evidencia de capacidad anatómica; su dictamen sólo concierne al criterio configurado.

## Hashes de herramientas de infraestructura

| Archivo | SHA-256 |
|---|---|
| `tools/trazo_rgb_informe_local.py` | `05fa305c5fdfbb587e223ef1d958b328fbccdd519963f2625730d073c465ad8e` |
| `tools/trazo_local_sweep.py` | `4016a74238dd5a9263e5a4a45bace52fc2c956c44b26320ae2e7fd687ede0ad5` |
| `tools/test_local_infra_t3rgb.py` | `67fb54b5bfa27475ec6121748168d2ac3013cb44c6dabd83acbba97816e61185` |
| `tools/trazo_local_sweep_selftest_worker.py` | `0c46b182f4bad55e7443b2db35c2824f41316735e7fb0019a29ceaf36ecc37c0` |
| `tools/configs/sweep_selftest.json` | `21fddee03b051a664a5ceca16e1297926fcf4fbc4ebca700a627a4e0faccbdeb` |

## Lectura consolidada

- **R0/R0b/R0c/R2:** observaciones extraídas y auditadas; cobertura de silueta densa todavía parcial (ver R2a/R2b). R0c añade candidatos, no los adopta automáticamente; cara archivada.
- **R1c guiado por landmarks:** similitud, subconjuntos, compatibilidad de longitudes y calibración de sesgo no superan la puerta → **NO SUFICIENTE** como pose real directa.
- **R1d-a:** la firma de silueta real no coincide con T3 en reposo; no se abre optimización ciega.
- **R1e-a:** hay correlación útil en landmarks reales casi estáticos (`UTIL_PRELIMINAR`, oclusión simulada,2D).
- **R1e-b1:** histórico **INVALIDADO** por fuga de normalización (usaba ocultas).
- **R1e-b2/R1e-b3:** con normalización sólo visible y retención, ≈14–16 % (MLP) y ≈18–26 % (Transformer) de error; no cumplen≤5 % → **NO DEMOSTRADO**. La línea sintética pequeña se pausa.
- **R3 estimación de proporciones/morphs:** **BLOQUEADO**. No hay estimación de tamaño ni promedio de tamaños como resultado. Para continuar pose real hace falta un salto de datos/calibración (banco realista observado por RTMW o captura controlada), no otro ajuste menor.

## Trazabilidad e integridad

| ID | Hash del artefacto vs validación | SHA256 actual (16) | Artefacto |
|---|---|---|---|
| R0 | OK | 7f35fa8e45912c49 | observaciones_R0/OBSERVACIONES_R0_MANIFEST.json |
| R0b | OK | 9441e55608d4376b | descriptores_R0b/DESCRIPTORES_R0B_MANIFEST.json |
| R0c | OK | 0afb78d0332fb7d3 | landmarks_R0c/LANDMARKS_R0C_MANIFEST.json |
| R2a | OK | d8afbd2cdfc383c3 | silueta_densa_R2a/SILUETA_DENSA_R2A_MANIFEST.json |
| R2b | OK | b06ee9e3d326712a | silueta_densa_R2b/SILUETA_DENSA_R2B_MANIFEST.json |
| R1c-a | OK | e74d8c2eb686aa71 | pose_articulada_R1c/RIG_JOINTS_MAP.json |
| R1c-b1 | OK | ccfeeb19795d4c50 | pose_articulada_R1c/COMPATIBILIDAD_CINEMATICA_R1CB1.json |
| R1c-b2 | OK | ddce8577a27989f4 | pose_articulada_R1c/CALIBRACION_SESGO_R1CB2.json |
| R1d-a | OK | 8b4dcdcf8f826f8b | pose_articulada_R1c/FIRMA_SILUETA_R1D.json |
| R1e-a | OK | b6de75538a41f9bb | imputacion_R1e/IMPUTACION_LANDMARKS_R1E.json |
| R1e-b1 | OK | 6f49cee8a79c72d4 | pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B1.json |
| R1e-b2 | OK | 233a1b6f5b5aae38 | pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B2.json |
| R1e-b3 | OK | 1b3788def1327e57 | pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B3.json |
| Upscaled Raphael | OK | 3a91d2831f7e01e7 | upscaled_eval_Raphael/EVALUACION_UPSCALED_RAPHAEL.json |
| Anny probe | OK | 566723676b5df9b8 | anny_probe/ANNY_PROBE.json |
| Anny 1D | OK | d83ab8c8a689b797 | anny_fit_R1/ANNY_IDENTIFICABILIDAD.json |
| Anny 2V | OK | 9cb49d182ef24466 | anny_fit_R2/ANNY_IDENTIFICABILIDAD_2VISTAS.json |
| Multi-HMR Anny | OK | daff1f193bfcea84 | multihmr_anny_probe/MULTIHMR_ANNY_PROBE.json |
| MHR Raphael | OK | 2bc618d741d3bc8a | multihmr_raphael_R0/MULTIHMR_RAPHAEL_PROBE.json |
| MHR pose-silueta | OK | a995e465b63f9a74 | multihmr_pose_silueta_R1/MULTIHMR_POSE_SILUETA.json |
| MHR landmarks | OK | cb8babcf94351b22 | multihmr_landmarks_R1/MULTIHMR_LANDMARKS_COMPARE.json |
| Raphael Ext1 | OK | 23ef0a469a9dd086 | raphael_extension_R0/RAPHAEL_EXTENSION_MANIFEST.json |
| Raphael Ext2 | OK | b6d7c41b2566637f | raphael_extension2_R0/RAPHAEL_EXTENSION2_MANIFEST.json |
| Estado unificado | OK | cc8392794ef4ec9d | estado_unificado_R2/UESTADO_OBSERVACIONES.json |
| Fusion R2 | OK | d23602ac3a37ff71 | fusion_R2_evidencia/EVIDENCIA_FUSIONADA.json |
| Solver align | OK | a45f1e59048b855c | solver_align_R1/SOLVER_ALIGN_RESULTS.json |
| PROP 2D | OK | fed099b31f3798f2 | proporciones2d_partes_R1/PROPORCIONES_2D_PARTES.json |
| EST 2D | OK | cbecb739e2ee83e5 | estabilidad_R1/ESTABILIDAD_PROPORCIONES.json |
| Sapiens2 probe | OK | ef02288d85417f16 | sapiens2_seg_probe/SAPIENS2_PROBE.json |
| Sapiens2 nude | OK | 895cb55c69b17735 | sapiens2_nude_refs_R1/SAPIENS2_NUDE_SUMMARY.json |
| BODY1 espesores | OK | d111fabd113ac282 | espesores_cuerpo_R1/ESPESORES_CUERPO.json |
| BODY2 calibrado | OK | 1153067e21637a8f | espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json |
| Pointmap probe | OK | beef92cb41ca556e | pointmap_nude_probe_R1/POINTMAP_PROBE.json |
| App T3-RGB | OK | 5fc4888a5f105ef0 | app_integracion_t3rgb_R1/APP_T3RGB_INTEGRACION.json |
| MORPHLEG semántica | OK | 8f3b35a7338338ae | morph_leg_signal_R1/MORPH_LEG_SIGNAL.json |
| SILLEG silueta | OK | f2547337b8d1fd0b | morph_leg_signal_R2/MORPH_LEG_SILHOUETTE.json |
| S0a bucle muslo+calf | OK | d84c0ba53e0e68b1 | s0_synthetic_loop/S0_SYNTHETIC_LOOP.json |
| S0b bucle pantorrilla | OK | 6db2a6810a7b1357 | s0_calf_loop/S0_CALF_LOOP.json |
| CP1 obs01 | OK | 43518b9ce0dd787c | cp1_observacion01_R1/CP1_OBSERVACION01.json |
| Rescate senos | OK | fdc822ef251c1595 | ../../../../assets/recipes/salvado_senos_v01/RESCATE_MANIFEST.json |
| Paralelo bridge+CP2 | OK | 83421b7d55668c3c | parallel_integration_20261224/INTEGRACION_PARALELA.json |
| Simetría contralateral | OK | bd33ca3a544253b4 | simetria_R1/RESUMEN_SIMETRIA_CANONICO.json |
| Simetría en app | OK | bd33ca3a544253b4 | simetria_R1/RESUMEN_SIMETRIA_CANONICO.json |

T3 SHA256: `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; esperado `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; `measurement_fit=False`.

## Reproducción local

```powershell
python tools/trazo_rgb_informe_local.py
# o con el Python gestionado:
& 'C:\Users\Jesus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' tools/trazo_rgb_informe_local.py
```

El script sólo lee evidencias locales y reescribe este informe y su índice JSON. Para reejecutar los análisis fuente se usan los scripts de `tools/` documentados en cada reporte de pasada; no se lanzan aquí para no repetir cómputo pesado ni red.
