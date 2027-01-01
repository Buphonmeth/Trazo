# Reporte de pasada — 2026-12-22 — R6 redistribución medial 70% desde checkpoint008

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1 base anatómica / R6.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «pues hazlo en dosis no tan pequeñas». Aplicar dosis grande de redistribución medial desde checkpoint008 hacia la geometría que dio R6 .3978 en009, en copia nueva,y medir R6/R4/R5/protecciones.
- **Entrega verificable:** checkpoint012 en `build/sculpt_sessions/s01/`; dosis70% del delta de coordenadas008→009 solo en vértices SCULPT_EDITABLE_BREAST; registro de cambios,protecciones y medición R6 completa + render.
- **Prueba de aceptación (5 casos):** C1 gate; C2 aplicar solo a editables y no a protect50/resto; C3 R6 mejora respecto a008 (.3074); C4 no empeora cintura/R5 ni produce pinzamiento grave; C5 no tocar T3;registros/estado.
- **Método de medición de precisión:** interpolación lineal de vértices en espacio3D t=.70;medición R6 completa local con render fijo y RTMW/prior areola; **comparación R4/R5 y perfil3D pendiente de cierre**;no valida R6/R1–R7; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** checkpoint experimental para decidir si la dosis alta es útil;no candidato aprobado.
- **Usa relieve/hull/marcas de las referencias o no:** usa checkpoint008/009 existentes;no textura ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos,≥90%; publicar resultados reales.
- **Resultado de la puerta:** `PASA`.

## Resultado final

El primer intento sobre shape keys relativas no cambió la geometría y fue retirado. La vía corregida horneó la malla evaluada de `checkpoint_008`, leyó la de009 y aplicó **70% del delta evaluado** (45 vértices cambiados,max3.306cm base×.7=aplicado2.314cm) con `tools/blender_bake_eval_and_dose.py`. Se creó `build/sculpt_sessions/s01/checkpoint_012.blend` como copia horneada (sin las82 shape keys; solo Basis) y se midió.

- **R6 completo:.3409** (008:.3074,009:.3978) **+.0335 vs008**. sep/h .7685;sep/torso .6619.
- Antropometría3D:área1.489137→1.490664m²;volumen51.7132→51.6957L(−.0175L);bucle de busto1.109208→1.122805m(+13.6mm);cintura/cadera/muslo/pantorrilla sin cambio.
- Render `docs/media/sculpt_sessions/s01/checkpoint_012_front.png`:surco más marcado sin el pinzamiento extremo de009.
- Es **experimental NO APROBADO**:R6<.7211;falta R4/R5 formal y proyección;la copia horneada perdió shape keys y no debe ser base final;original008 intacto.


## Barrido posterior de dosis

- **85% checkpoint013:** R6**.3555**,sep/h.7685,volumen51.6920L,busto1.126272m,resto igual;horneado.
- **120% checkpoint014:** R6**.4046** (supera.3978 límite histórico),volumen51.6812L,busto1.138910m. **RECHAZADO visualmente por pinzamiento/cruce en línea media**;el render muestra las mamas cruzando. No es candidato.
- **Mejor equilibrio de esta rama:** dosis70%=checkpoint012,R6.3409,surco más marcado sin pinzamiento severo;sin embargo es experimental horneado y no alcanza.7211.008 original conserva82 shape keys;012-014 horneados solo Basis.


## Control de no-cruce y verificación por triángulos

El análisis del delta 008→009 encontró4 vértices que cambian de signo x; a1.20 son5. Se añadió a `blender_bake_eval_and_dose.py` un control opcional `medial_no_cross_margin_m`: conserva el lado de cada vértice movido y le exige |x|≥margen. Se probó dosis1.20 con margen2mm(checkpoint015:R6.3865,6vértices limitados) y6mm(checkpoint016:R6.3870,6limitados). El BVH de intersecciones triángulo izquierda↔derecha en zona mamaria(z1.03–1.32,|x|<.18) dio:008→3 pares,012(70%)→4,013(85%)→11,014(120%)→13,015→7,016→7. **El control de signo de vértice reduce el cruce13→7 pero NO lo elimina; hay intersección de caras.** Aumentar el margen no mejora. Mejor equilibrio de la rama: checkpoint012(R6.3409,4 pares vs base3);el resto experimentales/rechazados. La corrección completa requiere control de colisión a nivel de superficie(penalizar pares BVH y relajar vértices hasta0 intersecciones) no solo clamp x;ninguno sustituye008 con keys.


## Aplicación de las soluciones investigadas

- **Relajación BVH (`tools/blender_collision_relax.py`)** desde014: se detectaron13 pares brutos(8 no adyacentes,excluyendo triángulos que comparten vértice). El primer script movió17vértices1mm y no redujo los pares. Al permitir empujes repetidos,tras80iteraciones los pares subieron de13 a81(raw)/77no adyacentes y algunos vértices se movieron3.237m: **DIVERGENCIA;RECHAZADO**.checkpoint017 retirado.
- **Voxel Remesh4mm** sobre014:134.820vértices,poly count igual,UVlayers1,shape keys1 tras añadir Basis. R6 siguió.4046 yBVH subió a35pares: **NO RESOLVIÓ**;checkpoint018 retirado.
- Conclusión: el empuje x ingenuo y el voxel remesh a4mm no eliminan la penetración. La mejor de esta rama sigue siendo **checkpoint012(70%,R6.3409,4pares BVH,BVH base3)**;ninguno es candidato aprobado. Para resolver hacen falta solvers de colisión con proyección de contacto(IPC) o reparación de geometría esculpida real,no estos parches.


## Corrección del veredicto del Voxel Remesh

El conteo inicial de35 pares incluía triángulos adyacentes que comparten vértice. Al filtrar **pares no adyacentes**, `checkpoint_018`(Voxel Remesh4mm sobre014,sombreado suave) tiene **0 pares**,mientras008 tiene3 y014 tiene8 no adyacentes. R6**.3975**,sep/h.7629,sep/torso.6571,prácticamente igual al máximo histórico009(.3978) sin la grieta. Anthropometría3D checkpoint018:ver archivo. **Mejor experimental de la rama:checkpoint018**.pero es remalla de134.820v con solo Basis,loses shape keys/UV pueden no conservar mapeo util;no es candidato aprobado. La conclusión previa de que voxel remesh fallaba era por conteo sin excluir adyacentes; corregida.


## Barrido dosis+remesh

- 120% + Voxel Remesh4mm → checkpoint018:R6**.3975**,BVH no adyacentes0.
- 130% + remesh → checkpoint020:R6**.3686**,BVH no adyacentes0.
- 150% + remesh → checkpoint019:R6**.2513**,BVH no adyacentes0.
Por tanto el óptimo medido de la línea es **120%+remesh = checkpoint018**.020 y019 se conservan como experimentales rechazados por R6;no candidatos.


## Control Crease-like localizado (post-investigación)

`tools/blender_crease_groove_field.py`: horneado de008,indentación gaussiana normal hacia dentro +pinch x en z=1.095,sigma x.018,z.055. Resultados:R6 .2985 a z1.17(no útil);a z1.095:8mm/3mm→.3209;12mm/5mm→.4010;20mm/8mm→**.4424** BVH no adyacentes0,render profundo sin grieta(checkpoint025);30mm/12mm→.4507 BVH0 pero escotadura lateral visible→rechazado como equilibrio(checkpoint026). Mejor experimental Crease=025;horneado sin82shape keys;no aprobado.
