#!/usr/bin/env python3
"""Estimador T2: ajusta morphs declarados de T3 observando SOLO siluetas 2D fit.

No lee overrides verdaderos ni geometria verdadera. Carga la base de efectos
exportada de T3, las camaras de las vistas fit y sus mascaras GT de
entrenamiento. Optimiza valores absolutos de los 12 controles permitidos dentro
de [0,1] maximizando la coincidencia de silueta media en las seis vistas fit.

Uso:
  python tools/trazo_proportion_estimate.py \
    --out-dir docs/references/motor_proporciones/estimador_v01 \
    --states S00_base S01_cintura_ancha ... --maxfev 500

Requiere numpy, opencv y scipy. Escribe ESTIMACIONES.json (params + obj fit),
sin evaluar holdout ni verdad. La validacion se hace en Blender aparte.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
DEFAULT_BASIS_DIR = ROOT / "docs/references/motor_proporciones/estimador_v01"


class Problem:
    def __init__(self, state_id: str, basis_dir: Path, raster_scale: int = 4):
        self.state_id = state_id
        self.scale = int(raster_scale)
        self.basis_dir = basis_dir
        self.basis = np.load(basis_dir / "morph_basis.npz")
        self.bm = json.loads((basis_dir / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
        self.keys = self.bm["allowed_keys"]
        self.baseline = np.asarray([self.bm["baseline_original_values"][k] for k in self.keys], dtype=np.float64)
        self.base_xy = self.basis["fit_xy_base"].astype(np.float32)      # V,N,2
        self.eff = self.basis["fit_xy_effect"].astype(np.float32)        # V,K,N,2
        self.az = [int(x) for x in self.basis["fit_azimuths_deg"]]
        self.V, self.K, self.N, _ = self.eff.shape
        self.topo = np.load(BENCH / "topology.npz")
        # Topologia evaluada real de la base; el contorno de la silueta no
        # depende de la diagonal interna de los quads no planares.
        self.triangles = self.topo["triangles__S00_base"].astype(np.int32)
        self.gt = []
        for az in self.az:
            p = BENCH / "masks_gt" / f"{state_id}__az{az:03d}_mask.png"
            if not p.exists():
                raise SystemExit(f"No existe mascara fit: {p}")
            self.gt.append(cv2.imread(str(p), cv2.IMREAD_GRAYSCALE) > 127)
        self.H, self.W = self.gt[0].shape
        self.cache = {}
        self.nfev = 0
        self.t0 = time.time()

    def projected_xy(self, x, vi):
        delta = x - self.baseline
        return (self.base_xy[vi].astype(np.float64) + np.tensordot(delta, self.eff[vi].astype(np.float64), axes=(0, 0))).astype(np.float32)

    def mask_from_xy(self, xy):
        k = self.scale
        tri = np.rint(xy * k).astype(np.int32)[self.triangles]
        big = np.zeros((self.H * k, self.W * k), dtype=np.uint8)
        for t in tri:
            cv2.fillPoly(big, [t], 255)
        if k == 1:
            return big > 0
        cov = cv2.resize(big, (self.W, self.H), interpolation=cv2.INTER_AREA)
        return cov > 127

    def ious(self, x):
        vals = []
        for vi in range(self.V):
            pred = self.mask_from_xy(self.projected_xy(x, vi))
            gt = self.gt[vi]
            inter = np.logical_and(pred, gt).sum()
            union = np.logical_or(pred, gt).sum()
            vals.append(float(inter / union) if union else 0.0)
        return np.asarray(vals)

    def objective(self, x):
        x = np.clip(np.asarray(x, float), 0.0, 1.0)
        key = tuple(np.round(x, 8))
        if key in self.cache:
            return self.cache[key]
        self.nfev += 1
        vals = self.ious(x)
        obj = 1.0 - float(vals.mean())
        self.cache[key] = obj
        if self.nfev == 1 or self.nfev % 25 == 0:
            print(f"EVAL {self.state_id} n={self.nfev} obj={obj:.8f} mean_iou={vals.mean():.8f} min={vals.min():.8f} elapsed={time.time()-self.t0:.1f}", flush=True)
        return obj


def estimate_state(args, state_id):
    basis_dir = Path(args.basis_dir).resolve()
    p = Problem(state_id, basis_dir, args.raster_scale)
    x0 = p.baseline.copy() if args.start != "center" else np.full(p.K, 0.5)
    x0 = np.clip(x0, 0.0, 1.0)
    print("START", state_id, json.dumps({"initial_mean_iou": None, "maxfev": args.maxfev, "raster_scale": p.scale}), flush=True)
    res = minimize(
        p.objective,
        x0,
        method="Powell",
        bounds=[(0.0, 1.0)] * p.K,
        options={"maxfev": int(args.maxfev), "maxiter": int(args.maxiter), "xtol": float(args.xtol), "ftol": float(args.ftol), "disp": False},
    )
    x = np.clip(res.x, 0.0, 1.0)
    vals = p.ious(x)
    return {
        "state_id": state_id,
        "status": "OPTIMIZADO" if res.success else "PRESUPUESTO_AGOTADO",
        "optimizer": {"method": "Powell", "success": bool(res.success), "message": str(res.message), "nfev": int(p.nfev), "fun": float(res.fun), "elapsed_s": round(time.time() - p.t0, 2), "maxfev": int(args.maxfev), "maxiter": int(args.maxiter), "xtol": float(args.xtol), "ftol": float(args.ftol)},
        "raster_scale_optimization": p.scale,
        "fit_azimuths_used_deg": p.az,
        "keys": p.keys,
        "baseline_values": p.baseline.tolist(),
        "estimated_values": x.tolist(),
        "estimated_delta_vs_baseline": (x - p.baseline).tolist(),
        "fit_iou_per_view": vals.tolist(),
        "fit_iou_mean": float(vals.mean()),
        "fit_iou_min": float(vals.min()),
        "inputs_used": {"masks": [f"masks_gt/{state_id}__az{a:03d}_mask.png" for a in p.az], "cameras_from": "morph_basis fit cameras", "truth_parameters_read": False, "truth_geometry_read": False, "holdout_masks_read": False},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis-dir", default=str(DEFAULT_BASIS_DIR))
    ap.add_argument("--out-dir", default=str(DEFAULT_BASIS_DIR))
    ap.add_argument("--states", nargs="+", required=True)
    ap.add_argument("--maxfev", type=int, default=500)
    ap.add_argument("--maxiter", type=int, default=20)
    ap.add_argument("--xtol", type=float, default=1e-3)
    ap.add_argument("--ftol", type=float, default=1e-5)
    ap.add_argument("--raster-scale", type=int, default=4)
    ap.add_argument("--start", choices=["baseline", "center"], default="baseline")
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    result_path = outdir / "ESTIMACIONES.json"
    existing = {"schema": "trazo.proportion_estimate/1", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "basis_manifest_sha256": None, "estimator": "tools/trazo_proportion_estimate.py", "result": "PARCIAL", "cases": []}
    if result_path.exists():
        existing = json.loads(result_path.read_text(encoding="utf-8"))
    if existing.get("cases") is None:
        existing["cases"] = []
    for sid in args.states:
        r = estimate_state(args, sid)
        existing["cases"] = [c for c in existing["cases"] if c.get("state_id") != sid] + [r]
        result_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        print("ESTIMATE_DONE", sid, json.dumps({"mean_fit_iou": r["fit_iou_mean"], "min_fit_iou": r["fit_iou_min"], "nfev": r["optimizer"]["nfev"], "success": r["optimizer"]["success"], "status": r["status"], "estimated": {k: round(v, 4) for k, v in zip(r["keys"], r["estimated_values"])}}), flush=True)
    existing["created_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    existing["result"] = "OPTIMIZACIONES_EJECUTADAS"
    result_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
