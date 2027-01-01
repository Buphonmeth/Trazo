# Ruta de anatomía paramétrica + entrenamiento

## Revisión de herramientas existentes

| Herramienta | Estado | Uso en la ruta |
|---|---|---|
| `figure.c` / `CharSpec` | Motor procedural vectorial; antes solo `build`, `shoulder`, `waist`, `hip`, `chest` | Base para parámetros finos |
| `avatar_render.exe` | Renderiza el avatar a BMP; ahora acepta `--seed`, `--anatomy`, `--female`, `--labels` | Generador de dataset sintético etiquetado |
| `tools/synthetic_dataset.py` | Nuevo | Exporta imágenes + `labels.jsonl` |
| `photo.c` / entrenamiento | Silueta y 15 puntos; promedio de medidas válidas | Validación con fotos reales |
| `ref_style.c` + `Look` | Colores/tags/geometría de referencia | Aplicar anatomía estimada de una referencia |
| `onnx_engine.py` | AnimeGANv2 estiliza el render | Acabado; no predice anatomía |
| `avatar2d` v1/v2 | Animación 2D; perfil básico | Se puede alimentar después con las medidas |
| Atelier (portado) | Canon, valores, informe | Medición y corrección |

## Decisión

La mejor ruta es **A + C**, por este orden:

1. **A. Parámetros de dibujo explícitos** (hecho en esta tanda).
2. **C. Dataset sintético etiquetado + predictor ONNX pequeño** (base creada:
   generador de dataset; falta entrenar el predictor).
3. **D. Fotos reales de fondo liso** para calibrar y validar, nunca como única
   fuente de etiquetas.
4. **E. Clusters de tipos corporales** solo cuando haya suficientes medidas.

No conviene empezar por una red generativa grande: no tenemos GPU moderna ni
dataset etiquetado, y el problema inmediato era que el avatar no se movía en
parámetros concretos.

## Lo implementado

### Parámetros de anatomía

`CharSpec` añade:

- `bust` 0–1: volumen de seno, solo se dibuja en `BODY_FEM` adulta.
- `muscle` 0–1: volumen/definición; ensancha hombros, brazos y piernas, afina
  cintura y pecho.
- `arm_w` -1…+1: grosor de brazos.
- `thigh`, `calf` -1…+1: muslos y pantorrillas.
- `neck` -1…+1: ancho de cuello.

Se guardan en `personaje.txt`, se validan, se aleatorizan y tienen sliders en
**Estudio → Cuerpo → ANATOMÍA**. “Pecho” sigue existiendo como volumen
pectoral/estructural; “Seno” es el parámetro femenino independiente.

![Sliders de anatomía](media/anatomia_sliders.png)

![Mínima vs marcada](media/anatomia_params.png)

`Look` también los alimenta:

- tags `large_breasts`, `medium_breasts`, `small_breasts`, `flat_chest`;
- `muscular`, `abs`, `toned`, `athletic` → `muscle`;
- `thick_thighs` → `thigh`;
- geometría de la foto → `muscle`, `thigh`, `arm_w`.

### Generador sintético

```bash
python tools/build_win.py --avatar-render
python tools/synthetic_dataset.py --count 200 --female --out datasets/sintetico
```

Cada imagen tiene una línea JSON con los valores exactos usados para crearla:

`heads build shoulder waist hip chest bust muscle arm_w thigh calf neck body style`.

El modo `--anatomy` usa fondo blanco, tinta plana, pelo corto, brazos
separados y capa de estudio para que la silueta sea medible. El set puede ser
mixto o solo femenino adulto.

## Lo siguiente

1. Extraer características de la silueta (anchos normalizados por bandas,
   altura de cabeza, largo de brazos, contorno de pecho/cadera).
2. Entrenar un MLP pequeño en ONNX que prediga los 12 parámetros desde la
   silueta; validar con split 80/20 y MAE por parámetro.
3. Integrar el predictor como **“Medir anatomía”** y comparar contra reglas.
4. Calibrar con fotos reales de adultos de fondo liso; mostrar confianza y no
   sobrescribir parámetros manuales sin confirmación.

## Pruebas actuales

- `tests/host/test_core.c`: 65 pruebas.
- `anatomia_a` / `anatomia_b`: renders comparativos de mínimo/máximo.
- El set de prueba `datasets/sintetico_test` tiene 2 imágenes etiquetadas.
