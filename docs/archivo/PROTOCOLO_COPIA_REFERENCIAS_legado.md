# Protocolo obligatorio de copia fiel de referencias visuales

> **Alcance del protocolo (2026-12-21, 2ª corrección):** el proyecto es un **generador de personajes editables y vestibles** que necesita una **base anatómica femenina completa y reutilizable**. Este protocolo se aplica de forma activa a la línea de base anatómica con las referencias de la elfa (relieve, hull, marcas) y a cualquier tarea en que el usuario pida copiar una referencia concreta. La elfa no es el personaje final del producto, pero sus referencias, relieve, hull y marcas son puente activo para construir el cuerpo base; no se archivan.

**Estado:** regla permanente del proyecto. Toda petición de copiar, calcar,
transferir, hornear o igualar detalles de una referencia visual debe seguir este
protocolo, aunque el usuario diga «haz lo que haga falta».

**Origen:** los intentos anteriores de copiar las referencias nudas de la elfa
incumplieron esta regla: se ajustaron morphs, se recortaron zonas, se filtraron
marcas, se igualaron colores y se horneó sobre una malla en otra pose. El usuario
lo rechazó. El objetivo de este documento es que no se repita.

## Principio

La referencia visual es la **fuente de verdad**. No es una sugerencia para
inventar una forma parecida. Si el usuario pide copiar sus detalles, se copian
sus píxeles; no se sustituyen por proporciones, impresiones visuales, morphs ni
mejoras que el agente prefiera.

## Asignación de fuentes: no confundirlas

- **Referencias vestidas (tres vistas, azul, rosa) y video:** definen la forma exterior, proporciones, pose, volumen 3D, giro, perfil y apariencia del personaje. El **video es la fuente de referencia de 3D**; las tres vistas y las pose vestidas ayudan a la consistencia.
- **Referencias desnudas de la elfa:** sirven para **sacar los detalles anatómicos que faltan** en las anteriores (plenitud del busto, unión/separación y caída, areola/pezón, abdomen/ombligo, glúteo, caderas, masas de piernas). No son plantillas para hacer un relieve/reconstrucción 3D, ni una textura final que sustituya al personaje vestido, salvo petición explícita del usuario.
- Una reconstrucción 3D debe construirse mirando el video y las vistas vestidas; las medidas desnudas se usan para corregir el **volumen y las formas ocultas** dentro de esa geometría, no para cambiar la identidad o crear una malla a partir de una foto desnuda.

## Inventario obligatorio: todas las referencias y un solo lugar

Antes de posar, deformar, hornear o decir que una referencia es la única que
importa, el agente debe abrir [`../references/INDICE_REFERENCIAS.md`](../references/INDICE_REFERENCIAS.md)
y revisar **todos los grupos de referencias disponibles**, no solo la foto que
usará como textura maestra. En el estado actual son:

| Grupo | Ubicación canónica | Uso obligatorio |
|---|---|---|
| Giro de tres vistas | `docs/references/imagenes/referencia_giro_3vistas.png` | Silueta, proporciones, curvas, medidas base; referencia de conjunto y vista de perfil/espalda del personaje vestido |
| Referencia azul vestida | `docs/references/imagenes/referencia_azul_vestido.jpg` | Busto, caída, cintura/cadera en primer plano |
| Referencia rosa de combate | `docs/references/imagenes/referencia_rosa_combate.jpg` | Cuerpo completo, piernas, pose dinámica |
| Video de giro | `docs/references/imagenes/referencia_video_giro.mp4` | **Fuente principal de la forma 3D/volumen, perfiles, giro y continuidad** del personaje; además marcas y medidas temporales (sección 12) |
| Ocho poses sin ropa | `docs/references/imagenes/elfa_poses/` | **Solo detalles anatómicos faltantes y tapados por la ropa** (forma de busto/pezón/areola, abdomen/ombligo, glúteo, caderas, piernas). NO son plantillas para reconstruir el cuerpo 3D ni textura final por sí solas. |

Reglas de este inventario:

- **Revisar todas siempre**. El agente debe abrir el índice y las imágenes de
  cada grupo al comenzar cualquier tarea de modelado o copia; no puede cerrarse
  en una sola foto como ocurrió con la 04. Las referencias que no sean maestras
  de cámara se usan para construir la forma, comprobar proporciones y validar la
  coherencia entre poses; no se descartan.
- **Una maestra de textura, varias de forma**. La foto que el usuario indique
  como maestra fija la pose, cámara y píxeles a copiar. Las demás referencias
  siguen siendo obligatorias para corregir y validar la malla antes y después.
  Si no hay maestra designada, preguntar cuál usar; no elegirla en silencio.
- **Misma ubicación para los originales**: todo archivo de referencia que se
  reciba o genere como fuente se guarda intacto bajo
  `docs/references/imagenes/` (puede llevar subcarpeta por conjunto, como
  `imagenes/elfa_poses/`). Los overlays, reescalados, recortes y mapas de
  `docs/media/3d/` no son originales. No guardar referencias solo en adjuntos,
  `build/`, la raíz del proyecto o junto a renders descartables.
- Al agregar una referencia: copiar el archivo original sin recompresión ni
  edición, verificar que abre y decodifica, y añadir al índice ruta, grupo,
  tamaño, SHA-256, propósito y documentos derivados. Si una medición o script
  usa otra ruta histórica, el índice indica dónde está la copia canónica; no se
  borra ninguna copia de trabajo sin actualizar el índice.
