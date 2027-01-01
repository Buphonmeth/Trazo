#!/usr/bin/env python3
"""T2 v2 C — estimador inverso regularizado anclado en retícula interna visible.

Arquitectura C ("reticle-anchored box-ridge inverse"):
  - Observación: por cada vista FIT, puntos medios de las aristas internas
    visibles de A2 y la posición2D observada de sus extremos proyectados.
  - Modelo: el desplazamiento2D del punto medio es lineal en los12 morphs
    (base/efectos del surrogate ya verificado de T3).
  - Identificación: min ||Aδ-d||² + λ||δ||² con x=base+δ∈[0,1]^12.
    λ se elige por discrepancia usando solo residuo de entrenamiento.
  - NO lee RAW_INDEX, parámetros verdaderos, truth_geometry, holdout ni mascaras.
La evaluación real en Blender y el veredicto los hacen los scripts existentes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.optimize import lsq_linear

ROOT = Path(__file__).resolve().parent.parent
EST_V1 = ROOT / "docs/references/motor_proporciones/estimador_v01"
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
OBS = ROOT / "docs/references/motor_proporciones/observaciones_v2"
RET = OBS / "internal_reticle"
DEFAULT_OUT = ROOT / "docs/references/motor_proporciones/estimador_v02"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_OBS = "9e074ca8e5439008e51a3c0b504802145a82d689197b4c5ae431cb332edf5c8a"
LAMBDA_GRID = [10.0, 1.0, 0.1, 0.01, 0.001, 0.0001]
RESIDUAL_TOL_PX = 1.5e-4  # suelo de error del surrogate ~0.000110px, con margen
MAX_GEOM_MM = 3.0
IOU_MIN = 0.995


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p.resolve()).replace("\\", "/")


def build_state_data(sid: str, basis: dict, arrays: dict, topology, reticle_manifest: dict):
    """Devuelve A,d,info por estado usando SOLO las6 vistas fit y observaciones2D."""
    K = len(basis["allowed_keys"])
    baseline = np.asarray([basis["baseline_original_values"][k] for k in basis["allowed_keys"]], dtype=np.float64)
    basexy = arrays["fit_xy_base"].astype(np.float64)
    eff = arrays["fit_xy_effect"].astype(np.float64)
    azs = [int(a) for a in arrays["fit_azimuths_deg"]]
    edges_state = topology[f"edges__{sid}"].astype(np.int32)
    rows = []
    dparts = []
    views = []
    for vi, az in enumerate(azs):
        cid = f"{sid}__az{az:03d}"
        # Observación semántica de retícula: aristas internas visibles que el sensor anotado vio.
        rpath = RET / "data" / f"{cid}.npz"
        r = np.load(rpath)
        if "internal_visible_edge_indices" not in r:
            raise RuntimeError(f"falta internal_visible_edge_indices en {rpath}")
        ei = r["internal_visible_edge_indices"].astype(np.int64)
        if len(ei) == 0:
            raise RuntimeError(f"sin aristas internas visibles en {cid}")
        e = edges_state[ei]
        a, b = e[:, 0], e[:, 1]
        # Observación2D: posiciones proyectadas del sensor (NO profundidad, NO verdad3D).
        proj_path = BENCH / "projections" / f"{cid}.npz"
        pj = np.load(proj_path)
        xy_obs = pj["vertices_xy"].astype(np.float64)
        if xy_obs.shape != (basexy.shape[1], 2):
            raise RuntimeError(f"forma de proyección inesperada en {cid}: {xy_obs.shape}")
        obs_mid = 0.5 * (xy_obs[a] + xy_obs[b])
        base_mid = 0.5 * (basexy[vi, a] + basexy[vi, b])
        d = (obs_mid - base_mid).reshape(-1)
        # Efecto lineal en el punto medio: media de efectos de los dos extremos.
        Ef = 0.5 * (eff[vi][:, a, :] + eff[vi][:, b, :])  # K,E,2
        # Filas (E*2,K) orden dx_e0,dy_e0,dx_e1,... 
        Av = np.transpose(Ef, (1, 2, 0)).reshape(-1, K)
        rows.append(Av)
        dparts.append(d)
        views.append({
            "case_id": cid,
            "azimuth_deg": az,
            "reticle_npz": rel(rpath),
            "reticle_npz_sha256": reticle_manifest["views"][len(views)]["npz_sha256"] if False else sha(rpath),
            "projections_2d_npz": rel(proj_path),
            "projections_2d_npz_sha256": sha(proj_path),
            "internal_visible_edges_used": int(len(ei)),
            "equation_rows": int(Av.shape[0]),
        })
    A = np.vstack(rows)
    d = np.concatenate(dparts)
    return A, d, views


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT))
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    t3_path = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    bench_path = BENCH / "BENCHMARK_MANIFEST.json"
    obs_path = OBS / "OBSERVATION_MANIFEST.json"
    ret_path = RET / "RETICLE_MANIFEST.json"
    if sha(t3_path) != EXPECTED_T3 or sha(bench_path) != EXPECTED_BENCH or sha(obs_path) != EXPECTED_OBS:
        raise SystemExit("FUENTE_ALTERADA")
    basis = json.loads((EST_V1 / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
    arrays = np.load(EST_V1 / "morph_basis.npz")
    topology = np.load(BENCH / "topology.npz")
    reticle_manifest = json.loads(ret_path.read_text(encoding="utf-8"))
    K = len(basis["allowed_keys"])
    keys = basis["allowed_keys"]
    baseline = np.asarray([basis["baseline_original_values"][k] for k in keys], dtype=np.float64)
    azs = [int(a) for a in arrays["fit_azimuths_deg"]]
    states = list(reticle_manifest.get("views", []))
    state_ids = []
    for r in states:
        if r["state_id"] not in state_ids:
            state_ids.append(r["state_id"])
    expected_states = ["S00_base", "S01_cintura_ancha", "S02_caderas_llenas", "S03_piernas_llenas", "S04_torso_superior_reducido", "S05_global_compacto"]
    if state_ids != expected_states:
        raise SystemExit(f"ESTADOS_INESPERADOS {state_ids}")
    # Importar el objetivo B solo para diagnosticar fit; no usa verdad en evaluate.
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from trazo_objective_v2 import ObjectiveV2

    cases = []
    ident_cases = []
    for sid in state_ids:
        A, d, views = build_state_data(sid, basis, arrays, topology, reticle_manifest)
        sv = np.linalg.svd(A, compute_uv=False)
        rank_num = int(np.sum(sv > sv[0] * max(A.shape) * np.finfo(float).eps))
        cond = float(sv[0] / sv[-1]) if sv[-1] > 0 else float("inf")
        trialse = []
        chosen = None
        best_resid = None
        for lam in LAMBDA_GRID:
            Aa = np.vstack([A, np.sqrt(lam) * np.eye(K)])
            bb = np.concatenate([d, np.zeros(K)])
            sol = lsq_linear(Aa, bb, bounds=(-baseline, 1.0 - baseline), lsq_solver="exact", tol=1e-12, max_iter=300)
            x = np.clip(baseline + sol.x, 0.0, 1.0)
            resid = float(np.sqrt(np.mean((A @ (x - baseline) - d) ** 2)))
            rec = {"lambda": lam, "success": bool(sol.success), "status": int(sol.status), "message": str(sol.message), "nit": int(getattr(sol, "nit", -1)), "nfev": int(getattr(sol, "nfev", -1)), "cost": float(sol.cost), "optimality": float(sol.optimality), "residual_rms_px": resid, "max_abs_residual_px": float(np.max(np.abs(A @ (x - baseline) - d))), "x": [float(v) for v in x], "delta": [float(v) for v in x - baseline]}
            trialse.append(rec)
            if sol.success and resid <= RESIDUAL_TOL_PX and chosen is None:
                chosen = rec
                # seguir bajando lambda para tener la rejilla completa registrada
            if best_resid is None or resid < best_resid[0]:
                best_resid = (resid, rec)
        selection_status = "LAMBDA_DISCREPANCIA_OK" if chosen is not None else "NO_LAMBDA_CUMPLE"
        if chosen is None:
            chosen = best_resid[1]
        x = np.asarray(chosen["x"], dtype=np.float64)
        objective = ObjectiveV2(sid)
        ev = objective.evaluate(x)
        # No se lee verdad en la estimación; solo se llama a evaluate(x).
        case = {
            "state_id": sid,
            "status": "ESTIMADO" if chosen["success"] and chosen["residual_rms_px"] <= RESIDUAL_TOL_PX else "NO_IDENTIFICADO",
            "optimizer": {
                "method": "box-constrained ridge linear inverse on visible-reticle 2D correspondences",
                "success": bool(chosen["success"] and chosen["residual_rms_px"] <= RESIDUAL_TOL_PX),
                "message": chosen["message"],
                "nfev": len(trialse),
                "n_solves": len(trialse),
                "selected_lambda": float(chosen["lambda"]),
                "selection_rule": "largest lambda in grid with training residual RMS <=1.5e-4 px and solver success",
                "nit": chosen["nit"],
                "residual_rms_px": chosen["residual_rms_px"],
                "max_abs_residual_px": chosen["max_abs_residual_px"],
                "bounds": [0.0, 1.0],
                "raster_scale_optimization": "not used; linear inverse instead of raster optimizer",
            },
            "raster_scale_optimization": "no_aplica_arquitectura_inversa_lineal",
            "fit_azimuths_used_deg": azs,
            "keys": keys,
            "baseline_values": [float(v) for v in baseline],
            "estimated_values": [float(v) for v in x],
            "estimated_delta_vs_baseline": [float(v) for v in x - baseline],
            "fit_iou_per_view": ev["hard_iou8_per_view"],
            "fit_iou_mean": ev["hard_iou8_mean"],
            "fit_iou_min": ev["hard_iou8_min"],
            "fit_soft_dice_per_view": ev["soft_dice_per_view"],
            "fit_soft_dice_mean": ev["soft_dice_mean"],
            "inputs_used": {
                "reticle_internal_visible_edges": [v["reticle_npz"] for v in views],
                "observed_2d_projection_points": [v["projections_2d_npz"] for v in views],
                "views_used": views,
                "fit_views_only": True,
                "truth_parameters_read_by_solver": False,
                "truth_geometry_read_by_solver": False,
                "holdout_masks_read_by_solver": False,
                "depth_or_true3d_used_by_solver": False,
                "a1_semantic_landmarks_used_as_shape_term": False,
            },
        }
        cases.append(case)
        ident = {
            "state_id": sid,
            "equation_rows": int(A.shape[0]),
            "parameters": K,
            "numerical_rank": rank_num,
            "effective_directions_singular_gt_1": int(np.sum(sv > 1.0)),
            "singular_values": [float(v) for v in sv],
            "condition_number": cond,
            "verdict": "RANGO_NUMERICO_COMPLETO_PERO_MAL_CONDICIONADO" if cond > 1e5 else "RANGO_NUMERICO_COMPLETO",
            "regularization": "ridge + restricciones de caja; no se afirma unicidad de parámetros; se evalúa geometría",
            "lambda_grid": LAMBDA_GRID,
            "residual_tolerance_px": RESIDUAL_TOL_PX,
            "selection_status": selection_status,
            "selected_lambda": float(chosen["lambda"]),
            "trials": trialse,
            "elapsed_s_state": None,
        }
        ident_cases.append(ident)
        print("C_SOLVE", sid, "rows", A.shape[0], "rank", rank_num, "cond", round(cond, 2), "lambda", chosen["lambda"], "resid", chosen["residual_rms_px"], "select", selection_status, "fit_iou8", round(case["fit_iou_mean"], 8), "fit_soft", round(case["fit_soft_dice_mean"], 8), flush=True)
    elapsed = round(time.time() - t0, 2)
    # El timestamp no forma parte del digest determinista de cases.
    canonical = json.dumps(cases, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest()
    all_ok = all(c["status"] == "ESTIMADO" and c["optimizer"]["success"] and c["optimizer"]["residual_rms_px"] <= RESIDUAL_TOL_PX for c in cases)
    result = {
        "schema": "trazo.proportion_estimate.v2.reticle_inverse/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "basis_manifest_sha256": sha(EST_V1 / "BASIS_MANIFEST.json"),
        "estimator": {
            "name": "T2v2-C Reticle-anchored box-constrained ridge linear inverse",
            "architecture": "inverse linear system from visible internal reticle edge midpoints; no Powell, no×4 raster objective",
            "fit_views_per_state": 6,
            "parameters": K,
            "uses_objective_v2_for_fit_diagnostics_only": True,
            "sigma_note": "lambda elegido por discrepancia del residuo de entrenamiento; no se lee ninguna verdad en estimación",
        },
        "result": {"estimated": sum(1 for c in cases if c["status"] == "ESTIMADO"), "total": len(cases), "design_solved": bool(all_ok)},
        "deterministic_cases_sha256": digest,
        "elapsed_s": elapsed,
        "cases": cases,
    }
    (outdir / "ESTIMACIONES.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    design = {
        "schema": "trazo.estimator_v02.design_identification/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "method": "min ||Aδ-d||²+λ||δ||², x=base+δ∈[0,1]^12; A from edge midpoint2D displacements across fit views",
        "inputs_hashes": {"basis_manifest": sha(EST_V1 / "BASIS_MANIFEST.json"), "morph_basis_npz": sha(EST_V1 / "morph_basis.npz"), "reticle_manifest": sha(ret_path), "benchmark_manifest": sha(bench_path), "t3": sha(t3_path)},
        "residual_tolerance_px": RESIDUAL_TOL_PX,
        "lambda_grid": LAMBDA_GRID,
        "cases": ident_cases,
        "limits": ["No se afirma unicidad de parámetros: pares incr/decr casi opuestos son mal condicionados; la geometría y las vistas retenidas son el veredicto.", "C invierte correspondencias2D de retícula dadas por el sensor sintético A2 (incluye identidad de aristas visibles); la extracción/asociación desde vídeo real no está resuelta ni demostrada.", "A1 RTMW son landmarks de articulaciones con desplazamiento medio1.5–2.3px entre estados; no se usó como término de forma; sirven para pose/calidad en fases posteriores.", "No es capacidad de producto ni validación anatómica R1–R6/R7."],
    }
    (outdir / "DISENO_IDENTIFICACION.json").write_text(json.dumps(design, ensure_ascii=False, indent=2), encoding="utf-8")
    print("C_ESTIMATOR_DONE", json.dumps({"estimated": result["result"]["estimated"], "total": len(cases), "digest": digest, "elapsed_s": elapsed}, ensure_ascii=False), flush=True)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
