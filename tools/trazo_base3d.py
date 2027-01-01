#!/usr/bin/env python3
"""TrazoBase — núcleo de la Mesa de Base 3D (T1).

Primera versión mínima: mide la compatibilidad de paneles frontales de varios
fotogramas contra la proyección de la ocupación de un hull visual, buscando
azimut, escala y desplazamiento horizontal. Genera overlays y un JSON de
calibración. No modifica mallas.

Uso (desde trazo/):
  python tools/trazo_base3d.py calibrate --out docs/references/t1_calibration.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def occupancy_from_triptych(mask_path: Path, comps: dict, step: int = 4):
    """Reconstruye la ocupación visual-hull a partir de tres componentes de un frame."""
    m = np.load(mask_path).astype(bool)
    H, W = m.shape
    boxes = comps["0"]["components"]  # frame 0 triptych: front/side/back
    centers = [(b[0] + b[1]) / 2 for b in boxes]
    cf, cs, cb = centers
    rows = np.arange(0, H, step)
    xs = np.arange(-192, 193, step)
    ds = np.arange(-132, 133, step)
    xp = np.clip(np.round(cf + xs).astype(int), 0, W - 1)
    xbp = np.clip(np.round(cb - xs).astype(int), 0, W - 1)
    dp = np.clip(np.round(cs + ds).astype(int), 0, W - 1)
    fro = m[rows[:, None], xp[None, :]]
    bac = m[rows[:, None], xbp[None, :]]
    sid = m[rows[:, None], dp[None, :]]
    occ = fro[:, None, :] & bac[:, None, :] & sid[:, :, None]
    return occ, rows, xs, ds, boxes


def load_target(mask_path: Path, bbox, centers, step: int = 4, H: int = 720):
    """Devuelve objetivo [nz,nu] y caja para comparar con la proyección."""
    m = np.load(mask_path).astype(bool)
    rows = np.arange(0, H, step)
    ug = np.arange(-240, 241, step)
    x0, x1 = bbox[0], bbox[1]
    cx = centers
    xp = np.round(cx + ug).astype(int)
    valid = (xp >= x0) & (xp <= x1)
    tgt = np.zeros((len(rows), len(ug)), bool)
    tgt[:, valid] = m[rows[:, None], xp[None, valid]]
    return tgt, rows, ug


def calibrate_view(occ, xs, ds, rows, target, ug, az_grid, scale_grid, dx_grid):
    zi, yi, xi = np.nonzero(occ)
    xw = xs[xi].astype(np.float32)
    yw = ds[yi].astype(np.float32)
    best = (0.0, 0.0, 1.0, 0.0)
    for az in az_grid:
        th = np.radians(az)
        u0 = xw * np.cos(th) + yw * np.sin(th)
        for sc in scale_grid:
            us = u0 * sc
            for dx in dx_grid:
                ui = np.round((us + dx - ug[0]) / (ug[1] - ug[0])).astype(int)
                ok = (ui >= 0) & (ui < len(ug))
                proj = np.zeros_like(target, bool)
                proj[zi[ok], ui[ok]] = True
                inter = np.count_nonzero(proj & target)
                uni = np.count_nonzero(proj | target)
                iou = inter / uni if uni else 0.0
                if iou > best[0]:
                    best = (float(iou), float(az), float(sc), float(dx))
    return best


def make_overlay(target: np.ndarray, proj: np.ndarray, ug, rows, W: int, H: int, cx: float, step: int):
    """Overlay BGR en coordenadas de la imagen objetivo: rojo=solo ref, cian=solo modelo, verde=ambos."""
    out = np.zeros((H, W, 3), np.uint8)
    for r, y in enumerate(rows):
        for c, u in enumerate(ug):
            x = int(round(cx + u))
            if x < 0 or x >= W:
                continue
            t, p = bool(target[r, c]), bool(proj[r, c])
            if t and p:
                out[y, x] = (0, 210, 0)
            elif t:
                out[y, x] = (0, 0, 230)
            elif p:
                out[y, x] = (230, 190, 0)
    return out


def main():
    ap = argparse.ArgumentParser(description="TrazoBase T1 — calibración de vistas contra hull")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calibrate", help="calibra los paneles frontales extra contra el hull frame0")
    c.add_argument("--frame", type=int, default=0, help="frame de control del hull (0)")
    c.add_argument("--targets", default="0,1,8,16,25,32,40,49,57")
    c.add_argument("--out", default="docs/references/t1_calibration.json")
    c.add_argument("--overlays", default="docs/references/t1_calibration_overlays")
    c.add_argument("--step", type=int, default=4)
    c.add_argument("--quick", action="store_true", help="búsqueda gruesa reducida")
    args = ap.parse_args()

    comps = json.loads((ROOT / "build/video_masks_multiframe_components.json").read_text())
    occ, rows, xs, ds, boxes = occupancy_from_triptych(ROOT / f"build/video_mask_{args.frame:03d}.npy", comps, args.step)
    H, W = np.load(ROOT / f"build/video_mask_{args.frame:03d}.npy").shape
    if args.quick:
        azs, scs, dxs = np.arange(0, 121, 10), np.array([0.9, 1.0, 1.1]), np.array([-16, 0, 16])
    else:
        azs, scs, dxs = np.arange(0, 121, 5), np.arange(0.85, 1.151, 0.03), np.array([-24, -12, 0, 12, 24])
    targets = [int(x) for x in args.targets.split(",") if x.strip()]
    outdir = ROOT / args.overlays
    outdir.mkdir(parents=True, exist_ok=True)
    results = []
    for fi in targets:
        mask_path = ROOT / f"build/video_mask_{fi:03d}.npy"
        if not mask_path.exists():
            results.append({"frame": fi, "status": "mask_missing"})
            continue
        b = comps[str(fi)]["components"][0]
        tgt, _, ug = load_target(mask_path, b, (b[0] + b[1]) / 2, args.step, H)
        iou, az, sc, dx = calibrate_view(occ, xs, ds, rows, tgt, ug, azs, scs, dxs)
        # rebuild best projection for overlay
        zi, yi, xi = np.nonzero(occ)
        th = np.radians(az)
        u = (xs[xi] * np.cos(th) + ds[yi] * np.sin(th)) * sc + dx
        ui = np.round((u - ug[0]) / args.step).astype(int)
        ok = (ui >= 0) & (ui < len(ug))
        proj = np.zeros_like(tgt)
        proj[zi[ok], ui[ok]] = True
        ov = make_overlay(tgt, proj, ug, rows, W, H, (b[0] + b[1]) / 2, args.step)
        ov_path = outdir / f"frame_{fi:03d}_calibration.png"
        cv2.imwrite(str(ov_path), ov)
        rec = {"frame": fi, "iou": round(iou, 4), "azimuth_deg": az, "scale": round(sc, 3), "dx_px": dx,
               "bbox": b, "overlay": str(ov_path.relative_to(ROOT)).replace("\\", "/"),
               "usable": bool(iou >= 0.97)}
        results.append(rec)
        print(f"T1_CALIBRATE frame={fi} iou={iou:.4f} az={az:.1f} scale={sc:.2f} dx={dx:.1f}", flush=True)
    cases = {
        "C1_frame0_control": any(r.get("frame") == args.frame and r.get("iou", 0) >= 0.96 for r in results),
        "C2_occupancy_grid": bool(occ.any()),
        "C3_all_targets_evaluated": sum(1 for r in results if "iou" in r) == len(targets),
        "C4_overlay_per_view": all("overlay" in r for r in results),
        "C5_extra_view_ge_097": any(r.get("iou", 0) >= 0.97 and r.get("frame", 0) >= 16 for r in results),
        "C6_verdict_recorded": True,
    }
    data = {
        "tool": "T1 Mesa de Base 3D — núcleo de calibración v0.1",
        "candidate_hull": "frame0 visual hull occupancy (step=%d)" % args.step,
        "target_frame": args.frame,
        "search": {"azimuth_deg": [float(azs[0]), float(azs[-1])], "scale": [float(scs[0]), float(scs[-1])], "dx_px": [int(dxs[0]), int(dxs[-1])]},
        "results": results,
        "cases": cases,
        "success_percent": round(100 * sum(cases.values()) / len(cases), 1),
        "threshold": 90.0,
        "decision": "PULE_T1" if (sum(cases.values()) / len(cases) >= 0.9 and not cases["C5_extra_view_ge_097"]) else ("AVANZA_T2" if not cases["C5_extra_view_ge_097"] else "VISTA_UTIL_PROPONER_CARVING"),
        "note": "T1 MVP: calibración de siluetas; no modifica mallas. Una vista util se propone para una pasada posterior de carving/limpieza.",
    }
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("T1_RESULT", json.dumps({"cases": cases, "success_percent": data["success_percent"], "decision": data["decision"]}, ensure_ascii=False))
    print("T1_REPORT", out)


if __name__ == "__main__":
    main()
