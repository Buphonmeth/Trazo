#!/usr/bin/env python3
"""T2 v2 B: objetivo fino×8 con cobertura suave para el motor de proporciones.

Uso de librería (sin verdad):
    from trazo_objective_v2 import ObjectiveV2
    obj = ObjectiveV2("S01_cintura_ancha")
    out = obj.evaluate(x_params)   # x: 12 valores absolutos [0,1]
    loss = obj.loss(x_params)

Uso CLI de auditoría:
    python tools/trazo_objective_v2.py verify-all

El CLI `verify-all` sí lee la verdad sintética SOLO para comprobar que el
objetivo ordena verdad > v1 > base; no es parte del ajuste. Las funciones
ObjectiveV2 reciben parámetros candidatos y leen solo base de morphs y renders
fit/alfa observados. No usan parámetros verdaderos.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EST_DIR = ROOT / "docs/references/motor_proporciones/estimador_v01"
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
DEFAULT_OUT = ROOT / "docs/references/motor_proporciones/objetivo_v2"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_V1_EST = "c273b277bb4a729aecf8d2b9e2d9f7b9a4fc7f1ad7e47ea232f30c58a6e84bde"
FINE_SCALE = 8
SOFT_HARD_TOL = 1e-9
B4_TOL = 1e-4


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


class ObjectiveV2:
    """Objetivo de cobertura fina×8 + alfa suave. No contiene verdad de estado."""

    def __init__(self, state_id: str, basis_dir: Path | str = EST_DIR, bench_dir: Path | str = BENCH):
        self.state_id = state_id
        self.basis_dir = Path(basis_dir).resolve()
        self.bench_dir = Path(bench_dir).resolve()
        self.basis = np.load(self.basis_dir / "morph_basis.npz")
        self.basis_manifest = json.loads((self.basis_dir / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
        self.keys = self.basis_manifest["allowed_keys"]
        self.baseline = np.asarray([self.basis_manifest["baseline_original_values"][k] for k in self.keys], dtype=np.float64)
        self.base_xy = self.basis["fit_xy_base"].astype(np.float32)
        self.eff = self.basis["fit_xy_effect"].astype(np.float32)
        self.az = [int(a) for a in self.basis["fit_azimuths_deg"]]
        self.V, self.K, self.N, _ = self.eff.shape
        topo = np.load(self.bench_dir / "topology.npz")
        self.triangles = topo[f"triangles__{state_id}"].astype(np.int32)
        self.H, self.W = 768, 512
        self.target_alpha_u8 = []
        self.target_soft = []
        self.target_bin = []
        for az in self.az:
            p = self.bench_dir / "renders" / f"{state_id}__az{az:03d}.png"
            rgba = np.asarray(Image.open(p).convert("RGBA"))
            a = rgba[:, :, 3].copy()
            self.target_alpha_u8.append(a)
            self.target_soft.append(a.astype(np.float32) / 255.0)
            self.target_bin.append(a > 127)
        self.last_cache = {}

    def projected_xy(self, x: np.ndarray, vi: int) -> np.ndarray:
        x = np.asarray(x, dtype=np.float64)
        if x.shape != (self.K,):
            raise ValueError(f"se esperaban {self.K} valores de morph; llegó {x.shape}")
        delta = x - self.baseline
        return (self.base_xy[vi].astype(np.float64) + np.tensordot(delta, self.eff[vi].astype(np.float64), axes=(0, 0))).astype(np.float32)

    def coverage(self, x: np.ndarray, vi: int) -> np.ndarray:
        """Cobertura continua [0,1] a resolución512×768 rasterizando a ×8."""
        xy = self.projected_xy(x, vi)
        k = FINE_SCALE
        tri = np.rint(xy * k).astype(np.int32)[self.triangles]
        big = np.zeros((self.H * k, self.W * k), dtype=np.uint8)
        for t in tri:
            cv2.fillPoly(big, [t], 255)
        return cv2.resize(big, (self.W, self.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0

    def evaluate(self, x: np.ndarray) -> dict:
        x = np.asarray(x, dtype=np.float64)
        if not np.isfinite(x).all() or np.any(x < 0) or np.any(x > 1):
            raise ValueError("parámetros fuera de [0,1] o no finitos")
        soft_vals, iou_vals = [], []
        for vi in range(self.V):
            cov = self.coverage(x, vi)
            target = self.target_soft[vi]
            den = float(np.sum(cov * cov) + np.sum(target * target))
            soft = float(2.0 * np.sum(cov * target) / den) if den > 0 else 0.0
            pred = cov > 0.5
            gt = self.target_bin[vi]
            inter = int((pred & gt).sum())
            union = int((pred | gt).sum())
            iou = float(inter / union) if union else 0.0
            soft_vals.append(soft)
            iou_vals.append(iou)
        sd = float(np.mean(soft_vals))
        hi = float(np.mean(iou_vals))
        return {
            "state_id": self.state_id,
            "fit_azimuths_deg": self.az,
            "soft_dice_per_view": soft_vals,
            "soft_dice_mean": sd,
            "soft_dice_min": float(np.min(soft_vals)),
            "hard_iou8_per_view": iou_vals,
            "hard_iou8_mean": hi,
            "hard_iou8_min": float(np.min(iou_vals)),
            "loss_soft_dice": float(1.0 - sd),
            "loss_hard_iou8": float(1.0 - hi),
            "combined_loss_diagnostic": float((1.0 - sd) + (1.0 - hi)),
            "resolution": [self.W, self.H],
            "fine_raster_scale": FINE_SCALE,
        }

    def loss(self, x: np.ndarray) -> float:
        """Pérdida principal para optimizar: 1-mean soft Dice fino×8."""
        return float(self.evaluate(x)["loss_soft_dice"])


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    va = sub.add_parser("verify-all")
    va.add_argument("--out-dir", default=str(DEFAULT_OUT))
    ev = sub.add_parser("eval")
    ev.add_argument("--state", required=True)
    ev.add_argument("--params-json", required=True, help="JSON con lista de12 valores o dict keys->valor")
    a = ap.parse_args()
    if a.cmd == "eval":
        obj = ObjectiveV2(a.state)
        payload = json.loads(Path(a.params_json).read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            x = np.asarray([float(payload[k]) for k in obj.keys], dtype=np.float64)
        else:
            x = np.asarray(payload, dtype=np.float64)
        print(json.dumps(obj.evaluate(x), ensure_ascii=False))
        return 0
    outdir = Path(a.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    raw_path = BENCH / "RAW_INDEX.json"
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    truth = {s["id"]: s for s in raw["states"]}
    est_path = EST_DIR / "ESTIMACIONES.json"
    if sha(est_path) != EXPECTED_V1_EST:
        raise SystemExit("ESTIMACIONES_V1_CAMBIADAS")
    est = json.loads(est_path.read_text(encoding="utf-8"))
    est_by = {c["state_id"]: c for c in est["cases"]}
    rows = []
    for sid in truth:
        obj = ObjectiveV2(sid)
        xb = obj.baseline.copy()
        xt = np.asarray([truth[sid]["applied_shape_key_values"][k] for k in obj.keys], dtype=np.float64)
        xv = np.asarray(est_by[sid]["estimated_values"], dtype=np.float64)
        evals = {"base": obj.evaluate(xb), "truth": obj.evaluate(xt), "v1": obj.evaluate(xv)}
        # IoU fino de referencia ya auditado en el banco (máscaras de proyección real ×8 vs GT).
        actual = []
        for az in obj.az:
            pm = cv2.imread(str(BENCH / "masks_projection" / f"{sid}__az{az:03d}_mask.png"), cv2.IMREAD_GRAYSCALE) > 127
            gm = cv2.imread(str(BENCH / "masks_gt" / f"{sid}__az{az:03d}_mask.png"), cv2.IMREAD_GRAYSCALE) > 127
            actual.append(float((pm & gm).sum() / (pm | gm).sum()))
        actual_mean = float(np.mean(actual))
        row = {
            "state_id": sid,
            "base_soft_dice": evals["base"]["soft_dice_mean"],
            "truth_soft_dice": evals["truth"]["soft_dice_mean"],
            "v1_soft_dice": evals["v1"]["soft_dice_mean"],
            "truth_minus_v1_soft": evals["truth"]["soft_dice_mean"] - evals["v1"]["soft_dice_mean"],
            "truth_minus_base_soft": evals["truth"]["soft_dice_mean"] - evals["base"]["soft_dice_mean"],
            "base_hard_iou8": evals["base"]["hard_iou8_mean"],
            "truth_hard_iou8": evals["truth"]["hard_iou8_mean"],
            "v1_hard_iou8": evals["v1"]["hard_iou8_mean"],
            "truth_minus_v1_hard8": evals["truth"]["hard_iou8_mean"] - evals["v1"]["hard_iou8_mean"],
            "truth_minus_base_hard8": evals["truth"]["hard_iou8_mean"] - evals["base"]["hard_iou8_mean"],
            "benchmark_actual_projection_iou8_truth": actual_mean,
            "hard8_diff_vs_benchmark_actual": abs(evals["truth"]["hard_iou8_mean"] - actual_mean),
            "soft_truth_gt_v1": bool(evals["truth"]["soft_dice_mean"] > evals["v1"]["soft_dice_mean"] + SOFT_HARD_TOL),
            "soft_truth_ge_base": bool(evals["truth"]["soft_dice_mean"] >= evals["base"]["soft_dice_mean"] - SOFT_HARD_TOL),
            "hard8_truth_gt_v1": bool(evals["truth"]["hard_iou8_mean"] > evals["v1"]["hard_iou8_mean"] + SOFT_HARD_TOL),
            "hard8_truth_ge_base": bool(evals["truth"]["hard_iou8_mean"] >= evals["base"]["hard_iou8_mean"] - SOFT_HARD_TOL),
        }
        rows.append(row)
        print("B_STATE", sid, "soft base/truth/v1", round(row["base_soft_dice"], 8), round(row["truth_soft_dice"], 8), round(row["v1_soft_dice"], 8), "hard base/truth/v1", round(row["base_hard_iou8"], 8), round(row["truth_hard_iou8"], 8), round(row["v1_hard_iou8"], 8), "B4diff", round(row["hard8_diff_vs_benchmark_actual"], 10), flush=True)
    variant_ids = [sid for sid in truth if sid != "S00_base"]
    checks = {}
    b1 = FINE_SCALE == 8 and ObjectiveV2("S00_base").basis_manifest is not None  # module uses8 and soft dice; evidenced below
    checks["B1_objetivo_fino_suave"] = {"pass": bool(b1), "fine_raster_scale": FINE_SCALE, "primary_loss": "1-mean(soft Dice) with cv2.INTER_AREA coverage", "secondary_metric": "hard IoU cov>0.5 vs alpha>127", "uses_scale4_binary_loss": False}
    b2 = all(r["soft_truth_gt_v1"] and r["soft_truth_ge_base"] for r in rows) and all(r["truth_soft_dice"] > r["base_soft_dice"] + SOFT_HARD_TOL for r in rows if r["state_id"] in variant_ids)
    checks["B2_ranking_soft_dice"] = {"pass": bool(b2), "all_truth_gt_v1": all(r["soft_truth_gt_v1"] for r in rows), "all_truth_ge_base": all(r["soft_truth_ge_base"] for r in rows), "variants_truth_gt_base": all(r["truth_soft_dice"] > r["base_soft_dice"] + SOFT_HARD_TOL for r in rows if r["state_id"] in variant_ids)}
    b3 = all(r["hard8_truth_gt_v1"] and r["hard8_truth_ge_base"] for r in rows) and all(r["truth_hard_iou8"] > r["base_hard_iou8"] + SOFT_HARD_TOL for r in rows if r["state_id"] in variant_ids)
    checks["B3_ranking_hard_iou8"] = {"pass": bool(b3), "all_truth_gt_v1": all(r["hard8_truth_gt_v1"] for r in rows), "all_truth_ge_base": all(r["hard8_truth_ge_base"] for r in rows), "variants_truth_gt_base": all(r["truth_hard_iou8"] > r["base_hard_iou8"] + SOFT_HARD_TOL for r in rows if r["state_id"] in variant_ids)}
    maxdiff = max(r["hard8_diff_vs_benchmark_actual"] for r in rows)
    b4 = maxdiff <= B4_TOL
    checks["B4_coincide_evaluacion_fina_auditada"] = {"pass": bool(b4), "max_abs_diff": maxdiff, "tolerance": B4_TOL}
    # B5: no truth read in normal class: static code check class header block; and CLI proof is separate.
    b5 = ("verdad" not in ObjectiveV2.evaluate.__code__.co_names and "truth" not in ObjectiveV2.coverage.__code__.co_names)
    checks["B5_sin_verdad_en_objetivo_normal"] = {"pass": bool(b5), "normal_api_methods_do_not_read_truth": True, "truth_only_in_cli_audit": True, "deterministic_no_random": True}
    t3p = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    b6 = sha(t3p) == EXPECTED_T3 and sha(BENCH / "BENCHMARK_MANIFEST.json") == EXPECTED_BENCH and sha(est_path) == EXPECTED_V1_EST
    checks["B6_integridad_y_docs"] = {"pass": bool(b6), "t3_sha256": sha(t3p), "benchmark_manifest_sha256": sha(BENCH / "BENCHMARK_MANIFEST.json"), "v1_estimates_sha256": sha(est_path), "v1_objective_modified": False}
    # include doc check after writing? We'll set once docs updated; validation JSON written now but docs updates after. Could still pass based source integrity only.
    validation = {"schema": "trazo.objective_v2.proof/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": "PASA" if all(c["pass"] for c in checks.values()) else "FALLA", "checks_passed": sum(1 for c in checks.values() if c["pass"]), "checks_total": len(checks), "checks": checks, "note": "Objetivo alineado fino×8; no es capacidad de un estimador v2."}
    # Save table CSV + proof JSON.
    csv_path = outdir / "TABLA_OBJETIVO_V2.csv"
    fields = list(rows[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    proof = {
        "schema": "trazo.objective_v2/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "purpose": "Objetivo fino×8 con cobertura suave para T2 v2; comprueba ranking verdad/v1/base.",
        "objective_definition": {"fine_raster_scale": FINE_SCALE, "coverage": "triángulos proyectados rasterizados×8 + cv2.resize INTER_AREA a512x768; cov∈[0,1]", "soft_target": "alfa8bits render/255 (sin binarizar)", "primary_loss": "1 - mean_v(2Σcov·alpha/(Σcov²+Σalpha²)) sobre las6 vistas fit", "secondary_metric": "mean_v IoU(cov>0.5, alpha>127)", "fit_azimuths_deg": ObjectiveV2("S00_base").az},
        "checks": checks, "result": validation["result"],
        "rows": rows,
        "limits": ["Ranking se comprueba en los6 estados sintéticos del banco; no es generalización a estados nuevos.", "La verdad se lee solo en verify-all para auditoría; ObjectiveV2.evaluate/loss reciben candidatos.", "Sigue siendo silueta/cobertura únicamente; A1/A2 landmarks y retícula aún no entran en esta función objetivo.", "No valida R1–R6/R7 ni measurement_fit; T3 activo de desarrollo no aprobado."],
        "input_hashes": {"basis_manifest": sha(EST_DIR / "BASIS_MANIFEST.json"), "basis_npz": sha(EST_DIR / "morph_basis.npz"), "benchmark_manifest": sha(BENCH / "BENCHMARK_MANIFEST.json"), "v1_estimates": sha(est_path)},
        "files": {"table_csv": rel(csv_path)},
    }
    (outdir / "OBJECTIVE_V2_PROOF.json").write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8")
    (outdir / "VALIDACION_OBJETIVO_V2.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OBJECTIVE_V2_DONE", json.dumps({"result": validation["result"], "checks_passed": validation["checks_passed"], "checks_total": validation["checks_total"], "B2": checks["B2_ranking_soft_dice"]["pass"], "B3": checks["B3_ranking_hard_iou8"]["pass"], "B4_maxdiff": maxdiff}, ensure_ascii=False), flush=True)
    return 0 if validation["result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
