# Reporte — 2026-12-29 — T3-RGB: poner en la app la base experimental mejor con relleno medial y rig limpio v03

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — usar en la app la base experimental mejor ya existente (`build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend`, SHA `d6521a10…`, 91 claves, relleno medial suave v2 a 1,0, `TrazoRigLimpio_v03` en pose), en lugar de seguir mostrando el candidato de la base T3 antigua.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** el usuario preguntó por qué en la app se veía el modelo feo anterior y si no se había puesto el modelo 3D mejor «esperando no sé qué validación». Efectivamente, la base experimental mejor nunca se llevó a la app. Ahora se integra como base de generación del candidato de la app; la T3 canónica de `assets/models/base_t3/trazo_base_t3_v01_rigged.blend` se conserva intacta.
- **Entrega verificable:** nueva base de app `assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend` (copia íntegra de la experimental v1.0); pipeline de la app (`trazo_laboratorio_acciones.py aplicar`) apuntando a ella; `blender_t3_editor_apply.py` aceptando la nueva base y resolviendo el rig por el modificador Armature; `blender_t3_jiggle_rig.py` aceptando la base/rig nuevos y las 92 claves (medial + plenitud); backup previo; apply de la cadena con el estado actual; reporte.
- **Prueba de aceptación:** A1 la T3 canónica `d2d1d05d…` queda intacta; B2 la nueva base coincide byte a byte con la experimental v1.0 (`d6521a10…`); A3 la cadena `trazo_laboratorio_acciones.py aplicar` termina RC0 usando la nueva base; A4 el candidato resultante conserva el relleno medial a 1,0, la clave de plenitud 0,239356, rig `TrazoRigLimpio_v03` con pose y 92 claves; A5 el render/órbitas se regeneran y la app abierta puede mostrarlos; A6 existe backup y rollback de los archivos tocados.
- **Prueba en la app nativa:** la app ya está abierta; la cadena `aplicar` es la que usa el botón Guardar/actualizar y el worker de foto. Se ejecuta la cadena real; no se hace clic adicional con CUA. Se informa el resultado exacto; si el jiggle/órbitas fallan con la base nueva, se corregirá antes de dar por cerrada la integración.
- **Método de medición:** copia y comparación de hashes/SHA; estructura Blender (claves, rig, huesos, pose) y manifiesto de aplicación. Sin nuevas mediciones antropométricas.
- **Medidas de la base:** T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La base experimental con relleno medial es un candidato visual no validado anatómicamente; el usuario la pide expresamente.
- **Porcentaje/casos definidos:** criterios A1–A6. No se presenta como validación anatómica ni como aprobación del usuario de la base canónica.
- **Herramientas existentes que reutilizo:** `build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend`, `tools/blender_t3_editor_apply.py`, `tools/blender_t3_jiggle_rig.py`, `tools/trazo_laboratorio_acciones.py`, `trazo_t3_editor_custom_candidate.blend/.glb`, `EDITOR_APPLY_STATE.json` (manifiesto de aplicación), renders y estado actuales.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. No se tocan referencias ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`BASE_MEDIAL_V1_EN_LA_APP / CANDIDATO_92_CLAVES / RIG_LIMPIO_V03_EN_POSE / NO_VALIDADO`

## Alcance concreto
- **Sí:** copiar la base experimental v1.0 a un nuevo asset de base de la app; adaptar la cadena de aplicación y el jiggle al rig `TrazoRigLimpio_v03` y a las 92 claves; backup; aplicar el estado actual sobre la nueva base; verificar el resultado; documentar.
- **No:** no modificar la T3 canónica `trazo_base_t3_v01_rigged.blend`; no sobrescribir la base experimental original; no cambiar la pose/cámara T3 canónica; no borrar el candidato ni los renders previos sin backup; no reclamar validación anatómica.

## Datos de partida
- Base experimental v1.0: `build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend`, SHA-256 `d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198`, 10.779.043 bytes; 19.158 vértices; 91 claves; `TrazoRigLimpio_v03`, 163 huesos, pose no identidad en `upperarm01.L/R` y `upperleg01.L/R`; clave `trazo_muslo_medial_volumen_suave_v2=1,0`. No tiene `trazo_mama_plenitud_lateral_v1`; el aplicador la añadirá con el estado.
- Candidato actual de la app: 91 claves (sin medial), rig `Mujer_Base_MPFB.rig` sin pose. Estado actual `dfd721b0…` (48 morphs) tras la última aplicación BODY2.
- T3 canónica: `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`.
- App abierta (`AvatarTrainingSuite`, PID 28400) sin cadena en curso (LAB `TERMINADO_OK`, 15:13:24). No hay Blender/Python activos.

## Ejecución y resultados
- **Base nueva de la app:** `assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend`, copia byte a byte de la experimental v1.0 → SHA-256 `d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198`. La T3 canónica `trazo_base_t3_v01_rigged.blend` sigue intacta (`d2d1d05d…e3e6`). Backup previo en `build/backup_pre_base_mejor_20261229/` (9 archivos: estado, candidato BLEND/GLB, manifiesto, render y los tres scripts + T3 canónica).
- **Cambios en pipeline:** `trazo_laboratorio_acciones.py` usa la base nueva en la acción `aplicar`; `blender_t3_editor_apply.py` acepta el SHA de la base nueva, resuelve el rig por el modificador Armature si el nombre antiguo no existe, acepta 82 claves o 91 con `trazo_muslo_medial_volumen_suave_v2`, reutiliza las claves custom existentes en vez de duplicarlas y actualiza/reutiliza el seguimiento facial de accesorios ya existente; `blender_t3_jiggle_rig.py` resuelve también el rig por modificador y acepta 92 claves (con medial y plenitud). Tres fallos intermedios esperables (estructura, accesorios con shape keys, claves custom duplicadas) se corrigieron antes de la ejecución final.
- **Ejecución final real:** `tools/trazo_laboratorio_acciones.py aplicar` → **RC=0**, `LAB_ESTADO=TERMINADO_OK`, **228,18 s**, etapas automáticas `recetas 0,08 s`, `informe 0,20`, `review 0,24`, `jiggle_ligero 14,72`, `orbitas 71,02`, `jiggle_periodico 12,34`, `animacion_giratoria 88,14`, todas returncode 0.
- **Resultado:** manifiesto `EDITOR_APPLY_STATE.json`: estado `dfd721b0d1b1…`, `structure_after_reopen.shape_keys=92`, `source.path=assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend`, `source.expected_sha256=d6521a10…`, `source.unchanged=true`, GLB import `[92,2,2,2]` OK, plenitud `0,239356`. Candidato BLEND `2d3c885fce0a8639…` (15:16:43), GLB `e97a410662ba46d7…` (15:16:58), render frontal `cbf14344cbad1d99…` (15:16:53). La base nueva conserva `trazo_muslo_medial_volumen_suave_v2=1,0` y `TrazoRigLimpio_v03` en pose; las demás claves del estado actual (48 morphs) se aplicaron encima.
- **Revisión visual del agente:** el render nuevo muestra brazos en pose más natural y el hueco entre piernas cerrado por el relleno medial; se ve distinto del T3 de brazos abiertos que mostraba la app. La app está abierta y usa este candidato/render (si la pestaña no se refresca sola, cambiar de pestaña o reabrir). **No es validación anatómica ni aprobación estética**; `measurement_fit=false`; T3 sigue NO APROBADO; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
