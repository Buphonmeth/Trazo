# Inventario de herramientas y registros generados

Fecha de verificación: 2026-12-23. Raíz del proyecto: `C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo`.

> Estado general: herramientas experimentales de desarrollo. Ningún resultado constituye candidato aprobado ni validación R6/R7. `measurement_fit=false`.

## Scripts generados por el asistente y todavía presentes

| Herramienta | Ubicación | Para qué sirve | Estado de verificación |
|---|---|---|---|
| `blender_transfer_delta_to_shapekey.py` | `tools/blender_transfer_delta_to_shapekey.py` | Transfiere el desplazamiento de una malla candidata a la topología original como shape key aditiva, conservando las claves existentes | Se ejecutó en la etapa 052→063; la interfaz resultante fue rechazada por el usuario |
| `blender_contact_normal_relax.py` | `tools/blender_contact_normal_relax.py` | Intento de relajación de contacto por normales medias de triángulo entre mamas | Se ejecutó; no convergió a cero de forma fiable; no usar como solución |
| `blender_local_smooth_crease.py` | `tools/blender_local_smooth_crease.py` | Aplica suavizado laplaciano localizado alrededor de vértices deformados | Se ejecutó en intentos de suavizar la deformación de073; no corrigió la forma |
| `blender_voxel_region_volumes.py` | `tools/blender_voxel_region_volumes.py` | Voxeliza la malla cerrada y estima volúmenes por regiones, incluido busto izquierdo/derecho | Verificado: la suma regional coincidió con el volumen voxelizado; es una estimación discreta |
| `blender_additive_breast_volume.py` | `tools/blender_additive_breast_volume.py` | Añade dos elipsoides nuevos y los une con Boolean UNION Exact | Se ejecutó en115; produjo bultos visibles; rechazado |
| `blender_additive_volume_voxel.py` | `tools/blender_additive_volume_voxel.py` | Añade elipsoides y los fusiona con Voxel Remesh + suavizado | Se ejecutó en116; produjo anillos/depresiones; rechazado |
| `blender_sdf_dilate_existing.py` | `tools/blender_sdf_dilate_existing.py` | Crea el grafo Geometry Nodes malla→Mesh to SDF Grid→SDF Grid Offset→Grid to Mesh→suavizado; produce una malla SDF fuente (dilatada o erosionada) | Se ejecutó en varios checkpoints; el uso global se rechazó como resultado mamario |
| `blender_transfer_sdf_delta_local.py` | `tools/blender_transfer_sdf_delta_local.py` | Transfiere por BVH el delta de la malla SDF solo a una ROI mamaria sobre la topología original; ventana ROI, foco bilateral, exclusión de línea media, supresión superior, atenuación central y fairing gaussiano | Es la herramienta principal de la serie SDF localizada; se ejecutó muchas veces. La calidad de la forma resultante depende de la máscara y fue rechazada en varias ramas |
| `blender_multiview_samples.py` | `tools/blender_multiview_samples.py` | Renderiza vistas ortográficas del modelo3D en un muestreo orbital denso | Verificado en `checkpoint_014`: 82 vistas generadas |
| `u_curve_correction.py` | `tools/u_curve_correction.py` | Módulo de cálculo: normaliza puntos de referencia, ajusta parábola, calcula curvatura y propone un delta vertical suave para la curva U frontal | Compila; no está ejecutada sobre una malla ni integrada en la app |
| `app_selfcheck_bridge.py` | `tools/app_selfcheck_bridge.py` | Puente Python que lanza Blender y ejecuta la autoverificación sobre `checkpoint_014` | Verificado por consola: `APP_SELFCHECK_INTEGRATED_OK` |
| `app_wireframe_selfcheck.py` | `tools/app_wireframe_selfcheck.py` | Proyecta la malla evaluada real con la cámara activa, guarda render y coordenadas de aristas | Verificado sobre014: 13.380 vértices en encuadre, cobertura1.0; es autoverificación del modelo propio, no comparación con foto real |
| `app_volume_bridge.py` | `tools/app_volume_bridge.py` | Puente Python que lanza Blender y ejecuta el cálculo de volumen por regiones sobre014 | Verificado por consola: `APP_VOLUME_INTEGRATED_OK` |

## Scripts preexistentes del proyecto que se usaron (no creados por el asistente)

