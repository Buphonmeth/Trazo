# Estudio Pro

Módulo de acabado dentro de la app, en la pestaña **Pro**.

## Modos

### Busto Pro (por defecto)

Retrato grande de cabeza y hombros con el motor de figura: pelo, cara, cuello,
ropa y paleta del personaje. Incluye cuatro acabados de sombra y una viñeta de
estudio. Es el modo de mayor calidad para revisar el personaje.

### 2D Pro

Reutiliza el motor de figura, la ropa, la paleta y el entrenamiento del
Estudio. Añade:

- fondo de estudio con luz direccional y viñeta;
- cuatro acabados de sombra: **Cel**, **Hatch**, **Tono** y **Plano**;
- controles de azimut, elevación e intensidad;
- botón para aplicar el modelo aprendido al cuerpo.

### 3D Busto

Busto procedural opcional:

- cabeza con malla 3D (elipsoide con mandíbula estrechada), giro e inclinación;
- pelo, cuello y torso 2.5D para conservar la silueta limpia;
- ojos, cejas, nariz y boca proyectados sobre la cabeza;
- cuatro shaders: **Suave**, **Cel**, **Rim** y **Estudio**;
- luz por vértice en la malla y degradados de luz sobre el busto;
- zoom, giro y inclinación con deslizadores.

No necesita GPU ni internet: usa el rasterizador de triángulos de la app.

## Cascada

**Cascada a todos los módulos** comparte el acabado del Estudio Pro con el
Estudio, la Galería y la Variedad. El modelo aprendido se mezcla con cada
arquetipo al 45 % en canon y al 35 % en complexión, hombros, cintura, cadera y
pecho, para que la mejora se vea sin uniformar a todos los personajes.

La fuente de verdad es el personaje del Estudio (`CharSpec`): Foto entrena,
Pro ajusta el acabado, y el resto de módulos leen el mismo perfil.

## Datos que usa

- `CharSpec`: estilo, figura, silueta, cara, pelo, ropa, paleta y tono de piel.
- `PhotoTraining`: medidas aprendidas para el botón de entrenamiento.
- Proporciones anatómicas y paletas del Estudio.

## Límites

El modo 3D es un **busto** de estudio, no un cuerpo completo en 3D. El cuerpo
completo sigue siendo el motor vectorial 2D, que conserva la ropa, las poses y
la ficha PNG.
