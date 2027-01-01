# Avatar Training Suite

> **Copia en GitHub (2027-01-01).** Este repositorio es una copia pública de trabajo con código fuente, herramientas, pruebas y documentación textual. **No incluye** las referencias privadas, imágenes, modelos 3D, binarios ni artefactos de compilación; esos materiales siguen en el equipo local. El estado real y los límites, sin aprobaciones que no existan, están en la [auditoría de partes de la app](docs/AUDITORIA_PARTES_APP_TRAZO.md). T3 sigue **NO APROBADO**, `measurement_fit=false`, R1–R6 no validados y R7 0/368233.

> **Alcance vigente (2026-12-21, 2ª corrección):** esta aplicación es un **generador de personajes editables y vestibles a gusto**, y necesita una **base anatómica femenina completa** como activo base. El relieve, el hull y las marcas de las referencias de la elfa son trabajo activo para completar esa base; no son el personaje final. Hoja de ruta: [`docs/PLAN_PRODUCTO.md`](docs/PLAN_PRODUCTO.md); alcance: [`docs/ALCANCE_PRODUCTO.md`](docs/ALCANCE_PRODUCTO.md). Toda pasada debe declarar capa `BASE_ANATOMICA` o `PRODUCTO` y pasar `tools/check_scope.py`.

> **Regla obligatoria para agentes:** antes de copiar o transferir detalles de
> una referencia visual, leer [`AGENTS.md`](AGENTS.md) y el
> [`protocolo vigente del proyecto`](docs/PROTOCOLO_COPIA_REFERENCIAS.md).
> La referencia es la fuente de verdad: primero se iguala la geometría a su pose
> y después se hornean sus píxeles en UV. No se permiten atajos con morphs,
> zonas recortadas, filtros de color ni detección selectiva de marcas.
> Antes de cualquier pasada se revisan **todas** las referencias del
> [`índice de referencias`](docs/references/INDICE_REFERENCIAS.md); los originales
> se guardan siempre intactos en `docs/references/imagenes/`.

**Taller de creación de personajes para cómic, manga y novela gráfica**,
escrito en **C11** para Windows. Sin frameworks, sin red y sin cuentas: el
personaje se construye con geometría propia y se exporta como ficha PNG.

El motor nace del avatar procedural de [Voz Clara](../voz-clara) (misma
infraestructura de UI y rasterizador) y lo convierte en un taller completo: la
figura ya no es un adorno, es el objeto de trabajo. Se puede descomponer en
**gesto, maniquí, estructura, tinta y color**, que es exactamente el orden en
que se enseña a dibujar.

Incluye además un **módulo de referencia fotográfica**: cargas una foto, colocas
un esqueleto de 15 puntos y el taller mide pose, proporción, paleta y prenda
para aplicarlas al personaje.

---

## Interfaz

Todo se maneja desde **una sola ventana**, al estilo de Blender o Photoshop:

- **Barra de menús**: Archivo, Editar, Ver, Personaje, 2D, 3D y Ayuda. Cada
  menú despliega sus comandos con atajo y marca de estado.
- **Barra de opciones**: áreas de trabajo (Estudio, Foto, 2D, 3D, Galería,
  Método) y acciones rápidas (Azar, Guardar, Ficha PNG).
- **Barra de estado**: personaje activo, pista del área y modo sin red.

El menú se abre con el ratón, con **F10** o con **Alt**. Dentro se navega con
las flechas, **Enter** ejecuta y **Esc** cierra. Los atajos de letra siguen
activos: `R` aleatorio, `P` Pro, `F` Foto, `G` Galería, `M` Método, `Z`/`Y`
deshacer/rehacer y `1`–`5` para las pestañas del inspector.

## Qué incluye

| Área | Detalle |
|---|---|
| **Estudio** | Lienzo con el personaje en vivo e inspector de 5 pestañas: cuerpo, rostro, pelo, ropa y acabado |
| **Proporción** | Canon de 6 a 9 cabezas, complexión, hombros, cintura, cadera, pecho y altura de lienzo |
| **Figura** | Cada uno de los 9 estilos se dibuja en variante femenina, masculina o neutra |
| **Silueta** | 7 presets adultos —natural, curva, atlética, esbelta, robusta, Venus y Ecchi— y lectura de hombro/cadera, cintura/cadera y pierna/torso |
| **Pose** | Biblioteca de 14 poses (acción, baile, pin-up, seducción, reclinada...) y 5 deslizadores de postura |
| **Rostro** | 12 fisionomías, 6 tipos de ojos, 5 narices, cejas, 6 bocas, labios, pómulos y 8 tonos de piel |
| **Cabello** | 8 cortes (corto, melena, coleta, puntas, rizado, moño, undercut, largo) y 6 colores |
| **Vestuario** | 12 prendas (chaqueta, túnica, armadura, abrigo, sudadera, vestido, traje, gi, camisa, chaleco, mono, parka) y 12 paletas |
| **Estilos** | 10 familias: americano, shonen, shojo, novela gráfica, seinen, manga adulto, línea clara, noir, webtoon y hentai |
| **Variedad** | Matriz de 139.345.920 combinaciones, 12 variantes por serie y filtros de figura y piel |
| **Base de estudio** | 6 capas de ropa interior histórica opaca (1800–actual) para leer la anatomía bajo la ropa |
| **Acabado** | 3 pesos de tinta, 4 sistemas de sombra (cel, hachura, trama, plano) y 4 fondos |
| **Capas** | Gesto, maniquí, ejes y regla de cabezas superpuestos al dibujo final |
| **Galería** | Nueve arquetipos dibujados por el mismo motor, listos para editar |
| **Foto** | Biblioteca privada, pose automática, esquema de volumen Brunet, entrenamiento de pose media, figura base, silueta medida y **exportación CSV** |
| **Método** | 18 lecciones con láminas: dibujo, pliegues, indumentaria, volumen de pose y ética |
| **Ficha PNG** | Lámina con el personaje, tres pasadas de construcción y la ficha técnica |
| **Persistencia** | Guardado automático en `%APPDATA%\Trazo\personaje.txt` |

---

## Motor ligero

**2D → Generar avatar** usa por defecto el **motor ligero**: interpreta la
descripción y las etiquetas, ajusta estilo, pelo, ropa, pose, silueta, piel,
expresión y paleta, y dibuja el avatar en **menos de 1 ms** con el motor
procedural. No necesita red, GPU, ComfyUI ni modelo externo. ComfyUI sigue
disponible como opción pesada en el selector de Motor.

