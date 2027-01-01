"""Verifica la reversión nativa a dosis 0 tras la prueba CUA de plenitud lateral."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
PRE_STATE = ROOT / "build/cua_plenitud_20261229/pre/docs_references_motor_proporciones_t3_rgb_v2_editor_tamano_EDITOR_TAMANO_STATE.json"
NEW = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
PRE = ROOT / "build/cua_plenitud_20261229/pre/assets_models_candidates_t3_editor_state_trazo_t3_editor_custom_candidate.blend"
NEW_GLB = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb"
PRE_GLB = ROOT / "build/cua_plenitud_20261229/pre/assets_models_candidates_t3_editor_state_trazo_t3_editor_custom_candidate.glb"
MANIFEST = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_aplicar_R1/EDITOR_APPLY_STATE.json"
T3 = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
LAB = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/laboratorio_R1/LAB_ESTADO.json"
RENDER = ROOT / "docs/media/3d/candidates/t3_editor_state/after_custom_front.png"
OUT = ROOT / "build/cua_plenitud_20261229/VERIFICACION_REVERT_000.json"
KEY = "trazo_mama_plenitud_lateral_v1"
LOCALES = ["trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1", "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1"]
T3_SHA = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
PRE_STATE_SHA = "27647d37911cc2ed1b82197c2f6af5f2200bc1893dd65a68a9e19d65deb7f459"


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
    if KEY in kb:
        ki = {"name": KEY, "value": float(kb[KEY].value), "slider": [float(kb[KEY].slider_min), float(kb[KEY].slider_max)], "relative_key": kb[KEY].relative_key.name}
    return {"vis": coords(obj, True), "full": coords(obj, False), "values": {k.name: float(k.value) for k in kb}, "key_info": ki,
            "structure": {"vertices": len(obj.data.vertices), "shape_keys": len(kb), "uv_layers": len(obj.data.uv_layers), "armature_bones": len(arm.data.bones), "rig": arm.name}}


state = json.loads(STATE.read_text(encoding="utf-8"))
pre_state = json.loads(PRE_STATE.read_text(encoding="utf-8"))
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
lab = json.loads(LAB.read_text(encoding="utf-8"))
state_morphs = state["morphs"]
A = read_blend(NEW)
B = read_blend(PRE)
ki = A["key_info"] or {}
missing = [k for k in state_morphs if k not in A["values"] and k != "Basis"]
valerr = {k: abs(A["values"][k] - float(v)) for k, v in state_morphs.items() if k in A["values"]}
other_vals = {k: abs(A["values"][k] - B["values"].get(k, 0.0)) for k in A["values"] if k != KEY and k in B["values"]}
dvis = np.linalg.norm(A["vis"] - B["vis"], axis=1) * 1000.0
dfull = np.linalg.norm(A["full"] - B["full"], axis=1) * 1000.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(NEW_GLB))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
glb = {"meshes": len(meshes), "shape_keys": {o.name: len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0 for o in meshes},
       "has_new_key": any(o.data.shape_keys and KEY in o.data.shape_keys.key_blocks for o in meshes)}
steps = lab.get("auto_steps") or []
checks = {
    "estado_guardado_igual_al_previo_a_la_prueba": sha(STATE) == PRE_STATE_SHA and sha(STATE) == sha(PRE_STATE),
    "dosis_nueva_vuelve_a_0": abs(float(state_morphs[KEY])) < 1e-9,
    "morfos_previos_conservan_su_valor": all(abs(float(state_morphs[k]) - float(pre_state["morphs"].get(k, 0.0))) < 1e-9 for k in state_morphs),
    "candidato_19158_91claves_uv1_rig163": A["structure"]["vertices"] == 19158 and A["structure"]["shape_keys"] == 91 and A["structure"]["uv_layers"] == 1 and A["structure"]["armature_bones"] == 163,
    "nueva_clave_valor_0_relativa_basis": bool(ki) and abs(ki["value"]) < 1e-9 and ki["relative_key"] == "Basis" and abs(ki["slider"][0]) < 1e-9 and abs(ki["slider"][1] - 1.0) < 1e-6,
    "valores_del_estado_coinciden": max(valerr.values()) <= 1e-6 if valerr else False,
    "resto_de_claves_igual_que_antes": max(other_vals.values()) <= 1e-6 if other_vals else False,
    "geometria_visible_identica_a_antes_de_la_prueba": float(dvis.max()) <= 0.001,
    "geometria_completa_identica_a_antes_de_la_prueba": float(dfull.max()) <= 0.001,
    "glb_importado_con_91_mas_nueva_clave": glb["has_new_key"] and any(v == 91 for v in glb["shape_keys"].values()),
    "manifiesto_coincide_estado_y_candidato": manifest["state"]["sha256"] == sha(STATE) and manifest["candidate"]["blend"]["sha256"] == sha(NEW) and manifest["candidate"]["glb"]["sha256"] == sha(NEW_GLB) and abs(float(manifest["mama_plenitud_lateral"]["meta"]["dose"])) < 1e-9,
    "lab_terminado_ok_con_7_etapas_en_0": lab.get("status") == "TERMINADO_OK" and lab.get("returncode") == 0 and len(steps) == 7 and all(s.get("returncode") == 0 for s in steps),
    "t3_base_intacta": sha(T3) == T3_SHA,
    "modos_mamarios_locales_presentes": all(k in A["values"] for k in LOCALES),
}
out = {"schema": "trazo.verificacion_revert_plenitud_lateral/1", "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
       "status": "REVERT_000_VERIFICADO" if all(checks.values()) else "REVERT_000_CON_FALLOS",
       "state_sha256": sha(STATE), "pre_state_sha256": sha(PRE_STATE), "candidate_sha256": sha(NEW), "pre_candidate_sha256": sha(PRE),
       "glb_sha256": sha(NEW_GLB), "pre_glb_sha256": sha(PRE_GLB), "glb_igual_al_previo": sha(NEW_GLB) == sha(PRE_GLB),
       "candidate_igual_al_previo": sha(NEW) == sha(PRE), "manifest_sha256": sha(MANIFEST), "t3_sha256": sha(T3), "checks": checks,
       "missing_state_morphs": missing, "max_abs_state_value_diff": max(valerr.values()) if valerr else None,
       "max_abs_other_key_value_diff": max(other_vals.values()) if other_vals else None, "new_key": ki,
       "geometry_visible_max_diff_mm_vs_pre": round(float(dvis.max()), 6), "geometry_full_max_diff_mm_vs_pre": round(float(dfull.max()), 6),
       "glb_import": glb, "lab": {k: lab.get(k) for k in ("status", "returncode", "elapsed_s", "auto_status", "auto_steps")},
       "render_sha256": sha(RENDER), "render_bytes": RENDER.stat().st_size,
       "local_morphs_values": {k: A["values"][k] for k in LOCALES if k in A["values"]},
       "nota": "Reversión de la prueba nativa CUA; el estado y la geometría evaluada vuelven a la línea base previa a la prueba."}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERIFICACION_REVERT_OK" if all(checks.values()) else "VERIFICACION_REVERT_FALLA", json.dumps(checks, ensure_ascii=True), "sha", sha(OUT), flush=True)
