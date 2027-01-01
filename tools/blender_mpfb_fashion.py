"""Catálogo de moda: mujer adulta MPFB con ropa real MakeHuman y acabado de estudio.

Genera cuatro looks en app/src/main/assets/anatomia/look_*.png.
Uso: blender --background --python tools/blender_mpfb_fashion.py
"""
from __future__ import annotations

import os
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "src", "main", "assets", "anatomia")
os.makedirs(OUT, exist_ok=True)
UD = os.path.join(os.environ["APPDATA"], "Blender Foundation", "Blender", "5.3",
                  "extensions", ".user", "user_default", "mpfb", "data")
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

ONLY = os.environ.get("LOOK_ONLY")
LOOKS = [
    ("look_elegante", "Traje sastre elegante", "female_elegantsuit01", "long01", "shoes01"),
    ("look_casual", "Casual urbano", "female_casualsuit01", "ponytail01", "shoes02"),
    ("look_fino", "Conjunto fino", "female_casualsuit02", "bob01", "shoes03"),
    ("look_deportivo", "Deportivo ligero", "female_sportsuit01", "ponytail01", "shoes04"),
]
if ONLY:
    LOOKS = [l for l in LOOKS if l[0] == ONLY]


def add_asset(relpath, kind):
    path = os.path.join(UD, *relpath.split("/"))
    if not os.path.isfile(path):
        print("ASSET_MISSING", kind, path)
        return None
    try:
        ob = HumanService.add_mhclo_asset(path, base, asset_type=kind, subdiv_levels=1)
        print("ASSET_OK", kind, relpath)
        return ob
    except Exception as ex:
        print("ASSET_FAIL", kind, relpath, ex)
        return None


for name, title, outfit, hair, shoes in LOOKS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    macro = TargetService.get_default_macro_info_dict()
    macro.update({"gender": 0.0, "age": 0.43, "muscle": 0.38, "weight": 0.43,
                  "proportions": 0.72, "height": 0.52, "cupsize": 0.42,
                  "firmness": 0.5, "race": {"asian": .15, "caucasian": .70, "african": .15}})
    base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                     extra_vertex_groups=False, feet_on_ground=True,
                                     scale=0.1, macro_detail_dict=macro)
    base.name = "Modelo_" + name
    face_targets = {
        "head-scale-horiz-incr": .32, "head-scale-vert-incr": .30,
        "mouth-lowerlip-volume-incr": .34, "eyebrows-angle-up": .14,
        "nose-point-up": .08, "chin-width-incr": .06,
    }
    for tname, tw in face_targets.items():
        p = TargetService.target_full_path(tname)
        if p:
            try:
                TargetService.load_target(base, p, weight=tw, name=tname)
            except Exception as ex:
                print("TARGET_FAIL", tname, ex)
    HumanService.set_character_skin(os.path.join(UD, "skins", "young_caucasian_female",
                                                 "young_caucasian_female.mhmat"), base)
    add_asset("eyes/high-poly/high-poly.mhclo", "Eyes")
    add_asset("eyelashes/eyelashes01/eyelashes01.mhclo", "Eyelashes")
    add_asset("eyebrows/eyebrow001/eyebrow001.mhclo", "Eyebrows")
    add_asset("hair/" + hair + "/" + hair + ".mhclo", "Hair")
    add_asset("clothes/" + outfit + "/" + outfit + ".mhclo", "Clothes")
    if shoes:
        add_asset("clothes/" + shoes + "/" + shoes + ".mhclo", "Clothes")

    bpy.context.view_layer.update()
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
    floor = bpy.context.object; floor.name = "Fondo"
    fm = bpy.data.materials.new("Fondo"); fm.use_nodes = True
    fb = fm.node_tree.nodes.get("Principled BSDF")
    fb.inputs["Base Color"].default_value = (0.44, 0.40, 0.35, 1)
    fb.inputs["Roughness"].default_value = 0.9
    floor.data.materials.append(fm)

    cd = bpy.data.cameras.new("Camara"); cam = bpy.data.objects.new("Camara", cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (center.x + .38, center.y - 5.0, center.z + .10)
    cam.rotation_euler = (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.type = "ORTHO"; cd.ortho_scale = h * 1.08; bpy.context.scene.camera = cam

    for nm, loc, en, sz, col in [
        ("Key", (-2.2, -3, center.z + 1.2), 300, 2.4, (1, .94, .86)),
        ("Fill", (2.4, -1.8, center.z + .5), 100, 2.2, (.80, .88, 1)),
        ("Rim", (.8, 2.4, center.z + 1), 170, 1.5, (1, .95, .86))]:
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.shape = "DISK"; ld.size = sz; ld.color = col
        ob = bpy.data.objects.new(nm, ld); bpy.context.collection.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    w = bpy.data.worlds.new("Mundo"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (.32, .30, .27, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = .5
    bpy.context.scene.world = w
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 32; s.cycles.use_denoising = True
    s.render.resolution_x = 900; s.render.resolution_y = 1200; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("LOOK_RENDER", name, title, s.render.filepath)