![Motor ligero](docs/media/ai_light.png)

Detalle y límites en [`docs/MOTOR_LIGERO.md`](docs/MOTOR_LIGERO.md).

### Motor ONNX (AnimeGANv2)

El selector de Motor incluye **ONNX**: dibuja el avatar procedural y lo
estiliza con AnimeGANv2 Hayao (8,65 MB) usando ONNX Runtime en CPU. Tarda
**1,2–3,1 s** por avatar, sin ComfyUI. Resultado de prueba:
[`docs/media/ai_onnx.png`](docs/media/ai_onnx.png) y
[`docs/media/onnx_result.png`](docs/media/onnx_result.png). Detalle en
[`docs/ONNX.md`](docs/ONNX.md).

## Entrenamiento de silueta

El modelo de cuerpo se entrena con referencias de **cuerpo completo y ropa
ligera/ajustada** (adultos, fondo liso, pose neutra): así la silueta mide
cintura, cadera y proporciones en vez de la ropa. El entrenamiento solo aplica
medidas de cuerpo (`heads`, `build`, `shoulder`, `waist`, `hip`, `chest`); la
ropa, el pelo y la paleta son capas aparte. Ahora las fotos sin detección
fiable se descartan en vez de promediar un esqueleto neutro. Detalle en
[`docs/ENTRENAMIENTO_SILUETA.md`](docs/ENTRENAMIENTO_SILUETA.md).

## Anatomía paramétrica

**Estudio → Cuerpo → ANATOMÍA** añade sliders reales para seno (solo figuras
femeninas adultas), musculatura, brazos, muslos, pantorrillas y cuello, además
de guardar esos valores en el personaje y aplicarlos desde los tags/geometría
de `Look`. Existe un generador de dataset sintético etiquetado para entrenar
un predictor ONNX de anatomía. Ruta y estado en
[`docs/RUTA_ANATOMIA.md`](docs/RUTA_ANATOMIA.md).

## Validación anatómica (antes de vestir)

La vista de estudio usa una mujer adulta MPFB estilizada en Blender (`tools/blender_mpfb_anime_assets.py`), con cobertura gris carbón de estudio (no es vestuario final) y variantes **Anime Esbelta / Anime Natural / Anime Curva / Anime Muy Curva**, sanas y sin obesidad. Permite comparar con la vista vestida, guardar `revision_anatomia.txt`
para los jefes y continuar a vestir. El render vestido todavía usa el motor
procedural anterior. También está en **2D → Validación anatomica** y en el botón
**Validar anatomía** del Estudio. Detalle y umbrales de ejemplo en
[`docs/VALIDACION_ANATOMIA.md`](docs/VALIDACION_ANATOMIA.md). La escena Blender editable del modelo final está en [`assets/blender/modelo_anime_adulto.blend`](assets/blender/modelo_anime_adulto.blend) (textura del calzón empaquetada).

![Validación anatómica](docs/media/validacion_anatomia.png)

## Revisión de Personaje-3d

Se revisó el proyecto Android `Personaje-3d-main` y se portó su
`AnatomicalHumanBuilder` a JVM/Blender para probarlo con OBJ reales. Su modelo
de 11 proporciones y sus poses son reutilizables; su acabado 3D actual queda por
debajo de MPFB (cuello/hombros facetados, rostro esquemático). Se mantiene MPFB
como base visible y se reciclan parámetros, poses, exportador y la lógica de
curva femenina. Detalle y prueba en [`docs/PERSONAJE3D.md`](docs/PERSONAJE3D.md).

![Builder de Personaje-3d](docs/media/personaje3d_builder.png)

## Catálogo de moda

La pantalla **2D → Catálogo de moda** muestra cuatro looks sobre mujer adulta
real con prendas, calzado y telas de MakeHuman: traje sastre, casual, conjunto
fino y deportivo. Sirve de base para una tienda: fichas de look, tallas de
muestra y punto de conexión para precios/stock reales. Detalle en
[`docs/CATALOGO.md`](docs/CATALOGO.md).

![Catálogo de moda](docs/media/catalogo_app.png)

## Foto → forma y pose (en progreso)

Primer paso técnico: `tools/blender_mpfb_pose.py` añade el armature estándar
MPFB y objetivos IK de muñeca/pie al modelo real; el skinning y los objetivos
ya deforman la malla. La integración con los puntos de una foto, la calibración
de articulaciones y el morph de forma están pendientes. Detalle y límites en
[`docs/FOTO_A_POSE.md`](docs/FOTO_A_POSE.md).

## Renders Anime y Cómic en 3D real

Base VRM/VRoid real (ojos, pelo, ropa y armature propios) renderizada en Blender.
Anime 3D usa Cycles con los materiales originales; Comic 3D usa emisión plana e
tinta 3D. En la app: **Validación anatómica → Realista 3D / Anime 3D / Comic 3D**.
Detalle, licencia y límites en [`docs/3D_VRM.md`](docs/3D_VRM.md).

![Anime y cómic 3D](docs/media/3d/comparativa_3d.png)

## Cadera redondeada y glúteos

La cadera usa una curva más ancha y suave; los glúteos reciben volumen
posterior proporcional al nivel de curvas. Vista de perfil diagnóstico en
`docs/media/3d/anime_shape4_side.png`. Ver [`docs/3D_VRM.md`](docs/3D_VRM.md).

## Cintura editable

Además de las curvas, Anime 3D y Comic 3D tienen **Cintura normal, fina, muy
fina y extrema** de forma independiente. Ver [`docs/3D_VRM.md`](docs/3D_VRM.md).

## Curvas y detalle del torso VRM

Anime 3D y Comic 3D tienen **Base 1x, Curvas 2x, Curvas 4x y Curvas 6x**,
además de areolas/pezones como geometría 3D. Ver [`docs/3D_VRM.md`](docs/3D_VRM.md).

## Estado base sin ropa en VRM

Anime 3D y Comic 3D inician con la base VRM sin ropa (textura de piel lisa sin
ropa pintada). El botón **Vestir con el look original** alterna al render vestido.
Detalle en [`docs/3D_VRM.md`](docs/3D_VRM.md).

## Estado de calidad actual

Los estilos Anime y Cómic basados en superposiciones 2D se retiraron de la app:
los ojos/rostro pegados sobre el render y las mechas planas no tenían calidad
suficiente. La app muestra la modelo realista MPFB y, tras el pivote, renders 3D reales
con una base VRM/VRoid (ver `docs/3D_VRM.md`). Ya no se usan superposiciones 2D.

