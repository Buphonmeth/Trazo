"""Renderiza el phantom 3D local en muchas vistas ortográficas para calibrar el medidor.

Uso:
  blender --background assets/models/base_t3/trazo_base_t3_v01_rigged.blend \
    --python tools/render_calibration_phantom.py -- --out-dir docs/references/synthetic_calibration/renders --views 24 --samples 8

NO modifica el blend. Genera PNG RGBA por vista (alpha = verdad de silueta).
"""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out-dir", default="docs/references/synthetic_calibration/renders")
ap.add_argument("--views", type=int, default=24)
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--width", type=int, default=512)
ap.add_argument("--height", type=int, default=768)
ap.add_argument("--ortho-scale", type=float, default=1.55)
ap.add_argument("--only-az", type=int, default=None, help="render solo un azimut (prueba)")
args = ap.parse_args(argv)
out = Path(args.out_dir); out = out if out.is_absolute() else ROOT / out; out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
# bounds del phantom (todos los meshes visibles)
pts = []
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_render:
        for c in o.bound_box: pts.append(o.matrix_world @ Vector(c))
zmin = min(p.z for p in pts); zmax = max(p.z for p in pts); cz = (zmin + zmax) / 2.0
# cámara ortográfica de calibración
cd = bpy.data.cameras.new("CalibrationCam"); cam = bpy.data.objects.new("CalibrationCam", cd); scene.collection.objects.link(cam)
cd.type = "ORTHO"; cd.ortho_scale = args.ortho_scale
scene.camera = cam
R = 5.0
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = args.samples; scene.cycles.use_denoising = False
scene.render.resolution_x = args.width; scene.render.resolution_y = args.height; scene.render.resolution_percentage = 100
scene.render.film_transparent = True; scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"; scene.view_settings.look = "None"
azimuths = [round(i * 360.0 / args.views, 4) for i in range(args.views)] if args.only_az is None else [float(args.only_az)]
for az in azimuths:
    th = math.radians(az)
    cam.location = (R * math.sin(th), -R * math.cos(th), cz)
    cam.rotation_euler = (Vector((0, 0, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    fn = out / f"az{int(round(az)):03d}_rgba.png"; scene.render.filepath = str(fn)
    bpy.ops.render.render(write_still=True)
    print("CALIB_RENDER_OK", az, fn, flush=True)
print("CALIB_RENDER_DONE", len(azimuths), json.dumps({"center_z": round(cz, 5), "ortho_scale": args.ortho_scale, "width": args.width, "height": args.height, "samples": args.samples, "camera": "orthographic orbit around Z, radius 5, target (0,0,center_z)", "azimuths": azimuths}))
