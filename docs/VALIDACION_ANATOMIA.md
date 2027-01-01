# Validación anatómica antes de vestir

La app abre ahora en **Validación anatómica** (`SC_REVIEW`). También se llega
por **2D → Validación anatomica** o desde el botón **Validar anatomía** del
Estudio.

## Flujo

1. Se muestra el **modelo de estudio con traje técnico neutro**: figura adulta, maniquí
   neutro, sin anatomía sexual dibujada. No es una ilustración sexual; es una vista de
   taller para revisar proporciones.
2. El panel derecho muestra canon, hombro/cadera, cintura/cadera,
   pierna/torso, musculatura, seno, brazos, muslos, pantorrillas y cuello.
3. **Comparar con ropa** alterna entre el cuerpo de estudio y el personaje
   vestido.
4. **Guardar informe para jefes** escribe `revision_anatomia.txt` con todos
   los valores y el resultado `APTO` o `REVISAR`.
5. **Continuar a vestir** vuelve al Estudio con la ropa aplicada. La ropa es
   una capa posterior y no cambia las medidas.

## Estándar de ejemplo

Los umbrales actuales están en `screens_review.c`; son un punto de partida,
no una certificación:

- canon: 6,5–8,8 cabezas;
- hombro/cadera: 0,85–1,45;
- cintura/cadera: 0,55–0,95;
- pierna/torso: 1,05–1,75.

Pueden cambiarse cuando los jefes del proyecto definan su estándar.

## Humano femenino MPFB (MakeHuman para Blender)

La vista de estudio ya no usa el monigote 2D ni la malla Skin improvisada. Ahora
muestra un **humano femenino adulto generado con MPFB 2.0.18** dentro de
Blender 5.3 y renderizado con Cycles.

- Script: `tools/blender_mpfb_human.py`
- Escena editable: `assets/blender/humano_femenino_mpfb.blend`
- Render empaquetado: `app/src/main/assets/anatomia/humano_femenino.png` y `.bmp`
- Render de diagnóstico: `docs/media/validacion_humano.png`

La malla se generó con macros de MPFB (género 0 = mujer, adulta joven,
proporciones y peso medios). El **azul era una capa técnica de estudio, no
vestuario final**: se retiró. Ahora el cuerpo se presenta en arcilla cálida con
una cobertura técnica gris carbón, sin azul; sirve para revisar curvas y
proporciones sin exponer anatomía sexual. El rostro lleva ojos simples; el pelo
no está incluido todavía.

### Variantes de proporción anime (mujer adulta)

El panel derecho ofrece **Anime Esbelta / Anime Natural / Anime Curva / Anime
Muy Curva**. Son cuatro mallas MPFB de mujer adulta con macros de peso y
proporción moderados (sin obesidad) y morphs finos de MPFB: cabeza y ojos algo
mayores, cintura más estrecha, caderas/busto/muslos con más curva en los
niveles altos.

- Peso del set: sano; la curva "Muy Curva" se obtiene con cintura/cadera/busto,
  no con sobrepeso.
- Se eliminó la variante "Robusta" obesa del selector.
- Script: `tools/blender_mpfb_anime.py`.
- Escena editable: `assets/blender/anime_femenino_mpfb.blend`.
- Hoja comparativa: `docs/media/anime_variantes.png`.

Al pulsar una variante cambian la imagen y los parámetros del informe.
### Rostro y peinado anime

Cada variante MPFB incluye ahora:

- pelo estilo bob con flequillo y mechones laterales (geometría creada en el script de Blender);
- ojos más grandes con iris azul-verde, pupila y brillo;
- cejas y pestañas geométricas simples;
- cabeza/ojos ampliados con targets MPFB.

El intento de **cel-shading** (bandas planas en Eevee) se retiró de la interfaz porque el resultado no tenía calidad suficiente. El render activo es la arcilla natural iluminada con Cycles, ahora con mechones de pelo curvos en vez de esferas. El lineart y el morph en vivo siguen pendientes.

### Límite de esta tanda

El humano es una **base fija en pose A**: los botones de variante cambian entre
cuatro mallas MPFB ya renderizadas y actualizan las cifras, pero los sliders
individuales todavía no morphan la malla. Siguiente paso: conectar todos los
targets de MPFB a los parámetros y después pasar al vestido.

### Licencia

MPFB es GPL-3.0-or-later y se instaló como extensión local de Blender. El
render se incluye como asset de la app; antes de distribuir comercialmente hay
que revisar los términos de MPFB, MakeHuman y sus assets.

![Validación anatómica](media/validacion_anatomia.png)


### Acabado final con activos reales MakeHuman

Se instaló el paquete oficial **makehuman_system_assets_cc0** y las variantes ya
no usan ojos, pelo, cejas ni pezones geométricos superpuestos. Ahora MPFB aplica:

- **piel fotográfica real** (`young_caucasian_female`) con textura, areolas y
  pezones propios de la malla/textura (sin esferas duplicadas);
- **ojos reales** de MakeHuman, pestañas y cejas con sus texturas;
- **pelo real** de MakeHuman por variante: bob01, long01, ponytail01, long01;
- facciones y musculatura mediante targets MPFB;
- **calzón mínimo en V** independiente, con UV propios y el patrón floral del
  usuario (`assets/textures/patron_encaje.jpg`);
- render Cycles con luz de estudio.

Script: `tools/blender_mpfb_anime_assets.py`.

![Variantes finales con activos reales](media/anime_variantes.png)
