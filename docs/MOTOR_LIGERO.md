# Motor ligero de avatares

Sustituye a ComfyUI como opción por defecto para crear avatares.

## Qué hace

- Lee la descripción y las etiquetas.
- Reconoce estilo (shojo, shonen, seinen, hentai, webtoon, noir, realista).
- Reconoce pelo (largo, corto, coleta, moño, rizado, puntas) y color.
- Reconoce ropa (vestido, bikini, armadura, chaqueta, abrigo, sudadera,
  traje, kimono, parka, mono, camisa).
- Reconoce pose (sentada, brazos arriba, mirando atrás, caminando, baile,
  pin-up, lucha).
- Reconoce silueta (curva, atlética, esbelta, robusta), piel, ojos, expresión
  y paleta.
- Aplica el resultado al `CharSpec` y lo dibuja con `figure_draw` en la misma
  pantalla, sin red, GPU ni modelo externo.

Tiempo medido: **0,0–0,1 ms** en la prueba real. ComfyUI tardaba minutos.

## Uso

1. **2D → Generar avatar** (o menú de IA).
2. Motor **Ligero (instantáneo)**.
3. Escribe, por ejemplo:
   `chica anime de pelo largo plateado con vestido rojo, sonriente, brazos arriba`
4. Pulsa **Generar avatar ligero**.
5. La vista se actualiza al instante; **Abrir en el Estudio** permite retocar.

![Motor ligero](media/ai_light.png)

## Límites

No es un modelo de difusión generativa. Es un intérprete de descripción sobre
el motor procedural:

- entiende palabras clave, no frases complejas;
- el resultado es un avatar de cómic/manga estilizado, no una ilustración
  fotorrealista;
- las poses, ropas y peinados están limitados al catálogo de `figure.c`;
- no reproduce la composición exacta de una imagen de referencia.

Para lo que sí sirve: iterar rápido, generar docenas de variantes, construir el
personaje base y después, si hace falta, usar ComfyUI o Avatar 2D para un
acabado concreto.

## ComfyUI

Sigue disponible en el mismo selector de **Motor**. No se elimina, pero deja
de ser el camino por defecto.
