"""T7 — aplica / mide / resetea y renderiza la pose activa de CharacterSpec3D.

Carga la escena T6 (rig + outfit casual01), aplica los morphs guardados y la pose
del spec, mide desplazamiento de cuerpo/ropa contra rest, resetea y comprueba
residuo, y renderiza la pose. Uso:
  blender --background --python tools/trazo_pose_preview.py
"""
import json
import os
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "assets/characters/t4_mpfb_base/character.json"
BLEND = ROOT / "assets/models/base_t3/trazo_base_t6_wardrobe_v01.blend"
POSE_BLEND = ROOT / "assets/models/base_t3/trazo_base_t7_pose_v01.blend"
PREV = ROOT / "assets/characters/t4_mpfb_base/pose_preview"
OUT = ROOT / "docs/references/t7_pose_results.json"
PREV.mkdir(parents=True, exist_ok=True)

spec = json.loads(SPEC.read_text(encoding="utf-8"))
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
rig = bpy.data.objects.get("Mujer_Base_MPFB.rig")
body = bpy.data.objects.get("Mujer_Base_MPFB")
cl = next((o for o in bpy.data.objects if o.type == "MESH" and "female_casualsuit01" in o.name), None)


def coords(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    a = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return a


def max_delta(a, b):
    return max(((p - q).length for p, q in zip(a, b)), default=0.0)


def reset_pose():
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()


# ocultar outfits no activos; dejar casual01 visible
for o in bpy.data.objects:
    if o.type == "MESH" and ("female_sportsuit01" in o.name or "shoes02" in o.name):
        o.hide_render = True
        o.hide_viewport = True
    if o.type == "MESH" and ("female_casualsuit01" in o.name or "shoes01" in o.name):
        o.hide_render = False
        o.hide_viewport = False

# aplicar morphs del estado (si existen)
applied_morphs = 0
if body and body.data.shape_keys:
    for kb in body.data.shape_keys.key_blocks:
        if kb.name in spec.get("body", {}).get("morphs", {}):
            kb.value = float(spec["body"]["morphs"][kb.name])
            applied_morphs += 1

reset_pose()
rest_body = coords(body)
rest_cloth = coords(cl) if cl else []
pose = spec.get("pose", {})
applied_bones = []
for name, rot in pose.get("data", {}).items():
    pb = rig.pose.bones.get(name)
    if pb is not None:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (float(rot[0]), float(rot[1]), float(rot[2]))
        applied_bones.append(name)
bpy.context.view_layer.update()
pose_body = coords(body)
pose_cloth = coords(cl) if cl else []
body_delta = max_delta(rest_body, pose_body)
cloth_delta = max_delta(rest_cloth, pose_cloth) if rest_cloth else 0.0
print("T7_POSE", pose.get("name"), "bones", applied_bones, "body_delta", body_delta, "cloth_delta", cloth_delta, flush=True)

# render de la pose activa
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 12; sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.resolution_x = 512; sc.render.resolution_y = 512; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
if not sc.world:
    sc.world = bpy.data.worlds.new("W")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
for name, loc, energy in (("KeyT7", (1.5, -2.2, 2.2), 70), ("FillT7", (-1.6, -1.2, 1.4), 30)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.shape = "DISK"; ld.size = 2.2
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("CamT7"); cam = bpy.data.objects.new("CamT7", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = "ORTHO"; cd.ortho_scale = 2.35
cam.location = (0.0, -4.0, 0.90)
cam.rotation_euler = (Vector((0.0, 0.0, 0.90)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = str(PREV / f"{pose.get('name', 'pose')}_front.png")
bpy.ops.render.render(write_still=True)
print("T7_RENDER", sc.render.filepath, flush=True)

# guardar candidato con la pose aplicada
try:
    bpy.ops.wm.save_as_mainfile(filepath=str(POSE_BLEND))
    print("T7_SAVED", str(POSE_BLEND), flush=True)
except Exception as e:
    print("T7_SAVE_ERR", repr(e), flush=True)

# reset y medir residuo (se hace tras render para no alterar la imagen)
reset_pose()
reset_body = coords(body)
reset_cloth = coords(cl) if cl else []
res_body = max_delta(rest_body, reset_body)
res_cloth = max_delta(rest_cloth, reset_cloth) if rest_cloth else 0.0
print("T7_RESET_RESIDUAL", res_body, res_cloth, flush=True)

data = {
    "tool": "T7 Editor de Pose v0.1",
    "pose": pose,
    "applied_bones": applied_bones,
    "applied_morphs": applied_morphs,
    "body_delta_m": body_delta,
    "cloth_delta_m": cloth_delta,
    "reset_residual_body_m": res_body,
    "reset_residual_cloth_m": res_cloth,
    "preview": str((PREV / f"{pose.get('name', 'pose')}_front.png").relative_to(ROOT)).replace("\\", "/"),
    "preview_exists": (PREV / f"{pose.get('name', 'pose')}_front.png").exists(),
    "pose_blend": str(POSE_BLEND.relative_to(ROOT)).replace("\\", "/"),
    "note": "v0.1: biblioteca de 3 poses, aplicación a rig/clothes, reset y preview. No UI nativa.",
}
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("T7_DONE", json.dumps({"pose": pose.get("name"), "preview": data["preview"]}, ensure_ascii=False), flush=True)
