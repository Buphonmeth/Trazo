#!/usr/bin/env python3
"""Candidato experimental T3 v03: muslo 1.00 + pantorrilla 0.70, solo piernas.
No modifica la fuente. No aprobado; no R7; no rig."""
from __future__ import annotations
import hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
MODS = {"measure-thigh-circ-incr": 1.00, "measure-calf-circ-incr": .70}
EXPECT = {"measure-thigh-circ-incr": .35, "measure-calf-circ-incr": .1433333307504654}
SRC_SHA = "48455da3c43a2c88f3ed1c0cf4fd068518d7efcd3e67bbba8c05dddc7a625eaf"
OUTDIR = ROOT / "assets/models/candidates/t3_morph_v03_legs"
MEDIA = ROOT / "docs/media/3d/candidates/t3_morph_v03_legs"
TESTS = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
V01 = ROOT / "docs/references/morph_candidates/T3_MORPH_V01_CANDIDATE.json"
OUTJSON = ROOT / "docs/references/morph_candidates/T3_MORPH_V03_LEGS_CANDIDATE.json"


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True); MEDIA.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath); ssha = sha(src); gd = json.loads(TESTS.read_text(encoding="utf-8")); guide = gd["mesh_as_spatial_guide"]; baseline = gd["baseline_metrics"]; base_renders = json.loads(V01.read_text(encoding="utf-8"))["baseline_renders"]
    obj = bpy.data.objects[OBJ]; kb = obj.data.shape_keys.key_blocks; vals0 = {k.name: float(k.value) for k in kb}
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); oe.to_mesh_clear(); return V
    def span(a, ax): return float(a[:, ax].max() - a[:, ax].min()) if len(a) else float("nan")
    def central(W, gap):
        if not len(W): return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]; st = np.r_[0, cuts + 1]; en = np.r_[cuts, len(xs) - 1]
        for s, e in zip(st, en):
            if xs[s] <= 0 <= xs[e]: return W[order[s:e + 1]]
        i = int(np.argmin(np.abs(xs))); return W[order[i:i + 1]]
    def metrics(V):
        half = guide["band_half_m"]; z = guide["z"]
        def band(zz, gap=.015, cent=True, right=False):
            W = V[np.abs(V[:, 2] - zz) <= half]; W = central(W, gap) if cent else W
            if right: W = W[W[:, 0] > 0]
            return {"x": span(W, 0), "y": span(W, 1), "y_min": float(W[:, 1].min()) if len(W) else float("nan"), "y_max": float(W[:, 1].max()) if len(W) else float("nan"), "n": len(W)}
        b = band(z["bust"]); w = band(z["waist"]); h = band(z["hip"], gap=.030); t = band(z["thigh"], cent=False, right=True); c = band(z["calf"], cent=False, right=True)
        return {"bust_width_m": b["x"], "bust_projection_front_m": -b["y_min"], "waist_width_m": w["x"], "waist_depth_m": w["y"], "hip_width_m": h["x"], "glute_projection_back_m": h["y_max"], "thigh_width_m": t["x"], "calf_width_m": c["x"]}
    baseline_measured = metrics(verts())
    initial = {n: float(kb[n].value) for n in MODS}; keys_ok = abs(initial["measure-thigh-circ-incr"] - EXPECT["measure-thigh-circ-incr"]) < 1e-4 and abs(initial["measure-calf-circ-incr"] - EXPECT["measure-calf-circ-incr"]) < 1e-4
    for n, v in MODS.items(): kb[n].value = float(v)
    bpy.context.view_layer.update(); applied = {n: float(kb[n].value) for n in MODS}; m = metrics(verts())
    deltas = {k: {"before": baseline_measured[k], "after": m[k], "delta_mm": round((m[k] - baseline_measured[k]) * 1000, 3), "delta_pct": round((m[k] - baseline_measured[k]) / baseline_measured[k] * 100, 4) if baseline_measured[k] else None} for k in baseline_measured}
    tol = .1; growth = {k: deltas[k]["delta_mm"] for k in ("hip_width_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m", "bust_width_m")}; hip_largest = growth["hip_width_m"] > max(growth["glute_projection_back_m"], growth["thigh_width_m"], growth["calf_width_m"], growth["bust_width_m"])
    guards = {"waist_width_le_0_1mm": abs(deltas["waist_width_m"]["delta_mm"]) <= tol, "waist_depth_le_0_1mm": abs(deltas["waist_depth_m"]["delta_mm"]) <= tol, "hip_no_growth_over_0_1mm": deltas["hip_width_m"]["delta_mm"] <= tol, "thigh_grows": deltas["thigh_width_m"]["delta_mm"] > 0, "calf_grows": deltas["calf_width_m"]["delta_mm"] > 0, "bust_not_worse": deltas["bust_width_m"]["delta_mm"] >= -tol and deltas["bust_projection_front_m"]["delta_mm"] >= -tol, "glute_not_worse": deltas["glute_projection_back_m"]["delta_mm"] >= -tol, "R5_hip_width_is_largest": hip_largest, "tolerance_mm": tol, "tolerance_status": "CRIBADO_PROVISIONAL_NO_APROBADO_R4"}
    ok = all(guards[k] for k in ("waist_width_le_0_1mm", "waist_depth_le_0_1mm", "hip_no_growth_over_0_1mm", "thigh_grows", "calf_grows", "bust_not_worse", "glute_not_worse")) and not hip_largest
    reg = {"schema": "trazo.t3_morph_candidate/1", "version": "v03_legs", "generated_at": now(), "status": "PENDIENTE_CRIBADO", "source": {"blend": "assets/blender/mpfb_R5v4_R6_candidate_curve10.blend", "sha256": ssha, "expected_sha256": SRC_SHA, "hash_match": ssha == SRC_SHA, "note": "T3 fuente sin rig; forma experimental no rigada"}, "change": {"modifications": MODS, "initial_key_values": initial, "expected_baseline_values": EXPECT, "keys_at_expected_baseline": keys_ok, "applied_key_values": applied, "purpose": "R3: muslo y pantorrilla a dosis máxima limpia de la escalera v03; no otras keys"}, "mesh_as_spatial_guide": guide, "baseline_metrics": baseline_measured, "after_metrics": m, "deltas": deltas, "screening": guards | {"all_ok": ok}, "candidate_sources": {"dose_experiments": "docs/references/morph_experiments/T3_V03_DOSE_COMPENSATION.json"}}
    if not (ssha == SRC_SHA and keys_ok and ok):
        reg["status"] = "RECHAZADO_CRIBADO"; OUTJSON.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("T3_V03_REJECTED", json.dumps({"guards": guards, "hash_match": ssha == SRC_SHA, "keys_ok": keys_ok}, ensure_ascii=False)); return
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False
    def render(view):
        loc = Vector((0, -5.092, .779)) if view == "front" else (Vector((5.092, 0, .779)) if view == "side" else Vector((0, 5.092, .779)))
        cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update(); fp = MEDIA / f"candidate_{view}.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); return str(fp.relative_to(ROOT)).replace("\\", "/")
    renders = {v: render(v) for v in ("front", "side", "back")}
    cblend = OUTDIR / "trazo_t3_morph_v03_legs_candidate.blend"; cglb = OUTDIR / "trazo_t3_morph_v03_legs_candidate.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(cblend)); reg["blend"] = str(cblend.relative_to(ROOT)).replace("\\", "/"); reg["blend_sha256"] = sha(cblend)
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in bpy.data.objects:
        if o.type == "MESH": o.select_set(True)
    bpy.context.view_layer.objects.active = obj
    try:
        bpy.ops.export_scene.gltf(filepath=str(cglb), export_format="GLB", use_selection=True, export_apply=False, export_morph=True, export_morph_normal=True, export_animations=False, export_skins=True, export_cameras=False, export_lights=False); reg["glb"] = str(cglb.relative_to(ROOT)).replace("\\", "/"); reg["glb_sha256"] = sha(cglb); reg["glb_size_bytes"] = cglb.stat().st_size
    except Exception as e: reg["glb_export_error"] = repr(e)
    reg["baseline_renders"] = base_renders; reg["candidate_renders"] = renders; reg["status"] = "CANDIDATO_EXPERIMENTAL_V03_PIERNAS_NO_APROBADO"; reg["approval_honest"] = {"measurement_fit": False, "r1_r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO", "note": "Candidato experimental solo de piernas; no base aprobada, sin rig, sin R7"}
    OUTJSON.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("T3_V03_CANDIDATE_OK", json.dumps({"status": reg["status"], "guards": guards, "deltas_mm": {k: deltas[k]["delta_mm"] for k in ("waist_width_m", "waist_depth_m", "hip_width_m", "thigh_width_m", "calf_width_m", "bust_width_m", "glute_projection_back_m")}, "blend": reg["blend"], "glb": reg.get("glb"), "glb_size": reg.get("glb_size_bytes")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
