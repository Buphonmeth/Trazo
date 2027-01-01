# MASTER — fórmulas y parámetros de la serie SDF localizada (antes de reiniciar desde006)
Fecha 2026-12-22. Base activa: checkpoint_006.blend. Esta hoja se consulta antes de cada pasada.

## 1. Fuente SDF global (solo genera delta; nunca es resultado mamario)
Geometry Nodes en copia horneada de la base:
Mesh -> Mesh To SDF Grid (Voxel Size=0.006 m; Band Width=4) -> SDF Grid Offset (Distance=d_offset m; +dilata, −erosiona) -> Grid To Mesh (Threshold=0; Adaptivity=0) -> Laplacian smooth 1 iteración.
Parámetros de dosis estudiados: +0.002 (micro), +0.005, +0.010 (fuerte), +0.020 (doble), +0.030 (fuerte actual); erosión axilar −0.004, −0.015, −0.030.

## 2. Transferencia local BVH a topología original
Para cada vértice evaluado visible de la base: nearest point en superficie SDF; delta=target−co. Nueva shape key Knew=Basis+δ_local. Conserva82 shape keys y UV de006; no mueve los vértices originales fuera de máscara.
Ventana ROI mamaria: |x|≤0.21 m, y≤−0.025 m, z∈[0.97,1.27] m; anchos de caída smoothstep: x .025, y .025, z .040 (extender abajo para IMF).
smoothstep(t)=clip(t,0,1)^2*(3−2clip(t,0,1)); window(v,lo,hi,e)=ss((v−lo)/e)*ss((hi−v)/e).

## 3. Máscaras / focos (se multiplican)
- Foco horizontal bilateral: exp(−0.5*((|x|−x_c)/σx)^2). Valores usados: x_c=.060/σx=.045 (rama inicial); x_c=.025/σx=.018 (inferior-medial fuerte); x_c=.032/σx=.027 (banda de cierre); x_c=.030/σx=.025 (curva amplia); x_c=.100/σx=.030 (axila/superior-externo).
- Foco vertical: exp(−0.5*((z−z_c)/σz)^2). Valores: z_c=1.08/σz=.040 (rama base); 1.04/.050, 1.00/.035, 1.00/.025 (estrecho: generó pico, no usar), 1.05/.060, 1.03/.040, .98/.028, 1.055/.035, 1.050/.050 (U ancha).
- Exclusión línea media/esternón: m=ss((|x|−.012)/.030), factor m (cero en |x|≤.012, 1 en |x|≥.042). Aplicarla de forma global evita la línea del esternón, pero bloquea el centro bajo del escote.
- Permitir centro solo bajo z: gate=ss((z−z_allow)/.020); factor=1−gate*(1−m). Para crecimiento central bajo usar z_allow=1.10 m. No usar en z alta (allí debe seguir m).
- Axila/superior-externo: usar foco x=.100/σx=.030, z=1.17/σz=.040 y dosis NEGATIVA (erosión). No dar crecimiento en esa zona.

## 4. Reglas de forma del usuario (obligatorias)
- Polo superior más recto/menos convexo (referencia cualitativa roja; literatura 45:55 upper/lower, máximo proyección≈45%, upper recto/levemente cóncavo, lower convexo).
- Polo inferior redondo/convexo y cierre suave hacia el pliegue inframamario; sin pico/ángulo.
- Unión inferior central en U redondeada; PROHIBIDA la escotadura triangular/cuña o tramo recto vertical (fallo en106).
- No crecer axila/superior-externo; eliminar exceso allí con erosión localizada.
- No reaparecer línea del esternón/cuello.