- En cada reporte de pasada escribir una línea de **cobertura de referencias**:
  qué grupos se revisaron y qué aportó cada uno a la geometría, pose, textura o
  validación. No se permite informar «listo» sin esa cobertura.

## Procedimiento obligatorio

### 0. Usar primero la herramienta de medición del propio proyecto

La app ya incluye un worker nativo ONNX Runtime C, `dist/measure/TrazoMeasure.exe`
(menú 2D → «Medir referencia (ONNX nativo)»). Para cada referencia nueva se
ejecuta primero ahí y se conservan su máscara de persona y su JSON de contorno:

`TrazoMeasure.exe dist/measure/birefnet-general-lite.onnx <referencia> <mask.bmp> <measure.json>`

Esto evita rehacer la silueta con scripts ad hoc y mantiene una sola fuente de
máscara/contorno del proyecto. El worker nativo actual cubre BiRefNet (máscara y
contorno); pose RTMW, SAM 2 y Depth Anything V2 aún son etapas Python de
investigación. Si un paso necesita esas etapas, se documenta que no está en la app
nativa; no se ignora la medición nativa que sí existe. En la pasada de la
referencia 04, el worker nativo dio 709 602 px de máscara y 1 371 filas de
contorno, con IoU 0,99967 frente a BiRefNet Python (231 px de diferencia).
Salida archivada: `docs/references/native_measure_ref04.json`.

### 1. Leer y fijar la fuente

- Abrir el índice y revisar **todos** los grupos listados arriba; anotar en la
  bitácora los aportes concretos de cada uno al trabajo actual.
- Abrir la referencia a resolución nativa y revisarla completa antes de tocar la
  malla: color, todas las marcas, pelo, pliegues, contornos, expresiones y zonas
  tapadas.
- Guardar la imagen de trabajo y anotar su ruta, hash, tamaño y la pose.
- Si el usuario ya nombró una referencia o un conjunto, usar ese. No cambiar a
  otra sin pedirlo. Si hay varias poses, cada una se trata por separado; no se
  promedian ni se descarta ninguna sin permiso.

### 2. Primero geometría; nunca textura sobre una pose incompatible

La malla debe tener la misma pose, encuadre y proporciones que la referencia
maestra. Hay dos caminos admisibles:

- **A. Rig + pose:** construir o aplicar un rig, posar la malla para imitar la
  referencia y verificar hombros, codo, muñeca, caderas, rodillas, tobillos,
  silueta y encuadre con una superposición.
- **B. Reconstruir la malla desde la referencia:** usar su silueta y profundidad
  para generar la superficie; no forzar una malla ya posada de otra manera.

Antes de seguir, la superposición malla/referencia debe coincidir en las zonas
que se van a texturizar. Si la geometría no coincide, **detenerse ahí**: no hacer
una bake parcial, recortar solo unas zonas ni «aproximar» con filtros. Se informa
del bloqueo concreto y se hace el trabajo de rig/reconstrucción.

### 3. Un solo mapeo y todos los píxeles pedidos

- Usar una única transformación de referencia → superficie/UV (cámara calibrada
  o reconstrucción). No usar varias transformaciones locales para corregir solo
  algunas marcas.
- Copiar los píxeles originales **sin igualar color a MPFB**, sin contraste
  local, sin detector de marcas, sin quitar pliegues, sombras, pelo o pezones.
- Solo se permite quitar el fondo que queda fuera de la silueta.
- Si el usuario pide recentrar marcas, aplicar exactamente los desplazamientos
  que indique a esas marcas y a ninguna otra; registrar píxeles o vectores.
- Nada de elegir islas, zonas, componentes compactos ni recortes por «calidad».
  El agente no decide qué detalle se conserva.

### 4. Horneado real en la malla

- La textura debe quedar horneada en un **UVMap real** de la malla, con el
  material final usando UV y no coordenadas de pantalla (`Window`/cámara).
- Conservar el shader original de MPFB (subsuperficie, brillo, etc.) y sustituir
  solo la textura/canal difuso que corresponda.
- La textura debe permanecer unida a la piel al rotar la cámara. Si es solo un
  decal de pantalla, no cumple.

### 5. Verificación antes de decir que está hecho

Obligatorio renderizar y revisar:

1. vista con la cámara de la referencia;
2. al menos una vista girada 25–45°;
3. superposición visual de las marcas solicitadas (misma posición en el
   render);
4. búsqueda de eco, doble contorno, dobles pezones/ombligo, bandas, costuras
   rectangulares, manchas de color y detalles que no estaban en la fuente.

Si falta una marca pedida o hay artefactos, el estado es **PARCIAL** o **FALLIDO**.
No se dice «terminado», «completo» ni «todos los detalles». Un intento fallido
se revierte o se marca como no válido; no se deja como solución.

### 6. Informe y archivos

Cada pasada debe registrar en `docs/`:

- referencia maestra y hash;
- método de correspondencia de pose (rig/reconstrucción);
- transformación/offsets exactos y qué marcas se movieron por instrucción del
  usuario;
- textura horneada, escena `.blend`, renders frontal y girado;
- qué se verificó y qué sigue fallando.

El .blend final solo se anuncia como resultado cuando las comprobaciones pasan.
Las escenas antiguas `mpfb_base10_detalles_uv.blend` y
`mpfb_base10_detalles_baked.png` son intentos parciales **no válidos** según esta
norma; no presentarlos como copia fiel ni como punto de partida para engañar.

