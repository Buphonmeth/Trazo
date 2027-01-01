# Referencia de cuerpo de tres vistas (2026-12-21)

> **Nivel objetivo:** esta referencia se toma como el nivel **intermedio 9x**,
> punto medio entre el mínimo 6x y el máximo 12x. 6x y 8x deben quedar por
> debajo de ella; 10x y 12x por encima. La calibración de tamaños, caída y
> proporciones de cadera/glúteo/pierna se hace contra 9x = referencia.


Archivo: `docs/references/referencia_giro_3vistas.png` (1024×1024, tres paneles:
frontal, perfil y espalda). Rejilla de perfil: `docs/media/3d/reference_perfil_grid.png`.

## Medidas de perfil (px originales, aproximadas ±8)

| Punto | y |
|---|---:|
| Inicio superior del volumen | ~238 |
| Proyección máxima | ~300 |
| Polo inferior | ~338 |
| Cintura | ~372 |
| Glúteo, máxima proyección trasera | ~455 |

- Altura del volumen mamario: ~100 px. Segmento inferior
  (proyección máxima→polo inferior): ~38 px = **38 %** del volumen; el superior
  ~62 px = 62 %. El polo inferior es corto, lleno y redondeado.
- El pecho se separa de la pared del tórax claramente en la vista lateral; el
  segmento inferior cae por debajo de la zona de máxima proyección.
- Glúteo: redondeado y continuo, sin escalón entre espalda, cadera y muslo.
- Piernas: muslo lleno, rodilla más estrecha, pantorrilla con forma y tobillo
  afinado; en la vista trasera las piernas se ven juntas y los glúteos redondos.

Estas medidas se tomaron sobre una ilustración en 3/4/giro, no sobre un modelo
3D. Se usan como guía visual; la cámara y el vestido introducen error.

## Prueba Cloth + Pressure con esta referencia

Malla cerrada en forma de gota (`tools/breast_cloth_probe.py`):
- UV sphere deformada a óvalo/gota; vehículo inicial rx 0,095, ry 0,085, rz 0,100;
- grupo de pin **solo en la caperuza posterior-superior** (parte que se une al
  tórax), pin_stiffness 0,65;
- Cloth: masa 2,2, tensión/compresión 2,2, cizalla 1,4, flexión 0,15,
  quality 8;
- Pressure activado, `uniform_pressure_force=80`, volumen calculado de la malla;
- gravedad por defecto, 110 fotogramas horneados.

Resultado en la prueba aislada: `docs/media/3d/breast_cloth_probe.png`.
El volumen pasa de zmin 1,037 a zmin 1,006 (~31 mm de descenso del polo
inferior) y se forma una gota alargada con el fondo plegado. Presión baja (3–11)
colapsaba la membrana; con rigidez 6 la caída era solo de 5 mm. Esta prueba aún
NO está integrada al personaje: falta trasladar el resultado horneado a la malla
del pecho y verificar contacto con el tórax.


## Integración v7: Cloth + Pressure horneado en el personaje

- `tools/blender_breast_cloth_bake.py` construye una malla UV cerrada en forma de
  gota, fija la caperuza posterior-superior (`pin`), aplica Cloth + Pressure y
  hornea 110 fotogramas. Genera `assets/cloth/breast_<6,8,9,10,12>.json`.
- Ajuste final: masa 0,9·f³, tensión/compresión 2,2, cizalla 1,4, flexión 0,15,
  pressure 150. Tras hornear: 90 pasadas de suavizado Laplaciano (λ=0,40) para
  quitar el pliegue de la costura de tela, simetrización izquierda-derecha y
  factor de tamaño 1,23. Objetivo 9x = referencia (intermedia).
- `tools/blender_vrm_render.py` ya NO deforma el pecho con campos manuales:
  aplana el monte VRM original (amp=-0,12), crea dos objetos `BreastClothL/R`
  desde los JSON horneados, les asigna el material de piel y coloca las areolas
  sobre su superficie (dirección infero-externa; radio 10,5 mm).
- El pecho deja de formar parte de la deformación del tórax: el torso no se
  escala ni se arrastra; los únicos vértices del pecho son los de las mallas
  Cloth horneadas. No hay bulto debajo.
- A 9x: z local de la malla -0,1155..0,0515 (altura ~16,7 cm con escala 1,23),
  objeto en z=1,185 → polo inferior z≈1,043 y borde superior z≈1,248. Pezón
  recolocado en x≈±0,084, z≈1,169. Medida de referencia: polo inferior y≈338,
  cintura y≈372; el resultado está pendiente de validación visual fina.
- Se regeneraron las 32 imágenes BMP/PNG y los blends con los pechos Cloth.
