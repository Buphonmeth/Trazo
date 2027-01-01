# Reporte — 2026-12-30 — T3-RGB: pose y cámara 3D en C

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; pieza CP2 de pose y cámara 3D.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «pues construye pose y camara 3d pero deja las anotaciones de que le falta al codigo».
- **Entrega verificable:** `motor_t3.c/.h`: campos de cámara 3D ortográfica en `MotorT3Pose` (ejes right/up/forward, escala y traslación), rotación 3D de huesos por eje arbitrario, `motor_t3_pose_fit_3d` con refinamiento Levenberg-Marquardt desde el ajuste 2D, proyección general que conserva la ruta 2D existente; autotest sintético con pose/cámara 3D conocidas; integración en la app con botón «Alinear T3 con pose y cámara 3D (C)» y modo 2D/3D; anotaciones `PENDIENTE` de lo que falta (perspectiva, confianza por punto, profundidad, validación real, CP7).
- **Prueba de aceptación:** compilación RC0; el autotest 2D existente sigue pasando; el autotest 3D sintético reduce la reproyección frente al ajuste 2D y devuelve error bajo; selftest con `MOTOR_T3_POSE_PASS`, `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS` y 54 fotogramas; instalación de la app.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** botón 3D en el panel de foto; compilación y selftest; no hago clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

## Método

- **Cámara 3D ortográfica:** `MotorT3Pose` añade `cam_3d`, ejes ortonormales right/up/forward, escala y traslación. La proyección es `px = escala·(right·P) + tx`, `py = -escala·(up·P) + ty`; la profundidad es `forward·P`. Sin perspectiva ni distorsión en esta pieza.
- **Inicialización:** se conserva el ajuste 2D existente y se convierte su similitud (escala, giro en el plano, traslación) a una cámara 3D con ejes en el plano y forward=(0,1,0).
- **Pose y cámara 3D:** refinamiento por Levenberg-Marquardt con 6 parámetros de cámara (vector de rotación 3D, log-escala, tx, ty) y 3 por restricción de hueso (10 restricciones), aplicando rotaciones 3D alrededor de la cabeza del hueso y actualizando las articulaciones. Los residuos son la reproyección de las 15 articulaciones; la ambigüedad de profundidad de una sola vista se regulariza con un prior suave hacia el ajuste base.
- **Conservación:** el ajuste 2D y sus llamadas siguen disponibles; el 3D se marca en `MotorT3Pose.cam_3d` y se usa en `motor_t3_pose_project`. Si el 3D no mejora, se conserva el 2D.
- **Anotaciones:** se documentan los huecos: sin perspectiva/distorsión, sin confianza por punto, ambigüedad de profundidad de una sola vista, sin validación en foto real, sin datos 3D de articulaciones, sin secuencias/temporal, sin gate de calidad CP2 y sin prueba de clic real.

## Resultados

- **Código:** `motor_t3.c` SHA `7f8a0a3b…`, 44.386 bytes; `motor_t3.h` `26fb8755…`, 7.264 bytes; `screens_photo.c` `05541f34…`, 54.801 bytes. `MotorT3Pose` añade `cam_3d`, `cam_right/up/forward`, `cam_scale`, `cam_tx/ty`, `cam_rot` y `pose_rot[10][3]`. `motor_t3_pose_fit_3d` refina la cámara 3D ortográfica (rotación libre, log-escala, tx/ty) y 10 restricciones de hueso (3 ejes cada una) con Levenberg-Marquardt y regularización hacia el ajuste 2D. `motor_t3_pose_project` despacha a 3D cuando `cam_3d=1` y conserva la ruta 2D.
- **Autotest 2D existente:** sin cambios: `MOTOR_T3_POSE_OK rms_px=0.0000 max_px=0.0001 cam_scale=420.000 cam_rot_deg=11.459 cam_err=2.126e-05 arm_angle_deg=20.054`; `MOTOR_T3_POSE_PASS`.
- **Autotest 3D sintético:** pose conocida con rotación de hueso fuera del plano (0,18/0,32/0,12 rad) y cámara girada en tres ejes (0,18/−0,12/0,22 rad): el ajuste 2D queda en `rms2_px=3.0361`; el refinamiento 3D baja a `rms3_px=0.4965`, `cam3d=1`, `max3_px=1.3379`; `MOTOR_T3_POSE3_PASS`. Es el caso sintético validado; no se afirma recuperar la pose 3D única (vista frontal ambigua en profundidad).
- **Foto real 512×768 (`huge titis.jpg`):** 2D RMS 52,846 px; 3D RMS **9,231 px**, cámara 3D `cam_rot=-0.078, 0.000, 0.003`, `cam3d=1`. La retícula con esa pose 3D se construye (`ok=1`, 1.837 vértices, 1.814 triángulos), pero la **cobertura baja de 87,75 % a 83,07 %** respecto a la pose 2D. Es un aviso de calidad: bajar la reproyección de juntas no garantiza mejor silueta; no es una validación de pose 3D real.
- **Selftest final de la app:** `MOTOR_T3_PASS`, `MOTOR_T3_POSE_PASS`, `MOTOR_T3_POSE3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; compilación RC0.
- **App:** instalada `dist/AvatarTrainingSuite.exe` SHA `f40efed2634431d1cfec27f1c2b577e2113ad040842dec52bb1eeab607512234` (anterior `e65a582e…` en `.viejo21-20261230`); no estaba abierta. El binario contiene «Alinear T3 con pose y cámara 3D (C)», «Ocultar T3 alineado 3D (C)» y el aviso de 3D ortográfica. No hice clic real.
- **Anotaciones:** se actualizaron los encabezados de `motor_t3.c/.h` y `screens_photo.c` para no seguir diciendo que la pose es solo 2D; el bloque 3D deja `PENDIENTE`: perspectiva/distorsión, confianza por punto, rechazo por ambigüedad de profundidad, datos 3D de articulaciones, gate CP2 y validación en foto/vídeo real. La ruta 2D sigue siendo el caso base y el ajuste 3D conserva el 2D si no mejora.
- **Límites:** cámara 3D ortográfica, sin perspectiva; 36 parámetros para 30 observaciones en una sola vista y regularización suave: puede sobreajustar articulaciones sin mejorar la silueta; no hay confianza global ni gate CP2 aprobado; no se valida con foto real; la máscara sigue sin GrabCut; T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
