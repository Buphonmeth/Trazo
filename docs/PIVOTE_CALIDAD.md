# Pivote de calidad: retirar parches 2D

## Decisión

La iteración anterior estaba equivocada: en vez de construir un personaje anime
real, se pegaban ojos/rostro 2D sobre un render MPFB realista y se añadían
mechas planas encima. Eso arruina la credibilidad del modelo y hace perder
tiempo. Esos resultados se retiraron de la app.

## Retirado

- Selector de estilos Anime/Cómic y botón de peinados anime.
- Ojos/rostro/maquillaje dibujados con Pillow sobre el render.
- Mechas planas 2.5D y atlas de pelo usados como solución anime.
- Escenas híbridas `anime_hime/cortina/capas/ondas.blend` y sus texturas.
- Scripts `anime_face_details.py`, `stylize_variants.py`, `make_anime_textures.py`.
- Renders y capturas de anime/cómic de la carpeta de assets de la app.

La app queda con la modelo realista MPFB adulta, sus proporciones, los sliders
de músculo/senos/cadera, el render paramétrico de Blender y el Catálogo de moda.

## Qué hace falta para anime de alta calidad

No se puede convertir un render realista en anime pegando detalles. Se necesita
un activo 3D anime dedicado:

1. **Base 3D anime real:** VRM/VRoid (con licencia que permita el uso comercial)
   o una malla esculpida con topología de personaje anime adulto.
2. **Cara y ojos 3D:** cuencas y párpados propios, globo ocular separado, iris
   como textura de alta resolución, pestañas como geometría/cards con alpha.
3. **Cabello 3D real:** tarjetas o curvas de pelo con texturas de mechones y
   canal alfa, capas frontal/trasera, huesos o rig de cabello.
4. **Materiales:** shader toon/cel o PBR japonés, con sombras y luces
   consistentes; nada de rostros o iris dibujados encima del render final.
5. **Anatomía y rig:** morph targets/skinned mesh para músculo, seno y cadera;
   esqueleto compatible con la pose sacada de la foto.
6. **Validación:** close-up a 1200 px sin píxeles pegados, vista 360°, pelo y
   piel en capas separadas, texturas propias y empaquetadas en el `.blend`.

## Criterio de aceptación

No se vuelve a llamar “anime” a un resultado hasta que exista una malla 3D
anime real con ojos, pelo y materiales propios. Los próximos avances se medirán
contra esa base, no contra filtros ni pegatinas.

## Próximo paso técnico

Elegir y obtener una base 3D anime con licencia (VRM/VRoid o modelo esculpido),
importarla a Blender, verificar su calidad de cerca y solo entonces conectar
variantes de cuerpo, peinados y rig.
