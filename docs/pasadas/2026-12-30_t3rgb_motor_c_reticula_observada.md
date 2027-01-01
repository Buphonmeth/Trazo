# Reporte — 2026-12-30 — T3-RGB: retícula 2D observada y correspondencias homólogas en C

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; tercera pieza: retícula observada y correspondencias.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «continua con la siguiente pieza en C, no la dejes a la mitad como lo que hacias con python y muestrame el codigo».
- **Entrega verificable:** `app/src/main/c/motor_reticula.c/.h`: máscara de la foto en C (alfa real o fondo por filas + componente con más articulaciones, sin IA), retícula triangular observada (contorno + rejilla 28 px + articulaciones, Delaunay propia Bowyer-Watson, filtrada por máscara), correspondencias (15 articulaciones; contorno T3↔observado en ambos sentidos; superficie T3 visible por triángulo con bariesféricas), error por pareja y por secciones geométricas (17); CSV de vértices, triángulos, correspondencias y resumen JSON; botón y dibujo en la pantalla de foto; autotest sintético con verdad conocida.
- **Prueba de aceptación:** caso sintético: imagen RGBA generada desde el propio T3 (fondo uniforme), articulaciones observadas = articulaciones T3 proyectadas; la retícula observada debe reconstruirse, las articulaciones dar error ~0, los contornos ~1 px y la superficie T3 cubrir los vértices observados; compilación y selftest de la app; CSV escritos.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** botón «Retícula observada + correspondencias (C)» en el panel manual; selftest de la app con `MOTOR_RETICULA_PASS`. Sin clic real.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato `68704706…` y estado `35d29a8a…` intactos.

## Método (todo en C, sin Python ni IA)

- **Máscara observada:** si hay alfa real se usa; si no, color del borde izquierdo/derecho de cada fila, umbral de distancia 30, ROI alrededor de las articulaciones (margen 35 % del lado mayor) y se conserva el componente conectado con más articulaciones (o el mayor).
- **Retícula observada:** píxeles de frontera (uno por celda de 10 px), rejilla interior cada 28 px y las 15 articulaciones; deduplicado a 2 px; Delaunay Bowyer-Watson con supertriángulo; se filtran triángulos con área <20 px² o cuyo centroide/ puntos medios de aristas caen fuera de la máscara.
- **T3:** evaluación del cuerpo con la pose/cámara en C (13.380 vértices), proyección, mapa por píxel del triángulo frontal visible (mínima profundidad Y), máscara de unión y borde exterior.
- **Correspondencias:** (0) 15 articulaciones observadas ↔ T3 proyectadas; (1) cada vértice del contorno exterior T3 ↔ píxel más cercano del contorno observado; (2) cada vértice observado de borde exterior ↔ píxel más cercano del contorno T3; (3) cada vértice observado que cae sobre superficie T3 visible ↔ triángulo T3 visible y vértice T3 más cercano (el error es distancia al vértice, de resolución, no forma); (4) vértices observados sin superficie T3. Secciones por el criterio geométrico de 17 secciones (torso por casco convexo/bandas, extremidades por segmento con radio).
- **Salida:** `reticula_observada_c_vertices.csv`, `reticula_observada_c_triangulos.csv`, `correspondencias_c.csv`, `correspondencias_c_resumen.json` en `docs/references/motor_proporciones/t3_rgb_v2/reticula_c_R1/` al usarse desde la app; el autotest escribe en `reticula_c_selftest/`.

## Resultados

- **Código:** `motor_reticula.c` SHA `dda6e42f…` (43.529 bytes), `motor_reticula.h` `85cbccbe…`; `screens_photo.c` `990dbd72…`; `main_win32.c` `dafef112…`; `build_win.py` `4c8a6fa8…`.
- **Autotest sintético (900×1200):** `MOTOR_RETICULA_OK obs_v=764 obs_t=866 joint_pairs=15 joint_rms=0.0000 joint_max=0.0000 contour_t3=1728 contour_rms=0.9108 contour_max=2.5084 contour_obs=396 contour_obs_rms=0.7177 contour_obs_max=2.1213 surface=764 outside=0 t3_outer_v=1728`; `MOTOR_RETICULA_WRITE_OK`; `MOTOR_RETICULA_PASS`; `selftest OK: 54 fotogramas`. Máscara 187.921 px. Todos los vértices observados (764) cayeron sobre superficie T3 visible; 15 articulaciones con error 0; contorno T3→observado 1728 pares con RMS 0,911 px (máx 2,508); contorno observado→T3 396 pares con RMS 0,718 px (máx 2,121).
- **CSV escritos (autotest):** `correspondencias_c.csv` 268.025 bytes, `reticula_observada_c_triangulos.csv` 42.488, `reticula_observada_c_vertices.csv` 47.211, `reticula_observada_c_resumen.json` 852. Ejemplo: `OT00001` = OV00210/OV00205/OV00211 en ANTEBRAZO_R; `articulacion,J00,...joint 0, error 0.0000, CABEZA↔CABEZA`.
- **Integración app:** `motor_reticula_app` toma la foto cargada y los 15 puntos, reutiliza la pose/cámara C (si falta la ajusta), trabaja a lado mayor máximo 900, construye la retícula y las correspondencias, escribe los CSV en `reticula_c_R1/` y dibuja la retícula observada en cian y los vectores de contorno observado→T3 en amarillo; etiqueta conteos y RMS. Botón «Retícula observada + correspondencias (C)» / «Ocultar retícula observada C». Sin Python.
- **App:** compilada RC0; instalada `dist/AvatarTrainingSuite.exe` SHA `a6dd04f3ba5747c29769a20f955390c56e35a6e630903ce6c49d3fa5c861d119` (anterior `3d1b10aa…` en `.viejo13-20261230`); no estaba abierta al instalar. No hice clic ni captura de la app nueva.
- **Límites:** la máscara C es alfa o fondo por filas + componente (no GrabCut); fondos complejos o ropa del mismo color que el fondo pueden fallar. La pose/cámara sigue siendo frontal, ortográfica y con giros en el plano. El error de superficie es resolución (vértice T3 más cercano), no error de forma. Solo está validado el caso sintético; en foto real el botón está compilado pero no probado con clic. El cotejador Python antiguo sigue existiendo para el overlay «Ver retícula 2D y medida» del trabajador; esta pieza sustituye la retícula observada/correspondencias en la ruta C, no la medición por triángulo ni la dosis. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