## 5. Métricas (mismo pipeline para base y resultado)
- R6: cleft_depth_ratio=1−min_center/flank_median sobre render fijo; objetivo elegido pose04 .7211; sep/shoulder objetivo .777; sep/torso objetivo .637. R6 proxy NO validado.
- BVH no adyacentes (build/self_overlap_check_nonadj.py): debe ser0.
- Volumen por regiones: voxel step0.012 m sobre malla cerrada, raycast paridad +X; región busto izquierdo x>0/rest derecha x<0, ROI z1.02–1.32, |x|<.18,y<−.02; reportar litros y cierre vs volumen tetraedros.
- Perfil3D del pliegue: depth_center_vs_flank por42 bandas, mediana/max/p95, filas>20mm, curvatura mediana, apex_separation.
- Curva inframamaria lateral: x(y) borde anterior silueta lateral en filas240–320; ajuste cuadrático x=a y²+b y+c; κ=x''/(1+x'^2)^(3/2); misma imagen/escala.006κ≈.013337px−1.
- Curva U frontal: borde inferior central entre mamas debe ser arco suave; registrar/medir curvatura frontal además de R6.

## 6. Parámetros de pasadas recientes que produjeron excesos (NO repetir a ciegas)
- Microdosis +.002 con foco |x|=.06,z1.08: acumulada dio progreso lento.
- Fuerte +.03 desde092/104 dio saltos grandes.
- La dosis central inferior con foco .025/.018,z1.055/.035 y permiso centro bajo z1.10 produjo en106 la cuña central: RECHAZADA.
- La dosis ancha U (+.03, x.025/σ.030,z1.05/σ.050, zallow1.10) en108/110 subió R6 pero NO se verificó aún la forma U frontal; no asumirla corregida.
- Erosión axilar aplicada en100 (−.015) y096(−.030 sobre rama anterior), y088(−.004). En nuevas ramas incluirla explícitamente desde el inicio; no heredarla por suposición.

## 7. Reglas de proceso
- Solo el usuario aprueba; R6/R7 no validados; measurement_fit=false.
- No mezclar métodos/resultados en un ranking; cada rama se compara contra su base006 con el mismo pipeline.
- Medir frontal Y lateral; no declarar una métrica alta como mejora si hay cuña/pico/línea de esternón/exceso axilar.
- Antes de medir verificar cachés _r6.json viejos si se reutiliza número.
- No sobrescribir006; guardar cada ronda en archivos nuevos y volver a medir.


## CONDICIÓN OBLIGATORIA AÑADIDA: corroboración lateral de la curva inferior
Toda ronda debe revisarse en frontal Y lateral con el mismo renderizador/escala. Medir la curvatura inframamaria lateral (borde anterior x(y) filas240–320, ajuste cuadrático, κ=x''/(1+x'^2)^(3/2)). No aceptar una ronda solo por R6 frontal si el perfil lateral no conserva/mejora la curva redondeada y el retorno al pliegue inframamario. Si el render lateral está sobreexpuesto o la mano tapa la curva, generar ángulo lateral limpio antes de dictaminar.006κ=.013337px−1(radio74.98px);134κ=0.019031px−1(radio52.54px).


## CORRECCIÓN DE FÓRMULA para la curva U central (sustituye el permiso central anterior)
- PROHIBIDO usar foco x=0 con peso máximo (x_c=0) para crecer el centro: forma cuña/vértice.006/110/120/122/136 lo evidenciaron.
- Fórmula de crecimiento inferior-medial corregida: dos lóbulos con x_c=.025m, σx=.030m, z_c=1.055m, σz=.050m; peso cero en |x|≤.012 con rampa hasta.042 solo por encima de z=1.10; en la banda inferior .97≤z≤1.10 usar además atenuación central suave `g_c=1-exp(-0.5*(x/.012)^2)` para reducir el empuje justo en la línea que forma la punta.
- Etapa obligatoria de FAIRING U tras la transferencia y antes de medir: seleccionar vértices con |x|≤.040m, 1.02≤z≤1.10m, y<-.02m; aplicar Laplaciano tangencial pequeño 3 iteraciones λ=.12 usando solo vecinos dentro de la misma banda (posición_i ← posición_i + λ*(media_vecinos-posición_i)); después recalcular BVH. No aceptar si reaparece punta/ángulo o línea del esternón.
- Métrica obligatoria frontal: borde inferior central z_min(x) para x∈[-.03,.03]; ajustar parábola z=a x²+b x+c; exigir a>0 (convexidad hacia abajo) y κ_front=-z''/(1+z'^2)^(3/2) con signo correcto; registrar κ_front antes/después. La curva debe ser U redondeada, no V.
- No seguir acumulando dosis si el fairing U empeora R6 fuera de tolerancia o si la curvatura frontal no se redondea.

## REGLA DE ORO — erosión axilar UNA SOLA VEZ
- La erosión axilar localizada (foco x≈.100 m, σx.030, z≈1.17, σz.040; p. ej. −.010/−.030 m) se aplica **EXACTAMENTE UNA VEZ por rama**, inmediatamente después de la primera dosis de crecimiento, y NO se repite en rondas posteriores.
- El resto de rondas usa SOLO crecimiento central inferior-medial con la fórmula U corregida y el fairing mandatorio; no volver a erosionar axila salvo nueva autorización explícita del usuario.
- Registrar en cada rama si la erosión axilar fue aplicada (sí/no) y en qué checkpoint; no heredarla por suposición ni duplicarla.

## PREVALENCIA FINAL — PROCEDIMIENTO VIGENTE (leer esto antes que las secciones históricas)
Las secciones anteriores se conservan como historial. Si hay contradicción, manda esta lista:
1. Base única para reiniciar: checkpoint_006.blend; topología original,82 shape keys,UV1. No usar bases viejas ni mezclar métodos.
2. Fuente de delta: Geometry Nodes Mesh→MeshToSDFGrid voxel.006/Band4→SDFGridOffset (+ para crecer, − para erosionar)→GridToMesh threshold0→Laplacian smooth1. Fuente global horneada; nunca es resultado mamario.
3. Transferencia BVH nearest-surface a la topología original con ROI mamaria |x|≤.21,y≤−.025,z∈[.97,1.27], smoothstep edges x/y .025,z .040. Mapear visibles13.380 al original19.158 por KDTree; error0. Añadir shape key Knew=Basis+delta_local. Fuera ROI delta0.
4. Crecimiento correcto: SOLO inferior-medial; dos lóbulos x_c=.025m σx=.030m, z_c=1.055m σz=.050m. NO usar foco x_c=0 (formó la cuña central). Atenuación central g_c=1−exp(−.5*(x/.012)^2) en la banda baja; exclusión de esternón m=ss((|x|−.012)/.030) solo arriba de z1.10. No usar gates de permiso central que contradigan esto.
5. Fairing U obligatorio antes de medir: seleccionar |x|≤.040m, z∈[1.02,1.10], y<−.02; Laplaciano tangencial local3 iteraciones λ.12 (media de vecinos dentro de la banda); recalcular BVH. La unión inferior central debe ser U redondeada; prohibida cuña/V o recta vertical.
6. Erosión axilar: se aplica EXACTAMENTE UNA VEZ por rama, tras la primera dosis de crecimiento; foco x=.100m σx=.030m,z1.17 σz.040m,dosis negativa (p.ej. −.010 suave o −.030 fuerte). Registrar checkpoint y no repetir en ninguna ronda posterior salvo autorización.
7. Dosis: crecimiento fuerte de referencia +.030m por ronda (se han probado +.002…+.030). Erosión axilar −.010 suave o −.030 fuerte, una sola vez. Tras cada ronda medir BVH; debe ser0.
8. Revisión obligatoria de forma en frontal Y lateral con el mismo render/escala. Si lateral sobreexpuesto/mano tapa, generar vista limpia. Condición lateral: curva inframamaria redondeada y retorno al torso; métrica κ lateral x(y) filas240–320 con x=a y²+b y+c; κ=x''/(1+x'^2)^(3/2). Registrar antes/después.
9. Métrica frontal U: borde inferior central z_min(x) en x∈[−.03,.03], ajustar parábola, exigir curvatura/firma de U y registrar. No aceptar ronda con cuña central aunque R6 suba.
10. Métricas de control: R6 proxy (objetivo pose04 .7211; sep/h .777;sep/torso .637; NO validado); BVH no adyacentes debe0; volumen voxel12mm (incluye mama izq/der y todas regiones); perfil3D del pliegue (mediana,max,curvatura,apex). Mismo método/cámara para base y resultado; no mezclar rankings entre métodos.
11. Estado: ningún candidato aprobado; R6/R7 no validados; measurement_fit=false; solo usuario aprueba. No llamar crecimiento biológico al SDF. Los resultados con cuña/estrías/picos deben rechazarse aunque mejoren R6.

## REFERENCIAS Y AJUSTE DE FÓRMULAS (2026-12-22)
- Referencia cuantitativa elegida pose04: R6 objetivo .7211;sep/shoulder.777;sep/torso.637 (proxy de render, NO validado).
- Referencia cualitativa pose07_arrodillada_lago (tres cuartos, no calibrada): polo superior más recto, polo inferior redondeado que retorna suave al torso.
- Literatura de forma (Mallucci/Branford y estudios citados): upper/lower≈45:55, polo superior recto/levemente cóncavo, polo inferior convexo; proyección máxima≈45% de altura superior. Usar como guía morfológica, no como medida exacta de T3 sin calibrar pose.
- AJUSTE de la máscara de crecimiento: en todas las fórmulas de foco vertical inferior (z_c1.055,σz.05) multiplicar ADEMÁS por el factor de exclusión superior `u(z)=1−smoothstep((z−1.10)/.050)`; por encima de z≈1.15 el crecimiento debe ser cero. Así no se redondea el polo superior.
- AJUSTE polo inferior: mantener foco z_c1.055 σz.050 para que el volumen se concentre en el polo inferior y no en el superior; no usar σz.025 (produjo pico).
- AJUSTE unión central: mantener atenuación central y fairing U; usar además factor de redondez que evite dosis justo en |x|<.012 por encima de z1.10.
- Validación obligatoria: revisar frontal y lateral con render consistente; si lateral sobreexpuesto cubrir con una vista lateral limpia (sin mano) antes de modificar fórmula. No aceptar ajustes solo por R6.

## BLOQUE OBLIGATORIO DE IMPLEMENTACIÓN — añadido 2026-12-22 (no iniciar ronda sin esto)
Todos estos pasos deben ejecutarse juntos y registrarse en cada salida; si un script no los implementa, la ronda NO es válida.
1. Supresión del polo superior: multiplicar el peso de crecimiento por u(z)=1−smoothstep((z−1.10)/.050). Resultado: u=1 hasta z=1.10, cae a0 en z=1.15; crecimiento exactamente cero arriba de z=1.15. Verificar que la máxima delta ponderada en z>1.15 sea0.
2. Atenuación central inferior: multiplicar por g_c(x)=1−exp(−.5*(x/.012)^2) en banda z∈[.97,1.10]; no usar foco x_c=0 ni permiso central que anule g_c.
3. Foco inferior-medial: exp(−.5*((|x|−.025)/.030)^2)*exp(−.5*((z−1.055)/.050)^2).
4. Exclusión de esternón arriba: m=ss((|x|−.012)/.030) por encima de z1.10; nunca en la banda inferior permitida.
5. Fairing U después de la transferencia: iterar3 veces, para vértices en |x|≤.040, z∈[1.02,1.10], y<−.02: p_i←p_i+λ*(mean(neighbors)−p_i), λ=.12, usando solo vecinos dentro de la banda; luego actualizar normales y BVH. Debe reducir la altura del vértice/punta central y suavizar el borde inferior.
6. Métrica frontal U obligatoria: para i en |x|≤.030 obtener borde inferior z_min(x) (visible); ajustar z=a x²+b x+c; exigir a>0 (U) y registrar κ_front=-z''/(1+z'^2)^(3/2) en el mínimo. Si la curva no existe o hay V, rechazar.
7. Revisión lateral limpia: render sin mano tapando, escala fija; medir κ_lateral en filas240–320 con x(y)=a y²+b y+c y κ=x''/(1+x'^2)^(3/2). Comparar base/resultado; registrar.
8. Erosión axilar exactamente UNA vez por rama: si se usa, −.010 m (suave) o −.030 m (fuerte), foco x=.100/σx.030,z1.17/σz.040, aplicarla solo una vez tras la primera dosis y marcar checkpoint; NO repetir.
9. Dosis fuerte de referencia: +.030 m SDF por ronda. BVH no adyacentes debe quedar0.
10. ESTADO DE SCRIPTS: `blender_transfer_sdf_delta_local.py` implementa foco x/z, exclusión de media, gate inferior y dosis; NO implementa aún explícitamente u(z) ni g_c ni el fairing Laplaciano U. La métrica frontal U tampoco está en el pipeline de medición. Antes de arrancar hay que añadir estas tres piezas al script y al reporte de salida, y comprobar sus valores (u=0 arriba, g_c=0 en centro, fairing ejecutado).
- Ningún candidato aprobado; R6/R7 no validados; measurement_fit=false.


## FÓRMULA DE CORRECCIÓN DE CURVATURA U FRONTAL
- Objetivo z_ref(x)=a_ref x^2+b_ref x+c_ref; a_ref>0; κ_ref=-z_ref''/(1+z_ref'^2)^(3/2)>0.
- Error e(x)=z_cur(x)-z_ref(x). Desplazamiento δz(x,z)=-η e(x) exp(-(x-x0)^2/(2σx^2)) exp(-(z-z_cur(x))^2/(2σz^2)), x0=0, σx≈.025-.030m, σz≈.015-.020m, η≈.3-.5, |δz|<=.005m por pasada; simetría espejo.
- Solo |x|<=.03m, z1.02..1.10, y<-.02. Tras cada pasada recalcular z_cur y κ_cur; |κ_cur-κ_ref|<=ε y e≈0. Calibrar pose07 o usar el trazo rojo antes de fijar a_ref,b_ref,c_ref. R6 no sustituye esta curva.
- Implementación: tools/u_curve_correction.py función u_curve_delta(co,a_ref,b_ref,c_ref,...).


## FORMULA DE REFERENCIA A CURVA U Y CONVERGENCIA (ampliacion del plan)
- Referencia: puntos (u_i,v_i) del borde inferior central, normalizados (x,z)=((u-u0)/W,(v-v0)/H), ajustar z_ref=a x^2+b x+c. Referencia arrodillada tres cuartos: calibrar escala/angulo con hombros,torso,areolas o usar trazo rojo; no usar pixeles sin calibrar.
- Curvatura kappa_ref=-z_ref''/(1+z_ref'^2)^(3/2) (a>0,kappa>0). Curva actual z_cur(x) ajustada igual; error e(x)=z_cur-z_ref.
- delta_z(x,y,z)=-eta*e(x)*Gx*Gz*Gy; Gx=exp(-(x-x0)^2/(2sigma_x^2)), Gz=exp(-(z-z_cur)^2/(2sigma_z^2)), Gy=exp(-(y-yf)^2/(2sigma_y^2)); x0=0,sigma_x=.025-.030,sigma_z=.015-.020,sigma_y=.025,eta=.4-.6,|delta_z|<=.010m por pasada,simetria espejo.
- ROI solo |x|<=.03,z1.02..1.10,y<-.02; nunca polo superior ni esternon.
- Convergencia: max|e(x)|<=.001m (1mm) y max|kappa_cur-kappa_ref|<=epsilon_k; curva continua C1/C2 sin saltos de tangente/picos. Si falla, no aceptar aunque R6 suba.
- Implementacion: tools/u_curve_correction.py funciones normalized_reference, fit_quad, curvature_quad, u_curve_delta, convergence. Aun no ejecutada sobre malla nueva; falta curva de referencia calibrada.
