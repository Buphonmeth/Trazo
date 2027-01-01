"""Genera las capturas de Trazo desde el código real de las pantallas.

Usa `build/preview.exe` (rasterizador software, sin ventana) y convierte los
BMP a PNG con Pillow. Borra `build/personaje.txt` para que el estudio salga con
el personaje por defecto y las capturas sean reproducibles.

Uso:
    python tools/render_screens.py
"""
from __future__ import annotations

import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
PREVIEW = os.path.join(BUILD, "preview.exe")
OUT = os.path.join(ROOT, "docs", "media")
SCREENS = ["studio", "studio_const", "gallery", "diversity", "rostro", "ropa",
           "photo", "photo_base", "brunet", "hentai", "pose_pinup",
           "photo_result", "base", "style_webtoon", "silhouette_curva",
           "figura_fem_shonen", "figura_masc_shojo", "method", "lesson2",
           "lesson5", "lesson6", "lesson7", "lesson16", "about", "sheet"]
PHONE = ["studio", "gallery", "photo"]


def render(arg: str) -> str:
    # Cada captura parte del estado por defecto: el preview guarda al salir.
    for f in ("personaje.txt", "referencia.txt"):
        p = os.path.join(BUILD, f)
        if os.path.exists(p):
            os.remove(p)
    r = subprocess.run([PREVIEW, arg], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr, file=sys.stderr)
        raise SystemExit(f"preview falló: {arg}")
    name = ("phone_" if arg.startswith("phone:") else "") + \
        arg.split(":", 1)[-1] + ".bmp"
    return os.path.join(BUILD, "preview", name)


def main() -> int:
    if not os.path.isfile(PREVIEW):
        print("compila antes: python tools/build_win.py --preview",
              file=sys.stderr)
        return 1
    os.makedirs(OUT, exist_ok=True)
    saved = os.path.join(BUILD, "personaje.txt")
    if os.path.exists(saved):
        os.remove(saved)
    for s in SCREENS:
        bmp = render(s)
        png = os.path.join(OUT, f"{s}.png")
        Image.open(bmp).save(png)
        print(f"{s}: {os.path.getsize(png) // 1024} KiB")
    for s in PHONE:
        bmp = render("phone:" + s)
        png = os.path.join(OUT, f"phone_{s}.png")
        Image.open(bmp).save(png)
        print(f"phone_{s}: {os.path.getsize(png) // 1024} KiB")

    # Hoja de contacto.
    cols, rows = 5, 4
    tw, th = 256, 172
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 14, 19))
    picks = ["studio", "studio_const", "gallery", "diversity", "rostro",
             "ropa", "photo", "photo_base", "photo_result", "base",
             "style_webtoon", "silhouette_curva", "figura_fem_shonen",
             "figura_masc_shojo", "method", "lesson2", "lesson5", "lesson6",
             "lesson7", "lesson16"]
    for i, name in enumerate(picks):
        im = Image.open(os.path.join(OUT, f"{name}.png")).convert("RGB")
        im.thumbnail((tw - 8, th - 8))
        x = (i % cols) * tw + (tw - im.width) // 2
        y = (i // cols) * th + (th - im.height) // 2
        sheet.paste(im, (x, y))
    sheet.save(os.path.join(OUT, "screens.png"))
    print("screens.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
