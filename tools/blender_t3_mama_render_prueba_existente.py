"""Renderiza variantes de prueba de una clave existente (dorsi) sin guardar el blend."""
import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend"
SRC_SHA = "d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198"
OUT = ROOT / "build/mama_plenitud_lateral_v01/privadas_existentes"
MANIFEST = ROOT / "build/mama_plenitud_lateral_v01/RENDERS_PRUEBAS_EXISTENTES.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
KEY = "torso-muscle-dorsi-incr"
CASES = [("base", None), ("dorsi2", 2.0), ("dorsi3", 3.0)]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    OUT.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != SRC_SHA or src.resolve() != SRC.resolve():
        raise SystemExit("BASE_INESPERADA")
    scene = bpy.context.scene; obj = bpy.data.objects["Mujer_Base_MPFB"]
    kb = obj.data.shape_keys.key_blocks; arm = obj.modifiers["Armature"].object
    if arm.name != "TrazoRigLimpio_v03" or len(kb) != 91 or KEY not in kb:
        raise SystemExit("ESTRUCTURA_INESPERADA")
    base0 = float(kb[KEY].value)
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8")); cam = bpy.data.objects["Camara"]
    lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_l = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True; scene.render.use_compositing = False
    rows = []
    for tag, val in CASES:
        kb[KEY].value = base0 if val is None else val
        bpy.context.view_layer.update()
        for kind in ("front", "lateral", "threeq", "back"):
            if kind in ("front", "lateral"):
                spec = rm["cameras"][kind]; w, h = spec["resolution"]; x, y, z = spec["camera_location_m"]
                target = Vector(spec["target_m"]); ortho = spec["ortho_scale_m"]
            else:
                w, h = 512, 768; target = Vector((0.0, 0.0, 1.0))
                ang = math.radians(35.0 if kind == "threeq" else 180.0)
                x, y, z = 5.092 * math.sin(ang), -5.092 * math.cos(ang), 1.0
                ortho = 1.7165
            scene.render.resolution_x, scene.render.resolution_y = w, h
            cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
            cam.location = Vector((x, y, z))
            cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
            # Luces: girar Key/Fill/Rim con el azimut de la vista para no comparar con
            # iluminación adversa en 3/4 y espalda; en frente/lateral se reproducen
            # las luces co-rotadas de la pose.
            th = {"front": 0.0, "lateral": -math.pi / 2.0, "threeq": math.radians(35.0), "back": math.pi}[kind]
            cc, ss = math.cos(th), math.sin(th)
            for o in lights:
                lx, ly, lz = orig_l[o.name][0]; o.location = (lx * cc - ly * ss, lx * ss + ly * cc, lz)
                rr = orig_l[o.name][1]; o.rotation_euler = (rr.x, rr.y, rr.z + th)
            fp = OUT / f"{tag}_{kind}.png"; scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            rows.append({"tag": tag, "kind": kind, "dosi_dorsi": float(kb[KEY].value), "file": str(fp.relative_to(ROOT)).replace("\\", "/"),
                         "sha256": sha(fp), "bytes": fp.stat().st_size})
            print("RENDER_EXISTENTE", tag, kind, fp.stat().st_size, flush=True)
    kb[KEY].value = base0; bpy.context.view_layer.update()
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    mp = MANIFEST
    mp.write_text(json.dumps({"schema": "trazo.t3.render_prueba_existente/1",
                              "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                              "status": "RENDERS_PRIVADOS_DE_PRUEBA_NO_APROBADOS",
                              "source_sha256": src0, "source_unchanged": sha(src) == src0,
                              "state_sha256": state0, "state_unchanged": sha(STATE) == state0,
                              "key": KEY, "valor_base": base0, "cases": rows,
                              "nota": "Vistas 3/4 y espalda son diagnóstico visual; no cambian la campaña registrada."}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RENDERS_PRUEBAS_EXISTENTES_OK", sha(mp), flush=True)


if __name__ == "__main__":
    main()
