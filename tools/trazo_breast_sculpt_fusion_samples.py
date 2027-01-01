#!/usr/bin/env python3
"""Mide escala del control de origen mamario contra targets pose04 y guards."""
from __future__ import annotations
import cv2, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools")); import trazo_r6_cleft as cleftmod
REG = ROOT / "docs/references/breast_sculpt_fusion_v1/BREAST_SCULPT_FUSION_BLEND.json"
OUT = ROOT / "docs/references/breast_sculpt_fusion_v1/BREAST_SCULPT_FUSION_SAMPLES.json"
CHOICE = ROOT.parent / "refs_privadas/r6_user_choice.json"
MEDIA = ROOT / "docs/media/3d/breast_sculpt_fusion_v1"


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    from rtmlib import Wholebody
    reg = json.loads(REG.read_text(encoding="utf-8")); choice = json.loads(CHOICE.read_text(encoding="utf-8")); target = choice["targets"]; wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu"); x0, y0, x1, y1 = 340, 360, 560, 440; measured = []
    for s in reg["samples"]:
        imp = ROOT / s["render"]; im = cv2.imread(str(imp)); a = cv2.cvtColor(im, cv2.COLOR_BGR2Lab)[:, :, 1].astype(np.float32); ra = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 3.0); mx = maximum_filter(ra, size=31); ys, xs = np.where(ra == mx); cand = sorted([(float(ra[y, x]), int(x + x0), int(y + y0)) for x, y in zip(xs, ys)], reverse=True); peaks = []
        for v, x, y in cand:
            if all(abs(x - p[1]) > 40 for p in peaks): peaks.append((v, x, y))
            if len(peaks) == 2: break
        peaks = sorted(peaks, key=lambda p: p[1]); c1, c2 = (peaks[0][1], peaks[0][2]), (peaks[1][1], peaks[1][2]); xL, xR = sorted([c1[0], c2[0]]); ymid = int(round((c1[1] + c2[1]) / 2)); sep = xR - xL; kp, sc = wb(im); k = np.asarray(kp[0]); scs = np.asarray(sc[0]); sw = float(np.linalg.norm(k[5] - k[6])); bg = im[5, 5].astype(float); diff = np.linalg.norm(im.astype(float) - bg, axis=2); m = diff > 18; row = np.where(m[ymid])[0]; splits = np.where(np.diff(row) > 1)[0]; runs = [(int(row[a0]), int(row[b0]), int(row[b0] - row[a0] + 1)) for a0, b0 in zip(np.r_[0, splits + 1], np.r_[splits, len(row) - 1])]; central = next((r for r in runs if r[0] <= im.shape[1] // 2 <= r[1]), None); torso = central[2] if central else None; sh = round(sep / sw, 4); tt = round(sep / torso, 4) if torso else None; cl = cleftmod.measure(im, xL, xR, ymid); v = {"dose": s["name"], "key_value": None, "render": s["render"], "areola_centers_px": [list(c1), list(c2)], "center_separation_px": sep, "rtmw_shoulders_px": round(sw, 3), "torso_central_run_px": torso, "sep_over_shoulder": sh, "sep_over_torso_central": tt, "cleft_depth_ratio": cl["cleft_depth_ratio"], "cleft_center_min_gray": cl["central_min_luminance_gray"], "cleft_flank_median_gray": cl["flank_median_luminance_gray"], "errors": {"sep_over_shoulder_abs": round(abs(sh - target["sep_over_shoulder"]), 4), "sep_over_torso_abs": round(abs(tt - target["sep_over_torso"]), 4), "cleft_abs": round(abs(cl["cleft_depth_ratio"] - target["cleft_depth_ratio"]), 4)}, "mesh_deltas": {k: {"delta_mm": val} for k, val in s["mesh_deltas_mm"].items()}, "mesh_metrics": s["mesh_metrics"], "topology": s["topology"]}; v["within_target_tolerances"] = v["errors"]["sep_over_shoulder_abs"] <= .03 and v["errors"]["sep_over_torso_abs"] <= .03 and v["errors"]["cleft_abs"] <= .05; measured.append(v); print("ORIGIN_MEASURED", json.dumps({k: v[k] for k in ("dose", "sep_over_shoulder", "sep_over_torso_central", "cleft_depth_ratio", "within_target_tolerances")}, ensure_ascii=False), flush=True)
    tolerances = {"sep_over_shoulder_abs_max": .03, "sep_over_torso_abs_max": .03, "cleft_depth_ratio_abs_max": .05, "R4_waist_width_mm_max": .1, "R4_waist_depth_mm_max": .1}
    for v in measured:
        d = {k: v["mesh_deltas"][k]["delta_mm"] for k in v["mesh_deltas"]}; r4 = abs(d["waist_width_m"]) <= .1 and abs(d["waist_depth_m"]) <= .1; others = [d["glute_projection_back_m"], d["thigh_width_m"], d["calf_width_m"], d["bust_width_m"]]; hip_largest = d["hip_width_m"] > max(others); hard_ok = all(d[k] >= -.1 for k in ("glute_projection_back_m", "thigh_width_m", "calf_width_m")); v["mesh_guards"] = {"R4_waist_width_ok": abs(d["waist_width_m"]) <= .1, "R4_waist_depth_ok": abs(d["waist_depth_m"]) <= .1, "R5_hip_width_is_largest": hip_largest, "other_hard_not_worse_0_1mm": hard_ok}; v["candidate_ok"] = bool(v["within_target_tolerances"] and not hip_largest and hard_ok and v["mesh_guards"]["R4_waist_width_ok"] and v["mesh_guards"]["R4_waist_depth_ok"])
    passing = [v for v in measured if v["candidate_ok"]]; selected = min(passing, key=lambda v: v["dose"]) if passing else None
    reg2 = {"schema": "trazo.breast_sculpt_fusion_samples/1", "generated_at": now(), "status": "PROTOTIPO_VOLUMEN_NUEVO_DENTRO_DE_TARGET" if selected else "PROTOTIPO_VOLUMEN_NUEVO_SIN_DOSIS_VALIDA", "user_choice": {"pose": choice.get("chosen_pose"), "areola": choice.get("chosen_areola"), "targets": target, "path": str(CHOICE)}, "tolerance_definition_before_results": tolerances, "samples": measured, "passing_doses": [v["dose"] for v in passing], "selected_sample": selected, "decision": {"selected_dose": selected["dose"] if selected else None, "target_met": bool(selected), "note": "Cumplir targets/guards no valida R1–R6; no se aplica a canónica automáticamente; R7 sigue bloqueado."}, "approval": {"R6_validated": False, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}}
    OUT.write_text(json.dumps(reg2, ensure_ascii=False, indent=2), encoding="utf-8")
    # hoja de recortes con dosis y métricas
    cols = 3; tw, th = 300, 240; gap = 12; rows = (len(measured) + cols - 1) // cols; sh = Image.new("RGB", (cols * (tw + gap) + gap, rows * (th + 58) + 64), (24, 27, 34)); dr = ImageDraw.Draw(sh)
    try: f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 17); fs = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
    except Exception: f = fs = ImageFont.load_default()
    dr.text((gap, 10), "Trazo · control experimental origen mamario · targets pose04 · NO APROBADO", fill=(255, 195, 90), font=f)
    for i, v in enumerate(measured):
        im = Image.open(ROOT / v["render"]).convert("RGB"); crop = im.crop((260, 250, 640, 540)).resize((tw, th), Image.LANCZOS); x = gap + (i % cols) * (tw + gap); y = 64 + (i // cols) * (th + 58); sh.paste(crop, (x, y)); col = (110, 230, 150) if v["candidate_ok"] else ((255, 130, 100) if not v["within_target_tolerances"] else (255, 200, 80)); dr.text((x, y + th + 2), f"dose {v['dose']} · sep/h {v['sep_over_shoulder']:.3f} · sep/t {v['sep_over_torso_central']:.3f}", fill=col, font=fs); dr.text((x, y + th + 20), f"cleft {v['cleft_depth_ratio']:.3f} (target .721) · {'OK' if v['candidate_ok'] else 'no'}", fill=col, font=fs)
    sp = MEDIA / "origin_samples_sheet.png"; sh.save(sp); reg2["sheet"] = str(sp.relative_to(ROOT)).replace("\\", "/"); OUT.write_text(json.dumps(reg2, ensure_ascii=False, indent=2), encoding="utf-8"); print("ORIGIN_SAMPLES_OK", json.dumps({"status": reg2["status"], "passing": [v["dose"] for v in passing], "selected": selected["dose"] if selected else None, "rows": [{"dose": v["dose"], "sh": v["sep_over_shoulder"], "tt": v["sep_over_torso_central"], "cleft": v["cleft_depth_ratio"], "within": v["within_target_tolerances"], "candidate_ok": v["candidate_ok"]} for v in measured], "sheet": reg2["sheet"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
