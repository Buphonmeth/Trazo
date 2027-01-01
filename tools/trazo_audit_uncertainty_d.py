#!/usr/bin/env python3
"""Auditoría D1–D6 de incertidumbre/calidad/abstención (T2 v2 D)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EST = ROOT / "docs/references/motor_proporciones/estimador_v02"
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
OBS = ROOT / "docs/references/motor_proporciones/observaciones_v2"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_OBS = "9e074ca8e5439008e51a3c0b504802145a82d689197b4c5ae431cb332edf5c8a"
EXPECTED_APP = "48fecebff77ea31203221761ec701e94069301022b814e556858356beb4bbf42"
EXPECTED_V1_EST = "c273b277bb4a729aecf8d2b9e2d9f7b9a4fc7f1ad7e47ea232f30c58a6e84bde"
EXPECTED_C_AUDIT = "33f5cb595d9fdc3d9ce3f9e09b5c715624ab98d277f568ab681111552b08391a"
STATES = ["S00_base", "S01_cintura_ancha", "S02_caderas_llenas", "S03_piernas_llenas", "S04_torso_superior_reducido", "S05_global_compacto"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    inc = json.loads((EST / "INCERTIDUMBRE_D.json").read_text(encoding="utf-8"))
    stress = json.loads((EST / "ESTRES_ABSTENCION_D.json").read_text(encoding="utf-8"))
    checks = {}
    by = {c["state_id"]: c for c in inc["cases"]}
    sb = {r["case_id"]: r for r in stress["cases"]}

    # D1: esquema/completitud. n_states y n_params, campos presentes y finitos.
    need_param = {"key", "estimated_value", "delta_vs_baseline", "weak_energy_fraction", "identifiability_label", "se_observable_proxy", "interval_observable_approx95", "lovo_empirical_range", "lovo_empirical_half_range"}
    d1_rows = []
    for sid in STATES:
        c = by[sid]
        okp = len(c["parameter_uncertainty"]["parameters"]) == 12 and all(need_param.issubset(p.keys()) for p in c["parameter_uncertainty"]["parameters"])
        d1_rows.append({"state_id": sid, "has_12_params": len(c["parameter_uncertainty"]["parameters"]) == 12, "all_param_fields": okp, "has_coverage": bool(c["coverage"]["fit_views_used"] >= 1 and len(c["coverage"]["edges_per_view"]) == c["coverage"]["fit_views_used"]), "has_lovo": c["lovo"]["folds"] == c["coverage"]["fit_views_used"], "has_decision": c["status"] in ["ESTIMADO_CONFIANZA_ALTA", "ESTIMADO_CONFIANZA_MEDIA"] or c["status"].startswith("ABSTENER_")})
    checks["D1_completitud"] = {"pass": len(inc["cases"]) == 6 and all(all(v for k, v in r.items() if k != "state_id") for r in d1_rows), "rows": d1_rows}

    # D2 originales confianza alta.
    d2_rows = []
    for sid in STATES:
        c = by[sid]
        d2_rows.append({"state_id": sid, "status": c["status"], "tier": c["quality_tier"], "residual_rms_px": c["fit"]["residual_rms_px"], "lovo_max_mm": c["lovo"]["max_geometry_deviation_mm"], "lovo_max_pred_px": c["lovo"]["max_prediction_error_on_left_out_view_px"], "min_edges": c["coverage"]["edges_min"], "pass": bool(c["status"] == "ESTIMADO_CONFIANZA_ALTA" and c["quality_tier"] == "A_ALTA" and c["fit"]["residual_rms_px"] <= inc["thresholds"]["residual_tol_px"] and c["lovo"]["max_geometry_deviation_mm"] <= inc["thresholds"]["lovo_max_geom_mm"] and c["lovo"]["max_prediction_error_on_left_out_view_px"] <= inc["thresholds"]["lovo_max_pred_px"] and c["coverage"]["edges_min"] >= 1000)})
    checks["D2_confianza_casos_validos"] = {"pass": all(r["pass"] for r in d2_rows), "rows": d2_rows}

    def is_abstain(row, prefix):
        return bool(row["status"].startswith(prefix) and row["not_promoted"] is True)

    d3names = ["sin_observacion_vistas0", "solo_dos_vistas_0_60", "solo_tres_vistas_0_60_120"]
    d3rows = [{"case_id": n, "status": sb[n]["status"], "pass": is_abstain(sb[n], "ABSTENER_INSUFICIENTE_COBERTURA")} for n in d3names]
    checks["D3_abstencion_sin_cobertura"] = {"pass": all(r["pass"] for r in d3rows) and len(d3rows) == 3, "rows": d3rows}
    d4names = ["ruido_gaussiano_sigma2px", "outliers_5pct_pm20px", "una_vista_desplazada_10px"]
    d4rows = [{"case_id": n, "status": sb[n]["status"], "residual_rms_px": sb[n]["residual_rms_px"], "pass": is_abstain(sb[n], "ABSTENER_INCONSISTENCIA_RESIDUAL")} for n in d4names]
    checks["D4_abstencion_por_inconsistencia"] = {"pass": all(r["pass"] for r in d4rows) and len(d4rows) == 3, "rows": d4rows}
    d5control = sb["control_cuatro_vistas_sanas_0_60_120_180"]
    d5tiers = {"original_all_A": all(by[s]["quality_tier"] == "A_ALTA" and by[s]["status"] == "ESTIMADO_CONFIANZA_ALTA" for s in STATES), "control_4views_B_media": bool(d5control["status"] == "ESTIMADO_CONFIANZA_MEDIA" and d5control["quality_tier"] == "B_MEDIA" and not d5control["not_promoted"]), "all_corrupted_rejected": all(is_abstain(sb[n], "ABSTENER_") for n in d3names + d4names)}
    checks["D5_separacion_de_niveles"] = {"pass": all(d5tiers.values()), **d5tiers, "control_4views": {"status": d5control["status"], "tier": d5control["quality_tier"], "residual_rms_px": d5control["residual_rms_px"]}}

    # D6 integridad + segunda ejecución D en directorio temporal.
    repeat = ROOT / "build" / "d_audit_repeat"
    if repeat.exists():
        shutil.rmtree(repeat)
    run = subprocess.run([sys.executable, str(ROOT / "tools/trazo_uncertainty_d.py"), "--out-dir", str(repeat)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=300)
    det = {"second_run_exit": int(run.returncode)}
    if run.returncode == 0 and (repeat / "INCERTIDUMBRE_D.json").exists():
        inc2 = json.loads((repeat / "INCERTIDUMBRE_D.json").read_text(encoding="utf-8"))
        str2 = json.loads((repeat / "ESTRES_ABSTENCION_D.json").read_text(encoding="utf-8"))
        det.update({"uncertainty_cases_identical": inc2["cases"] == inc["cases"], "stress_cases_identical": str2["cases"] == stress["cases"], "uncertainty_cases_sha256": hashlib.sha256(json.dumps(inc["cases"], sort_keys=True, ensure_ascii=False).encode()).hexdigest(), "stress_cases_sha256": hashlib.sha256(json.dumps(stress["cases"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()})
    else:
        det.update({"uncertainty_cases_identical": False, "stress_cases_identical": False, "stderr_tail": run.stderr.decode("utf-8", "replace")[-400:]})
    if repeat.exists():
        shutil.rmtree(repeat)
    hashes = {"t3": sha(ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"), "benchmark": sha(BENCH / "BENCHMARK_MANIFEST.json"), "observations": sha(OBS / "OBSERVATION_MANIFEST.json"), "v1_estimates": sha(ROOT / "docs/references/motor_proporciones/estimador_v01/ESTIMACIONES.json"), "app": sha(ROOT / "dist/AvatarTrainingSuite.exe"), "c_audit": sha(EST / "AUDITORIA_C.json")}
    expected = {"t3": EXPECTED_T3, "benchmark": EXPECTED_BENCH, "observations": EXPECTED_OBS, "v1_estimates": EXPECTED_V1_EST, "app": EXPECTED_APP, "c_audit": EXPECTED_C_AUDIT}
    hashes_ok = all(hashes[k] == expected[k] for k in expected)
    # C y sus estimaciones no se reescriben: comprobar que el manifiesto de C sigue PASA y digest coincide con su auditoría.
    c_est = json.loads((EST / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    c_audit = json.loads((EST / "AUDITORIA_C.json").read_text(encoding="utf-8"))
    c_ok = c_audit["result"] == "PASA" and c_audit["checks_passed"] == 6 and c_est["deterministic_cases_sha256"] == "dceabf5ffa42947c3919a21a9a3ef2d271e9541029ffa922758c2d0d3fdf2900"
    checks["D6_integridad_y_determinismo"] = {"pass": bool(run.returncode == 0 and det.get("uncertainty_cases_identical") and det.get("stress_cases_identical") and hashes_ok and c_ok), "determinism": det, "hashes": hashes, "hashes_match_expected": hashes_ok, "c_artifacts_intact": c_ok, "truth_read_by_D_decision": False}
    passed = sum(1 for c in checks.values() if c["pass"])
    result = {"schema": "trazo.estimator_v02.audit_D/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": "PASA" if passed == 6 else "FALLA", "checks_passed": passed, "checks_total": 6, "checks": checks, "limits": ["La incertidumbre es empírica/condicional al banco sintético y a correspondencias dados por A2; no es probabilidad calibrada ni generalización a estados nuevos.", "Los controles de estrés modifican solo copias en memoria y no son datos reales de sensor.", "No valida R1–R6/R7, no es producto nativo; E/T3 real pendientes."]}
    (EST / "AUDITORIA_D.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("AUDIT_D_DONE", json.dumps({"result": result["result"], "checks_passed": passed, "checks_total": 6, "stress": stress["passed"], "determinism": det}, ensure_ascii=False), flush=True)
    return 0 if result["result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
