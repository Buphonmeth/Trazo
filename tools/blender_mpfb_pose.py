"""Primer paso foto→pose: mujer MPFB real con armature y objetivos IK.

Genera build/pose_test.png. Los objetivos IK (wrist/foot) se pueden sustituir por
los puntos normalizados detectados en una foto.
"""
from __future__ import annotations

import os
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(os.environ["APPDATA"], "Blender Foundation", "Blender", "5.3",
                  "extensions", ".user", "user_default", "mpfb", "data")
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

bpy.ops.wm.read_factory_settings(use_empty=True)
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.43, "muscle": 0.38, "weight": 0.44,
              "proportions": 0.72, "height": 0.52, "cupsize": 0.48,
              "firmness": 0.5, "race": {"asian": .15, "caucasian": .70, "african": .15}})
base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                 extra_vertex_groups=False, feet_on_ground=True,
                                 scale=0.1, macro_detail_dict=macro)
base.name = "Mujer_Posada"

def asset(rel, kind):
    try:
        ob = HumanService.add_mhclo_asset(os.path.join(UD, *rel.split("/")), base,
                                          asset_type=kind, subdiv_levels=1)
        print("ASSET_OK", kind, rel)
        return ob
    except Exception as ex:
        print("ASSET_FAIL", kind, rel, ex)

HumanService.set_character_skin(os.path.join(UD, "skins", "young_caucasian_female",
                                             "young_caucasian_female.mhmat"), base)
asset("eyes/high-poly/high-poly.mhclo", "Eyes")
asset("eyelashes/eyelashes01/eyelashes01.mhclo", "Eyelashes")
asset("eyebrows/eyebrow001/eyebrow001.mhclo", "Eyebrows")
asset("hair/long01/long01.mhclo", "Hair")

# Armature con skinning; las pose bones de brazos y piernas recibirán los ángulos
# o posiciones que salgan de los puntos de la foto.
rig = HumanService.add_builtin_rig(base, "default")
print("RIG", rig.name if rig else None)
if rig is None:
    raise SystemExit("No rig")
bpy.context.view_layer.update()

# Objetivos vacíos en los extremos actuales (se sustituirán por los de la foto).
targets = {}
for label, bone_name in (("handL", "wrist.L"), ("handR", "wrist.R"),
                         ("footL", "foot.L"), ("footR", "foot.R")):
    b = rig.data.bones[bone_name]
    world = rig.matrix_world @ b.head_local
    print("REST", label, tuple(round(v, 3) for v in world))
    e = bpy.data.objects.new("IK_" + label, None)
    e.empty_display_type = "SPHERE"
    e.empty_display_size = 0.03
    bpy.context.collection.objects.link(e)
    e.location = world
    targets[label] = e

# Restar los brazos de la pose A: acercar muñecas al cuerpo y bajarlas un poco.
for key, side in (("handL", -1), ("handR", 1)):
    e = targets[key]
    e.location.x *= 0.62
    e.location.z -= 0.46
# Pierna izquierda adelante, derecha atrás (paso de estudio).
targets["footL"].location.y -= 0.16
targets["footR"].location.y += 0.14
targets["footL"].location.z += 0.02
targets["footR"].location.z += 0.00

# IK de 2 huesos largos por brazo/pierna, sin estiramientos.
for side, arm_bone, leg_bone in (("L", "lowerarm02.L", "lowerleg02.L"),
                                 ("R", "lowerarm02.R", "lowerleg02.R")):
    pb = rig.pose.bones[arm_bone]
    c = pb.constraints.new("IK")
    c.target = targets["hand" + side]
    c.chain_count = 4
    c.use_stretch = False
    pb = rig.pose.bones[leg_bone]
    c = pb.constraints.new("IK")
    c.target = targets["foot" + side]
    c.chain_count = 4
    c.use_stretch = False
bpy.context.view_layer.update()

# Suelo / cámara / luces.
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    for c in o.bound_box:
        v = o.matrix_world @ Vector(c)
        mn.x = min(mn.x, v.x); mn.y = min(mn.y, v.y); mn.z = min(mn.z, v.z)
        mx.x = max(mx.x, v.x); mx.y = max(mx.y, v.y); mx.z = max(mx.z, v.z)
center = (mn + mx) * 0.5; h = mx.z - mn.z
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, mn.z))
floor = bpy.context.object
fm = bpy.data.materials.new("Papel"); fm.use_nodes = True
fm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.5, 0.46, 0.39, 1)
floor.data.materials.append(fm)
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); bpy.context.collection.objects.link(cam)
cam.location = (center.x + .50, center.y - 5.0, center.z + .12)
cam.rotation_euler = (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.type = "ORTHO"; cd.ortho_scale = h * 1.15; bpy.context.scene.camera = cam
for nm, loc, en, sz, col in [("Key", (-2.2, -3, center.z + 1.2), 300, 2.4, (1, .94, .86)),
                            ("Fill", (2.4, -1.8, center.z + .5), 100, 2.2, (.8, .88, 1)),
                            ("Rim", (.8, 2.4, center.z + 1), 170, 1.5, (1, .95, .86))]:
    ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.shape = "DISK"; ld.size = sz; ld.color = col
    ob = bpy.data.objects.new(nm, ld); bpy.context.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("Mundo"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.32, .30, .27, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = .5
bpy.context.scene.world = w
s = bpy.context.scene
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 24; s.cycles.use_denoising = True
s.render.resolution_x = 900; s.render.resolution_y = 1200; s.render.resolution_percentage = 100
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = os.path.join(ROOT, "build", "pose_test.png")
bpy.ops.render.render(write_still=True)
print("POSE_RENDER", s.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets", "blender", "pose_test.blend"))