## 7. Criterios objetivos de aceptación (no basta «se ve bien»)

Sin mediciones guardadas no hay pase. La referencia maestra fija la resolución
de comparación. Salvo que el usuario apruebe otros umbrales, para las zonas que
se van a texturizar:

- **Geometría / silueta:** IoU de la máscara recortada a la zona ≥ **0.97**;
  contorno malla vs referencia con error mediano ≤ **2 px** y percentil 95 ≤
  **6 px** a resolución de la referencia. Si el pelo o ropa impiden comparar ese
  borde, se mide la silueta de piel o una zona explícitamente definida; no se
  ignora el fallo.
- **Landmarks anatómicos de la zona:** error de posición ≤ **3 px** por punto
  (hombro, cadera, pezón/areola si aplica, ombligo, rodilla, etc.) usando el
  mismo marcador en ambas imágenes.
- **Textura:** cada marca solicitada debe estar presente y en la coordenada
  esperada; el error de re-proyección del mapeo ≤ **1 px**; el píxel original se
  conserva salvo el recorte de fondo. No se admiten halos, bandas rectangulares,
  dobles contornos, dobles pezones/ombligo ni cambios de identidad.
- **Rotación:** el detalle debe seguir unido a la piel en una vista girada
  25–45°, con el mismo material UV y ninguna capa de pantalla.

Se guardan las cifras, las máscaras y los renders que las respaldan. Si falta
una medición o está por debajo del umbral, el pase es **NO PASA** aunque la
imagen parezca aceptable a simple vista. El usuario puede rechazar o ajustar
los umbrales; el agente no puede declararlos superados sin datos.

### Estados permitidos

| Estado | Significado |
|---|---|
| `EN_CURSO_GEOMETRIA` | Se está igualando pose/silueta; aún no se texturiza |
| `BLOQUEADO_GEOMETRIA` | La malla no cumple el paso 2/7; no se hornea |
| `CANDIDATO_NO_APROBADO` | Geometría y UV pasan medición; falta verificación completa o aprobación del usuario |
| `APROBADO_POR_USUARIO` | El usuario confirmó expresamente el resultado |
| `INVALIDO` | Intento descartado o que distorsiona; solo historial |

El agente **no puede asignar `APROBADO_POR_USUARIO` a sí mismo**. Un candidato
que el usuario rechaza pasa inmediatamente a `INVALIDO` y no se vuelve a
presentar como nuevo.

## 8. Estado único, versiones y rollback

