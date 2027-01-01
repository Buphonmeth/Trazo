# Renders Anime y Cómic en 3D real

## Base 3D

Se usa el modelo de muestra oficial de VRoid Project **AvatarSample B**
(`assets/models/vroid/AvatarSample_B.vrm`), una mujer anime adulta con:

- malla de cuerpo, cara y pelo propias (VRM/glTF) y armature de 125 huesos;
- ojos separados con iris, esclerótica, brillos, pestañas, cejas y boca;
- pelo, ropa y zapatos con texturas originales del personaje;
- animación/pose real: en el render se bajan los brazos con los huesos
  `J_Bip_L/R_UpperArm` y `LowerArm`.

Licencia: términos de modelos de muestra de VRoid (no CC0). Permite uso
comercial, modificación y no exige crédito; revisar los términos completos en
la página oficial. Resumen y origen en `assets/models/vroid/LICENSE_VROID.txt`.
Copia del VRM: https://github.com/madjin/vrm-samples/tree/master/vroid/stable

## Anime 3D

`anime_b.png` es un render **Cycles** de la malla VRM original con sus
materiales y texturas. No hay ojos ni cabello dibujados encima: todo lo que se
ve es geometría/material del VRM, iluminación de estudio y cámara ortográfica.

## Cómic 3D

`comic_b.png` usa la misma malla 3D con un acabado de historieta:

- los materiales Principled se convierten a emisión plana con su textura
  original (color plano, sin iluminación especular);
- se añade una malla de tinta por inversión de superficie (Solidify invertido)
  con material emisivo negro y backface culling;
- fondo de papel liso y encuadre editorial.

Es un estilo de render 3D, no una imagen pegada ni un filtro sobre una foto.

## Archivos

- Renders finales: `docs/media/3d/anime_b.png`, `docs/media/3d/comic_b.png`
- Comparativa: `docs/media/3d/comparativa_3d.png`
- Capturas en la app: `docs/media/vrm_anime_app.png`, `docs/media/vrm_comic_app.png`
- Escenas editables: `assets/blender/vrm_anime_b.blend`, `assets/blender/vrm_comic_b.blend`
- Fuente VRM: `assets/models/vroid/AvatarSample_B.vrm`
- Script: `tools/blender_vrm_render.py`

## Uso en la app

Validación anatómica muestra de nuevo el selector **Realista 3D / Anime 3D /
Comic 3D**:

- Realista 3D: mujer adulta MPFB con piel/ojos/pelo reales y variantes de cuerpo.
- Anime 3D: render VRM real.
- Comic 3D: render VRM con materiales planos + tinta 3D.

Los sliders de músculo, senos y cadera siguen aplicando solo al render realista
MPFB; el render personalizado con Blender también. El modelo VRM es una base
distinta y todavía no está conectado a esos morphs.

## Límites honestos

- La base es el personaje de muestra VRoid B (pelo morado, ropa urbana); no es
  un personaje nuevo modelado desde cero ni replica exactamente la referencia
  de pelo negro de turnos anteriores.
- El cómic 3D usa color plano y tinta por hull; aún puede afinarse el grosor de
  tinta de ropa/pelo y sombreado por bandas. La tinta solo se aplicó al rostro
  para evitar artefactos de tarjetas transparentes del cuerpo/pelo.
- Las escenas VRM tienen texturas empaquetadas; los renders de la app son
  estáticos. El VRM sí conserva su armature y puede animarse en Blender.


## Estado base sin ropa (vestir después)

Los estilos Anime 3D y Comic 3D inician mostrando la **base VRM sin la ropa original**:

- `tools/blender_vrm_render.py --undressed` elimina las caras de los materiales
  `_CLOTH` (Tops, Bottoms, Shoes) de la malla Body;
- el atlas de piel original de esta muestra tenía la ropa pintada encima, así que
  se sustituye por una textura de piel lisa `assets/textures/vroid/body_base_skin.png`;
- en Anime 3D esa piel usa un shader Principled que recibe luz 3D real; en Comic
  3D se mantiene el acabado plano;
- el cuerpo queda como maniquí anime liso, sin ropa ni accesorios; no tiene
  detalle anatómico explícito (ni pezones ni genitales).

