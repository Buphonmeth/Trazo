# Referencia fotográfica

El módulo **Foto** convierte una imagen de referencia en parámetros de Trazo:
pose, proporción, paleta y prenda. No es un estimador automático de pose ni un
calco: el usuario coloca un esqueleto de 15 puntos y el taller mide sobre él.

## Flujo

1. **Abrir foto** (JPG, PNG o BMP) o **Ejemplo**.
2. Arrastrar las articulaciones hasta el cuerpo:
   cabeza, barbilla, cuello, hombros, codos, muñecas, caderas, rodillas y
   tobillos.
3. Leer el análisis en el panel:
   - canon en cabezas y relación torso/pierna;
   - inclinación de columna, hombros, cadera, brazos y apertura de piernas;
   - paleta de ropa y color dominante;
   - prenda sugerida por silueta.
   El botón **Figura base** superpone un maniquí translúcido (cabeza, torso,
   pelvis y extremidades) para leer el cuerpo aunque la ropa lo tape.
4. Ajustar prenda y paleta si la sugerencia no convence.
5. **Aplicar**: el personaje del estudio recibe pose, canon, piel, paleta y
   prenda. La ficha PNG sale con esa referencia.

## Qué mide

- **Canon**: alto desde la coronilla hasta el tobillo dividido por la altura de
  la cabeza (dos veces la distancia cabeza–barbilla).
- **Inclinación**: desplazamiento horizontal del centro de hombros respecto al
  de cadera, normalizado por el torso.
- **Hombros y cadera**: ángulo de la línea entre los dos puntos.
- **Brazos**: ángulo del hombro a la muñeca respecto a la vertical, con signo
  por lado.
- **Piernas**: separación de tobillos respecto al ancho de cadera.
- **Cabeza**: inclinación del eje cabeza–barbilla.
- **Color**: cuantización del torso (histograma 32³, sin el fondo local) y
  comparación de matiz, saturación y valor con las seis paletas.
- **Prenda**: silueta del torso a la rodilla y al tobillo. Si no hay hueco entre
  piernas, la prenda es larga; si el bajo se abre, falda/vestido; si el torso es
  ancho, sudadera; si es estrecho y azul, traje. La confianza se muestra siempre.

## Detección automática

**Detectar la pose automáticamente** separa la figura del fondo con el color de
los bordes de cada fila y mide el perfil de anchuras: cabeza, hombros, cintura,
cadera, entrepierna, rodillas y tobillos. No depende del origen de la foto ni
de un modelo externo; si no encuentra una figura vertical clara, conserva el
esqueleto anterior. Después puedes corregir cualquier punto arrastrándolo.

## Esquema de volumen (método Brunet)

El chip **Esquema de volumen** superpone la lectura de Marc Brunet:

- **azul**: caja del torso, caja de la cadera y pies;
- **rojo**: columna y articulaciones;
- **verde**: volumen de brazos y piernas;
- **amarillo**: cabeza Loomis con círculo, cruz y mandíbula.

Sirve para entender el escorzo y el peso antes de aplicar la pose al personaje.
**Guardar la pose en la biblioteca** añade la medición a `poses.txt`; las poses
guardadas aparecen en **Cuerpo → Poses de foto** y se pueden reutilizar.

## Qué no hace

- **No adivina** articulaciones ocultas: si el brazo está detrás del cuerpo, el
  usuario coloca el codo donde cree que está.
- **No separa la ropa de la piel** con segmentación semántica: mide color y
  silueta. La prenda es una sugerencia editable.
- **No calca**: no hay superposición del dibujo sobre la foto ni exportación de
  la imagen como personaje. La foto es una medida, no un resultado.
- **No sube nada**: todo el análisis ocurre en el equipo.
- **No usa fotos de ropa interior**: la capa base del estudio es geometría
  original, opaca y no explícita.

## Del análisis a la figura base

Cuando la ropa tapa la cadera o la cintura, el análisis de silueta pierde
precisión. Para eso están las dos ayudas:

1. **Figura base en la foto**: maniquí translúcido sobre la imagen para situar
   el cuerpo debajo de la prenda.
2. **Base de estudio en el taller**: en Ropa se elige una prenda histórica
   (1800–actual) y se compara la pose aplicada con la caída de la ropa.

Ambas son referencias de construcción, no contenido erótico.

## Biblioteca privada y entrenamiento

El diálogo de apertura parte de:

`C:\Users\Jesus\Documents\deepseek-harness\default-workspace\refs_privadas\imagenes`

Dos botones trabajan con esa carpeta:

- **Cargar foto de la biblioteca**: abre la primera imagen JPG/PNG/BMP y la
  mide con el esqueleto.
- **Entrenar pose y volumen (Brunet)**: recorre hasta 96 fotos, detecta la
  silueta de cada una, aplica cajas/columna/volúmenes y promedia canon, pose,
  hombro/cadera, cintura/cadera y volúmenes de brazos y piernas en cabezas.
  Guarda el resultado como **Brunet promedio** en `poses.txt` (visible en
  Cuerpo → Poses de foto), añade una fila a `entrenamientos.csv` y **aplica el
  modelo al avatar**.
