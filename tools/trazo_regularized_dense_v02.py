#!/usr/bin/env python
"""Trazo — TPS regularizado con correspondencias densas filtradas (934 vs 264).

Repite el grid fijo de lambda del piloto §67.10 usando el conjunto de medición
aprobado por la política §70. Mide IoU de silueta, flips y ratios de área en un
solo espacio (referencia, contra la afín T3→referencia). Diagnóstico 2D; no toca
la malla. Las correspondencias interiores son automáticas: el resultado puede ser
circular y se declara como tal.
"""
from __future__ import annotations
import csv, json, sys
from datetime import datetime, timezone
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from trazo_regularized_pilot import fit_tps, apply_tps, areas

T3 = ROOT / "docs/references/t3_triangle_annotations/checkpoint_008_front"
AL = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01"
OUT = AL / "regularized_dense_v02"
LAMBDAS = [1e-6, 1e-5, 1e-4, 1e-3, 1e-2, .05, .1, .2, .5, 1., 2., 5., 10., 50.]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader((AL / "interior_dense/landmarks_measurement_set.csv").open(encoding="utf-8")))
    def xyf(r, side):
        return [float(r[f"{side}_x_px"]), float(r[f"{side}_y_px"])]
    old = [r for r in rows if r["kind"] != "AUTO_INTERIOR"]
    new = rows
    excluded = list(csv.DictReader((AL / "interior_dense/landmarks_excluded_from_measurement.csv").open(encoding="utf-8")))
    sets = {"264_previas": old, f"{len(new)}_filtradas_unicas": new}
    z = np.load(T3 / "t3_triangle_projection.npz", allow_pickle=False)
    xy = np.stack([z["vertices_px"], z["vertices_py"]], axis=1).astype(float)
    tk = z["triangles"][z["triangle_front_facing"].astype(bool) & z["triangle_in_frame"].astype(bool)]
    agg = json.loads((ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json").read_text(encoding="utf-8"))
    e = next(x for x in agg["entries"] if x["label"] == "referencia_giro_3vistas.png · p1")
    m = json.loads((ROOT / e["json"]).read_text(encoding="utf-8"))
    refmask = cv2.imread(str(ROOT / m["mask"]), cv2.IMREAD_GRAYSCALE) > 127
    H, W = refmask.shape
    A = np.array(json.loads((AL / "alignment_summary.json").read_text(encoding="utf-8"))["warp_model"]["affine_t3_to_ref_matrix_3x2"], float)
    base = np.column_stack([xy, np.ones(len(xy))]) @ A
    base_area = areas(base[tk])
    # Comprobación de unicidad del conjunto filtrado.
    unique = {"rows": len(rows), "t3_ids_unique": len(set(r["t3_vertex_id"] for r in rows)) == len(rows), "ref_ids_unique": len(set(r["ref_vertex_id"] for r in rows)) == len(rows)}
    allr = []
    best = {k: None for k in sets}
    for name, data in sets.items():
        src = np.array([xyf(r, "t3") for r in data], float)
        dst = np.array([xyf(r, "ref") for r in data], float)
        ex_src = np.array([xyf(r, "t3") for r in excluded], float)
        ex_dst = np.array([xyf(r, "ref") for r in excluded], float)
        for lam in LAMBDAS:
            model = fit_tps(src, dst, lam)
            refxy = apply_tps(xy, model)
            mask = np.zeros((H, W), np.uint8)
            for tri in tk:
                p = np.round(refxy[tri] * 8).astype(np.int32)
                cv2.fillPoly(mask, [p], 1, shift=3)
            war_area = areas(refxy[tk])
            flip = np.sign(war_area) != np.sign(base_area)
            ar = np.abs(war_area) / np.abs(base_area)
            ctrl = np.linalg.norm(apply_tps(src, model) - dst, axis=1)
            hold = np.linalg.norm(apply_tps(ex_src, model) - ex_dst, axis=1)
            r = {"set": name, "lambda": lam, "iou": float((mask.astype(bool) & refmask).sum() / (mask.astype(bool) | refmask).sum()), "flips": int(flip.sum()), "area_ratio_median_same_space": float(np.median(ar)), "area_ratio_p99_same_space": float(np.percentile(ar, 99)), "area_ratio_min": float(ar.min()), "area_ratio_max": float(ar.max()), "control_residual_median_px": float(np.median(ctrl)), "control_residual_p95_px": float(np.percentile(ctrl, 95)), "excluded_stress_residual_median_px": float(np.median(hold)), "excluded_stress_residual_p95_px": float(np.percentile(hold, 95)), "excluded_stress_residual_max_px": float(hold.max())}
            r["passes_predeclared_2d"] = bool(r["flips"] == 0 and r["iou"] >= .6171 and r["area_ratio_median_same_space"] >= .75 and r["area_ratio_p99_same_space"] <= 2.0)
            allr.append(r)
            if best[name] is None or r["iou"] > best[name]["iou"]:
                best[name] = r
    fields = list(allr[0])
    with (OUT / "lambda_grid_dense_v02.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(allr)
    # resumen de mejor IoU y comparación
    comp = {}
    for k in sets:
        b = best[k]; comp[k] = {a: b[a] for a in ["lambda", "iou", "flips", "area_ratio_median_same_space", "area_ratio_p99_same_space", "control_residual_median_px", "excluded_stress_residual_median_px", "excluded_stress_residual_p95_px", "passes_predeclared_2d"]}
    passes = [r for r in allr if r["passes_predeclared_2d"]]
    chosen = None
    if passes:
        chosen = max(passes, key=lambda r: r["iou"])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    summary = {"schema": "trazo.regularized_dense_v02/2", "generated_at": now, "status": "TPS_REGULARIZADO_DENSIFICADO_EJECUTADO / DIAGNOSTICO_2D / NO_APLICADO_A_MALLA", "constants": {"lambdas": LAMBDAS, "criteria_predeclared": {"flips": 0, "iou_min": .6171, "area_ratio_median_min_same_space": .75, "area_ratio_p99_max_same_space": 2.0}, "area_space": "reference px; warped vs T3 mapped by the same affine A; same-space correction of older pilot metric"}, "sets": {k: len(v) for k, v in sets.items()}, "uniqueness": unique, "best_by_iou": comp, "any_pass": bool(passes), "chosen_if_pass": chosen, "controls": {"old_pilot_264_reference_metrics": "See regularized_pilot/regularized_field_choice.json; numbers there used old mixed-space area ratio and are not directly comparable to area_ratio_*_same_space here.", "circularity": "The 670 AUTO_INTERIOR correspondences were induced by the previous TPS. Their use in retraining is partly circular; excluded 319 are a stress set, not independent truth."}, "limitations": ["It is still a 2D warp; no 3D mapping and no .blend modified.", "Auto interior landmarks are unverified anatomically and partly circularly derived from a TPS.", "R6/R7 not validated; measurement_fit=false; T3 untouched."], "geometry_changed": False, "measurement_fit": False, "r7_applied": 0}
    (OUT / "dense_filtered_retest_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("TPS_DENSE_934_OK", json.dumps({"unique": unique, "best_by_iou": comp, "any_pass": bool(passes), "chosen": chosen}, ensure_ascii=False))


if __name__ == "__main__":
    main()
