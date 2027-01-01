"""T6 · Armario 3D y ajuste — v0.1 (Blender).

Añade dos conjuntos reales MPFB (casualsuit01+shoes01, sportsuit01+shoes02) a la
base rigada T3, mide seguimiento de morph y pose, cambia color del traje, renderiza,
exporta GLB con el conjunto 1, reimporta y guarda escena/candidato. No cambia el GLB
original de T3.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time
import traceback

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "models", "base_t3", "trazo_base_t3_v01_rigged.blend")
OUTDIR = os.path.join(ROOT, "assets", "models", "base_t3")
BLEND = os.path.join(OUTDIR, "trazo_base_t6_wardrobe_v01.blend")
GLB = os.path.join(OUTDIR, "trazo_base_t6_wardrobe_v01.glb")
PREV = os.path.join(ROOT, "assets", "characters", "t4_mpfb_base", "wardrobe_preview")
REPORT = os.path.join(ROOT, "docs", "references", "t6_wardrobe_results.json")
os.makedirs(PREV, exist_ok=True)
UD = os.path.join(os.environ["APPDATA"], "Blender Foundation", "Blender", "5.3", "extensions", ".user", "user_default", "mpfb", "data")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def coords(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    a = [ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return a


def max_delta(a, b):
    return max(((p - q).length for p, q in zip(a, b)), default=0.0)


def tint(mat, rgb):
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False
    inp = bsdf.inputs.get("Base Color")
    if inp is None:
        return False
    if inp.is_linked:
        src = inp.links[0].from_socket
        nt.links.remove(inp.links[0])
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        nt.links.new(src, mix.inputs[1])
        mix.inputs[2].default_value = (*rgb, 1.0)
        nt.links.new(mix.outputs[0], inp)
    else:
        inp.default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    return True


def setup_render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 12
    sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.resolution_x = 512
    sc.render.resolution_y = 512
    sc.render.resolution_percentage = 100
    sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.04, 0.05, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.2
    for name, loc, energy in (("Key", (1.5, -2.2, 2.2), 70), ("Fill", (-1.6, -1.2, 1.4), 30)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.shape = "DISK"
        ld.size = 2.2
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 1.0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    return sc


def camera_for(sc):
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render and o.name != "Icosphere"]
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
    center = (mn + mx) * 0.5
    cd = bpy.data.cameras.new("CamT6"); cam = bpy.data.objects.new("CamT6", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.type = "ORTHO"; cd.ortho_scale = (mx.z - mn.z) * 1.12
    cam.location = (center.x, center.y - 4.0, center.z)
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()


start = time.time()
bpy.ops.wm.open_mainfile(filepath=SRC)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService

body = bpy.data.objects.get("Mujer_Base_MPFB")
rig = bpy.data.objects.get("Mujer_Base_MPFB.rig")
base_names = {o.name for o in bpy.data.objects if o.type == "MESH"}
items = {}
outfits = [("casual01", "female_casualsuit01", "shoes01"), ("sports01", "female_sportsuit01", "shoes02")]
for outfit, suit, shoes in outfits:
    got = []
    for rel in (f"clothes/{suit}/{suit}.mhclo", f"clothes/{shoes}/{shoes}.mhclo"):
        try:
            ob = HumanService.add_mhclo_asset(os.path.join(UD, *rel.split("/")), body, asset_type="Clothes", subdiv_levels=1)
            got.append(ob)
            print("T6_ADD", outfit, rel, ob.name if ob else None, len(ob.data.vertices) if ob else 0, flush=True)
        except Exception as e:
            print("T6_ADD_ERROR", outfit, rel, repr(e), flush=True)
            traceback.print_exc()
    items[outfit] = [o for o in got if o is not None]

# outfit1 visible, outfit2 hidden for tests/render
for outfit, obs in items.items():
    for o in obs:
        o.hide_render = (outfit != "casual01")
        o.hide_viewport = (outfit != "casual01")
bpy.context.view_layer.update()
cl = items["casual01"][0] if items["casual01"] else None
clothes_objects = [o for obs in items.values() for o in obs]

# C2: skinning/modifiers/groups
skinned = []
for o in clothes_objects:
    skinned.append({"name": o.name, "verts": len(o.data.vertices), "parent": o.parent.name if o.parent else None,
                    "modifiers": [m.type for m in o.modifiers], "vertex_groups": len(o.vertex_groups),
                    "shape_keys": len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0})
C2 = all(("ARMATURE" in s["modifiers"] and s["vertex_groups"] > 0) for s in skinned) if skinned else False

# C3 / C4: seguimiento de morph y pose (medido en el traje principal)
morph_delta = 0.0; pose_delta = 0.0; morph_name = None; bone_name = None
if cl:
    base_co = coords(cl)
    kb = next((k for k in body.data.shape_keys.key_blocks[1:] if k.name.startswith("$md-")), None) if body.data.shape_keys else None
    if kb:
        morph_name = kb.name
        old = kb.value
        kb.value = 0.3
        bpy.context.view_layer.update()
        morph_delta = max_delta(base_co, coords(cl))
        kb.value = old
        bpy.context.view_layer.update()
    pb = rig.pose.bones.get("upperarm02.L")
    if pb:
        bone_name = pb.name
        pb.rotation_mode = "XYZ"
        oldrot = tuple(pb.rotation_euler)
        pb.rotation_euler = (oldrot[0] + 0.3, oldrot[1], oldrot[2])
        bpy.context.view_layer.update()
        pose_delta = max_delta(base_co, coords(cl))
        pb.rotation_euler = oldrot
        bpy.context.view_layer.update()
C3 = morph_delta > 0.0005
C4 = pose_delta > 0.0005

# C5: cambio de color visible en render (traje casual01), textura original se conserva
material_names = []
color_changed = False
if cl:
    sc = setup_render()
    camera_for(sc)
    sc.render.filepath = os.path.join(PREV, "casual01_default.png")
    bpy.ops.render.render(write_still=True)
    mats = [m for m in cl.data.materials if m]
    material_names = [m.name for m in mats]
    for m in mats:
        color_changed = tint(m, (0.62, 0.74, 0.86)) or color_changed
    sc.render.filepath = os.path.join(PREV, "casual01_tinted.png")
    bpy.ops.render.render(write_still=True)
    print("T6_COLOR", material_names, color_changed, flush=True)

# C6: segundo outfit existe y se puede activar por visibilidad; render outfit2
second_ok = bool(items.get("sports01"))
if second_ok:
    for o in items["casual01"]:
        o.hide_render = True; o.hide_viewport = True
    for o in items["sports01"]:
        o.hide_render = False; o.hide_viewport = False
    sc = setup_render(); camera_for(sc)
    sc.render.filepath = os.path.join(PREV, "sports01_default.png")
    bpy.ops.render.render(write_still=True)
    # volver a casual01
    for o in items["casual01"]:
        o.hide_render = False; o.hide_viewport = False
    for o in items["sports01"]:
        o.hide_render = True; o.hide_viewport = True

try:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("T6_BLEND_SAVED", BLEND, flush=True)
except Exception as e:
    print("T6_BLEND_SAVE_ERROR", repr(e), flush=True)

# C8: export GLB con outfit1 (sin outfit2) y reimport
outfit_names = {k: [o.name for o in v] for k, v in items.items()}
exported = False; re_count = {}
try:
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type in ("MESH", "ARMATURE") and (not o.hide_render) and o.name != "Icosphere" and not o.name.startswith("Fondo"):
            o.select_set(True)
    if rig:
        bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True, export_apply=False,
                              export_morph=True, export_morph_normal=True, export_animations=False,
                              export_skins=True, export_cameras=False, export_lights=False)
    exported = os.path.exists(GLB) and os.path.getsize(GLB) > 10000
    print("T6_EXPORT", exported, os.path.getsize(GLB) if os.path.exists(GLB) else 0, flush=True)
except Exception as e:
    print("T6_EXPORT_ERROR", repr(e), flush=True); traceback.print_exc()
if exported:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=GLB)
        mm = [o for o in bpy.data.objects if o.type == "MESH"]
        re_count = {"meshes": len(mm), "arms": len([o for o in bpy.data.objects if o.type == "ARMATURE"]),
                    "materials": len([m for m in bpy.data.materials if m.users > 0]),
                    "images": len([im for im in bpy.data.images if im.size[0] > 0]),
                    "shape_keys": sum(len(o.data.shape_keys.key_blocks) for o in mm if o.data.shape_keys),
                    "mesh_names": [o.name for o in mm]}
        print("T6_REIMPORT", json.dumps(re_count, ensure_ascii=False), flush=True)
    except Exception as e:
        print("T6_IMPORT_ERROR", repr(e), flush=True); traceback.print_exc()
else:
    # guardar escena si no hubo reset
    try: bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    except Exception: pass

cases = {
    "C1_clothes_and_shoes_added": bool(skinned and len(skinned) >= 4),
    "C2_clothes_skinned_to_rig": bool(C2),
    "C3_clothes_follow_morph": bool(C3),
    "C4_clothes_follow_pose": bool(C4),
    "C5_color_change_visible": bool(color_changed and os.path.exists(os.path.join(PREV, "casual01_default.png")) and os.path.exists(os.path.join(PREV, "casual01_tinted.png"))),
    "C6_second_outfit_switchable": bool(second_ok and os.path.exists(os.path.join(PREV, "sports01_default.png"))),
    "C7_spec_roundtrip_with_wardrobe": None,  # computed after wardrobe spec update by Python
    "C8_glb_with_clothes_reimport": bool(exported and re_count.get("meshes", 0) >= 6),
    "C9_native_wardrobe_ui": False,
}
report = {"tool": "T6 Armario 3D y ajuste v0.1", "source_rigged": SRC, "source_sha256": sha(SRC),
          "outfits": outfit_names, "skinned": skinned,
          "morph_name": morph_name, "morph_delta_m": morph_delta, "bone_name": bone_name, "pose_delta_m": pose_delta,
          "color_tint": [0.62, 0.74, 0.86], "color_material_names": material_names,
          "glb_path": os.path.relpath(GLB, ROOT).replace("\\", "/"), "glb_exported": exported,
          "glb_size": os.path.getsize(GLB) if os.path.exists(GLB) else 0, "reimport": re_count,
          "cases": cases, "elapsed_sec": round(time.time() - start, 1),
          "note": "v0.1 con 2 conjuntos MPFB; C7 se rellena tras actualizar el CharacterSpec3D. Las prendas siguen la pose por rig; no siguen los morphs (sin shape keys). La UI nativa de armario no se implementa."}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print("T6_RESULT", json.dumps({"cases": cases, "morph_delta": morph_delta, "pose_delta": pose_delta, "reimport": re_count}, ensure_ascii=False), flush=True)