| Herramienta | Ubicación | Uso |
|---|---|---|
| `blender_mesh_anthropometry.py` | `tools/blender_mesh_anthropometry.py` | Área, volumen total, altura y perímetros por secciones |
| `blender_cleft_profile_metrics.py` | `tools/blender_cleft_profile_metrics.py` | Perfil3D del surco: profundidad centro−flanco por filas, curvatura y separación de picos |
| `blender_render_mesh_preview.py` | `tools/blender_render_mesh_preview.py` | Render arcilla frontal/lateral/espalda |

## Scripts generados que se borraron

Se eliminaron por indicación del usuario al descartar la línea de estiramiento superficial:

- `tools/blender_symmetric_radial_growth.py`
- `tools/blender_mirror_growth.py`
- `tools/blender_breast_volume_growth_scale.py`
- `tools/blender_smooth_delta_dose.py`

## Registros y documentación generados

- `docs/METODOLOGIA_SDF_LOCALIZADA.md` — SOP de la serie SDF localizada.
- `docs/METODOLOGIA_MAESTRA_FORMULAS_PARAMETROS.md` — fórmulas, parámetros, máscaras, dosis y reglas de forma acumuladas.
- `docs/references/r6_choices/R6_PER_BREAST_MEASUREMENTS_20261222.json` — mediciones consolidadas por mama/checkpoint.
- `docs/references/r6_choices/R6_SHAPE_DESCRIPTORS_TRACKED.json` — descriptores de forma del pliegue.
- `docs/references/r6_choices/INFRAMAMMARY_CURVE_METRIC.json` — métrica de curvatura lateral del polo inferior.
- `docs/media/sculpt_sessions/s01/multiview_014_dense/` — 82 vistas y hoja de contacto de014.
- `docs/media/sculpt_sessions/s01/app_selfcheck_integrated/` — salidas del módulo de autoverificación.
- `docs/references/mesh_anthropometry/` — mediciones y perfiles por checkpoint.

## Integración en la aplicación nativa

Se modificó `app/src/main/c/screens_modules.c` para añadir en **Módulos → Calibración** botones para autoverificación de retícula3D y volumen por regiones, con lanzamiento asíncrono mediante los puentes anteriores. Se compiló y copió un ejecutable a `dist/AvatarTrainingSuite.exe`. La ejecución de los puentes por consola está verificada; **la prueba de clic real dentro de la ventana nativa sigue pendiente**.

## Checkpoints y límites

Los archivos maestros presentes en `build/sculpt_sessions/s01` son `checkpoint_000.blend` a `checkpoint_014.blend`; los checkpoints posteriores a006 fueron creados de nuevo tras el borrado solicitado. La base de control es `checkpoint_006.blend`.

No hay rig articulado, no hay alineación pose/cámara contra pose07, no hay curva U de referencia calibrada y no hay validación R6/R7. `measurement_fit=false`.

## Completitud por herramienta (estimación de desarrollo, 2026-12-23)

Los porcentajes son una estimación interna de cuánto cubre cada script su función técnica prevista. No miden calidad anatómica, no son aprobación del usuario y no desbloquean R6/R7.

| Herramienta | Qué le falta | Completitud estimada |
|---|---|---:|
| `blender_transfer_delta_to_shapekey.py` | Solo se probó con topologías visibles equivalentes; falta manejo general de diferencias de topología, validación UV y prueba integrada en app | 65 % |
| `blender_contact_normal_relax.py` | No converge a cero de forma fiable; falta un solver de contacto real por pares o IPC | 20 % |
| `blender_local_smooth_crease.py` | Se ejecutó, pero no corrigió la forma; falta un criterio de parada objetivo y validación frontal/lateral | 25 % |
| `blender_voxel_region_volumes.py` | Funciona y cierra contra el volumen total; falta validar el error por resolución de vóxel y conectar la visualización de resultados en la UI | 85 % |
| `blender_additive_breast_volume.py` | Produce bultos visibles por los elipsoides; falta integración orgánica y conservación de UV/claves | 20 % |
| `blender_additive_volume_voxel.py` | La fusión deja anillos/depresiones; falta forma natural y retopología satisfactoria | 20 % |
| `blender_sdf_dilate_existing.py` | Funciona técnicamente como fuente global; falta localización real dentro del propio grafo y conservar UV/shape keys | 60 % |
| `blender_transfer_sdf_delta_local.py` | Implementado con ROI, focos, supresión, atenuación y fairing; falta validar visualmente la curva U, integrar la corrección directa y hacer estable la producción de forma natural | 65 % |
| `blender_multiview_samples.py` | Funciona y genera82 vistas; falta integración en la app y comparación automática de poses/curvas entre vistas | 80 % |
| `u_curve_correction.py` | Compila y tiene las fórmulas; falta calibrar la referencia, ejecutarlo como shape key y comprobar convergencia sobre malla | 35 % |
| `app_selfcheck_bridge.py` | El puente funciona por consola y el botón compiló asíncrono; falta prueba de clic real y mostrar el resultado dentro de la ventana | 70 % |
| `app_wireframe_selfcheck.py` | Proyecta la malla real; falta comparar contra fotos reales, alinear pose/cámara y mostrar la retícula superpuesta dentro de la app | 55 % |
| `app_volume_bridge.py` | El puente funciona por consola y el botón compiló asíncrono; falta prueba de clic real y presentar el JSON en una pantalla nativa | 70 % |

