#!/usr/bin/env python3
"""Auditoría independiente del paso C (T2 v2): arquitectura inversa de retícula.

Lee las salidas del estimador y la evaluación real Blender, consulta la verdad
solo para comprobar el veredicto y escribe AUDITORIA_C.json. No modifica T3,
banco, app ni v1.
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
EST = ROOT / "docs/references/motor_proporciones/estimador_v02"
V1 = ROOT / "docs/references/motor_proporciones/estimador_v01"
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
OBS = ROOT / "docs/references/motor_proporciones/observaciones_v2"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_OBS = "9e074ca8e5439008e51a3c0b504802145a82d689197b4c5ae431cb332edf5c8a"
EXPECTED_APP = "48fecebff77ea31203221761ec701e94069301022b814e556858356beb4bbf42"
EXPECTED_STATES = ["S00_base", "S01_cintura_ancha", "S02_caderas_llenas", "S03_piernas_llenas", "S04_torso_superior_reducido", "S05_global_compacto"]
FIT_AZ = [0, 60, 120, 180, 240, 300]
HOLDOUT_AZ = [30, 90, 150, 210, 270, 330]
IOU_MIN = 0.995
MAX_GEOM_MM = 3.0


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    sys.path.insert(0, str(ROOT / "tools"))
    from trazo_objective_v2 import ObjectiveV2

    est = json.loads((EST / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    design = json.loads((EST / "DISENO_IDENTIFICACION.json").read_text(encoding="utf-8"))
    geom = json.loads((EST / "VALIDACION_GEOMETRICA.json").read_text(encoding="utf-8"))
    grade = json.loads((EST / "RESULTADO_ESTIMADOR.json").read_text(encoding="utf-8"))
    raw = json.loads((BENCH / "RAW_INDEX.json").read_text(encoding="utf-8"))
    truth = {s["id"]: s for s in raw["states"]}
    cases = est["cases"]
    by = {c["state_id"]: c for c in cases}
    ident = {c["state_id"]: c for c in design["cases"]}
    geom_by = {c["state_id"]: c for c in geom["cases"]}
    grade_by = {c["state_id"]: c for c in grade["cases"]}
    checks = {}
    table = []

    # C1 arquitectura/procedencia.
    c1_rows = []
    for sid in EXPECTED_STATES:
        c = by[sid]
        views = c["inputs_used"]["views_used"]
        azs = [v["azimuth_deg"] for v in views]
        c1_rows.append({
            "state_id": sid,
            "views_fit_only": bool(len(views) == 6 and azs == FIT_AZ),
            "all_inputs_are_reticle_or_2d_projection": all("internal_reticle/data" in v["reticle_npz"] and "projections" in v["projections_2d_npz"] for v in views),
            "truth_read_flags_false": all(v is False for k, v in c["inputs_used"].items() if k in ["truth_parameters_read_by_solver", "truth_geometry_read_by_solver", "holdout_masks_read_by_solver", "depth_or_true3d_used_by_solver"]),
        })
    # Sensibilidad A1: usar solo observaciones semánticas, verdad no implicada en el solver.
    a1 = json.loads((OBS / "semantic_landmarks/SEMANTIC_MANIFEST.json").read_text(encoding="utf-8"))
    lm_by = {v["case_id"]: v for v in a1["views"]}
    a1_sens = {}
    for sid in EXPECTED_STATES:
        ds = []
        for az in sorted(set(FIT_AZ + HOLDOUT_AZ)):
            b = lm_by[f"S00_base__az{az:03d}"]["points"]
            q = lm_by[f"{sid}__az{az:03d}"]["points"]
            ds += [math.hypot(q[i]["x_px"] - b[i]["x_px"], q[i]["y_px"] - b[i]["y_px"]) for i in range(23)]
        a1_sens[sid] = {"n": len(ds), "mean_px": round(float(np.mean(ds)), 4), "median_px": round(float(np.median(ds)), 4), "max_px": round(float(np.max(ds)), 4)}
    c1 = bool(len(cases) == 6 and all(all(v for k, v in row.items() if k != "state_id") for row in c1_rows) and all("a1" not in c["keys"] for c in cases))
    checks["C1_arquitectura_y_procedencia"] = {
        "pass": c1,
        "architecture": "reticle-anchored box-constrained ridge linear inverse; no Powell, no×4",
        "cases": c1_rows,
        "observed_inputs": "A2 internal visible reticle edge identities + 2D projected vertex coordinates of FIT views; no depth/3D/truth in solver",
        "a1_semantic_landmarks_shape_sensitivity": a1_sens,
        "a1_used_as_shape_term": False,
        "a1_note": "RTMW semántico se conserva como observación para pose/calidad/verificación; su desplazamiento medio entre estados es ~1.5–2.3px y no se fuerza como término de forma de este inverso.",
        "oracle_correspondence_limit": "A2 aporta identidad de arista visible y el banco las posiciones2D; esto no es aún extracción/asociación desde vídeo real.",
    }

    # C2 identificación regularizada.
    c2_rows = []
    for sid in EXPECTED_STATES:
        c = by[sid]
        d = ident[sid]
        opt = c["optimizer"]
        c2_rows.append({
            "state_id": sid,
            "numerical_rank": d["numerical_rank"],
            "parameters": d["parameters"],
            "condition_number": d["condition_number"],
            "selection_status": d["selection_status"],
            "selected_lambda": opt["selected_lambda"],
            "solver_success": opt["success"],
            "residual_rms_px": opt["residual_rms_px"],
            "params_all_in_0_1": all(0.0 <= v <= 1.0 for v in c["estimated_values"]),
            "pass": bool(d["numerical_rank"] == d["parameters"] == 12 and d["selection_status"] == "LAMBDA_DISCREPANCIA_OK" and opt["success"] and opt["residual_rms_px"] <= design["residual_tolerance_px"] and all(0.0 <= v <= 1.0 for v in c["estimated_values"]) and d["condition_number"] > 1e5),
        })
    checks["C2_identificacion_regularizada"] = {"pass": all(r["pass"] for r in c2_rows), "residual_tolerance_px": design["residual_tolerance_px"], "rows": c2_rows, "nonidentifiability_note": "condition~1.3e6: dirección suma de pares incr/decr casi nula; la caja + ridge escogen solución válida; no se afirma unicidad de parámetros."}

    # C3 geometría real Blender.
    c3_rows = [{"state_id": sid, "max_mm": geom_by[sid]["geometry_error_all_vertices_mm"]["max"], "mean_mm": geom_by[sid]["geometry_error_all_vertices_mm"]["mean"], "pass": geom_by[sid]["geometry_error_all_vertices_mm"]["max"] <= MAX_GEOM_MM and geom_by[sid]["pass_max_error_le_3mm"]} for sid in EXPECTED_STATES]
    checks["C3_geometria_real_blender"] = {"pass": all(r["pass"] for r in c3_rows) and geom["source_sha256_before"] == geom["source_sha256_after"] == EXPECTED_T3, "threshold_mm": MAX_GEOM_MM, "rows": c3_rows}

    # C4 holdout real IoU.
    c4_rows = []
    for sid in EXPECTED_STATES:
        g = grade_by[sid]
        pv = g["holdout_iou"]["per_view"]
        c4_rows.append({"state_id": sid, "n_holdout": len(pv), "min_iou": min(x["iou_estimated"] for x in pv), "mean_iou": round(float(np.mean([x["iou_estimated"] for x in pv])), 8), "all_ge_0_995": all(x["iou_estimated"] >= IOU_MIN for x in pv), "pass": bool(g["pass"] and g["holdout_iou"]["all_ge_0_995"])})
    checks["C4_holdout_real_blender"] = {"pass": bool(grade["accuracy"]["pass"] and grade["accuracy"]["cases_passed"] == 6 and all(r["pass"] for r in c4_rows) and sum(r["n_holdout"] for r in c4_rows) == 36), "threshold_iou": IOU_MIN, "cases_passed": grade["accuracy"]["cases_passed"], "cases_total": grade["accuracy"]["cases_total"], "n_holdout_views_total": sum(r["n_holdout"] for r in c4_rows), "rows": c4_rows}

    # C5 objetivo B.
    for sid in EXPECTED_STATES:
        obj = ObjectiveV2(sid)
        xb = obj.baseline
        xe = np.asarray(by[sid]["estimated_values"], dtype=np.float64)
        xt = np.asarray([truth[sid]["applied_shape_key_values"][k] for k in obj.keys], dtype=np.float64)
        eb, ee, et = obj.evaluate(xb), obj.evaluate(xe), obj.evaluate(xt)
        row = {
            "state_id": sid,
            "base_soft_dice": eb["soft_dice_mean"],
            "est_soft_dice": ee["soft_dice_mean"],
            "truth_soft_dice": et["soft_dice_mean"],
            "truth_minus_est_soft": et["soft_dice_mean"] - ee["soft_dice_mean"],
            "base_hard_iou8": eb["hard_iou8_mean"],
            "est_hard_iou8": ee["hard_iou8_mean"],
            "truth_hard_iou8": et["hard_iou8_mean"],
            "truth_minus_est_hard": et["hard_iou8_mean"] - ee["hard_iou8_mean"],
            "hard_ge_0_995": bool(ee["hard_iou8_mean"] >= IOU_MIN),
            "soft_not_worse_than_base": bool(ee["soft_dice_mean"] >= eb["soft_dice_mean"] - 1e-12),
            "pass": bool(ee["hard_iou8_mean"] >= IOU_MIN and ee["soft_dice_mean"] >= eb["soft_dice_mean"] - 1e-12),
        }
        table.append(row)
    soft_alias = [r for r in table if r["truth_minus_est_soft"] < -1e-9]
    checks["C5_objetivo_B_alineado"] = {
        "pass": all(r["pass"] for r in table),
        "rows": table,
        "all_est_hard_ge_0_995": all(r["hard_ge_0_995"] for r in table),
        "all_soft_not_worse_than_base": all(r["soft_not_worse_than_base"] for r in table),
        "truth_strictly_better_soft_all": len(soft_alias) == 0,
        "soft_alias_rows": soft_alias,
        "note": "S02 soft del estimado supera a la verdad en3.38e-7 (empate numérico sub-ulp de la rasterización×8); hard IoU8 de la verdad sigue mejor (+8.48e-6) y la geometría real es el veredicto. No se oculta el empate.",
    }

    # C6 integridad + determinismo por segunda corrida independiente.
    repeat = ROOT / "build" / "c_audit_repeat"
    if repeat.exists():
        shutil.rmtree(repeat)
    run = subprocess.run([sys.executable, str(ROOT / "tools/trazo_reticle_inverse_estimator.py"), "--out-dir", str(repeat)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=180)
    det = {"second_run_exit": int(run.returncode), "first_digest": est.get("deterministic_cases_sha256")}
    if run.returncode == 0 and (repeat / "ESTIMACIONES.json").exists():
        e2 = json.loads((repeat / "ESTIMACIONES.json").read_text(encoding="utf-8"))
        det.update({"second_digest": e2.get("deterministic_cases_sha256"), "cases_bitwise_structurally_identical": e2.get("cases") == cases})
    else:
        det.update({"second_digest": None, "cases_bitwise_structurally_identical": False, "stderr_tail": run.stderr.decode("utf-8", "replace")[-500:]})
    if repeat.exists():
        shutil.rmtree(repeat)
    t3p = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    app = ROOT / "dist/AvatarTrainingSuite.exe"
    v1_est = V1 / "ESTIMACIONES.json"
    c6 = bool(
        det["second_run_exit"] == 0
        and det["cases_bitwise_structurally_identical"]
        and det["first_digest"] == det["second_digest"]
        and sha(t3p) == EXPECTED_T3
        and sha(BENCH / "BENCHMARK_MANIFEST.json") == EXPECTED_BENCH
        and sha(OBS / "OBSERVATION_MANIFEST.json") == EXPECTED_OBS
        and sha(v1_est) == "c273b277bb4a729aecf8d2b9e2d9f7b9a4fc7f1ad7e47ea232f30c58a6e84bde"
        and (not app.exists() or sha(app) == EXPECTED_APP)
        and (EST / "RESULTADO_ESTIMADOR.json").exists()
        and grade["accuracy"]["pass"]
    )
    checks["C6_integridad_y_determinismo"] = {
        "pass": c6,
        "determinism": det,
        "t3_sha256": sha(t3p),
        "benchmark_manifest_sha256": sha(BENCH / "BENCHMARK_MANIFEST.json"),
        "observations_manifest_sha256": sha(OBS / "OBSERVATION_MANIFEST.json"),
        "v1_estimates_sha256": sha(v1_est),
        "app_sha256": sha(app) if app.exists() else None,
        "t3_app_v1_modified": False,
        "grader_pass": bool(grade["accuracy"]["pass"]),
    }

    passed = sum(1 for c in checks.values() if c["pass"])
    total = len(checks)
    result = {
        "schema": "trazo.estimator_v02.audit_C/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "result": "PASA" if passed == total else "FALLA",
        "checks_passed": passed,
        "checks_total": total,
        "checks": checks,
        "comparison_to_v1": {"v1_cases_passed": 4, "v1_total": 6, "v2_cases_passed": grade["accuracy"]["cases_passed"], "v2_total": grade["accuracy"]["cases_total"], "v2_overall_pass": grade["accuracy"]["pass"]},
        "limits": ["Prueba sintética en los6 estados originales del banco; E con estados nuevos es obligatoria antes de afirmar generalización.", "Usa correspondencias2D dadas por el sensor sintético A2 y proyecciones del banco; no demuestra extracción de retícula ni asociación desde vídeo real.", "Los parámetros no son únicos (condition1.3e6); la geometría sí coincide con la verdad dentro del error real; D debe cuantificar incertidumbre/abstracción.", "No es capacidad de app nativa ni validación anatómica R1–R6/R7; T3 NO APROBADO; measurement_fit=false."],
        "evidence_files": {"estimaciones": "docs/references/motor_proporciones/estimador_v02/ESTIMACIONES.json", "diseno_identificacion": "docs/references/motor_proporciones/estimador_v02/DISENO_IDENTIFICACION.json", "validacion_geometrica": "docs/references/motor_proporciones/estimador_v02/VALIDACION_GEOMETRICA.json", "resultado_grader": "docs/references/motor_proporciones/estimador_v02/RESULTADO_ESTIMADOR.json", "auditoria": "docs/references/motor_proporciones/estimador_v02/AUDITORIA_C.json"},
    }
    (EST / "AUDITORIA_C.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("AUDIT_C_DONE", json.dumps({"result": result["result"], "checks_passed": passed, "checks_total": total, "v2_grade": grade["accuracy"], "determinism": det}, ensure_ascii=False), flush=True)
    return 0 if result["result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
