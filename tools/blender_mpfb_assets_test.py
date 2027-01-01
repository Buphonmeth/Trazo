"""Prueba de activos MakeHuman reales: piel, ojos, pestañas, cejas y pelo."""
import os
import bpy
from mathutils import Vector
import bpy as _bpy_pre
_bpy_pre.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build")
UD = os.path.join(os.environ["APPDATA"], "Blender Foundation", "Blender", "5.3",
                  "extensions", ".user", "user_default", "mpfb", "data")

bpy.ops.wm.read_factory_settings(use_empty=True)
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.43, "muscle": 0.42, "weight": 0.44,
              "proportions": 0.72, "height": 0.52, "cupsize": 0.48,
              "firmness": 0.5, "race": {"asian": .15, "caucasian": .7, "african": .15}})
base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                 extra_vertex_groups=False, feet_on_ground=True,
                                 scale=0.1, macro_detail_dict=macro)
base.name = "Mujer_Adulto"

def apply(path, kind):
    try:
        ob = HumanService.add_mhclo_asset(path, base, asset_type=kind, subdiv_levels=1)
        print("ASSET_OK", kind, path, ob.name if ob else None)
    except Exception as ex:
        print("ASSET_FAIL", kind, type(ex).__name__, ex)

try:
    HumanService.set_character_skin(os.path.join(UD, "skins", "young_caucasian_female", "young_caucasian_female.mhmat"), base)
    print("SKIN_OK")
except Exception as ex:
    print("SKIN_FAIL", type(ex).__name__, ex)
apply(os.path.join(UD, "eyes", "high-poly", "high-poly.mhclo"), "Eyes")
apply(os.path.join(UD, "eyelashes", "eyelashes01", "eyelashes01.mhclo"), "Eyelashes")
apply(os.path.join(UD, "eyebrows", "eyebrow001", "eyebrow001.mhclo"), "Eyebrows")
apply(os.path.join(UD, "hair", "long01", "long01.mhclo"), "Hair")

bpy.context.view_layer.update()
# bounds from all mesh objects except floor
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != "MESH": continue
    for c in o.bound_box:
        v = o.matrix_world @ Vector(c)
        mn.x = min(mn.x, v.x); mn.y = min(mn.y, v.y); mn.z = min(mn.z, v.z)
        mx.x = max(mx.x, v.x); mx.y = max(mx.y, v.y); mx.z = max(mx.z, v.z)
center = (mn + mx) * 0.5; h = mx.z - mn.z
print("BOUNDS", tuple(mn), tuple(mx), h)

bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, mn.z))
floor = bpy.context.object
fm = bpy.data.materials.new("Papel"); fm.use_nodes = True
fb = fm.node_tree.nodes.get("Principled BSDF"); fb.inputs["Base Color"].default_value = (0.52, 0.48, 0.41, 1)
floor.data.materials.append(fm)

cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); bpy.context.collection.objects.link(cam)
cam.location = (center.x + .45, center.y - 5.0, center.z + .15)
cam.rotation_euler = (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.type = "ORTHO"; cd.ortho_scale = h * 1.10; bpy.context.scene.camera = cam

for nm, loc, en, sz, col in [
    ("Key", (-2.2, -3, center.z + 1.2), 320, 2.4, (1, .94, .86)),
    ("Fill", (2.4, -1.8, center.z + .5), 110, 2.2, (.80, .88, 1)),
    ("Rim", (.8, 2.4, center.z + 1), 180, 1.5, (1, .95, .86))]:
    ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = sz; ld.color = col
    ob = bpy.data.objects.new(nm, ld); bpy.context.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

w = bpy.data.worlds.new("Mundo"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.34, .32, .29, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = .5
bpy.context.scene.world = w
s = bpy.context.scene
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 32; s.cycles.use_denoising = True
s.render.resolution_x = 900; s.render.resolution_y = 1200; s.render.resolution_percentage = 100
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = os.path.join(OUT, "asset_test.png")
bpy.ops.render.render(write_still=True)
print("ASSET_RENDER", s.render.filepath)
