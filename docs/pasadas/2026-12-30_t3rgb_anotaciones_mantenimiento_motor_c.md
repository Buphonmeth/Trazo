# Reporte — 2026-12-30 — anotaciones de mantenimiento en el motor C

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; anotaciones de mantenimiento y pendientes.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «indenta anotaciones en el codigo para poderle dar mantenimiento y saber que le falta».
- **Entrega verificable:** anotaciones en los fuentes C del motor (`motor_t3.c/.h`, `motor_reticula.c/.h`, `motor_medida_triangulos.c/.h` y `screens_photo.c`) con: propósito de cada módulo, mapa de funciones, unidades y espacios de coordenadas, invariantes, límites actuales y marcas `PENDIENTE` en los puntos exactos de trabajo futuro (inferencia de desplazamientos 3D, regularización sobre shape keys, dosis, rerender, validación y rollback; máscara sin GrabCut; pose solo frontal ortográfica; trabajador Python pendiente de sustituir). Sin cambio de comportamiento.
- **Prueba de aceptación:** el código compila RC0; el selftest de la app conserva exactamente los resultados anteriores (`MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, 54 fotogramas); búsqueda de las marcas `PENDIENTE` en los fuentes; sin cambios en candidato, estado canónico ni modelo.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** compilación y selftest de la app; no hago clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…` intactos.

## Método

Solo comentarios y formato. Se añaden bloques de encabezado con estado y pendientes, comentarios de sección y marcas `PENDIENTE` dentro de las funciones donde falta trabajo. No se renombran APIs, no se cambian fórmulas, estructuras, CSV ni binarios del modelo. Se revisa la indentación de los bloques nuevos para dejar el código legible.

## Resultados

- **Anotaciones:** 24 marcas `PENDIENTE` en 8 fuentes (motor_t3.c 3, motor_t3.h 2, motor_reticula.c 4, motor_reticula.h 2, motor_medida_triangulos.c 8, motor_medida_triangulos.h 1, screens_photo.c 3, main_win32.c 1), más un comentario de mantenimiento en `tools/build_win.py`. Cada módulo lleva encabezado con estado, mapa de funciones, unidades/espacios y lo que falta; las marcas señalan los puntos exactos: pose 3D/confianza, máscara sin GrabCut, baricéntricas recalculadas, EDT adaptativo, inferencia 3D, dosis, rerender, validación y rollback, oclusión, trabajo Python pendiente y falta de clic real.
- **Solo comentarios:** no se cambió lógica, estructuras, CSV ni binario del modelo. Compilación RC0 y selftest con las mismas cifras que la pasada anterior: `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380`, `MOTOR_T3_VERIFY actual_m=3.576e-07 dose_m=3.576e-07 proj_px=0.000183 proj_py=0.000748`, `MOTOR_T3_POSE_OK rms_px=0.0000 max_px=0.0001 cam_scale=420.000 cam_rot_deg=11.459`, `MOTOR_RETICULA_OK obs_v=764 obs_t=866 joint_pairs=15 contour_t3=1728 contour_rms=0.9108 contour_obs=396 contour_obs_rms=0.7177 surface=764 outside=0`, `MOTOR_RETICULA_EDT_PASS bad=0`, `MOTOR_MEDIDA_TRIANGULOS_OK t3=14020 t3_boundary=2229 t3_boundary_v=1728 obs=866 obs_eval=866 flips=0 reproj_max=0.000122 t3_disp_mean=0.7956 t3_disp_max=2.5084 obs_disp_mean=4.0670 bad_geom=0`, `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`.
- **Hashes tras anotar:** `motor_t3.c` `435cdfba…`, `motor_t3.h` `f92a4492…`, `motor_reticula.c` `5031acc6…`, `motor_reticula.h` `92847e10…`, `motor_medida_triangulos.c` `b21162ce…`, `motor_medida_triangulos.h` `870ff68e…`, `screens_photo.c` `2bb337f8…`, `main_win32.c` `4109def9…`, `tools/build_win.py` `bca41cb1…`.
- **App:** compilada e instalada `dist/AvatarTrainingSuite.exe` SHA `a00d19c3fbdc82fd81052f9da7abc252fd891c271b5d798452f8e1bca436171f` (anterior `d040af81…` en `.viejo16-20261230`); no estaba abierta al instalar. Sin clic real.
- **Límites:** las anotaciones describen el estado real; no convierten en implementado nada pendiente. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
