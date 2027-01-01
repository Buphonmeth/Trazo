#!/usr/bin/env python
"""Trazo — calibración multi-vista por tolerancia de silueta (v01).

Parte de las tres siluetas consenso normalizadas, busca radialmente una tolerancia
morfológica por vista y reconstruye la intersección 3D. Reporta antes/después
frente a las máscaras originales. Es una búsqueda exploratoria sobre los mismos
datos: no es validación independiente ni base aprobada.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/references/pose_carving"
OUT = SRC / "calibrated_v01"
STEP = 4
W, H = 1280, 720
XS = np.arange(-220, 221, STEP)
YS = XS.copy()
CX = W // 2
XP = np.clip(CX + XS, 0, W - 1)
XBP = np.clip(CX - XS, 0, W - 1)
YP = np.clip(CX + YS, 0, W - 1)
KERNELS = {r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)) for r in range(0, 11, 1)}


def load(p):
    a = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    return (a > 127) if a is not None else None


F0 = load(SRC / "pose_normalized_mask_consensus.png")
S0 = load(SRC / "sideback/lateral_mask_consensus.png")
B0 = load(SRC / "sideback/espalda_mask_consensus.png")


def carve(f, s, b):
    occ = f[:, XP][:, None, :] & b[:, XBP][:, None, :] & s[:, YP][:, :, None]
    lab, n = ndimage.label(occ)
    if n:
        sz = np.bincount(lab.ravel()); sz[0] = 0
        occ = lab == int(sz.argmax())
    return occ


def project_iou(occ, f, s, b):
    fp = np.zeros((H, W), bool); bp = np.zeros((H, W), bool); sp = np.zeros((H, W), bool)
    zz, yy, xx = np.nonzero(occ)
    # z, y(depth), x(horizontal)
    for z in np.unique(zz):
        m = zz == z
        # Rellenar el intervalo ocupado de cada fila: si no, los huecos entre
        # centros de vóxeles (paso 4 px) se contarían como fallo de silueta.
        xv = XS[xx[m]]; yv = YS[yy[m]]
        def span(a, b):
            return np.arange(max(0, int(a)), min(W - 1, int(b)) + 1)
        fp[z, np.clip(span(CX + xv.min(), CX + xv.max()), 0, W - 1)] = True
        bx = np.sort(CX - xv)
        bp[z, np.clip(span(bx.min(), bx.max()), 0, W - 1)] = True
        sp[z, np.clip(span(CX + yv.min(), CX + yv.max()), 0, W - 1)] = True

    def iou(a, t):
        u = int((a | t).sum()); return float((a & t).sum()) / u if u else 0.0
    return {"front": iou(fp, f), "lateral": iou(sp, s), "back": iou(bp, b)}, (fp, sp, bp)


def evaluate(rf, rs, rb):
    f = cv2.dilate(F0.astype(np.uint8), KERNELS[rf]).astype(bool) if rf else F0
    s = cv2.dilate(S0.astype(np.uint8), KERNELS[rs]).astype(bool) if rs else S0
    b = cv2.dilate(B0.astype(np.uint8), KERNELS[rb]).astype(bool) if rb else B0
    occ = carve(f, s, b)
    ious, projs = project_iou(occ, F0, S0, B0)
    return float(np.mean(list(ious.values()))), occ, ious


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # línea base r=0
    score0, occ0, iou0 = evaluate(0, 0, 0)
    best = ((0, 0, 0), score0, occ0, iou0)
    trials = [{"rf": 0, "rs": 0, "rb": 0, "mean_iou": score0, "iou": iou0}]
    # ascenso por coordenadas: cada radio solo crece; presupuesto fijo 3 pasadas.
    r = [0, 0, 0]
    for _ in range(3):
        improved = False
        for k in range(3):
            for cand in range(r[k] + 1, 11):
                rr = list(r); rr[k] = cand
                sc, occ, iou = evaluate(*rr)
                trials.append({"rf": rr[0], "rs": rr[1], "rb": rr[2], "mean_iou": sc, "iou": iou})
                if sc > best[1] + 1e-9:
                    best = (tuple(rr), sc, occ, iou); r = rr; improved = True
                else:
                    break
        if not improved:
            break
    (rf, rs, rb), sc, occ, iou = best
    zz, yy, xx = np.nonzero(occ)
    baseline = {"radii": [0, 0, 0], "mean_iou": score0, "iou": iou0, "occupied_voxels": int(occ0.sum())}
    result = {
        "schema": "trazo.multiview_calibration/1",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CALIBRACION_TOLERANCIA_EJECUTADA / EXPLORATORIA / NO_VALIDACION_INDEPENDIENTE",
        "method": "ascenso por coordenadas de radio de dilatación morfológica por vista (0..10 px) sobre consenso normalizado y carving con mayor componente; IoU contra máscaras originales sin dilatar",
        "step_px": STEP, "baseline": baseline,
        "best": {"radii_px": {"front": rf, "lateral": rs, "back": rb}, "mean_iou": sc, "iou": iou, "occupied_voxels": int(occ.sum()), "bbox_px": {"x": [int(XS[xx].min()), int(XS[xx].max())], "depth": [int(YS[yy].min()), int(YS[yy].max())], "z_rows": [int(zz.min()), int(zz.max())]}},
        "improvement": {"mean_iou_abs": sc - score0, "mean_iou_pct": (100.0 * (sc - score0) / score0 if score0 else None)},
        "search": {"trials": len(trials), "max_radius_px": 10, "trials_log": trials},
        "limitations": ["Búsqueda sobre los mismos datos; no hay holdout independiente y la dilatación puede compensar desalineación real.", "Las siluetas provienen de consensos globales normalizados; mezclan poses y solo miden tronco.", "Es un prototipo calibrado para seguir; no es base aprobada, no valida R1–R7 y no modifica T3."],
        "geometry_changed": False, "measurement_fit": False,
    }
    (OUT / "calibration_summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    np.savez_compressed(OUT / "calibrated_voxel_grid.npz", occ=occ, x_px=XS.astype(np.int16), depth_px=YS.astype(np.int16))
    # proyecciones del mejor para inspección
    _, (fp, sp, bp) = project_iou(occ, F0, S0, B0)
    for n, a in [("front", fp), ("lateral", sp), ("back", bp)]:
        cv2.imwrite(str(OUT / f"projection_{n}.png"), a.astype(np.uint8) * 255)
    print("MULTIVIEW_CALIBRATION_OK", json.dumps({"baseline": baseline, "best": result["best"], "trials": len(trials)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
