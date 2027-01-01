#!/usr/bin/env python3
"""Candidato experimental T3 v01: UN solo morph de muslo + cribado mesh-guided + renders.

Ejecutar:
  blender --background <T3 source blend> --python tools/blender_t3_candidate_v01.py -- --out <json>

No modifica la fuente: guarda BLEND/GLB nuevos en assets/models/candidates/t3_morph_v01.
El candidato NO está aprobado ni valida R1–R6/R7.
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
KEY = "measure-thigh-circ-incr"
BEFORE, AFTER = 0.35, 0.50
SOURCE_SHA_EXPECTED = "48455da3c43a2c88f3ed1c0cf4fd068518d7efcd3e67bbba8c05dddc7a625eaf"
OUTDIR = ROOT / "assets/models/candidates/t3_morph_v01"
MEDIA = ROOT / "docs/media/3d/candidates/t3_morph_v01"
TESTS = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(args)
    outjson = Path(a.out); outjson = outjson if outjson.is_absolute() else ROOT / outjson
    OUTDIR.mkdir(parents=True, exist_ok=True); MEDIA.mkdir(parents=True, exist_ok=True); outjson.parent.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath); ssha = sha(src)
    guide_doc = json.loads(TESTS.read_text(encoding="utf-8")); guide = guide_doc["mesh_as_spatial_guide"]; base_doc = guide_doc["baseline_metrics"]
    obj = bpy.data.objects.get(OBJ); kb = obj.data.shape_keys.key_blocks
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); n = len(me.vertices); oe.to_mesh_clear(); return V, n
    def span(a, ax): return float(a[:, ax].max() - a[:, ax].min()) if len(a) else float("nan")
    def central(W, gap):
        if len(W) == 0: return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]; starts = np.r_[0, cuts + 1]; ends = np.r_[cuts, len(xs) - 1]
        for s, e in zip(starts, ends):
            if xs[s] <= 0 <= xs[e]: return W[order[s:e + 1]]
        i = int(np.argmin(np.abs(xs))); return W[order[i:i + 1]]
    def metrics(V):
        half = guide["band_half_m"]; z = guide["z"]
        def band(zz, gap=0.015, central_only=True, right=False):
            W = V[np.abs(V[:, 2] - zz) <= half]; W = central(W, gap) if central_only else W
            if right: W = W[W[:, 0] > 0]
            return {"x_width_m": span(W, 0), "y_depth_m": span(W, 1), "y_min_m": float(W[:, 1].min()) if len(W) else float("nan"), "y_max_m": float(W[:, 1].max()) if len(W) else float("nan"), "n": int(len(W))}
        b = band(z["bust"]); w = band(z["waist"]); h = band(z["hip"], gap=.030); t = band(z["thigh"], central_only=False, right=True); c = band(z["calf"], central_only=False, right=True)
        return {"bust_width_m": b["x_width_m"], "bust_projection_front_m": -b["y_min_m"], "waist_width_m": w["x_width_m"], "waist_depth_m": w["y_depth_m"], "hip_width_m": h["x_width_m"], "glute_projection_back_m": h["y_max_m"], "thigh_width_m": t["x_width_m"], "calf_width_m": c["x_width_m"]}
    V0, n0 = verts(); base = metrics(V0); before_val = float(kb[KEY].value)
    candidate_meta = {"schema": "trazo.t3_morph_candidate/1", "generated_at": now(), "status": "PENDIENTE_CRIBADO", "source": {"blend": "assets/blender/mpfb_R5v4_R6_candidate_curve10.blend", "sha256": ssha, "expected_sha256": SOURCE_SHA_EXPECTED, "hash_match": ssha == SOURCE_SHA_EXPECTED, "note": "T3 fuente sin rig; el candidato es forma experimental no rigada"}, "change": {"shape_key": KEY, "before": before_val, "after": AFTER, "delta": AFTER - before_val, "single_key_changed": True, "purpose": "R3: aumentar masa/volumen de muslo con un solo morph; no aprobación R1–R6"}, "mesh_as_spatial_guide": guide, "before_metrics": base, "source_mesh_vertices": int(n0)}
    if before_val < BEFORE - 1e-4: candidate_meta["status"] = "RECHAZADO_VALOR_INICIAL_INESPERADO"
    else: kb[KEY].value = AFTER
    V1, n1 = verts(); cand = metrics(V1); candidate_meta["after_metrics"] = cand; candidate_meta["deltas"] = {k: {"before": base[k], "after": cand[k], "delta_m": cand[k] - base[k], "delta_mm": round((cand[k] - base[k]) * 1000, 3), "delta_pct": round((cand[k] - base[k]) / base[k] * 100, 4) if base[k] else None} for k in base}
    # cribado provisional: cintura ≤0.1 mm en ancho y profundidad; cadera no crece (>0.1 mm falla); muslo debe crecer; proxies busto/glúteo/pantorrilla no bajan >0.1 mm.
    tol_mm = 0.1
    guard = {"waist_width_ok": abs(cand["waist_width_m"] - base["waist_width_m"]) * 1000 <= tol_mm, "waist_depth_ok": abs(cand["waist_depth_m"] - base["waist_depth_m"]) * 1000 <= tol_mm, "hip_not_growing_ok": (cand["hip_width_m"] - base["hip_width_m"]) * 1000 <= tol_mm, "thigh_grows_ok": (cand["thigh_width_m"] - base["thigh_width_m"]) * 1000 > 0.0, "bust_not_worse_ok": (cand["bust_width_m"] - base["bust_width_m"]) * 1000 >= -tol_mm and (cand["bust_projection_front_m"] - base["bust_projection_front_m"]) * 1000 >= -tol_mm, "glute_not_worse_ok": (cand["glute_projection_back_m"] - base["glute_projection_back_m"]) * 1000 >= -tol_mm, "calf_not_worse_ok": (cand["calf_width_m"] - base["calf_width_m"]) * 1000 >= -tol_mm, "tolerance_mm": tol_mm, "tolerance_status": "CRIBADO_PROVISIONAL_NO_APROBADO_R4", "all_ok": False}
    guard["all_ok"] = all(v for k, v in guard.items() if k.endswith("_ok") and k != "all_ok"); candidate_meta["screening"] = guard
    if not (ssha == SOURCE_SHA_EXPECTED and abs(before_val - BEFORE) < 1e-4 and guard["all_ok"]): candidate_meta["status"] = "RECHAZADO_CRIBADO"; kb[KEY].value = before_val; outjson.write_text(json.dumps(candidate_meta, ensure_ascii=False, indent=2), encoding="utf-8"); print("T3_CANDIDATE_REJECTED", json.dumps({"guard": guard, "hash_match": ssha == SOURCE_SHA_EXPECTED, "before": before_val}, ensure_ascii=False)); return
    # escena base: render baseline antes de guardar candidato
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0.0, 0.0, 0.779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False
    def render(prefix, view, tag):
        if view == "front": loc = Vector((0.0, -5.092, 0.779))
        elif view == "side": loc = Vector((5.092, 0.0, 0.779))
        else: loc = Vector((0.0, 5.092, 0.779))
        cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update(); fp = prefix / f"{tag}_{view}.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); return fp
    # Baseline: restaurar antes para renderizar, luego aplicar
    kb[KEY].value = BEFORE; bpy.context.view_layer.update()
    baseline_renders = {}
    for view in ("front", "side", "back"): baseline_renders[view] = str(render(MEDIA, view, "baseline").relative_to(ROOT)).replace("\\", "/")
    kb[KEY].value = AFTER; bpy.context.view_layer.update()
    cand_blend = OUTDIR / "trazo_t3_morph_v01_thigh_candidate.blend"; cand_glb = OUTDIR / "trazo_t3_morph_v01_thigh_candidate.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(cand_blend)); candidate_meta["blend"] = str(cand_blend.relative_to(ROOT)).replace("\\", "/"); candidate_meta["blend_sha256"] = sha(cand_blend)
    candidate_renders = {}
    for view in ("front", "side", "back"): candidate_renders[view] = str(render(MEDIA, view, "candidate").relative_to(ROOT)).replace("\\", "/")
    # exportar GLB con morfos; seleccionar todas las mallas
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in bpy.data.objects:
        if o.type == "MESH": o.select_set(True)
    bpy.context.view_layer.objects.active = obj
    try:
        bpy.ops.export_scene.gltf(filepath=str(cand_glb), export_format="GLB", use_selection=True, export_apply=False, export_morph=True, export_morph_normal=True, export_animations=False, export_skins=True, export_cameras=False, export_lights=False)
        candidate_meta["glb"] = str(cand_glb.relative_to(ROOT)).replace("\\", "/"); candidate_meta["glb_sha256"] = sha(cand_glb); candidate_meta["glb_size_bytes"] = cand_glb.stat().st_size
    except Exception as e: candidate_meta["glb_export_error"] = repr(e)
    candidate_meta["baseline_renders"] = baseline_renders; candidate_meta["candidate_renders"] = candidate_renders; candidate_meta["status"] = "CANDIDATO_EXPERIMENTAL_NO_APROBADO"; candidate_meta["approval"] = {"measurement_fit": False, "r1_r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO", "note": "Candidato de prueba para evidencia visual/medida; no base validada ni producto aprobado"}
    outjson.write_text(json.dumps(candidate_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("T3_CANDIDATE_OK", json.dumps({"status": candidate_meta["status"], "guard": guard, "deltas_mm": {k: candidate_meta["deltas"][k]["delta_mm"] for k in ("waist_width_m", "waist_depth_m", "hip_width_m", "thigh_width_m", "calf_width_m")}, "blend": candidate_meta["blend"], "glb": candidate_meta.get("glb"), "glb_size": candidate_meta.get("glb_size_bytes")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