## Tamaños editables

Validación anatómica permite mover **músculo, senos y cadera** con amplio rango
y generar un render MPFB con esas medidas (Blender bajo demanda). Limitaciones
en [`docs/CUERPO_EDITABLE.md`](docs/CUERPO_EDITABLE.md).

## Crítica Atelier

El menú **2D → Crítica Atelier** incorpora mecánicas de AtelierSight: rejillas
de tercios/phi/centro, filtros de valor (gris, Notan, 3 y 5 valores), canons
humano/anime, informe de proporciones, corrección del avatar al canon elegido y
temporizador de gesto. No es un generador de imágenes: analiza y corrige.
Detalle de lo adaptado y lo pendiente en [`docs/ATELIER.md`](docs/ATELIER.md).

![Crítica Atelier](docs/media/atelier.png)

## Avatar 2D

El menú **2D → Avatar 2D animado** abre el módulo procedimental incorporado
desde Gemini: avatar plano por cápsulas, locomoción, IK, expresiones, física de
pelo/bufanda y perfil serializable. Es un avatar **flat/chibi** pensado para
juego, iconos y prototipos; no sustituye la ilustración de `figure.c` ni la
generación ComfyUI. Detalle y veredicto en [`docs/AVATAR2D.md`](docs/AVATAR2D.md).

| | |
|---|---|
| ![Avatar 2D](docs/media/avatar2d.png) | ![Muestras](docs/media/avatar2d_sample.png) |
| Pantalla Avatar 2D | Idle, caminar, saludar y correr |

La versión anatómica nueva de Gemini (canon 7.3–8 cabezas, lineart, manos y
pies) está revisada y comparada en [`docs/AVATAR2D.md`](docs/AVATAR2D.md):
[`avatar2d_v2_sample.png`](docs/media/avatar2d_v2_sample.png) y
[`avatar2d_compare.png`](docs/media/avatar2d_compare.png).

## Capturas

Las capturas salen del **código real de las pantallas** ejecutado sobre el
rasterizador software (`python tools/render_screens.py`), no son maquetas.

| | | |
|---|---|---|
| ![Estudio](docs/media/studio.png) | ![Construcción](docs/media/studio_const.png) | ![Galería](docs/media/gallery.png) |
| Estudio: lienzo e inspector | Capas de construcción | Galería de arquetipos |
| ![Método](docs/media/method.png) | ![Cabeza](docs/media/lesson2.png) | ![Manos](docs/media/lesson5.png) |
| Las lecciones | Construir la cabeza | Manos que sostienen |
| ![Tinta](docs/media/lesson6.png) | ![Valor](docs/media/lesson7.png) | ![Ficha](docs/media/sheet.png) |
| Entintado y peso de línea | Sombra y trama | Ficha exportada |
| ![Menú](docs/media/menu_file.png) | ![3D](docs/media/3d.png) | ![Malla](docs/media/3d_mesh.png) |
| Menú Archivo | Reconstrucción 3D | Malla y esqueleto |
| Entintado y peso de línea | Sombra y trama | Ficha exportada |

Referencia fotográfica: se coloca el esqueleto sobre la foto y el taller mide
pose, canon, paleta y prenda.

| | | |
|---|---|---|
| ![Foto](docs/media/photo.png) | ![Figura base](docs/media/photo_base.png) | ![Resultado](docs/media/photo_result.png) |
| Foto con esqueleto y análisis | Figura base bajo la ropa | Personaje con la referencia aplicada |

| | | |
|---|---|---|
| ![Base de estudio](docs/media/base.png) | ![Lección base](docs/media/lesson16.png) | ![Webtoon](docs/media/style_webtoon.png) |
| Capa base 1950 en el estudio | La figura bajo la ropa | Estilo webtoon |

Hoja de contacto: [`docs/media/screens.png`](docs/media/screens.png).

### Variedad

La pantalla **Variedad** genera doce personajes de una matriz de **139.345.920
combinaciones** (10 estilos × 3 figuras × 8 pieles × 12 fisionomías × 8 pelos ×
6 colores × 12 prendas × 12 paletas × 7 siluetas). Cada serie cambia con
«Nueva serie»; los filtros de figura y piel no etiquetan etnias, solo acotan
la búsqueda. Al elegir una tarjeta se carga en el estudio.

| | |
|---|---|
| ![Variedad](docs/media/diversity.png) | ![Rostro](docs/media/rostro.png) |
| Doce variantes de la matriz | 12 fisionomías, 6 ojos y 8 pieles |

En pantalla estrecha los menús usan etiquetas cortas y el inspector pasa
debajo del lienzo:

| | |
|---|---|
| ![Estudio en móvil](docs/media/phone_studio.png) | ![Galería en móvil](docs/media/phone_gallery.png) |
| Estudio · 430×880 | Galería · 430×880 |

| |
|---|
| ![Foto en móvil](docs/media/phone_photo.png) |
| Foto · 430×880 |

---

### Firma de Windows y SmartScreen

SmartScreen no se desactiva desde el código de la app: es una reputación de
Windows sobre el archivo. Un `.exe` sin firma Authenticode, o descargado con
la marca de Internet (MOTW), puede mostrar "Windows protected your PC".

**Si el archivo se descargó**, quita la marca de Internet:

```powershell
Unblock-File .\AvatarTrainingSuite.exe
```

o clic derecho → **Propiedades** → **Desbloquear**. El ejecutable de
`trazo/dist` ya se entrega desbloqueado; también puedes ejecutar
`tools\unblock_release.cmd`.

**Para quitarlo en cualquier PC** hace falta un certificado de code signing
de una CA reconocida. Un certificado autofirmado no sirve: Windows lo trata
igual que un archivo sin firma. Opciones:

- **Azure Trusted Signing** (suscripción, identidad verificada).
- **Certificado OV/EV** de DigiCert, Sectigo o SSL.com; EV da mejor trato en
  la primera ejecución.
- **Microsoft Store**, que firma el paquete por ti.

Con el certificado, firma y verifica:

```powershell
tools\sign_release.cmd -Pfx C:\ruta\certificado.pfx
Get-AuthenticodeSignature .\dist\AvatarTrainingSuite.exe
```

La reputación de SmartScreen se construye con descargas y ejecuciones; un
certificado nuevo puede seguir avisando al principio. No se recomienda
desactivar SmartScreen en todo el sistema.

