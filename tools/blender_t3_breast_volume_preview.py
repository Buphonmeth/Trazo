#!/usr/bin/env python3
"""Preview frontal experimental del control de volumen A sobre seed build.

No guarda blend ni aplica a canónica. Uso:
blender --background build/t3_breast_volume_control_v1_seed.blend --python tools/blender_t3_breast_volume_preview.py -- --medial .25 --anterior .5 --out build/preview.png
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"; KEYS = ["breast_root_medial_incr_v03", "breast_inner_projection_v1"]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--medial", type=float, required=True); ap.add_argument("--anterior", type=float, required=True); ap.add_argument("--out", required=True); args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    obj = bpy.data.objects[OBJ]; kb = obj.data.shape_keys.key_blocks; missing = [k for k in KEYS if k not in kb]; assert not missing, f"faltan keys: {missing}"; kb[KEYS[0]].value = max(0., min(1., args.medial)); kb[KEYS[1]].value = max(0., min(1., args.anterior)); bpy.context.view_layer.update()
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False; loc = Vector((0, -5.092, .779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); out = Path(args.out).resolve(); out.parent.mkdir(parents=True, exist_ok=True); scene.render.filepath = str(out); bpy.ops.render.render(write_still=True); print("VOLUME_PREVIEW_OK", {"medial": kb[KEYS[0]].value, "anterior": kb[KEYS[1]].value, "out": str(out), "experimental": True, "validated": False})


if __name__ == "__main__":
    main()
