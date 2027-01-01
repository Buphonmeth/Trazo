# Módulo 3D profesional (preparación)

El busto 3D actual es un **prototipo**: cabeza procedural, luz por vértice,
pelo y torso 2.5D. Este documento define el módulo que lo sustituirá sin
romper el resto de la app.

## Objetivo

Un estudio 3D completo para el avatar:

- cuerpo completo con malla, esqueleto y pesos;
- rostro con blendshapes y ojos;
- pelo por tarjetas y ropa con simulación ligera;
- iluminación de estudio y materiales;
- cámara orbital, turntable y exportación;
- integración con `CharSpec`, `PhotoTraining` y el entrenamiento de pose.

## Arquitectura propuesta

```
app/src/main/c/
  pro3d.h          API pública del motor
  pro3d_mesh.c     mallas, LOD y carga de assets
  pro3d_rig.c      esqueleto, poses y pesos
  pro3d_light.c    luces, sombreado y materiales
  pro3d_camera.c   órbita, encuadre y proyección
  pro3d_export.c   PNG, turntable y glTF
  screens_pro3d.c  UI del estudio
```

`pro.c` actual queda como **fallback** de bajo coste. El nuevo módulo no debe
depender de `screens_*`; recibe un `Pro3DScene` y devuelve un framebuffer o
triángulos.

## Datos

- `CharSpec` sigue siendo la fuente de verdad del personaje.
- `PhotoTraining` aporta canon y proporciones.
- Las correcciones de pose se guardan por persona y encuadre.
- Un archivo `avatar3d` versionado guardará malla, materiales y huesos; no
  reemplaza a `CharSpec`, lo complementa.

## Fases

1. **Cámara y busto**: órbita, zoom, HUD y export PNG del busto actual.
2. **Cabeza**: malla con ojos, párpados, boca y blendshapes; pelo por tarjetas.
3. **Cuerpo**: torso, brazos y piernas; esqueleto de 15–20 huesos; pesos.
4. **Materiales**: piel, tela, pelo y metal; luz clave/relleno/rim.
5. **Ropa**: prendas como mallas o capas; ajuste al cuerpo.
6. **Animación**: poses de la biblioteca y turntable.
7. **Exportación**: PNG, hoja de vistas, glTF y ficha.

## Requisitos técnicos

- Rasterizador con **z-buffer** (no solo ordenar triángulos).
- Mallas con índices, normales, tangentes y UV.
- Shader por píxel o, como mínimo, Gouraud con normales suavizadas.
- Objetivo: 30 fps con 60–100k triángulos en 1280×860, CPU.
- Sin red; assets locales y licencia clara.
- Pruebas visuales por fase y medición de memoria.

## Lo que ya queda preparado

- `CharSpec` y la cascada de acabado.
- `ProView` con cámara, luz y shader.
- El rasterizador de triángulos y la exportación PNG.
- La pantalla Pro con modos 2D, Busto y 3D.
