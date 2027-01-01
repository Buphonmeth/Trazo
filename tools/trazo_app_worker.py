#!/usr/bin/env python3
"""Worker de la app nativa para el estado de personaje T4–T7.

La app invoca este script mediante plat_run_tool:
  python tools/trazo_app_worker.py --action pose_relaxed
Acciones: pose_rest, pose_relaxed, outfit_casual, outfit_sports,
look_fair_green, look_tan_blue, refresh.

Lee y guarda assets/characters/t4_mpfb_base/character.json, renderiza la preview
combinada (T6 rig+ropa, T7 pose, T5 apariencia) con Blender y copia la preview
BMP + status.txt a los assets de la app para que la pantalla nativa las muestre.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "assets/characters/t4_mpfb_base/character.json"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
ARTS = [ROOT / "app/src/main/assets/trazo3d", ROOT / "dist/assets/trazo3d"]

POSES = {
    "rest": {},
    "arms_relaxed": {"upperarm02.L": [0.35, 0.0, 0.0], "upperarm02.R": [0.35, 0.0, 0.0]},
    "arms_raise": {"upperarm02.L": [-0.22, 0.0, 0.0], "upperarm02.R": [-0.22, 0.0, 0.0],
                   "lowerarm02.L": [0.18, 0.0, 0.0], "lowerarm02.R": [0.18, 0.0, 0.0]},
}
LOOKS = {
    "look_fair_green": ("fair", [1.06, 1.02, 0.98], "green", [0.66, 1.0, 0.66], "copper"),
    "look_tan_blue": ("tan", [0.82, 0.68, 0.56], "blue", [0.55, 0.82, 1.20], "black"),
}


def write_status(text: str):
    for d in ARTS:
        d.mkdir(parents=True, exist_ok=True)
        (d / "status.txt").write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--action", required=True)
    a = ap.parse_args()
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    backup = SPEC.read_bytes()
    if a.action == "pose_rest":
        spec["pose"] = {"name": "rest", "data": POSES["rest"]}
    elif a.action == "pose_relaxed":
        spec["pose"] = {"name": "arms_relaxed", "data": POSES["arms_relaxed"]}
    elif a.action == "outfit_casual":
        spec["active_outfit"] = "casual01"
    elif a.action == "outfit_sports":
        spec["active_outfit"] = "sports01"
    elif a.action in LOOKS:
        skin, st, eyes, et, hair = LOOKS[a.action]
        spec.setdefault("appearance", {})["skin_preset"] = skin
        spec["appearance"]["skin_tint"] = st
        spec["appearance"]["eyes_preset"] = eyes
        spec["appearance"]["eyes_tint"] = et
        spec["appearance"]["hair_preset"] = hair
        spec["appearance"]["hair_tint"] = {"copper": [0.72, 0.35, 0.16], "black": [0.08, 0.08, 0.1]}.get(hair)
    elif a.action != "refresh":
        raise SystemExit(f"unknown action: {a.action}")
    spec["pose_library"] = POSES
    SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    png = ROOT / "app/src/main/assets/trazo3d/preview.png"
    cmd = [BLENDER, "--background", "--python", str(ROOT / "tools/trazo_spec_preview.py"), "--", "--out", str(png)]
    try:
        r = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        if r.returncode != 0 or not png.exists():
            SPEC.write_bytes(backup)
            msg = " ".join((r.stdout or b"").decode("utf-8", "replace").splitlines()[-4:])
            write_status(f"ERROR al renderizar: {msg[:400]}")
            print(msg, flush=True)
            return 1
        for d in ARTS:
            d.mkdir(parents=True, exist_ok=True)
            if (d / "preview.png").resolve() != png.resolve():
                shutil.copyfile(png, d / "preview.png")
            Image.open(png).convert("RGB").save(d / "preview.bmp")
        app = spec.get("appearance", {})
        pose_label = {"rest": "inicial", "arms_relaxed": "relajada", "arms_raise": "elevada"}
        outfit_label = {"casual01": "casual", "sports01": "deportivo"}
        skin_label = {"default": "natural", "fair": "clara", "tan": "trigueña", "olive": "oliva"}
        eyes_label = {"default": "naturales", "blue": "azules", "green": "verdes", "brown": "marrones"}
        hair_label = {"none": "sin pelo", "black": "negro", "copper": "cobrizo", "blonde": "rubio"}
        pl = pose_label.get(spec.get("pose", {}).get("name", "rest"), spec.get("pose", {}).get("name", "rest"))
        ol = outfit_label.get(spec.get("active_outfit", "casual01"), spec.get("active_outfit", "casual01"))
        sl = skin_label.get(app.get("skin_preset", "default"), app.get("skin_preset", "default"))
        el = eyes_label.get(app.get("eyes_preset", "default"), app.get("eyes_preset", "default"))
        hl = hair_label.get(app.get("hair_preset", "none"), app.get("hair_preset", "none"))
        status = f"Pose: {pl} | Ropa: {ol}\nPiel: {sl} | Ojos: {el} | Pelo: {hl}"
        write_status(status)
        for d in ARTS:
            (d / "preview.json").write_text(json.dumps({"action": a.action, "status": status}, ensure_ascii=False), encoding="utf-8")
        print("TRAZO_APP_WORKER_OK", status, flush=True)
        return 0
    except Exception as e:
        SPEC.write_bytes(backup)
        write_status(f"ERROR: {e}")
        print("TRAZO_APP_WORKER_ERROR", repr(e), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
