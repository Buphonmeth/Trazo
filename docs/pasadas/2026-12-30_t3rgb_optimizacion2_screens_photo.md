# Reporte — 2026-12-30 — revisión e incorporación de `screens_photo.c` optimizado (optimizacion2)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — integración nativa; optimización de la pantalla de foto.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «@C:\Users\Jesus\Desktop\optimizacion2.txt aqui otra optimizacion de codigo para que revises e incorpores».
- **Entrega verificable:** incorporar a `app/src/main/c/screens_photo.c` las mejoras del archivo: coordenadas de pantalla de las articulaciones precalculadas (`project_joints_screen`), `ui_polyline` para triángulos con comprobación de índices, `path_equals` para comparar rutas, búfer estático del cuerpo en la pose C sin `malloc/free`, culling 2D, y eliminar el panel antiguo muerto; conservar las funciones de la pantalla y corregir los defectos del archivo entregado.
- **Prueba de aceptación:** compilación RC0, selftest de la app con `MOTOR_T3_PASS` y `MOTOR_T3_POSE_PASS`, y comprobación de que el culling 2D dibuja las caras frontales correctas (16.228) y no las traseras (10.520).
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** selftest de la app; sin clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…`.

## Revisión del archivo entregado

- **Correcto:** `path_equals` (normaliza separadores); `ui_polyline` con 4 puntos y comprobación de índices; `project_joints_screen` y paso de las articulaciones ya proyectadas a `draw_photo_base`, `draw_brunet` y `draw_skeleton`; `g_body_buf` estático (evita 240 KB de malloc/free en cada ajuste); eliminar `photo_panel` antiguo (ya no se usaba en modo manual); `ui_flush`/`gfx_scissor_off` al final del panel.
- **Defectos encontrados y corregidos:**
  1. Llamaba a `photo_reset_joints(p)`, que **no existe** en el proyecto (en `photo.c`/`photo.h` no está). Se sustituye por `photo_default_joints(p); photo_analyze(p); g_ret_on = false; g_pose_on = false;`.
  2. `const uint32_t *tris = g_motor.tris;` mezcla tipos (`MotorT3.tris` es `int32_t *`). Se cambia a `const int32_t *`.
  3. **Culling invertido:** con la orientación del binario, las caras frontales tienen `cross2d < 0` (probado: 16.228 frontales con `ny<0` y signo negativo; 10.520 con `cross2d>0`, que son las traseras). El archivo hacía `if (cross2d <= 0) continue`, que se quedaba con las traseras. Se cambia a `if (cross2d >= 0) continue`.
  4. El archivo no incluía `scr_photo` (la función principal de la pantalla) ni las funciones `Guardar medidas CSV`, `Abrir overlay del cotejo (PNG)` y el aviso de límites del panel manual. Se conserva la estructura y se reincorporan esas funciones; el antiguo `photo_panel` se elimina.
- **No se toca:** `motor_t3.c/.h` ni el binario del modelo.

## Resultados

- **`app/src/main/c/screens_photo.c` SHA `b8eac3d3…`**, 35.370 bytes, 804 líneas (antes 60.041 bytes / 1.316 líneas). Se elimina el antiguo `photo_panel` (muerto en modo manual) y `metric_row` (quedaba sin uso); se incorpora la pantalla optimizada con `scr_photo` adaptada.
- **Mejoras aplicadas:** `path_equals` (se usa en `ret_load` y en las comprobaciones de foto de `scr_photo`); `project_joints_screen` y articulaciones ya proyectadas en `draw_photo_base`, `draw_brunet` y `draw_skeleton`; `ui_polyline` con comprobación de índices para los triángulos; `g_body_buf` estático para la evaluación de la pose (240 KB, sin `malloc/free` por ajuste); `ui_flush`/`gfx_scissor_off` al final del panel.
- **Defectos del archivo entregado corregidos:** (1) `photo_reset_joints` no existe → se usa `photo_default_joints` + `photo_analyze` y se apagan los overlays; (2) `const uint32_t *tris` → `const int32_t *`; (3) culling 2D invertido: las caras frontales del binario tienen `cross2d < 0` (medido: 16.228 frontales con `ny<0`; 10.520 con `cross2d>0`, que son traseras; coincidencia frontales∩cross2d>0 = 0) → se cambia a `if (cross2d >= 0) continue`; (4) el archivo no traía `scr_photo` ni los botones «Guardar medidas CSV» y «Abrir overlay del cotejo (PNG)» ni el aviso de límites: se conservan.
- **Compilación y selftest:** `tools/build_win.py --app --selftest` RC0. Salida: `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380 skin_k=8 skin_norm=1`; `MOTOR_T3_VERIFY actual_m=3.576e-07 dose_m=3.576e-07 proj_px=0.000183 proj_py=0.000748`; `MOTOR_T3_POSE_OK rms_px=0.0000 max_px=0.0001 cam_scale=420.000 cam_rot_deg=11.459 cam_err=2.126e-05 arm_angle_deg=20.054`; `MOTOR_T3_POSE_PASS`; `MOTOR_T3_PASS`; `selftest OK: 54 fotogramas`.
- **Binario:** contiene «Medición manual T3» y «Guardar medidas CSV»; no contiene «Procesar todo (1 botón)». Instalado `dist/AvatarTrainingSuite.exe` SHA `3d1b10aa5daa654037c323cfc377d8e41be0f15d953d3a6218fc9ea789fab5af`; anterior `00be0f73…` en `.viejo12-20261230`; la app no estaba abierta al instalar.
- **Sin cambios de modelo:** candidato `68704706…` y estado `35d29a8a…` intactos; no se usó IA ni Python en la medición C.
- **Límite:** no hice clic ni captura de la app; la verificación es compilación, selftest y conteo de caras con el mismo culling. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
