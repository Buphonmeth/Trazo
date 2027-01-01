# Entrenamiento de silueta y cuerpo

## Por qué importa la ropa

El `Entrenamiento` de Avatar Training Suite no es una red neuronal: mide la
silueta de cada foto (anchos por bandas, hombro/cadera, cintura, torso/pierna,
pose) y promedia esas medidas. Ropa ancha, abrigos, faldas largas o armaduras
ocultan la cintura y la cadera: la silueta deja de medir el cuerpo y el modelo
aprende una forma equivocada.

Por eso el conjunto de entrenamiento debe ser de **cuerpo visible**:

- cuerpo completo, de la cabeza a los pies;
- ropa ajustada o poca ropa (baño, licra, leotardo, ropa interior) en
  referencias de adultos;
- fondo liso y figura despejada;
- pose neutra, de pie, con brazos y piernas separados del torso;
- encuadre y distancia parecidos entre fotos.

Las imágenes de detalle/retrato no deben marcar: `photo_train_paths` las
descarta si su ficha dice `detail`. En la Biblioteca marca solo las fotos de
cuerpo completo que quieras usar.

## Qué se aprende y qué no

`photo_apply_training` solo escribe:

`heads`, `build`, `shoulder`, `waist`, `hip`, `chest`.

No toca `outfit`, `palette`, `hair`, `skin` ni la pose final. La ropa es una
capa independiente: primero se aprende el cuerpo con las referencias ligeras,
después se elige el vestido, la armadura, el abrigo, etc. en el Estudio o con
`Look`.

## Filtro de calidad añadido

Antes, si `photo_auto_joints` fallaba, se usaba un esqueleto neutro y la foto
contaba igual para el promedio. Eso metía un cuerpo genérico en el modelo.

Ahora se descarta una foto cuando:

- no se detecta silueta con `photo_auto_joints`;
- `heads` queda fuera de 5–10;
- hombro/cadera fuera de 0.80–1.90;
- cintura/cadera fuera de 0.45–1.15;
- torso/pierna fuera de 0.60–2.20;
- la confianza es menor que 0.45.

`entrenamiento.txt` incluye `fotos` válidas y `descartadas`.

## Look por referencia

`Look` ya no usa el canon fijo de 7,2 cabezas: analiza la referencia y aplica
su geometría al avatar (cabezas, hombro/cadera, cintura/cadera, torso/pierna,
inclinación, brazos y postura). Eso conserva variación entre referencias;
el entrenamiento promedio, en cambio, produce un cuerpo medio.

## Límite importante

El entrenamiento actual calcula **una media**. No aprende una distribución de
tipos de cuerpo ni genera variedad por sí solo. Para variedad:

1. usa `Look` sobre cada referencia (geometría individual);
2. o separa el conjunto por tipo (esbelto, atlético, curvo, robusto) y entrena
   un modelo por grupo; esa función de clústeres aún no está implementada.

Si todas las fotos se descartan, el entrenamiento devuelve error en vez de
inventar medidas.