- **Buscar más fotos (script)**: lanza en segundo plano
  `tools/refs_privadas.py similar --limit 8`; al terminar, vuelve a la
  biblioteca para cargar las nuevas.
- **Aplicar modelo aprendido al avatar**: usa las medias para ajustar canon,
  hombro, cintura, cadera, pecho y complexión. El mismo botón está en
  **Cuerpo → Modelo aprendido**.

Solo se guardan medidas; las fotos no se copian ni viajan con la app. El
entrenamiento es local y no necesita red.

## Biblioteca visual

**Ver biblioteca y marcar fotos** abre una rejilla con miniaturas. Cada tarjeta
se marca/desmarca; **Todas**, **Ninguna** y **Entrenar marcadas** eligen el
lote. Al entrenar, las fotos **no marcadas se mueven a
`refs_privadas/descartadas`** y solo las marcadas alimentan el perfil. El
modelo se aplica en dos etapas: cuerpo sobre la capa base (sin ropa) y después
la ropa y paleta originales. **Actualizar** relee la carpeta tras
una descarga del script.

## Script de búsqueda

**Foto → Script de búsqueda** lanza el script con peticiones lentas
(`--delay-min 6 --delay-max 12 --timeout 150 --quiet --opaque`):

- **Ejecutar búsqueda automática**: Google (CSE/HTML), Bing, Openverse, Flickr,
  Met Museum, DuckDuckGo y Wikimedia Commons.
- **Configurar búsqueda y sitios**: pantalla con límite, hilos, esperas,
  timeout, nombres opacos, consola, lista de **sitios** y lista de **tags de
  búsqueda**; se guarda en `busqueda.txt`. Los tags se usan como consultas
  adicionales. La lista tiene barra de desplazamiento y los botones de guardar
  y volver están fijos al pie.
- **Abrir carpeta de fotos**: explorador en `refs_privadas/imagenes`.
- **Actualizar biblioteca**: relee las miniaturas.

El registro queda en `refs_privadas/.cache/run.log` y los archivos usan nombres
con hash cuando se activa `--opaque`.

## Encuadres

No todas las referencias son de cuerpo entero. En **Encuadre** eliges:

- **Cuerpo entero**: canon, torso y piernas.
- **Medio cuerpo**: cabeza, hombros, brazos y cadera.
- **Retrato**: cabeza, cuello y hombros.

En los encuadres parciales los puntos se colocan sobre la persona y se ajustan
a su caja, pero **no cambian el canon** ni la silueta del avatar. El análisis de
pose y ropa sigue funcionando.

## Varias personas

**Detectar personas y puntos (auto)** separa la foto en componentes de primer
plano, descarta ruido y coloca un esqueleto de 15 puntos en cada persona (hasta
4). Cada una recibe una caja **P1…P4**; las no activas muestran sus puntos en
miniatura y se pueden activar con los botones **P1/P2/...**. La persona activa
se dibuja con el esqueleto completo y se puede corregir arrastrando sus puntos.

El análisis, la pose guardada y **Aplicar** usan la persona activa.

### Aprendizaje con correcciones

Después de revisar y arrastrar los puntos:

1. Describe la **cámara y la pose** en el campo de texto.
2. Pulsa **Guardar corrección**.
3. La app guarda solo el esqueleto (automático y corregido), la caja y la
   descripción; **no guarda la foto**.
4. **Reentrenar detector con correcciones** calcula offsets medios por punto y
   los aplica a las próximas detecciones.

Archivos:

- `refs_privadas/correcciones_pose.txt`: muestras revisadas.
- `refs_privadas/modelo_pose.txt`: offsets aprendidos por articulación.

Cuantas más correcciones, más se ajusta el detector a tu cámara y tipo de pose.

## Registro de medidas

El botón **Guardar medidas CSV** añade una fila a `medidas.csv` con nombre,
canon, hombro/cadera, cintura/cadera, pierna/torso, inclinación, brazos,
postura, paleta y prenda. Sirve para comparar varias referencias y construir
rangos por tipo de cuerpo en lugar de copiar una sola persona. La foto no se
copia: solo se guardan los números y la ruta en el metadato.

## Foto de ejemplo

`assets/referencia_demo.bmp` es una silueta de estudio **original**, dibujada
por `tools/gen_reference_demo.py` (PIL): abrigo largo, luz lateral y grano. No
usa imágenes de terceros; sirve para probar el módulo sin conexión.

## Persistencia

Se guardan la ruta y los 15 puntos en `%APPDATA%\Trazo\referencia.txt`; la
imagen se vuelve a leer la próxima vez que se abre la pantalla. Si el archivo
ya no existe, se cae al ejemplo.

## Decodificación

En Windows, JPG/PNG/BMP se leen con **WIC** (`windowscodecs`). El BMP tiene
además un decodificador propio en `image.c` para el host de pruebas y el modo
de ejemplo. Las fotos se reducen a 760 px de lado mayor antes de analizarlas;
el original no se copia ni se modifica.