Renders base: `docs/media/3d/anime_shape1.png`, `docs/media/3d/comic_shape1.png`.
Escenas: `assets/blender/vrm_anime_shape1.blend`, `assets/blender/vrm_comic_shape1.blend`.

En la app, al entrar en Anime 3D o Comic 3D se ve la base sin ropa. El botón
**Vestir con el look original** cambia a la versión vestida y **Volver a la base
sin ropa** regresa al maniquí. El look vestido sigue en `docs/media/3d/anime_b.png`
y `comic_b.png`.

### Diferencia con el ejemplo realista

La base realista MPFB sí tiene anatomía con volumen, pezones y texturas de piel
detalladas. La base VRM es una malla anime lisa tipo maniquí; cumple el papel de
base para vestir, pero no replica el detalle anatómico del ejemplo realista.


## Detalle anatómico del torso y tipos de cuerpo

La base VRM no tenía relieve en el pecho. Se añadieron **areolas y pezones como
geometría 3D real** (pequeñas cúpulas aplanadas orientadas por la normal de la
superficie), colocadas en el punto de máximo relieve de cada pecho mediante
ray casting, no como textura pegada. Usan material de piel rosado oscuro en
Anime y emisión plana en Comic. La base sigue siendo un maniquí liso: no se
añadieron genitales ni otros detalles anatómicos explícitos.

### Curvas: Base 1x, 2x, 4x, 6x

`tools/blender_vrm_render.py --shape 0..3` deforma la malla Body antes de posar:

- senos: empuje frontal (+Y) con peso gaussiano en cada pecho;
- cintura: estrechamiento radial alrededor de la columna;
- caderas: ensanchamiento lateral y volumen frontal/trasero.

El índice de curva es **1x (actual), 2x, 4x y 6x**. El nivel 6x aplica cinco
unidades de deformación extra sobre 1x: es seis veces el índice del cuerpo
actual. Números orientativos actuales: el pecho llega a y≈0,145 (vs 0,118 en Base 1x) y crece radialmente en ancho y altura;
la cintura se estrecha y la cadera y las piernas se ensanchan de forma visible.
El primer incremento (1x→2x) ya aplica una unidad completa de cada deformación,
para que el cambio se note en cada nivel. Es una deformación
procedural suave de la malla; no hay simulación de prendas sobre las nuevas
formas.

Renders de las cuatro formas: `docs/media/3d/anime_shapes.png` y
`docs/media/3d/comic_shapes.png`. En la app se eligen con **Base 1x / Curvas 2x
/ Curvas 4x / Curvas 6x** cuando el estilo es Anime 3D o Comic 3D. El botón de
vestir solo aplica al cuerpo Base 1x; en las demás formas indica "Vestir con la
base 1x" y lleva a esa versión vestida. Las demás formas están sin ropa porque
el outfit original no está reajustado a sus nuevas medidas.

Escenas: `assets/blender/vrm_anime_shape1..4.blend` y
`assets/blender/vrm_comic_shape1..4.blend` (texturas empaquetadas).


### Ajuste 2026-12-20

Se ampliaron las unidades de deformación para que cada paso se note:
pecho +0,032 m por unidad, cintura 4,4 % por unidad, cadera 3,4 % lateral y
2,6 % de profundidad por unidad, y nuevo volumen de piernas 3 % por unidad.
Las etiquetas de las proporciones realistas se corrigieron a **Esbelta, Natural,
Curva y Muy Curva** (antes decían "Anime ..." por herencia del render anterior);
el título de sección ahora dice **PROPORCIÓN REALISTA**.


## Cintura editable (independiente de las curvas)

La cintura ya no depende solo del nivel de curvas: en Anime 3D y Comic 3D hay
una fila **Cintura normal / Cintura fina / Cintura muy fina / Cintura extrema**.
La reducción adicional, con peso gaussiano alrededor de la cintura (z≈1,02),
es 12 %, 22 % y 32 % respectivamente, sumada a la que ya aporta la forma de
curvas. En la combinación Curvas 6x + Cintura extrema la cintura queda realmente
muy estrecha, como se pidió.