- Antes de tocar nada, leer [`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md). Es la única
  fuente de verdad sobre qué escena es actual, cuál está invalidada y cuál es el
  bloqueo pendiente.
- **Nunca sobrescribir la última escena aprobada** (si existe) ni los `.blend`
  que ya fueron presentados como resultado. Trabajar en copias con sufijo
  `_candidate_vNN` y registrar hashes de entrada y salida.
- Al terminar cada pasada actualizar `ESTADO_ACTUAL.md`: estado, archivos nuevos,
  archivos pasados a `INVALIDO`, siguiente bloqueo y enlace al reporte.
- Si un intento falla, aplicar rollback a la versión anterior (o dejar clara la
  candidata fallida), no seguir encima del error.
- No repetir el mismo enfoque fallido dos veces sin una causa raíz distinta y
  una medición nueva. Si dos intentos seguidos fallan en el mismo criterio, el
  protocolo obliga a detenerse y describir exactamente qué geometría falta.
- Los archivos `build/*`, renders temporales y adjuntos no son estado oficial.

## 9. Bitácora obligatoria antes y después de cada pasada

Cada pasada usa la plantilla [`pasadas/PLANTILLA_REPORTE.md`](pasadas/PLANTILLA_REPORTE.md)
y se guarda como `docs/pasadas/AAAA-MM-DD_descripcion.md`. Debe existir **antes
de editar la malla** con:

- petición literal del usuario, alcance y lo que queda fuera de alcance;
- cobertura de TODOS los grupos de referencia (tabla: revisado sí/no y aporte);
- escena de entrada, hashes y estado en `ESTADO_ACTUAL.md`;
- umbral de aceptación aplicable y método de medición;
- cambio único que se probará y criterio de rollback.

Al terminar se completan:

- tabla de mediciones (no «parece bien»);
- estado real y fallos residuales;
- archivos y hashes, actualización de `ESTADO_ACTUAL.md`;
- si no se tocó textura, decirlo expresamente.

## 10. Cómo se modifican referencias de forma multi-pose sin inventar

Las demás referencias no son permisos para reinterpretar: son restricciones.

- Construir primero la forma común a las poses: proporciones de torso, busto,
  cintura, cadera, glúteos y piernas se contrastan entre las ocho poses y las
  vistas con ropa. Si dos poses entran en conflicto, anotar el conflicto y no
  promediar en silencio ni quedarse con la que favorezca al agente.
- La referencia maestra de pose/cámara decide la textura que se copia. Las demás
  referencias pueden corregir la geometría global antes de texturizar y validar
  que no sea un apaño de una sola vista.
- No usar una TPS de pocos puntos que deforme rostro, ojos o puntos no
  relacionados. Si se deforma la malla, usar controles y pesos limitados a la
  región que los necesita, comprobar que las facciones no cambian y documentar
  el método y los parámetros. El intento TPS de cinco anclas que distorsionó el
  rostro queda expresamente prohibido como solución.
- Después de cualquier deformación hay que volver a medir la geometría contra
  la referencia maestra; los landmarks medidos antes de deformar no valen.
- Si el cuerpo de partida de la malla no puede alcanzar la referencia con sus
  morphs/rig (cabeza, busto, etc.), decirlo claramente y cambiar de base o
  reconstruir; no sustituir el problema por una textura aproximada.

## 10.b Jerarquía de rasgos acordados: no cambiar volumen por una anchura

Este bloque nace de un fallo concreto: en la pasada «corrección con medidas
recabadas» el candidato v2 bajó los errores de anchura de cintura, cadera y
pierna, pero lo hizo reduciendo el busto, los glúteos y los muslos que el usuario
había pedido mantener según las referencias sin ropa. El resultado se veía más
delgado, no más fiel. Reglas obligatorias:

1. **Rasgos duros del usuario.** Antes de tocar la malla, escribir en la bitácora
   la lista de rasgos que el usuario confirmó (p. ej. busto grande con caída,
   glúteos y muslos llenos, cintura independiente, proporciones acordadas). Son
   restricciones duras, no variables de ajuste libre. La lista activa vive en
   [`RASGOS_DUROS.md`](RASGOS_DUROS.md). Incluye expresamente **R5: la cadera no
   debe crecer tanto como las otras partes** —el ancho de pelvis crece mucho
   menos que busto, glúteos, muslos y pantorrillas, o se mantiene casi estable;
   el crecimiento de curvas no puede concentrarse en ensanchar la cadera—.
   Incluye también **R6: los senos nunca están tan separados** como en los
   candidatos anteriores; deben quedar juntos/centrados, con plenitud interna y
   línea de escote continua. Está prohibido `breast-dist-incr` positivo; cualquier
   cambio de busto se valida midiendo separación de centros de areola/pezón,
   hueco interno y ancho de tórax en 6x/8x/10x/12x y en frontal/3-4, contra las
   referencias sin ropa. Ver [`RASGOS_DUROS.md`](RASGOS_DUROS.md) R6.
   referencias sin ropa. Ver [`RASGOS_DUROS.md`](RASGOS_DUROS.md) R6.
   También **R7: todas las marcas desde debajo de los senos hasta abajo se conservan sin
   excepción y se usan para modificar la malla**. Prohibido filtrar por contraste,
   tamaño, zona o criterio propio o descartar sombras/pliegues/pelo; inventario
   completo, intervención en malla/textura UV y verificación de que faltan cero.
2. **No optimizar un proxy a costa del rasgo.** Una anchura en una fila, un
   porcentaje, una media o un error agregado no sustituyen al rasgo solicitado.
   Si para reducir un error de anchura hay que disminuir busto, glúteo o pierna,
   el candidato se rechaza aunque las cifras mejoren. No se declara «mejora» por
   haber adelgazado lo que el usuario quería lleno.
3. **Cada medida debe medir lo que se afirma.** Anchura frontal ≠ volumen ni
   proyección: para busto usar volumen, caída, perfil y pliegue inframamario;
   para glúteos, proyección sagital y perfil; para muslos/pantorrillas, contorno
   o circunferencia y ancho en varias alturas, no una sola fila. Las tres vistas
   con ropa pueden dar silueta exterior, no reemplazar la forma desnuda de las
   ocho poses. Si hay conflicto entre una anchura vestida y un volumen desnudo
   acordado, manda el rasgo desnudo y se revisa qué mide realmente la anchura.
4. **Nivel de cada grupo de referencia.** Antes de mezclar, decir a qué nivel de
   curva (6x/8x/10x/12x) corresponde cada grupo o si solo sirve de control
   cualitativo. No usar la silueta mínima de tres vistas para adelgazar las
   curvas altas ni asumir asignaciones no confirmadas.
5. **Validación multivista.** Ningún candidato se evalúa solo de frente: se
   miden y comparan busto (perfil/caída), glúteo (perfil/proyección), muslos y
   pantorrillas en varias alturas, y se enseña la comparación con las poses sin
   ropa acordadas. Una tabla de anchuras frontales no es aceptación completa.
6. **Rechazo inmediato.** Si una iteración mejora un error numérico pero reduce
   un rasgo duro, se marca `RECHAZADO_POR_USUARIO`/`INVALIDO`, se revierte al
   candidato anterior y se escribe el postmortem: qué proxy se optimizó, qué
   rasgo se perdió y qué medida correcta faltaba.
7. **La agregación no salva un fallo.** Un promedio de errores menor no compensa
   un rasgo duro peor; todos los rasgos de la lista deben cumplirse a la vez.

## 11. Qué puede / no puede decir la respuesta final

- El primer párrafo dice el estado real (p. ej. «NO PASÓ la comprobación de
  geometría; no hay textura nueva») y no los logros.
- Si no se copió textura, decirlo explícitamente. Si faltan marcas, enumerarlas.
- No usar «completo», «todos los detalles», «terminado», «resuelto» ni
  «modelo final» si el estado no es `APROBADO_POR_USUARIO` o si no se midió.
- No afirmar «hice lo que pediste» cuando se cambió el alcance, se recortó o se
  aplicó un filtro que el usuario no autorizó.
- Después de un fallo, nunca volver a presentar la versión limpia anterior como
  si fuera un resultado nuevo.
- Separar siempre: (a) cambios aplicados, (b) lo que realmente se midió, (c) lo
  que sigue falliendo o no se tocó.

## 12. Video de referencia: revisar el clip completo, marcas y medidas por instante

El video **no es solo una ilustración para confirmar continuidad**. Si el usuario
entrega un video como referencia, el protocolo exige tratarlo como fuente de
marcas y medidas temporales, con su propio registro. Decir «se revisó el video»
sin fotogramas, marcas y medidas es incumplir este protocolo.

### 12.1 Comprobación técnica y muestreo

- Abrir el original canónico `docs/references/imagenes/referencia_video_giro.mp4`
  y verificar con un decodificador: número de fotogramas, fps, resolución y
  duración. Estado actual verificado: **1280×720, 24 fps, 192 fotogramas**.
- Extraer al menos un contacto denso de todo el clip (no solo tres o seis fotos):
  muestreo de todos los cambios de vista y de los tramos de transición, con
  número de fotograma y tiempo. Mínimo obligatorio: cada **8 fotogramas**
  (0,33 s) más primer y último fotograma; si una marca se mueve rápido, densificar.
  Contacto actual: `docs/media/3d/referencia_video_contacto_denso_25frames.png`
  (25 fotogramas: 0,8,...,184,191). Los fotogramas derivados van a `docs/media/3d/`,
  no a la carpeta de originales.
- Revisar también las vistas concretas a resolución nativa donde una marca sea
  pequeña; un contacto reducido sirve para cobertura, no para medir píxeles finos.

### 12.2 Qué marcas seguir en el video

Para cada tramo de vista (frontal, 3/4, perfil, espalda y transiciones) se deben
enumerar las marcas observables y su visibilidad: contorno exterior, escote y
bordes de la prenda, cintura, ombligo/abdomen si se ve, pliegue inframamario y
caída del busto, caderas, glúteos, abertura/falda, rodillas, pantorrillas,
contorno del pelo y accesorios. No inventar marcas tapadas: registrar
`oculta`/`no visible`. Las marcas que aparecen solo en ciertos ángulos se
anotan con el rango de fotogramas donde son fiables.

### 12.3 Medidas y registro obligatorio

Por cada instante muestreado (o por cada cambio de vista) guardar en
`docs/references/video_measurements.json` o tabla equivalente:

- `frame`, `tiempo_s`, vista/orientación y fase del giro;
- coordenadas de cada marca seguida (`x,y` a resolución del video) con
  visibilidad y confianza;
- medidas asociadas: anchuras en niveles, perfil/profundidad si se mide,
  ángulos de hombro/cadera, proporciones relativas y su normalización;
- si un valor es interpolado entre fotogramas, marcarlo `interpolado`; no
  presentarlo como observado;
- qué medida del video coincide o entra en conflicto con cada still/pose; los
  conflictos se documentan, no se promedian en silencio.

El video es útil para resolver continuidad de volumen, silueta lateral, caída y
movimiento de tela; no es una verdad física ni métrica absoluta. Sus medidas se
normalizan por pose/escala y no sustituyen la referencia maestra de píxeles.

### 12.4 Estado actual del video (no confundir con revisado)

Hasta ahora había **6 fotogramas** aislados (`build/video_ref/ref_frame_*.png`) y
contactos de tres vistas, pero **no existía un registro de marcas ni medidas
temporales del video**. Se agregó el contacto denso de 25 fotogramas; eso mejora
la cobertura, pero **las marcas y medidas del video siguen pendientes de
producción**. Cualquier reporte debe declarar: fotogramas inspeccionados,
fotogramas medidos, marcas seguidas y medidas producidas; si faltan, el trabajo
está PARCIAL.

## Lista de prohibiciones concretas que ya fallaron aquí

- Usar MPFB en A-pose para una referencia sentada.
- Proyectar solo el torso con máscara alfa y llamarlo «todo el 2D».
- Extraer solo areolas y ombligo y llamarlo «todos los detalles».
- Detectar componentes por color/contraste y descartar los que parecían sombra.
- Igualar el color al albedo de MPFB y presentarlo como píxeles originales.
- Realzar contraste/CLAHE/high-pass para hacer visibles detalles que faltaban.
- Cambiar todo el material de MPFB por un Principled nuevo y no verificarlo.
- Volver a la versión limpia tras un fallo y presentarla como avance.
- Seguir trabajando sobre una escena marcada INVALIDO; mostrarla como resultado
  actual o seguir deformándola sin rollback.
- Aceptar una pose sólo porque «se ve parecida» sin medir; ignorar las
  referencias que no son la 04.
- Llamar «todos los detalles» a una proyección sin haber comprobado los puntos
  de rostro, pelo, orejas, pezones, ombligo, abdomen, cadera y piernas.
- Reducir el video a «continuidad» o a tres/seis capturas sin muestreo temporal,
  marcas ni medidas JSON; ignorar las vistas que solo aparecen en el video.
- Mejorar anchuras frontales reduciendo busto, glúteos o piernas acordados; usar una sola anchura como si midiera volumen; optimizar un promedio y ocultar que un rasgo pedido empeoró.

## Chuleta antes de responder

[ ] ¿Abrí el índice y revisé TODOS los grupos de referencias?  
[ ] ¿Guardé los originales nuevos en `docs/references/imagenes/` con su registro y SHA-256?  
[ ] ¿Dije qué aportó cada grupo a geometría, pose, textura o validación?  
[ ] ¿Revisé el video con contacto denso y registré marcas/medidas por fotograma (o declaré pendiente)?  
[ ] ¿Leí `docs/ESTADO_ACTUAL.md` y no estoy iterando sobre una escena INVALIDO?  
[ ] ¿Creé el reporte con la plantilla ANTES de editar la malla?  
[ ] ¿Leí la referencia a resolución completa?  
[ ] ¿Listé los rasgos duros acordados y comprobé que NINGUNO empeoró (busto, glúteos, piernas, cintura independiente)?  
[ ] ¿Medí volumen/perfil, no solo una anchura frontal, y comparé contra las poses sin ropa?  
[ ] ¿Medí IoU, borde y landmarks contra los umbrales del paso 7? Si no pasan: ¿me detuve sin hornear?  
[ ] ¿Usé un único mapeo y píxeles sin retoques?  
[ ] ¿Se hornearon en UV real y giran con la malla?  
[ ] ¿Rendericé vista frontal y girada y comparé todas las marcas?  
[ ] ¿Mi respuesta dice solo lo que verifiqué, sin «completo» si es parcial?  
[ ] ¿Actualicé `docs/ESTADO_ACTUAL.md`, la bitácora y los hashes de salida?  

## 13. Validez de medida, semántica de targets y regresiones

Auditoría completa: [`AUDITORIA_ERRORES_PROTOCOLO.md`](AUDITORIA_ERRORES_PROTOCOLO.md).

- **13.1 Semántica del target.** Antes de usar un nombre de morph, leer qué hace y
  comprobar su dirección con una prueba pequeña/render. `breast-dist-incr` aumenta
  la separación entre senos, no el tamaño; usarlo «para agrandar» fue un error E2.
  No se aplica ningún target cuyo efecto no se haya comprobado.
- **13.2 Medida válida.** Cada medida define magnitud, unidad, método, escala y ROI.
  Una anchura a fila fija no es «cintura anatómica» si la anatomía cambia de altura;
  usar mínimo anatómico/landmark, no un proxy que cambia de significado (error E4).
  Antes/después con el mismo script, versión, resolución y calibración.
- **13.3 Regresiones obligatorias.** Cada cambio declara objetivo y guardas
  (R1–R6 y otras). Si una guarda empeora fuera de tolerancia, se rechaza aunque el
  objetivo numérico mejore. Un promedio no compensa un rasgo duro empeorado.
- **13.4 Una variable por iteración.** Un cambio/hipótesis, hashes de entrada/salida,
  misma medición. No atribuir causalidad a múltiples cambios simultáneos.
- **13.5 Del dato a la decisión.** Toda tabla debe terminar en promotor/rechazo y
  qué falta; una medida sin consumidor o sin umbral no cuenta como evidencia.
- **13.6 Antipatrón «medir más».** Más números no arreglan un objetivo mal
  planteado. Cada medición nueva debe indicar qué forma/rasgo decide y cómo.

## 14. Herramientas propias y alcance de reconstrucción

- **14.1 TrazoMeasure primero.** Para cada referencia se ejecuta el worker nativo
  `dist/measure/TrazoMeasure.exe` (o el menú de la app) y se conservan su máscara y
  JSON de contorno. Python/RTMW/SAM/Depth son etapas complementarias y debe decirse
  cuál no está todavía en la app nativa. No rehacer a mano una silueta ya medida
  por la app (error E3).

- **14.1.b Opciones de mejora de la app = decisión del usuario (instrucción expresa
  2026-12-21).** Cuando detecte que la app no tiene una capacidad necesaria
  (pose, SAM, profundidad, comparación de vistas, ayuda a modelo, etc.) DEBO
  detenerme antes de modificarla y presentar al usuario **opciones concretas**
  para elegir. Cada opción debe indicar: qué añade a la app, qué problema del
  trabajo resuelve, coste aproximado (tiempo/tamaño/dependencias), riesgo y si
  necesita pesos/modelos externos. Debo recomendar una con motivo, pero no
  implementar la ampliación hasta que el usuario elija. No reemplazar en silencio
  una mejora de app por un script Python externo; sí puedo usar lo ya existente
  mientras la decisión está pendiente. Registrar la decisión y la opción elegida
  en la bitácora.
- **14.2 Relieve 2.5D ≠ cuerpo 3D.** Una malla hecha de silueta + Depth Anything
  + textura original puede pasar la silueta frontal (medir IoU/MAD), pero está
  abierta por detrás y tiene peines en bordes/oclusiones. Se etiqueta `2.5D/no
  cerrada`; no se presenta como personaje 3D completo. Para cerrar hay que construir
  laterales/espalda con las demás poses y el video, y validar rotación.
- **14.3 Construir desde la referencia si MPFB no alcanza.** Si la forma real de
  busto/glúteo/pierna no se obtiene con morphs, se reconstruye la superficie
  (depth/silueta/multivista) en lugar de seguir ajustando números; declarar qué
  información monocular es aproximada.

## 15. Rechazo del usuario, fuentes y alcance

- **15.1 Rechazo del usuario = INVALIDO.** Si el usuario dice «no se parece», el
  candidato pasa a `RECHAZADO_POR_USUARIO/INVALIDO` hasta identificar y medir la
  diferencia concreta. No se argumenta con porcentajes que no miden el parecido.
- **15.2 Jerarquía de fuentes por fase:** (1) maestra de pose/cámara: píxeles y
  silueta exacta; (2) poses sin ropa: volumen/forma de busto, glúteo y pierna;
  (3) video: perfil, transición y volumen temporal; (4) tres vistas azul/rosa:
  proporciones globales y ropa. Todas se revisan; ninguna se sustituye por la cómoda.
- **15.3 Material.** Antes de cambiar un shader/material, guardar el original y
  probar regresión en color/superficie (BGR/RGB, color space, licuado). Un cambio
  de material no puede alterar el resto del personaje sin documentarse.
- **15.4 TPS/controles.** Prohibidas deformaciones con pocos anclas que deformen
  rostro o zonas no objetivo; usar campos/controles locales, validar zonas de guarda
  y volver a medir después de cualquier deformación.

## 16. Cierre de pasada y narrativa

Actualizar `ESTADO_ACTUAL.md`, el reporte, métricas, hashes y la próxima decisión.
Si no hay cambio verificado de modelo, decirlo. No usar «terminado/completo» ni
atribuirse aprobación. Revisar errores de esta auditoría al empezar cada pasada;
la lista de causas raíz está en `AUDITORIA_ERRORES_PROTOCOLO.md`.


## 17. Asignación de fuentes (corrección expresa del usuario)

Las ocho poses sin ropa fueron entregadas para **sacar los detalles anatómicos faltantes de las otras referencias**, no para intentar reconstruir un cuerpo 3D desde ellas. Para el 3D está el **video de giro**, junto con las tres vistas y las referencias vestidas. Por tanto:

- los relieves `ref04_relief*`, los hulls del video y las marcas anatómicas son **trabajo activo de la línea de base anatómica femenina**, no un personaje final ni el entregable completo; no se archivan ni se descartan;
- el modelo 3D se reconstruye/ajusta con el video y las referencias vestidas;
- las referencias desnudas solo aportan detalles de anatomía/volumen faltantes (busto, unión central, areola/pezón, abdomen/ombligo, glúteos, caderas, piernas) para corregir esa forma;
- si falta un detalle tapado por la ropa, se busca en las poses desnudas; no se inventa y no se usa la foto desnuda como textura completa del personaje.

## 18. Uso operativo de la aplicación (obligatorio)

La app no es opcional ni un adorno: es parte del flujo de trabajo. Detalle de uso
y límites en [`COMPARADOR_MULTIVISTA_APP.md`](COMPARADOR_MULTIVISTA_APP.md) y
[`MEDICION_NATIVA_C.md`](MEDICION_NATIVA_C.md).

### 18.1 Medir cada referencia con TrazoMeasure

- ejecutar `dist/measure/TrazoMeasure.exe` (o el menú **2D → Medir referencia
  (ONNX nativo)**) sobre la imagen original o su recorte de trabajo:

  `TrazoMeasure.exe dist/measure/birefnet-general-lite.onnx <referencia> <mask.bmp> <measure.json>`

- guardar la máscara y el JSON en `measure_output/`; conservar junto al reporte
  de la pasada sus hashes y la ruta. La máscara nativa es la fuente de silueta
  para el hull, recortes y comparaciones; no rehacerla a mano en Python.
- El JSON nativo contiene: `width`, `height`, `foreground_px`, `bbox`, `centroid`,
  `max_row_width_px`, `max_row_width_y`, `rows` `[y,x0,x1]` y
  `bands_pct_height` (21 bandas, cada 5% de altura).
- En la pasada de construir el hull del video, esta máscara/data es entrada
  obligatoria; si se usa una máscara Python complementaria (RTMW/SAM/Depth) se
  documenta por qué y se compara con la nativa (IoU/borde).

### 18.2 Validar vistas con TrazoCompare

- ejecutar `dist/compare/TrazoCompare.exe <referencia> <render_modelo> <reporte.json>
  [máscara_referencia.bmp] [máscara_modelo.bmp]`, o usar **2D → Comparar vistas:
  modelo vs referencia** (pide frontal, perfil y espalda).
- Por defecto la referencia se enmascara con la máscara nativa que produce el
  worker; el render se segmenta por color de fondo uniforme. Si el render tiene
  fondo complejo, suministrar sus máscaras como argumentos 4 y 5.
- La normalización del comparador (alto de bbox a 512 px, centro X, borde
  superior) se declara en cada reporte. No sustituye la alineación real de pose:
  sirve para comparar siluetas equivalentes.
- Se comparan como mínimo **frontal, perfil y espalda** del render contra su
  recorte del video; si alguna vista no tiene referencia fiable se escribe
  «no disponible», no se omite en silencio.
- El reporte JSON guarda IoU, error de borde mediano y p95, y `bands_ref`/
  `bands_model` (21 bandas normalizadas). Los umbrales del paso 7 se aplican a
  esas cifras: **IoU ≥ 0,97, borde mediano ≤2 px, p95 ≤6 px** para aprobar una
  vista.
- La app no modifica ni esculpe mallas: mide y reporta. La decisión de promover
  o rechazar un candidato sigue requiriendo cumplir todos los rasgos duros y la
  revisión del usuario.

### 18.3 Si la app no alcanza: dar opciones, no improvisar

Cuando falta una capacidad (pose RTMW, SAM 2, profundidad, etc.) se aplica la
regla 14.1.b: presentar al usuario opciones concretas con beneficio, coste y
riesgo y esperar elección antes de ampliarla. La limitación actual conocida es
que la app nativa cubre BiRefNet + medición de contorno/bandas + comparación de
siluetas; **pose RTMW, SAM 2 y Depth Anything V2 todavía son etapas Python**.

### 18.4 Evidencia obligatoria en la bitácora

Toda pasada que use la app debe registrar:

- ruta de los ejecutables usados y, si se conoce, su hash;
- referencias/render usados y salida `measure_output/` o `compare_output/`;
- métricas por vista (IoU, borde mediano/p95, bandas) y si pasan o no el umbral;
- si una comparación no pudo hacerse o se usó una herramienta Python alternativa.

Sin estas líneas, la pasada no se considera completa y no puede presentar al
modelo como validado.


## 19. Preflight de mejoras de la aplicación ANTES de iniciar el proceso

Al comenzar cada pasada de modelado/medición, antes de editar mallas, elegir
método o lanzar scripts, el agente debe:

1. Revisar qué capacidades ya tiene la app (`TrazoMeasure`, `TrazoCompare`, menú 2D)
   y cuáles harían falta para esta pasada (pose RTMW, SAM 2, Depth, comparación de
   vistas, etc.).
2. Presentar al usuario **antes de iniciar** una lista breve de mejoras posibles de
   la app, aunque no sean imprescindibles. Cada opción: qué añade, qué problema
   resolvería en esta pasada, esfuerzo/coste, riesgo/licencia y recomendación.
3. Esperar su elección: implementar lo aprobado o dejarlo anotado como opción no
   elegida. La regla 14.1.b sigue vigente: no ampliar la app por cuenta propia.
4. Registrar en la bitácora de la pasada: «Mejoras de app propuestas al inicio» y
   la decisión del usuario (o «ninguna; se continúa con lo existente»).
5. Solo después iniciar el siguiente paso. Si el usuario ya trae una opción elegida
   de una conversación inmediata, registrarla y continuar sin preguntar otra vez.

Esta evaluación previa es obligatoria incluso cuando se pueda avanzar con lo que
ya existe; la falta de una opción aprobada no bloquea el proceso, pero debe quedar
claro qué límites tiene la herramienta actual.


## 20. Puerta de alcance: dos capas legítimas e inseparables

El proyecto es un **generador de personajes editables y vestibles a gusto** que
necesita una **base anatómica femenina completa y reutilizable**. Antes de
cualquier edición o investigación, la pasada debe pasar esta puerta:

1. Crear el reporte con `docs/pasadas/PLANTILLA_REPORTE.md` y rellenar primero
   **COMPROBACIÓN DE ALCANCE**: `Tipo de objetivo` (`BASE_ANATOMICA` o
   `PRODUCTO`), fase 0–5 del plan, historia de usuario u objetivo anatómico,
   entrega verificable, prueba de aceptación, herramientas reutilizadas y
   `Resultado de la puerta: PASA`.
2. Ejecutar `python tools/check_scope.py <reporte.md>`. Debe salir código 0
   (`SCOPE_GUARD: PASA`). Un código 2 prohíbe editar hasta corregir la pasada.
3. Si es `BASE_ANATOMICA`, declarar qué **activo reutilizable** deja la pasada y
   cuál es su **integración en el generador**. El hull, el relieve y las marcas
   de la elfa son entradas activas de esta capa; no son el objetivo final.
4. Si es `PRODUCTO`, la verificación debe ser una capacidad real del usuario en
   la app y de punta a punta.
5. Si no encaja en ninguna capa/fase, parar y presentar opciones al usuario.
6. Tras el trabajo, actualizar `ESTADO_ACTUAL.md` con la evidencia y volver a
   ejecutar el verificador.

### Reglas que impiden desviarse

- La línea anatómica **no se archiva**: relieve, hull, marcas y R1–R7 son
  requisitos mientras se construye la base femenina. No se permite descartarlos
  ni convertirlos en excusa para no entregar la base editable.
- Tampoco se permite quedarse en el laboratorio: cada avance anatómico debe
  registrar qué activo base deja y cómo se integrará en el generador.
- La aprobación la da el usuario; el agente no se autopromueve.
- «El render salió bonito» o «el IoU pasó» no cuentan por sí solos como entrega;
  se exige activo reutilizable (base) o capacidad de usuario (producto).

## 21. Los detalles son información; aplicar las marcas 2D es prioridad

**Cuantos más detalles reales tenga el modelo, más fácil es avanzar.** Las
marcas 2D de las referencias —pliegues, ombligo, línea central, sombras de
unión, manchas, contornos y cambios de superficie— son puntos de comparación
para corregir la forma, la textura y la correspondencia entre vistas. Un modelo
sin ellas no permite comprobar esos detalles y obliga a trabajar a ciegas.

Por tanto:

- en la línea `BASE_ANATOMICA`, **aplicar todas las marcas 2D a la malla es
  prioridad operativa**, no un detalle cosmético que se pueda posponer;
- se transfieren todas a geometría o textura UV real y se usan para modificar
  la malla; no basta con listarlas ni con una superposición de pantalla;
- las marcas de la zona inferior (R7) no tienen excepción; se conservan todas y
  se verifica el inventario de entrada frente a las atendidas;
- no se filtran por contraste, tamaño, zona o criterio propio; no se eliminan
  sombras, pliegues ni pelo;
- solo se puede retrasar una marca si la alineación geométrica todavía no la
  sostiene; en ese caso se documenta el motivo y queda como siguiente acción
  prioritaria, no se descarta;
- una vez que la geometría permite colocar las marcas, no se posponen por
  pulidos que no añaden información al modelo;
- cada pasada de base anatómica debe declarar en su reporte:
  inventario total de marcas 2D, aplicadas y pendientes (con motivo).

La puerta `tools/check_scope.py` exige un campo de estado de marcas 2D en las
pasadas `BASE_ANATOMICA`.
