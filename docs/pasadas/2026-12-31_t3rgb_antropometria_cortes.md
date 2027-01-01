# Reporte — 2026-12-31 — cortes transversales y antropometría 3D en la medida T3

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — medida descriptiva T3 (cortes transversales reales y circunferencias antropométricas).
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** el usuario pide calcular perímetro/área transversal reales por intersección de plano con toda la malla `m->tris` (no solo frontales), con filtro `max_radius_m` para aislar la extremidad; exportar pecho, cintura (mínimo de 5 cortes), cadera (máximo de 5), muslos, pantorrillas, brazos y antebrazos en `medida_antropometria_c.csv`, usando `pose->joints` como referencias.
- **Entrega verificable:** `MotorMedidaCorte`, `med_compute_plane_slice`, `MotorMedidaAntropometria` en `MotorMedidaTriangulos`, cálculo en `motor_medida_triangulos_build`, CSV `medida_antropometria_c.csv`, campos en el resumen JSON, autotest con cilindro sintético y autotest T3.
- **Prueba de aceptación:** (1) compilación/selftest/`--tests`/app RC0; (2) cilindro sintético de radio 0,10 m: perímetro≈0,6283 m, área≈0,03142 m², ancho/profundidad≈0,20 m; (3) T3: cortes válidos y valores antropométricos plausibles; (4) pecho 35 %, cintura mínimo de 5 (55–75 %), cadera máximo de 5 (±4 cm alrededor de la cadera), extremidades en los porcentajes pedidos; (5) la medida previa y la inferencia no cambian; (6) candidato canónico, estado, `.bin` y app anterior preservados; (7) reporte/estado y hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest, tests C y harness headless; sin CUA.
- **Método de medición:** malla `m->tris` evaluada con `motor_t3_eval_kept_pose`, `pose->joints` en metros, cortes por plano y `max_radius_m`; foto real 507×760.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_medida_triangulos`, `motor_t3`, `motor_reticula`, autotests, harness headless, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Cortes transversales reales por intersección de plano con toda `m->tris`: segmentos 3D, perímetro, área, ancho, profundidad; filtro `max_radius_m`; exportar pecho, cintura (mín. de 5), cadera (máx. de 5), muslo L/R, pantorrilla L/R, brazo y antebrazo L/R en `medida_antropometria_c.csv`, usando `pose->joints`.

## Punto de partida

- `motor_medida_triangulos.c` ya tiene curvatura Meyer (schema `/3`) y exporta CSV T3, observado, secciones de curvatura y resumen JSON. La malla del cuerpo kept es cerrada: 26.756 triángulos válidos, 0 aristas de frontera.
- Articulaciones: 0 cabeza, 1 barbilla, 2 cuello, 3/4 hombros L/R, 5/6 codos, 7/8 muñecas, 9/10 caderas, 11/12 rodillas, 13/14 tobillos.
- El nuevo corte debe usar toda `m->tris` (26.756 válidos), no solo los 1.785 frontales de la medida por triángulo.

## Cambios aplicados

- `MotorMedidaCorte` (valid, n_segments, perimeter_m, area_cross_m2, width_m, depth_m, equiv_radius_m).
- `med_compute_plane_slice`: base ortonormal (U,V), recorre `m->tris`, cruza los triángulos con el plano, proyecta los segmentos a (U,V), filtra por `max_radius_m` al punto medio y **agrupa los segmentos en lazos cerrados por extremos compartidos**.
- **Selección de lazo:** se elige el lazo que contiene el origen (torso o eje del miembro) y, entre ellos, el de mayor área; si ninguno contiene el origen, el de centroide más cercano. Se descartan lazos que no cumplen la desigualdad isoperimétrica `P² >= 4πA·0,98` (lazos partidos o auto-intersectados). Esto es una mejora necesaria sobre el algoritmo compacto: con solo `max_radius`, la foto real daba pecho 1,4800 m y cadera 1,6444 m porque entraban brazos/manos; con selección de lazo salen 1,0361 y 1,3535 m.
- `MotorMedidaAntropometria` y campos en `MotorMedidaTriangulos`; pecho 35 % (N=Z), cintura mínimo de 5 cortes 55–75 %, cadera máximo de 5 cortes ±4 cm, extremidades con planos perpendiculares a hip→knee (35 %, r 0,14), knee→ankle (32 %, r 0,11), shoulder→elbow (45 %, r 0,09), elbow→wrist (35 %, r 0,09).
- Exportación `medida_antropometria_c.csv` con columnas `measure,side,valid,n_segments,circ_m,area_cross_m2,width_m,depth_m,equiv_radius_m,ellipse_perim_m,p_vs_ellipse_pct,level,note`; el perímetro elíptico es la aproximación de Ramanujan a partir de ancho y profundidad, y `p_vs_ellipse_pct` aplica la regla de divergencia >15 %. El resumen JSON añade las 11 circunferencias, `waist_level_frac` y `hips_level_offset_m`.
- Autotest: cilindro sintético de radio 0,10 m y 64 lados (P≈0,628319, A≈0,031416, W/D≈0,200000) y comprobación de los 11 cortes T3 (valid, perímetro 0,05–2,0 m, radio equivalente 0–0,5 m, niveles en rango).
- No se toca la medida por triángulo/curvatura existente.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0 (`MOTOR_MEDIDA_CURVATURA_ESFERA_PASS`, `MOTOR_MEDIDA_CORTE_CILINDRO_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas`); `--tests` `TODO OK`; app `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0.
- [x] Cilindro sintético: `MOTOR_MEDIDA_CORTE_CILINDRO P=0.628066 (0.628319) A=0.031365 (0.031416) W=0.2000 D=0.2000 valid=1 segs=128`; `PASS`. Error de perímetro 0,04 %, área 0,16 %.
- [x] T3 neutro (autotest): `chest=1.0364 waist=0.6307 hips=1.1105 thighL=0.5071 thighR=0.5072 calfL=0.3700 calfR=0.3699 upperarmL=0.2648 upperarmR=0.2648 forearmL=0.1751 forearmR=0.1751 waist_frac=0.60 hips_off=-0.040 bad=0`; `MOTOR_MEDIDA_TRIANGULOS_PASS`.
- [x] Foto real, medición inicial (estado antes de aplicar): pecho 1,0361 m (elipse 0,9136, +13,41 %), cintura 0,6303 m (elipse 0,6057, +4,07 %), cadera 1,3535 m (elipse 0,9659, **+40,12 %**), muslo L/R 0,5071/0,5070, pantorrilla 0,3700/0,3699, brazo 0,2653/0,2654, antebrazo 0,1751/0,1751. Todos los cortes válidos, 0 errores.
- [x] Foto real, estado final tras aplicar la fina (27 claves): pecho 0,7612 m (elipse 0,6608, +15,20 %), cintura 0,5331 m (0,5132, +3,87 %), cadera 1,3799 m (0,9917, **+39,15 %**), muslo L/R 0,4109/0,4033, pantorrilla 0,2798/0,2496, brazo 0,1599/0,1596, antebrazo 0,1368/0,1368. La inferencia final sigue en `status=0 sin_mejora_suficiente`, 27 claves, 906 pares, `pose_rms=14.888176`, cobertura 0,807757, IoU 0,760383, mejora 0,5015 %.
- [x] Método: pecho a 35 % hombros→caderas; cintura mínimo de 5 (eligió 0,60); cadera máximo de 5 (eligió −0,04 m); extremidades a 35/32/45/35 % y radios 0,14/0,11/0,09/0,09. En la cadera, el lazo grande contiene el origen y es válido; los brazos/manos forman lazos pequeños separados. La divergencia +39/40 % frente a la elipse no es contaminación de otra extremidad: es el perímetro real del corte a nivel −4 cm, con el pliegue glúteo/parte alta de los muslos. La regla >15 % lo marca; para una cintura de sastre habría que usar un perímetro convexo o un nivel más alto (a +0,04 m el lazo da ~1,068 m, dentro del 15 %), decisión que no se toma aquí.
- [x] La medida previa no cambia: A/B con el módulo anterior (schema /2) y el actual sobre el mismo estado; los campos comunes (triángulos, contorno, reproyección, desplazamientos, flips, geometría) son idénticos. La cadena real mantiene IoU 0,760383, cobertura 0,807757 y `pose_rms` 14,888176.
- [x] Integridad/copias: candidato canónico `68704706…`, estado `35d29a8a…`, `.bin` `819a98fa…` (24.130.544 bytes), manifiesto `fd7e8f05…` y candidato calibrado `b10558a6…` intactos; backup `build/backup_antropometria_20261231/`.
- [x] App final instalada `d01e4b0b0eac6db779c66f31fd226d5ff4a7d52b119e71175d619db919bf1f65` (986.104 bytes); anteriores `a61ecd39…` en `.viejo39-20261231` y `83e3b7cd…` en `.viejo38-20261231`.
- [x] Reporte y `docs/ESTADO_ACTUAL.md` actualizados; fila nueva tras la de CURVATURA DIFERENCIAL MEYER.
- **Incidencia heredada:** el harness headless sigue teniendo el aborto intermitente `0xC0000374` documentado en la pasada de curvatura; en esta pasada la cadena completa pasó sin reproducirlo. No lo introduce la antropometría.

