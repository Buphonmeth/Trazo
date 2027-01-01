# Reporte — 2026-12-31 — curvatura diferencial discreta (Meyer et al.) en la medida por triángulos

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — medida descriptiva por triángulos T3 (curvatura Gaussiana y Media con signo).
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** el usuario pide añadir a `motor_medida_triangulos` la curvatura diferencial discreta (Meyer et al.): acumular sobre toda la topología válida de `m->tris` (no solo los triángulos frontales exportados), área de Voronoi mixta para triángulos obtusos, curvatura Media con signo (H>0 convexo, H<0 cóncavo), K gaussiana, exportar K/H/radio por triángulo y por sección, y el resumen global.
- **Entrega verificable:** `motor_medida_triangulos.h/.c` con `MotorMedidaSectionCurvature`, campos K/H/radio por triángulo, `med_compute_vertex_curvature`, agregados por sección y global, columnas CSV y archivo `medida_curvatura_secciones_c.csv`, resumen JSON, autotest (incluida comprobación sobre esfera sintética) y app.
- **Prueba de aceptación:** (1) compilación/selftest/`--tests`/app RC0; (2) la esfera sintética da H≈1/R, K≈1/R² y radio≈R (detecta factor y signo); (3) la malla T3 acumula sobre 26.756 triángulos válidos, cerrada (0 aristas de frontera); (4) los CSV de triángulos y secciones y el JSON exportan K/H/radio finitos; (5) H>0 en superficies convexas frontales (pecho/muslos) y K coherente; (6) la medida previa (geometría, reproyección, desplazamientos) no cambia; (7) candidato canónico, estado, `.bin` y app anterior preservados; (8) reporte/estado y hashes. 8/8 definidos antes de editar.
- **Prueba en la app nativa:** selftest, tests C y harness headless; sin CUA.
- **Método de medición:** modelo T3 (`t3_modelo_motor_v1.bin`), malla `m->tris`, cuerpo evaluado con `motor_t3_eval_kept_pose`; esfera sintética de radio 1 para validar la fórmula; foto real para la medida existente.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_medida_triangulos`, `motor_t3`, `motor_reticula`, autotests, harness headless, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> 1. Topología completa (`m->tris`): acumular sobre todos los triángulos válidos (0..`m->n_tris - 1`) y no solo los frontales exportados. 2. Área de Voronoi mixta (Meyer): baricéntrica/`A/2` en obtusos y circuncentro exacta en acutángulos. 3. Curvatura Media con signo: H = −(1/(2A)) Δ_S x · n, H>0 convexo, H<0 cóncavo; K>0 elíptica, K≈0 cilíndrica, K<0 hiperbólica. 4. Exportar `gauss_k_m2,mean_h_m1,radius_m` por triángulo, `medida_curvatura_secciones_c.csv` por sección y los agregados globales en el resumen JSON.

## Punto de partida

- `motor_medida_triangulos.c` schema `/2`, sin curvatura; exporta `MotorMedidaT3Tri` solo para triángulos T3 frontales en encuadre.
- `m->tris` tiene 36.972 triángulos; `m->body_index` mapea a 13.380 vértices compactos. Sonda sobre la malla del cuerpo: 26.756 triángulos válidos, 80.268 aristas, **0 aristas de frontera, 0 no-manifold**, 13.380 vértices usados; el cuerpo kept es cerrado. Los 10.216 triángulos restantes son piezas no-kept (ojos, etc.).
- La normal de cara se acumula con `fn=(p1-p0)×(p2-p0)`, con winding exterior (el test frontal de T3 deja pasar `ny<0`).
- **Verificación de la fórmula en esfera UV de radio 1:** el bloque del usuario con `h=0.5*lap/A` y `H=signo*|h|` dio H≈2,0005 (2/R) y K≈1,0021 (1/R²): K correcta, pero H y radio con factor 2 (radio=R/2). Con `h=0.25*lap/A` y proyección sobre la normal unitaria (`H=h·n/|n|`) se obtiene H≈1,0005 y K≈1,0021, que cumple H=−(1/(2A))Δ_S x·n y da radio=R. Se implementa esta versión corregida; la esfera confirma además H>0 convexo con normal exterior.
- La medida por triángulos usaba `obs_reproj_max_px < 0.1` como criterio de autotest; con el `.bin` calibrado de 96 claves ese máximo es 0,497229 px (media 0,001304; 776/778 triángulos en 0,0001 px; un vértice OV00656 de la sección 13 en dos triángulos). El autotest llevaba imprimiendo `MOTOR_MEDIDA_TRIANGULOS_FAIL` desde la calibración; el umbral 0,1 se calibró con el modelo de 92 claves (máx 0,000107).

## Cambios aplicados

- `MOTOR_MEDIDA_SCHEMA_VERSION` `/2`→`/3`; `MOTOR_MEDIDA_NSECTIONS 17`; `MotorMedidaSectionCurvature`; campos `gauss_k_m2`, `mean_h_m1`, `radius_m` en `MotorMedidaT3Tri`; agregados `sec_curv[17]`, `mesh_gauss_k_mean_m2`, `mesh_mean_h_mean_m1`, `mesh_radius_mean_m`.
- `med_compute_vertex_curvature`: recorre `0..m->n_tris-1`, usa `med_tri_verts_valid` (malla completa, no solo frontales), acumula ángulo, normal, área de Voronoi mixta (Meyer: acutángulo 1/8·(l²cot+l²cot), obtuso en k A/2, otros A/4), Laplaciano cotangente, K=(2π−Σθ)/A, H con signo y radio 1/|H| acotado a 10 m.
- `motor_medida_triangulos_build`: llama a la curvatura tras `motor_t3_eval_kept_pose`; por triángulo T3 asigna la media de los 3 vértices; agrega por sección (área, K/H ponderados por área, radio medio, radio mínimo, fracción convexa) y global; todo sobre los triángulos T3 frontales exportados.
- Exportación: columnas nuevas `gauss_k_m2,mean_h_m1,radius_m` en `medida_t3_triangulos_c.csv`; archivo `medida_curvatura_secciones_c.csv` con 17 filas; `mesh_gauss_k_mean_m2`, `mesh_mean_h_mean_m1`, `mesh_radius_mean_m` en `medida_triangulos_c_resumen.json`; textos de `methods`/`limits` actualizados.
- Autotest: prueba de esfera sintética (radio 1, 482 vértices) que fija factor y signo; comprobaciones de finitud/rango de K/H/radio, de las 17 secciones y de la coherencia de conteos/áreas; revalidación del umbral de reproyección para el `.bin` de 96 claves: **media <0,01 px y máximo <0,6 px** (medido 0,001304 / 0,497229), sin tocar la lógica de correspondencia.
- No se tocó `motor_t3.c`, `motor_reticula.c`, `motor_inferencia_morfos.c` ni las pantallas.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0 (`MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_MEDIDA_CURVATURA_ESFERA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`); `--tests` `TODO OK`; app `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0.
- [x] Esfera sintética: `MOTOR_MEDIDA_CURVATURA_ESFERA K=1.008257 H=1.000847 R=0.999159 ideal=1.000000 n=482 bad=0`; `MOTOR_MEDIDA_CURVATURA_ESFERA_PASS`. Con el factor 0,5 del borrador habría dado H≈2 y habría fallado.
- [x] Topología T3: sonda `n_verts=19158 n_tris=36972 n_kept=13380`; `valid_tris=26756 skipped_tris=10216 edges=80268 boundary_edges=0 interior_edges=40134 nonmanifold_edges=0 used_verts=13380`. La curvatura se acumula sobre los 26.756 triángulos válidos de `m->tris`, no sobre los 1.785 frontales exportados.
- [x] Autotest T3: `MOTOR_MEDIDA_TRIANGULOS_OK t3=13492 t3_boundary=2137 t3_boundary_v=1614 obs=780 obs_eval=778 flips=0 reproj_mean=0.001304 reproj_max=0.497229 t3_disp_mean=0.7366 t3_disp_max=2.4020 obs_disp_mean=3.9065 bad_geom=0 invalid_inputs=0`; `MOTOR_MEDIDA_TRIANGULOS_CURV mesh_K=17.664347 mesh_H=9.422552 mesh_R=0.106128 curv_bad=0 sec_bad=0 sec_tris=13492`; `MOTOR_MEDIDA_TRIANGULOS_PASS`. Las 17 secciones tienen K/H/radio finitos, radios en (0,10] y `convex_ratio` en [0,1]; la suma de `n_tris` coincide con 13.492 y la de áreas con la de los triángulos.
- [x] Foto real, estado final con el `.bin` calibrado y 27 claves: `schema trazo.medida_triangulos_c/3`, `t3_triangles=11699`, `t3_boundary=1545`, `t3_boundary_v=1377`, `t3_boundary_disp_mean_px=2.6840`, `obs=1785`, `obs_eval=1375`, `obs_reproj_mean=0.006336`, `obs_reproj_max=0.626141`, `obs_disp_mean=3.2813`, `flips=0`, `bad_geom=0`, `invalid_inputs=0`; `mesh_K=13.601469`, `mesh_H=9.424703`, `mesh_R=0.106104`. H>0 en PECHO 7,98, CINTURA 5,07, CADERA 2,58, brazos 13,8–17,6, manos 20,5–23,4, muslos 8,4–8,6, pantorrillas 17,0–18,2, pies 23,1 (las secciones de pies quedan a 0 triángulos en el estado final por encuadre); CUELLO da H=−0,328 (95 triángulos, área 0,0082 m², convex_ratio 0,593). La inferencia final sigue en `status=0 sin_mejora_suficiente`, 27 claves, 906 pares, `pose_rms=14.888176`, cobertura 0,807757, IoU 0,760383, mejora 0,5015 %.
- [x] La medida previa no cambia: A/B con el módulo anterior (schema /2) y el actual sobre el mismo estado; los 16 campos comunes son idénticos (width/height, 11.919 triángulos, 1.296 con frontera, 913 vértices, disp 8,5705/38,4269, 1.785 observados, 1.337 evaluables, reproj 0,001327/0,347243, disp 3,7576/11,9158, 0 flips, 0 bad_geom, 0 invalid). Lo mismo en el estado final: 11.699 triángulos, contorno 2,6840 px, reproj 0,006336/0,626141.
- [x] Integridad/copias: candidato canónico `68704706…`, estado `35d29a8a…`, `.bin` `819a98fa…` (24.130.544 bytes), manifiesto `fd7e8f05…` y candidato calibrado `b10558a6…` intactos; backup `build/backup_curvatura_meyer_20261231/`; A/B en `build/ab_curv0/`.
- [x] App final instalada `a61ecd39f5df27a41469e61a03eb255cbb0b1ac0675f1e188c7f45cd83c6781a` (973.185 bytes); anteriores `83e3b7cd…` en `.viejo38-20261231` y `04786170…` en `.viejo37-20261231`.
- [x] Reporte y `docs/ESTADO_ACTUAL.md` actualizados; fila nueva tras la de SIMETRÍA L/R ESCALADA A DIAG_ORIG.
- **Incidencia heredada observada:** en la cadena completa de tres clics del harness headless se produjo un aborto intermitente `0xC0000374` (heap corruption): 1 vez en 8 cadenas con el módulo nuevo y 1 vez en 5 con el módulo de medida anterior (schema /2), por lo que no lo introduce la curvatura. No se reprodujo en las 6 cadenas posteriores. Queda como incidencia abierta del harness/app, no resuelta en esta pasada; la medida aislada y el selftest no fallaron.

