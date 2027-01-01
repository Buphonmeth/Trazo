# Motor ONNX (AnimeGANv2)

Tercer motor del selector **2D → Generar con IA**, junto a Ligero y ComfyUI.

## Flujo

1. `avatar_render.exe` dibuja el avatar procedural a partir de la descripción
   (512×768, BMP).
2. `tools/onnx_engine.py` carga `assets/models/animeganv2_hayao.onnx` con
   ONNX Runtime (CPU).
3. AnimeGANv2 estiliza la imagen (256×384 y se reescala) y la guarda en
   `refs_privadas/generado/onnx_*.png`.
4. La app recibe `refs_privadas/jobs/onnx_result.json` y abre el resultado en
   Foto.

Tiempo medido en esta máquina: **1,2–3,1 s** por avatar, incluido el render
base y la estilización. ComfyUI tardaba minutos.

## Requisitos y archivos

- `onnxruntime` (Python), `numpy`, `Pillow`.
- `assets/models/animeganv2_hayao.onnx` (~8,65 MB).
- `dist/avatar_render.exe`.
- `tools/onnx_engine.py`.

Instalar dependencia si falta:

```bash
python -m pip install onnxruntime
```

Uso manual:

```bash
python tools/onnx_engine.py --text "chica anime ..." --out salida.png
python tools/onnx_engine.py --job refs_privadas/onnx_job.json
```

## Modelo y licencia

Modelo: **AnimeGANv2 Hayao** (`vumichien/AnimeGANv2_Hayao` en Hugging Face),
~8,65 MB. El código AnimeGANv2 es de TachibanaYoshino; los pesos son de
terceros. Antes de distribución comercial conviene revisar la licencia del
modelo y del proyecto original.

## Límites

- Es **estilización de una imagen**, no texto→imagen con difusión. La forma y
  la ropa las decide el avatar procedural; ONNX aporta el acabado anime.
- A 256×384 el resultado es suave y puede deformar líneas finas; subir la
  escala mejora detalle a costa de tiempo.
- El resultado sustituye la foto de referencia, no el `CharSpec` editable.
