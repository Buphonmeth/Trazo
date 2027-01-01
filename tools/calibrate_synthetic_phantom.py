#!/usr/bin/env python3
"""Calibración sintética: 24 vistas ortográficas del phantom 3D local vs medición local.

Verdad = alpha del render del modelo 3D conocido (misma pose, cámara/escala).
Medida = TrazoMeasure.exe local BiRefNet ONNX CPU. No se usa alpha para corregir la medida.
Produce: inputs compuestos, máscaras GT/medidas, JSON/NPZ/CSV de calibración y errores.
"""
from __future__ import annotations
import csv, hashlib, json, math, subprocess
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RENDERS = ROOT / "docs/references/synthetic_calibration/renders"
OUT = ROOT / "docs/references/synthetic_calibration"
INP = OUT / "inputs"; GTM = OUT / "gt_masks"; MM = OUT / "measured_masks"; MJ = OUT / "measured_jsons"
MEASURE = ROOT / "dist/measure/TrazoMeasure.exe"; MODEL = ROOT / "dist/measure/birefnet-general-lite.onnx"
PHANTOM_BLEND = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
NROWS = 401


def sha(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def rel(p: Path):
    try: return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception: return str(p)


def runs_of(row):
    a = np.r_[False, row.astype(bool), False].astype(np.int8); d = np.diff(a)
    s = np.where(d == 1)[0]; e = np.where(d == -1)[0] - 1
    return [(int(x), int(y)) for x, y in zip(s, e)]


def widths_at_rows(mask):
    ys, xs = np.where(mask)
    if len(xs) == 0: return None, np.zeros(NROWS, np.float32), np.zeros(NROWS, np.float32)
    bx = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]; h = bx[3] - bx[1]
    total = np.zeros(NROWS, np.float32); outer = np.zeros(NROWS, np.float32)
    for i in range(NROWS):
        y = int(round(bx[1] + h * i / (NROWS - 1))); rr = runs_of(mask[y])
        if rr:
            total[i] = sum(b - a + 1 for a, b in rr); outer[i] = max(b for a, b in rr) - min(a for a, b in rr) + 1
    return bx, total, outer


def boundary(mask):
    u = mask.astype(np.uint8); er = cv2.erode(u, np.ones((3, 3), np.uint8), iterations=1) > 0
    return (u > 0) & ~er


def boundary_stats(gt, measured):
    bg, bm = boundary(gt), boundary(measured)
    if not bg.any() or not bm.any(): return None, None
    dt_g = cv2.distanceTransform((~bg).astype(np.uint8), cv2.DIST_L2, 5); dt_m = cv2.distanceTransform((~bm).astype(np.uint8), cv2.DIST_L2, 5)
    errs = np.r_[dt_g[bm], dt_m[bg]]
    return float(np.median(errs)), float(np.percentile(errs, 95))


