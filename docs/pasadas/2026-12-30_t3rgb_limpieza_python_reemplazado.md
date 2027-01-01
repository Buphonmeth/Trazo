# Reporte — 2026-12-30 — limpieza: eliminar Python/datos reemplazados por las piezas en C

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — retirada de la ruta Python/IA reemplazada por el motor en C.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «las piezas que ya estén en c integradas tienes que eliminar la que remplazó en Python porque no tenemos mucho espacio en disco».
- **Entrega verificable:** borrar el stack Python/IA que la app ya no usa (Sapiens2, dependencias, forward_R1 y modelos/entradas asociadas) y los generadores/proyecciones Python reemplazados por el motor C; conservar todo lo que la ruta actual de la app aún ejecuta (trabajador manual, traductor, cotejador para la retícula observada, exportador de Blender) y los datos que estos leen (PERFIL_BASE_T3_2D.json, SENSIBILIDAD_MORFOS_2D.json, anotaciones angle_000, t3_manual_joints_000.json, binario del motor).
- **Prueba de aceptación:** (1) borrado de los directorios/archivos indicados; (2) el selftest de la app sigue pasando; (3) el traductor de medidas sigue funcionando sin forward_R1; (4) el binario del modelo y el estado/candidato siguen intactos; (5) informar de los bytes liberados.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** selftest de la app tras la limpieza.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…`.

## Criterio de borrado

- **Se borra:** lo que el motor C/manual reemplazó y la app ya no llama: Sapiens2 y sus dependencias Python (`build/vendor/sapiens2_checkpoints`, `sapiens2`, `sapiens_deps`), los datos forward de la ruta BODY2/IA que solo usa la calibración base (`docs/references/motor_proporciones/t3_rgb_v2/forward_R1`), `sam2_b.pt`, las entradas IA antiguas (`trazo_medir_foto.py`, `trazo_trabajador_geometrico_entrada.py`) y los generadores/proyección Python reemplazados por C (`blender_t3_reticle_joints.py`, `blender_t3_triangle_annotations_actual.py`, `trazo_triangle_overlay.py`).
- **Se conserva:** `trazo_trabajador_foto_manual.py`, `trazo_medidas_a_modelo.py`, `trazo_foto_perfil_completo.py` (el traductor los importa y usa los JSON de `assets/models/candidates/t3_foto_perfil_completo/`), `trazo_cotejo_reticula.py` (retícula observada y medidas; el trabajador lo llama), `trazo_secciones_reticula.py`, `blender_motor_t3_export.py`, `assets/models/motor/t3_modelo_motor_v1.bin`, anotaciones y JSON de la retícula actual, `dist/measure` (BiRefNet lo referencia código C de la app; no es Python reemplazado por esta pieza) y `build/vendor/notification_deps`.

## Resultados

- **Liberado: 8,008 GiB** (medido antes/después con PowerShell; ≈8,6 GB decimales):
  - `build/vendor/sapiens2_checkpoints` 3,484 GiB · `build/vendor/sapiens2` 0,107 GiB · `build/vendor/sapiens_deps` 0,837 GiB (stack Sapiens2/IA; se conserva `build/vendor/notification_deps`).
  - `docs/references/motor_proporciones/t3_rgb_v2/forward_R1` 3,429 GiB (datos forward BODY2/IA; el traductor actual usa `PERFIL_BASE_T3_2D.json` y `SENSIBILIDAD_MORFOS_2D.json` en `assets/models/candidates/t3_foto_perfil_completo/`, comprobado).
  - `sam2_b.pt` 154,394 MiB (modelo IA sin referencias en `tools/`).
  - Scripts Python eliminados: `tools/trazo_medir_foto.py`, `tools/trazo_trabajador_geometrico_entrada.py`, `tools/blender_t3_reticle_joints.py`, `tools/blender_t3_triangle_annotations_actual.py`, `tools/trazo_triangle_overlay.py`.
- **Conservado (comprobado que existe):** `assets/models/motor/t3_modelo_motor_v1.bin`; `PERFIL_BASE_T3_2D.json` y `SENSIBILIDAD_MORFOS_2D.json`; `angle_000/t3_triangle_projection.npz`; `t3_manual_joints_000.json`; `trazo_trabajador_foto_manual.py`; `trazo_medidas_a_modelo.py`; `trazo_foto_perfil_completo.py`; `trazo_cotejo_reticula.py`; `trazo_secciones_reticula.py`; `blender_motor_t3_export.py`; `dist/measure` (BiRefNet lo referencia `platform_win32.c` de la app; no es Python reemplazado por el motor C).
- **Verificación tras borrar:**
  - Selftest de la app (binario ya compilado): `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380 skin_k=8 skin_norm=1`; `MOTOR_T3_VERIFY actual_m=3.576e-07 dose_m=3.576e-07 proj_px=0.000183 proj_py=0.000748`; `MOTOR_T3_POSE_OK rms_px=0.0000 max_px=0.0001 cam_scale=420.000 cam_rot_deg=11.459 cam_err=2.126e-05 arm_angle_deg=20.054`; `MOTOR_T3_POSE_PASS`; `MOTOR_T3_PASS`; `selftest OK: 54 fotogramas`.
  - Traductor actual sin `forward_R1` (propuesta sin aplicar): `MEDIDAS_A_MODELO_OK`, `status=PROPUESTA_DESDE_MEDIDAS_NO_APLICADA`, 44 controles, RC0. No se aplicó nada.
  - Candidato `68704706…` y estado `35d29a8a…` intactos.
- **Lo que sigue siendo Python porque la app todavía lo ejecuta:** el trabajador manual (GrabCut + anchos), el traductor de medidas y el cotejador de la retícula observada/medidas; el cotejador conserva además la antigua alineación T3, que ya está reemplazada por la pose/cámara en C para el botón nuevo, pero la usa para generar su overlay de la retícula observada. Hasta que esa medición pase a C, no se borran. El motor C ya no usa ninguno de esos scripts para modelo, pose, cámara ni proyección.
- **Pendiente opcional (no borrado):** `dist/measure/birefnet-general-lite.onnx` (224 MB, la app C aún lo referencia para la ruta de referencias); salidas de sondas Sapiens2/pointmap (~235 MB) y scripts históricos que citan datos borrados, fuera de la ruta de la app. Se pueden retirar si se confirma; no los toqué para no romper rutas existentes.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