El arranque muestra un **splash** con el monograma ATS durante 1,8 s; un clic
o una tecla lo saltan.

## Cómo se usa

```
dist\AvatarTrainingSuite.exe
```

El ejecutable busca `assets\font.bin` junto a sí mismo. El personaje se guarda
solo al salir en `%APPDATA%\Trazo\personaje.txt`, y la ficha se escribe junto
al ejecutable como `ATS_ficha.png`.

### Atajos

| Tecla | Acción |
|---|---|
| `1`–`5` | Cambiar de pestaña del inspector |
| `R` | Personaje aleatorio |
| `S` | Guardar |
| `E` | Exportar la ficha PNG |
| `F` | Abrir la referencia fotográfica |
| `V` | Abrir la matriz de variedad |
| `Esc` | Volver / cerrar la ficha |

La rueda del ratón desplaza los paneles; también se puede arrastrar fuera del
lienzo.

### Un primer recorrido

1. **Estudio**: elige un estilo de referencia y mueve proporción y pose. Activa
   **Gesto** y **Maniquí** para ver la construcción bajo el dibujo.
2. **Rostro**: cambia mandíbula, ojos y boca; la expresión se lee en miniatura.
3. **Pelo** y **Ropa**: prueba los 8 cortes y las 12 prendas.
4. **Estilo**: cel, hachura o trama; limpio, áspero o pesado.
5. **Ropa → Base de estudio**: elige una época para ver la figura bajo la ropa
   (capa opaca, sin contenido explícito) y vuelve a la prenda.
6. **Foto**: abre una imagen, arrastra las articulaciones y aplica la pose, la
   paleta y la prenda al personaje.
7. **Ficha PNG**: exporta la lámina y sigue trabajando fuera de la app.
8. **Galería**: carga un arquetipo si te bloqueas.
9. **Método**: las lecciones explican por qué funciona cada control.

### Referencia fotográfica

**Foto** analiza una imagen para generar una referencia de pose y vestuario:

- carga **JPG, PNG o BMP** (WIC en Windows);
- coloca un **esqueleto de 15 puntos** sobre el cuerpo;
- mide canon, inclinación, hombros, cadera, brazos, piernas y cabeza;
- extrae la **paleta** del torso y sugiere **prenda** por silueta;
- **aplica** pose, proporción, piel, paleta y prenda al estudio.

Es una herramienta de medida, no un calco ni un estimador automático: tú
colocas las articulaciones y decides si la sugerencia sirve. Todo ocurre en el
equipo, sin subir la foto. El botón **Figura base** superpone un maniquí
translúcido sobre la foto para leer el cuerpo aunque la ropa lo tape. Detalle
en [`docs/FOTO.md`](docs/FOTO.md).

### Biblioteca privada y entrenamiento

El módulo abre directamente en el repositorio privado:

`C:\Users\Jesus\Documents\deepseek-harness\default-workspace\refs_privadas\imagenes`

- **Cargar foto de la biblioteca** trae la primera imagen y la mide.
- **Entrenar pose y volumen (Brunet)** recorre la carpeta, detecta la silueta
  de cada foto, aplica la lectura de cajas/columna/volúmenes y promedia canon,
  inclinación, brazos, postura, hombro/cadera, cintura/cadera y volúmenes de
  brazos y piernas en cabezas. Al terminar **aplica el modelo al avatar**.
- **Buscar más fotos (script)** lanza `tools/refs_privadas.py similar` en
  segundo plano y actualiza la biblioteca.
- **Aplicar modelo aprendido al avatar** usa esas medias para ajustar canon y
  silueta del personaje; también está en **Cuerpo → Modelo aprendido**.
- El resultado se guarda como **Brunet promedio** en `poses.txt`, visible en
  **Cuerpo → Poses de foto**, y se acumula en `entrenamientos.csv`.
- Solo se guardan medidas; las fotos no se copian ni se empaquetan.

La app no necesita red para entrenar: lee la carpeta local con WIC y mide.

### Varias personas en una foto

**Foto → Detectar personas y puntos (auto)** separa la imagen en componentes de
primer plano y coloca un esqueleto de 15 puntos en cada persona detectada
(hasta 4). Las cajas **P1…P4** permiten cambiar de persona; la activa muestra
el esqueleto completo y las demás sus puntos. El análisis y **Aplicar** usan la
persona seleccionada.

### Encuadres parciales

En **Encuadre** eliges **Cuerpo entero**, **Medio cuerpo** o **Retrato**. En los
dos últimos los puntos se adaptan a la persona y miden cabeza, hombros y ropa
sin tocar el canon ni la silueta del avatar.

### Historial y autoguardado

El Estudio guarda hasta **32 estados**. **Undo/Redo** y las teclas `Z`/`Y`
recuperan cambios de cuerpo, ropa, cara y entrenamiento. El personaje se
autoguarda dos segundos después del último cambio.

### Exportar

- **Ficha PNG**: lámina de personaje.
- **PNG+**: PNG con el fondo de papel recortado desde los bordes.
- **Poses**: hoja de turnaround con cuatro poses.

### Editor de personas

En Foto puedes **añadir una caja**, **borrar** la persona activa y moverla con
las flechas. Cada persona muestra confianza y estado **pendiente/revisada**.
Antes de descartar fotos, la biblioteca pide una segunda confirmación.

### Variantes

**Galería → Mis variantes** abre ocho huecos. **Poner** guarda el personaje
actual, **Abrir** lo carga y **Borrar** vacía el hueco. Se conservan cuerpo,
ropa, cara y acabado.

### Comparar la cascada

En Pro, **Comparar antes / después** divide el lienzo entre el estado anterior
del historial y el actual, para ver qué cambió el entrenamiento o el acabado.

### Atajos

`Z` deshacer, `Y` rehacer, `G` galería, `P` Pro, `F` foto, `V` variedad,
`L` variantes, `M` método, `Esc` volver.

### Rendimiento y acceso

- Las miniaturas de la biblioteca se cargan **solo al mostrarse**, no las 96 de golpe.
- Foto y el inspector del Estudio tienen **barra de desplazamiento arrastrable**.
- Los paneles conservan la rueda y el foco visible en los campos de texto.
- La imagen truncada se rechaza sin romper el decodificador (prueba de fuzzing).

### Pruebas

