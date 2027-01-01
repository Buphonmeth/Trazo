#!/usr/bin/env python3
"""T2 v2 D — incertidumbre, calidad y abstención del estimador inverso C.

No modifica el estimador C ni sus salidas. Construye, por estado:
  - cobertura observacional (vistas/aristas);
  - identificabilidad por SVD: direcciones fuertes vs débiles;
  - proxy de error por parámetro SOLO sobre el subespacio observable;
  - estabilidad geométrica empírica LOVO (leave-one-fit-view-out);
  - tier y decisión ESTIMADO_CONFIANZA_ALTA/MEDIA o ABSTENER_*.

Luego ejecuta controles de degradación sobre una copia en memoria de las
observaciones. No usa la verdad para decidir. Los diagnósticos de error de
geometría no se usan en la decisión.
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
EST = ROOT / "docs/references/motor_proporciones/estimador_v02"
V1 = ROOT / "docs/references/motor_proporciones/estimador_v01"
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
OBS = ROOT / "docs/references/motor_proporciones/observaciones_v2"
RET = OBS / "internal_reticle"
LAMBDA_GRID = [10.0, 1.0, 0.1, 0.01, 0.001, 0.0001]
RESIDUAL_TOL_PX = 1.5e-4
MIN_VIEWS = 4
MIN_EDGES_PER_VIEW = 1000
MIN_TOTAL_EDGES = 4000
LOVO_MAX_GEOM_MM = 1.0
LOVO_MAX_PRED_PX = 0.10
WEAK_SIGMA_MAX = 1.0
WEAK_ENERGY_FLAG = 0.10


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


def build_parts(sid, keys, baseline, basexy, eff, azs, edges_state):
    parts = []
    for vi, az in enumerate(azs):
        cid = f"{sid}__az{az:03d}"
        r = np.load(RET / "data" / f"{cid}.npz")
        ei = r["internal_visible_edge_indices"].astype(np.int64)
        e = edges_state[ei]
        a, b = e[:, 0], e[:, 1]
        xy_obs = np.load(BENCH / "projections" / f"{cid}.npz")["vertices_xy"].astype(np.float64)
        obs_mid = 0.5 * (xy_obs[a] + xy_obs[b])
        base_mid = 0.5 * (basexy[vi, a] + basexy[vi, b])
        d = (obs_mid - base_mid).reshape(-1)
        Ef = 0.5 * (eff[vi][:, a, :] + eff[vi][:, b, :])
        Av = np.transpose(Ef, (1, 2, 0)).reshape(-1, len(keys))
        parts.append({"azimuth_deg": int(az), "case_id": cid, "A": Av, "d": d, "edge_count": int(len(ei)), "row_count": int(Av.shape[0])})
    return parts


def solve_parts(parts, baseline):
    K = len(baseline)
    if not parts:
        return None
    A = np.vstack([p["A"] for p in parts])
    d = np.concatenate([p["d"] for p in parts])
    trials = []
    chosen = None
    best = None
    for lam in LAMBDA_GRID:
        Aa = np.vstack([A, np.sqrt(lam) * np.eye(K)])
        bb = np.concatenate([d, np.zeros(K)])
        sol = lsq_linear(Aa, bb, bounds=(-baseline, 1.0 - baseline), lsq_solver="exact", tol=1e-12, max_iter=300)
        x = np.clip(baseline + sol.x, 0.0, 1.0)
        resid_vec = A @ (x - baseline) - d
        resid = float(np.sqrt(np.mean(resid_vec ** 2)))
        rec = {"lambda": lam, "success": bool(sol.success), "nit": int(getattr(sol, "nit", -1)), "residual_rms_px": resid, "max_abs_residual_px": float(np.max(np.abs(resid_vec))), "x": x, "resid_vec": resid_vec}
        trials.append({k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in rec.items() if k not in ("x", "resid_vec")})
        if sol.success and resid <= RESIDUAL_TOL_PX and chosen is None:
            chosen = rec
        if best is None or resid < best["residual_rms_px"]:
            best = rec
    selection_ok = chosen is not None
    if chosen is None:
        chosen = best
    chosen["selection_ok"] = selection_ok
    chosen["trials"] = trials
    return chosen


def decide(n_views, min_edges, total_edges, residual_rms, lovo_status, lovo_max_mm, lovo_pred_max):
    reasons = []
    if n_views < MIN_VIEWS:
        reasons.append(f"vistas_validas={n_views}<{MIN_VIEWS}")
    if min_edges < MIN_EDGES_PER_VIEW:
        reasons.append(f"aristas_min_vista={min_edges}<{MIN_EDGES_PER_VIEW}")
    if total_edges < MIN_TOTAL_EDGES:
        reasons.append(f"aristas_totales={total_edges}<{MIN_TOTAL_EDGES}")
    if reasons:
        return "ABSTENER_INSUFICIENTE_COBERTURA", "RECHAZADO", reasons
    if residual_rms is None or residual_rms > RESIDUAL_TOL_PX:
        return "ABSTENER_INCONSISTENCIA_RESIDUAL", "RECHAZADO", [f"residuo_rms_px={residual_rms}>tol={RESIDUAL_TOL_PX}"]
    if lovo_status == "EVALUABLE" and ((lovo_max_mm is not None and lovo_max_mm > LOVO_MAX_GEOM_MM) or (lovo_pred_max is not None and lovo_pred_max > LOVO_MAX_PRED_PX)):
        return "ABSTENER_INESTABLE", "RECHAZADO", [f"LOVO_max_mm={lovo_max_mm}> {LOVO_MAX_GEOM_MM} o pred_px={lovo_pred_max}>{LOVO_MAX_PRED_PX}"]
    if n_views >= 6 and min_edges >= MIN_EDGES_PER_VIEW and lovo_status == "EVALUABLE":
        return "ESTIMADO_CONFIANZA_ALTA", "A_ALTA", []
    return "ESTIMADO_CONFIANZA_MEDIA", "B_MEDIA", ["cobertura_parcial_o_LOVO_no_evaluable_por_<6_vistas"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(EST))
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    est = json.loads((EST / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    design = json.loads((EST / "DISENO_IDENTIFICACION.json").read_text(encoding="utf-8"))
    basis = json.loads((V1 / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
    arrays = np.load(V1 / "morph_basis.npz")
    keys = basis["allowed_keys"]
    baseline = np.asarray([basis["baseline_original_values"][k] for k in keys], dtype=np.float64)
    basexy = arrays["fit_xy_base"].astype(np.float64)
    eff = arrays["fit_xy_effect"].astype(np.float64)
    ew = arrays["effects_world_xyz"].astype(np.float64)
    bw = arrays["baseline_world_xyz"].astype(np.float64)
    azs = [int(a) for a in arrays["fit_azimuths_deg"]]
    topo = np.load(BENCH / "topology.npz")
    by = {c["state_id"]: c for c in est["cases"]}
    states = ["S00_base", "S01_cintura_ancha", "S02_caderas_llenas", "S03_piernas_llenas", "S04_torso_superior_reducido", "S05_global_compacto"]
    uncertainty_cases = []
    all_parts = {}
    for sid in states:
        c = by[sid]
        full_x = np.asarray(c["estimated_values"], dtype=np.float64)
        parts = build_parts(sid, keys, baseline, basexy, eff, azs, topo[f"edges__{sid}"].astype(np.int32))
        all_parts[sid] = parts
        A = np.vstack([p["A"] for p in parts])
        d = np.concatenate([p["d"] for p in parts])
        _, S, Vt = np.linalg.svd(A, full_matrices=False)
        weak = S <= WEAK_SIGMA_MAX
        strong = ~weak
        resid_rms = float(c["optimizer"]["residual_rms_px"])
        sigma_used = max(resid_rms, 1e-6)
        params = []
        for k, key in enumerate(keys):
            weak_energy = float(np.sum(Vt[weak, k] ** 2))
            se = float(sigma_used * np.sqrt(np.sum((Vt[strong, k] ** 2) / (S[strong] ** 2))))
            if weak_energy > WEAK_ENERGY_FLAG:
                ident = "NO_IDENTIFICABLE_INDIVIDUALMENTE"
                interval = None
            else:
                ident = "OBSERVABLE_ESTABLE"
                interval = [float(max(0.0, full_x[k] - 1.96 * se)), float(min(1.0, full_x[k] + 1.96 * se))]
            params.append({"key": key, "index": k, "estimated_value": float(full_x[k]), "delta_vs_baseline": float(full_x[k] - baseline[k]), "weak_energy_fraction": weak_energy, "identifiability_label": ident, "se_observable_proxy": se, "interval_observable_approx95": interval})
        # LOVO: dejar una vista fit fuera, reajustar con las otras5 y comprobar estabilidad.
        lovo_rows = []
        lovo_xs = []
        for left in range(len(parts)):
            sub = [p for j, p in enumerate(parts) if j != left]
            sol = solve_parts(sub, baseline)
            xl = sol["x"]
            lovo_xs.append(xl)
            dwor = np.tensordot(xl - full_x, ew, axes=(0, 0))  # N,3 mm? world units -> *1000
            dmm = np.linalg.norm(dwor, axis=1) * 1000.0
            rv = parts[left]["A"] @ (xl - baseline) - parts[left]["d"]
            lovo_rows.append({"left_out_view": parts[left]["case_id"], "left_out_azimuth_deg": parts[left]["azimuth_deg"], "selected_lambda": sol["lambda"], "selection_ok": bool(sol["selection_ok"]), "fit_residual_without_view_rms_px": sol["residual_rms_px"], "prediction_error_on_left_out_view_rms_px": float(np.sqrt(np.mean(rv * rv))), "prediction_error_on_left_out_view_max_px": float(np.max(np.abs(rv))), "geometry_max_deviation_vs_full_mm": float(dmm.max()), "geometry_mean_deviation_vs_full_mm": float(dmm.mean())})
        lovo_status = "EVALUABLE"
        lovo_max_mm = max(r["geometry_max_deviation_vs_full_mm"] for r in lovo_rows) if lovo_rows else None
        lovo_pred_max = max(r["prediction_error_on_left_out_view_max_px"] for r in lovo_rows) if lovo_rows else None
        lovo_xs_arr = np.asarray(lovo_xs) if lovo_xs else np.zeros((0, len(keys)))
        for k, prm in enumerate(params):
            if len(lovo_xs_arr):
                prm["lovo_empirical_range"] = [float(lovo_xs_arr[:, k].min()), float(lovo_xs_arr[:, k].max())]
                prm["lovo_empirical_half_range"] = float((lovo_xs_arr[:, k].max() - lovo_xs_arr[:, k].min()) / 2.0)
            else:
                prm["lovo_empirical_range"] = None
                prm["lovo_empirical_half_range"] = None
        edges = [p["edge_count"] for p in parts]
        nviews = len(parts)
        total_edges = int(sum(edges))
        min_edges = int(min(edges))
        status, tier, reasons = decide(nviews, min_edges, total_edges, resid_rms, lovo_status, lovo_max_mm, lovo_pred_max)
        obs = {
            "state_id": sid,
            "status": status,
            "quality_tier": tier,
            "decision_reasons": reasons,
            "coverage": {"fit_views_used": nviews, "edges_per_view": edges, "edges_min": min_edges, "edges_total": total_edges, "edges_mean": float(np.mean(edges)), "min_edges_required": MIN_EDGES_PER_VIEW, "min_views_required": MIN_VIEWS, "min_total_required": MIN_TOTAL_EDGES},
            "fit": {"selected_lambda": c["optimizer"]["selected_lambda"], "residual_rms_px": resid_rms, "residual_tolerance_px": RESIDUAL_TOL_PX, "condition_number": design["cases"][states.index(sid)]["condition_number"], "numerical_rank": design["cases"][states.index(sid)]["numerical_rank"], "effective_strong_directions": int(np.sum(strong)), "weak_singular_values": [float(v) for v in S[weak]], "strong_singular_values": [float(v) for v in S[strong]]},
            "parameter_uncertainty": {"proxy_sigma_used_px": sigma_used, "proxy_note": "SE linealizado solo sobre direcciones singulares>1; no incluye sistemático/modelo/sensor. Si weak_energy_fraction>0.10 no se publica intervalo individual: parámetro no identificable por este sensor.", "parameters": params},
            "lovo": {"status": lovo_status, "folds": len(lovo_rows), "max_geometry_deviation_mm": lovo_max_mm, "max_prediction_error_on_left_out_view_px": lovo_pred_max, "threshold_max_geometry_mm": LOVO_MAX_GEOM_MM, "threshold_max_prediction_px": LOVO_MAX_PRED_PX, "rows": lovo_rows},
            "geometry_uncertainty_proxy_mm": lovo_max_mm,
            "confidence_note": "La confianza alta/media es categórica y condicional al banco sintético y a correspondencias A2; no es probabilidad calibrada.",
        }
        uncertainty_cases.append(obs)
        print("D_STATE", sid, status, tier, "lovo_max_mm", round(lovo_max_mm, 8), "lovo_pred_max_px", round(lovo_pred_max, 8), "weak", int(weak.sum()), flush=True)
    # -------- Estrés de abstención: S02 como estado representativo (caso difícil original) --------
    stress_sid = "S02_caderas_llenas"
    base_parts = all_parts[stress_sid]
    rng = np.random.default_rng(20261223)
    # ruido gaussiano determinista sigma2px por coordenada
    noise_parts = []
    for p in base_parts:
        q = {"azimuth_deg": p["azimuth_deg"], "case_id": p["case_id"], "A": p["A"], "d": p["d"] + rng.normal(0.0, 2.0, size=p["d"].shape), "edge_count": p["edge_count"], "row_count": p["row_count"]}
        noise_parts.append(q)
    # 5% de filas outlier ±20px
    outlier_parts = []
    for p in base_parts:
        dnew = p["d"].copy()
        sel = rng.random(len(dnew)) < 0.05
        signs = rng.choice([-1.0, 1.0], size=int(sel.sum()))
        dnew[sel] += 20.0 * signs
        outlier_parts.append({"azimuth_deg": p["azimuth_deg"], "case_id": p["case_id"], "A": p["A"], "d": dnew, "edge_count": p["edge_count"], "row_count": p["row_count"]})
    # Una vista desplazada (+10,+10) px en todos sus puntos medios.
    shift_parts = [dict(p) for p in base_parts]
    shift_idx = 2  # az120
    dd = shift_parts[shift_idx]["d"].copy()
    dd[0::2] += 10.0
    dd[1::2] += 10.0
    shift_parts[shift_idx] = {**shift_parts[shift_idx], "d": dd}

    def stress_case(name, parts, expected_class):
        nv = len(parts)
        if nv < MIN_VIEWS:
            sol = None
            resid = None
            sel_ok = None
            x = None
            trials = None
            edges = [p["edge_count"] for p in parts]
            min_e = min(edges) if edges else 0
            total = sum(edges)
        else:
            sol = solve_parts(parts, baseline)
            resid = sol["residual_rms_px"]
            sel_ok = bool(sol["selection_ok"])
            x = sol["x"]
            trials = sol["trials"]
            edges = [p["edge_count"] for p in parts]
            min_e = min(edges)
            total = sum(edges)
        status, tier, reasons = decide(nv, min_e, total, resid, "NO_EVALUABLE_EN_ESTRES", None, None)
        row = {"case_id": name, "state_id": stress_sid, "expected_class": expected_class, "status": status, "quality_tier": tier, "decision_reasons": reasons, "n_views": nv, "edges_per_view": edges, "edges_total": total, "selected_lambda": sol["lambda"] if sol else None, "selection_ok": sel_ok, "residual_rms_px": resid, "max_abs_residual_px": sol["max_abs_residual_px"] if sol else None, "estimated_values_emitted_for_audit_only": [float(v) for v in x] if x is not None else None, "not_promoted": status.startswith("ABSTENER"), "pass_expected_behavior": bool((status.startswith("ABSTENER_INSUFICIENTE_COBERTURA") if expected_class == "ABSTENER_INSUFICIENTE_COBERTURA" else status.startswith("ABSTENER_INCONSISTENCIA_RESIDUAL") if expected_class == "ABSTENER_INCONSISTENCIA_RESIDUAL" else status == expected_class))}
        print("D_STRESS", name, status, "resid", resid, "pass", row["pass_expected_behavior"], flush=True)
        return row

    stress_rows = []
    stress_rows.append(stress_case("sin_observacion_vistas0", [], "ABSTENER_INSUFICIENTE_COBERTURA"))
    stress_rows.append(stress_case("solo_dos_vistas_0_60", base_parts[:2], "ABSTENER_INSUFICIENTE_COBERTURA"))
    stress_rows.append(stress_case("solo_tres_vistas_0_60_120", base_parts[:3], "ABSTENER_INSUFICIENTE_COBERTURA"))
    stress_rows.append(stress_case("ruido_gaussiano_sigma2px", noise_parts, "ABSTENER_INCONSISTENCIA_RESIDUAL"))
    stress_rows.append(stress_case("outliers_5pct_pm20px", outlier_parts, "ABSTENER_INCONSISTENCIA_RESIDUAL"))
    stress_rows.append(stress_case("una_vista_desplazada_10px", shift_parts, "ABSTENER_INCONSISTENCIA_RESIDUAL"))
    stress_rows.append(stress_case("control_cuatro_vistas_sanas_0_60_120_180", base_parts[:4], "ESTIMADO_CONFIANZA_MEDIA"))

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    inc = {"schema": "trazo.estimator_v02.uncertainty/1", "generated_at_utc": now, "method": "coverage + SVD identifiability + strong-subspace SE proxy + leave-one-fit-view-out geometry stability + abstention policy", "thresholds": {"min_views": MIN_VIEWS, "min_edges_per_view": MIN_EDGES_PER_VIEW, "min_total_edges": MIN_TOTAL_EDGES, "residual_tol_px": RESIDUAL_TOL_PX, "weak_sigma_max": WEAK_SIGMA_MAX, "weak_energy_flag": WEAK_ENERGY_FLAG, "lovo_max_geom_mm": LOVO_MAX_GEOM_MM, "lovo_max_pred_px": LOVO_MAX_PRED_PX}, "cases": uncertainty_cases, "elapsed_s": round(time.time() - t0, 2)}
    (outdir / "INCERTIDUMBRE_D.json").write_text(json.dumps(inc, ensure_ascii=False, indent=2), encoding="utf-8")
    stress = {"schema": "trazo.estimator_v02.stress_abstention/1", "generated_at_utc": now, "state_for_stress": stress_sid, "seed": 20261223, "thresholds": inc["thresholds"], "cases": stress_rows, "passed": sum(1 for r in stress_rows if r["pass_expected_behavior"]), "total": len(stress_rows), "note": "Decisiones de la capa D solo con cobertura/residuo; la verdad no se lee ni decide. La lista estimated_values_emitted_for_audit_only existe solo para diagnóstico del estrés."}
    (outdir / "ESTRES_ABSTENCION_D.json").write_text(json.dumps(stress, ensure_ascii=False, indent=2), encoding="utf-8")
    print("D_DONE", json.dumps({"cases": len(uncertainty_cases), "stress_passed": stress["passed"], "stress_total": stress["total"], "elapsed_s": round(time.time() - t0, 2)}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
