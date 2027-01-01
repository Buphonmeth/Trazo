# Arquitectura de Trazo

## Capas

```
main_win32.c   ventana, DPI, bucle, StretchDIBits
      │
app.c          estado, layout, navegación, exportación
      │
screens_*.c    estudio, galería, foto, método, lección, acerca, ficha
      │
widgets.c      deslizadores, rejillas, muestras, pestañas
ui.c           formas, texto, imágenes, scissor
      │
figure.c       personaje por capas + láminas
photo.c        esqueleto, medida de pose, color y prenda
image.c        RGBA, BMP, reducción de escala
ink.c          pluma de grosor variable, hachura, trama
      │
gfx_soft.c     triángulos → BGRA
font.c         atlas binario Noto Sans
```

`char.c` no dibuja: describe. `figure.c` no guarda estado: reconstruye.
`photo.c` no adivina: mide sobre los puntos que coloca el usuario.

## Modelo de personaje

`CharSpec` contiene ~30 parámetros: canon, complexión, cinco modificadores de
silueta, pose, nueve rasgos de rostro, pelo, ropa, paleta y tres modos de
acabado. `char_validate` los acota; `char_save` los escribe como `clave=valor`
para que el archivo sea legible y tolerante a versiones nuevas.

Los seis presets (`char_apply_style`) son **puntos de partida metodológicos**:
canon, proporción, entintado y valor. No son «personajes de autor».

## Geometría de la figura

`fig_build` calcula un esqueleto en unidades de cabeza:

```
barbilla   1.00 hh     hombro  1.30 hh
pecho      1.85 hh     cintura 2.55 hh
cadera     3.30 hh     entrepierna 0.50 H
rodilla    entrepierna + 55 % del resto
tobillo    0.95 H
```

Los anchos se derivan de `hh` con multiplicadores por complexión y tipo de
cuerpo. La silueta del torso es un perfil de semiancho `hw_at(y)`; se rellena
por bandas horizontales, lo que evita los artefactos del abanico poligonal en
formas cóncavas.

Los miembros usan `limb_shape`: doce tramos con grosor cuadrático, un
abultamiento muscular y sombra lateral. Es la diferencia entre un brazo y un
tubo.

## Orden de dibujo

```
papel y fondo
sombra de apoyo
piernas y ropa inferior
pelo trasero
torso
pelvis
falda / faldones
prenda superior
brazos y manos
extras (hombreras, brazales)
cuello
cabeza
cara
flequillo
capas de construcción
marco
```

El pelo trasero va antes del torso para quedar detrás; el cuello va después
para tapar la nuca. La falda va después del torso para cubrir la cintura.

## Entintado

`ink.c` construye cada trazo como una cadena de cuadriláteros con extremos
redondeados y grosor variable. `ink_curve` remuestrea con Catmull-Rom. El
grosor base es `hh · 0.023` y se multiplica por 1,55 en «pesado» y 0,95 en
«áspero».

La trama (`ink_halftone`) rellena un polígono con puntos en filas alternas;
la hachura recorta líneas paralelas a un rectángulo.

## UI

`ui.c` mide en dp y multiplica por `Ui::dens` al emitir vértices. El búfer de
vértices se vuelca al llenarse o al llamar `ui_flush()`. **Es obligatorio
volcar antes de cambiar el scissor**: los triángulos se rasterizan al volcarse y,
si quedan pendientes, se recortarían con el rectángulo nuevo. Ese detalle
provocó que el pelo no apareciera en los retratos hasta corregirlo.

## Prendas base y estilos

`CharSpec` incluye `base` (BASE_1800…BASE_MODERN) y `base_only`. Cuando
`base_only` está activo, `figure_draw` sustituye el vestuario por
`draw_base()`: medias, drawers, slip, corsé, sujetador, faja y pies, todos
opacos. La función usa la misma geometría (`band`, `limb_shape`, `base_skirt`)
para que la prenda siga el cuerpo; no hay imágenes ni transparencias.

Los **presets de silueta** (`char_apply_silhouette`) ajustan complexión,
hombros, cintura, cadera y pecho sin tocar estilo, rostro ni ropa.
`figure_proportions` calcula hombro/cadera, cintura/cadera y pierna/torso con
las mismas fórmulas de anchura que el dibujo, de modo que el inspector y la
figura no se contradicen.

