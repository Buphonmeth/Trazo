# Prueba de copia píxel a píxel (2026-12-21)

## Qué se intentó

En lugar de ajustar más morphs, se hizo una proyección directa de píxeles de la
referencia sin ropa 04 (`04_sentada_frontal_brazos_abajo.jpg`) sobre la malla
MPFB 10x. Se alinearon los píxeles de la referencia a la postura actual de la
malla con tres anclas de pose (hombro izquierdo, hombro derecho y centro de
cadera), se generó una textura proyectada de 900×1200 y se asignó un material
con `Texture Coordinate: Window` solo a los polígonos del torso
(2614 polígonos de 18486). Es una proyección frontal en espacio
de pantalla, no una textura UV real.

## Resultado observado

La prueba copió por píxel el color de areola/pezones, ombligo, sombras del
abdomen y del pubis en la cara frontal del torso. Sin embargo el resultado
**no es utilizable como modelo final**:

- bordes de material duros a la altura de axilas, cadera y rostro;
- la referencia está sentada y el MPFB está en A-pose: el hombro, busto y cadera
  no coinciden aunque se alineen tres anclas, produciendo estiramientos;
- el pelo/ropa/brazos de la referencia aparecen como manchas y bandas sobre la
  malla;
- las zonas laterales, espalda y perfil no tienen textura correspondiente;
- no copia geometría: pezones, pliegues, ombligo, orejas élficas o cabello no
  existen como volumen; solo copia color desde un ángulo.

## Conclusión técnica

«Copiar por píxel» no se puede hacer de forma correcta proyectando una sola
foto sobre una malla con otra pose. Para una transferencia real hace falta:

1. posar/deformar la malla para que su silueta coincida con cada referencia;
2. proyectar cada vista con cámara y UV calibrados;
3. mezclar las texturas multivista y hornear el mapa UV;
4. modelar aparte orejas, pelo y accesorios (no existen en MPFB);
5. texturas de piel/pezón/areola válidas, sin pelo ni ropa encima.

Sin esos pasos, el método «por píxel» produce artefactos, no un clon fiel.

## Archivos de la prueba

- Render: `docs/media/3d/mpfb_pixel_projection_front.png` (prueba, no final).
- Escena: `assets/blender/mpfb_texture_projection_front.blend`.
- Textura proyectada: `assets/textures/proyeccion_ref04_900x1200.png`.
- Script: `tools/blender_pixel_projection.py`.


## Segunda prueba: proyección suavizada (decal frontal)

Para corregir los bordes duros se hizo una segunda prueba:

- máscara alfa solo de piel de la referencia 04: se eliminó fondo y pelo oscuro;
- ajuste de color por canal (media/desviación) de la piel proyectada a la piel MPFB;
- máscara suave de torso en coordenadas de pantalla, con desvanecimiento arriba/abajo;
- recorte con la silueta real del render MPFB y desvanecimiento de 6 px en sus bordes;
- composición 2D final con la textura proyectada y el render original.

Resultado: `docs/media/3d/mpfb_pixel_projection_soft_preview.png`.

Mejoró respecto de la primera prueba: ya no hay bandas de polígonos ni cambio púrpura;
se copiaron por píxel los pezones/areolas, el ombligo y las sombras del abdomen.
Pero sigue siendo un **decal frontal 2D**, no una textura UV multicámara:

- queda un doble contorno/eco del busto y del costado del torso, porque la forma
  proyectada no coincide exactamente con la malla MPFB 10x;
- axilas y brazos no se texturizan;
- espalda, perfil, oreja, pelo y rostro siguen sin venir de las referencias;
- la textura no está horneada en UV ni sobrevive a un giro de cámara.

Para continuar de verdad hace falta posar la malla con un rig y repetir la
proyección por cada vista sobre UV. Esta prueba sirve para confirmar qué detalles
sí puede aportar el método y cuáles no con una sola pose.
