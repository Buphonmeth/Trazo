# Reporte — 2026-12-30 — T3-RGB: nodos de intersección de la retícula y su ubicación espacial en el registro

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — nodos (intersecciones de triángulos) de la retícula con incidencia, vecinos, sección y ubicación; enlazados a la medida por vértice. Sin IA.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «tambien te dije que en ese registro pusieras los puntos donde los triangulos hacen interseccion para que los pudieras conectar a las medidas y su ubicacion espacial pero piensas que me vas a corregir usando una IA que no sirvio para nada». El registro anterior etiquetaba secciones y triángulos, pero no incluía los nodos de intersección con ubicación espacial ni la medida por vértice.
- **Entrega verificable:** `tools/trazo_secciones_reticula.py` escribe en el registro los nodos de la retícula T3 (13.380) y de las retículas observadas: `node_id`, sección, secciones incidentes, valencia, triángulos incidentes, vecinos, px, profundidad y `world_xyz` en T3; y aristas con sus dos nodos y triángulos incidentes. `tools/trazo_cotejo_reticula.py` escribe `cotejo_vertices_t3.csv` con `node_id`, sección, px, xyz, borde, evaluable y desplazamiento `dx,dy` + objetivo, y añade los node_id a las filas por triángulo.
- **Prueba de aceptación:** (1) nodos T3 = 13.380, todos con valencia >0 e incidencia no vacía; suma de vecinos = 2×aristas; (2) cada nodo tiene sección, px y xyz; (3) el CSV de medida por vértice enlaza desplazamiento con world_xyz y la sección; (4) caso brazos +8 %: nodos con desplazamiento >5 px solo en secciones de brazo; (5) sin IA y sin tocar estado/blend.
- **Herramientas que reutiliza:** anotaciones `actual_candidate/angle_000` (vertex_ids, triangle_ids, vertices_world_xyz, vertex_depth_camera), registro de secciones, retícula observada y esqueleto manual.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** el trabajador manual ejecuta el cotejo actualizado y genera la medida por vértice con node_id/xyz en la misma carpeta del cotejo. Sin cambios de binario.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca estado ni blend.

## Método

- Nodo = vértice compartido por los triángulos de la retícula, con ID estable de la anotación (`TV…` en T3, `V…` en la observada).
- Incidencia y vecinos se calculan de la lista de triángulos; aristas = pares de nodos de cada triángulo.
- Ubicación espacial T3: `world_xyz` en metros del espacio de la malla evaluada (no de la imagen), más `x_px`, `y_px` y profundidad de cámara. La observada solo tiene px (2D); se declara.
- Medida: desplazamiento de cada nodo de borde al contorno observado, con su sección, `dx`, `dy`, punto objetivo y `world_xyz`, en la misma fila.

## Resultados

- **Registro actualizado:** `REGISTRO_SECCIONES_RETICULA.json` SHA `f7e3b8b09171…` (12,7 MB). Contiene `t3.nodes.data` con **13.380 nodos** (`TV…`), cada uno con sección, secciones incidentes, valencia, triángulos incidentes, vecinos, `px`, `depth_camera` y `world_xyz_m`; `t3.nodes.edges` = **40.134 aristas**. Suma de valencias 80.268 = 2×40.134; todos los nodos tienen triángulos, sección, px y xyz. CSV `nodos_t3.csv` (5e4652cb87c8…) y `aristas_t3.csv` (37f8acd6de85…) con `node_a`, `node_b`, triángulos incidentes y sección. Para cada retícula observada (identidad 816, muslos 822, brazos 837, última foto 491 triángulos) hay `nodos_observada_*.csv` y `aristas_observada_*.csv`; su ubicación es px 2D y se declara `has_world_xyz=false`.
- **Nodos de ejemplo (T3):** `TV01729` sección BRAZO_SUP_L, px (304,313; 325,788), `world_xyz` (-0,238019; 0,001496; 1,226998) m, profundidad 4,093xxx; `TV04263` MUSLO_L, px (399,897; 607,663), `world_xyz` (-0,081857; 0,087262; 0,766482) m. Son puntos de la malla evaluada del candidato (espacio del modelo), no de la imagen.
- **Enlace con la medida:** `tools/trazo_cotejo_reticula.py` SHA `ab2b5e3730c8…` escribe `cotejo_vertices_t3.csv` (f8923318a069…): **13.380 nodos**, 807 evaluables; columnas `node_id`, `section`, `x_px`, `y_px`, `world_x_m/y/z`, `depth_camera`, `boundary`, `evaluable`, `displacement_px`, `dx_px`, `dy_px`, `target_x_px`, `target_y_px`. Las filas por triángulo llevan `node_ids` (p. ej. `TT00001` → `TV04849;TV00001;TV00002`). Comprobado: los node_id de 2.000 triángulos y de todos los nodos medidos existen en el registro.
- **Caso brazos +8 % (nodos):** TV01729 BRAZO_SUP_L, 13,01 px, dx -12,31, world (-0,238; 0,0015; 1,227) m; TV08401 BRAZO_SUP_R, 12,72 px, dx +12,31, world (0,238; 0,0015; 1,227) m; TV01718 12,69 px. Nodos de muslo a 0,401 m de altura: máximo 2,14 px. El desplazamiento es 2D (px en la imagen) y queda enlazado al nodo y a su posición 3D del modelo; no es todavía un desplazamiento 3D inferido ni una dosis.
- **Sin IA:** todo sale de los IDs, coordenadas px, xyz y profundidad que ya estaban en la anotación del T3 y de la retícula observada. No se tocó el estado `b912c57a…` ni el candidato `671c1615…`; no se recompiló la app (el trabajador ejecuta el cotejo actualizado).

## Límites

El nodo es un vértice de la retícula (intersección de triángulos), no un cruce de aristas en el sentido de un corte. La retícula observada no tiene 3D (solo px). El cotejo mide el contorno exterior; la relación con medidas interiores y la dosis de morphs sigue pendiente. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