`build/test_core.exe` cubre modelo, método, persistencia, detección de personas,
editor de cajas, entrenamiento y PNG: **42 comprobaciones**. El selftest dibuja
54 fotogramas de las pantallas principales.

### Aprendizaje de pose

Tras revisar los puntos, escribe una descripción de **cámara y pose** y pulsa
**Guardar corrección**. Se guardan solo esqueletos y descripciones, nunca la
foto. **Reentrenar detector con correcciones** calcula offsets por articulación
y los aplica a las próximas detecciones. Archivos:
`refs_privadas/correcciones_pose.txt` y `modelo_pose.txt`.

### Biblioteca visual

**Foto → Ver biblioteca y marcar fotos** abre una rejilla con miniaturas del
repositorio. Cada tarjeta tiene una **casilla de 34 px con marca de
verificación**; se marca o desmarca con un clic. **Entrenar marcadas** entrena
solo con las seleccionadas, mueve las no marcadas a
`refs_privadas/descartadas` y aplica el modelo en dos pasos: cuerpo sobre la
capa base (con traje técnico neutro) y después la ropa y paleta elegidas. La selección se guarda
en `biblioteca.txt`.
**Actualizar** vuelve a leer la carpeta después de que el script descargue
nuevas imágenes.

### Script de búsqueda

En **2D → Buscar referencias**:

- **Guardar y ejecutar** lanza el script con los parámetros guardados en
  `busqueda.txt`.
- La misma pantalla edita límite,
  hilos, esperas, timeout, una lista de **sitios** y una lista de **tags de
  búsqueda**; se guarda en `busqueda.txt` sin editar documentos aparte.
  Los tags se suman a las categorías aprendidas y se consultan en Google,
  Bing, Openverse, Flickr y Commons. La lista se desplaza con la rueda o la
  barra lateral, y **Guardar**, **Guardar y ejecutar** y **Volver** quedan
  fijos al pie.
- **Abrir carpeta de fotos** abre el repositorio en el explorador.
- La pantalla muestra si hay una búsqueda en curso, la última línea del
  registro y accesos directos a **Registro** y **Fotos**. Mientras corre, el
  botón cambia a "Búsqueda en curso" y no se puede lanzar otra.
- **Actualizar biblioteca** relee las miniaturas.

El script consulta primero **Bing Imágenes**, luego Openverse y DuckDuckGo, y
solo si faltan candidatas recurre a Wikimedia Commons. Las peticiones a
Commons van espaciadas y las imágenes se validan por tipo y firma; además se
convierten a JPEG si llegan en WebP. El presupuesto total (120 s por defecto)
y el timeout por petición se editan en la pantalla. Una búsqueda no puede
duplicarse: el script crea `refs_privadas/.cache/search.lock` y la app muestra
el estado y la última línea de `run.log`. Las descargas tienen su propio
presupuesto para no morir cuando la búsqueda consume el tiempo.

### Nekos API y look de referencia

La búsqueda consulta **Nekos API v5** antes que los buscadores genéricos:

- filtro `rating=safe`, tags traducidos (`lingerie`/`boudoir` → `bikini`,
  `anime girl` → `girl`);
- descarga la imagen, la convierte a JPEG y guarda una ficha
  `<archivo>.style` con tags, paleta, artista y colores estimados de pelo,
  piel y ropa;
- esos colores se aplican con **Biblioteca → marcar foto → Look**.

`Look` ajusta cuerpo, estilo, pelo, ropa, silueta, pose y paleta del
personaje, y el mismo perfil al Avatar 2D. Además carga la referencia en el
detector de `photo.c` para medir **cabezas, hombro/cadera, cintura/cadera,
torso/pierna, inclinación, brazos y postura**; esos valores cambian canon,
musculatura (`build`, `chest`, `shoulder`), silueta y pose, no solo el color.
No copia la imagen: aproxima color, canon y vestuario con la geometría
procedural. La comparación referencia/avatar está en
[`docs/media/nekos_look_test.png`](docs/media/nekos_look_test.png) y la prueba
de geometría en [`docs/media/ref_look_geometry.png`](docs/media/ref_look_geometry.png).

El servidor local es opcional; por defecto se usa
`https://api.nekosapi.com/v5`, con `http://127.0.0.1:8766/v5` como respaldo.
La variable `NEKOS_API_URL` permite apuntar a otra instancia. El
`images.json` incluido tiene URLs antiguas que hoy devuelven 404; para
explotar el dataset completo hay que refrescarlas o reimportar desde v4.

### Generador de prompts

`tools/prompts_trazo.py` compone prompts de análisis para un agente: medidas,
estética y aplicación al avatar. No es un bypass de seguridad; es un encuadre
de tarea para material adulto, consentido y legal.

```bash
python tools/prompts_trazo.py --mode sistema
python tools/prompts_trazo.py --mode completo --count 3 --seed 7
python tools/prompts_trazo.py --mode estetica --out refs_privadas/prompts
python tools/prompts_trazo.py --mode corto --compact
```

Modos: `sistema`, `lote`, `estetica`, `aplicar`, `completo`, `corto`.

### Interfaz web local

```bash
python tools/prompts_ui.py
```

Abre `http://127.0.0.1:8791` con selector de modo, variantes, semilla,
repositorio, carpeta de salida, vista previa, copiar y descargar `.md`.
Es local: no usa CDN ni red externa. `--port` y `--no-browser` ajustan el
arranque.

| |
|---|
| ![Búsqueda](docs/media/search.png) |
| Parámetros y sitios editables dentro de la app |

### Figura y estilo

Los 9 estilos definen tinta, valor, canon y paleta, no un sexo. En **Cuerpo →
Figura** eliges **femenina, masculina o neutra**, y el estilo se conserva: un
shonen puede dibujarse con figura femenina y un shojo con figura masculina. La
variante cambia cuerpo, hombros, cintura, cadera, pecho y mandíbula; el pelo y
la ropa siguen siendo decisiones aparte.

| | |
|---|---|
| ![Shonen femenina](docs/media/figura_fem_shonen.png) | ![Shojo masculina](docs/media/figura_masc_shojo.png) |
| Shonen con figura femenina | Shojo con figura masculina |

No se usa Midjourney ni otro generador de imágenes: la app es C offline, sin
red, y cada figura se reconstruye con geometría. Integrar imágenes de un
servicio externo rompería la licencia, el tamaño y el propio motor. Si necesitas
una referencia, se carga en **Foto** (propia o con licencia) y se mide.

### Anatomía

