"""Genera cuatro cuerpos femeninos adultos MPFB con distinto grado de curva.

Salida: app/src/main/assets/anatomia/humano_{esbelta,natural,curva,robusta}.png
Uso: blender --background --python tools/blender_mpfb_variants.py
"""
from __future__ import annotations

import os
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "src", "main", "assets", "anatomia")
os.makedirs(OUT, exist_ok=True)

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

# peso, proporciones, altura y pecho cambian la silueta; todos son adultos.
VARIANTS = [
    ("esbelta", 0.32, 0.30, 0.56, 0.55, 0.30),
    ("natural", 0.44, 0.42, 0.62, 0.52, 0.42),
    ("curva", 0.58, 0.36, 0.76, 0.51, 0.68),
    ("robusta", 0.72, 0.46, 0.74, 0.50, 0.62),
]


def clay(name, rgb, rough=0.58):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.28
    return m


def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0,
                                         location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(material)
    return ob


def area(name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.shape = "DISK"
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


for name, weight, muscle, props, height, cup in VARIANTS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    macro = TargetService.get_default_macro_info_dict()
    macro.update({
        "gender": 0.0, "age": 0.43, "muscle": muscle, "weight": weight,
        "proportions": props, "height": height, "cupsize": cup,
        "firmness": 0.50,
        "race": {"asian": 0.15, "caucasian": 0.70, "african": 0.15},
    })
    base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                     extra_vertex_groups=False,
                                     feet_on_ground=True, scale=0.1,
                                     macro_detail_dict=macro)
    base.name = "Humano_" + name
    for p in base.data.polygons:
        p.use_smooth = True
    # Arcilla cálida de maniquí. El azul era solo material de estudio, no ropa:
    # ahora la cobertura técnica es beige-arcilla, sin azul.
    skin_mat = clay("ArcillaPiel", (0.47, 0.40, 0.34), 0.68)
    cover_mat = clay("CoberturaEstudio", (0.025, 0.025, 0.025), 0.78)
    base.data.materials.clear()
    base.data.materials.append(skin_mat)
    base.data.materials.append(cover_mat)
    mw = base.matrix_world
    for p in base.data.polygons:
        z = (mw @ p.center).z
        p.material_index = 0 if z >= 1.39 else 1

    sub = base.modifiers.new("Subdivision", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1

    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for corner in base.bound_box:
        c = base.matrix_world @ Vector(corner)
        mn.x, mn.y, mn.z = min(mn.x, c.x), min(mn.y, c.y), min(mn.z, c.z)
        mx.x, mx.y, mx.z = max(mx.x, c.x), max(mx.y, c.y), max(mx.z, c.z)
    center = (mn + mx) * 0.5
    h = mx.z - mn.z

    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, mn.z))
    floor = bpy.context.object
    fmat = clay("Papel", (0.52, 0.48, 0.41), 0.9)
    floor.data.materials.append(fmat)

    eye_white = clay("OjoBlanco", (0.80, 0.78, 0.73), 0.30)
    eye_iris = clay("Iris", (0.08, 0.10, 0.11), 0.32)
    for sx in (-1, 1):
        sphere("Ojo", (sx * 0.034, -0.118, 1.436), (0.016, 0.011, 0.012), eye_white)
        sphere("Iris", (sx * 0.034, -0.128, 1.436), (0.007, 0.004, 0.007), eye_iris)

    cam_data = bpy.data.cameras.new("Camara")
    cam = bpy.data.objects.new("Camara", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (center.x + 0.45, center.y - 5.0, center.z + 0.15)
    cam.rotation_euler = (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = h * 1.10
    bpy.context.scene.camera = cam

    area("Key", (-2.2, -3.0, center.z + 1.2), 250, 2.4,
         (1.0, 0.94, 0.86), (0, 0, center.z))
    area("Fill", (2.4, -1.8, center.z + 0.5), 90, 2.2,
         (0.78, 0.88, 1.0), (0, 0, center.z))
    area("Rim", (0.8, 2.4, center.z + 1.0), 160, 1.5,
         (1.0, 0.95, 0.86), (0, 0, center.z))

    world = bpy.data.worlds.new("Mundo")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.33, 0.31, 0.28, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    bpy.context.scene.world = world

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 900
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.filepath = os.path.join(OUT, f"humano_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("VARIANT_RENDER", name, scene.render.filepath)

    if name == "natural":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(
            ROOT, "assets", "blender", "humano_femenino_mpfb.blend"))
