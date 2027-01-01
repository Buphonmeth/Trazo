"""Verifica el candidato temporal generado tras la propuesta del worker conectado."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / "build/conexion_auto_calibracion_20261229/temp"
STATE = TMP / "EDITOR_TAMANO_STATE_TEST.json"
NEW = TMP / "candidate_test.blend"
NEW_GLB = TMP / "candidate_test.glb"
MANIFEST = TMP / "EDITOR_APPLY_TEST.json"
PRE = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
OUT = TMP / "VERIFICACION_TEMP_CONEXION.json"
DELTA = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1/trazo_mama_plenitud_lateral_v1_delta.npy"
KEY = "trazo_mama_plenitud_lateral_v1"
CANON = {
    "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json": "27647d37911cc2ed1b82197c2f6af5f2200bc1893dd65a68a9e19d65deb7f459",
    "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend": "8e07cae50c15bd88585f576d5fc8571744df9b09b491471edb0c44e868460eef",
    "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb": "e9e9d99f319f6e154768d4c07e6b58328d5417e6b9ab8248539f4b53ba9d1f3b",
    "assets/models/base_t3/trazo_base_t3_v01_rigged.blend": "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6",
}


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
    ki = None
    key_delta = None
    if KEY in kb:
        kc = np.empty(len(kb[KEY].data) * 3, np.float64)
        bc = np.empty(len(kb["Basis"].data) * 3, np.float64)
        kb[KEY].data.foreach_get("co", kc)
        kb["Basis"].data.foreach_get("co", bc)
        key_delta = kc.reshape(-1, 3) - bc.reshape(-1, 3)
        ki = {"name": KEY, "value": float(kb[KEY].value), "slider": [float(kb[KEY].slider_min), float(kb[KEY].slider_max)], "relative_key": kb[KEY].relative_key.name}
    return {"vis": coords(obj, True), "full": coords(obj, False), "values": {k.name: float(k.value) for k in kb}, "key_info": ki, "key_delta": key_delta,
            "structure": {"vertices": len(obj.data.vertices), "shape_keys": len(kb), "uv_layers": len(obj.data.uv_layers), "armature_bones": len(arm.data.bones)}}


state = json.loads(STATE.read_text(encoding="utf-8"))
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
delta_asset = np.load(DELTA).astype(np.float64)
A = read_blend(NEW)
B = read_blend(PRE)
ki = A["key_info"] or {}
state_morphs = state["morphs"]
valerr = {k: abs(A["values"][k] - float(v)) for k, v in state_morphs.items() if k in A["values"]}
missing = [k for k in state_morphs if k not in A["values"] and k != "Basis"]
delta_err = float(np.abs(A["key_delta"] - delta_asset).max()) if A["key_delta"] is not None else None
dvis = np.linalg.norm(A["vis"] - B["vis"], axis=1) * 1000.0
dfull = np.linalg.norm(A["full"] - B["full"], axis=1) * 1000.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(NEW_GLB))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
glb = {"meshes": len(meshes), "shape_keys": {o.name: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0 for o in meshes}, "has_new_key": any(o.data.shape_keys and KEY in o.data.shape_keys.key_blocks for o in meshes)}
canon = {rel: sha(ROOT / rel) == h for rel, h in CANON.items()}
checks = {
    "candidato_temporal_19158_91_uv1_163": A["structure"] == {"vertices": 19158, "shape_keys": 91, "uv_layers": 1, "armature_bones": 163},
    "clave_en_dosis_calibrada_0_239356": abs(ki.get("value", -1.0) - 0.239356) <= 1e-5 and abs(ki.get("value", -1.0) - float(state_morphs[KEY])) <= 1e-6 and ki.get("relative_key") == "Basis" and abs(ki["slider"][0]) < 1e-9 and abs(ki["slider"][1] - 1.0) < 1e-6,
    "shape_key_almacena_delta_completo_del_asset": delta_err is not None and delta_err <= 1e-6 and bool(np.abs(A["key_delta"][:, 1:]).max() < 1e-9),
    "valores_del_estado_temporal_coinciden": not missing and (max(valerr.values()) <= 1e-6 if valerr else False),
    "geometria_visible_cambia": float(dvis.max()) > 1.0,
    "geometria_completa_cambia": float(dfull.max()) > 1.0,
    "glb_importado_con_91_mas_clave": glb["has_new_key"] and any(v == 91 for v in glb["shape_keys"].values()),
    "manifiesto_coincide_estado_y_candidato": manifest["state"]["sha256"] == sha(STATE) and manifest["candidate"]["blend"]["sha256"] == sha(NEW) and manifest["candidate"]["glb"]["sha256"] == sha(NEW_GLB) and abs(float(manifest["mama_plenitud_lateral"]["meta"]["dose"]) - 0.239356) <= 1e-6 and manifest["structure_after_reopen"]["shape_keys"] == 91,
    "hashes_canonicos_sin_cambios": all(canon.values()),
}
out = {"schema": "trazo.verificacion_conexion_auto_plenitud/1", "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": "CONEXION_TEMPORAL_VERIFICADA" if all(checks.values()) else "CONEXION_TEMPORAL_CON_FALLOS",
       "checks": checks, "temp_state_sha256": sha(STATE), "temp_candidate_sha256": sha(NEW), "temp_glb_sha256": sha(NEW_GLB), "temp_manifest_sha256": sha(MANIFEST), "key_value": ki, "state_morphs": len(state_morphs),
       "max_abs_state_value_diff": max(valerr.values()) if valerr else None, "missing": missing, "key_delta_asset_error_mm": (delta_err * 1000.0) if delta_err is not None else None,
       "geometry_visible_max_diff_mm": round(float(dvis.max()), 4), "geometry_full_max_diff_mm": round(float(dfull.max()), 4), "glb_import": glb, "canonical_hashes_ok": canon,
       "nota": "Verificación del candidato temporal producido al aplicar la propuesta del worker conectado. No se aplicó al estado canónico."}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERIFICACION_CONEXION_OK" if all(checks.values()) else "VERIFICACION_CONEXION_FALLA", json.dumps(checks, ensure_ascii=True), "key", ki.get("value"), "sha", sha(OUT), flush=True)
