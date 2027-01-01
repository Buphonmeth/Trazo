# Metodología SDF localizada de volumen mamario — SOP vigente

Fecha: 2026-12-22. Base de trabajo actual: checkpoint_006.blend (la serie conserva su topología original). No usar la vieja base 008 borrada ni sus métricas.

## Por qué existe
Los intentos anteriores fallaron por: (1) Crease/Grab/desplazamiento normal estiraban o excavaban la superficie; (2) añadir elipsoides producía bultos/cráteres; (3) SDF global desde008 engordaba todo el cuerpo y destruía UV/keys; (4) se mezclaban métodos y etiquetas/registros viejos.

## Método que sí funciona
1. Parte de la malla original con shape keys y UV (006).
2. Dilatación SDF global de la COPIA como fuente de delta: Geometry Nodes Mesh→Mesh to SDF Grid (voxel 0.006 m, Band Width 4) → SDF Grid Offset Distance +0.002 m → Grid to Mesh threshold0 → suavizado Laplaciano ligero (1 iter) → Basis.
3. Transferir SOLO el delta localizado a la topología original: para cada vértice EVALUADO visible de la base, buscar el punto más cercano de la superficie SDF (BVH nearest), delta=target−co. Aplicar ventana smoothstep ROI mamaria: |x|<0.21 m (borde .025), y<−0.025 m (borde .025), z∈[1.03,1.31] m (borde .025). Fuera de ROI el delta es cero.
4. Mapear los vértices visibles (13.380) a los índices originales (19.158) con KDTree sobre coordenadas EVALUADAS con modifiers desactivados; error de mapeo debe ser 0.0 m.
5. Crear shape key nueva relativa a Basis: Knew=Basis+delta_local. Conserva las 82 claves originales y UV1; lo anterior no se sobrescribe.
6. Siguiente ronda: se parte del checkpoint transferido par (p. ej. 012), se repite SDF global para fuente y transferencia local a su topología original → nueva clave. NO partir del intermedio SDF (id impar).

## Serie verificada (mismo pipeline)
006 base R6 .2482. Rondas: 008 .2590; 010 .2625; 012 .2814; 014 .2815; 016 .2978; 018 .3180; 020 .3282; 022 .3497; 024 .3736; 026 .4021. Todos BVH no adyacentes 0. R6 objetivo .7211 aún no alcanzado; no candidato aprobado; R6/R7 no validados; measurement_fit=false.

## Comandos (directorio trazo)
$BL='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$PY='C:\Users\Jesus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
# ronda desde base par NN → intermedio MM → final KK
& $BL -b build/sculpt_sessions/s01/checkpoint_NN.blend -P tools/blender_sdf_dilate_existing.py -- <abs>/checkpoint_MM.blend <abs>/checkpoint_MM_sdf.json 0.006 0.002 1
& $BL -b build/sculpt_sessions/s01/checkpoint_NN.blend -P tools/blender_transfer_sdf_delta_local.py -- <abs>/checkpoint_MM.blend <abs>/checkpoint_KK.blend <abs>/checkpoint_KK_local_sdf.json SDF_LocalRoundN
& $BL -b build/sculpt_sessions/s01/checkpoint_KK.blend -P build/self_overlap_check_nonadj.py
& $PY tools/trazo_sculpt_session.py measure s01 --checkpoint KK

## Reglas duras para no volver a fallar
- Medir y comparar SOLO dentro de esta serie con el mismo pipeline/cámara/registro; no mezclar con Crease, Inflate, radial scaling, Boolean, tetraedros o tetra-vs-voxel de otra serie.
- Nunca etiquetar un registro con source/target fijos: usar el nombre real del archivo de entrada (scripts ya corregidos).
- Antes de medir un checkpoint nuevo, verificar que no exista un _r6.json/_measure.log/_front.png de un archivo anterior con el mismo número (caché obsoleta). Si el número se reutilizó, apartar los archivos viejos y volver a medir; no aceptar valores coincidentes sospechosos.
- No llamar crecimiento real al SDF: es una dilatación de superficie/volumen, no proliferación biológica. No usar elipsoides, no añadir bolas, no usar Boolean como contacto suave.
- No usar la dilatación global como resultado: solo como fuente de delta; solo la transferencia local con ROI puede guardarse como checkpoint principal.
- Si un paso falla, no dejar el archivo como resultado; leer traceback y corregir.
- Si un checkpoint tiene BVH no adyacente distinto de0, no avanzar con él.
- No borrar originales aprobados sin decisión expresa; aquí solo se conserva006 y la serie nueva8..26.


