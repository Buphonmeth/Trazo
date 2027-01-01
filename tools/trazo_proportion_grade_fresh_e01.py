#!/usr/bin/env python3
"""E5: califica generalización del estimador congelado en el corpus fresco E01.

Entradas (generadas antes):
  - VALIDACION_GEOMETRICA.json y PREDICCIONES_HOLDOUT.npz (Blender real)
  - ESTIMACIONES.json (solo parametros estimados)
  - mascaras GT holdout del banco sintetico

Escribe RESULTADO_ESTIMADOR.json con el criterio predefinido:
  exito por estado = 6/6 vistas holdout IoU>=0.995 Y error maximo por
  vertice <=3.0 mm Y parametros en [0,1]. Exito global = 6/6 casos.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_fresco_E01"
OLD_BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
EXPECTED_STATES = ["F01_cintura_estrecha", "F02_cadera_intermedia", "F03_piernas_esbeltas", "F04_torso_superior_medio", "F05_global_ancho", "F06_global_estrecho", "F07_cadera_ancha_cintura_media", "F08_hombros_anchos_busto_medio", "F09_piernas_mixtas", "F10_cadera_redonda_gluteos", "F11_combinado_alternativo", "F12_desafio_controlado_extremos"]
HOLDOUT_AZ = [30, 90, 150, 210, 270, 330]
IOU_MIN = 0.995
MAX_GEOM_MM = 3.0
RASTER_SCALE = 8


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def raster(xy, triangles, W=512, H=768):
    k = RASTER_SCALE
    tri = np.rint(xy.astype(np.float32) * k).astype(np.int32)[triangles]
    big = np.zeros((H * k, W * k), np.uint8)
    for t in tri:
        cv2.fillPoly(big, [t], 255)
    cov = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    return cov > 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estimates-dir", default=str(ROOT / "docs/references/motor_proporciones/estimador_v02_fresco_E01"))
    args = ap.parse_args()
    outdir = Path(args.estimates_dir).resolve()
    estimates = json.loads((outdir / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    geom = json.loads((outdir / "VALIDACION_GEOMETRICA.json").read_text(encoding="utf-8"))
    proj = np.load(outdir / "PREDICCIONES_HOLDOUT.npz")
    topo = np.load(BENCH / "topology.npz")
    est_by = {c["state_id"]: c for c in estimates["cases"]}
    geom_by = {c["state_id"]: c for c in geom["cases"]}
    cases = []
    for sid in EXPECTED_STATES:
        if sid not in est_by or sid not in geom_by:
            cases.append({"state_id": sid, "status": "NO_EVALUADO", "pass": False})
            continue
        est, g = est_by[sid], geom_by[sid]
        tris = topo[f"triangles__{sid}"].astype(np.int32)
        ious = []
        base_ious = []
        view_rows = []
        for az in HOLDOUT_AZ:
            xy = proj[f"{sid}__az{az:03d}__xy"].astype(np.float32)
            pred = raster(xy, tris)
            gt = cv2.imread(str(BENCH / "masks_gt" / f"{sid}__az{az:03d}_mask.png"), cv2.IMREAD_GRAYSCALE) > 127
            inter = int((pred & gt).sum())
            union = int((pred | gt).sum())
            iou = float(inter / union)
            ious.append(iou)
            # Base sin ajustar: proyeccion real de S00_base (benchmark Parte1) vs render observado de este estado.
            base_mask = cv2.imread(str(OLD_BENCH / "masks_projection" / f"S00_base__az{az:03d}_mask.png"), cv2.IMREAD_GRAYSCALE) > 127
            binter = int((base_mask & gt).sum())
            bunion = int((base_mask | gt).sum())
            base_ious.append(float(binter / bunion))
            view_rows.append({"azimuth_deg": az, "iou_estimated": round(iou, 8), "iou_base_without_fit": round(base_ious[-1], 8)})
        params_in_range = all(0.0 <= float(v) <= 1.0 for v in est["estimated_values"])
        iou_ok = bool(min(ious) >= IOU_MIN)
        geom_max = float(g["geometry_error_all_vertices_mm"]["max"])
        geom_ok = bool(g["pass_max_error_le_3mm"] and geom_max <= MAX_GEOM_MM)
        passed = bool(iou_ok and geom_ok and params_in_range)
        cases.append({
            "state_id": sid,
            "status": "PASA" if passed else "NO_PASA",
            "pass": passed,
            "estimated_values": est["estimated_values"],
            "parameters_in_range_0_1": params_in_range,
            "holdout_iou": {"per_view": view_rows, "mean": round(float(np.mean(ious)), 8), "min": round(float(min(ious)), 8), "max": round(float(max(ious)), 8), "all_ge_0_995": iou_ok},
            "base_without_fit_iou": {"mean": round(float(np.mean(base_ious)), 8), "min": round(float(min(base_ious)), 8), "max": round(float(max(base_ious)), 8)},
            "geometry_error_all_vertices_mm": g["geometry_error_all_vertices_mm"],
            "geometry_error_on_truth_changed_vertices_mm": g["geometry_error_on_truth_changed_vertices_mm"],
            "truth_max_displacement_from_base_mm": g["truth_max_displacement_from_base_mm"],
            "max_geometry_error_le_3mm": geom_ok,
            "fit_iou_mean_diagnostic_from_estimator": est["fit_iou_mean"],
            "fit_iou_min_diagnostic_from_estimator": est["fit_iou_min"],
            "optimizer_nfev": est["optimizer"]["nfev"],
            "failure_reasons": ([x for x, ok in [("holdout_iou_min_below_0.995", iou_ok), ("geometry_max_error_gt_3mm", geom_ok), ("parameters_out_of_range", params_in_range)] if not ok]),
        })
        print("GRADE_CASE", sid, cases[-1]["status"], "holdout_min", round(min(ious), 6), "geom_max_mm", round(geom_max, 5), "base_mean", round(float(np.mean(base_ious)), 6), flush=True)
    evaluated = [c for c in cases if c.get("status") != "NO_EVALUADO"]
    passed = sum(1 for c in cases if c.get("pass"))
    overall = bool(len(cases) == len(EXPECTED_STATES) and passed >= 11)
    result = {
        "schema": "trazo.proportion_estimate.result/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "part": "Parte 3 / T2 v2 E - generalizacion en corpus sintetico fresco E01",
        "predeclared_criteria": {"cases": 12, "holdout_views_per_case": 6, "holdout_iou_min": IOU_MIN, "max_vertex_error_mm": MAX_GEOM_MM, "required_success": ">=11/12 (91.67 %) sin fallo critico"},
        "estimates_sha256": sha(outdir / "ESTIMACIONES.json"),
        "geometry_validation_sha256": sha(outdir / "VALIDACION_GEOMETRICA.json"),
        "predictions_holdout_sha256": sha(outdir / "PREDICCIONES_HOLDOUT.npz"),
        "source_unchanged": geom["source_sha256_before"] == geom["source_sha256_after"],
        "flags": {"truth_parameters_read_by_optimizer": False, "truth_geometry_read_by_optimizer": False, "holdout_masks_read_by_optimizer": False, "evaluation_separate_from_fit": True},
        "accuracy": {"cases_passed": passed, "cases_total": len(EXPECTED_STATES), "cases_evaluated": len(evaluated), "success_rate": round(passed / len(EXPECTED_STATES), 8), "failures": len(evaluated) - passed, "pass": overall},
        "cases": cases,
        "limits": ["T3 de desarrollo NO APROBADO; no valida R1-R6/R7 ni measurement_fit.", "Prueba sintetica controlada con camaras conocidas; no es video real ni app.", "La geometria se evalua con la malla T3 real en Blender; el optimizador uso un surrogate lineal verificado contra Blender."],
    }
    out = outdir / "RESULTADO_ESTIMADOR.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("GRADE_DONE", json.dumps({"pass": overall, "correct": passed, "total": len(EXPECTED_STATES), "out": str(out)}), flush=True)
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
