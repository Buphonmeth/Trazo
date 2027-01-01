"""Genera la foto de referencia de ejemplo (silueta de estudio, original).

No usa imágenes de terceros: dibuja una figura de cuerpo entero con abrigo
largo, luz lateral y grano, y la guarda como BMP para que el módulo de
referencias funcione sin conexión.

Uso:
    python tools/gen_reference_demo.py
"""
from __future__ import annotations

import os
import random

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "src", "main", "assets",
                   "referencia_demo.bmp")
W, H = 600, 900


def gradient_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    top = (126, 120, 108)
    bottom = (74, 72, 66)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # Luz de estudio detrás de la figura.
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((120, 40, 480, 760), fill=80)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    img = Image.composite(Image.new("RGB", (W, H), (168, 158, 138)), img, glow)
    return img


def body_layer() -> Image.Image:
    """Silueta con volumen: abrigo, piel, pelo y botas."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    coat = (46, 86, 90, 255)
    coat_dark = (30, 58, 63, 255)
    coat_light = (74, 118, 120, 255)
    skin = (150, 104, 76, 255)
    skin_dark = (112, 75, 55, 255)
    hair = (34, 28, 25, 255)
    boot = (26, 26, 28, 255)

    # Abrigo: dos paneles con abertura central.
    d.polygon([(196, 214), (250, 210), (256, 430), (246, 840), (170, 846),
               (188, 520), (204, 320)], fill=coat)
    d.polygon([(404, 214), (350, 210), (344, 430), (354, 840), (430, 846),
               (412, 520), (396, 320)], fill=coat)
    # Sombra interior y pliegues.
    d.polygon([(250, 210), (300, 240), (300, 840), (246, 840), (256, 430)],
              fill=coat_dark)
    d.polygon([(350, 210), (300, 240), (300, 840), (354, 840), (344, 430)],
              fill=coat)
    for (x0, x1) in ((210, 236), (236, 262), (338, 364), (364, 390)):
        d.line([(x0, 300), (x1, 820)], fill=coat_dark, width=3)
    d.line([(196, 214), (188, 520)], fill=coat_light, width=5)
    d.line([(404, 214), (412, 520)], fill=coat_dark, width=5)

    # Cuello alto.
    d.polygon([(268, 176), (332, 176), (340, 222), (260, 222)], fill=coat_light)

    # Cabeza, pelo y cuello.
    d.rectangle((286, 166, 314, 200), fill=skin_dark)
    d.ellipse((258, 78, 342, 184), fill=skin)
    d.polygon([(258, 120), (262, 86), (300, 74), (338, 86), (342, 120),
               (330, 104), (300, 96), (270, 104)], fill=hair)
    d.ellipse((254, 70, 300, 118), fill=hair)
    # Sombra del pelo sobre la frente.
    d.arc((266, 92, 334, 140), 180, 360, fill=skin_dark, width=4)

    # Mangas y manos.
    d.polygon([(196, 220), (226, 224), (212, 350), (186, 460), (168, 456),
               (184, 340)], fill=coat)
    d.polygon([(404, 220), (374, 224), (388, 350), (414, 460), (432, 456),
               (416, 340)], fill=coat)
    d.line([(196, 226), (172, 452)], fill=coat_light, width=4)
    d.line([(404, 226), (428, 452)], fill=coat_dark, width=4)
    d.ellipse((156, 450, 182, 480), fill=skin)
    d.ellipse((418, 450, 444, 480), fill=skin)

    # Piernas y botas bajo el abrigo.
    d.polygon([(248, 820), (292, 820), (292, 862), (240, 866)], fill=boot)
    d.polygon([(308, 820), (352, 820), (360, 866), (308, 862)], fill=boot)
    d.rectangle((246, 862, 300, 880), fill=boot)
    d.rectangle((300, 862, 358, 880), fill=boot)

    # Vuelta del abrigo y bolsillos.
    d.line([(250, 214), (250, 840)], fill=(20, 22, 24, 255), width=4)
    d.line([(350, 214), (350, 840)], fill=(20, 22, 24, 255), width=3)
    d.line([(214, 520), (250, 520)], fill=coat_dark, width=4)
    d.line([(350, 520), (392, 520)], fill=coat_dark, width=4)

    return layer


def main() -> int:
    img = gradient_bg().convert("RGBA")
    body = body_layer()
    img.alpha_composite(body)
    # Sombra de contacto.
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((150, 860, 450, 896), fill=(20, 18, 16, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(shadow)
    img = img.convert("RGB").filter(ImageFilter.GaussianBlur(0.8))

    # Grano y viñeta.
    px = img.load()
    rnd = random.Random(7)
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            n = rnd.randint(-5, 5)
            vx = (x - W / 2) / (W / 2)
            vy = (y - H / 2) / (H / 2)
            v = 1.0 - 0.18 * (vx * vx + vy * vy) ** 1.2
            px[x, y] = (max(0, min(255, int(r * v) + n)),
                        max(0, min(255, int(g * v) + n)),
                        max(0, min(255, int(b * v) + n)))
    img.save(OUT, "BMP")
    print(f"{OUT} ({os.path.getsize(OUT) // 1024} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
