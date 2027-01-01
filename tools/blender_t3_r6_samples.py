#!/usr/bin/env python3
"""Muestras R6: escalera de breast-dist-decr sobre T3 con render frontal y métricas malla."""
from __future__ import annotations
import hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
KEY = "breast-dist-decr"
SOURCE_SHA = "48455da3c43a2c88f3ed1c0cf4fd068518d7efcd3e67bbba8c05dddc7a625eaf"
GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
MEDIA = ROOT / "docs/media/3d/r6_samples"
OUT = ROOT / "docs/references/r6_samples/R6_SAMPLES_BLEND.json"
DOSES = [0.2267, 0.30, 0.40, 0.50, 0.65, 0.80, 1.00]


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    MEDIA.mkdir(parents=True, exist_ok=True); OUT.parent.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath); ssha = sha(src); gd = json.loads(GUIDE.read_text(encoding="utf-8")); guide = gd["mesh_as_spatial_guide"]; baseline = gd["baseline_metrics"]
    obj = bpy.data.objects[OBJ]; kb = obj.data.shape_keys.key_blocks; vals0 = {k.name: float(k.value) for k in kb}; key0 = float(kb[KEY].value)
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
    # baseline mesh metrics locales (no usar baseline histórico para delta)
    kb[KEY].value = key0; V0 = verts(); bm = metrics(V0)
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False; loc = Vector((0, -5.092, .779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
    samples = []
    for val in DOSES:
        kb[KEY].value = float(val); bpy.context.view_layer.update(); actual = float(kb[KEY].value); V = verts(); m = metrics(V); d = {k: {"before": bm[k], "after": m[k], "delta_mm": round((m[k] - bm[k]) * 1000, 3)} for k in bm}; tag = f"d{val:.4f}".replace('.', '_'); fp = MEDIA / f"r6_bustdist_{tag}_front.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); samples.append({"dose": val, "key_value_applied": round(actual, 6), "clamped": abs(actual - val) > 1e-4, "render": str(fp.relative_to(ROOT)).replace("\\", "/"), "mesh_metrics": m, "mesh_deltas": d}); print("R6_SAMPLE_RENDERED", val, fp.name, flush=True)
    kb[KEY].value = key0; V1 = verts(); restore_diff = float(np.abs(V1 - V0).max()); all_restored = all(abs(float(kb[n].value) - vals0[n]) < 1e-9 for n in vals0)
    reg = {"schema": "trazo.r6_samples_blend/1", "generated_at": now(), "status": "R6_MUESTRAS_GENERADAS / MEDICION_APP_PENDIENTE", "source": {"blend": "assets/blender/mpfb_R5v4_R6_candidate_curve10.blend", "sha256": ssha, "expected_sha256": SOURCE_SHA, "hash_match": ssha == SOURCE_SHA}, "key": KEY, "key_baseline": key0, "doses": DOSES, "allowed_range": [float(kb[KEY].slider_min), float(kb[KEY].slider_max)], "baseline_mesh_metrics": bm, "samples": samples, "restoration": {"all_key_values_restored": all_restored, "max_abs_vertex_diff_m": restore_diff}, "method": {"render_resolution": [900, 1200], "samples": 12, "camera": "Camara frontal de la escena T3", "note": "solo breast-dist-decr; ningún otro morph; sin guardar blend"}, "approval": {"R6_validated": False, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}}
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("R6_SAMPLES_BLEND_OK", json.dumps({"hash_match": ssha == SOURCE_SHA, "key_baseline": key0, "doses": DOSES, "restored": all_restored, "restore_diff": restore_diff}, ensure_ascii=False))


if __name__ == "__main__":
    main()