El cuerpo tiene cintura anatómica, caja torácica, clavículas, esternón,
abdomen, crestas ilíacas, deltoides, bíceps/tríceps, cuádriceps y gemelos. Cada
miembro usa tono base, reflejo y sombra de borde para dejar de ser un tubo
plano. Los ojos llevan iris, pupila y brillo.

Se estudiaron referencias de la búsqueda de anatomía de Pexels y de una espalda
muscular con luz suave; no se copian ni se empaquetan esas fotos. Detalle en
[`docs/ANATOMIA.md`](docs/ANATOMIA.md).

| |
|---|
| ![Anatomía](docs/media/anatomia.png) |
| Volumen sobre la capa base, con traje técnico neutro exterior |

### Estudio Pro

La pestaña **Pro** añade un módulo de acabado con tres modos:

- **Busto Pro** (por defecto): retrato grande de cabeza y hombros con pelo,
  cara, ropa y paleta, cuatro acabados y viñeta de estudio.
- **2D Pro**: la figura completa con cuatro acabados de sombra, fondo de
  estudio, luz direccional y botón para aplicar el entrenamiento.
- **3D Busto**: cabeza procedural en malla 3D con giro, inclinación, zoom y
  cuatro shaders (**Suave**, **Cel**, **Rim**, **Estudio**). El pelo, cuello y
  torso se dibujan alrededor para conservar la silueta.

| | | |
|---|---|---|
| ![Busto Pro](docs/media/probust.png) | ![Pro 2D](docs/media/pro2d.png) | ![Pro 3D](docs/media/pro3d.png) |
| Busto Pro | 2D Pro | Busto 3D |

Detalle técnico en [`docs/PRO.md`](docs/PRO.md). El plan del 3D profesional
está en [`docs/PRO3D.md`](docs/PRO3D.md).

### Fusión y cascada

El interruptor **Cascada a todos los módulos** del Estudio Pro comparte el
acabado con Estudio, Galería y Variedad. Si hay un modelo aprendido, sus
medidas se mezclan con cada arquetipo (sin borrar su identidad) y se aplican al
busto, a la ficha y a las tarjetas. Al desactivarlo, cada módulo vuelve a su
acabado independiente.

El flujo queda así:

1. **Foto** entrena y aplica el cuerpo al personaje.
2. **Pro** elige el acabado y la iluminación.
3. **Estudio, Galería, Variedad, Busto y ficha** reciben el mismo perfil.

### Estética del lote

`python tools/estetica_lote.py` mide el repositorio privado sin describir su
contenido: paleta, temperatura, contraste, saturación, grano, fondo, encuadre
y luz. Genera:

- `refs_privadas/estetica_auto.json`
- `refs_privadas/estetica_auto.csv`
- `refs_privadas/estetica_perfil.txt`

Con el perfil cargado, **Pro → Estética del lote** muestra las muestras y el
botón **Aplicar estética del lote**. La ficha PNG y la hoja de poses usan la
paleta, sombra, tinta y fondo medidos, y añaden el bloque de muestras y
etiquetas al pie.

El mismo lote calcula la **pose de cada persona en cada foto**:
- `refs_privadas/pose_auto.jsonl` y `pose_auto.csv`: caja, 15 puntos, canon,
  proporciones, pose y confianza por persona.
- `refs_privadas/pose_perfil.json`: medianas del lote.
- `refs_privadas/entrenamiento_auto.txt`: perfil listo para la app.
- En Foto: **Usar pose del lote (pose_auto)** y **Aplicar entrenamiento del
  lote**.

### Un botón: detectar, revisar, entrenar y guardar

En **Foto**, **Procesar todo (1 botón)** ejecuta en orden:

1. detección de personas y puntos;
2. revisión automática por confianza;
3. entrenamiento del detector y aplicación al avatar;
4. volcado a la base de poses, medidas y metadatos.

El panel muestra un registro `1/4 … 4/4` con el resultado de cada paso.

### Generar avatares

**Estudio → IA** genera con ComfyUI y recoge el resultado en la misma pantalla:

- **Pose**: las 14 poses del catálogo; al elegirla se aplica al avatar.
- **Nivel**: Neutro, Sexy o Boudoir; añade etiquetas de figura y encuadre.
- **Tamaño**: 512×768, 768×1152 o 832×1216.
- **Etiquetas extra**, **negativo extra**, **checkpoint**, **pasos**, **CFG** y
  **semilla**.
- **Generar avatar con ComfyUI** corre en segundo plano.
- **Avatares generados**: galería de resultados. **Usar** lo abre en Foto;
  **Aplicar** detecta la figura, mide y lo aplica al avatar.

`tags.c` compone el prompt (estilo, silueta, ropa, piel, pose, nivel y cámara)
y un negativo con protección de edad.

### Motor local 2D y 3D

**Menú 2D → Generar con IA** abre el puente local.

- **2D**: ComfyUI en `127.0.0.1:8188` con un checkpoint SDXL
  (Illustrious, Pony o realista). Genera una hoja de cuerpo completo y la
  abre en Foto. La generación corre en segundo plano.
- **3D**: paquete para **MakeHuman / MPFB2** con `spec.json`,
  `makehuman_params.json`, `build_mpfb.py` y `README.md`. Si Blender está
  instalado, puede construir el GLB.
- **Malla desde foto**: el área **3D** reconstruye una malla con esqueleto de
  16 articulaciones, profundidad frontal/trasera, skinning por cápsulas y
  exportación **OBJ** (`ATS_mesh.obj`). El visor permite girar la malla y
  revisar el esqueleto proyectado.
- La app no incrusta los modelos: siguen siendo ligeros y opcionales.

```bash
python tools/comfy_bridge.py --check
python tools/comfy_bridge.py --job refs_privadas/2d_job.json
python tools/makehuman_bridge.py --check
python tools/makehuman_bridge.py --job refs_privadas/3d_job.json
```

### Base de poses

`refs_privadas/poses_db.txt` guarda una entrada por persona y foto. Se abre en
**Foto → Biblioteca de poses**:

- **Capturar** guarda la pose de la foto actual.
- **Importar lote** añade `pose_auto.jsonl`.
- **Exportar** escribe `poses_export.json` para otro software.
- Arrastra cualquier punto del esqueleto para corregirlo.
- **Guardar nombre y puntos** actualiza la base.
- **Aplicar al avatar actual** reutiliza la pose en cualquier personaje.

