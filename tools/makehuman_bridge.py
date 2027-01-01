#!/usr/bin/env python3
"""
Puente Trazo → MakeHuman / MPFB (Blender) para un avatar 3D completo.

Genera un paquete portable con:
    spec.json              medidas y estilo del avatar
    makehuman_params.json  objetivos legibles para MakeHuman
    build_mpfb.py          script de Blender + MPFB
    README.md              pasos de instalación

Si Blender y MPFB están instalados y se usa --run, intenta construir el GLB.
Sin ellos, deja el paquete listo para abrir en MakeHuman/Blender.

Uso:
    python tools/makehuman_bridge.py --check
    python tools/makehuman_bridge.py --job refs_privadas/jobs/3d_job.json
    python tools/makehuman_bridge.py --job ... --run
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "refs_privadas")
JOBS = os.path.join(REF, "jobs")
OUT = os.path.join(REF, "3d")
RESULT = os.path.join(JOBS, "3d_result.json")

MPFB_SCRIPT = r'''# Generado por Trazo. Requiere Blender + MPFB2.
import bpy
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "makehuman_params.json"), encoding="utf-8") as f:
    P = json.load(f)

# Limpia la escena.
bpy.ops.wm.read_factory_settings(use_empty=True)

human = None
try:
    import mpfb  # noqa: F401
    from mpfb.services.humanservice import HumanService
    human = HumanService.create_human()
    print("MPFB: humano creado")
except Exception as exc:
    print("MPFB no disponible o API distinta:", exc)

if human:
    # Objetivos aproximados; MPFB expone los modificadores por nombre.
    targets = P.get("targets", {})
    for name, value in targets.items():
        try:
            human[name] = value
        except Exception:
            pass
    try:
        human.scale = (P.get("height_m", 1.75),) * 3
    except Exception:
        pass

out = os.path.join(BASE, "avatar.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB",
                          export_apply=True)
print("GLB:", out)
'''

README = """# Avatar 3D de Trazo

Paquete generado para continuar el avatar en 3D.

## Opción A: MakeHuman

1. Instala MakeHuman (CC0): http://www.makehumancommunity.org/
2. Crea un humano y ajusta:
   - altura: {height:.2f} m
   - proporción: {heads:.2f} cabezas
   - hombro/cadera: {shoulder_hip:.2f}
   - cintura/cadera: {waist_hip:.2f}
3. Exporta como `.mhx2` o `.obj` y ábrelo en Blender.

## Opción B: Blender + MPFB2

1. Instala Blender y el addon MPFB2.
2. Abre `build_mpfb.py` en el editor de texto de Blender.
3. Ejecuta el script. Genera `avatar.glb` si MPFB está disponible.
4. Importa el GLB en Trazo o en tu motor 3D.

## Datos

- Estilo: {style}
- Cuerpo: {body}
- Piel: {skin}
- Pelo: {hair}
- Ropa: {outfit}
- Paleta: {palette}
- Cabezas: {heads:.2f}
- Hombro/cadera: {shoulder_hip:.2f}
- Cintura/cadera: {waist_hip:.2f}
- Altura objetivo: {height:.2f} m
"""


def slug(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9_-]+", "_", name or "avatar").strip("_")
    return s[:40] or "avatar"


def check() -> int:
    blender = shutil.which("blender")
    makehuman = shutil.which("makehuman") or shutil.which("MakeHuman")
    print(f"Blender: {blender or 'no encontrado'}")
    print(f"MakeHuman: {makehuman or 'no encontrado'}")
    if not blender:
        print("Instala Blender para --run; el paquete se genera igualmente.")
    return 0


def build_package(job: dict) -> str:
    name = job.get("name", "Avatar")
    folder = os.path.join(OUT, slug(name))
    os.makedirs(folder, exist_ok=True)
    heads = float(job.get("heads", 7.5))
    shoulder_hip = float(job.get("shoulder_hip",
                                1.0 + float(job.get("shoulder", 0)) * 0.3))
    waist_hip = float(job.get("waist_hip",
                              0.78 - float(job.get("waist", 0)) * 0.2))
    height = float(job.get("height_m", 0.24 * heads))
    params = {
        "name": name,
        "height_m": round(height, 3),
        "height": round(height, 3),
        "head_units": round(heads, 2),
        "heads": round(heads, 2),
        "shoulder_hip": round(shoulder_hip, 3),
        "waist_hip": round(waist_hip, 3),
        "gender": job.get("gender", "neutral"),
        "muscle": job.get("build", 0.0),
        "targets": {
            "height": round(height, 3),
            "head_units": round(heads, 2),
            "shoulder_hip": round(shoulder_hip, 3),
            "waist_hip": round(waist_hip, 3),
            "muscle": job.get("build", 0.0),
        },
        "style": job.get("style", ""),
        "body": job.get("body", ""),
        "skin": job.get("skin", ""),
        "hair": job.get("hair", ""),
        "outfit": job.get("outfit", ""),
        "palette": job.get("palette", ""),
    }
    with open(os.path.join(folder, "spec.json"), "w", encoding="utf-8") as f:
        json.dump(job, f, ensure_ascii=False, indent=2)
    with open(os.path.join(folder, "makehuman_params.json"), "w",
              encoding="utf-8") as f:
        json.dump(params, f, ensure_ascii=False, indent=2)
    with open(os.path.join(folder, "build_mpfb.py"), "w", encoding="utf-8") as f:
        f.write(MPFB_SCRIPT)
    with open(os.path.join(folder, "README.md"), "w", encoding="utf-8") as f:
        f.write(README.format(**params))
    return folder


def run_blender(folder: str) -> int:
    blender = shutil.which("blender")
    if not blender:
        print("Blender no encontrado; paquete generado sin GLB.", file=sys.stderr)
        return 2
    script = os.path.join(folder, "build_mpfb.py")
    r = subprocess.run([blender, "-b", "-P", script], capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       timeout=300)
    if r.returncode != 0:
        print(r.stdout[-2000:], file=sys.stderr)
        print(r.stderr[-2000:], file=sys.stderr)
        return r.returncode
    glb = os.path.join(folder, "avatar.glb")
    print(glb if os.path.isfile(glb) else folder)
    return 0 if os.path.isfile(glb) else 3


def main() -> int:
    ap = argparse.ArgumentParser(description="Puente Trazo → MakeHuman/MPFB")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--job")
    ap.add_argument("--name", default="Avatar")
    ap.add_argument("--heads", type=float, default=7.5)
    ap.add_argument("--run", action="store_true")
    args = ap.parse_args()
    if args.check:
        return check()
    if args.job:
        with open(args.job, encoding="utf-8-sig") as f:
            job = json.load(f)
    else:
        job = {"name": args.name, "heads": args.heads}
    folder = build_package(job)
    with open(RESULT, "w", encoding="utf-8") as f:
        json.dump({"folder": folder.replace("\\", "/"),
                   "spec": os.path.join(folder, "spec.json").replace("\\", "/"),
                   "glb": os.path.join(folder, "avatar.glb").replace("\\", "/")},
                  f, ensure_ascii=False, indent=2)
    print(folder)
    if args.run:
        return run_blender(folder)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
