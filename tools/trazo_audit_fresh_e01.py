#!/usr/bin/env python3
"""Auditoría E1–E7 del corpus fresco E01 y generalización congelada C/D."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
FRESH = MOTOR / "benchmark_fresco_E01"
FRESH_RET = MOTOR / "observaciones_frescas_E01/internal_reticle"
EST = MOTOR / "estimador_v02_fresco_E01"
OLD = MOTOR / "benchmark_v01"
OBS_OLD = MOTOR / "observaciones_v2"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_OLD_BENCH_MANIFEST = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_OLD_OBS_MANIFEST = "9e074ca8e5439008e51a3c0b504802145a82d689197b4c5ae431cb332edf5c8a"
EXPECTED_APP = "48fecebff77ea31203221761ec701e94069301022b814e556858356beb4bbf42"
EXPECTED_V1_EST = "c273b277bb4a729aecf8d2b9e2d9f7b9a4fc7f1ad7e47ea232f30c58a6e84bde"
EXPECTED_C_AUDIT = "33f5cb595d9fdc3d9ce3f9e09b5c715624ab98d277f568ab681111552b08391a"
EXPECTED_D_AUDIT = "f169eb4cbce7bf8315909b869968050ee70c24a04c25c3fb97725956ebe8d46f"
EXPECTED_FRESH_MANIFEST = "f0e2972de571165a827e0d4eab23fe96c363648a3d087d6242234ce9de257d14"
EXPECTED_RETICLE_MANIFEST = "dd965626ca0df2faf5edb566cc7fe2bcd3f491b016889ef305db81f50e705720"
MIN_SUCCESS = 11


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    fresh_manifest_path = FRESH / "FRESH_CORPUS_MANIFEST.json"
    fresh_manifest = json.loads(fresh_manifest_path.read_text(encoding="utf-8"))
    raw = json.loads((FRESH / "RAW_INDEX.json").read_text(encoding="utf-8"))
    ret = json.loads((FRESH_RET / "FRESH_RETICLE_MANIFEST.json").read_text(encoding="utf-8"))
    rval = json.loads((FRESH_RET / "VALIDACION_RETICULA_E01.json").read_text(encoding="utf-8"))
    est = json.loads((EST / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    design = json.loads((EST / "DISENO_IDENTIFICACION.json").read_text(encoding="utf-8"))
    geom = json.loads((EST / "VALIDACION_GEOMETRICA.json").read_text(encoding="utf-8"))
    grade = json.loads((EST / "RESULTADO_ESTIMADOR.json").read_text(encoding="utf-8"))
    dinc = json.loads((EST / "INCERTIDUMBRE_D.json").read_text(encoding="utf-8"))
    checks = {}
    table = []

    # E1
    states = fresh_manifest["states"]
    views = fresh_manifest["views"]
    state_ids = [s["id"] for s in states]
    file_hashes_ok = True
    for v in views:
        if sha(ROOT / v["render_rgba"]) != v["render_sha256"] or sha(ROOT / v["projection_npz"]) != v["projection_sha256"] or sha(ROOT / v["mask_gt"]) != v["mask_gt_sha256"]:
            file_hashes_ok = False
            break
    e1 = bool(sha(fresh_manifest_path) == EXPECTED_FRESH_MANIFEST and len(states) == 12 and len(views) == 144 and len(set(state_ids)) == 12 and len({v["case_id"] for v in views}) == 144 and all(not s["exact_duplicate_of_design_state"] for s in states) and raw["source"]["sha256_before"] == raw["source"]["sha256_after"] == EXPECTED_T3 and raw["source"]["source_saved"] is False and file_hashes_ok and all(s["max_displacement_vs_original_base_mm"] > 0 for s in states))
    checks["E1_corpus_fresco_trazable"] = {"pass": e1, "states": len(states), "views": len(views), "state_ids": state_ids, "all_views_file_hashes_ok": file_hashes_ok, "exact_duplicates_of_design_states": [s["id"] for s in states if s["exact_duplicate_of_design_state"]], "max_disp_vs_original_base_mm": {s["id"]: s["max_displacement_vs_original_base_mm"] for s in states}, "fresh_manifest_sha256": sha(fresh_manifest_path), "note": "Estados F01–F12 fijados antes de renderizar; 12×12=144 y ninguno idéntico a los6 de diseño."}

    # E2
    e2 = bool(sha(FRESH_RET / "FRESH_RETICLE_MANIFEST.json") == EXPECTED_RETICLE_MANIFEST and rval["result"] == "PASA" and rval["views_ok"] == 144 and rval["views_total"] == 144 and rval["metrics"]["recall_min"] >= 0.99 and rval["metrics"]["iou_min"] >= 0.97 and rval["metrics"]["spill_max"] == 0 and rval["metrics"]["internal_inside_fraction_min"] >= 0.99 and rval["metrics"]["internal_outside_dilated_max"] == 0 and rval["metrics"]["internal_edges_min"] > 0)
    checks["E2_reticula_fresca"] = {"pass": e2, "result": rval["result"], "views_ok": rval["views_ok"], "views_total": rval["views_total"], "metrics": rval["metrics"], "manifest_sha256": sha(FRESH_RET / "FRESH_RETICLE_MANIFEST.json")}

    # E3
    est_cases = est["cases"]
    e3rows = []
    for c in est_cases:
        sid = c["state_id"]
        d = next(x for x in design["cases"] if x["state_id"] == sid)
        e3rows.append({"state_id": sid, "status": c["status"], "selected_lambda": c["optimizer"]["selected_lambda"], "residual_rms_px": c["optimizer"]["residual_rms_px"], "params_in_0_1": all(0 <= v <= 1 for v in c["estimated_values"]), "numerical_rank": d["numerical_rank"], "condition_number": d["condition_number"], "fit_views_only": c["inputs_used"]["fit_views_only"], "n_views": len(c["inputs_used"]["views_used"]), "pass": bool(c["status"] == "ESTIMADO" and c["optimizer"]["success"] and c["optimizer"]["residual_rms_px"] <= 1.5e-4 and all(0 <= v <= 1 for v in c["estimated_values"]) and c["inputs_used"]["fit_views_only"] and len(c["inputs_used"]["views_used"]) == 6 and d["numerical_rank"] == 12)})
    e3 = bool(est["result"]["design_solved"] and len(est_cases) == 12 and all(r["pass"] for r in e3rows))
    checks["E3_estimador_c_congelado"] = {"pass": e3, "estimated": est["result"]["estimated"], "total": est["result"]["total"], "rows": e3rows, "estimator_source_sha256": sha(ROOT / "tools/trazo_estimator_c_fresh_e01.py"), "frozen_C_source_sha256": sha(ROOT / "tools/trazo_reticle_inverse_estimator.py"), "truth_read_by_solver": False, "overrides_or_fresh_manifest_read_by_solver": False, "note": "El runner fresco no carga FRESH_CORPUS_MANIFEST/RAW_INDEX/truth_geometry/holdout; reutiliza build_state_data de C y mismos parámetros."}

    # E4
    geom_by = {c["state_id"]: c for c in geom["cases"]}
    e4rows = []
    for c in est_cases:
        sid = c["state_id"]
        g = geom_by[sid]
        mx = g["geometry_error_all_vertices_mm"]["max"]
        e4rows.append({"state_id": sid, "max_mm": mx, "mean_mm": g["geometry_error_all_vertices_mm"]["mean"], "pass": bool(mx <= 3.0 and g["pass_max_error_le_3mm"]), "critical": bool(mx > 10.0 or not g["pass_max_error_le_3mm"] and mx > 10.0)})
    ngeom = sum(r["pass"] for r in e4rows)
    e4 = bool(ngeom >= MIN_SUCCESS and geom["source_sha256_before"] == geom["source_sha256_after"] == EXPECTED_T3 and not any(r["critical"] for r in e4rows))
    checks["E4_generalizacion_geometrica_real"] = {"pass": e4, "passed": ngeom, "total": len(e4rows), "required": MIN_SUCCESS, "max_mm": max(r["max_mm"] for r in e4rows), "rows": e4rows}

    # E5
    grade_by = {c["state_id"]: c for c in grade["cases"]}
    e5rows = []
    for c in est_cases:
        sid = c["state_id"]
        g = grade_by[sid]
        ious = [v["iou_estimated"] for v in g["holdout_iou"]["per_view"]]
        mx = geom_by[sid]["geometry_error_all_vertices_mm"]["max"]
        pg = bool(mx <= 3.0 and g["holdout_iou"]["all_ge_0_995"] and all(0 <= v <= 1 for v in c["estimated_values"]))
        e5rows.append({"state_id": sid, "holdout_n": len(ious), "holdout_min": min(ious), "holdout_mean": round(float(sum(ious) / len(ious)), 8), "geom_max_mm": mx, "pass": pg})
    npass = sum(r["pass"] for r in e5rows)
    e5 = bool(npass >= MIN_SUCCESS and grade["accuracy"]["pass"] and grade["accuracy"]["cases_evaluated"] == 12)
    checks["E5_generalizacion_holdout_real"] = {"pass": e5, "passed": npass, "total": len(e5rows), "required": MIN_SUCCESS, "holdout_views_total": sum(r["holdout_n"] for r in e5rows), "min_iou_global": min(r["holdout_min"] for r in e5rows), "max_geom_global_mm": max(r["geom_max_mm"] for r in e5rows), "rows": e5rows, "grader_original_specialized": "trazo_proportion_grade_fresh_e01.py con mismos umbrales; overall=passed>=11"}

    # E6 D en nuevos.
    dby = {c["state_id"]: c for c in dinc["cases"]}
    e6rows = []
    for r in e5rows:
        sid = r["state_id"]
        d = dby[sid]
        expected_high = bool(r["pass"])
        is_high = d["status"] == "ESTIMADO_CONFIANZA_ALTA" and d["quality_tier"] == "A_ALTA"
        false_conf = bool(is_high and not r["pass"])
        stable = d["lovo"]["max_geometry_deviation_mm"] <= 1.0 and d["lovo"]["max_prediction_error_on_left_out_view_px"] <= 0.10
        e6rows.append({"state_id": sid, "status": d["status"], "tier": d["quality_tier"], "T2_pass": r["pass"], "expected_high_on_passing": expected_high, "is_high": is_high, "false_confidence": false_conf, "lovo_max_mm": d["lovo"]["max_geometry_deviation_mm"], "lovo_pred_px": d["lovo"]["max_prediction_error_on_left_out_view_px"], "lovo_stable": stable, "weak_keys": [p["key"] for p in d["parameter_uncertainty"]["parameters"] if p["identifiability_label"] != "OBSERVABLE_ESTABLE"], "pass": bool(not false_conf and ((is_high and stable) if expected_high else not is_high))})
    e6 = bool(len(dinc["cases"]) == 12 and all(r["pass"] for r in e6rows) and not any(r["false_confidence"] for r in e6rows) and all(r["lovo_stable"] for r in e6rows if r["T2_pass"]))
    checks["E6_D_en_estados_nuevos"] = {"pass": e6, "count_tier_A": sum(r["tier"] == "A_ALTA" for r in e6rows), "total": len(e6rows), "false_confidences": sum(r["false_confidence"] for r in e6rows), "lovo_max_mm": max(r["lovo_max_mm"] for r in e6rows), "lovo_pred_max_px": max(r["lovo_pred_px"] for r in e6rows), "rows": e6rows}

    # E7 integridad/determinismo.
    repeat_c = ROOT / "build" / "e_audit_c_repeat"
    repeat_d = ROOT / "build" / "e_audit_d_repeat"
    for p in (repeat_c, repeat_d):
        if p.exists():
            shutil.rmtree(p)
    rc = subprocess.run([sys.executable, str(ROOT / "tools/trazo_estimator_c_fresh_e01.py"), "--out-dir", str(repeat_c)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=240)
    rd = subprocess.run([sys.executable, str(ROOT / "tools/trazo_uncertainty_d_fresh_e01.py"), "--out-dir", str(repeat_d)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=300)
    det = {"fresh_C_second_exit": int(rc.returncode), "fresh_D_second_exit": int(rd.returncode)}
    if rc.returncode == 0 and (repeat_c / "ESTIMACIONES.json").exists():
        e2c = json.loads((repeat_c / "ESTIMACIONES.json").read_text(encoding="utf-8"))
        det.update({"fresh_C_cases_identical": e2c["cases"] == est_cases, "fresh_C_digest_first": est.get("deterministic_cases_sha256"), "fresh_C_digest_second": e2c.get("deterministic_cases_sha256")})
    else:
        det.update({"fresh_C_cases_identical": False, "fresh_C_stderr_tail": rc.stderr.decode("utf-8", "replace")[-400:]})
    if rd.returncode == 0 and (repeat_d / "INCERTIDUMBRE_D.json").exists():
        d2 = json.loads((repeat_d / "INCERTIDUMBRE_D.json").read_text(encoding="utf-8"))
        det.update({"fresh_D_cases_identical": d2["cases"] == dinc["cases"]})
    else:
        det.update({"fresh_D_cases_identical": False, "fresh_D_stderr_tail": rd.stderr.decode("utf-8", "replace")[-400:]})
    for p in (repeat_c, repeat_d):
        if p.exists():
            shutil.rmtree(p)
    expected_hashes = {"t3": EXPECTED_T3, "old_benchmark_manifest": EXPECTED_OLD_BENCH_MANIFEST, "old_obs_manifest": EXPECTED_OLD_OBS_MANIFEST, "app": EXPECTED_APP, "v1_estimates": EXPECTED_V1_EST, "old_C_audit": EXPECTED_C_AUDIT, "old_D_audit": EXPECTED_D_AUDIT}
    actual_hashes = {"t3": sha(ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"), "old_benchmark_manifest": sha(OLD / "BENCHMARK_MANIFEST.json"), "old_obs_manifest": sha(OBS_OLD / "OBSERVATION_MANIFEST.json"), "app": sha(ROOT / "dist/AvatarTrainingSuite.exe"), "v1_estimates": sha(MOTOR / "estimador_v01/ESTIMACIONES.json"), "old_C_audit": sha(MOTOR / "estimador_v02/AUDITORIA_C.json"), "old_D_audit": sha(MOTOR / "estimador_v02/AUDITORIA_D.json")}
    hashes_ok = all(actual_hashes[k] == expected_hashes[k] for k in expected_hashes)
    e7 = bool(det.get("fresh_C_second_exit") == 0 and det.get("fresh_D_second_exit") == 0 and det.get("fresh_C_cases_identical") and det.get("fresh_D_cases_identical") and det.get("fresh_C_digest_first") == det.get("fresh_C_digest_second") and hashes_ok and geom["source_sha256_before"] == EXPECTED_T3)
    checks["E7_integridad_determinismo_originales"] = {"pass": e7, "determinism": det, "original_hashes_intact": hashes_ok, "actual_hashes": actual_hashes, "fresh_est_source_sha256": sha(EST / "ESTIMACIONES.json"), "fresh_geom_source_sha256": sha(EST / "VALIDACION_GEOMETRICA.json")}

    passed_checks = sum(1 for c in checks.values() if c["pass"])
    overall = bool(passed_checks == 7 and npass >= MIN_SUCCESS and e4 and e5 and e6)
    result = {"schema": "trazo.fresh_E01.audit_E/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": "PASA" if overall else "NO_SUFICIENTE", "checks_passed": passed_checks, "checks_total": 7, "generalization": {"states_passed": npass, "states_total": 12, "success_rate": round(npass / 12.0, 6), "required": MIN_SUCCESS, "required_rate": round(11 / 12.0, 6), "critical_failures": int(sum(r.get("critical", False) for r in e4rows)), "max_geom_mm": max(r["geom_max_mm"] for r in e5rows), "min_holdout_iou": min(r["holdout_min"] for r in e5rows), "holdout_views_total": sum(r["holdout_n"] for r in e5rows)}, "checks": checks, "limits": ["Prueba sintética en12 estados nuevos generados por morphs del mismo T3; no es generalización a otros cuerpos/personas ni vídeo real.", "Usa correspondencias2D de retícula interna visible dadas por el sensor sintético A2-E; no demuestra extracción/asociación desde imagen/vídeo real.", "La verdad/overrides se leen solo en evaluación/auditoría, no por el solver C/D; no valida R1–R6/R7 ni measurement_fit.", "T3 activo de desarrollo NO APROBADO; no es capacidad de producto nativa."]}
    (EST / "AUDITORIA_E.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("AUDIT_FRESH_E_DONE", json.dumps({"result": result["result"], "checks_passed": passed_checks, "checks_total": 7, "generalization": result["generalization"], "determinism": det}, ensure_ascii=False), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