- Comando: `blender_vrm_render.py --undressed --shape 0..3 --waist 0..3`.
- Combinaciones: 4 formas × 4 cinturas × 2 estilos = 32 renders.
- La cintura solo aplica a los renders VRM (Anime/Comic 3D); la modelo realista
  tiene sus propios sliders de cintura/cadera/senos.
- El botón de vestir se desactiva en formas/cinturas personalizadas: lleva a la
  base 1x vestida; el resto de combinaciones están sin ropa.
- Renders: `docs/media/3d/anime_shape{1..4}_waist{2..4}.png` y sus equivalentes
  Comic; la comparación de la misma forma 1x con las cuatro cinturas está en
  `docs/media/3d/anime_waist.png`.


## Ajuste de cadera y glúteos (redondeo y volumen posterior)

Se cambió la deformación de la cadera para que el contorno sea más redondeado:

- la gaussiana de cadera es más ancha (σ 0,088 en vez de 0,065), evitando el
  escalón brusco entre cintura y cadera;
- el ensanchamiento lateral usa 3,2 % por unidad de curva y el frontal/trasero
  1,8 %;
- **glúteos:** en la parte posterior (y<0) se añade un escalado suave del eje Y
  del 3,0 % por unidad con gaussiana centrada en z≈0,848, más 0,7 % de apertura
  lateral. La superficie crece de forma proporcional sin pliegues ni cortes.

Vista lateral diagnóstica de la forma 6x (sin pelo para ver el perfil):
`docs/media/3d/anime_shape4_side.png`; el pliegue y el volumen glúteo se ven
redondeados. Los renders de frente actualizados están en `anime_shapes.png` y
`comic_shapes.png`. Las 24 combinaciones con cintura personalizada se
regeneraron con este ajuste.


### Nuevo aumento de senos para todos los niveles

Todos los niveles, incluido **Base 1x**, reciben ahora volumen mamario:
proyección frontal, apertura lateral y altura alrededor del centro de cada mama
(`amp = 0,055 + (mult-1)×0,032`). La Base 1x pasa de y=0,110 a y=0,160; Curvas
6x llega a y≈0,310. Se evita empujar la línea central del esternón. Se
regeneraron las 32 imágenes VRM (4 formas × 4 cinturas × 2 estilos). El pecho
extremo forma una sombra de escote más marcada; si se quiere un resultado más
natural, se puede reducir el factor lateral de 0,34 o la amplitud de 0,032.


### Senos redondos finales y musculatura sutil

- **Senos:** se eliminó el empuje frontal aditivo que los volvía puntiagudos.
  Ahora se infla la mama radialmente alrededor de un ancla en la pared torácica
  (`sf = 1 + amp×3×peso`), escalando por igual X, Y y Z. Así crece el volumen y
  la proyección mantiene la forma redondeada. Base 1x ya incluye aumento; el
  factor crece de 0,055 a 0,183 en Curvas 6x. Valores: borde del pezón en
  y≈0,118 (Base 1x) y y≈0,145 (Curvas 6x).
- **Músculos:** relieves 3D suaves hechos SOLO con desplazamiento real de la malla:
  rectus abdominal, línea alba, oblicuos, cuádriceps, gemelos, deltoides,
  bíceps y antebrazo. Se eliminó el sombreado `MuscleShade` en vertex color: no
  se pinta nada sobre el personaje. Comic conserva su look plano.
- Se regeneraron las 32 combinaciones VRM. La luz de estudio tiene mayor
  contraste direccional para que se lean los relieves.


### Ajuste final de pezones, glúteos y transición cadera-muslo

- **Pezones:** la areola ya no se coloca en el pico máximo de proyección por
  separado. Se localiza el centro del monte frontal (promedio de los puntos con
  y dentro de 15 mm del máximo), se baja 2,5 mm y se proyecta sobre la superficie
  con ray casting; areola reducida a 16,5 mm y orientada por la normal.
- **Músculos:** sombreado por color eliminado; solo geometría 3D desplazada
  (factor de relieve 4× sobre los desplazamientos base).
