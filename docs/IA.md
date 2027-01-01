# Motor local 2D y 3D

Trazo mantiene el runtime en C y delega los modelos pesados a un **sidecar**
local. La app funciona sin ellos.

## 2D · ComfyUI + SDXL

Recomendado para estética manga adulta local:

| Modelo | Uso | VRAM |
|---|---|---|
| Illustrious XL | anime/manga, adulto | 8–12 GB |
| Pony Diffusion | anime/hentai | 8–12 GB |
| RealVisXL / Juggernaut | boudoir/editorial | 8–12 GB |
| FLUX.1 dev | referencia de máxima calidad | 16–24 GB, **no comercial** |

Flujo:

1. Instala ComfyUI y descarga un checkpoint en `models/checkpoints`.
2. Arranca ComfyUI en `127.0.0.1:8188`.
3. En Trazo: **Estudio → IA → Comprobar ComfyUI**.
4. **Generar referencia 2D**.

`tools/comfy_bridge.py` construye el grafo, espera la cola y descarga el PNG.
No usa dependencias externas.

**Probado en esta máquina**: ComfyUI 0.42.1 en CPU, checkpoint
`DreamShaper_8.safetensors`, 512×768 y 512×512. En CPU tarda ~35 s por paso;
usa GPU o menos pasos para flujo interactivo. La app lanza la generación en
segundo plano y abre la imagen en Foto al terminar.

## 3D · MakeHuman / MPFB2

Recomendado para cuerpos completos: topología, rig y morphs, en lugar de una
malla generativa sin esqueleto.

1. Instala **MakeHuman** (CC0) o **Blender + MPFB2**.
2. En Trazo: **Estudio → IA → Exportar avatar 3D**.
3. Abre `refs_privadas/3d/<nombre>/README.md`.
4. Ajusta altura, cabezas, hombro/cadera y cintura/cadera; exporta GLB.

`makehuman_bridge.py` genera el paquete aunque Blender no esté instalado.
Con `--run` intenta construir el GLB.

## Límites

- Sin ComfyUI no hay 2D generativo; la app sigue vectorial.
- Sin Blender/MPFB no hay GLB automático; el paquete queda listo.
- Los modelos SDXL comunitarios tienen licencias propias (FAIPL y similares).
- FLUX dev es no comercial; Hunyuan3D tiene restricciones territoriales.
