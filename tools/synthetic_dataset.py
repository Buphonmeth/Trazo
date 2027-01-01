"""Genera un set sintético etiquetado para entrenar el predictor de anatomía.

Uso:
    python tools/synthetic_dataset.py --count 200 --out datasets/sintetico

Cada imagen va con una línea JSON con los parámetros exactos que la crearon.
No requiere imágenes externas: el motor procedural es el generador de datos.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(ROOT, "dist", "avatar_render.exe")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--out", default=os.path.join(ROOT, "datasets", "sintetico"))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--female", action="store_true",
                    help="todo el set en figura femenina adulta")
    args = ap.parse_args()
    images = os.path.join(args.out, "images")
    os.makedirs(images, exist_ok=True)
    labels_path = os.path.join(args.out, "labels.jsonl")
    if not os.path.isfile(RENDER):
        print(f"Falta {RENDER}; compila con --avatar-render", file=sys.stderr)
        return 1
    done = 0
    with open(labels_path, "w", encoding="utf-8") as labels:
        for i in range(args.count):
            seed = args.seed + i
            img = os.path.join(images, f"avatar_{seed:06d}.bmp")
            lab = os.path.join(args.out, "labels_tmp.json")
            cmd = [RENDER, "--seed", str(seed), "--out", img,
                   "--labels", lab, "--anatomy"]
            if args.female:
                cmd.append("--female")
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0 or not os.path.isfile(lab):
                print(r.stdout, r.stderr, file=sys.stderr)
                continue
            with open(lab, "r", encoding="utf-8") as f:
                raw = f.read().strip()
            try:
                obj = json.loads(raw.splitlines()[0])
            except Exception:
                continue
            obj["image"] = os.path.relpath(img, args.out)
            labels.write(json.dumps(obj, ensure_ascii=False) + "\n")
            if os.path.isfile(lab):
                os.remove(lab)
            done += 1
            if done % 50 == 0:
                print(f"{done}/{args.count}")
    print(f"listo: {done} imágenes -> {args.out}")
    return 0 if done else 2


if __name__ == "__main__":
    raise SystemExit(main())