## Correcciones acumuladas (actualizado 2026-12-22, checkpoint092)
- Base original activa: checkpoint_006 (no usar008 viejo; borrado). R6 base .2482.
- Serie inicial SDF localizada desde006:008 .2590→010 .2625→012 .2814→014 .2815→016 .2978→018 .3180→020 .3282→022 .3497→024 .3736→026 .4021→028 .4232; BVHno adyacentes0.
- ERROR línea del esternón/cuello: apareció desde030 al usar foco gaussiano centrado x=0 con sigma.035 (`exp(-.5*(x/.035)^2)`) y techo z1.31. Rechazar030–042. Volver a028/026.
- Corrección de línea media: peso cero para |x|<=.012 con rampa smoothstep hasta |x|=.042; techo ROI z=1.27. Foco bilateral en |x|=.06 sigma.045; aplicar desde026→048 (048 R6.4019,BVH0).
- Rama corregida048→050(.4104,BVH0)→052(.4051); luego foco vertical z1.08 sigma.04 desde050→054(.4140); foco medial interno x=.026 sigma.018 desde054→056(.4172)→058(.4212).
- ROI extendida hacia abajo: zmin .97, zmax1.27, smooth edge .040/.025 para incluir pliegue inframamario. Focos bajos probados: z1.04 sigma.05 →060(.4208)→062(.4257); z1.00 sigma.035→064(.4267); z1.00 sigma.025/xσ.014→066(.4257, visualmente pico en polo inferior, rechazado); foco ancho z1.05 sigma.060/x=.030 sigma.025 desde062→068(.4285, curva menos picuda).
- Foco corrección curva roja: z1.03 sigma.04, x=.032 sigma.027 desde068→070(.4217; apenas cambió lateral, rechazado); luego dosis fuerte SDF +.006 desde068→072(R6.4379,BVH0); +.010 desde072→074(.4666); +.010 desde074→076(.4909); +.010 desde076→078(.5142); dosis baja dirigida z.98σ.028 desde078→080(.5110, no mejora).
- Zona marcada inferior-medial: foco z1.055 sigma.035, x=.025 sigma.018, SDF +.010, línea media excluida desde078→082(.5399)→084(.5608,sep/h.8021)→086(.5837,BVH0).
- Corrección usuario: NO crecer cuadrante superior-externo. Erosión SDF localizada NEGATIVA -0.004, foco x=.100 sigma.030,z1.17 sigma.040 desde086→088(R6.5876,sep/h.7967,sep/torso.6681,BVH0).
- Aceleración: desde088 aplicar UNA fuente SDF +.020 (doble) transferida solo a foco inferior-medial z1.055 sigma.035,x=.025 sigma.018→090(R6.6237,BVH0). Luego nueva erosión superior-externa -.004→092(R6.6240,sep/h.7968,sep/torso.6681,BVH0).
- Fórmulas/métricas: R6 proxy; volumen por voxel12mm; perfil3D del pliegue; curvatura inframamaria en silueta lateral: ajustar x(y)=a y²+b y+c en borde anterior filas240–320 y κ=x''/(1+x'^2)^(3/2); registrar siempre mismo render/escala.006κ.013337px−1→056κ.013723; solo comparación interna sin referencia lateral calibrada.
- Referencias cualitativas de forma: polo superior recto/levemente cóncavo, inferior convexo; literatura 45:55 upper/lower y proyección máxima≈45%; curva roja del usuario y pose07 arrodillada tres cuartos son guía visual no calibración (usar con cautela).
- REGLA: no mezclar métodos en rankings; solo comparar misma serie; no presentar SDF como crecimiento biológico; una subida de R6 con línea del esternón, pico inferior o exceso externo es rechazada. Revisar siempre frontal Y lateral con render consistente. Último estado válido según métricas092, pendiente aprobación usuario; R6/R7 no validados, measurement_fit=false.


## Corrección de curva inferior central (2026-12-22, usuario)
- checkpoint_106 mostró escotadura oscura triangular/cuña y tramo recto vertical en centro inferior: RECHAZADO visualmente.
- Regla nueva: la unión inferior central debe ser una curva en U redondeada y continua; prohibido vértice triangular o corte recto.
- Para dosis central usar foco más ancho: verticalσz=.050 centro z1.05; horizontalσx=.030 centro |x|=.025; permitir centro solo por debajo de z1.10 con rampa .020; mantener exclusión encima.
- Medir además la curvatura frontal del borde inferior central; no solo R6.
- Continuar desde104, no desde106.

## REGLA DE ORO — erosión axilar UNA SOLA VEZ
- La erosión axilar localizada (foco x≈.100 m, σx.030, z≈1.17, σz.040; p. ej. −.010/−.030 m) se aplica **EXACTAMENTE UNA VEZ por rama**, inmediatamente después de la primera dosis de crecimiento, y NO se repite en rondas posteriores.
- El resto de rondas usa SOLO crecimiento central inferior-medial con la fórmula U corregida y el fairing mandatorio; no volver a erosionar axila salvo nueva autorización explícita del usuario.
- Registrar en cada rama si la erosión axilar fue aplicada (sí/no) y en qué checkpoint; no heredarla por suposición ni duplicarla.
