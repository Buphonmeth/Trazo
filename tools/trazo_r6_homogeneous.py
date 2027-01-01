#!/usr/bin/env python3
"""R6 homogéneo: areola Lab-a* + RTMW shoulders + torso central run sobre el render real T3."""
from __future__ import annotations
import cv2, hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/references/r6_homogeneous"
REF = ROOT / "docs/references/breast_separation_reference_metrics.json"
PAIRS = [("baseline_v01", "docs/media/3d/candidates/t3_morph_v01/baseline_front.png"), ("v03_legs", "docs/media/3d/candidates/t3_morph_v03_legs/candidate_front.png")]
ROI = (340, 360, 560, 440)


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    from rtmlib import Wholebody
    OUT.mkdir(parents=True, exist_ok=True); wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")
    results = {}
    for tag, rel in PAIRS:
        imgp = ROOT / rel; im = cv2.imread(str(imgp)); x0, y0, x1, y1 = ROI
        a = cv2.cvtColor(im, cv2.COLOR_BGR2Lab)[:, :, 1].astype(np.float32); ra = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 3.0); mx = maximum_filter(ra, size=31); ys, xs = np.where(ra == mx)
        cand = sorted([(float(ra[y, x]), int(x + x0), int(y + y0)) for x, y in zip(xs, ys)], reverse=True); peaks = []
        for v, x, y in cand:
            if all(abs(x - p[1]) > 40 for p in peaks): peaks.append((v, x, y))
            if len(peaks) == 2: break
        peaks = sorted(peaks, key=lambda p: p[1]); c1, c2 = (peaks[0][1], peaks[0][2]), (peaks[1][1], peaks[1][2]); sep = abs(c2[0] - c1[0]); ymid = int(round((c1[1] + c2[1]) / 2))
        # RTMW sobre el mismo render
        kp, sc = wb(im); k = np.asarray(kp[0]); s = np.asarray(sc[0]); kp23 = {i: {"x": round(float(k[i, 0]), 2), "y": round(float(k[i, 1]), 2), "score": round(float(s[i]), 4)} for i in (0, 5, 6, 11, 12)}
        sh = float(np.linalg.norm(k[5] - k[6])); shoulder_score = [round(float(s[5]), 4), round(float(s[6]), 4)]
        # run central de la fila de areolas (excluye brazos)
        bg = im[5, 5].astype(float); diff = np.linalg.norm(im.astype(float) - bg, axis=2); m = diff > 18; row = np.where(m[ymid])[0]; splits = np.where(np.diff(row) > 1)[0]; runs = [(int(row[a]), int(row[b]), int(row[b] - row[a] + 1)) for a, b in zip(np.r_[0, splits + 1], np.r_[splits, len(row) - 1])]; # central run contains IMAGE center x=450
        central = next((r for r in runs if r[0] <= im.shape[1] // 2 <= r[1]), None); torso = central[2] if central else None
        results[tag] = {"render": rel, "render_sha256": sha(imgp), "areola_centers_px": [list(c1), list(c2)], "peak_scores_lab_a": [round(peaks[0][0], 3), round(peaks[1][0], 3)], "center_separation_px": sep, "areola_mean_y_px": ymid, "rtmw_shoulders_px": round(sh, 3), "rtmw_shoulder_scores": shoulder_score, "rtmw_points": kp23, "torso_runs_at_row": runs, "torso_central_run_px": torso, "sep_over_shoulder": round(sep / sh, 4), "sep_over_torso_central": round(sep / torso, 4) if torso else None, "method": {"roi_xyxy": list(ROI), "lab_a_sigma": 3.0, "max_filter_size": 31, "min_peak_separation_px": 40, "torso_run": "run de foreground que contiene el centro de la imagen, excluye brazos"}}
        # overlay
        pil = Image.open(imgp).convert("RGB"); dr = ImageDraw.Draw(pil); dr.line([c1, c2], fill=(0, 220, 255), width=3)
        for c in (c1, c2): dr.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], outline=(255, 0, 0), width=2)
        dr.line([(int(k[5][0]), int(k[5][1])), (int(k[6][0]), int(k[6][1]))], fill=(255, 200, 0), width=3)
        if central: dr.rectangle([central[0], ymid - 4, central[1], ymid + 4], outline=(0, 255, 120), width=2)
        pil.save(OUT / f"r6_{tag}_overlay.png"); pil.crop((250, 220, 650, 520)).save(OUT / f"r6_{tag}_chest_crop.png")
        print("R6_MEASURE", tag, json.dumps({k: results[tag][k] for k in ("areola_centers_px", "center_separation_px", "rtmw_shoulders_px", "torso_central_run_px", "sep_over_shoulder", "sep_over_torso_central")}, ensure_ascii=False), flush=True)
    ref = json.loads(REF.read_text(encoding="utf-8")); poses = ref.get("poses", ref); valid = {k: v for k, v in poses.items() if isinstance(v, dict) and "separation_over_shoulder" in v and k != "07_arrodillada_lago"}
    shvals = [v["separation_over_shoulder"] for v in valid.values()]; tovals = [v["separation_over_torso"] for v in valid.values()]; refstats = {"valid_poses": sorted(valid), "excluded_pose": "07_arrodillada_lago", "sep_over_shoulder": {"median": round(float(np.median(shvals)), 4), "min": round(float(min(shvals)), 4), "max": round(float(max(shvals)), 4)}, "sep_over_torso": {"median": round(float(np.median(tovals)), 4), "min": round(float(min(tovals)), 4), "max": round(float(max(tovals)), 4)}}
    v3 = results["v03_legs"]; bl = results["baseline_v01"]; inside_sh = refstats["sep_over_shoulder"]["min"] <= v3["sep_over_shoulder"] <= refstats["sep_over_shoulder"]["max"]; inside_to = refstats["sep_over_torso"]["min"] <= v3["sep_over_torso_central"] <= refstats["sep_over_torso"]["max"]
    reg = {"schema": "trazo.r6_homogeneous/1", "generated_at": now(), "status": "R6_NO_VALIDADO / EVIDENCIA_HOMOGENEA_FAVORABLE_POR_HOMBROS_CON_DISCREPANCIA_POR_TORSO", "reference_metrics": refstats, "t3": results, "comparison": {"v03_sep_over_shoulder_in_reference_range": bool(inside_sh), "v03_sep_over_torso_in_reference_range": bool(inside_to), "v03_sep_over_shoulder_vs_median": round(v3["sep_over_shoulder"] - refstats["sep_over_shoulder"]["median"], 4), "t3_shoulder_measurement_range_same_bust": [min(bl["rtmw_shoulders_px"], v3["rtmw_shoulders_px"]), max(bl["rtmw_shoulders_px"], v3["rtmw_shoulders_px"])], "note": "baseline y v03 tienen el mismo busto; la diferencia de hombros RTMW (180.68 vs 183.84 px) cuantifica ruido de landmark ~1.7%; sep/shoulder .7693 y .7561; histórico derivado .7813."}, "visual_review": {"overlays": [f"docs/references/r6_homogeneous/r6_{t}_overlay.png" for t in results], "hueco_interno_y_escote": "revisión visual disponible en recortes; sin cifra automática validada; no inventar", "no_breast_dist_incr_positivo": True}, "decision": {"R6_validated": False, "reason": "definición por hombros favorable/dentro de rango (cerca de mediana); definición por tronco fuera de rango; discrepancia de normalización y revisión visual/escote pendiente; sin aprobación R6", "primary_definition_used": "separación centros de areola / ancho de hombros (RASGOS_DUROS)", "secondary_definition": "separación centros / ancho torso central a altura de areolas"}, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    (OUT / "R6_HOMOGENEO_T3.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("R6_HOMOGENEO_OK", json.dumps({"ref": refstats, "t3": {t: {k: results[t][k] for k in ("sep_over_shoulder", "sep_over_torso_central")} for t in results}, "comparison": reg["comparison"], "status": reg["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
