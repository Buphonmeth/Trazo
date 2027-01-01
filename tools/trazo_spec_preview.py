"""Render combinado de CharacterSpec3D: rig + outfit activo + pose + apariencia.

Abre la escena T6 (MPFB rigado con dos conjuntos), aplica el estado JSON, coloca
la ropa activa, aplica la pose y tintes de piel/ojos, y renderiza una preview.
Uso: blender --background --python tools/trazo_spec_preview.py -- [--out path]
"""
import argparse
import json
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--spec", default="assets/characters/t4_mpfb_base/character.json")
ap.add_argument("--out", default="app/src/main/assets/trazo3d/preview.png")
a = ap.parse_args(argv)
spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "assets/models/base_t3/trazo_base_t6_wardrobe_v01.blend"))
rig = bpy.data.objects.get("Mujer_Base_MPFB.rig")
body = bpy.data.objects.get("Mujer_Base_MPFB")

# morphs corporales del estado
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            if kb.name in spec.get("body", {}).get("morphs", {}):
                kb.value = float(spec["body"]["morphs"][kb.name])

# outfit activo
active = spec.get("active_outfit", "casual01")
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    casual = "female_casualsuit01" in o.name or "shoes01" in o.name
    sports = "female_sportsuit01" in o.name or "shoes02" in o.name
    if casual or sports:
        show = (active == "casual01" and casual) or (active == "sports01" and sports)
        o.hide_render = not show
        o.hide_viewport = not show

# pose activa
for pb in rig.pose.bones:
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (0.0, 0.0, 0.0)
    pb.location = (0.0, 0.0, 0.0)
    pb.scale = (1.0, 1.0, 1.0)
for name, rot in spec.get("pose", {}).get("data", {}).items():
    pb = rig.pose.bones.get(name)
    if pb:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (float(rot[0]), float(rot[1]), float(rot[2]))
bpy.context.view_layer.update()


def tint_material(mat, rgb):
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
    mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
    nt.links.new(src, mix.inputs[1])
    mix.inputs[2].default_value = (*rgb, 1.0)
    nt.links.new(mix.outputs[0], inp)
    return True


appearance = spec.get("appearance", {})
skin_rgb = appearance.get("skin_tint") or [1, 1, 1]
eyes_rgb = appearance.get("eyes_tint") or [1, 1, 1]
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    for mat in o.data.materials:
        if not mat:
            continue
        low = mat.name.lower()
        if "high-poly" in low or (("eye" in low) and "eyebrow" not in low and "eyelash" not in low):
            tint_material(mat, eyes_rgb)
        if "body" in low:
            tint_material(mat, skin_rgb)

sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.resolution_x = 512; sc.render.resolution_y = 512; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
if not sc.world:
    sc.world = bpy.data.worlds.new("WorldSpec")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
for name, loc, energy in (("SpecKey", (1.5, -2.2, 2.2), 70), ("SpecFill", (-1.6, -1.2, 1.4), 30)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.shape = "DISK"; ld.size = 2.2
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("SpecCam"); cam = bpy.data.objects.new("SpecCam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.ortho_scale = 2.35
cam.location = (0.0, -4.0, 0.90)
cam.rotation_euler = (Vector((0.0, 0.0, 0.90)) - cam.location).to_track_quat("-Z", "Y").to_euler()
out = ROOT / a.out
out.parent.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
print("TRAZO_SPEC_PREVIEW_OK", str(out), flush=True)
