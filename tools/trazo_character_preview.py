"""T4 — render de vista previa desde CharacterSpec3D (Blender).

Lee assets/characters/t4_mpfb_base/character.json, importa su GLB, aplica los
morphs si sus nombres existen en el GLB reimportado y renderiza frontal y 3/4.
No modifica el spec ni el GLB.
"""
import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "assets/characters/t4_mpfb_base/character.json"
spec = json.loads(SPEC.read_text(encoding="utf-8"))
glb = ROOT / spec["base"]["asset"]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
# aplicar morphs del spec si los nombres existen en el GLB reimportado
applied = 0
for o in meshes:
    if not o.data.shape_keys:
        continue
    for kb in o.data.shape_keys.key_blocks:
        if kb.name in spec["body"]["morphs"]:
            kb.value = float(spec["body"]["morphs"][kb.name])
            applied += 1
print("T4_PREVIEW_MORPHS_APPLIED", applied, flush=True)

# bounding box de todas las mallas
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
        mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
center = (mn + mx) * 0.5
height = mx.z - mn.z
print("T4_PREVIEW_BBOX", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx), flush=True)

sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.resolution_x = 720; sc.render.resolution_y = 720; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.world = bpy.data.worlds.new("World"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15

# luz de estudio
for name, loc, energy in (("Key", (1.5, -2.0, 2.2), 50), ("Fill", (-1.6, -1.2, 1.4), 20)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.shape = "DISK"; ld.size = 2.0
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, center.z)) - lo.location).to_track_quat("-Z", "Y").to_euler()

cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.ortho_scale = height * 1.12
outdir = ROOT / "assets/characters/t4_mpfb_base"
for az, name in ((0, "preview_front.png"), (35, "preview_threequarter.png")):
    a = math.radians(az); dist = 4.0
    cam.location = (center.x + math.sin(a) * dist, center.y - math.cos(a) * dist, center.z)
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(outdir / name)
    bpy.ops.render.render(write_still=True)
    print("T4_PREVIEW_RENDER", name, flush=True)