- **Glúteos:** el escalado posterior pasó de 3 % a 6 % por unidad de curva y la
  apertura lateral trasera de 0,7 % a 1,8 %.
- **Transición superior cadera→muslo:** gaussiana de cadera más ancha (σ=0,106),
  volumen de piernas con σ=0,24 centrado en z=0,73 y factor 3,4 % por unidad;
  esto redondea el contorno frontal entre cadera y muslo.
- Se regeneraron de nuevo las 32 imágenes VRM y las 8 escenas de curvas base.


### Ajuste ovalado final (senos, glúteos y areola)

- **Senos ovalados:** el escalado alrededor de la pared torácica crece ahora en
  los tres ejes con factores distintos: X 4,8×amp, Z 2,8×amp y Y 2,2×amp
  (amp = 0,055 + (mult-1)×0,032). Crecen a lo ancho y a lo alto, no solo hacia
  delante; el volumen se ve más ovalado y lleno. Base 1x ya gana volumen.
- **Glúteos en volumen completo:** se escalan X, Z e Y alrededor de cada glúteo
  (ancla z=0,843, x=±0,060), con factor base 0,030 + (mult-1)×0,045. Base 1x ya
  tiene glúteos más redondos; 6x escala unas 4,2 veces más que antes.
- **Areola:** reducida de radio 16,5 mm a **10,5 mm**; pezón de 5,8 mm a 3,8 mm
  de radio y menos elevación. Se recoloca por centro del monte frontal y ligero
  descenso de 2,5 mm con ray casting.
- Se regeneraron las 32 imágenes VRM y las 8 escenas de curvas base.
- Vista de detalle: `docs/media/3d/anime_shape4_bust.png`; perfil:
  `docs/media/3d/anime_shape4_side.png`.

Pendiente: replicar en Realista 3D la misma rejilla de formas/cinturas y base
sin ropa; su modelo MPFB conserva sus 4 variantes y sliders propios por ahora.


### Rango nuevo: 6x (mínimo) → 12x y posición de pezones

- La **base ya fue retirada** del selector VRM: el mínimo ahora es el antiguo
  Curvas 6x. Se generaron nuevos niveles **Curvas 8x, 10x y 12x** (factor de
  deformación 6, 8, 10 y 12 respecto al cuerpo original de VRM). El máximo de
  12x es el límite práctico antes de que brazos, caderas y pechos se compenetren.
- Se probó también el literal **36x (6× sobre el antiguo 6x)**: la malla colapsa
  en pechos y glúteos gigantes que atraviesan brazos y piernas. Se descartó por
  calidad; para un 36x real haría falta una malla/topología nueva esculpida para
  esas proporciones, no seguir escalando la malla base.
- **Pezones:** se desplazan 7,5 mm hacia fuera del centro del monte frontal
  (y 1,5 mm hacia abajo); se recalcula el punto por ray casting. Areola 10,5 mm.
- Se regeneraron las 32 imágenes VRM (4 curvas 6x–12x × 4 cinturas × 2 estilos).


### Ajuste final: caída, piernas y brazos

- **Senos más grandes que el resto:** amp = 0,070 + (mult-1)×0,050; escalado
  X 5,2×amp, Y 2,4×amp, Z 3,1×amp. Crecen también hacia la mitad del pecho: la
  máscara X empieza casi en el esternón (abs(x)>0,006). Añadida **caída natural**
  por desplazamiento hacia abajo, con más peso en el polo inferior
  (`drop = amp×wb×(0,030+0,045×loww)`), formando una gota suave en vez de esferas
  altas. El pezón sigue el nuevo punto, desplazado 7,5 mm hacia fuera y 1,5 mm
  hacia abajo.
- **Muslos y pantorrillas:** el grosor crece con las curvas de forma separada:
  muslo +5,0 % por unidad (σ z=0,105, centro 0,755) y pantorrilla +6,0 % por
  unidad (σ 0,070, centro 0,455), escalando alrededor del eje de cada pierna.
- **Brazos:** ángulo de bajada adaptativo: 68° en 6x, 62,8° en 8x, 57,6° en 10x
  y 52,4° en 12x. Así los brazos se abren más cuando la cadera crece y dejan de
  chocar con ella.
