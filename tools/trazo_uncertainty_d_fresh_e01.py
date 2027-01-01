#!/usr/bin/env python3
"""E6: aplica la política/medidas D congeladas a los12 estados frescos E01.

Reutiliza build_parts/solve_parts/decide de trazo_uncertainty_d.py con rutas
frescas. No lee verdad/overrides para decidir. Escribe INCERTIDUMBRE_D.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
FRESH = MOTOR / "benchmark_fresco_E01"
FRESH_RET = MOTOR / "observaciones_frescas_E01/internal_reticle"
EST = MOTOR / "estimador_v02_fresco_E01"
V1 = MOTOR / "estimador_v01"
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import trazo_uncertainty_d as dmod


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(EST))
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    dmod.BENCH = FRESH
    dmod.RET = FRESH_RET
    # read only estimates/identifiability outputs of fresh C; no truth manifest.
    est = json.loads((EST / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    design = json.loads((EST / "DISENO_IDENTIFICACION.json").read_text(encoding="utf-8"))
    basis = json.loads((V1 / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
    arrays = np.load(V1 / "morph_basis.npz")
    keys = basis["allowed_keys"]
    baseline = np.asarray([basis["baseline_original_values"][k] for k in keys], dtype=np.float64)
    basexy = arrays["fit_xy_base"].astype(np.float64)
    eff = arrays["fit_xy_effect"].astype(np.float64)
    ew = arrays["effects_world_xyz"].astype(np.float64)
    azs = [int(a) for a in arrays["fit_azimuths_deg"]]
    topo = np.load(FRESH / "topology.npz")
    states = [c["state_id"] for c in est["cases"]]
    design_by = {c["state_id"]: c for c in design["cases"]}
    cases = []
    for c in est["cases"]:
        sid = c["state_id"]
        full_x = np.asarray(c["estimated_values"], dtype=np.float64)
        parts = dmod.build_parts(sid, keys, baseline, basexy, eff, azs, topo[f"edges__{sid}"].astype(np.int32))
        A = np.vstack([p["A"] for p in parts])
        d = np.concatenate([p["d"] for p in parts])
        _, S, Vt = np.linalg.svd(A, full_matrices=False)
        weak = S <= dmod.WEAK_SIGMA_MAX
        strong = ~weak
        resid = float(c["optimizer"]["residual_rms_px"])
        sigma_used = max(resid, 1e-6)
        params = []
        for k, key in enumerate(keys):
            weak_energy = float(np.sum(Vt[weak, k] ** 2))
            se = float(sigma_used * np.sqrt(np.sum((Vt[strong, k] ** 2) / (S[strong] ** 2))))
            if weak_energy > dmod.WEAK_ENERGY_FLAG:
                ident = "NO_IDENTIFICABLE_INDIVIDUALMENTE"
                interval = None
            else:
                ident = "OBSERVABLE_ESTABLE"
                interval = [float(max(0.0, full_x[k] - 1.96 * se)), float(min(1.0, full_x[k] + 1.96 * se))]
            params.append({"key": key, "index": k, "estimated_value": float(full_x[k]), "delta_vs_baseline": float(full_x[k] - baseline[k]), "weak_energy_fraction": weak_energy, "identifiability_label": ident, "se_observable_proxy": se, "interval_observable_approx95": interval})
        lovo_rows, lovo_xs = [], []
        for left in range(len(parts)):
            sub = [p for j, p in enumerate(parts) if j != left]
            sol = dmod.solve_parts(sub, baseline)
            xl = sol["x"]
            lovo_xs.append(xl)
            dwor = np.tensordot(xl - full_x, ew, axes=(0, 0))
            dmm = np.linalg.norm(dwor, axis=1) * 1000.0
            rv = parts[left]["A"] @ (xl - baseline) - parts[left]["d"]
            lovo_rows.append({"left_out_view": parts[left]["case_id"], "left_out_azimuth_deg": parts[left]["azimuth_deg"], "selected_lambda": sol["lambda"], "selection_ok": bool(sol["selection_ok"]), "fit_residual_without_view_rms_px": sol["residual_rms_px"], "prediction_error_on_left_out_view_rms_px": float(np.sqrt(np.mean(rv * rv))), "prediction_error_on_left_out_view_max_px": float(np.max(np.abs(rv))), "geometry_max_deviation_vs_full_mm": float(dmm.max()), "geometry_mean_deviation_vs_full_mm": float(dmm.mean())})
        lovo_status = "EVALUABLE"
        lovo_max_mm = max(r["geometry_max_deviation_vs_full_mm"] for r in lovo_rows)
        lovo_pred_max = max(r["prediction_error_on_left_out_view_max_px"] for r in lovo_rows)
        lovo_xs = np.asarray(lovo_xs)
        for k, prm in enumerate(params):
            prm["lovo_empirical_range"] = [float(lovo_xs[:, k].min()), float(lovo_xs[:, k].max())]
            prm["lovo_empirical_half_range"] = float((lovo_xs[:, k].max() - lovo_xs[:, k].min()) / 2.0)
        edges = [p["edge_count"] for p in parts]
        nviews, total_edges, min_edges = len(parts), int(sum(edges)), int(min(edges))
        status, tier, reasons = dmod.decide(nviews, min_edges, total_edges, resid, lovo_status, lovo_max_mm, lovo_pred_max)
        cases.append({"state_id": sid, "status": status, "quality_tier": tier, "decision_reasons": reasons, "coverage": {"fit_views_used": nviews, "edges_per_view": edges, "edges_min": min_edges, "edges_total": total_edges, "edges_mean": float(np.mean(edges)), "min_edges_required": dmod.MIN_EDGES_PER_VIEW, "min_views_required": dmod.MIN_VIEWS, "min_total_required": dmod.MIN_TOTAL_EDGES}, "fit": {"selected_lambda": c["optimizer"]["selected_lambda"], "residual_rms_px": resid, "residual_tolerance_px": dmod.RESIDUAL_TOL_PX, "condition_number": design_by[sid]["condition_number"], "numerical_rank": design_by[sid]["numerical_rank"], "effective_strong_directions": int(np.sum(strong)), "weak_singular_values": [float(v) for v in S[weak]], "strong_singular_values": [float(v) for v in S[strong]]}, "parameter_uncertainty": {"proxy_sigma_used_px": sigma_used, "proxy_note": "SE linealizado solo sobre direcciones singulares>1; no incluye sistemático/modelo/sensor. Si weak_energy_fraction>0.10 no se publica intervalo individual: parámetro no identificable por este sensor.", "parameters": params}, "lovo": {"status": lovo_status, "folds": len(lovo_rows), "max_geometry_deviation_mm": lovo_max_mm, "max_prediction_error_on_left_out_view_px": lovo_pred_max, "threshold_max_geometry_mm": dmod.LOVO_MAX_GEOM_MM, "threshold_max_prediction_px": dmod.LOVO_MAX_PRED_PX, "rows": lovo_rows}, "geometry_uncertainty_proxy_mm": lovo_max_mm, "confidence_note": "Confianza categórica condicional al banco sintético/E01 y a correspondencias A2-E; no es probabilidad calibrada ni generalización real."})
        print("FRESH_D_STATE", sid, status, tier, "lovo_max_mm", round(lovo_max_mm, 8), "lovo_pred_px", round(lovo_pred_max, 8), flush=True)
    out = {"schema": "trazo.estimator_v02_fresh_E01.uncertainty/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "method": "same frozen D: coverage + SVD identifiability + strong-subspace SE proxy + LOVO geometry stability + abstention policy", "source_estimates_sha256": sha(EST / "ESTIMACIONES.json"), "thresholds": {"min_views": dmod.MIN_VIEWS, "min_edges_per_view": dmod.MIN_EDGES_PER_VIEW, "min_total_edges": dmod.MIN_TOTAL_EDGES, "residual_tol_px": dmod.RESIDUAL_TOL_PX, "weak_sigma_max": dmod.WEAK_SIGMA_MAX, "weak_energy_flag": dmod.WEAK_ENERGY_FLAG, "lovo_max_geom_mm": dmod.LOVO_MAX_GEOM_MM, "lovo_max_pred_px": dmod.LOVO_MAX_PRED_PX}, "cases": cases, "elapsed_s": round(time.time() - t0, 2)}
    (outdir / "INCERTIDUMBRE_D.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FRESH_D_DONE", json.dumps({"cases": len(cases), "status_counts": {s: sum(1 for c in cases if c["status"] == s) for s in sorted(set(c["status"] for c in cases))}, "elapsed_s": round(time.time() - t0, 2)}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
