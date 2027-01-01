# Avatar 2D procedural

Módulo incorporado desde el paquete de Gemini (`avatar2d_completo.c`) y
adaptado a C11 y a la UI propia.

## Qué hace

- Avatar plano por cápsulas, círculos y triángulos, sin assets externos.
- Perfil serializable (`A2D1;...`) con colores, pelo, accesorio, expresión y
  proporciones.
- Animación de **idle, caminar, correr, saltar**, overlay de **saludar/hablar**
  y parpadeo.
- **IK analítico de dos huesos** para apuntar el brazo delantero.
- Física de resorte para pelo largo y bufanda.
- Eventos de paso, salto y aterrizaje.
- Render agnóstico de 6 primitivas; adaptador incluido para `Ui`.

## Calidad visual

Muestra: [`docs/media/avatar2d_sample.png`](media/avatar2d_sample.png) y
[`docs/media/avatar2d.png`](media/avatar2d.png).

**Fortalezas**

- Silueta limpia y legible a tamaño pequeño.
- Colores planos coherentes, sin ruido.
- Animación fluida y expresiva para un avatar de juego/interfaz.
- Perfil diminuto y determinista; ideal para guardar muchos personajes.
- Muy barato de dibujar (sin texturas ni mallas).

**Límites**

- Es un avatar **flat/chibi**, no una ilustración de cómic o manga.
- Vista lateral con un solo ojo; sin manos, dedos ni detalle facial fino.
- Sin línea entintada, sombreado, tramas ni pliegues de ropa.
- Pelo y accesorios son formas simples; no compite con `figure.c`.
- No sustituye la ficha PNG ni el generador ComfyUI para calidad de portada.

**Veredicto:** excelente para avatares de juego, iconos, tutoriales y
prototipos rápidos; insuficiente como imagen final de personaje para una
novela o cómic. Se puede mejorar con contorno, cabello por mechones y una
cara de tres cuartos, pero el motor está preparado para eso.

## Integración en la app

- Pantalla **Avatar 2D** en el menú `2D → Avatar 2D animado`.
- Controles de animación, pelo, accesorio, expresión, proporciones y aleatorio.
- Botón **Enviar al Estudio** para trasladar tono de piel y pelo al personaje
  procedural principal.
- Código: `app/src/main/c/avatar2d.c` y `avatar2d.h`.
- Pantalla: `app/src/main/c/screens_avatar2d.c`.

## Regenerar la muestra

```bash
python tools/build_win.py --avatar2d
build/avatar2d_preview.exe
```

El ejecutable escribe `build/preview/avatar2d.bmp`; con Pillow se convierte a
PNG y se reduce a 1280×720 para suavizar bordes.


---

## Comparativa: módulo integrado (v1) vs nuevo módulo anatómico (v2)

El archivo `Gemini/avatar2d_completo.txt` cambió a una versión **anatómica**
(`avatar2d_anatomico.c`, perfiles `A2D3`). Se revisó y se renderizó con el
adaptador de UI propio:

- Muestra v1: [`media/avatar2d_sample.png`](media/avatar2d_sample.png)
- Muestra v2: [`media/avatar2d_v2_sample.png`](media/avatar2d_v2_sample.png)
- Comparativa: [`media/avatar2d_compare.png`](media/avatar2d_compare.png)

| Criterio | v1 integrado | v2 anatómico nuevo |
|---|---|---|
| Proporción | Chibi, ~160 px, cabeza grande | Adulto, 264 px, canon 7.3–8 cabezas |
| Cuerpo | Cápsulas y círculos | Trapecios, deltoides, cuádriceps, gemelos, caja torácica |
| Lineart | No | Sí, contorno continuo |
| Cara | Un ojo, boca simple | Cráneo Loomis, dos ojos anime, nariz, oreja, cejas |
| Manos/pies | Sin detalle | Manos articuladas y pie con talón/empeine/puntera |
| Ropa | Color plano de camiseta/pantalón | 4 conjuntos: chaqueta, traje, cuello alto, casual |
| Cabello | 5 formas simples | 5 estilos con flequillo/mechones |
| Perfil | colores + 3 proporciones | 8 colores, 4 cuerpos, 4 outfits, eye_sharpness |
| Serialización | `A2D1` | `A2D3` (incompatible) |
| Animación | idle/walk/run/jump, overlay, IK | Igual, con manos y pies en el rig |
| Integración | Pantalla y menú listos | Requiere adaptar API/pantalla |
| Calidad global | 4/10 ilustración; 8/10 juego | 6.5/10 ilustración; 8.5/10 juego |

**Lectura de las muestras**

- v2 mejora mucho la **silueta adulta**, la ropa y el lineart; se ve como un
  avatar de novela gráfica o visual novel, no como un muñeco.
- v2 sigue fallando en la **cara a tamaño pequeño**: el lineart de mandíbula,
  el pelo oscuro y los ojos pequeños se leen como barba o rostro andrógino.
- v1 es más legible como icono/chibi, pero no tiene anatomía ni acabado.
- Para pantalla completa o viñeta, v2 es claramente superior; para iconos de
  32–64 px, v1 sigue siendo más claro.

**Recomendación:** adoptar v2 como módulo “Avatar 2D Anatómico” y conservar v1
como “Avatar 2D Chibi”. La integración de v2 exige:

1. Renombrar el espacio de símbolos (`A2D_*` → `A2DV2_*`) o compilarlo aparte.
2. Cambiar la pantalla a los nuevos controles: cuerpo, outfit, eye_sharpness.
3. Migrar el perfil `A2D1` a `A2D3` o mantener ambos decodificadores.
4. Sustituir el adaptador de render; las seis primitivas ya existen.
5. Revisar la cara: bajar el grosor del lineart de mandíbula y separar iris.
