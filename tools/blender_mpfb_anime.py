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


# Músculo y facciones distintas por variante. Todos son adultos.
MUSCLE_TARGETS = {
    "torso-muscle-pectoral-incr": 0.20, "torso-muscle-dorsi-incr": 0.15,
    "stomach-tone-incr": 0.28,
    "l-upperarm-muscle-incr": 0.25, "r-upperarm-muscle-incr": 0.25,
    "l-lowerarm-muscle-incr": 0.18, "r-lowerarm-muscle-incr": 0.18,
    "l-upperarm-shoulder-muscle-incr": 0.22, "r-upperarm-shoulder-muscle-incr": 0.22,
    "l-upperleg-muscle-incr": 0.20, "r-upperleg-muscle-incr": 0.20,
    "l-lowerleg-muscle-incr": 0.20, "r-lowerleg-muscle-incr": 0.20,
}
FACE_TARGETS = {
    "anime_esbelta": {
        "nose-point-up": 0.18, "mouth-lowerlip-volume-incr": 0.18,
        "chin-width-decr": 0.22, "l-cheek-bones-incr": 0.20,
        "r-cheek-bones-incr": 0.20, "eyebrows-angle-up": 0.14,
        "l-eye-corner2-up": 0.20, "r-eye-corner2-up": 0.20,
    },
    "anime_natural": {
        "nose-point-up": 0.06, "mouth-lowerlip-volume-incr": 0.34,
        "chin-width-incr": 0.08, "l-cheek-volume-incr": 0.10,
        "r-cheek-volume-incr": 0.10, "eyebrows-angle-up": 0.10,
    },
    "anime_curva": {
        "nose-point-down": 0.08, "mouth-lowerlip-volume-incr": 0.48,
        "chin-width-incr": 0.14, "l-cheek-volume-incr": 0.14,
        "r-cheek-volume-incr": 0.14, "eyebrows-angle-up": 0.18,
        "l-eye-corner2-up": 0.22, "r-eye-corner2-up": 0.22,
    },
    "anime_muy_curva": {
        "nose-point-up": 0.16, "mouth-lowerlip-volume-incr": 0.58,
        "chin-width-decr": 0.14, "l-cheek-bones-incr": 0.28,
        "r-cheek-bones-incr": 0.28, "eyebrows-angle-up": 0.22,
        "l-eye-corner2-up": 0.26, "r-eye-corner2-up": 0.26,
    },
}
ANATOMY = True  # set final: torso anatomico adulto + calzon con patron

