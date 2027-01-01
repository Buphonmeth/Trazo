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

import bpy as _bpy_pre
_bpy_pre.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

# peso, proporciones, altura y pecho cambian la silueta; todos son adultos.
VARIANTS = [
    # nombre, peso, músculo, proporciones, altura, pecho, targets extra.
    # Peso moderado: las curvas vienen de cintura/cadera/busto, no de obesidad.
    ("anime_esbelta", 0.36, 0.30, 0.68, 0.53, 0.30, {
        "head-scale-horiz-incr": 0.45, "head-scale-vert-incr": 0.40,
        "l-eye-scale-incr": 0.55, "r-eye-scale-incr": 0.55,
        "measure-waist-circ-decr": 0.32,
        "measure-hips-circ-incr": 0.12,
        "measure-bust-circ-incr": 0.10,
    }),
    ("anime_natural", 0.42, 0.36, 0.72, 0.52, 0.40, {
        "head-scale-horiz-incr": 0.42, "head-scale-vert-incr": 0.38,
        "l-eye-scale-incr": 0.52, "r-eye-scale-incr": 0.52,
        "measure-waist-circ-decr": 0.34,
        "measure-hips-circ-incr": 0.30,
        "measure-bust-circ-incr": 0.22,
        "buttocks-volume-incr": 0.15,
    }),
    ("anime_curva", 0.46, 0.34, 0.78, 0.51, 0.60, {
        "head-scale-horiz-incr": 0.38, "head-scale-vert-incr": 0.35,
        "l-eye-scale-incr": 0.50, "r-eye-scale-incr": 0.50,
        "measure-waist-circ-decr": 0.52,
        "measure-hips-circ-incr": 0.55,
        "measure-bust-circ-incr": 0.38,
        "buttocks-volume-incr": 0.35,
        "l-upperleg-scale-horiz-incr": 0.25, "r-upperleg-scale-horiz-incr": 0.25,
    }),
    ("anime_muy_curva", 0.50, 0.36, 0.80, 0.50, 0.72, {
        "head-scale-horiz-incr": 0.34, "head-scale-vert-incr": 0.32,
        "l-eye-scale-incr": 0.48, "r-eye-scale-incr": 0.48,
        "measure-waist-circ-decr": 0.58,
        "measure-hips-circ-incr": 0.72,
        "measure-bust-circ-incr": 0.50,
        "buttocks-volume-incr": 0.50,
        "l-upperleg-scale-horiz-incr": 0.38, "r-upperleg-scale-horiz-incr": 0.38,
    }),
]


def clay(name, rgb, rough=0.58):
    """Material cel: Difusión -> Shader to RGB -> ColorRamp constante -> Emisión."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    boost = nt.nodes.new("ShaderNodeMixRGB")
    boost.blend_type = "MULTIPLY"
    boost.inputs[0].default_value = 1.0
    boost.inputs[2].default_value = (3.2, 3.2, 3.2, 1.0)
    diff.inputs["Color"].default_value = (1, 1, 1, 1)
    nt.links.new(diff.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs[0], boost.inputs[1])
    nt.links.new(boost.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], emit.inputs["Color"])
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.05
    cr.elements[0].color = (rgb[0] * 0.42, rgb[1] * 0.42, rgb[2] * 0.48, 1)
    cr.elements[1].position = 0.18
    cr.elements[1].color = (rgb[0] * 0.68, rgb[1] * 0.68, rgb[2] * 0.75, 1)
    e2 = cr.elements.new(0.34)
    e2.color = (rgb[0] * 0.88, rgb[1] * 0.88, rgb[2] * 0.94, 1)
    e3 = cr.elements.new(0.55)
    e3.color = (rgb[0], rgb[1], rgb[2], 1)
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


ONLY = os.environ.get("ANIME_ONLY")
if ONLY:
    VARIANTS[:] = [v for v in VARIANTS if v[0] == ONLY]
for name, weight, muscle, props, height, cup, extra_targets in VARIANTS:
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
    # Morphs finos de anime: cabeza/ojos algo mayores y curvas por cintura,
    # cadera, busto y muslo; no se usa sobrepeso.
    for target_name, weight_value in extra_targets.items():
        tp = TargetService.target_full_path(target_name)
        if tp:
            try:
                TargetService.load_target(base, tp, weight=weight_value, name=target_name)
            except Exception as ex:
                print("TARGET_FAIL", target_name, ex)
    for p in base.data.polygons:
        p.use_smooth = True
    # Arcilla cálida de maniquí. El azul era solo material de estudio, no ropa:
    # ahora la cobertura técnica es beige-arcilla, sin azul.
    skin_mat = clay("ArcillaPiel", (0.72, 0.54, 0.44), 0.68)
    cover_mat = clay("CoberturaEstudio", (0.20, 0.18, 0.20), 0.78)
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

    eye_white = clay("OjoBlanco", (0.86, 0.83, 0.78), 0.30)
    eye_iris = clay("Iris", (0.06, 0.23, 0.28), 0.32)
    eye_pupil = clay("Pupila", (0.015, 0.015, 0.02), 0.30)
    hair_mat = clay("CabelloAnime", (0.055, 0.035, 0.030), 0.68)
    lash_mat = clay("Pestaña", (0.025, 0.018, 0.015), 0.55)
    for sx in (-1, 1):
        sphere("Ojo", (sx * 0.034, -0.119, 1.438), (0.020, 0.011, 0.016), eye_white)
        sphere("Iris", (sx * 0.034, -0.131, 1.438), (0.011, 0.004, 0.012), eye_iris)
        sphere("Pupila", (sx * 0.034, -0.135, 1.438), (0.0050, 0.003, 0.006), eye_pupil)
        sphere("Brillo", (sx * 0.034 - 0.0035, -0.138, 1.443),
               (0.0028, 0.002, 0.003), eye_white)
        sphere("Pestana", (sx * 0.034, -0.132, 1.454),
               (0.020, 0.0035, 0.0030), lash_mat)
        sphere("Ceja", (sx * 0.034, -0.122, 1.477),
               (0.019, 0.004, 0.0028), hair_mat)

    # Peinado anime: casquete que rodea el cráneo, flequillo y mechones laterales.
    # El centro y los radios se ajustaron al cráneo MPFB ya escalado.
    sphere("Cabello_Casco", (0.0, 0.020, 1.505), (0.098, 0.094, 0.082), hair_mat)
    sphere("Cabello_Nuca", (0.0, 0.082, 1.455), (0.093, 0.050, 0.100), hair_mat)
    for i, x in enumerate((-0.060, -0.030, 0.0, 0.030, 0.060)):
        sphere("Flequillo_%d" % i, (x, -0.112, 1.495 + abs(x) * 0.10),
               (0.026, 0.020, 0.050 - abs(x) * 0.10), hair_mat)
    for sx in (-1, 1):
        sphere("Mechon_Lateral", (sx * 0.091, -0.020, 1.430),
               (0.027, 0.045, 0.115), hair_mat)
        sphere("Mechon_Fino", (sx * 0.078, -0.070, 1.400),
               (0.015, 0.025, 0.095), hair_mat)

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
    scene.render.filepath = os.path.join(OUT, f"humano_{name}_toon.png")
    bpy.ops.render.render(write_still=True)
    print("VARIANT_RENDER", name, scene.render.filepath)

    if name == "anime_natural" and not ONLY:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(
            ROOT, "assets", "blender", "anime_femenino_mpfb.blend"))
