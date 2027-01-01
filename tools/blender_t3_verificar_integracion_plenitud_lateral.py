"""Verifica la integración del control de plenitud lateral en candidato y estado."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
NEW = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
OLD = ROOT / "build/backup_pre_integrar_plenitud_lateral_20261228/assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
NEW_GLB = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb"
OUT = ROOT / "build/integracion_plenitud_lateral_20261228/VERIFICACION_INTEGRACION.json"
KEY = "trazo_mama_plenitud_lateral_v1"
LOCALES = ["trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1", "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def coords(obj, mask_on):
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    old = {m.name: m.show_viewport for m in masks}
    for m in masks: m.show_viewport = mask_on
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg); me = eo.to_mesh()
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float); mw = np.asarray(eo.matrix_world, dtype=float)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    eo.to_mesh_clear()
    for m in masks: m.show_viewport = old[m.name]
    bpy.context.view_layer.update()
    return co


def read_blend(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    obj = bpy.data.objects["Mujer_Base_MPFB"]; kb = obj.data.shape_keys.key_blocks
    arm = obj.modifiers["Armature"].object
    key_info = None
    if KEY in kb:
        key_info = {"name": KEY, "value": float(kb[KEY].value), "slider": [float(kb[KEY].slider_min), float(kb[KEY].slider_max)],
                    "relative_key": kb[KEY].relative_key.name}
    return {"vis": coords(obj, True), "full": coords(obj, False),
            "values": {k.name: float(k.value) for k in kb}, "structure": {"vertices": len(obj.data.vertices), "shape_keys": len(kb),
            "uv_layers": len(obj.data.uv_layers), "armature_bones": len(arm.data.bones), "rig": arm.name},
            "key_info": key_info}


state = json.loads(STATE.read_text(encoding="utf-8"))
A = read_blend(NEW)
B = read_blend(OLD)
oldnames = set(B["values"]); newnames = set(A["values"])
state_morphs = state["morphs"]
missing = [k for k in state_morphs if k not in A["values"] and k != "Basis"]
valerr = {k: abs(A["values"][k] - float(v)) for k, v in state_morphs.items() if k in A["values"]}
oldkey_vals = {k: abs(A["values"][k] - v) for k, v in B["values"].items() if k in A["values"]}
dvis = np.linalg.norm(A["vis"] - B["vis"], axis=1) * 1000.0
dfull = np.linalg.norm(A["full"] - B["full"], axis=1) * 1000.0
ki = A["key_info"] or {}
# Reimport GLB in fresh Blender scene.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(NEW_GLB))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
glb = {"meshes": len(meshes), "shape_keys": {o.name: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0 for o in meshes},
       "has_new_key": any(o.data.shape_keys and KEY in o.data.shape_keys.key_blocks for o in meshes)}
checks = {
    "candidato_19158_91claves_uv1_rig163": A["structure"] == {"vertices": 19158, "shape_keys": 91, "uv_layers": 1, "armature_bones": 163, "rig": "TrazoRigLimpio_v03"} or (A["structure"]["vertices"] == 19158 and A["structure"]["shape_keys"] == 91 and A["structure"]["uv_layers"] == 1 and A["structure"]["armature_bones"] == 163),
    "nueva_clave_presente_valor0_relativa_basis": bool(ki) and abs(ki["value"]) < 1e-9 and ki["relative_key"] == "Basis" and abs(ki["slider"][0]) < 1e-9 and abs(ki["slider"][1] - 1.0) < 1e-6,
    "solo_se_anadio_la_clave_nueva": newnames - oldnames == {KEY} and oldnames - newnames == set(),
    "valores_del_estado_coinciden": max(valerr.values()) <= 1e-6 if valerr else False,
    "claves_anteriores_conservan_valor": max(oldkey_vals.values()) <= 1e-6 if oldkey_vals else False,
    "geometria_visible_igual_a_respaldo": float(dvis.max()) <= 0.001,
    "geometria_completa_igual_a_respaldo": float(dfull.max()) <= 0.001,
    "glb_importado_con_91_mas_nueva_clave": glb["has_new_key"] and any(v == 91 for v in glb["shape_keys"].values()),
    "modos_mamarios_locales_presentes": all(k in A["values"] for k in LOCALES),
}
out = {"schema": "trazo.integracion_plenitud_lateral_app/1", "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
       "status": "INTEGRACION_VERIFICADA" if all(checks.values()) else "INTEGRACION_CON_FALLOS",
       "state_sha256": sha(STATE), "state_morphs": len(state_morphs),
       "candidate_sha256": sha(NEW), "old_candidate_sha256": sha(OLD), "glb_sha256": sha(NEW_GLB),
       "structure_new": A["structure"], "structure_old": B["structure"], "checks": checks,
       "missing_state_morphs": missing, "max_abs_state_value_diff": max(valerr.values()) if valerr else None,
       "max_abs_old_key_value_diff": max(oldkey_vals.values()) if oldkey_vals else None,
       "geometry_visible_max_diff_mm_vs_backup": round(float(dvis.max()), 6),
       "geometry_full_max_diff_mm_vs_backup": round(float(dfull.max()), 6),
       "glb_import": glb, "new_key": ki,
       "local_morphs_values": {k: A["values"][k] for k in LOCALES if k in A["values"]},
       "nota": "La geometría con dosis 0 debe coincidir con el candidato previo; la clave queda disponible pero no aplicada."}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERIFICACION_INTEGRACION_OK" if all(checks.values()) else "VERIFICACION_INTEGRACION_FALLA", json.dumps(checks, ensure_ascii=True), "maxvis_mm", out["geometry_visible_max_diff_mm_vs_backup"], "maxfull_mm", out["geometry_full_max_diff_mm_vs_backup"], "sha", sha(OUT), flush=True)