`char_apply_figure` aplica una variante femenina, masculina o neutra al estilo
actual: cambia cuerpo, anchuras y mandíbula, pero conserva tinta, valor, canon
y paleta. No hay imágenes de Midjourney ni de terceros: todo es geometría.

`char_variant` recorre la matriz de diversidad con índices deterministas
(estilo, figura, piel, fisionomía, pelo, prenda, paleta y silueta) y alimenta
la pantalla **Variedad**, que muestra doce combinaciones por serie sin repetir
la misma ficha. El modelo guarda 8 tonos de piel, 12 fisionomías, 6 ojos, 5
narices, labios y pómulos; la ropa llega a 12 prendas y 12 paletas.

`photo_save_measures` añade una fila CSV con las proporciones medidas; no
copia la imagen.

`photo_auto_joints` estima el esqueleto midiendo la silueta por filas: separa
la figura del fondo con el color de los bordes, busca cabeza, hombros, cintura,
cadera y tobillos y deja el ajuste manual como corrección. `photo_save_pose`
guarda la pose en `poses.txt`; el estudio la recupera como «Poses de foto».

La pantalla Foto dibuja además el **esquema Brunet**: azul para torso, pelvis y
pies; rojo para columna y articulaciones; verde para brazos y piernas; amarillo
para la cabeza Loomis. Es una capa de lectura, no una imagen externa.

`photo_train_library` recorre una carpeta (por defecto
`refs_privadas\imagenes`), detecta la silueta de cada foto, promedia pose y
volúmenes en cabezas y guarda **Brunet promedio** en `poses.txt`; además
acumula una fila por lote en `entrenamientos.csv`. Solo se guardan medidas.
`photo_apply_training` vuelca ese perfil en canon y silueta del avatar.

`plat_run_refs_script` lanza en segundo plano
`tools/refs_privadas.py similar --limit 8` desde el módulo Foto; el script
actualiza `refs_privadas` y la app vuelve a leer la carpeta.

`library.c` mantiene las miniaturas, la máscara de selección
(`biblioteca.txt`) y entrena solo con las fotos marcadas mediante
`library_train` y `photo_train_paths`.

Los **9 estilos** son presets de `char.c` que combinan canon, rostro, tinta,
valor, fondo y paleta. `figure_draw` no conoce nombres de autores: solo
parámetros. Las notas metodológicas y las fuentes están en
`docs/REFERENCIAS.md`.

## Referencia fotográfica

`photo.c` guarda una `PhotoRef`: imagen RGBA reducida a 760 px, ruta, 15 puntos
normalizados y un `PhotoAnalysis`. El usuario arrastra los puntos; cada cambio
dispara `photo_analyze`:

1. **Pose**: canon, inclinación de columna, hombros, cadera, brazos, piernas y
   cabeza.
2. **Color**: histograma 32³ del torso, descartando el fondo local de cada fila
   (los bordes de la imagen), y comparación HSV con las seis paletas.
3. **Silueta**: se compara cada píxel con el fondo de su fila; se miden anchos y
   hueco entre piernas en cadera, rodilla y tobillo. De ahí salen prenda larga,
   falda y holgura.

`plat_load_image` decodifica JPG/PNG/BMP con **WIC** en Windows y BMP con
`image_bmp_decode` en el host. La foto nunca se exporta ni se sube.

### Trampa de formato de color

Trazo usa **0xRRGGBBAA** en toda la UI. Al analizar píxeles hay que extraer
R=>>24, G=>>16, B=>>8; tomar el byte bajo como azul mezcla el alfa y arruina la
paleta. El decodificador BMP entrega RGBA (R en el byte 0), así que las
funciones de análisis construyen el color con `r<<24 | g<<16 | b<<8 | 0xFF`.

## Exportación

`export.c` escribe un PNG RGBA con:
- CRC32 propio para los chunks;
- Adler32 propio para zlib;
- deflate en bloques **stored** (sin compresión), suficiente para 1–3 MB.

El framebuffer es BGRA; se convierte a RGBA por filas con filtro 0. El archivo
se escribe con `plat_export_file` junto al ejecutable (en el host, en
`build/export/`).

## Pruebas

`tests/host/test_core.c` cubre el modelo, los presets, el ida y vuelta de
persistencia, las 17 lecciones y la firma del PNG. `--selftest` recorre las
pantallas reales y exporta la ficha sin ventana.