- Se regeneraron las 32 imágenes y las 8 escenas de curvas base.


### Referencias de anime y piernas en volumen

Para adaptar senos grandes se revisaron guías de dibujo: las mamas grandes se
asientan más abajo y hacia los lados, el peso se concentra en el polo inferior y
la zona superior queda estirada; el pezón va algo lateral, no muerto en el
centro. Fuentes: Proko (How to Draw Breasts – Form & Motion), Anime Art Magazine
(Tips for drawing women: breasts Part 1 y 2) y CLIP STUDIO TIPS (丰满型人物解剖学).

Aplicado: amp más alto (0,070 + (mult-1)×0,050), apertura X 5,2×, Z 3,1×, Y 2,4×,
aumento hacia el centro del pecho y caída por polo inferior.

Piernas: muslo y pantorrilla ahora crecen en **ancho y profundidad**, no solo
en X: muslo X 4,8 % / Y 7,8 % por unidad; pantorrilla X 5,8 % / Y 10,5 % por
unidad, con masa extra en cuádriceps delante, isquiotibiales y gemelos detrás.
Se impone una separación mínima de 12 mm al centro para que las piernas no se
crucen en las curvas máximas.


### Cintura independiente real y piernas simétricas

- **Cintura:** ya no se estrecha con las curvas. El único responsable es el
  control independiente `--waist`: Normal 0 %, Fina 14 %, Muy fina 26 %,
  Extrema 40 % de reducción radial. Se regeneraron también las comparativas de
  cintura (`anime_waist.png`) con la misma forma 6x.
- **Piernas:** ensanchado simétrico alrededor del eje de cada pierna: muslo X
  6,0 % / Y 5,5 % por unidad; pantorrilla X 7,0 % / Y 7,5 % por unidad. Se
  elimina el sesgo sólo-exterior que torcía las rodillas. Además las piernas se
  separan progresivamente (1,5 mm/unidad en muslo, 2,2 mm/unidad en pantorrilla)
  para dejar espacio a la musculatura, con separación mínima de 15 mm.
- **Costillas e ingles:** se añadieron relieves de geometría más amplios:
  tres arcos costales por lado con crestas y surcos, y un surco inguinal en V con
  relieve por encima. Nada de color pintado; todo es desplazamiento de malla.
  Detalle: `docs/media/3d/anime_shape2_relief.png`.


### Corrección anatómica de piernas (referencias de músculos)

Se revisaron referencias de músculos de pierna (Burne Hogarth, Dynamic Anatomy:
silueta de pierna frontal como B alargada, vastus externus/internus, masa del
cuádriceps delante y bolsa del gemelo detrás; guías de dibujo de pierna:
muslo cilíndrico, rodilla como bloque articular compacto, pantorrilla que se
afila hacia el tobillo). El error era colocar el bulto de la pantorrilla en
z=0,455, por encima de la rodilla real.

Ahora se usan las posiciones reales del esqueleto VRM: cadera z=0,843,
**rodilla z=0,501**, tobillo z=0,118. Masas:
- muslo/cuádriceps en z≈0,655 (σ 0,095);
- pantorrilla/gemelo en z≈0,355 (σ 0,060), por debajo de la rodilla;
- bloque de rodilla compacto en z≈0,501 (σ 0,038).

El ensanchado es simétrico en X/Y, con masa anterior de cuádriceps y posterior
de isquios/gemelos. Se mantiene la separación progresiva de piernas para dar
espacio al músculo. Detalle: `docs/media/3d/anime_shape2_legs.png`.


### Polo inferior y pezones finales

- **Crecimiento asimétrico por polo:** el factor de aumento depende de la altura
  relativa al centro de la mama: polo superior ×0,38, centro ×1,0, polo inferior
  ×1,58. La parte de arriba queda estirada y crece mucho menos; la de abajo se
  llena y cae. Se suma caída extra con peso inferior.
- **Pezones:** se toma el centro del monte frontal, se desplaza 11,5 mm hacia
  fuera y 12 mm hacia abajo, y se proyecta sobre la nueva superficie por ray
  casting; areola de 10,5 mm de radio. Antes el desplazamiento era 7,5/1,5 mm,
  que resultaba demasiado centrado y alto en senos grandes.
