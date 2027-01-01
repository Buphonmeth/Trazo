#!/usr/bin/env python3
"""v03: escalera de dosis limpia de piernas y barrido de compensación de cintura.
Ejecutar: blender --background <T3> --python tools/blender_t3_v03_experiments.py -- --out docs/references/morph_experiments/T3_V03_DOSE_COMPENSATION.json
No guarda blend. Mide T3 evaluada con cotas §30; R6 no validado.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
SRC_SHA = "48455da3c43a2c88f3ed1c0cf4fd068518d7efcd3e67bbba8c05dddc7a625eaf"
TOL_MM = .1


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(args)
    outp = Path(a.out); outp = outp if outp.is_absolute() else ROOT / outp; outp.parent.mkdir(parents=True, exist_ok=True)
    gd = json.loads(GUIDE.read_text(encoding="utf-8")); guide = gd["mesh_as_spatial_guide"]; baseline = gd["baseline_metrics"]
    obj = bpy.data.objects[OBJ]; kb = obj.data.shape_keys.key_blocks; vals0 = {k.name: float(k.value) for k in kb}
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); oe.to_mesh_clear(); return V
    def span(x, ax): return float(x[:, ax].max() - x[:, ax].min()) if len(x) else float("nan")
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
    def reset(): [setattr(kb[n], "value", vals0[n]) for n in vals0]
    def apply(mods):
        out = {}
        for n, val in mods.items():
            if n not in kb: raise KeyError(n)
            kb[n].value = float(val); out[n] = round(float(kb[n].value), 5)
        bpy.context.view_layer.update(); return out
    def diff(m):
        d = {k: {"before": baseline[k], "after": m[k], "delta_mm": round((m[k] - baseline[k]) * 1000, 3), "delta_pct": round((m[k] - baseline[k]) / baseline[k] * 100, 4) if baseline[k] else None} for k in m}
        return d
    def r5(d): return bool(d["hip_width_m"]["delta_mm"] > max(d["glute_projection_back_m"]["delta_mm"], d["thigh_width_m"]["delta_mm"], d["calf_width_m"]["delta_mm"], d["bust_width_m"]["delta_mm"]))
    reset(); basesha = sha(bpy.data.filepath)
    # 1) escalera de dosis de piernas
    ladder = {"thigh": {"key": "measure-thigh-circ-incr", "baseline": vals0["measure-thigh-circ-incr"], "doses": [.70, .80, .90, 1.00]}, "calf": {"key": "measure-calf-circ-incr", "baseline": vals0["measure-calf-circ-incr"], "doses": [.35, .45, .55, .70]}}
    clean = {}
    for part, info in ladder.items():
        rr = []; best = None
        for val in info["doses"]:
            reset(); applied = apply({info["key"]: val}); m = metrics(verts()); d = diff(m); r4 = abs(d["waist_width_m"]["delta_mm"]) <= TOL_MM and abs(d["waist_depth_m"]["delta_mm"]) <= TOL_MM; lr5 = r5(d)
            # no degradar proxies duros no objetivo >.1mm
            hard = ["bust_width_m", "bust_projection_front_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m"]; other_ok = all(d[k]["delta_mm"] >= -TOL_MM for k in hard)
            ok = r4 and not lr5 and other_ok; rr.append({"value": val, "applied": applied[info["key"]], "clamped": abs(applied[info["key"]] - val) > 1e-4, "deltas": d, "R4_ok": bool(r4), "R5_hip_largest": lr5, "other_hard_ok": other_ok, "clean": bool(ok)})
            if ok: best = val
        # max dose limpio (último ok en dosis crecientes)
        info["rows"] = rr; info["max_clean_value"] = best; clean[part] = best
    # 2) compensación
    high = {
        "hips": {"measure-hips-circ-incr": .70, "hip-scale-horiz-incr": .20},
        "glutes_depth": {"hip-scale-depth-incr": .22},
        "glutes_combo": {"buttocks-volume-incr": 1.0, "hip-scale-depth-incr": .22},
        "bust_sag": {"breast-trans-down": 1.0, "breast-volume-vert-down": .55, "breast-point-decr": .55},
    }
    target_metric = {"hips": ("hip_width_m", 1), "glutes_depth": ("glute_projection_back_m", 1), "glutes_combo": ("glute_projection_back_m", 1), "bust_sag": ("bust_projection_front_m", -1)}
    comp_values = [.24, .30, .36, .44, .52, .60, .70, .80, .90, 1.00]; comps = {}
    for tag, mods in high.items():
        reset(); apply(mods); m0 = metrics(verts()); d0 = diff(m0); target_key, sign = target_metric[tag]; target0 = d0[target_key]["delta_mm"]
        rows = []
        for cv in comp_values:
            reset(); applied = apply({**mods, "measure-waist-circ-decr": cv}); m = metrics(verts()); d = diff(m); waistw = d["waist_width_m"]["delta_mm"]; waistd = d["waist_depth_m"]["delta_mm"]
            wok = abs(waistw) <= TOL_MM and abs(waistd) <= TOL_MM; tdelta = d[target_key]["delta_mm"]; preserved = (tdelta * sign) >= .5 * (target0 * sign) if target0 * sign > 0 else abs(tdelta) >= .5 * abs(target0)
            ok = bool(wok and preserved and not r5(d)); rows.append({"comp_value": cv, "applied_comp": applied["measure-waist-circ-decr"], "deltas": d, "waist_width_delta_mm": waistw, "waist_depth_delta_mm": waistd, "target_metric": target_key, "target_delta_mm": tdelta, "R4_waist_ok": bool(wok), "target_preserved_ge_50pct": bool(preserved), "R5_hip_largest": r5(d), "compensation_valid_R4_R5": ok})
        valid = [r for r in rows if r["compensation_valid_R4_R5"]]
        # elegir el de menor error absoluto de cintura entre validos; si ninguno, el de menor error para informar
        bestrow = min(valid or rows, key=lambda r: abs(r["waist_width_delta_mm"]) + abs(r["waist_depth_delta_mm"])); comps[tag] = {"mods_uncompensated": mods, "uncompensated_deltas": d0, "target_metric": target_key, "rows": rows, "valid_compensation_values": [r["comp_value"] for r in valid], "best_row": bestrow, "compensation_success": bool(valid)}
    reset(); V0 = verts(); restore_diff = float(np.abs(V0 - verts()).max()); keys_restored = all(abs(float(kb[n].value) - vals0[n]) < 1e-9 for n in vals0)
    reg = {"schema": "trazo.t3_v03_experiments/1", "generated_at": now(), "status": "EXPERIMENTOS_V03_EJECUTADOS", "source": {"blend": "assets/blender/mpfb_R5v4_R6_candidate_curve10.blend", "sha256": basesha, "expected_sha256": SRC_SHA, "hash_match": basesha == SRC_SHA}, "mesh_as_spatial_guide": guide, "baseline_metrics": baseline, "TOLERANCE_MM_FOR_SCREENING": TOL_MM, "tolerance_status": "CRIBADO_PROVISIONAL_NO_APROBADO_R4", "leg_ladder": ladder, "leg_clean_max": clean, "compensation": comps, "restoration": {"all_key_values_restored": keys_restored, "max_abs_vertex_diff_m": restore_diff}, "limits": {"R6": "no medido homogéneamente; no validar", "R7": "0/368233 aplicadas; no procede hasta geometría estable", "approval": "ninguna"}, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    outp.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    csvp = outp.with_suffix(".csv")
    with open(csvp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["kind", "group", "value", "waist_width_delta_mm", "waist_depth_delta_mm", "hip_width_delta_mm", "glute_projection_delta_mm", "thigh_width_delta_mm", "calf_width_delta_mm", "R4_ok", "R5_hip_largest", "valid"])
        for part, info in ladder.items():
            for r in info["rows"]: w.writerow(["ladder", part, r["value"], r["deltas"]["waist_width_m"]["delta_mm"], r["deltas"]["waist_depth_m"]["delta_mm"], r["deltas"]["hip_width_m"]["delta_mm"], r["deltas"]["glute_projection_back_m"]["delta_mm"], r["deltas"]["thigh_width_m"]["delta_mm"], r["deltas"]["calf_width_m"]["delta_mm"], r["R4_ok"], r["R5_hip_largest"], r["clean"]])
        for tag, c in comps.items():
            for r in c["rows"]: w.writerow(["compensation", tag, r["comp_value"], r["waist_width_delta_mm"], r["waist_depth_delta_mm"], r["deltas"]["hip_width_m"]["delta_mm"], r["deltas"]["glute_projection_back_m"]["delta_mm"], r["deltas"]["thigh_width_m"]["delta_mm"], r["deltas"]["calf_width_m"]["delta_mm"], r["R4_waist_ok"], r["R5_hip_largest"], r["compensation_valid_R4_R5"]])
    print("T3_V03_EXPERIMENTS_OK", json.dumps({"hash_match": basesha == SRC_SHA, "leg_clean_max": clean, "thigh": [(r["value"], r["deltas"]["thigh_width_m"]["delta_mm"], r["R4_ok"], r["R5_hip_largest"], r["clean"]) for r in ladder["thigh"]["rows"]], "calf": [(r["value"], r["deltas"]["calf_width_m"]["delta_mm"], r["R4_ok"], r["R5_hip_largest"], r["clean"]) for r in ladder["calf"]["rows"]], "compensation": {tag: {"success": c["compensation_success"], "valid_values": c["valid_compensation_values"], "best": {"comp_value": c["best_row"]["comp_value"], "waist_width_delta_mm": c["best_row"]["waist_width_delta_mm"], "waist_depth_delta_mm": c["best_row"]["waist_depth_delta_mm"], "target_delta_mm": c["best_row"]["target_delta_mm"], "R4": c["best_row"]["R4_waist_ok"], "R5": c["best_row"]["R5_hip_largest"], "target_preserved": c["best_row"]["target_preserved_ge_50pct"]}} for tag, c in comps.items()}, "restore_diff": restore_diff}, ensure_ascii=False))


if __name__ == "__main__":
    main()
