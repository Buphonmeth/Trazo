# Reporte — 2026-12-30 — T3-RGB: mapas EDT en las correspondencias (optimizacion3)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; optimización del módulo de retícula y correspondencias.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «@C:\Users\Jesus\Desktop\optimizacion3.txt revisa esa optimizacion e integrala al motor».
- **Entrega verificable:** `app/src/main/c/motor_reticula.c/.h`: función C propia de transformada de distancia euclídea exacta (EDT, Felzenszwalb–Huttenlocher) sobre semillas en píxeles; uso del mapa de contorno T3 para las correspondencias contorno observado→T3; mapa de los vértices T3 proyectados para los vértices observados fuera de la máscara T3 visible (distancia al vértice T3 más cercano); campo/columna `t3_gap_px` (0 si hay superficie visible, distancia al vértice T3 más cercano si no); conservación de los campos y CSV existentes; autotest sintético y medida A/B del tiempo de construcción.
- **Prueba de aceptación:** compilación RC0; selftest de la app con `MOTOR_RETICULA_PASS` y `MOTOR_T3_PASS`; el autotest sintético debe conservar conteos y errores de contorno dentro de tolerancia y dar `t3_gap_px=0` para los vértices cubiertos; prueba con vértice fuera de máscara que el mapa devuelve la distancia correcta; benchmark A/B de `motor_reticula_build` antes/después; instalación del binario.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** botón «Retícula observada + correspondencias (C)» ya integrado en la pantalla de foto; esta pasada comprueba compilación y selftest de la app. No hago clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…` intactos.

## Método

- **EDT exacta:** pase horizontal por filas (semilla más cercana a izquierda y derecha) y pase vertical con envolvente de parábolas; devuelve distancia al cuadrado y el píxel semilla más cercano. Sin aproximaciones de chamfer y sin bibliotecas externas.
- **Contorno observado→T3:** el mapa se construye una vez desde `t3_outer` y cada vértice observado de borde exterior consulta su píxel; el error se calcula desde la coordenada real del vértice al píxel semilla. El contorno T3→observado se conserva como estaba en esta pasada.
- **Vértices observados sin superficie T3:** mapa construido una vez desde los 13.380 vértices T3 proyectados (un píxel semilla por vértice, con el índice de vértice asociado); si el vértice observado cae en `t3mask` la cobertura es 1 y `t3_gap_px=0`; si no, cobertura 0 y `t3_gap_px` es la distancia al vértice T3 proyectado más cercano. El par «sin_superficie» conserva `evaluable=0`, pero recibe el vértice T3 más cercano, su punto proyectado, el error y la sección T3.
- **Semántica conservada:** `surface_err_px` sigue siendo, para vértices cubiertos, la distancia al vértice del triángulo T3 asignado (error de resolución); no se cambia a 0. El nuevo `t3_gap_px` recoge la distancia a la superficie visible T3 (0 dentro, distancia al vértice T3 más cercano fuera).
- **No se toca:** `motor_t3.c/.h`, el modelo, la pose, el candidato ni el estado.

## Resultados

- **Código:** `app/src/main/c/motor_reticula.c` SHA `6aa9f8289d278d72bd1c8af04cbf04239d43a61494515ea8c380b48f85901383`, 53.891 bytes; `motor_reticula.h` SHA `55b51347df68134d40982c42b8f3fdc9094b0b71a7817aad44e2eda0da3554f2`, 3.043 bytes. `screens_photo.c` sigue `990dbd72…` (sin cambios: el botón ya existía). Se quitaron los warnings de `motor_reticula.c` (`e1y/e2y` sin uso y `if` en una línea). Compilación RC0.
- **Revisión del archivo entregado:** `optimizacion3.txt` es un ejemplo de uso, no una optimización completa: no define `build_edt_map` y usa nombres que no existen en el motor (`pair.kind`, `MRET_PAIR_CONTOUR_OBS_TO_T3`, `obs_outer->v[i].x` como float, `list_add`/`add_pair` con otra firma). Se implementó `build_edt_map` propia: transformada de distancia euclídea exacta (Felzenszwalb–Huttenlocher) que devuelve distancia al cuadrado y píxel semilla más cercano; se adaptaron los pares al `MotorPair` real.
- **Qué quedó integrado:** (1) `obs_v_t3_gap` y columna `t3_gap_px`: 0 si el vértice observado cae sobre T3 visible; si no, distancia al vértice T3 proyectado más cercano; (2) los pares `sin_superficie` reciben ahora error, vértice T3 más cercano (`t3_v`), punto proyectado y sección T3, manteniendo `evaluable=0`; (3) mapa EDT para contorno observado→T3 y para vértices sin superficie, con activación adaptativa.
- **Hallazgo de rendimiento (no oculto):** con el EDT activo en toda la pasada, `motor_reticula_build` pasa de 42,8–45,1 ms a 68,8–76,6 ms (foto `huge titis.jpg`, 512×768). Microbanco: cada mapa EDT ~13 ms (33 ns/píxel) frente a la búsqueda directa ~1,2–1,7 ms (≈1,7 ns/pareja) para 396 y 76 consultas. El EDT no compensa con estos tamaños. Se dejó con umbral `Q*S > 24*(W*H)`; con la foto y el autotest actuales no se activa y la ruta directa da 43,0–44,8 ms (antes 40,7–42,6 ms intercalado: los ~2 ms de más son la distancia nueva de los 76 vértices sin superficie, no el EDT).
- **Prueba del camino EDT forzado:** compilado con `-DMRET_EDT_WORK_FACTOR=0`: 69,15 ms; 76 pares sin superficie con `badgap=0`, `badidx=0`; media de distancia 25,21 px frente a 25,15 px de la ruta directa (diferencia de 0,06 px por resolver el vecino en rejilla); ejemplo `OV00039 gap=2,75 px`. La función EDT se verifica en el autotest contra fuerza bruta: `MOTOR_RETICULA_EDT_PASS bad=0` (128×64 celdas de prueba).
- **Autotest final de la app:** `MOTOR_RETICULA_WRITE_OK`; `MOTOR_RETICULA_EDT_PASS bad=0`; `MOTOR_RETICULA_OK obs_v=764 obs_t=866 joint_pairs=15 joint_rms=0.0000 joint_max=0.0000 contour_t3=1728 contour_rms=0.9108 contour_max=2.5084 contour_obs=396 contour_obs_rms=0.7177 surface=764 outside=0 t3_outer_v=1728`; `MOTOR_RETICULA_PASS`; `MOTOR_T3_POSE_PASS`; `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`.
- **CSV:** `reticula_observada_c_vertices.csv` añade la columna `t3_gap_px` (ejemplo `OV00001 ... 0,487,0,000`); el resumen JSON actualiza métodos y límites. Los campos y columnas anteriores se conservan.
- **App:** compilada e instalada `dist/AvatarTrainingSuite.exe` SHA `293efb9896c5ead071ddd9febeb07dc3ca1ee25a33e21588211a522af1aab2db` (anterior `a6dd04f3…` en `.viejo14-20261230`); no estaba abierta al instalar. No hice clic ni captura.
- **Límites:** el umbral adaptativo se calibró en esta máquina; el EDT solo se usará con cargas mucho mayores. En la app actual (lado máximo 900, 13.380 vértices T3, menos de 800 vértices observados) corre la ruta directa, más rápida. La distancia de un vértice sin superficie es al vértice T3 proyectado más cercano, no a la superficie ni al triángulo, y no convierte el par en evaluable. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…` intactos; no se tocaron `motor_t3` ni el modelo.


---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