- Se regeneraron las 32 imágenes VRM y las 8 escenas de curvas base.


### Campo continuo para tren inferior (sin deformaciones aisladas)

El problema era acumular gaussianas independientes por glúteo, cadera, muslo y
pantorrilla: creaban bultos y quiebres. Ahora hay **un solo campo aditivo suave**
sobre todo el miembro inferior (z 0,08–1,02):

- pesos de cadera, muslo y pantorrilla por `smoothstep` con solapamiento amplio;
- escalado alrededor del eje del cuerpo: al crecer, las piernas se abren solas y
  no se cruzan; no hay desplazamientos locales de centros de músculo;
- X crece con pesos 0,030 cadera / 0,052 muslo / 0,065 pantorrilla por unidad;
  Y crece más en la espalda (glúteos/isquios/gemelos) mediante `backw`;
- el bloque de torso alto (cintura z≈1,02) queda fuera del campo: la cintura
  sigue siendo independiente.

**Costillas:** se eliminaron los arcos geométricos que se veían raros. Las
líneas de las ingles se mantienen como surco de malla discreto.

**Senos y pezones:** el ancla X de la mama pasó de 0,050 a 0,035. El pezón se
recoloca sobre la superficie en el centro del monte, con desplazamiento de
11,5 mm afuera y 12 mm abajo: al crecer la mama, el pezón se mueve con ella.
En la práctica: 8x → x≈±0,100; 12x → x≈±0,120 (medido por ray casting). El polo
superior crece ×0,38, el centro ×1,0 y el inferior ×1,58.


### Silueta limpia: se eliminan picos y hueco forzado

Las iteraciones anteriores de curvas acumularon artefactos (picos de cadera y
pantorrilla, hueco entre piernas, costillas falsas). Corrección final:

- **Sin costillas geométricas ni surcos inguinales añadidos**: se eliminaron del
  render. El torso vuelve a la superficie limpia del personaje.
- **Sin abrir las piernas**: se eliminó el desplazamiento hacia fuera. Las
  piernas se escalan alrededor de su propio eje (cx=±0,050) y conservan su
  postura; ya no se fuerza ningún hueco.
- **Piernas en ventanas suaves**: muslo con `smoothstep` z≈0,56–0,70 y
  pantorrilla z≈0,25–0,38; se usan factores reducidos (X 3,7 %/5,0 %, Y 3,8 %/
  5,8 %) y una compresión `dlow = 8·tanh(delta/8)` en cadera/piernas para que
  los niveles 10x/12x no formen picos. Las proporciones crecen, pero la silueta
  queda continua.
- **Cadera/glúteos**: una gaussiana amplia sobre la pelvis (σ=0,105) sin centros
  por glúteo; la espalda crece más que el frente.
- **Senos/pezones**: se mantiene el polo inferior ×1,58 frente al superior ×0,38,
  ancla X=0,035 y pezón recolocado por ray casting (11,5 mm fuera, 12 mm abajo).
  Así el pezón se mueve con el tamaño.
- Se regeneraron las 32 combinaciones VRM. La hoja `anime_shapes.png` muestra la
  silueta limpia resultante.


### Corrección por zonas marcadas (caderas, pantorrilla interna, torso)

- **Torso:** el bloque de relieves musculares por desplazamiento (abdomen,
  oblicuos, ingles, brazos y piernas) quedó **desactivado** (`ms=0`). Esos bultos
  eran los que sobresalían del torso como "costillas por fuera". No hay ningún
  relieve añadido al torso ahora.
- **Pico de cadera:** la ventana del muslo se bajó al tercio medio (activa
  z≈0,53–0,71, se apaga antes de 0,765) para que no se solape con la gaussiana
  ancha de cadera/glúteos. La cadera vuelve a una curva continua.
- **Pantorrilla interna:** el límite que impedía acercar la pierna al centro
  bajó de 12 mm a 6 mm; ahora el tensor crece por dentro y por fuera, no solo
  por fuera.
