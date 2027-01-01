# Medición automática completa de referencias (2026-12-21)

Se ejecutó la opción completa acordada: segmentación densa, pose automática,
separación de ropa/pelo con SAM 2, profundidad monocular y fusión en registros
automáticos. Todo corrió en CPU con el Python del proyecto.

## Componentes y versiones instaladas

- Python 3.12.14 del runtime DSH.
- `opencv-python-headless` 5.1.0.95 / OpenCV 5.1.0, `numpy` 2.5.5.
- `rembg` 2.0.94 + `onnxruntime` CPU; modelo **BiRefNet-general-lite**.
- `rtmlib` 0.0.16; modelo Wholebody/RTMW 133 puntos (mode balanced).
- `torch` 2.16.0+cpu, `torchvision` 0.29.2+cpu.
- `ultralytics` 8.4.251; SAM 2.1 (`sam2_b.pt`, 154 MB) por cajas/prompts.
- `transformers` 5.27.1; **Depth Anything V2 Small** (`depth-anything/Depth-Anything-V2-Small-hf`), CPU.

## Salidas automáticas

| Referencia | persona BiRefNet (px) | ropa+pelo SAM2 (px) | piel visible (px) | fracción piel | filas clave | pose |
|---|---:|---:|---:|---:|---:|---|
| azul 376×815 | 201 006 | 82 552 | 118 310 | 58,9 % | 19 | 133 kps RTMW; 23 puntos principales guardados |
| rosa 612×1103 | 194 098 | 110 373 | 83 267 | 42,9 % | 23 | 133 kps RTMW; 23 puntos principales guardados |

Archivos:

- `docs/references/auto_azul.json` y `auto_rosa.json`: curvas densas de persona y de piel por fila, filas clave con intervalos, keypoints 0–22 con score/in_frame, longitudes de huesos y resumen de profundidad por región.
- `docs/media/3d/auto_azul_overlay.png`, `auto_rosa_overlay.png`: máscara/gris persona, azul ropa/pelo, verde piel; contorno cian y keypoints.
- `docs/media/3d/auto_sam_azul.png`, `auto_sam_rosa.png`: máscaras SAM2.
- `docs/media/3d/auto_depth_azul.png`, `auto_depth_rosa.png`: mapas de profundidad relativos coloreados.
- `build/skin_azul.npy`, `skin_rosa.npy`: máscaras de piel visibles.
- Código: `tools/auto_measure_references.py`.

## Métricas automáticas

### Pose (rtmlib Wholebody; px de la imagen)

| Hueso | azul | rosa |
|---|---:|---:|
| Hombro–hombro (articulación, no ancho externo) | 136,2 | 140,9 |
| Cadera–cadera | 114,6 | 104,8 |
| Hombro→cadera L/R | 396,1 / 395,0 | 226,3 / 232,3 |
| Muslo L/R | 208,2 / 151,8 | 240,6 / 235,7 |
| Pantorrilla L/R | 159,0 / 19,4 (fuera de encuadre) | 231,3 / 261,2 |

**Importante:** las distancias de articulación no equivalen a las anchuras externas manuales
(p. ej. hombros manuales 178–190 px vs articulación 136–141 px). Son medidas
distintas y no deben mezclarse. En azul los puntos de rodilla/tobillo están fuera
del encuadre; los valores de pantorrilla azul son inválidos. En rosa la pose
automática tiene scores >0,3 en los 133 puntos, pero la ropa ancha y botas siguen
siendo límite.

### Profundidad monocular relativa (media normalizada 0..1; NO mm)

| Región | azul | rosa |
|---|---:|---:|
| Persona | 0,540 | 0,506 |
| Piel visible | 0,575 | 0,473 |
| Vestido / top | 0,717 / — | 0,472 |
| Ropa inferior+arnés | — | 0,548 |
| Cabello | 0,154 | 0,378 |

La profundidad es una salida del modelo monocular; la escala no es métrica y
depende del encuadre. Sirve para orden relativo (qué zona está delante/detrás),
no para convertir a milímetros. El sampler se ejecutó con la imagen redimensionada
por el procesador del modelo; se reescaló el mapa a la imagen original para fusionarlo.

### Contornos densos

`curves_person` contiene para cada fila `[y, x_left, x_right]` de la silueta
BiRefNet. `curves_skin` contiene los intervalos visibles de piel tras restar
ropa, pelo y botas SAM 2. Estos sustituyen la idea de «medir una sola anchura por
zona»: se conserva la curva completa. Las filas clave permiten auditar la anchura
contra los landmarks manuales.

## Problemas encontrados por la automatización

- **Piel tapada:** la fracción de piel visible es 59 % en azul y 43 % en rosa;
  medir solo sobre `skin` dejaría sin busto, glúteos y caderas en muchas filas.
- **Vestido/brillos:** SAM 2 separa bien vestido, pelo, top, shorts, mangas y
  botas, pero el contorno de la piel no es el cuerpo desnudo.
- **Pose:** los keypoints de articulación son más pequeños que los contornos
  externos; azul está cortada antes de los tobillos. Se guarda `in_frame` y score
  para invalidar extremidades no visibles.
- **Profundidad:** relativa y sensible al encuadre; no es una cota métrica.
- **Fondo de azul:** BiRefNet deja incluir alguna zona de fondo oscuro/ventana
  cerca del brazo; hay que revisar la máscara en ese borde antes de usarla como
  verdad.

## Siguiente paso

Estas salidas ya permiten calcular un objetivo automático multi-vista para el
optimizador MPFB: contorno de persona por filas + keypoints para alinear pose +
contorno de piel separado de ropa + ratios de profundidad. Sin embargo, **la base
MPFB todavía no se reajustó con estas métricas automáticas**; no se debe presentar
como validada todavía. El siguiente trabajo es aplicar ese optimizador y volver a
medir el render, comparando error por fila en píxeles y reportando las zonas
ocultas.

## Reproducción

```powershell
$py = "C:\Users\Jesus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py tools\auto_measure_references.py
```

Las máscaras BiRefNet, SAM2, keypoints y mapas de profundidad se generaron en
`build/` con los scripts de esta sesión; los resultados finales están en docs.