La base es global: el mismo esqueleto sirve para todos los avatares. El archivo
`poses_db.txt` es privado y está ignorado por git.

### Cuerpo completo y detalle

Todos los avatares se construyen y se exportan de **cuerpo completo**. Las
fotos de medio cuerpo o retrato no cambian canon, silueta ni proporciones:
solo aportan **detalle** (paleta, ropa, piel y luz).

- `refs_privadas/frame_auto.txt` marca cada foto como `full` o `detail`.
- El entrenamiento de cuerpo **solo promedia fotos `full`**.
- Las fotos `detail` siguen alimentando la estética del lote.
- En Foto, el aviso de encuadre lo explica y el botón de entrenamiento usa
  únicamente las fotos completas.

### Proporción real y diversidad corporal

La app no tiene un canon único de "mujer": tiene medidas. En **Cuerpo** puedes
partir de una silueta adulta (natural, curva, atlética, esbelta, robusta) y
afinar hombros, cintura, cadera y pecho. Debajo se muestran las relaciones
**hombro/cadera**, **cintura/cadera** y **pierna/torso**, para comparar con una
referencia real en lugar de ajustar a ojo.

No hay etiquetas de etnia ni un canon "latino": las proporciones varían por
persona, no por cultura. Los presets son puntos de partida neutros y la
diversidad de cuerpos —incluida la figura latina adulta y curvas— es parte del
diseño. Lo que la app no hace es usar lencería erótica como canon ni copiar
arte ajeno.

| |
|---|
| ![Silueta curva](docs/media/silhouette_curva.png) |
| Preset «Curva»: hombro/cadera 0,98 · cintura/cadera 0,67 · pierna/torso 1,49 |

Detalle en [`docs/METODO.md`](docs/METODO.md).

### Volumen de la pose (método Brunet)

La capa **Esquema de volumen** de Foto sigue el método de Marc Brunet para leer
una pose antes de dibujarla:

- **azul**: caja del torso, caja de la cadera y pies;
- **rojo**: columna y las 15 articulaciones;
- **verde**: volumen de brazos y piernas;
- **amarillo**: cabeza Loomis con círculo, cruz y mandíbula.

Funciona sobre cualquier foto que la app pueda abrir: no depende del origen ni
de un modelo externo. «Detectar la pose automáticamente» coloca el esqueleto
midiendo la silueta; si no encuentra una figura clara, conserva el anterior y
avisa. Cada pose se puede guardar en `poses.txt` y reaparece en **Cuerpo →
Poses de foto**.

| | |
|---|---|
| ![Esquema Brunet](docs/media/brunet.png) | ![Hentai](docs/media/hentai.png) |
| Azul, rojo, verde y amarillo sobre la foto | Estilo Hentai con brillo y rubor |

### Estilos y base de estudio

Las **10 familias** de estilo cambian canon, rostro, entintado, valor y paleta:
americano, shonen, shojo, novela gráfica, seinen, manga adulto, línea clara,
noir, webtoon y hentai. Son metodologías, no imitaciones de un autor concreto;
las fuentes de estudio están en [`docs/REFERENCIAS.md`](docs/REFERENCIAS.md).

La **base de estudio** (Ropa → Base) dibuja prendas históricas opacas —camisa y
stays 1800, combinación y corsé 1900, brassiere y knickers 1920, sujetador,
faja y combinación 1950, deportivo 1980 y lencería básica actual— para leer la
anatomía y el punto de apoyo de la ropa. Son figuras de estudio para adultos,
de cobertura completa y **sin contenido explícito**; no son fotos ni material
de terceros.

---

## El método

El taller enseña **construcción**, no copia de autores. Cada lección enlaza una
lámina del mismo motor con un texto breve:

| # | Lección | Qué entrena |
|---|---|---|
| 1 | La línea de acción | Gesture, peso e intención antes de la anatomía |
| 2 | El canon de proporciones | 6–9 cabezas y su lectura de género/edad |
| 3 | Construir la cabeza | Círculo de Loomis, planos y ejes |
| 4 | Ojos que hablan | Párpado, iris y dirección de mirada |
| 5 | La expresión completa | Cejas + párpados + boca como un sistema |
| 6 | Manos que sostienen | Caja, cilindros y pulgar |
| 7 | Entintado y peso de línea | Grosor según sombra, apoyo y contorno |
| 8 | Sombra y trama | Un foco de luz y tres valores |
| 9 | Composición de viñeta | Plano general, medio y detalle |
| 10 | Del boceto a la página | Gesto → maniquí → tinta → valor |
| 11 | Pliegues y gravedad | Tensiones, peso y pliegues que explican el cuerpo |
| 12 | La figura bajo la ropa | Prendas base y caída del vestuario |
| 13 | El volumen de la pose | Cajas, columna, cilindros y cabeza Loomis |
| A | Novela gráfica: la página como unidad | Economía narrativa y silencio |
| B | Manga adulto: anatomía, luz y silencio | Claroscuro y cuerpo adulto, sin contenido explícito |
| C | Estudiar sin copiar | Referencia ≠ calco; método de análisis |
| D | Línea clara: el contorno constante | Un grosor, color plano, legibilidad |
| E | Webtoon: lectura vertical | Ritmo de scroll, aire y color digital |

Más detalle en [`docs/METODO.md`](docs/METODO.md) y
[`docs/REFERENCIAS.md`](docs/REFERENCIAS.md).

---

## Arquitectura

```
                 ┌──────────────────────────────┐
   assets ─────► │  núcleo portable (C11)       │
                 │  char.c    modelo y presets  │
                 │  figure.c  dibujo por capas  │
                 │  photo.c   análisis de foto  │
                 │  image.c   RGBA y BMP        │
                 │  ink.c     pluma y trama     │
                 │  method.c  lecciones         │
                 │  export.c  PNG propio        │
                 │  app.c     estado y diseño   │
                 │  ui.c      UI inmediata (dp) │
                 └──────────────┬───────────────┘
                                │ gfx.h (triángulos + atlas)
                      ┌─────────▼──────────┐
                      │ gfx_soft.c         │
                      │ platform_win32.c   │
                      │ main_win32.c       │
                      └────────────────────┘
```

- **Sin dependencias externas**: solo libc, `gdi32`, `shell32`, `user32`,
  `ole32`, `windowscodecs` (WIC para fotos) y `comdlg32` (diálogo de archivo).
- **Un solo flujo de vértices**: todo (lienzo, paneles, texto, trama) son
  triángulos con color y UV; el mismo búfer se presenta en Windows y se vuelca
  a PNG para la ficha.
