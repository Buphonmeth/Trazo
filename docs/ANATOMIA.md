# Anatomía del avatar

Referencias de estudio: la búsqueda de anatomía de Pexels y la foto de espalda
de Ron Lach, que muestra la estructura muscular con luz suave.

- https://www.pexels.com/es-es/buscar/anatom%C3%ADa/
- https://www.pexels.com/es-es/foto/espalda-atras-volver-piel-9146374/

No se copian fotos al proyecto ni se empaquetan con la app: se usan solo como
estudio de volumen y luz.

## Cambios en el dibujo

- **Cintura anatómica**: el torso ya no es una recta; la cintura se estrecha
  en el punto medio y vuelve a abrir hacia la cadera.
- **Caja torácica**: plano pectoral con volumen, sombra bajo el pecho y
  esternón.
- **Clavículas**: curvas desde el esternón a los hombros.
- **Abdomen**: ombligo, inserciones sutiles y crestas ilíacas.
- **Cuello**: luz lateral, sombra bajo la barbilla y trapecio hacia el hombro.
- **Brazos**: deltoides, bíceps/tríceps y flexores del antebrazo; contornos y
  luz lateral.
- **Piernas**: cuádriceps, gemelo, vasto externo y línea del tendón.
- **Luz cilíndrica**: cada miembro tiene tono base, reflejo y sombra de borde,
  en lugar de un relleno plano.
- **Ojos**: iris y pupila a escala correcta, con brillo.

## Comprobación

- `python tools/build_win.py --app --preview --tests`
- `python tools/render_screens.py`
- `preview.exe anatomy` dibuja la figura sobre la capa base para revisar
  volumen, sin ropa exterior.
