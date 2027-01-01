# Auditoría de conexión de herramientas existentes

Generado `2026-12-24T07:19:46+00:00`.

## Resumen

- Herramientas Python en `tools/`: **252**.
- Conectadas directas a la app: **15**.
- Referenciadas desde una herramienta conectada (indirectas,no verificado en ejecución): **24**.
- Sólo CLI sin referencia en la app: **213**.
- Ejecutables nativos inventariados: **5**.

## Ejecutables nativos

| Nombre | Estado | Evidencia |
|---|---|---|
| AvatarTrainingSuite.exe | `HOST_APP_NATIVA` | interfaz Win32 activa |
| TrazoMeasure.exe | `CONECTADA_INDIRECTA_NATIVA` | platform_win32.c plat_compare_views lo invoca;plat_measure_native existe sin llamada directa localizada |
| TrazoCompare.exe | `CONECTADA_DIRECTA_NATIVA` | menú M_2D_COMPARE → plat_compare_views() → compare/TrazoCompare.exe |
| TrazoSolver.exe | `EXE_NO_INVOCADO_POR_APP_ACTUAL` | no hay llamada en C a TrazoSolver.exe;el botón Solver restringido llama al solver Python trazo_constrained_deform.py |
| avatar_render.exe | `NO_CONECTADA` | sin referencia en app/src/main/c |

## Scripts con conexión directa

| Script | Punto de llamada |
|---|---|
| `app_selfcheck_bridge.py` | Módulos Prueba 3D · botón autoverificación |
| `app_volume_bridge.py` | Módulos Prueba 3D · botón volúmenes |
| `blender_mpfb_morph.py` | platform_win32 · puente MPFB |
| `comfy_bridge.py` | Menú 2D/IA · plat_start_tool |
| `makehuman_bridge.py` | Menú 3D · plat_start_tool |
| `onnx_engine.py` | Menú 2D/IA · plat_start_tool |
| `refs_privadas.py` | platform_win32 · referencias privadas |
| `trazo_app_worker.py` | SC_CHAR3D · worker de acciones |
| `trazo_constrained_deform.py` | Módulos · botón Solver restringido (Python) |
| `trazo_intake.py` | platform_win32 · referencias locales |
| `trazo_laboratorio_acciones.py` | Módulos Laboratorio/Tamaño · despachador de acciones |
| `trazo_perchance.py` | Módulos Perchance · mod_tool |
| `trazo_reference_db.py` | platform_win32 · botón base referencias |
| `trazo_rgb_informe_local.py` | Módulos T3-RGB · Regenerar informe local |
| `trazo_ui_status.py` | Módulos · mod_refresh |

## Scripts referenciados de forma indirecta

`app_wireframe_selfcheck.py`, `blender_cp2_pose07.py`, `blender_t3_editor_apply.py`, `blender_voxel_region_volumes.py`, `test_local_infra_t3rgb.py`, `trazo_consensus.py`, `trazo_cp1_observation07.py`, `trazo_cp2_articulado07.py`, `trazo_cp2_posefit07_baseline.py`, `trazo_local_sweep.py`, `trazo_local_sweep_selftest_worker.py`, `trazo_pose_articulated.py`, `trazo_pose_normalize.py`, `trazo_r6_cleft.py`, `trazo_recetas_rescate.py`, `trazo_review.py`, `trazo_rgb_fusion.py`, `trazo_rgb_landmark_descriptors_r0b.py`, `trazo_rgb_observer_onnx.py`, `trazo_simetria.py`, `trazo_spec_preview.py`, `trazo_wireframe.py`, `trazo_wireframe_dense.py`, `trazo_wireframe_mesh.py`

## Scripts sólo CLI (agrupado por prefijo)

| Prefijo | Cantidad |
|---|---:|
| `blender` | 64 |
| `rgb` | 16 |
| `build` | 10 |
| `breast` | 9 |
| `audit` | 5 |
| `render` | 5 |
| `texture` | 5 |
| `proportion` | 5 |
| `measure` | 4 |
| `landmark` | 4 |
| `multihmr` | 4 |
| `pose` | 4 |
| `anny` | 3 |
| `body` | 3 |
| `r6` | 3 |
| `sapiens2` | 3 |
| `auto` | 2 |
| `prompts` | 2 |
| `remesh` | 2 |
| `candidate` | 2 |
| `carve` | 2 |
| `dense` | 2 |
| `measurement` | 2 |
| `morph` | 2 |
| `raphael` | 2 |
| `regularized` | 2 |
| `uncertainty` | 2 |
| `calibrate` | 1 |
| `check` | 1 |
| `clean` | 1 |
| `estetica` | 1 |
| `export` | 1 |
| `fix` | 1 |
| `gen` | 1 |
| `synthetic` | 1 |
| `test` | 1 |
| `add` | 1 |
| `anatomy` | 1 |
| `areola` | 1 |
| `base3d.py` | 1 |
| `character.py` | 1 |
| `character` | 1 |
| `coordinate` | 1 |
| `cp1` | 1 |
| `diagnose` | 1 |
| `estimator` | 1 |
| `fit.py` | 1 |
| `geometry` | 1 |
| `inventory` | 1 |
| `inverse` | 1 |
| `look.py` | 1 |
| `look` | 1 |
| `marks2d.py` | 1 |
| `marks` | 1 |
| `multiview` | 1 |
| `notificacion.py` | 1 |
| `objective` | 1 |
| `pose.py` | 1 |
| `preserve` | 1 |
| `reticle` | 1 |
| `sculpt` | 1 |
| `showcase` | 1 |
| `state` | 1 |
| `t3` | 1 |
| `triangle` | 1 |
| `upscaled` | 1 |
| `video` | 1 |
| `voxel` | 1 |
| `wardrobe.py` | 1 |
| `wardrobe` | 1 |
| `u` | 1 |

## Lectura

- La conexión directa es sólo **15 de252** scripts;hay219 sólo CLI.
- **TrazoCompare.exe** está conectado por ruta nativa desde el menú de comparación. **TrazoMeasure.exe** sólo se usa dentro de esa comparación;su función nativa directa no tiene llamada localizada. **TrazoSolver.exe** no es el solver que lanza el botón Solver restringido. **avatar_render.exe** no está referenciado por la app.
- Entre los no conectados están herramientas sustantivas de medición,pose,entrenamiento,wireframe,geometría,exportación,calibración y recetas;el detalle completo por nombre,hash,referencias y estado está en el JSON de al lado.
- Esta auditoría no arregla ni lanza nada;fija la lista de trabajo.
