# Reporte — 2026-12-30 — restauración de la máscara observada al caso base

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; revisión e integración de la máscara C de la retícula.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «revisa esta modificacion a los archivos que te di», con el bloque `build_mask` de máscara observada sin IA (fondo por filas, umbral 30, componente con más articulaciones; caso base validado en foto real de 84.841 px).
- **Entrega verificable:** sustituir `build_mask` de `app/src/main/c/motor_reticula.c` por el bloque entregado: alfa real o media de los dos píxeles laterales por fila, umbral fijo 30, sin rechazo de sombras por cromaticidad, componente conectado con más articulaciones manuales o el mayor; conservando el resto de la retícula nueva (muestreo denso, Delaunay, correspondencias, baricéntricas, rasterizado frontal corregido y EDT).
- **Prueba de aceptación:** compilación RC0; selftest con `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS` y 54 fotogramas; máscara en la foto real de 512×768 con ~84.841 px y bbox ~50,6–363,767; comparación visual con la máscara anterior y sin pérdida de sombra del cuerpo; métricas sintéticas y de medida coherentes.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** compilación y selftest; no hago clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…` intactos.

## Método

Se revisa el bloque entregado contra la máscara actual (bandas laterales de 8 px, umbral fijo 30 y rechazo de sombras por cromaticidad). El bloque restaura la media de los dos píxeles laterales y elimina el rechazo de sombras; es el caso base que conservaba 84.841 px en la foto real. Se sustituye solo `build_mask`, sin tocar el resto del módulo, y se repiten autotest sintético, medición por triángulo y prueba real.

## Resultados

- **Revisión del bloque entregado:** restaura la máscara anterior (media de los dos píxeles laterales por fila, umbral fijo 30, sin rechazo de sombras por cromaticidad, componente conectado con más articulaciones manuales o el mayor). Es el caso base validado en la foto real. Elimina la media de bandas de 8 px y el rechazo de sombras que se habían dejado en la pasada anterior; con ello se conserva la silueta y no se pierde sombra del cuerpo.
- **Integración:** solo se sustituyó `build_mask` en `motor_reticula.c` (`02f87f91…`, 60.319 bytes). El resto del módulo (retícula densa, Delaunay, correspondencias con baricéntricas, rasterizado frontal corregido, EDT, CSV y autotest) no cambia. `motor_reticula.h` sigue `a8f25b16…`; `motor_medida_triangulos.c` `d979052d…`; `screens_photo.c` `17f5afb9…`.
- **Máscara en foto real (512×768):** **85.041 px**, bbox 50,6–363,767, centroide 242,1/397,5. Coincide con el caso base esperado (~84.841 px, pequeñas diferencias de ROI/implementación) y no pierde brazo/pierna en sombra.
- **Autotest sintético (900×1200):** sin cambios respecto a la integración anterior: `MOTOR_RETICULA_OK obs_v=824 obs_t=938 joint_rms=0.0000 contour_rms=0.8539 contour_obs_rms=0.1195 surface=819 outside=5 covered_ratio=0.9939`; `MOTOR_RETICULA_EDT_PASS bad=0`; `MOTOR_RETICULA_PASS`. Medida: `MOTOR_MEDIDA_TRIANGULOS_OK t3=14020 t3_boundary=2235 t3_boundary_v=1730 obs=938 obs_eval=929 flips=0 reproj_max=0.000107 t3_disp_mean=0.7500 t3_disp_max=2.1394 obs_disp_mean=3.9489 bad_geom=0`; `MOTOR_MEDIDA_TRIANGULOS_PASS`; `MOTOR_T3_PASS`; `MOTOR_T3_POSE_PASS`; `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; compilación RC0.
- **Foto real con la medida nueva:** 1.837 vértices, 1.814 triángulos observados, 1.515/1.814 evaluables, cobertura 87,75 %, 0 flips, 0 geometrías malas, reproyección máxima 0,0001 px. `t3_disp_mean=16,7832` (con la máscara anterior 16,8259), `t3_disp_max=50,7388`, `obs_disp_mean=4,0371` (antes 4,1125), `contour_obs_rms=48,9109` (antes 50,8333). La pose sigue con RMS 52,846 px; esos errores de contorno siguen dominados por la mala pose.
- **Tiempo (foto 512×768, tres corridas):** retícula **92,4–94,8 ms**; medida **8,7–9,2 ms**. La retícula es más densa que la versión anterior (1.837 frente a 682 vértices) y por eso cuesta más; no es una ganancia de tiempo.
- **App:** instalada `dist/AvatarTrainingSuite.exe` SHA `31a51cdb6d75e56987146039b95f3f6a7c69ac3eb57356ba46b708dd9cacc893` (anterior `42e2f84a…` en `.viejo18-20261230`); no estaba abierta al instalar. Sin clic real.
- **Límites:** la máscara sigue siendo el caso base (no GrabCut; fondos o ropa complejos pueden fallar) y se rechazó de forma documentada el umbral adaptativo y el rechazo de sombras que perdían cuerpo. La pose/cámara es frontal ortográfica con giros en el plano; los triángulos T3 son frontales en encuadre, no solo visibles tras oclusión; el error de superficie es de resolución al vértice T3; faltan inferencia de desplazamientos 3D, dosis, rerender, validación y rollback; el botón principal sigue usando Python. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
