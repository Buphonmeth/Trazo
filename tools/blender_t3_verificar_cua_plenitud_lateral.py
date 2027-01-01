"""Verifica la prueba nativa CUA: dosis 0.51 de plenitud lateral en candidato y estado."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
NEW = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
PRE = ROOT / "build/cua_plenitud_20261229/pre/assets_models_candidates_t3_editor_state_trazo_t3_editor_custom_candidate.blend"
NEW_GLB = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb"
PRE_GLB = ROOT / "build/cua_plenitud_20261229/pre/assets_models_candidates_t3_editor_state_trazo_t3_editor_custom_candidate.glb"
MANIFEST = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_aplicar_R1/EDITOR_APPLY_STATE.json"
DELTA = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1/trazo_mama_plenitud_lateral_v1_delta.npy"
OUT = ROOT / "build/cua_plenitud_20261229/VERIFICACION_DOSIS_051.json"
KEY = "trazo_mama_plenitud_lateral_v1"
LOCALES = ["trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1", "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def coords(obj, mask_on):
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    old = {m.name: m.show_viewport for m in masks}
    for m in masks:
        m.show_viewport = mask_on
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg)
    me = eo.to_mesh()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    mw = np.asarray(eo.matrix_world, dtype=float)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    eo.to_mesh_clear()
    for m in masks:
        m.show_viewport = old[m.name]
    bpy.context.view_layer.update()
    return co


def read_blend(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    obj = bpy.data.objects["Mujer_Base_MPFB"]
    kb = obj.data.shape_keys.key_blocks
    arm = obj.modifiers["Armature"].object
    key_info = None
    key_delta = None
    if KEY in kb:
        n = len(kb[KEY].data)
        kc = np.empty(n * 3, np.float64)
        bc = np.empty(n * 3, np.float64)
        kb[KEY].data.foreach_get("co", kc)
        kb["Basis"].data.foreach_get("co", bc)
        key_delta = (kc.reshape(-1, 3) - bc.reshape(-1, 3))
        key_info = {"name": KEY, "value": float(kb[KEY].value), "slider": [float(kb[KEY].slider_min), float(kb[KEY].slider_max)],
                    "relative_key": kb[KEY].relative_key.name}
    return {"vis": coords(obj, True), "full": coords(obj, False),
            "values": {k.name: float(k.value) for k in kb}, "key_info": key_info, "key_delta": key_delta,
            "structure": {"vertices": len(obj.data.vertices), "shape_keys": len(kb),
                          "uv_layers": len(obj.data.uv_layers), "armature_bones": len(arm.data.bones), "rig": arm.name}}


state = json.loads(STATE.read_text(encoding="utf-8"))
state_morphs = state["morphs"]
state_val = float(state_morphs[KEY])
delta_asset = np.load(DELTA).astype(np.float64)
A = read_blend(NEW)
B = read_blend(PRE)
ki = A["key_info"] or {}
missing = [k for k in state_morphs if k not in A["values"] and k != "Basis"]
valerr = {k: abs(A["values"][k] - float(v)) for k, v in state_morphs.items() if k in A["values"]}
diff_keys = sorted(k for k in A["values"] if k in B["values"] and abs(A["values"][k] - B["values"][k]) > 1e-6)
kd = A["key_delta"]
delta_err_m = float(np.abs(kd - delta_asset * state_val).max()) if kd is not None else None
delta_err_full_m = float(np.abs(kd - delta_asset).max()) if kd is not None else None
delta_max_mm = float(np.linalg.norm(kd, axis=1).max() * 1000.0) if kd is not None else 0.0
delta_moved = int((np.linalg.norm(kd, axis=1) > 1e-7).sum()) if kd is not None else 0
delta_only_x = bool(np.abs(kd[:, 1:]).max() < 1e-9) if kd is not None else False
dvis = np.linalg.norm(A["vis"] - B["vis"], axis=1) * 1000.0
dfull = np.linalg.norm(A["full"] - B["full"], axis=1) * 1000.0
expected_full_max_mm = float(np.linalg.norm(delta_asset, axis=1).max() * 1000.0 * state_val)
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
# Reimportar GLB en escena limpia.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(NEW_GLB))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
glb = {"meshes": len(meshes), "shape_keys": {o.name: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0 for o in meshes},
       "has_new_key": any(o.data.shape_keys and KEY in o.data.shape_keys.key_blocks for o in meshes)}
checks = {
    "candidato_19158_91claves_uv1_rig163": A["structure"]["vertices"] == 19158 and A["structure"]["shape_keys"] == 91 and A["structure"]["uv_layers"] == 1 and A["structure"]["armature_bones"] == 163,
    "nueva_clave_valor_0_51_relativa_basis": bool(ki) and abs(ki["value"] - state_val) < 1e-6 and ki["relative_key"] == "Basis" and abs(ki["slider"][0]) < 1e-9 and abs(ki["slider"][1] - 1.0) < 1e-6,
    "dosis_estado_0_51": abs(state_val - 0.51) < 1e-9,
    "solo_cambio_el_valor_de_la_clave_nueva": diff_keys == [KEY],
    "valores_del_estado_coinciden": max(valerr.values()) <= 1e-6 if valerr else False,
    "shape_key_almacena_delta_completo_del_asset": delta_err_full_m is not None and delta_err_full_m <= 1e-6,
    "delta_solo_x_y_vertices_esperados": delta_only_x and delta_moved == 1166,
    "geometria_evaluada_dosificada_051": abs(float(dfull.max()) - expected_full_max_mm) <= 0.05,
    "geometria_visible_cambia": float(dvis.max()) > 1.0,
    "geometria_completa_cambia": float(dfull.max()) > 1.0,
    "glb_importado_con_91_mas_nueva_clave": glb["has_new_key"] and any(v == 91 for v in glb["shape_keys"].values()),
    "manifiesto_dosis_y_hashes_coinciden": abs(float(manifest["mama_plenitud_lateral"]["meta"]["dose"]) - state_val) < 1e-6 and manifest["state"]["sha256"] == sha(STATE) and manifest["candidate"]["blend"]["sha256"] == sha(NEW) and manifest["candidate"]["glb"]["sha256"] == sha(NEW_GLB),
    "modos_mamarios_locales_presentes": all(k in A["values"] for k in LOCALES),
    "glb_anterior_y_actual_distintos": sha(NEW_GLB) != sha(PRE_GLB),
}
out = {"schema": "trazo.verificacion_cua_plenitud_lateral/1", "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
       "status": "DOSIS_NATIVA_VERIFICADA" if all(checks.values()) else "DOSIS_NATIVA_CON_FALLOS",
       "state_sha256": sha(STATE), "state_morphs": len(state_morphs), "state_new_key": state_val,
       "candidate_sha256": sha(NEW), "pre_candidate_sha256": sha(PRE), "glb_sha256": sha(NEW_GLB), "pre_glb_sha256": sha(PRE_GLB),
       "manifest_sha256": sha(MANIFEST), "structure": A["structure"], "checks": checks, "missing_state_morphs": missing,
       "max_abs_state_value_diff": max(valerr.values()) if valerr else None, "changed_values_vs_pre": diff_keys,
       "key_value": ki, "key_delta_max_mm_expected_from_asset": round(float(np.linalg.norm(delta_asset, axis=1).max() * 1000.0 * state_val), 4),
       "key_delta_max_mm_actual": round(delta_max_mm, 4), "key_delta_moved_vertices": delta_moved, "key_delta_only_x": delta_only_x,
       "shape_key_block_stores_full_asset_delta_max_error_mm": round(delta_err_full_m * 1000.0, 8) if delta_err_full_m is not None else None,
       "geometria_completa_esperada_051_mm": round(expected_full_max_mm, 6),
       "geometry_visible_max_diff_mm_vs_pre": round(float(dvis.max()), 6), "geometry_visible_moved_gt1mm": int((dvis > 1.0).sum()),
       "geometry_full_max_diff_mm_vs_pre": round(float(dfull.max()), 6), "geometry_full_moved_gt1mm": int((dfull > 1.0).sum()),
       "glb_import": glb, "manifest_new_key": manifest["mama_plenitud_lateral"], "local_morphs_values": {k: A["values"][k] for k in LOCALES if k in A["values"]},
       "nota": "Verificación de la dosis 0.51 resultante de la prueba nativa CUA en la app; no es validación anatómica ni estética."}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERIFICACION_CUA_DOSIS_OK" if all(checks.values()) else "VERIFICACION_CUA_DOSIS_FALLA", json.dumps(checks, ensure_ascii=True), "delta_full_mm", round(delta_max_mm, 4), "expected_eval_mm", round(expected_full_max_mm, 4), "delta_err_full_mm", out["shape_key_block_stores_full_asset_delta_max_error_mm"], "vis_max_mm", out["geometry_visible_max_diff_mm_vs_pre"], "full_max_mm", out["geometry_full_max_diff_mm_vs_pre"], "sha", sha(OUT), flush=True)