- **Pezones y senos:** sin cambios en esta pasada; siguen el ancla X=0,035 y el
  recolocado por ray casting.


### Curva continua de cadera y surco inguinal esculpido

- **Defecto de continuidad (marcas rojas):** se eliminó la ventana de muslo
  separada. Cadera y muslo comparten ahora **una única gaussiana ancha**
  (centro z=0,842, σ=0,165): X crece con 0,042·dlow, Y con (0,010+0,038·backw)·dlow.
  Al no existir dos campos sumándose, la línea exterior es continua.
- **Picos internos de rodilla (azul):** la pantorrilla usa una sola gaussiana
  centrada en z=0,340 (σ=0,070), con X 0,040·dlow e Y 0,052·dlow; se reduce el
  ensanchado respecto al intento anterior y se conserva un mínimo central de
  8 mm. La curva interior ya no se cruza ni forma punta.
- **Ingles (verde):** se esculpió de nuevo un surco en V en la malla, ahora como
  bloque propio (no depende del bloque muscular desactivado): la línea
  z=0,800+0,93·(ax−0,012) se hunde 38 mm en Y en su centro suave (σ z=0,016),
  con un labio superior de 6 mm. Es geometría desplazada, no pintura.


### Un solo monte mamario (sin doble seno)

El "segundo bulto" era el tórax situado por debajo del pliegue mamario original:
la gaussiana y el factor de polo inferior también lo inflaban, y el pliegue
original lo separaba visualmente. Corrección:

- el peso del seno incluye una máscara de pliegue: `wb *= ss01((z−1,048)/0,028)`;
  por debajo de z≈1,048 el tórax no se deforma;
- gaussiana Z más contenida (σ=0,075), X σ=0,058;
- polo superior ×0,40, centro ×1,0, inferior ×1,55; Z 3,0× y caída
  `.020+.050·loww`; se mantiene un solo monte que cae, sin lóbulo inferior;
- el pezón se recoloca por ray casting sobre la superficie resultante.


### Regreso a la forma de cadera de referencia, muslos parejos y busto de un solo monte

- **Cadera:** se recuperó la forma de `vrm_finaltest6.png`: gaussiana de cadera
  (z=0,855, σ=0,106) más campo glúteo posterior redondo (wbg z=0,843, x=±0,060,
  y<0). Multiplicadores aumentados para el tamaño actual: cadera X/Y
  0,040/0,022·dlow; glúteo gamp=0,040+0,052·dlow. dlow=8·tanh(delta/8).
- **Muslos:** grosor GENERAL con ventana ancha en meseta (tw activa z≈0,53–0,80)
  y escalado simétrico alrededor del eje de cada pierna: X +2,6 %·dlow,
  Y +2,1 %·dlow. No hay un bulto localizado. La pantorrilla conserva su gaussiana
  suave en z=0,340.
- **Músculos de pierna:** relieve geométrico ligero (2–3 mm) en cuádriceps
  (recto, vasto externo, vasto interno), tibial, isquios y dos cabezas del
  gemelo. No se añadió nada al torso.
- **Senos, definitivo:** se eliminó el factor de polo y la caída variable. Ahora
  se escala radialmente la mama original como un solo monte convexo (X 5,0×,
  Y 2,4×, Z 2,8× de amp·wb) con una traslación constante hacia abajo de
  0,052·amp·wb. La máscara de pliegue `ss01((z−1,048)/0,028)` impide deformar
  el tórax inferior. No hay lóbulo ni bulto debajo. Areola recolocada por ray
  casting.


### Ingles: V sutil trazada de ASIS a pubis

Se rehízo el surco para que siga las líneas verdes de la referencia y no sea una
incisión profunda: recta en la malla de x=0,070,z=0,860 (ASIS) a x=0,012,z=0,805
(pubis), `zline=0,805+0,948·(ax−0,012)`, activa ax 0,010–0,078. Profundidad
máxima 20 mm en Y con caída gaussiana σz=0,013 y un labio superior suave de 4 mm.
Antes tenía 38 mm y llegaba solo hasta x=0,060: demasiado marcada y corta.


### Bulto de cadera fuera y pliegue mamario suavizado

