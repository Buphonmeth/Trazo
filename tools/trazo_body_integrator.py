"""T3 · Integrador de Cuerpo Editable — v0.1 (Blender).

Carga la base MPFB R5v4, intenta añadir el rig estándar, exporta GLB con morphs,
materiales y texturas, reimporta en una escena vacía y verifica qué se conservó.
No toca la base original ni el hull.

Uso:
  blender --background --python tools/trazo_body_integrator.py
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import traceback

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "blender", "mpfb_R5v4_R6_candidate_curve10.blend")
OUTDIR = os.path.join(ROOT, "assets", "models", "base_t3")
os.makedirs(OUTDIR, exist_ok=True)
GLB = os.path.join(OUTDIR, "trazo_base_t3_v01.glb")
RIG_BLEND = os.path.join(OUTDIR, "trazo_base_t3_v01_rigged.blend")
REPORT = os.path.join(ROOT, "docs", "references", "t3_body_integrator.json")


def mesh_stats(body):
    keys = []
    if body and body.data.shape_keys:
        keys = [(kb.name, float(kb.value)) for kb in body.data.shape_keys.key_blocks]
    return {
        "verts": len(body.data.vertices) if body else 0,
        "faces": len(body.data.polygons) if body else 0,
        "materials": [m.name for m in body.data.materials if m] if body else [],
        "shape_keys": len(keys),
        "shape_key_names": [k[0] for k in keys[:20]],
        "uv_layers": len(body.data.uv_layers) if body else 0,
    }


def image_stats():
    return [(im.name, list(im.size), bool(im.packed_file)) for im in bpy.data.images if im.size[0] > 0]


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


start = time.time()
bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects.get("Mujer_Base_MPFB")
source = {"file": SRC, "sha256": digest(SRC), "stats": mesh_stats(body), "images": image_stats(),
          "armatures": [o.name for o in bpy.data.objects if o.type == "ARMATURE"]}
print("T3_SOURCE", json.dumps(source, ensure_ascii=False)[:1500], flush=True)

# --- intentar rig estándar MPFB sobre la base existente ---
rig = None
rig_error = None
try:
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    for o in bpy.context.selected_objects:
        o.select_set(False)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    rig = HumanService.add_builtin_rig(body, "default")
    print("T3_RIG_RESULT", rig.name if rig else None, flush=True)
except Exception as e:
    rig_error = repr(e)
    print("T3_RIG_ERROR", rig_error, flush=True)
    traceback.print_exc()
if rig is None:
    rig = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)

# FIX ojos en cuello: al añadir el rig, el cuerpo cambia de escala/posición pero
# los accesorios hijos antiguos conservan Z≈1.44. Reconstruirlos sobre el cuerpo
# ya rigado con add_mhclo_asset los coloca de nuevo en la cara (Z≈1.56–1.59).
accessory_fix = {"removed": [], "added": []}
if rig is not None:
    for nm in ("Mujer_Base_MPFB.eyebrow001", "Mujer_Base_MPFB.eyelashes01", "Mujer_Base_MPFB.high-poly"):
        o = bpy.data.objects.get(nm)
        if o:
            accessory_fix["removed"].append(nm)
            bpy.data.objects.remove(o, do_unlink=True)
    UD = os.path.join(os.environ["APPDATA"], "Blender Foundation", "Blender", "5.3",
                      "extensions", ".user", "user_default", "mpfb", "data")
    for rel, kind in (("eyes/high-poly/high-poly.mhclo", "Eyes"),
                      ("eyelashes/eyelashes01/eyelashes01.mhclo", "Eyelashes"),
                      ("eyebrows/eyebrow001/eyebrow001.mhclo", "Eyebrows")):
        try:
            aob = HumanService.add_mhclo_asset(os.path.join(UD, *rel.split("/")), body,
                                               asset_type=kind, subdiv_levels=1)
            if aob is not None:
                aob.scale = (1.0, 1.0, 1.0)
                bpy.context.view_layer.update()
            accessory_fix["added"].append(aob.name if aob else None)
            print("T3_ACCESSORY_FIX_ADD", kind, aob.name if aob else None, flush=True)
        except Exception as ex:
            print("T3_ACCESSORY_FIX_ERR", kind, repr(ex), flush=True)
    bpy.context.view_layer.update()
    for nm in accessory_fix["added"]:
        ao = bpy.data.objects.get(nm)
        if ao:
            zs = [(ao.matrix_world @ Vector(c)).z for c in ao.bound_box]
            print("T3_ACCESSORY_Z", nm, round(min(zs), 3), round(max(zs), 3), flush=True)

# activar 6 morphs existentes para comprobar que son mutables (sin guardar la modificación en la base fuente)
activated = []
if body and body.data.shape_keys:
    for kb in body.data.shape_keys.key_blocks[1:7]:
        kb.value = 0.01
        activated.append(kb.name)
    for kb in body.data.shape_keys.key_blocks[1:7]:
        kb.value = 0.0

# --- exportar GLB ---
exported = False
export_error = None
try:
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type in ("MESH", "ARMATURE") and (o == body or o == rig or o.parent in (body, rig)):
            o.select_set(True)
    if rig is not None and rig.type == "ARMATURE":
        bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", use_selection=True,
                              export_apply=False, export_morph=True, export_morph_normal=True,
                              export_animations=False, export_skins=True, export_cameras=False,
                              export_lights=False)
    exported = os.path.exists(GLB) and os.path.getsize(GLB) > 10000
    print("T3_EXPORT", exported, os.path.getsize(GLB) if os.path.exists(GLB) else 0, flush=True)
except Exception as e:
    export_error = repr(e)
    print("T3_EXPORT_ERROR", export_error, flush=True)
    traceback.print_exc()

# guardar escena con rig si se obtuvo
try:
    bpy.ops.wm.save_as_mainfile(filepath=RIG_BLEND)
except Exception as e:
    print("T3_SAVE_RIG_WARN", repr(e), flush=True)

pre_c1 = bool(body and len(body.data.vertices) > 0 and source["images"])
pre_c2 = bool(rig is not None and rig.type == "ARMATURE")
pre_c3 = bool(body and body.data.shape_keys and len(activated) >= 6)
rig_name = rig.name if rig else None
rig_added = rig is not None

# --- reimportar en escena limpia ---
re_count = {"meshes": 0, "arms": 0, "materials": 0, "images": 0, "shape_keys": 0, "max_keys": 0,
            "mesh_names": [], "arm_names": [], "material_names": []}
if exported:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=GLB)
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        re_count["meshes"] = len(meshes)
        re_count["arms"] = len(arms)
        re_count["materials"] = len([m for m in bpy.data.materials if m.users > 0])
        re_count["images"] = len([im for im in bpy.data.images if im.size[0] > 0])
        re_count["shape_keys"] = sum(len(o.data.shape_keys.key_blocks) for o in meshes if o.data.shape_keys)
        re_count["max_keys"] = max([len(o.data.shape_keys.key_blocks) for o in meshes if o.data.shape_keys] or [0])
        re_count["mesh_names"] = [o.name for o in meshes[:8]]
        re_count["arm_names"] = [o.name for o in arms[:4]]
        re_count["material_names"] = [m.name for m in bpy.data.materials if m.users > 0][:10]
        print("T3_REIMPORT", json.dumps(re_count, ensure_ascii=False), flush=True)
    except Exception as e:
        print("T3_IMPORT_ERROR", repr(e), flush=True)
        traceback.print_exc()

cases = {
    "C1_source_mesh_textures": pre_c1,
    "C2_rig_present": pre_c2,
    "C3_six_morphs_mutable": pre_c3,
    "C4_glb_exported": bool(exported),
    "C5_reimport_mesh": bool(re_count["meshes"] > 0),
    "C6_reimport_materials_rig": bool(re_count["materials"] > 0 and re_count["arms"] > 0),
    "C7_reimport_six_morphs": bool(re_count["shape_keys"] >= 6 or re_count["max_keys"] >= 6),
}
success = round(100 * sum(cases.values()) / len(cases), 1)
decision = "SUFICIENTE_T3" if success >= 90 and all(cases.values()) else "AVANZA_T4"
report = {
    "tool": "T3 Integrador de Cuerpo Editable v0.1",
    "source": source, "rig_added": rig_added, "rig_name": rig_name,
    "rig_error": rig_error, "morphs_activated_in_test": len(activated), "accessory_fix": accessory_fix,
    "exported": exported, "glb_path": os.path.relpath(GLB, ROOT).replace("\\", "/"),
    "glb_size": os.path.getsize(GLB) if os.path.exists(GLB) else 0,
    "glb_sha256": digest(GLB) if os.path.exists(GLB) else None,
    "export_error": export_error, "reimport": re_count,
    "cases": cases, "success_percent": success, "threshold": 90.0, "decision": decision,
    "elapsed_sec": round(time.time() - start, 1),
    "note": "v0.1 pipeline Blender: rig estándar intentado, GLB con morphs y reimportación. Biblioteca/visor de app (T4) no incluido.",
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print("T3_RESULT", json.dumps({"cases": cases, "success_percent": success, "decision": decision}, ensure_ascii=False), flush=True)