## Resultado y decisión

- **Aplicado:** corte transversal real por plano sobre toda `m->tris`, con agrupación y selección de lazo, filtro `max_radius_m`, perímetro/área/ancho/profundidad/radio equivalente; antropometría automática de pecho, cintura, cadera, muslos, pantorrillas, brazos y antebrazos; CSV `medida_antropometria_c.csv`, columnas elípticas de validación y campos en el JSON; autotest de cilindro y comprobaciones T3.
- **Resultado:** el cilindro sintético valida el método (P 0,628066 vs 0,628319; A 0,031365 vs 0,031416; W/D 0,2000). En la foto real final: pecho 0,7612 m, cintura 0,5331 m, cadera 1,3799 m, muslos 0,4109/0,4033 m, pantorrillas 0,2798/0,2496 m, brazos 0,1599/0,1596 m, antebrazos 0,1368/0,1368 m. La inferencia y la medida previa no cambian.
- **Límite:** la cadera diverge ~39–40 % del perímetro elíptico por el pliegue glúteo/parte alta de los muslos; el pecho final diverge 15,2 % (inicial 13,4 %). La regla >15 % del usuario marca esos dos cortes; no son contaminación de otra extremidad según los lazos. No se validan frente a antropometría real; T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito de la pasada:** 7/7 comprobaciones definidas. El objetivo de producto de alcanzar 0,91 sigue pendiente.
- **Decisión:** mantener la medición como descriptiva y trazable; revisar la definición de cadera (nivel/convex hull) antes de usarla como medida de sastrería. El pecho final queda justo por encima del 15 %, por lo que también conviene revisarlo si se usa la regla estricta.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila final tras la de CURVATURA DIFERENCIAL MEYER EN LA MEDIDA T3.

## Registro de alcance

- Capa PRODUCTO: medida descriptiva por cortes transversales; no infiere ni aplica morfos, no valida R1–R6/R7 ni cambia la base canónica.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