- **Bulto de cadera:** la ventana de muslo se limitó a z≈0,555–0,630, apagándose
  por completo en z=0,70, lejos del campo de cadera/glúteo. Los muslos siguen
  ganando grosor de forma pareja; la cadera queda lisa.
- **Bajo el seno:** se mantiene un solo monte original escalado radialmente con
  caída constante, sin segundo lóbulo. El labio del borde del pliegue se suaviza
  con Laplacian local: 4 iteraciones, λ=0,38 sobre ~110 vértices de la zona
  z 1,005–1,105. El borde se funde con el tórax. No se añade nada debajo.
- Hojas finales: `anime_shapes_final.png`, `comic_shapes_final.png`; detalles:
  `anime_shape2_bust_final.png`, `anime_shape2_legs_final.png`.


### Revisión final: contorno mamario sin escalón y piernas más llenas

- **Senos:** se eliminó el escalón de raíz. Ya no se escala la altura de la mama ni
  se traslada hacia abajo: el crecimiento es sobre todo en X 5,0× y profundidad
  Y 2,4×, con solo 1,15× en Z. El contorno inferior original permanece unido al
  tórax, por lo que no hay labio ni bulto debajo. El suavizado local del pliegue
  se conserva (90 vértices). El pezón sigue recolocado por ray casting.
- **Cadera:** se redujo la expansión lateral radial del glúteo de 2,0× a 0,8× y
  la cadera pasó a 0,046·dlow de gaussiana ancha. El volumen posterior se conserva
  con Y/Z del glúteo; se elimina el pico que salía hacia un lado.
- **Muslos:** ventana amplia z≈0,55–0,66 que se apaga en 0,76, antes del campo de
  cadera; amplitud aumentada a X 0,042·dlow / Y 0,036·dlow. Pantorrilla X
  0,048·dlow / Y 0,060·dlow. Las piernas ganan grosor general, no solo un punto.
- Hojas de esta revisión: `anime_shapes_v3.png`, `anime_shape2_bust_v3.png`,
  `anime_shape2_legs_v3.png`.


### v4: caída por escala vertical, muslos completos y relieve muscular activo

- **Caída del seno:** se restaura el crecimiento hacia abajo sin traslación que
  despegue el borde: Z 1,48×amp·wb (frente a 1,15), sin mover el contorno inferior.
  El pliegue se mantiene suavizado y sin segundo lóbulo.
- **Muslos proporcionales:** la ventana de grosor abarca todo el muslo
  (z≈0,55–0,76, apagada a 0,86) con X 0,050·dlow e Y 0,042·dlow; pantorrillas
  X 0,048·dlow, Y 0,060·dlow. Crecen con la escala de curvas.
- **Músculos de pierna visibles:** el bloque dedicado se había perdido; está
  repuesto y ACTIVO (`LEG_MUSCLE_RELIEF_APPLIED`). Geometría de 8–16 mm en recto
  femoral, vasto externo/interno, tibial, isquios y cabezas del gemelo, con
  desplazamiento lateral para marcar contorno y surcos suaves entre grupos.
- **Ingles:** el surco V sutil se mantiene (30 mm, σ 0,014, labio 5,5 mm).


### v5: caída de referencia (2026-12-21)

En la referencia se observa: polo superior largo y estirado desde la clavícula,
polo inferior lleno que baja y se redondea por gravedad, surco de unión suave
con el tórax y mayor peso en la mitad inferior. Aplicado al modelo:

- ancla vertical subida a z=1,148 para que el alargamiento se note más abajo;
- escala vertical Z = 2,35×amp·wb (antes 1,48), sin traslación hacia abajo;
- transición inferior amplia `ss01((z−0,985)/0,085)` en vez del corte estrecho:
  el tórax participa del descenso de forma gradual, sin labio ni segundo bulto;
- a 8x el pezón baja de z≈1,111 a z≈1,088 y queda en x≈±0,100; conserva la
  areola pequeña y se recoloca por ray casting;
- se mantiene el suavizado local del pliegue. La prueba con Z=2,65 volvía a crear
  un pliegue inferior doble y fue descartada.
