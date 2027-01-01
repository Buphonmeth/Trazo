"""T5 — preview de apariencia modular desde CharacterSpec3D (Blender).

Importa el GLB de la base, aplica morphs y tintes de piel/ojos/pelo al material
del preview y renderiza un frontal en el directorio indicado. No modifica el GLB
ni el spec. Uso:
  blender --background --python tools/trazo_look_preview.py -- --outdir <dir> [--tag name]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--spec", default="assets/characters/t4_mpfb_base/character.json")
ap.add_argument("--outdir", default="assets/characters/t4_mpfb_base/look_preview")
ap.add_argument("--tag", default="look")
a = ap.parse_args(argv)
spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
outdir = ROOT / a.outdir
outdir.mkdir(parents=True, exist_ok=True)


def tint_material(mat, rgb):
    """Multiplica el color de la textura conectada al Principled sin reemplazarla."""
    if not mat or not mat.use_nodes:
        return False
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False
    inp = bsdf.inputs.get("Base Color")
    if inp is None or not inp.is_linked:
        return False
    src = inp.links[0].from_socket
    nt.links.remove(inp.links[0])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(src, mix.inputs[1])
    mix.inputs[2].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    nt.links.new(mix.outputs[0], inp)
    return True


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / spec["base"]["asset"]))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
applied_morphs = 0
for o in meshes:
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            if kb.name in spec.get("body", {}).get("morphs", {}):
                kb.value = float(spec["body"]["morphs"][kb.name])
                applied_morphs += 1

app = spec.get("appearance", {})
skin_rgb = app.get("skin_tint") or [1, 1, 1]
eyes_rgb = app.get("eyes_tint") or [1, 1, 1]
hair_rgb = app.get("hair_tint")
tinted = {"skin": [], "eyes": [], "hair": []}
for o in meshes:
    for mat in o.data.materials:
        if not mat:
            continue
        low = mat.name.lower()
        if "high-poly" in low or low.endswith("eye") or "eyes" in low or "eye" in low and "eyebrow" not in low and "eyelash" not in low:
            if tint_material(mat, eyes_rgb):
                tinted["eyes"].append(mat.name)
        if "body" in low:
            if tint_material(mat, skin_rgb):
                tinted["skin"].append(mat.name)
        if "hair" in low and hair_rgb:
            if tint_material(mat, hair_rgb):
                tinted["hair"].append(mat.name)
print("T5_PREVIEW_TINTED", json.dumps({"skin": tinted["skin"], "eyes": tinted["eyes"], "hair": tinted["hair"], "morphs": applied_morphs}), flush=True)

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
        mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
center = (mn + mx) * 0.5; height = mx.z - mn.z

sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.resolution_x = 512; sc.render.resolution_y = 512; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.world = bpy.data.worlds.new("World"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
for name, loc, energy in (("Key", (1.5, -2.0, 2.2), 50), ("Fill", (-1.6, -1.2, 1.4), 20)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.shape = "DISK"; ld.size = 2.0
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, center.z)) - lo.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.ortho_scale = height * 1.12
cam.location = (center.x, center.y - 4.0, center.z)
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = str(outdir / f"{a.tag}_front.png")
bpy.ops.render.render(write_still=True)
print("T5_PREVIEW_RENDER", str(outdir / f"{a.tag}_front.png"), flush=True)
