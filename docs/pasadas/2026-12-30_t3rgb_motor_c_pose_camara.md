# Reporte — 2026-12-30 — T3-RGB: pose y cámara en C, conectadas a la pantalla de foto

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; segunda pieza: pose y cámara.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «continua con la siguiente pieza, la conectas completamente a la aplicación y muestrame el codigo para saber que no me estas engañando».
- **Entrega verificable:** binario v2 del T3 con esqueleto (padres, cabezas de reposo, 15 articulaciones, 10 restricciones); solver en C que estima cámara (similitud 2D ortográfica frontal: escala, giro en el plano y traslación) y pose (giros en el plano de la cámara por hueso) con los 15 puntos manuales y error de reproyección por articulación; integración en la pantalla de foto con botón «Alinear T3 con pose y cámara (C)» que proyecta el T3 sobre la foto y dibuja su retícula y las 15 articulaciones; sin Python.
- **Prueba de aceptación:** caso sintético con pose y cámara conocidas (brazo girado 0,35 rad; escala 420 px/m; giro 0,2 rad; traslación 450,600): reproyección ~0, giro recuperado y cámara recuperada; selftest de la app; compilación; prueba en foto real con puntos manuales.
- **Herramientas que reutiliza:** `motor_t3.c/.h`, exportador de Blender, binario del modelo, `motor_t3_pose_init/fit/eval_kept_pose/project`.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** pantalla de foto con el botón C; el selftest arranca la app con el motor C y ejecuta la prueba sintética. No hice clic real; la app estaba abierta al instalar.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` sin tocar.

## Resultados

- **Binario v2:** `assets/models/motor/t3_modelo_motor_v1.bin` SHA `64aaae3a…`, 23.210.688 bytes; exportador `48e9ce02…`; manifiesto `d37def2c…`. Añade al formato v1: `bone_parent`, `bone_rest_head`, `joint_rest` (15), `joint_bone`, `c_target`, `c_parent`, `c_bone` (10 restricciones). Los pesos y la evaluación no cambian.
- **Código C:** `motor_t3.c` SHA `fd482ad0…`; `motor_t3.h` `ec7eb890…`; `screens_photo.c` `d1187d60…`.
  - `motor_t3_pose_init/fit/eval_kept_pose/project`.
  - Cámara: similitud compleja `p = c·(X − iZ) + t` ajustada por mínimos cuadrados con cuello, hombros y caderas (5 puntos). Es una cámara ortográfica frontal con escala, giro en el plano y traslación; no estima azimut/elevación ni perspectiva.
  - Pose: cada restricción gira en el plano de la cámara (eje Y de mundo) el hueso indicado y todos sus descendientes, alrededor de la cabeza del hueso, para apuntar la articulación hija observada. Cadena: brazos (hombro→codo→muñeca), piernas (cadera→rodilla→tobillo), cuello y mandíbula. Sin rotaciones fuera del plano.
  - Error de reproyección por las 15 articulaciones, RMS y máximo.
- **Prueba sintética (C, dentro del selftest de la app):** `MOTOR_T3_POSE_OK rms_px=0.0000 max_px=0.0001 cam_scale=420.000 cam_rot_deg=11.459 cam_err=2.126e-05 arm_angle_deg=20.054`; `MOTOR_T3_POSE_PASS`; `MOTOR_T3_PASS`; selftest 54 fotogramas OK. Recupera 0,35 rad = 20,054° y la cámara de 420 px/m y 11,459° con error 2,1e-5.
- **Datos reales de prueba (diagnóstico, NO validación):** con el arnés C `build/pose_photo_test.c`:
  - foto sentada `19327770_003_f70c.jpg` (1081×1920, puntos del esqueleto antiguo): RMS 38,626 px, máx 82,257 px; tobillos 80,8/82,3 px, muñecas 45,8/42,6 px.
  - render base de pie (900×1200, puntos RTMW antiguos): RMS 53,140 px, máx 102,335 px; tobillos 101,7/102,3, rodillas 62,8/66,8, cabeza 73,5; muñecas 1,8/2,6.
  - Esos puntos no son centros articulares del modelo (son landmarks de IA o de una pose distinta) y la pose sentada exige giros fuera del plano que este solver no hace. Por tanto el error grande no demuestra que el solver falle en su caso soportado, pero tampoco valida fotos reales. El caso soportado hoy es vista frontal, cámara ortográfica con giro en el plano y cambios de pose en el plano; no poses con profundidad (sentado con rodillas hacia la cámara) ni vistas laterales/giradas.
- **Integración en la app:** `motor_pose_app` carga el binario una vez desde `..\assets\models\motor\t3_modelo_motor_v1.bin`, lee los 15 puntos normalizados de la foto, ajusta cámara y pose en C, evalúa el cuerpo (13.380 vértices) con la pose resuelta, proyecta con la cámara estimada, genera los triángulos frontales (16.228 de 26.756 con `normal.y < 0`) y los dibuja en magenta con los 15 puntos articulares en blanco; la etiqueta muestra el error medio y máximo. Botón en el panel manual de la pantalla de foto: «Alinear T3 con pose y cámara (C)» / «Ocultar T3 alineado en C». Ninguna parte de la medición de esta pieza llama a Python.
- **App:** compilada RC0; instalada `dist/AvatarTrainingSuite.exe` SHA `00be0f73ff8d12658b0aeef11b552bfe905177baee0b6784354baa20770c9b76`; anterior `d2a6a811…` en `.viejo11-20261230`. Estaba abierta al instalar: cerrar y reabrir. No hice clic ni captura de la app nueva.
- **Límites:** es la primera versión de pose/cámara: ortográfica frontal, giros solo en el plano, sin azimut/elevación, sin perspectiva, sin rotaciones fuera del plano, sin validación en foto real. No hay aún correspondencias, medida por triángulo, dosis desde la retícula, rerender ni rollback. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
