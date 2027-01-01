"""Blender helper for Trazo geometry fit: export hull vertices, apply height-dependent
X/Y scale field to a copy, save BLEND/GLB and render orthographic verification views.

Run:
  blender --background assets/blender/video_hull_frame0_remesh_v2_candidate.blend \
    --python tools/blender_geometry_fit.py -- --mode export --out-verts docs/references/geometry_fit/base_vertices.npz
  blender --background <base blend> --python tools/blender_geometry_fit.py -- --mode apply \
    --profile docs/references/geometry_fit/HEIGHT_SCALE_PROFILE.json \
    --out-blend assets/blender/video_hull_frame0_measured_fit_v01_candidate.blend \
    --out-glb assets/models/geometry_fit/trazo_hull_frame0_measured_fit_v01.glb \
    --render-prefix docs/media/3d/video_hull_frame0_measured_fit_v01
This script does not alter the source blend. Geometry approximation only, NOT approved.
"""
import argparse, json, math, os, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["export", "apply"], required=True)
ap.add_argument("--out-verts", default="docs/references/geometry_fit/base_vertices.npz")
ap.add_argument("--profile", default="")
ap.add_argument("--out-blend", default="")
ap.add_argument("--out-glb", default="")
ap.add_argument("--render-prefix", default="")
args = ap.parse_args(argv)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
if not meshes: raise SystemExit("no mesh in blend")
obj = max(meshes, key=lambda o: len(o.data.vertices)); me = obj.data
M = obj.matrix_world.copy(); Minv = M.inverted()


def world_vertices():
    return np.array([tuple(M @ v.co) for v in me.vertices], dtype=np.float64)


if args.mode == "export":
    W = world_vertices(); out = Path(args.out_verts); out = out if out.is_absolute() else ROOT / out; out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, verts_world=W.astype(np.float32), faces=np.array([tuple(p.vertices) for p in me.polygons], dtype=np.int32), object_name=np.array([obj.name]))
    print("GEOMETRY_EXPORT_OK", str(out), W.shape, "bbox", W.min(axis=0).tolist(), W.max(axis=0).tolist())
else:
    prof = json.loads((ROOT / args.profile if not Path(args.profile).is_absolute() else Path(args.profile)).read_text(encoding="utf-8"))
    W = world_vertices(); zmin, zmax = float(W[:, 2].min()), float(W[:, 2].max()); cx, cy = float((W[:, 0].min() + W[:, 0].max()) / 2), float((W[:, 1].min() + W[:, 1].max()) / 2)
    u = np.asarray(prof["height_pct"], dtype=float); u = u / 100.0 if u.max() > 1.5 else u; sx = np.asarray(prof["scale_x"], dtype=float); sy = np.asarray(prof["scale_y"], dtype=float)
    dx = np.asarray(prof.get("shift_x_px", [0.0] * len(u)), dtype=float)
    pts = []
    for i in range(len(W)):
        t = (float(W[i, 2]) - zmin) / max(1e-12, zmax - zmin); a = float(np.interp(1.0 - t, u, sx)); b = float(np.interp(1.0 - t, u, sy)); sh = float(np.interp(1.0 - t, u, dx)) / 720.0
        pts.append((cx + a * (float(W[i, 0]) - cx) + sh, cy + b * (float(W[i, 1]) - cy), float(W[i, 2])))
    for i, p in enumerate(pts): me.vertices[i].co = Minv @ Vector(p)
    me.update()
    out_blend = Path(args.out_blend); out_blend = out_blend if out_blend.is_absolute() else ROOT / out_blend; out_blend.parent.mkdir(parents=True, exist_ok=True)
    out_glb = Path(args.out_glb); out_glb = out_glb if out_glb.is_absolute() else ROOT / out_glb; out_glb.parent.mkdir(parents=True, exist_ok=True)
    # save blend copy first (do not overwrite source)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), copy=True)
    bpy.ops.object.select_all(action="DESELECT"); obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB", use_selection=True)
    # render verification with same camera/material setup as the existing frame0 hull renderer
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8; sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.render.image_settings.file_format = "PNG"; sc.render.resolution_x = 720; sc.render.resolution_y = 720; sc.render.resolution_percentage = 100
    sc.world = bpy.data.worlds.new("FitWorld"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.04, 0.04, 1); sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.2
    cd = bpy.data.cameras.new("FitCam"); cam = bpy.data.objects.new("FitCam", cd); sc.collection.objects.link(cam); cd.type = "ORTHO"; cd.ortho_scale = 1.0; sc.camera = cam
    prefix = Path(args.render_prefix); prefix = prefix if prefix.is_absolute() else ROOT / prefix; prefix.parent.mkdir(parents=True, exist_ok=True)
    for az, view in ((0, "front"), (90, "side"), (180, "back")):
        th = math.radians(az); cam.location = (math.sin(th) * 3, -math.cos(th) * 3, 0); cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(prefix) + "_" + view + ".png"; bpy.ops.render.render(write_still=True); print("GEOMETRY_RENDER_OK", view, sc.render.filepath, flush=True)
    print("GEOMETRY_APPLY_OK", json.dumps({"blend": str(out_blend), "glb": str(out_glb), "verts": len(me.vertices), "zmin": zmin, "zmax": zmax, "scale_x_range": [float(sx.min()), float(sx.max())], "scale_y_range": [float(sy.min()), float(sy.max())]}))