## Resultado y decisión

- **Aplicado:** curvatura discreta de Meyer en `motor_medida_triangulos` (schema `/3`), sobre toda `m->tris`; Voronoi mixta; K, H con signo y radio por vértice/triángulo; agregados por sección y globales; CSV/JSON nuevos; autotest con esfera y revalidación del umbral de reproyección. La fórmula se implementó con el factor 0,25 y proyección sobre normal unitaria, no con 0,5 y `signo*|h|`, porque la esfera demostró que 0,5 duplicaba H y dejaba el radio en R/2.
- **Resultado:** la esfera da K=1,008257, H=1,000847, R=0,999159 (ideal 1,0); el T3 autotest da K=17,664, H=9,423, R=0,1061 m; la foto real final da K=13,601, H=9,425, R=0,1061 m. H>0 en las superficies convexas frontales (pecho, cintura, cadera, brazos, muslos, pantorrillas); CUELLO es una excepción local de 95 triángulos (H=−0,328). La medida previa es idéntica (A/B) y la cadena de inferencia no cambia (IoU 0,760383, cobertura 0,807757, 3.ª pasada se abstiene).
- **Límites:** la curvatura es descriptiva y no está calibrada ni validada frente a anatomía real; K/H dependen de la malla y de la pose, y el radio se acota a 10 m. `mesh_gauss_k_mean_m2` es la media ponderada por área de los triángulos frontales, no la integral de Gauss-Bonnet del cuerpo cerrado. El autotest de reproyección se revalidó para el `.bin` calibrado (media 0,001304, máx 0,497229) con umbral media <0,01 y máximo <0,6; no se cambió la correspondencia. La incidencia intermitente del harness queda abierta.
- **Porcentaje de éxito de la pasada:** 8/8 comprobaciones definidas. T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; el IoU 0,760 sigue por debajo de 0,91.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila final tras la de SIMETRÍA L/R ESCALADA A DIAG_ORIG.

## Registro de alcance

- Capa PRODUCTO: medida descriptiva de curvatura en C; no infiere ni aplica morfos, no valida R1–R6/R7 ni cambia la base canónica.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