def hair_curve(name, points, depth, material, radii=None):
    """Mechón orgánico: curva Bézier con grosor y punta afinada."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 12
    cu.bevel_depth = depth
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for i, pt in enumerate(points):
        bp = sp.bezier_points[i]
        bp.co = pt
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
        bp.radius = radii[i] if radii else 1.0
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def build_pattern_panties(base, material):
    """Calzón mínimo en V, ajustado al cuerpo por ray casting y con UV de patrón."""
    rows, cols = 28, 26
    z0, z1 = 0.695, 0.900
    verts = []
    uvs = []
    faces = []
    for ri in range(rows + 1):
        t = ri / rows
        z = z0 + (z1 - z0) * t
        half = 0.032 + t * 0.116
        for ci in range(cols + 1):
            u = ci / cols
            x = -half + 2.0 * half * u
            hit, loc, normal, _idx = base.ray_cast((x, -1.25, z), (0, 1, 0))
            if hit:
                n = normal.normalized()
                if n.y > 0:
                    n = -n
                q = loc + n * 0.0022
            else:
                q = Vector((x, -0.12, z))
            verts.append((q.x, q.y, q.z))
            uvs.append((u * 0.48 + 0.18, t * 0.42 + 0.18))
    for ri in range(rows):
        for ci in range(cols):
            a = ri * (cols + 1) + ci
            b = a + 1
            c = a + cols + 1
            d = c + 1
            faces.append((a, b, d, c))
    me = bpy.data.meshes.new("CalzonPatron")
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = uvs[vi]
    ob = bpy.data.objects.new("CalzonPatron", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def clay(name, rgb, rough=0.58):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.28
    return m


def sphere(name, loc, scale, material, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0,
                                         location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    if rot is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rot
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
    extra_targets = {**MUSCLE_TARGETS, **FACE_TARGETS.get(name, {}), **extra_targets}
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
    skin_mat = clay("PielEstudio", (0.62, 0.47, 0.38), 0.62)
    panty_mat = bpy.data.materials.new("CalzonPatron")
    panty_mat.use_nodes = True
    nt = panty_mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = 0.76
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(ROOT, "assets", "textures", "patron_encaje.jpg"))
    nt.links.new(mp.outputs[0], tex.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[2].default_value = (0.91, 0.86, 0.79, 1.0)
    nt.links.new(tex.outputs["Color"], mix.inputs[1])
    nt.links.new(mix.outputs[0], bs.inputs["Base Color"])
    base.data.materials.clear()
    base.data.materials.append(skin_mat)
    base.data.materials.append(panty_mat)
    mw = base.matrix_world
    for p in base.data.polygons:
        p.material_index = 0
    # Calzón independiente con bordes suaves y el patrón elegido.
    build_pattern_panties(base, panty_mat)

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

    eye_white = clay("OjoBlanco", (0.88, 0.85, 0.80), 0.26)
    eye_limbal = clay("LimboIris", (0.025, 0.075, 0.10), 0.30)
    eye_iris = clay("Iris", (0.08, 0.36, 0.43), 0.30)
    eye_inner = clay("IrisInterior", (0.32, 0.67, 0.70), 0.28)
    eye_pupil = clay("Pupila", (0.012, 0.012, 0.017), 0.28)
    hair_mat = clay("CabelloAnime", (0.055, 0.035, 0.030), 0.68)
    lash_mat = clay("Pestaña", (0.025, 0.018, 0.015), 0.55)
    lip_mat = clay("Labios", (0.36, 0.17, 0.16), 0.50)
    for sx in (-1, 1):
        ex = sx * 0.034
        sphere("Ojo", (ex, -0.118, 1.438), (0.022, 0.011, 0.018), eye_white)
        sphere("Iris_Limbo", (ex, -0.131, 1.438), (0.013, 0.0045, 0.014), eye_limbal)
        sphere("Iris", (ex, -0.133, 1.438), (0.0105, 0.004, 0.0115), eye_iris)
        sphere("Iris_Interior", (ex, -0.135, 1.436), (0.0065, 0.003, 0.007), eye_inner)
        sphere("Pupila", (ex, -0.137, 1.438), (0.0042, 0.003, 0.0055), eye_pupil)
        sphere("Brillo_Principal", (ex - 0.004, -0.140, 1.445),
               (0.0032, 0.002, 0.0032), eye_white)
        sphere("Brillo_Secundario", (ex + 0.004, -0.140, 1.433),
               (0.0018, 0.002, 0.0018), eye_white)
        sphere("Pestana", (ex, -0.132, 1.456),
               (0.022, 0.0038, 0.0033), lash_mat)
        sphere("Pestana_Inferior", (ex, -0.128, 1.421),
               (0.014, 0.0025, 0.0018), lash_mat)
        sphere("Ceja", (ex, -0.122, 1.480),
               (0.020, 0.004, 0.0030), hair_mat)
    # Labios con volumen simple.
    sphere("Labio_Superior", (0.0, -0.139, 1.372),
           (0.022, 0.005, 0.0045), lip_mat)
    sphere("Labio_Inferior", (0.0, -0.141, 1.365),
           (0.019, 0.005, 0.0055), lip_mat)

    # Areola y pezón en el punto más prominente real de cada mama adulta.
    if ANATOMY:
        areola_mat = clay("Areola", (0.52, 0.30, 0.25), 0.60)
        nipple_mat = clay("Pezon", (0.43, 0.22, 0.20), 0.54)
        bpy.context.view_layer.update()
        for sx in (-1, 1):
            best_y = 1e9
            best_loc = None
            best_n = None
            for ix in range(20):
                x = sx * (0.025 + ix * 0.0060)
                for iz in range(24):
                    z = 1.015 + iz * 0.0120
                    hit, loc, normal, _idx = base.ray_cast((x, -1.0, z), (0, 1, 0))
                    if hit and loc.y < best_y:
                        best_y = loc.y
                        best_loc = loc
                        best_n = normal
            if best_loc is not None:
                n = best_n.normalized()
                if n.y > 0:
                    n = -n
                q = n.to_track_quat("Z", "Y")
                a = best_loc + n * 0.0012
                sphere("Areola", (a.x, a.y, a.z), (0.021, 0.021, 0.0030), areola_mat, q)
                b = best_loc + n * 0.0042
                sphere("Pezon", (b.x, b.y, b.z), (0.0072, 0.0072, 0.0052), nipple_mat, q)
                print("NIPPLE_APEX", sx, tuple(best_loc), tuple(n))
            else:
                print("NIPPLE_RAY_MISS", sx)

    # Peinado anime: casquete, nuca y mechones curvos con punta.
    sphere("Cabello_Casco", (0.0, 0.020, 1.505), (0.098, 0.094, 0.082), hair_mat)
    sphere("Cabello_Nuca", (0.0, 0.082, 1.455), (0.093, 0.050, 0.100), hair_mat)
    hair_curve("Flequillo_A",
               [(-.060, -.105, 1.535), (-.015, -.140, 1.515),
                (.040, -.145, 1.490), (.074, -.125, 1.460)],
               .014, hair_mat, [.55, 1.0, .90, .22])
    hair_curve("Flequillo_B",
               [(-.070, -.112, 1.522), (-.038, -.145, 1.500),
                (.006, -.148, 1.478), (.048, -.132, 1.455)],
               .012, hair_mat, [.50, .95, .85, .20])
    hair_curve("Flequillo_C",
               [(-.058, -.120, 1.505), (-.060, -.145, 1.480),
                (-.074, -.138, 1.462), (-.090, -.120, 1.445)],
               .010, hair_mat, [.50, .90, .78, .18])
    for sx in (-1, 1):
        hair_curve("Mechon_Lateral_%d" % sx,
                   [(sx * .076, -.060, 1.500), (sx * .096, -.045, 1.420),
                    (sx * .090, -.040, 1.340), (sx * .074, -.035, 1.300)],
                   .017, hair_mat, [.70, 1.0, .78, .25])
        hair_curve("Mechon_Fino_%d" % sx,
                   [(sx * .082, -.080, 1.485), (sx * .086, -.075, 1.405),
                    (sx * .074, -.065, 1.330), (sx * .060, -.055, 1.285)],
                   .010, hair_mat, [.50, .80, .60, .18])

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

    if name == "anime_natural":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(
            ROOT, "assets", "blender", "anime_femenino_mpfb.blend"))
