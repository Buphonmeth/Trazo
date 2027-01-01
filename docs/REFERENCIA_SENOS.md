# Referencia de caída de senos: medición y resultado v6

Referencia recibida: 376×815 px, ilustración en 3/4 con vestido y brazos levantados.
Se superpuso una rejilla de 25 px (`docs/media/3d/reference_senos_grid.png`).

## Medidas aproximadas (px originales, ±8 px)

| Punto | y |
|---|---:|
| Inicio superior del volumen / clavícula | ~300 |
| Proyección máxima / zona del pezón | ~420 |
| Contorno inferior del seno | ~455 |
| Cintura más estrecha | ~548 |

- Altura vertical del volumen: ~155 px = **62 %** de la distancia clavícula→cintura.
- Segmento inferior (proyección máxima→borde inferior): ~35 px = **23 %** del volumen.
- El polo superior es más largo y está estirado; el inferior es corto, lleno y redondeado.

La referencia no sirve para una medición 3D exacta: está girada, el vestido tapa
parte del contorno y los brazos están levantados. Los valores se usaron como
proporciones guía, no como una verdad métrica.

## v6: deformación solo del tejido mamario

El fallo de la v5 era que la gaussiana abierta deformaba también el tórax por
debajo del seno (hasta z≈0,985). En v6 el peso de deformación es de soporte
compacto:

```
q² = ((abs(x)-0.055)/0.098)² + ((z-1.118)/0.118)²
si q² < 1 y y > 0.012:
    w = (1-q²)³ · xw · rampa frontal
    amp = 0.070 + (mult-1)·0.050
    escala alrededor de (±0.035, 0.045, 1.148): X 5.0·amp·w, Y 2.4, Z 2.25
    caída: co.z -= amp·w·0.055
```

- Fuera de esa elipse el bloque de seno no modifica ningún vértice del torso.
- `w` y su derivada se anulan en el borde (`(1-q²)³`), así que no hay anillo,
  escalón ni lóbulo inferior; la transición de vuelta al tórax es continua.
- La caída es una traslación ponderada hacia abajo, que se desvanece al borde:
  el tejido cae por gravedad sin despegarse del pecho.
- A 8x el pezón baja de z≈1.088 (v5) a z≈1.066 (v6): **22 mm más de descenso**,
  y pasa de x≈±0.100 a x≈±0.097. Se recoloca por ray casting.
- Se conserva el surco inguinal sutil, el grosor general de muslos/pantorrillas
  y el relieve de músculos de pierna de v4.
