"""Variantes anime adultas con activos reales de MakeHuman (piel, ojos, pelo).

Con ANIME_FACE=1 usa rostro anime (ojos mayores, nariz/boca/mentón pequeños),
pelo largo negro azulado y flequillo recto hime. La salida lleva sufijo _animeface.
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

ONLY = os.environ.get("ANIME_ONLY")
VARIANTS = [
    ("anime_esbelta", 0.36, 0.30, 0.68, 0.53, 0.30, "bob01"),
    ("anime_natural", 0.42, 0.36, 0.72, 0.52, 0.40, "long01"),
    ("anime_curva", 0.46, 0.34, 0.78, 0.51, 0.60, "ponytail01"),
    ("anime_muy_curva", 0.50, 0.36, 0.80, 0.50, 0.72, "long01"),
]
if ONLY:
    VARIANTS = [v for v in VARIANTS if v[0] == ONLY]

MUSCLE_TARGETS = {
    "torso-muscle-pectoral-incr": 0.18, "torso-muscle-dorsi-incr": 0.15,
    "stomach-tone-incr": 0.25,
    "l-upperarm-muscle-incr": 0.24, "r-upperarm-muscle-incr": 0.24,
    "l-lowerarm-muscle-incr": 0.18, "r-lowerarm-muscle-incr": 0.18,
    "l-upperarm-shoulder-muscle-incr": 0.20, "r-upperarm-shoulder-muscle-incr": 0.20,
    "l-upperleg-muscle-incr": 0.18, "r-upperleg-muscle-incr": 0.18,
    "l-lowerleg-muscle-incr": 0.18, "r-lowerleg-muscle-incr": 0.18,
}
FACE_TARGETS = {
    "anime_esbelta": {
        "head-scale-horiz-incr": 0.40, "head-scale-vert-incr": 0.36,
        "nose-point-up": 0.18, "mouth-lowerlip-volume-incr": 0.20,
        "chin-width-decr": 0.22, "l-cheek-bones-incr": 0.20,
        "r-cheek-bones-incr": 0.20, "eyebrows-angle-up": 0.14,
        "l-eye-corner2-up": 0.20, "r-eye-corner2-up": 0.20,
    },
    "anime_natural": {
        "head-scale-horiz-incr": 0.36, "head-scale-vert-incr": 0.32,
        "nose-point-up": 0.06, "mouth-lowerlip-volume-incr": 0.34,
        "chin-width-incr": 0.08, "l-cheek-volume-incr": 0.10,
        "r-cheek-volume-incr": 0.10, "eyebrows-angle-up": 0.10,
    },
    "anime_curva": {
        "head-scale-horiz-incr": 0.32, "head-scale-vert-incr": 0.30,
        "nose-point-down": 0.08, "mouth-lowerlip-volume-incr": 0.46,
        "chin-width-incr": 0.14, "l-cheek-volume-incr": 0.12,
        "r-cheek-volume-incr": 0.12, "eyebrows-angle-up": 0.18,
        "l-eye-corner2-up": 0.22, "r-eye-corner2-up": 0.22,
    },
    "anime_muy_curva": {
        "head-scale-horiz-incr": 0.30, "head-scale-vert-incr": 0.28,
        "nose-point-up": 0.16, "mouth-lowerlip-volume-incr": 0.56,
        "chin-width-decr": 0.14, "l-cheek-bones-incr": 0.28,
        "r-cheek-bones-incr": 0.28, "eyebrows-angle-up": 0.22,
        "l-eye-corner2-up": 0.26, "r-eye-corner2-up": 0.26,
    },
}
CURVE_TARGETS = {
    "anime_esbelta": {"measure-waist-circ-decr": 0.26, "measure-hips-circ-incr": 0.10,
                      "measure-bust-circ-incr": 0.06},
    "anime_natural": {"measure-waist-circ-decr": 0.30, "measure-hips-circ-incr": 0.24,
                      "measure-bust-circ-incr": 0.18, "buttocks-volume-incr": 0.15},
    "anime_curva": {"measure-waist-circ-decr": 0.48, "measure-hips-circ-incr": 0.52,
                    "measure-bust-circ-incr": 0.32, "buttocks-volume-incr": 0.35,
                    "l-upperleg-scale-horiz-incr": 0.22, "r-upperleg-scale-horiz-incr": 0.22},
    "anime_muy_curva": {"measure-waist-circ-decr": 0.56, "measure-hips-circ-incr": 0.70,
                        "measure-bust-circ-incr": 0.44, "buttocks-volume-incr": 0.48,
                        "l-upperleg-scale-horiz-incr": 0.34, "r-upperleg-scale-horiz-incr": 0.34},
}


def make_panty_material():
    mat = bpy.data.materials.new("CalzonPatron")
    mat.use_nodes = True
    nt = mat.node_tree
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
    mix.inputs[2].default_value = (0.94, 0.91, 0.86, 1.0)
    nt.links.new(tex.outputs["Color"], mix.inputs[1])
    nt.links.new(mix.outputs[0], bs.inputs["Base Color"])
    return mat


def build_pattern_panties(base, material):
    rows, cols = 30, 28
    z0, z1 = 0.730, 0.885
    verts, uvs, faces = [], [], []
    for ri in range(rows + 1):
        t = ri / rows
        z = z0 + (z1 - z0) * t
        half = 0.020 + t * 0.090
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
            uvs.append((u * 0.78 + 0.12, t * 0.62 + 0.12))
    for ri in range(rows):
        for ci in range(cols):
            a = ri * (cols + 1) + ci
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    me = bpy.data.meshes.new("CalzonPatron")
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            uv.data[li].uv = uvs[me.loops[li].vertex_index]
    ob = bpy.data.objects.new("CalzonPatron", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def make_anime_bangs():
    """Flequillo recto hime, como lámina de pelo ajustada a la frente real."""
    mat = hair_material("hime")
    rows, cols = 16, 30
    top, bottom = 1.530, 1.455
    verts, faces = [], []
    for ri in range(rows + 1):
        t = ri / rows
        for ci in range(cols + 1):
            u = ci / cols
            j = (.004 if ci % 5 == 1 else .0) + (.0015 if ci % 2 else 0.0)
            edge = bottom - j - .014 * abs(2 * u - 1) ** 2
            z = top + (edge - top) * t
            # La lámina se estrecha hacia la coronilla para no hacer un rectángulo.
            half = .079 * max(.22, (1.0 - ((z - bottom) / .092) ** 2) ** .5)
            x = -half + 2 * half * u
            hit, loc, normal, _ = base.ray_cast((x, -1.2, z), (0, 1, 0))
            if hit:
                n = normal.normalized()
                if n.y > 0:
                    n = -n
                q = loc + n * .0032
            else:
                q = Vector((x, -.105, z))
            verts.append((q.x, q.y, q.z))
    for ri in range(rows):
        for ci in range(cols):
            k = ri * (cols + 1) + ci
            faces.append((k, k + 1, k + cols + 2, k + cols + 1))
    me = bpy.data.meshes.new("FlequilloAnime")
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            ci = vi % (cols + 1); ri = vi // (cols + 1)
            uv.data[li].uv = (ci / cols, 1.0 - ri / rows)
    ob = bpy.data.objects.new("FlequilloAnime", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    solid = ob.modifiers.new("Grosor", "SOLIDIFY")
    solid.thickness = .003
    return ob


def hair_material(style="hime"):
    mat = bpy.data.materials.new("CabelloAnime_" + style)
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = .31
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(ROOT, "assets", "textures", "anime", f"hair_{style}.png"))
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    return mat


def hair_ribbon(mat, pts, widths):
    """Mecha ancha afilada, siguiendo una polilínea 3D (como la referencia)."""
    verts, faces = [], []
    for (x, y, z), w in zip(pts, widths):
        verts.append((x - w / 2, y, z)); verts.append((x + w / 2, y, z))
    for i in range(len(pts) - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new("MechaAnime"); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = ((vi % 2), 1.0 - (vi // 2) / max(1, len(pts) - 1))
    ob = bpy.data.objects.new("MechaAnime", me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    solid = ob.modifiers.new("Grosor", "SOLIDIFY"); solid.thickness = .0025
    return ob


def make_extra_hair(style):
    """Opciones extra basadas en la malla de melena larga en capas de la referencia."""
    mat = hair_material(style)
    if style == "cortina":
        # Flequillo abierto en cortina: capas que salen de la raya central.
        for sx in (-1, 1):
            hair_ribbon(mat, [(sx*.006, -.132, 1.530), (sx*.026, -.150, 1.512),
                              (sx*.047, -.154, 1.486), (sx*.062, -.150, 1.462)],
                        [.008, .012, .010, .002])
            hair_ribbon(mat, [(sx*.003, -.130, 1.532), (sx*.018, -.151, 1.515),
                              (sx*.036, -.156, 1.484), (sx*.050, -.150, 1.448),
                              (sx*.058, -.143, 1.420)], [.008, .013, .012, .007, .001])
            hair_ribbon(mat, [(sx*.010, -.126, 1.530), (sx*.040, -.148, 1.500),
                              (sx*.068, -.150, 1.450), (sx*.075, -.142, 1.390),
                              (sx*.070, -.137, 1.330), (sx*.085, -.135, 1.290)],
                        [.008, .013, .012, .010, .007, .001])
            hair_ribbon(mat, [(sx*.050, -.115, 1.525), (sx*.085, -.130, 1.480),
                              (sx*.095, -.145, 1.400), (sx*.090, -.145, 1.300),
                              (sx*.105, -.140, 1.220), (sx*.125, -.132, 1.160)],
                        [.010, .014, .013, .011, .008, .001])
    elif style == "capas":
        make_anime_bangs()
        for sx in (-1, 1):
            hair_ribbon(mat, [(sx*.068, -.118, 1.510), (sx*.083, -.136, 1.455),
                              (sx*.080, -.145, 1.385), (sx*.092, -.146, 1.320),
                              (sx*.112, -.140, 1.265), (sx*.132, -.131, 1.220)],
                        [.012, .016, .015, .012, .008, .001])
            hair_ribbon(mat, [(sx*.076, -.112, 1.505), (sx*.092, -.130, 1.445),
                              (sx*.100, -.140, 1.370), (sx*.110, -.142, 1.295),
                              (sx*.125, -.135, 1.230), (sx*.135, -.125, 1.190)],
                        [.010, .014, .013, .010, .006, .001])
            hair_ribbon(mat, [(sx*.055, -.125, 1.520), (sx*.072, -.145, 1.470),
                              (sx*.078, -.150, 1.410), (sx*.095, -.148, 1.355),
                              (sx*.108, -.140, 1.310)], [.007, .012, .012, .008, .001])
    elif style == "ondas":
        # Flequillo en cortina + melena larga ondulada con puntas curvadas.
        for sx in (-1, 1):
            hair_ribbon(mat, [(sx*.005, -.132, 1.531), (sx*.030, -.153, 1.510),
                              (sx*.055, -.153, 1.480), (sx*.066, -.146, 1.455)],
                        [.008, .013, .011, .001])
            hair_ribbon(mat, [(sx*.045, -.120, 1.525), (sx*.080, -.134, 1.485),
                              (sx*.084, -.146, 1.410), (sx*.068, -.148, 1.340),
                              (sx*.085, -.146, 1.270), (sx*.108, -.142, 1.200),
                              (sx*.100, -.138, 1.140), (sx*.075, -.132, 1.100),
                              (sx*.070, -.128, 1.060)], [.010, .015, .016, .014, .012, .010, .008, .005, .001])
            hair_ribbon(mat, [(sx*.075, -.112, 1.505), (sx*.098, -.130, 1.450),
                              (sx*.108, -.142, 1.380), (sx*.090, -.148, 1.310),
                              (sx*.108, -.146, 1.240), (sx*.140, -.140, 1.180),
                              (sx*.150, -.132, 1.125), (sx*.135, -.126, 1.085),
                              (sx*.155, -.122, 1.050)], [.009, .014, .015, .013, .011, .009, .007, .004, .001])
            hair_ribbon(mat, [(sx*.060, -.122, 1.510), (sx*.085, -.138, 1.470),
                              (sx*.092, -.147, 1.405), (sx*.075, -.150, 1.350),
                              (sx*.090, -.147, 1.290), (sx*.118, -.140, 1.230),
                              (sx*.120, -.132, 1.185), (sx*.102, -.127, 1.155)],
                        [.008, .012, .013, .011, .009, .007, .004, .001])


for name, weight, muscle, props, height, cup, hair_name in VARIANTS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    macro = TargetService.get_default_macro_info_dict()
    macro.update({"gender": 0.0, "age": 0.43, "muscle": muscle, "weight": weight,
                  "proportions": props, "height": height, "cupsize": cup,
                  "firmness": 0.5,
                  "race": {"asian": .15, "caucasian": .70, "african": .15}})
    base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                     extra_vertex_groups=False, feet_on_ground=True,
                                     scale=0.1, macro_detail_dict=macro)
    base.name = "Mujer_Adulta_" + name
    targets = {**FACE_TARGETS.get(name, {}), **CURVE_TARGETS.get(name, {}), **MUSCLE_TARGETS}
    if os.environ.get("ANIME_FACE") == "1":
        targets.update({
            "l-eye-scale-incr": .52, "r-eye-scale-incr": .52,
            "l-eye-height1-incr": .34, "r-eye-height1-incr": .34,
            "l-eye-height2-incr": .36, "r-eye-height2-incr": .36,
            "l-eye-height3-incr": .32, "r-eye-height3-incr": .32,
            "l-eye-corner2-up": .35, "r-eye-corner2-up": .35,
            "nose-scale-depth-decr": .68, "nose-scale-horiz-decr": .58,
            "nose-scale-vert-decr": .55, "mouth-scale-horiz-decr": .36,
            "mouth-lowerlip-height-decr": .15,
            "chin-width-decr": .48, "head-scale-horiz-incr": .24,
            "head-scale-vert-incr": .34, "l-cheek-volume-incr": .10,
            "r-cheek-volume-incr": .10, "eyebrows-angle-up": .12,
        })
    for tname, tweight in targets.items():
        path = TargetService.target_full_path(tname)
        if path:
            try:
                TargetService.load_target(base, path, weight=tweight, name=tname)
            except Exception as ex:
                print("TARGET_FAIL", tname, ex)

    skin = os.path.join(UD, "skins", "young_caucasian_female", "young_caucasian_female.mhmat")
    HumanService.set_character_skin(skin, base)
    for sub, fname, kind in [
        ("eyes/high-poly", "high-poly.mhclo", "Eyes"),
        ("eyelashes/eyelashes01", "eyelashes01.mhclo", "Eyelashes"),
        ("eyebrows/eyebrow001", "eyebrow001.mhclo", "Eyebrows"),
        ("hair/" + hair_name, hair_name + ".mhclo", "Hair"),
    ]:
        path = os.path.join(UD, *sub.split("/"), fname)
        try:
            HumanService.add_mhclo_asset(path, base, asset_type=kind, subdiv_levels=1)
            print("ASSET_OK", name, kind, hair_name if kind == "Hair" else "")
        except Exception as ex:
            print("ASSET_FAIL", name, kind, ex)

    if os.environ.get("ANIME_FACE") == "1":
        for mat in bpy.data.materials:
            if mat.use_nodes and (hair_name.lower() in mat.name.lower() or "hair" in mat.name.lower()):
                for node in mat.node_tree.nodes:
                    if node.type == "BSDF_PRINCIPLED":
                        for lnk in list(node.inputs["Base Color"].links):
                            mat.node_tree.links.remove(lnk)
                        node.inputs["Base Color"].default_value = (.012, .010, .018, 1)
                        node.inputs["Roughness"].default_value = .34
        hair_style = os.environ.get("ANIME_HAIR", "hime")
        if hair_style == "hime":
            make_anime_bangs()
        else:
            make_extra_hair(hair_style)
        print("ANIME_HAIR_ADDED", name, hair_style)

    bpy.context.view_layer.update()
    build_pattern_panties(base, make_panty_material())

    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name in ("CalzonPatron", "FlequilloAnime"):
            continue
        for c in o.bound_box:
            v = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, v.x); mn.y = min(mn.y, v.y); mn.z = min(mn.z, v.z)
            mx.x = max(mx.x, v.x); mx.y = max(mx.y, v.y); mx.z = max(mx.z, v.z)
    center = (mn + mx) * 0.5; h = mx.z - mn.z

    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, mn.z))
    floor = bpy.context.object; floor.name = "Papel"
    fm = bpy.data.materials.new("Papel"); fm.use_nodes = True
    fb = fm.node_tree.nodes.get("Principled BSDF")
    fb.inputs["Base Color"].default_value = (0.50, 0.46, 0.39, 1)
    fb.inputs["Roughness"].default_value = 0.9
    floor.data.materials.append(fm)

    cd = bpy.data.cameras.new("Camara"); cam = bpy.data.objects.new("Camara", cd)
    bpy.context.collection.objects.link(cam)
    cam.location = (center.x + .42, center.y - 5.0, center.z + .14)
    cam.rotation_euler = (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.type = "ORTHO"; cd.ortho_scale = h * 1.10; bpy.context.scene.camera = cam

    for nm, loc, en, sz, col in [
        ("Key", (-2.2, -3, center.z + 1.2), 280, 2.4, (1, .94, .86)),
        ("Fill", (2.4, -1.8, center.z + .5), 95, 2.2, (.80, .88, 1)),
        ("Rim", (.8, 2.4, center.z + 1), 160, 1.5, (1, .95, .86))]:
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.shape = "DISK"; ld.size = sz; ld.color = col
        ob = bpy.data.objects.new(nm, ld); bpy.context.collection.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    w = bpy.data.worlds.new("Mundo"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (.34, .32, .29, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = .5
    bpy.context.scene.world = w

    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 32; s.cycles.use_denoising = True
    s.render.resolution_x = 900; s.render.resolution_y = 1200; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    if os.environ.get("ANIME_FACE") == "1":
        hair_style = os.environ.get("ANIME_HAIR", "hime")
        suffix = "_animeface" if hair_style == "hime" else "_animeface_" + hair_style
    else:
        suffix = ""
    s.render.filepath = os.path.join(OUT, f"humano_{name}{suffix}.png")
    bpy.ops.render.render(write_still=True)
    print("VARIANT_RENDER", name, s.render.filepath)

    if name == "anime_natural" and not ONLY and os.environ.get("ANIME_FACE") != "1":
        try:
            bpy.ops.file.pack_all()
        except Exception as ex:
            print("PACK_WARN", ex)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets", "blender", "modelo_anime_adulto.blend"))
    if name == "anime_natural" and not ONLY and os.environ.get("ANIME_FACE") == "1":
        try:
            bpy.ops.file.pack_all()
        except Exception as ex:
            print("PACK_WARN", ex)
        hs = os.environ.get("ANIME_HAIR", "hime")
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets", "blender", f"anime_{hs}.blend"))
        print("SAVED_DEDICATED", hs)