def main():
    for d in (INP, GTM, MM, MJ): d.mkdir(parents=True, exist_ok=True)
    renders = sorted(RENDERS.glob("az*_rgba.png"))
    if not renders: raise SystemExit("No hay renders; ejecuta tools/render_calibration_phantom.py")
    views = []; widths = {"gt_total": [], "meas_total": [], "gt_outer": [], "meas_outer": []}; azimuths = []
    for rp in renders:
        az = int(rp.name[2:5]); azimuths.append(az); im = Image.open(rp).convert("RGBA"); arr = np.asarray(im); alpha = arr[:, :, 3] > 127
        rgb = Image.new("RGB", im.size, (210, 210, 210)); rgb.paste(im.convert("RGB"), (0, 0), im.split()[3])
        inp = INP / f"az{az:03d}_input.png"; rgb.save(inp)
        gt_p = GTM / f"az{az:03d}_alpha.png"; Image.fromarray((alpha.astype(np.uint8) * 255)).save(gt_p)
        mm = MM / f"az{az:03d}_measured.bmp"; mj = MJ / f"az{az:03d}_measure.json"
        r = subprocess.run([str(MEASURE), str(MODEL), str(inp), str(mm), str(mj)], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        if r.returncode != 0: raise SystemExit(f"TrazoMeasure falló az{az}: {r.stdout.decode('utf-8','replace')[-800:]}")
        measured = cv2.imread(str(mm), cv2.IMREAD_GRAYSCALE) > 127
        inter = int((alpha & measured).sum()); union = int((alpha | measured).sum()); iou = inter / union if union else None
        bmed, bp95 = boundary_stats(alpha, measured)
        gtb, gtt, gto = widths_at_rows(alpha); mb, mt, mo = widths_at_rows(measured)
        widths["gt_total"].append(gtt); widths["meas_total"].append(mt); widths["gt_outer"].append(gto); widths["meas_outer"].append(mo)
        diff = mt - gtt; valid = (gtt > 0) | (mt > 0)
        wmae = float(np.mean(np.abs(diff[valid]))) if valid.any() else None; wbias = float(np.mean(diff[valid])) if valid.any() else None
        wp95 = float(np.percentile(np.abs(diff[valid]), 95)) if valid.any() else None
        views.append({"azimuth_deg": az, "render_rgba": rel(rp), "input": rel(inp), "gt_alpha_mask": rel(gt_p), "measured_mask": rel(mm), "measure_json": rel(mj),
                      "iou": round(iou, 6) if iou is not None else None, "boundary_median_px": round(bmed, 4) if bmed is not None else None, "boundary_p95_px": round(bp95, 4) if bp95 is not None else None,
                      "gt_foreground_px": int(alpha.sum()), "measured_foreground_px": int(measured.sum()), "foreground_delta_pct": round(100.0 * (measured.sum() - alpha.sum()) / max(1, alpha.sum()), 4),
                      "gt_bbox": gtb, "measured_bbox": mb, "width_mae_px": round(wmae, 4) if wmae is not None else None, "width_bias_px": round(wbias, 4) if wbias is not None else None, "width_p95_abs_px": round(wp95, 4) if wp95 is not None else None})
        print("CALIB_VIEW", az, "iou", round(iou, 4), "bmed", round(bmed, 2), "wmae", round(wmae, 2), flush=True)
    widths = {k: np.asarray(v, np.float32) for k, v in widths.items()}
    # Inferencia multi-vista por elipse: (w/2)^2 = a^2 cos^2(theta) + b^2 sin^2(theta)
    th = np.radians(np.asarray(azimuths, float)); A = np.c_[np.cos(th) ** 2, np.sin(th) ** 2]; idx0 = int(np.argmin(np.abs(np.asarray(azimuths) - 0))); idx90 = int(np.argmin(np.abs(np.asarray(azimuths) - 90)))
    ellipse = []
    for pct in range(5, 96, 5):
        i = int(round(pct * (NROWS - 1) / 100)); w = widths["meas_outer"][:, i].astype(float); ok = w > 0
        if ok.sum() < 4: ellipse.append({"pct_height": pct, "fit": False, "reason": "few_positive_widths"}); continue
        y = (w[ok] / 2.0) ** 2; sol = np.linalg.lstsq(A[ok], y, rcond=None)[0]; a2, b2 = max(0.0, float(sol[0])), max(0.0, float(sol[1])); a, b = math.sqrt(a2), math.sqrt(b2)
        pred = 2 * np.sqrt(np.maximum(0, A @ np.array([a2, b2]))); sse = float(np.sum((w[ok] - pred[ok]) ** 2)); sst = float(np.sum((w[ok] - w[ok].mean()) ** 2)); r2 = 1 - sse / sst if sst > 0 else None
        gt_front = float(widths["gt_outer"][idx0, i]); gt_side = float(widths["gt_outer"][idx90, i]); inf_front = 2 * a; inf_side = 2 * b
        ellipse.append({"pct_height": pct, "fit": True, "gt_front_width_px": round(gt_front, 3), "gt_sagittal_width_px": round(gt_side, 3), "inferred_front_width_px": round(inf_front, 3), "inferred_sagittal_width_px": round(inf_side, 3), "front_error_px": round(inf_front - gt_front, 3), "sagittal_error_px": round(inf_side - gt_side, 3), "r2_fit": round(r2, 4) if r2 is not None else None})
    good = [e for e in ellipse if e.get("fit")]
    def stat(key):
        a = np.asarray([abs(e[key]) for e in good], float); return {"n": len(a), "median_abs_px": round(float(np.median(a)), 3), "mean_abs_px": round(float(a.mean()), 3), "max_abs_px": round(float(a.max()), 3)} if len(a) else None
    # agregados de máscara
    ious = [v["iou"] for v in views if v["iou"] is not None]; bmeds = [v["boundary_median_px"] for v in views if v["boundary_median_px"] is not None]; bp95s = [v["boundary_p95_px"] for v in views if v["boundary_p95_px"] is not None]
    agg = {"iou": {"mean": round(float(np.mean(ious)), 5), "min": round(float(np.min(ious)), 5), "max": round(float(np.max(ious)), 5)}, "boundary_median_px": {"mean": round(float(np.mean(bmeds)), 3), "max": round(float(np.max(bmeds)), 3)}, "boundary_p95_px": {"mean": round(float(np.mean(bp95s)), 3), "max": round(float(np.max(bp95s)), 3)}, "width_mae_px": {"mean": round(float(np.mean([v["width_mae_px"] for v in views])), 3), "max": round(float(np.max([v["width_mae_px"] for v in views])), 3)}, "width_bias_px": {"mean": round(float(np.mean([v["width_bias_px"] for v in views])), 3), "min": round(float(np.min([v["width_bias_px"] for v in views])), 3), "max": round(float(np.max([v["width_bias_px"] for v in views])), 3)}}
    np.savez_compressed(OUT / "calibration_measurements.npz", azimuth_deg=np.asarray(azimuths, np.int16), gt_total_width=widths["gt_total"], meas_total_width=widths["meas_total"], gt_outer_width=widths["gt_outer"], meas_outer_width=widths["meas_outer"])
    with open(OUT / "view_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["azimuth_deg", "iou", "boundary_median_px", "boundary_p95_px", "gt_foreground_px", "measured_foreground_px", "foreground_delta_pct", "width_mae_px", "width_bias_px", "width_p95_abs_px"]); [w.writerow([v[k] for k in ["azimuth_deg", "iou", "boundary_median_px", "boundary_p95_px", "gt_foreground_px", "measured_foreground_px", "foreground_delta_pct", "width_mae_px", "width_bias_px", "width_p95_abs_px"]]) for v in views]
    with open(OUT / "ellipse_inference.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); keys = ["pct_height", "fit", "gt_front_width_px", "gt_sagittal_width_px", "inferred_front_width_px", "inferred_sagittal_width_px", "front_error_px", "sagittal_error_px", "r2_fit"]; w.writerow(keys); [w.writerow([e.get(k) for k in keys]) for e in ellipse]
    reg = {"schema": "trazo.synthetic_calibration_registry/1", "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "phantom": {"blend": rel(PHANTOM_BLEND), "blend_sha256": sha(PHANTOM_BLEND), "note": "MPFB T3 rigado usado SOLO como phantom de calibración 3D; NO es base anatómica aprobada ni mide R1–R6/R7", "camera": "orthographic orbit around Z; radius 5; center z=0.85353; ortho_scale=1.9; resolution 512x768; 24 azimuths every 15 degrees; pose fixed; samples 8"},
            "truth": "alpha del render RGBA (silueta geométrica del phantom)", "measurement": "TrazoMeasure.exe BiRefNet ONNX local CPU", "ai_local": True, "network_used": False, "view_count": len(views), "views": views,
            "aggregate": agg, "ellipse_inference": {"method": "w(theta)=2*sqrt(a^2 cos²θ+b² sin²θ) ajustado por mínimos cuadrados a anchuras EXTERIORES medidas en 24 azimuts; a,b semiejes aproximadamente frontal/sagital; θ=0 frente, θ=90 perfil; solo donde hay anchura", "levels_pct": list(range(5, 96, 5)), "front_error": stat("front_error_px"), "sagittal_error": stat("sagittal_error_px"), "rows": ellipse, "validity": "inferencia heurística de soporte transversal; el cuerpo no es una elipse perfecta y brazos/pose/ropa afectan; no es reconstrucción 3D ni medidas en mm"},
            "limitations": ["Phantom MPFB no validado contra R1–R6/R7; solo da una verdad geométrica sintética para medir el instrumento.", "La cámara es ortográfica de calibración; fotos reales pueden ser perspectiva, con ruido de segmentación y poses distintas.", "IoU/ancho comparan la silueta completa, incluida ropa/pelo/pose del phantom; no son medidas anatómicas internas.", "Un error pequeño en este phantom no demuestra que una base sea anatómicamente correcta; solo cuantifica la precisión del pipeline de silueta/anchura en condiciones controladas.", "measurement_fit sigue false; R1–R6 no validados; R7 0 aplicadas; no T8."],
            "files": {"inputs": "docs/references/synthetic_calibration/inputs", "gt_masks": "docs/references/synthetic_calibration/gt_masks", "measured_masks": "docs/references/synthetic_calibration/measured_masks", "width_arrays": "docs/references/synthetic_calibration/calibration_measurements.npz", "view_metrics": "docs/references/synthetic_calibration/view_metrics.csv", "ellipse_inference": "docs/references/synthetic_calibration/ellipse_inference.csv", "render_rgba": "docs/references/synthetic_calibration/renders"}}
    (OUT / "SYNTHETIC_CALIBRATION_REGISTRY.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SYNTHETIC_CALIBRATION_OK", json.dumps({"views": len(views), "iou_mean": agg["iou"]["mean"], "iou_min": agg["iou"]["min"], "boundary_p95_mean": agg["boundary_p95_px"]["mean"], "width_mae_mean": agg["width_mae_px"]["mean"], "width_bias_range": [agg["width_bias_px"]["min"], agg["width_bias_px"]["max"]], "ellipse_front_error": reg["ellipse_inference"]["front_error"], "ellipse_sagittal_error": reg["ellipse_inference"]["sagittal_error"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