- **La figura no es una imagen**: `figure.c` reconstruye la silueta, la cara, el
  pelo y la ropa en cada fotograma a partir de ~30 parámetros. No hay sprites
  ni texturas de personaje.
- **La foto es una medida**: `photo.c` mide sobre un esqueleto que coloca el
  usuario y propone parámetros; no guarda ni exporta la foto.
- **La UI mide en dp** y el host aporta la densidad; por eso la misma pantalla
  sirve en 1× y en 2×.
- Detalles en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).

---

## Compilar

El repositorio usa el toolchain offline del workspace
(`../hanzi-trazo/.toolchain`: gcc mingw-w64).

```bash
python tools/build_win.py             # app + preview + tests
python tools/build_win.py --app       # dist/AvatarTrainingSuite.exe
python tools/build_win.py --tests     # compila y ejecuta pruebas
python tools/build_win.py --selftest  # app sin ventana, recorre pantallas y exporta
python tools/render_screens.py        # capturas PNG desde el código real
```

Requisitos: Python 3 con Pillow para los scripts; nada más.

## Pruebas

```
[ OK ] canon por defecto válido
[ OK ] prenda por defecto válida
[ OK ] los 10 estilos generan especificaciones válidas
[ OK ] 7 siluetas y 14 poses en la biblioteca
[ OK ] preset de silueta curva dentro de rangos
[ OK ] silueta Venus acentúa la figura adulta
[ OK ] la biblioteca de poses aplica la postura
[ OK ] cada estilo admite figura femenina y masculina
[ OK ] relaciones de proporción coherentes
[ OK ] 12 prendas disponibles
[ OK ] 12 fisionomías disponibles
[ OK ] la matriz de diversidad genera variantes distintas
[ OK ] personaje aleatorio con nombre y canon
[ OK ] guardar personaje
[ OK ] cargar personaje
[ OK ] ida y vuelta de todos los campos
[ OK ] 18 lecciones de método
[ OK ] todas las lecciones tienen texto y lámina
[ OK ] cargar foto de ejemplo
[ OK ] foto decodificada a RGBA
[ OK ] canon medido en rango
[ OK ] paleta de ropa detectada
[ OK ] prenda sugerida válida
[ OK ] proporciones de hombro y cintura medidas
[ OK ] pose detectada automáticamente sobre la silueta
[ OK ] análisis aplicado al personaje
[ OK ] la silueta medida se aplica acotada
[ OK ] medidas guardadas en CSV
[ OK ] el CSV contiene las proporciones medidas
[ OK ] pose guardada en la biblioteca
[ OK ] pose recuperada de la biblioteca
[ OK ] pose automática sobre la silueta del ejemplo
[ OK ] biblioteca vacía no cuenta imágenes
[ OK ] entrenamiento sin carpeta falla con elegancia
[ OK ] modelo aprendido ajusta canon y silueta
[ OK ] exportar PNG
[ OK ] el PNG tiene firma válida
TODO OK
```

`--selftest` arranca la app real sin ventana, recorre Estudio → **Foto** →
Galería → **Variedad** → Método → Lección → Acerca → Estudio, pide la ficha y
comprueba que el PNG se escribe (1280×860, ~4,4 MB con deflate almacenado). La
decodificación JPEG/PNG se verificó con WIC sobre una imagen del sistema.

---

## Estructura

```
app/src/main/c/
  app.c / app.h            estado, diseño adaptativo, entrada, exportación
  char.c / char.h          modelo, 10 estilos, 12 prendas y 12 paletas
  figure.c / figure.h      figura, prendas base y láminas
  photo.c / photo.h        esqueleto, pose automática, volumen y biblioteca
  library.c / library.h    miniaturas, selección y lote de entrenamiento
  screens_diversity.c      matriz de variedad y combinaciones
  screens_library.c        rejilla de fotos para marcar
  image.c / image.h        RGBA y decodificador BMP
  ink.c / ink.h            trazos con grosor variable, hachura, trama
  method.c / method.h      18 lecciones (texto + lámina)
  export.c / export.h      codificador PNG (CRC32, Adler32, deflate stored)
  ui.c / ui.h              kit de UI inmediata
  widgets.c / widgets.h    deslizadores, rejillas, muestras, pestañas
  gfx_soft.c / gfx.h       rasterizador software
  font.c / font.h          atlas binario Noto Sans (dos pesos)
  platform_win32.c         archivos, DPI, exportación y WIC
  main_win32.c             ventana y bucle
  screens_*.c              estudio, galería, foto, método, lección, acerca, ficha
tools/
  build_win.py             compilación y pruebas
  render_screens.py        capturas desde el código real
  gen_reference_demo.py    foto de ejemplo original (silueta)
tests/host/                preview sin ventana, plataforma de host, test_core
```

---

## Referencias y ética

Este taller se inspira en **metodologías de dibujo** —construcción por masas,
gesto, canon, peso de línea, valor y composición— y en la tradición de la
novela gráfica y del manga adulto. **No copia el trazo de ningún autor**: cada
figura se genera con geometría propia y cada paleta es original.

- Se estudian **decisiones** (encuadre, luz, anatomía, silencio), no se calcan
  páginas.
- El manga adulto y el gekiga aportan claroscuro, anatomía madura y densidad;
  aquí se usan esas herramientas con **personajes adultos y sin contenido
  sexual explícito**.
- Si una referencia inspira una escena, cambia personaje, encuadre y paleta: el
  resultado debe ser tuyo.

Los nombres de autores que aparecen en la app son referencias de estudio, no
afiliaciones ni imitaciones. Ver [`docs/REFERENCIAS.md`](docs/REFERENCIAS.md).

---

## Privacidad

Todo ocurre en el equipo: no hay peticiones de red, cuentas ni telemetría. El
personaje se guarda en `%APPDATA%\Trazo\` y la ficha junto al ejecutable.

## Créditos

- Fuente **Noto Sans** (SIL Open Font License 1.1) en
  [`THIRD_PARTY/OFL-NotoSans.txt`](THIRD_PARTY/OFL-NotoSans.txt).
- Motor de UI, rasterizador y patrón de plataforma heredados del trabajo previo
  del autor en `voz-clara` y `hanzi-trazo` (mismo workspace).
- Personajes, paletas, textos y láminas de este taller: originales.

Código bajo licencia MIT ([`LICENSE`](LICENSE)).
