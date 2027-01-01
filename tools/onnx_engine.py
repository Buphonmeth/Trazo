"""Motor ONNX ligero: avatar procedural + AnimeGANv2 Hayao.

Uso:
    python tools/onnx_engine.py --text "chica anime..." --out salida.png
    python tools/onnx_engine.py --job refs_privadas/onnx_job.json

Requiere onnxruntime, numpy y Pillow. Modelo:
    assets/models/animeganv2_hayao.onnx
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.isfile(os.path.join(HERE, "assets", "models",
                               "animeganv2_hayao.onnx")):
    ROOT = HERE
else:
    ROOT = os.path.join(HERE, "trazo")
MODEL = os.path.join(ROOT, "assets", "models", "animeganv2_hayao.onnx")
RENDER = os.path.join(ROOT, "dist", "avatar_render.exe")
WORKSPACE = os.path.dirname(ROOT) if os.path.basename(ROOT) == "trazo" else HERE
RESULT = os.path.join(WORKSPACE, "refs_privadas", "jobs", "onnx_result.json")


def render_base(text: str, path: str) -> bool:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = subprocess.run([RENDER, "--text", text, "--out", path],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(path):
        print(r.stdout, r.stderr, file=sys.stderr)
        return False
    return True


def stylize(src: str, dst: str, scale: float = 0.5) -> bool:
    import onnxruntime as ort
    if not os.path.isfile(MODEL):
        print(f"modelo ONNX no encontrado: {MODEL}", file=sys.stderr)
        return False
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # AnimeGAN acepta tamaños dinámicos; 256x384 es suficiente para el estilo.
    iw = max(64, int(w * scale) // 8 * 8)
    ih = max(64, int(h * scale) // 8 * 8)
    inp = np.asarray(im.resize((iw, ih), Image.LANCZOS), dtype=np.float32)
    inp = (inp / 127.5 - 1.0)[None, ...].astype(np.float32)
    so = ort.SessionOptions()
    so.intra_op_num_threads = max(1, min(4, os.cpu_count() or 1))
    sess = ort.InferenceSession(MODEL, sess_options=so,
                                providers=["CPUExecutionProvider"])
    names = [i.name for i in sess.get_inputs()]
    out = sess.run(None, {names[0]: inp})[0][0]
    out = np.clip((out + 1.0) * 127.5, 0, 255).astype(np.uint8)
    styled = Image.fromarray(out, "RGB").resize((w, h), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    styled.save(dst, "PNG")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--job", default="")
    args = ap.parse_args()
    if args.job:
        with open(args.job, "r", encoding="utf-8-sig") as f:
            job = json.load(f)
        text = job.get("prompt", "")
        out = job.get("out", "")
    else:
        text, out = args.text, args.out
    if not out:
        out = os.path.join(WORKSPACE, "refs_privadas", "generado", "onnx.png")
    base = os.path.join(ROOT, "build", "avatar_base.bmp")
    t0 = time.time()
    if not render_base(text, base):
        return 1
    if not stylize(base, out):
        return 2
    ms = (time.time() - t0) * 1000.0
    print(f"ONNX listo en {ms:.0f} ms -> {out}")
    try:
        os.makedirs(os.path.dirname(RESULT), exist_ok=True)
        with open(RESULT, "w", encoding="utf-8") as f:
            json.dump({"image": out}, f)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
