# Revisión de AtelierSight (Android) para Avatar Training Suite

Fuente: `Atelier-main` (Kotlin/Compose, CameraX, ML Kit Pose Detection, Room).
No es un generador de imágenes: es un **estudio de crítica visual** con cámara
en vivo, overlays y corrección de proporciones.

## Mecánicas encontradas

| Área | AtelierSight | Adaptación a C11/Win32 |
|---|---|---|
| Rejillas | tercios, phi, espiral áurea, simetría dinámica, centro | **Hecho:** tercios, phi y centro (`atelier.c`) |
| Perspectiva | 1/2/3 puntos, horizonte, densidad de rayos | Pendiente (dibujo de líneas) |
| Canon | humano 8/7.5/curva/5.5, Loomis; anime 7/6.5/5.5/chibi 2.5 | **Hecho:** 6 canons + chibi recortado |
| Valores | gris, squint, Notan 2, terminador, poster 3/5 | **Hecho:** gris, Notan, 3 y 5 valores |
| Color | cuantización median-cut, cálido/frío, saturación, distribución de hue | Pendiente (la API Nekos ya da paleta) |
| Figura | ML Kit 33 puntos + silueta; 15 joints; alturas, hombro/cadera, cintura, inclinaciones, plomo | **Reutilizado:** `PhotoRef`/`PhotoAnalysis` de la app |
| Corrección | joints objetivo por canon, informe por zonas, líneas tangentes, warp/máscara, split wipe | **Parcial:** aplicar canon al CharSpec, sin warp |
| Estudio | temporizador de gesto, bóveda de críticas, hábitos | **Parcial:** temporizador en la pantalla |
| Cámara | CameraX en vivo | No aplica a Windows; se usa foto cargada |

## Lo que ya está integrado

Nueva pantalla **2D → Crítica Atelier** (`screens_atelier.c`):

- Referencia con rejilla de tercios, phi o centro.
- Filtros de valor para estudiar la imagen: color, gris, Notan, 3 y 5 valores.
- Canon seleccionable: 8H Heroico, 7.5H Natural, 7.5H Curva, 7H Seinen,
  6.5H Anime y 2.5H Chibi.
- Informe numérico: porcentaje de ajuste, cabezas medidas contra canon,
  hombro/cadera, cintura/cadera e inclinaciones.
- **Aplicar canon al avatar**: ajusta estilo, proporción, silueta, cuerpo y
  ojos del personaje procedural; después vuelve al Estudio.
- Temporizador de gesto de 2 minutos (adaptación del `GestureTimerState`).

![Crítica Atelier](media/atelier.png)

## Lo que no se puede portar directamente

- **ML Kit Pose Detection** es una dependencia Android; en Windows ya existe
  `photo.c` (detección de silueta y 15 puntos) y el esqueleto de la app. No
  tiene sentido portar ML Kit.
- **Warp de malla / máscara de errores**: es composición de bitmaps con
  controladores de joints; en C++/Win32 se puede hacer con `gfx_soft`, pero es
  un trabajo grande y separado.
- **Room/Vault**: se puede sustituir por JSON/CSV locales, como el resto de la
  app.
- **Cámara en vivo**: Windows no tiene CameraX; habría que usar Media
  Foundation o descartar la cámara en vivo.

## Relación con ComfyUI

AtelierSight **no genera personajes ni imágenes**. No puede acelerar ComfyUI ni
hará que un prompt se cumpla mejor. Lo que sí aporta es:

1. medir la referencia antes de generar;
2. elegir un canon y corregir proporciones del avatar;
3. estudiar valores y composición;
4. comparar la referencia con el resultado.

Para el problema de generación lenta/poco fiel, las opciones son distintas:
modelo SDXL/Pony/Illustrious adecuado, sampler más rápido (LCM/Lightning),
menos pasos, menor resolución y, si se quiere evitar ComfyUI, un backend local
más ligero. Nada de eso está en AtelierSight.

## Veredicto

La adaptación **sí es viable y aporta valor**, sobre todo para referencias y
corrección de proporciones. No sustituye el generador. Se ha integrado una
primera tanda funcional: rejillas, valores, canon, informe, corrección y
temporizador. Quedan pendientes las mecánicas de mayor coste (perspectiva,
espiral, paleta, warp y bóveda).
