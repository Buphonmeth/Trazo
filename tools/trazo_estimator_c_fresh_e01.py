#!/usr/bin/env python3
"""E3: ejecuta la arquitectura C congelada sobre el corpus fresco E01.

Reutiliza las mismas funciones de construcción A,d y la misma rejilla λ,
caja[0,1], tolerancia y lsq_linear que C en los6 originales. Solo se leen
observaciones de retícula fresca y proyecciones2D fit. NO carga RAW_INDEX,
FRESH_CORPUS_MANIFEST (contiene overrides), truth_geometry ni holdout.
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
from scipy.optimize import lsq_linear

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
FRESH = MOTOR / "benchmark_fresco_E01"
FRESH_RET = MOTOR / "observaciones_frescas_E01/internal_reticle"
V1 = MOTOR / "estimador_v01"
OUT_DEFAULT = MOTOR / "estimador_v02_fresco_E01"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_RETICLE_MANIFEST = "dd965626ca0df2faf5edb566cc7fe2bcd3f491b016889ef305db81f50e705720"
LAMBDA_GRID = [10.0, 1.0, 0.1, 0.01, 0.001, 0.0001]
RESIDUAL_TOL_PX = 1.5e-4

if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import trazo_reticle_inverse_estimator as cmod
from trazo_objective_v2 import ObjectiveV2


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT_DEFAULT))
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ret_manifest_path = FRESH_RET / "FRESH_RETICLE_MANIFEST.json"
    if sha(ret_manifest_path) != EXPECTED_RETICLE_MANIFEST:
        raise SystemExit("RETICULA_FRESCA_CAMBIADA")
    t3 = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    if sha(t3) != EXPECTED_T3:
        raise SystemExit("T3_CAMBIADA")
    reticle_manifest = json.loads(ret_manifest_path.read_text(encoding="utf-8"))
    state_ids = []
    for r in reticle_manifest["views"]:
        if r["state_id"] not in state_ids:
            state_ids.append(r["state_id"])
    if len(state_ids) != 12 or len(reticle_manifest["views"]) != 144:
        raise SystemExit("FRESCOS_INESPERADOS")
    basis = json.loads((V1 / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
    arrays = np.load(V1 / "morph_basis.npz")
    topology = np.load(FRESH / "topology.npz")
    keys = basis["allowed_keys"]
    baseline = np.asarray([basis["baseline_original_values"][k] for k in keys], dtype=np.float64)
    azs = [int(a) for a in arrays["fit_azimuths_deg"]]
    # Mismos módulos/constantes C, solo rutas frescas. build_state_data lee retícula+proyecciones fit.
    cmod.BENCH = FRESH
    cmod.RET = FRESH_RET
    cases = []
    ident = []
    K = len(keys)
    for sid in state_ids:
        A, d, views = cmod.build_state_data(sid, basis, arrays, topology, reticle_manifest)
        sv = np.linalg.svd(A, compute_uv=False)
        rank = int(np.sum(sv > sv[0] * max(A.shape) * np.finfo(float).eps))
        cond = float(sv[0] / sv[-1])
        trials = []
        chosen = None
        best = None
        for lam in LAMBDA_GRID:
            Aa = np.vstack([A, np.sqrt(lam) * np.eye(K)])
            bb = np.concatenate([d, np.zeros(K)])
            sol = lsq_linear(Aa, bb, bounds=(-baseline, 1.0 - baseline), lsq_solver="exact", tol=1e-12, max_iter=300)
            x = np.clip(baseline + sol.x, 0.0, 1.0)
            rv = A @ (x - baseline) - d
            resid = float(np.sqrt(np.mean(rv ** 2)))
            rec = {"lambda": lam, "success": bool(sol.success), "nit": int(getattr(sol, "nit", -1)), "message": str(sol.message), "residual_rms_px": resid, "max_abs_residual_px": float(np.max(np.abs(rv))), "x": [float(v) for v in x]}
            trials.append({k: v for k, v in rec.items() if k != "x"})
            if sol.success and resid <= RESIDUAL_TOL_PX and chosen is None:
                chosen = rec
            if best is None or resid < best["residual_rms_px"]:
                best = rec
        sel_ok = chosen is not None
        if chosen is None:
            chosen = best
        x = np.asarray(chosen["x"], dtype=np.float64)
        ev = ObjectiveV2(sid, bench_dir=FRESH).evaluate(x)
        status = "ESTIMADO" if sel_ok else "NO_IDENTIFICADO"
        case = {"state_id": sid, "status": status, "optimizer": {"method": "box-constrained ridge linear inverse on visible-reticle 2D correspondences", "success": bool(sel_ok), "message": chosen["message"], "nfev": len(trials), "n_solves": len(trials), "selected_lambda": float(chosen["lambda"]), "selection_rule": "largest lambda in grid with training residual RMS <=1.5e-4 px and solver success", "nit": chosen["nit"], "residual_rms_px": chosen["residual_rms_px"], "max_abs_residual_px": chosen["max_abs_residual_px"], "bounds": [0.0, 1.0], "raster_scale_optimization": "not used; linear inverse instead of raster optimizer"}, "raster_scale_optimization": "no_aplica_arquitectura_inversa_lineal", "fit_azimuths_used_deg": azs, "keys": keys, "baseline_values": [float(v) for v in baseline], "estimated_values": [float(v) for v in x], "estimated_delta_vs_baseline": [float(v) for v in (x - baseline)], "fit_iou_per_view": ev["hard_iou8_per_view"], "fit_iou_mean": ev["hard_iou8_mean"], "fit_iou_min": ev["hard_iou8_min"], "fit_soft_dice_per_view": ev["soft_dice_per_view"], "fit_soft_dice_mean": ev["soft_dice_mean"], "inputs_used": {"reticle_internal_visible_edges": [v["reticle_npz"] for v in views], "observed_2d_projection_points": [v["projections_2d_npz"] for v in views], "views_used": views, "fit_views_only": True, "truth_parameters_read_by_solver": False, "truth_geometry_read_by_solver": False, "holdout_masks_read_by_solver": False, "depth_or_true3d_used_by_solver": False, "a1_semantic_landmarks_used_as_shape_term": False}}
        cases.append(case)
        ident.append({"state_id": sid, "equation_rows": int(A.shape[0]), "parameters": K, "numerical_rank": rank, "effective_directions_singular_gt_1": int(np.sum(sv > 1.0)), "singular_values": [float(v) for v in sv], "condition_number": cond, "lambda_grid": LAMBDA_GRID, "residual_tolerance_px": RESIDUAL_TOL_PX, "selection_status": "LAMBDA_DISCREPANCIA_OK" if sel_ok else "NO_LAMBDA_CUMPLE", "selected_lambda": float(chosen["lambda"]), "trials": trials})
        print("FRESH_C_SOLVE", sid, "rows", A.shape[0], "rank", rank, "cond", round(cond, 2), "lambda", chosen["lambda"], "resid", chosen["residual_rms_px"], "fit_iou8", round(ev["hard_iou8_mean"], 8), "status", status, flush=True)
    digest = hashlib.sha256(json.dumps(cases, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    all_ok = all(c["status"] == "ESTIMADO" and c["optimizer"]["success"] for c in cases)
    result = {"schema": "trazo.proportion_estimate.v2.reticle_inverse.fresh/1", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "basis_manifest_sha256": sha(V1 / "BASIS_MANIFEST.json"), "estimator": {"name": "T2v2-C frozen on fresh E01", "architecture": "same inverse linear box-ridge as C original; no retraining, no tuning", "fit_views_per_state": 6, "parameters": K, "uses_objective_v2_for_fit_diagnostics_only": True}, "result": {"estimated": sum(1 for c in cases if c["status"] == "ESTIMADO"), "total": len(cases), "design_solved": bool(all_ok)}, "deterministic_cases_sha256": digest, "elapsed_s": round(time.time() - t0, 2), "cases": cases}
    (outdir / "ESTIMACIONES.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    design = {"schema": "trazo.estimator_v02_fresh_E01.design_identification/1", "generated_at_utc": result["created_at_utc"], "method": "frozen C: min ||Aδ-d||²+λ||δ||², x=base+δ∈[0,1]^12; A from fresh internal reticle visible edge midpoint2D displacements", "inputs_hashes": {"basis_manifest": sha(V1 / "BASIS_MANIFEST.json"), "morph_basis_npz": sha(V1 / "morph_basis.npz"), "fresh_reticle_manifest": sha(ret_manifest_path), "fresh_reticle_validation": sha(FRESH_RET / "VALIDACION_RETICULA_E01.json"), "t3": sha(t3)}, "residual_tolerance_px": RESIDUAL_TOL_PX, "lambda_grid": LAMBDA_GRID, "cases": ident, "limits": ["Ejecución congelada C en estados frescos; no se reentrenó ni ajustó λ. La verdad/overrides no se leen en el solver.", "Correspondencias2D dadas por retícula sintética A2-E; no extracción desde vídeo real."]}
    (outdir / "DISENO_IDENTIFICACION.json").write_text(json.dumps(design, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FRESH_C_ESTIMATOR_DONE", json.dumps({"estimated": result["result"]["estimated"], "total": len(cases), "digest": digest, "elapsed_s": result["elapsed_s"]}, ensure_ascii=False), flush=True)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
