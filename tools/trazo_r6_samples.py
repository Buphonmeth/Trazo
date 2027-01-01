#!/usr/bin/env python3
"""Mide la escalera R6 (breast-dist-decr) con roto homogéneo y selecciona dosis válida por referencias."""
from __future__ import annotations
import cv2, json, os
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "docs/references/r6_samples/R6_SAMPLES_BLEND.json"
REF = ROOT / "docs/references/breast_separation_reference_metrics.json"
OUT = ROOT / "docs/references/r6_samples/R6_SAMPLES.json"
MEDIA = ROOT / "docs/media/3d/r6_samples"
ROI = (340, 360, 560, 440)


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    from rtmlib import Wholebody
    reg = json.loads(REG.read_text(encoding="utf-8")); ref = json.loads(REF.read_text(encoding="utf-8")); poses = ref["poses"]; valid_ref = {k: v for k, v in poses.items() if isinstance(v, dict) and "separation_over_shoulder" in v and k != "07_arrodillada_lago"}; shv = [v["separation_over_shoulder"] for v in valid_ref.values()]; tov = [v["separation_over_torso"] for v in valid_ref.values()]
    shmed = float(np.median(shv)); tomed = float(np.median(tov)); shmin, shmax = min(shv), max(shv); tomin, tomax = min(tov), max(tov)
    wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu"); x0, y0, x1, y1 = ROI; measured = []
    for s in reg["samples"]:
        imp = ROOT / s["render"]; im = cv2.imread(str(imp)); a = cv2.cvtColor(im, cv2.COLOR_BGR2Lab)[:, :, 1].astype(np.float32); ra = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 3.0); mx = maximum_filter(ra, size=31); ys, xs = np.where(ra == mx); cand = sorted([(float(ra[y, x]), int(x + x0), int(y + y0)) for x, y in zip(xs, ys)], reverse=True); peaks = []
        for v, x, y in cand:
            if all(abs(x - p[1]) > 40 for p in peaks): peaks.append((v, x, y))
            if len(peaks) == 2: break
        peaks = sorted(peaks, key=lambda p: p[1]); c1, c2 = (peaks[0][1], peaks[0][2]), (peaks[1][1], peaks[1][2]); sep = abs(c2[0] - c1[0]); ymid = int(round((c1[1] + c2[1]) / 2))
        kp, sc = wb(im); k = np.asarray(kp[0]); scs = np.asarray(sc[0]); sw = float(np.linalg.norm(k[5] - k[6])); bg = im[5, 5].astype(float); diff = np.linalg.norm(im.astype(float) - bg, axis=2); m = diff > 18; row = np.where(m[ymid])[0]; splits = np.where(np.diff(row) > 1)[0]; runs = [(int(row[a0]), int(row[b0]), int(row[b0] - row[a0] + 1)) for a0, b0 in zip(np.r_[0, splits + 1], np.r_[splits, len(row) - 1])]; center = next((r for r in runs if r[0] <= im.shape[1] // 2 <= r[1]), None); torso = center[2] if center else None; sh = round(sep / sw, 4); tt = round(sep / torso, 4) if torso else None
        rec = {"dose": s["dose"], "key_value_applied": s["key_value_applied"], "render": s["render"], "areola_centers_px": [list(c1), list(c2)], "peak_lab_a": [round(peaks[0][0], 3), round(peaks[1][0], 3)], "center_separation_px": sep, "rtmw_shoulders_px": round(sw, 3), "rtmw_shoulder_scores": [round(float(scs[5]), 4), round(float(scs[6]), 4)], "torso_central_run_px": torso, "sep_over_shoulder": sh, "sep_over_torso_central": tt, "primary_in_range": shmin <= sh <= shmax, "secondary_in_range": tt is not None and tomin <= tt <= tomax, "both_in_range": (shmin <= sh <= shmax) and (tt is not None and tomin <= tt <= tomax), "mesh_deltas": s["mesh_deltas"], "mesh_metrics": s["mesh_metrics"]}; measured.append(rec); print("R6_SAMPLE_MEASURED", json.dumps({k: rec[k] for k in ("dose", "center_separation_px", "rtmw_shoulders_px", "torso_central_run_px", "sep_over_shoulder", "sep_over_torso_central", "both_in_range")}, ensure_ascii=False), flush=True)
    valid = [r for r in measured if r["both_in_range"]]; selected = min(valid, key=lambda r: r["dose"]) if valid else None
    mesh_guards = None
    if selected:
        d = selected["mesh_deltas"]; delta = {k: d[k]["delta_mm"] for k in d}; r4 = abs(delta["waist_width_m"]) <= .1 and abs(delta["waist_depth_m"]) <= .1; hip_growths = [delta["glute_projection_back_m"], delta["thigh_width_m"], delta["calf_width_m"], delta["bust_width_m"]]; hip_largest = delta["hip_width_m"] > max(hip_growths); other_ok = all(delta[k] >= -.1 for k in ("glute_projection_back_m", "thigh_width_m", "calf_width_m"))
        mesh_guards = {"R4_waist_le_0_1mm": bool(r4), "R5_hip_width_is_largest": bool(hip_largest), "other_hard_not_worse_0_1mm": bool(other_ok), "all_ok": bool(r4 and not hip_largest and other_ok), "delta_mm": delta}
    any_ok = selected is not None and mesh_guards and mesh_guards["all_ok"]
    out = {"schema": "trazo.r6_samples/1", "generated_at": now(), "status": "R6_MUESTRAS_DENTRO_DE_RANGO" if any_ok else ("R6_MUESTRAS_SIN_DOSIS_QUE_CUMPLA" if not valid else "R6_MUESTRA_RECHAZADA_POR_MALLA"), "source_blend_registry": "docs/references/r6_samples/R6_SAMPLES_BLEND.json", "reference_ranges": {"sep_over_shoulder": {"median": round(shmed, 4), "min": round(shmin, 4), "max": round(shmax, 4), "n": len(valid_ref)}, "sep_over_torso": {"median": round(tomed, 4), "min": round(tomin, 4), "max": round(tomax, 4), "n": len(valid_ref)}}, "samples": measured, "selection_rule": "menor dosis breast-dist-decr que cumpla simultáneamente sep_over_shoulder en rango [.707,.843] y sep_over_torso en [.394,.637], y luego guard R4/R5 por malla; no se cambia la regla tras ver resultados", "valid_both_in_range_doses": [r["dose"] for r in valid], "selected_sample": selected, "mesh_guards": mesh_guards, "decision": {"selected_dose": selected["dose"] if selected else None, "r6_measurement_in_range": bool(valid), "mesh_guard_pass": bool(any_ok), "R6_validated": False, "note": "in-range por dos ratios y malla pass es evidencia para revisión; no valida R6 ni R1–R6; no aplica morph a canónica"}, "approval": {"R6_validated": False, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    # hoja de recortes de pecho/candidatos, 4 columnas
    tile_w, tile_h = 360, 270; cols = 4; rows = (len(measured) + cols - 1) // cols; gap = 12; header = 70; cell_h = tile_h + 42; sheet = Image.new("RGB", (cols * (tile_w + gap) + gap, header + rows * cell_h), (24, 27, 34)); dr = ImageDraw.Draw(sheet); 
    try: fp = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 17); small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
    except Exception: fp = small = ImageFont.load_default()
    dr.text((gap, 10), "Trazo · muestras R6 breast-dist-decr · dosis y ratios homogéneos vs referencias · NO APROBADO", fill=(255, 195, 90), font=fp)
    for i, r in enumerate(measured):
        im = Image.open(ROOT / r["render"]).convert("RGB"); crop = im.crop((250, 220, 650, 520)).resize((tile_w, tile_h), Image.LANCZOS); x = gap + (i % cols) * (tile_w + gap); y = header + (i // cols) * cell_h; sheet.paste(crop, (x, y)); col = (110, 230, 150) if r["both_in_range"] else (255, 130, 100); dr.text((x, y + tile_h + 2), f"dose {r['dose']:.4f} · sep/sh {r['sep_over_shoulder']:.4f} · sep/torso {r['sep_over_torso_central']:.4f} · {'OK' if r['both_in_range'] else 'out'}", fill=col, font=small)
    sheetp = MEDIA / "r6_samples_sheet.png"; sheet.save(sheetp); out["sheet"] = str(sheetp.relative_to(ROOT)).replace("\\", "/"); OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("R6_SAMPLES_OK", json.dumps({"status": out["status"], "valid_both_doses": out["valid_both_in_range_doses"], "selected": selected["dose"] if selected else None, "mesh_guards": mesh_guards, "sheet": out["sheet"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