**Integración nativa global:** hay dos botones añadidos y compilados, pero el clic real no está verificado. La integración completa de todos los módulos pedidos está por debajo del 30 %; no existe todavía una herramienta rigada ni el flujo de pose/cámara contra referencia.

## Anexo 2026-12-23 — módulos nuevos de la ruta aprobada del motor de proporciones

El inventario anterior se conserva como antecedente de la línea experimental.
El usuario aprobó el plan [PLAN_INICIAL_MOTOR_PROPORCIONES.md](PLAN_INICIAL_MOTOR_PROPORCIONES.md);
el seguimiento vivo de módulos y app está en
[PROGRESO_MODULOS_APP.md](PROGRESO_MODULOS_APP.md).

| Módulo nuevo | Ubicación | Estado verificado | Falta |
|---|---|---|---|
| `blender_proportion_benchmark.py` | `tools/` | Operativo; banco de 6 estados × 12 vistas = 72 pares, 36 fit / 36 holdout; verdad geométrica y morphs completos. | Solo pose fija y cámara ortográfica sintética; no es vídeo real. |
| `trazo_proportion_benchmark_validate.py` | `tools/` | Operativo; 8/8 casos del banco; 72/72 vistas con IoU de proyección ≥0,995 (promedio 0,99682652); manifiesto de 366 artefactos con SHA-256. | Instrumento sintético; no valida anatomía. |
| `trazo_proportion_compare.py` | `tools/` | **T1 suficiente**; suite de 108 casos: 72 positivos `COINCIDE`, 36 negativos `NO_COINCIDE`, 0 FP/FN. | Solo CLI; no tiene UI. |
| `blender_proportion_morph_basis.py` | `tools/` | Exporta y verifica base lineal de los 12 morphs permitidos; error de linealidad ≤0,000162 mm / 0,000110 px. | Depende de pose/cámara fija del banco. |
| `trazo_proportion_estimate.py` | `tools/` | Estimador Powell v1 sobre máscaras fit, sin leer verdad ni holdout. **NO SUFICIENTE: 4/6 casos; CERRADO como prototipo.** El usuario requiere un estimador de mayores capacidades (T2 v2, en diseño). | S02 caderas (error máx. 18,84 mm) y S03 piernas (holdout mínimo 0,994204) no pasan; búsqueda agotada. No se pule más v1. |
| `blender_proportion_validate_estimate.py` + `trazo_proportion_grade_estimate.py` | `tools/` | Evaluación real en Blender y holdout completada; `RESULTADO_ESTIMADOR.json` con 4/6 y causa de los fallos. | No es validación R1–R6/R7 ni prueba en app. |
| `trazo_diagnose_t2_v1.py` | `tools/` | Diagnóstico T2 v2 Paso 0 completado; 6/6 D1–D6; matriz de 16 componentes: 7 CUMPLE, 3 PARCIAL, 6 NO CUMPLE; identifica brecha de optimización S02/S03 y desalineación objetivo ×4/×8. | Diagnóstico de solo lectura; no implementa el estimador v2. |
| `trazo_build_observations_v2.py` | `tools/` | T2 v2 Paso 1 completado; 72 observaciones enriquecidas (cobertura suave, contornos ×4, 256 landmarks anónimos de frontera/vista, barrido exacto por intervalos); PASA6/6. | Landmarks anónimos de silueta; faltan semánticos con score y retícula interna visible; no integrado aún a estimador. |
| `trazo_add_semantic_landmarks_rtmw.py` | `tools/` | A1 cerrado; RTMW local cargado1 vez;72/72 vistas con23 puntos y1656/1656 score≥0,5 e in_frame;72 NPZ crudos133; PASA6/6. | Predicciones con score, no ground truth; faltan retícula interna y uso en estimador. |
| `trazo_build_visible_reticle_v2.py` | `tools/` | A2 cerrado; retícula interna visible para72 vistas del T3 rigado actual con z-buffer ids×2, triángulos frontales/visibles, aristas internas y profundidad; PASA6/6. | Observación sintética del modelo verdadero; aún no es extracción en vídeo real ni se ha usado por el estimador. |
| `trazo_objective_v2.py` | `tools/` | B cerrado; objetivo fino×8 con pérdida soft Dice y cobertura suave; prueba verdad>v1 en soft y hard IoU×8 (6/6); PASA6/6; `hard_iou8` coincide diff0,0 con evaluación auditada. | Mide solo cobertura/silueta; no usa aún landmarks/retícula ni es arquitectura estimadora. |
| `trazo_reticle_inverse_estimator.py` | `tools/` | C cerrado; estimador v2 inverso regularizado anclado en retícula interna visible; evalúa B; Blender real6/6 estados; geom máx0,004257 mm; holdout36/36≥0,995. | Prototipo sintético con correspondencias2D dadas por A2; no generalización nueva ni extracción en vídeo real; no app. |
| `trazo_audit_estimator_c.py` | `tools/` | Auditoría C independiente C1–C6 (procedencia, identificación, Blender real, holdout, objetivo B, determinismo/integridad); PASA6/6. | Lee verdad solo para verificar; no es optimizador ni validación anatómica. |
| `trazo_uncertainty_d.py` | `tools/` | D cerrado: cobertura, SVD/identificabilidad, SE observable, LOVO geom/predicción, tiers y abstención;6 originales confianza alta; estrés7/7. | Incertidumbre condicional sintética, no calibrada ni generalización; no UI. |
| `trazo_audit_uncertainty_d.py` | `tools/` | Auditoría D1–D6 independiente; PASA6/6; determinismo de incertidumbre/estrés. | Sin valor de producto nativo. |
| `blender_proportion_fresh_e01.py` | `tools/` | E01:12 estados nuevos preregistrados renderizados144 vistas con el mismo motor T3; ningún estado igual a diseño. | Corpus sintético de desarrollo; no vídeo real/app. |
| `trazo_build_fresh_e01.py` | `tools/` | E01: máscaras GT, hashes y `FRESH_CORPUS_MANIFEST.json`; verifica12 estados/144 vistas y0 duplicados. | No modifica banco ni T3. |
| `trazo_build_fresh_reticle_e01.py` | `tools/` | E2: retícula interna visible fresca144/144; recall≥0,998246, IoU≥0,982364, internas dentro GT≥0,999324. | Mismo sensor sintético A2; no extracción real. |
| `trazo_estimator_c_fresh_e01.py` | `tools/` | E3: C congelado12/12 frescos; residuo máximo1,11632e-4 px; determinista. | Prueba sintética con correspondencias dadas; no T3 real/app. |
| `blender_proportion_validate_fresh_e01.py` | `tools/` | E4: evaluación real Blender de12 estimados nuevos; geom máx0,00438687 mm; fuente intacta. | Validación sintética, no anatómica. |
| `trazo_proportion_grade_fresh_e01.py` | `tools/` | E5: grader holdout12 nuevos con umbrales originales≥.995, geom≤3 mm;12/12 PASA;72/72 holdout. | No cambia umbrales ni app. |
| `trazo_uncertainty_d_fresh_e01.py` | `tools/` | E6: D congelada en12 nuevos;12/12 confianza alta,0 falsas; LOVO geom max0,00277296 mm. | Condicional sintético, no calibrado. |
| `trazo_audit_fresh_e01.py` | `tools/` | E7/E1–E7: auditoría integral de generalización/determinismo; PASA7/7. | Evidencia de prototipo sintético, no producto. |
| `trazo_audit_f0_real_video.py` | `tools/` | F0: abre/lee vídeo real y verifica pose/movimiento/contrato C/inventario retícula; auditoría PASA6/6. | Veredicto T3 real INSUFICIENTE por observación real no disponible; no estima ni crea malla. |
| `trazo_inventory_video_candidates_f1.py` | `tools/` | F1: inventario de los3 vídeos, hashes/decode, evidencia cian Gemini y matriz aptitud; PASA5/5. | Revisión de activos;0 vídeos adicionales calibran C directo; no extrae correspondencias. |
| `trazo_rgb_observer_onnx.py` | `tools/` | Rama B R0: observador RTMW/YOLOX ONNX local,491 frames de3 vídeos,100 %cobertura≥1 persona,887 detecciones hasta3 slots×23pts/score; PASA5/5. | Sólo observación real/pose; no es estimador de proporciones ni da verdad de morphs/cámara3D. |
| `trazo_rgb_pose_camera_r1.py` | `tools/` | Rama B R1: similitud2D Umeyama de887 detecciones a plantillas T3; auditoría PASA5/5,0 buenas; RMS medianos30,77–64,65 px. | NO SUFICIENTE para pose/cámara; no pasa a R2/R3; no estima proporciones. |
| `trazo_rgb_pose_camera_r1b.py` | `tools/` | R1b:5 subconjuntos pose-estables con mismo umbral; mejor27,7 % buenas, ninguno≥70 %. | NO SUFICIENTE; no se rebaja umbral ni se desbloquea R2/R3. |
| `trazo_rgb_landmark_descriptors_r0b.py` | `tools/` | R0b: añade16 aristas esqueléticas normalizadas+parche gris7×7 a887 detecciones R0; PASA5/5, cobertura≥99,73 %, determinista. | Descriptores observacionales, no pose3D/morphs ni silueta densa. |
| `trazo_rgb_dense_silhouette_r2a.py` | `tools/` | R2a piloto:144 siluetas densas (contorno2048pts+101 anchuras) desde76 máscaras nativas existentes; reconstrucción exterior limpia IoU≥0,99906; PASA5/5 como descriptor parcial. | Cobertura sólo68 frames/491=13,85 %, no suficiente para R1c/R3; Gemini wireframe con huecos no validado como silueta corporal. |
| `trazo_rgb_silhouette_batch_r2b.py` | `tools/` | R2b: BiRefNet ONNX local una carga,22 máscaras nuevas Gemini12/Raphael10,42 descriptores densos; Raphael reconstrucción≥0,99949; PASA5/5 como lote parcial. | Cobertura total90frames/491=18,33 %, aún parcial; Gemini huecos marcados; no estima proporciones. |
| `trazo_rgb_informe_local.py` | `tools/` | Generador local de informe consolidado T3-RGB: lee14 validaciones, recalcula hashes, extrae métricas y escribe `docs/INFORME_LOCAL_T3_RGB.md` + índice JSON. | No ejecuta modelos ni red; PASA de auditoría no equivale a capacidad; no modifica evidencia. |
| `trazo_local_sweep.py` | `tools/` | Lanzador local genérico de barridos: config JSON predeclarada, trials aislados/reanudables, presupuesto, ranking por validación, evaluación final única e informe+índice agregado. Autoprueba sintética5/5. | No ejecuta modelos por sí; impedir ranking por test; no declara capacidad/anatomía. Requiere trabajador que escriba metrics.json. |

**Pruebas archivadas:** `docs/references/motor_proporciones/pruebas_parte1/`
contiene el informe visual, la auditoría independiente y las hojas que se
mostraron al usuario. Los resultados por parte están en
`docs/references/motor_proporciones/benchmark_v01/`,
`.../cotejador_v01/` y `.../estimador_v01/`.

**Aplicación:** actualizada el 2026-12-23 con integración nativa parcial:
`dist/AvatarTrainingSuite.exe` SHA-256
`92d4a3d9727e89dc4386784b305253034e99e59e51facadffd7c891580a56438`
(717 526 bytes). Módulos añade la pestaña T3-RGB que lee/regenera el informe local.
El editor por etapas del motor nuevo aún no está integrado en la UI. Ver
`docs/pasadas/2026-12-23_t3rgb_app_panel_t3rgb_y_limpieza.md`.
