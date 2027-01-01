#!/usr/bin/env python3
"""TrazoPoseGaitMetrics — pose local por fotograma, proxy de marcha y medidas normalizadas.

RTMW Wholebody XL local, una carga de modelo por el panel frontal (crop x20–470),
23 landmarks COCO por fotograma con score/validez/ausente=NaN. El proxy de marcha
es una heurística por diferencia vertical de tobillos normalizada por tronco; NO es
una clasificación clínica de fase ni pies en contacto. No modifica geometría.
"""
from __future__ import annotations
import csv, json, math, os, time
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "docs/references/imagenes/referencia_video_giro.mp4"
OUT = ROOT / "docs/references/pose_gait_metrics"
MOTION = ROOT / "docs/references/video_motion_audit/MOTION_AUDIT.json"
MOTION_CSV = ROOT / "docs/references/video_motion_audit/motion_metrics_by_frame.csv"
SCORE_MIN = 0.30
PHASE_THRESHOLD = 0.04
CROP = (0, 0, 1280, 720)  # frame completo; se elige la persona frontal (más a la izquierda) de Wholebody
SPLIT = 96
NAMES = ["nose", "neck?1", "r_eye?", "l_eye?", "r_ear?", "l_shoulder", "r_shoulder", "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hip", "r_hip", "l_knee", "r_knee", "l_ankle", "r_ankle", "face17", "face18", "face19", "face20", "face21", "face22"]


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rel(p):
    try: return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception: return str(p)


def dist(a, b): return float(np.hypot(a[0] - b[0], a[1] - b[1]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    from rtmlib import Wholebody
    wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")
    cap = cv2.VideoCapture(str(VIDEO)); fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0); x0, y0, x1, y1 = CROP
    bbox_px = np.array([[x0, y0, x1, y1]], dtype=float)
    xy = []; scores = []; records = []; t0 = time.time()
    for fi in range(192):
        ok, bgr = cap.read()
        if not ok: records.append({"frame": fi, "pose_available": False, "reason": "video_decode_failed"}); xy.append(np.full((23, 2), np.nan)); scores.append(np.zeros(23)); continue
        full = bgr; h, w = full.shape[:2]
        # v0.3 de captura: Wholebody completo sobre frame; elegir persona frontal (más a la izquierda)
        kp, sc = wb(full)
        if kp is None or len(kp) == 0 or kp[0] is None:
            records.append({"frame": fi, "pose_available": False, "reason": "no_detection"}); xy.append(np.full((23, 2), np.nan)); scores.append(np.zeros(23)); continue
        arr_k = np.asarray(kp, dtype=float); arr_s = np.asarray(sc, dtype=float)
        if arr_k.ndim == 2: arr_k = arr_k[None, ...]; arr_s = arr_s[None, ...]
        mx = np.nanmean(arr_k[:, :6, 0], axis=1); cand = np.where(mx < 520)[0]; idx_person = int(cand[np.argmin(mx[cand])]) if len(cand) else int(np.argmin(mx))
        k = arr_k[idx_person, :23]; s = arr_s[idx_person, :23]
        v = (s >= SCORE_MIN) & (k[:, 0] >= 0) & (k[:, 0] < w) & (k[:, 1] >= 0) & (k[:, 1] < h)
        k2 = k.copy(); k2[~v] = np.nan; xy.append(k2); scores.append(s); p = {n: k2[i] for i, n in enumerate(NAMES)}
        def okp(*ids): return all(v[i] for i in ids)
        rec = {"frame": fi, "pose_available": True, "valid_count": int(v.sum()), "detections": int(len(kp)), "min_ankle_score": round(float(min(s[15], s[16])), 4), "point_valid": {NAMES[i]: bool(v[i]) for i in range(23)}}
        # torso/shoulder referencia
        if okp(5, 6):
            sw = dist(k2[5], k2[6]); rec["shoulder_width_px"] = round(sw, 3)
        else: sw = None
        if okp(11, 12): rec["hip_width_px"] = round(dist(k2[11], k2[12]), 3)
        if okp(5, 6, 11, 12):
            sh_mid = (k2[5] + k2[6]) / 2; hip_mid = (k2[11] + k2[12]) / 2; torso = dist(sh_mid, hip_mid); rec["torso_len_px"] = round(torso, 3)
            if sw and sw > 0:
                rec["hip_over_shoulder"] = round(float(rec.get("hip_width_px", 0)) / sw, 5); rec["torso_len_over_shoulder"] = round(torso / sw, 5)
            for side, hi, kn, an in (("l", 11, 13, 15), ("r", 12, 14, 16)):
                if okp(hi, kn): rec[f"thigh_{side}_over_torso"] = round(dist(k2[hi], k2[kn]) / torso, 5) if torso > 0 else None
                if okp(kn, an): rec[f"shin_{side}_over_torso"] = round(dist(k2[kn], k2[an]) / torso, 5) if torso > 0 else None
                if okp(hi, kn, an): rec[f"leg_{side}_over_torso"] = round((dist(k2[hi], k2[kn]) + dist(k2[kn], k2[an])) / torso, 5) if torso > 0 else None
        if okp(15, 16):
            rec["ankle_x_span_over_shoulder"] = round(abs(float(k2[15, 0] - k2[16, 0])) / sw, 5) if sw and sw > 0 else None
            # proxy: diferencia vertical de tobillos / tronco. En imagen y crece hacia abajo.
            if "torso_len_px" in rec and rec["torso_len_px"] > 0:
                rec["step_signal"] = round((float(k2[15, 1]) - float(k2[16, 1])) / rec["torso_len_px"], 5)
                ss = rec["step_signal"]
                if ss > PHASE_THRESHOLD: rec["phase_proxy"] = "left_stance_right_swing_proxy"
                elif ss < -PHASE_THRESHOLD: rec["phase_proxy"] = "right_stance_left_swing_proxy"
                else: rec["phase_proxy"] = "transition_proxy"
            else: rec["step_signal"] = None; rec["phase_proxy"] = "unknown"
        else: rec["step_signal"] = None; rec["phase_proxy"] = "unknown"
        rec["split_temporal"] = "train_0_95" if fi < SPLIT else "holdout_96_191"
        records.append(rec)
        if fi % 24 == 0: print("POSE_PROGRESS", fi, "valid", int(v.sum()), "ankle", rec.get("min_ankle_score"), flush=True)
    cap.release()
    xy = np.asarray(xy, np.float32); scores = np.asarray(scores, np.float32)
    np.savez_compressed(OUT / "pose_landmarks.npz", frames=np.arange(192, dtype=np.int16), xy_px=xy, scores=scores, frame_width=np.array([1280]), frame_height=np.array([720]), score_min=np.array([SCORE_MIN]))
    # CSV por fotograma (NaN -> vacío; no ceros inventados)
    metric_keys = ["shoulder_width_px", "hip_width_px", "hip_over_shoulder", "torso_len_px", "torso_len_over_shoulder", "thigh_l_over_torso", "shin_l_over_torso", "leg_l_over_torso", "thigh_r_over_torso", "shin_r_over_torso", "leg_r_over_torso", "ankle_x_span_over_shoulder", "step_signal"]
    all_keys = ["frame", "temporal_s", "pose_available", "valid_count", "min_ankle_score", "phase_proxy", "split_temporal"] + metric_keys
    def fmt(x):
        if x is None: return ""
        if isinstance(x, float) and math.isnan(x): return ""
        return x
    with open(OUT / "normalized_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(all_keys)
        for r in records:
            w.writerow([fmt(r.get("frame")), round(r.get("frame", 0) / fps, 4) if "frame" in r else "", r.get("pose_available"), r.get("valid_count"), r.get("min_ankle_score"), r.get("phase_proxy"), r.get("split_temporal")] + [fmt(r.get(k)) for k in metric_keys])
    # fase y validez por fotograma separada
    with open(OUT / "phase_by_frame.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["frame", "phase_proxy", "step_signal", "min_ankle_score", "split_temporal"]); [w.writerow([r.get("frame"), r.get("phase_proxy"), fmt(r.get("step_signal")), fmt(r.get("min_ankle_score")), r.get("split_temporal")]) for r in records]
    # resumen de validez y métricas por split/fase (solo valores presentes)
    pose_av = [r for r in records if r.get("pose_available")]; valid_counts = [r["valid_count"] for r in pose_av]
    def stat(vals):
        a = np.asarray([v for v in vals if v is not None and not (isinstance(v, float) and math.isnan(v))], float)
        if len(a) == 0: return {"n": 0}
        return {"n": int(len(a)), "mean": round(float(a.mean()), 5), "median": round(float(np.median(a)), 5), "p05": round(float(np.percentile(a, 5)), 5), "p95": round(float(np.percentile(a, 95)), 5), "min": round(float(a.min()), 5), "max": round(float(a.max()), 5)}
    phase_counts = {}; split_stats = {}; phase_stats = {}
    for r in records:
        ph = r.get("phase_proxy", "unknown"); phase_counts[ph] = phase_counts.get(ph, 0) + 1
    for sp in ("train_0_95", "holdout_96_191"):
        rr = [r for r in records if r.get("split_temporal") == sp]; split_stats[sp] = {"frames": len(rr), "pose_available": sum(1 for r in rr if r.get("pose_available")), "phase_counts": {p: sum(1 for r in rr if r.get("phase_proxy") == p) for p in sorted(set(r.get("phase_proxy", "unknown") for r in rr))}, "metrics": {k: stat([r.get(k) for r in rr]) for k in metric_keys}}
    for ph in sorted(phase_counts):
        rr = [r for r in records if r.get("phase_proxy") == ph]; phase_stats[ph] = {"frames": len(rr), "metrics": {k: stat([r.get(k) for r in rr]) for k in metric_keys}}
    sig = np.array([np.nan if r.get("step_signal") is None else r["step_signal"] for r in records], float); valid_sig = np.isfinite(sig)
    periodicity = {}
    if valid_sig.sum() >= 8:
        filled = np.interp(np.arange(len(sig)), np.where(valid_sig)[0], sig[valid_sig]); x = filled - filled.mean(); spec = np.abs(np.fft.rfft(x)); freqs = np.fft.rfftfreq(len(x), 1.0 / fps); k = int(np.argmax(spec[1:]) + 1); peak = spec[k] / max(1e-9, np.median(spec[1:]));
        periodicity = {"filled_for_fft_only": True, "dominant_freq_hz": round(float(freqs[k]), 4), "period_frames": round(float(1.0 / freqs[k] * fps), 2) if freqs[k] > 0 else None, "period_s": round(float(1.0 / freqs[k]), 3) if freqs[k] > 0 else None, "spectral_peak_vs_median": round(float(peak), 3), "valid_signal_frames": int(valid_sig.sum()), "phase_proxy_interpretation": "heurística por tobillos; no es fase clínica ni pies en contacto; no usar para ajustar geometría sin validación"}
    # correlación con flujo óptico frontal de piernas (si existe)
    flow_corr = None
    if MOTION_CSV.exists():
        try:
            with open(MOTION_CSV, encoding="utf-8") as f: fr = list(csv.DictReader(f))
            flow = np.array([float(r["front_legs_mean"]) for r in fr], float); sigv = np.abs(np.diff(sig)); m = np.isfinite(sigv) & (np.arange(len(sigv)) + 1 < len(sig)); n = min(len(flow), len(sigv));
            if n > 4 and np.isfinite(sigv[:n]).sum() > 4: flow_corr = {"pearson_abs_dstep_vs_front_legs_flow": round(float(np.corrcoef(np.nan_to_num(sigv[:n]), flow[:n])[0, 1]), 4), "n": int(n), "note": "solo diagnóstico: flujo mide imagen; no es verdad de pose"}
        except Exception as e: flow_corr = {"error": repr(e)}
    # primeras/últimas fases, resumen
    summary = {"schema": "trazo.pose_gait_registry/1", "generated_at": now(), "video": rel(VIDEO), "fps": fps, "frames": len(records), "inference_mode": "Wholebody completo sobre el frame; elegir persona frontal (más a la izquierda, first6 mean x<520); 23 puntos COCO; coordenadas en frame completo", "score_min": SCORE_MIN, "confidence_tier": "ALTA_CONFIANZA_0_30", "model": "RTMW Wholebody XL local via rtmlib (ONNX runtime CPU; caché local, sin Internet)", "phase_proxy": {"definition": "(ankle_l.y - ankle_r.y) / torso_len_px; y crece hacia abajo; > +0.04 left_stance_right_swing_proxy; < -0.04 right_stance_left_swing_proxy; resto transition_proxy; unknown si faltan tobillos o tronco", "threshold": PHASE_THRESHOLD, "counts": phase_counts, "warning": "proxy geométrico 2D; no valida fase clínica, pies en contacto ni ciclo completo"}, "pose_available_frames": len(pose_av), "pose_missing_frames": len(records) - len(pose_av), "valid_landmarks_per_frame": {"mean": round(float(np.mean(valid_counts)), 3) if valid_counts else 0, "min": int(min(valid_counts)) if valid_counts else 0, "max": int(max(valid_counts)) if valid_counts else 0}, "step_signal": stat([r.get("step_signal") for r in records]), "periodicity_flow_from_step_signal": periodicity, "flow_correlation": flow_corr, "phase_stats": phase_stats, "split_stats": split_stats, "temporal_split": {"train": "frames 0–95", "holdout": "frames 96–191", "note": "split temporal fijado antes de agregar; no es aún holdout de ajuste geométrico validado"}, "metrics": metric_keys, "files": {"pose_landmarks_npz": "docs/references/pose_gait_metrics/pose_landmarks.npz", "normalized_metrics_csv": "docs/references/pose_gait_metrics/normalized_metrics.csv", "phase_by_frame_csv": "docs/references/pose_gait_metrics/phase_by_frame.csv"}, "limitations": ["RTMW 2D con score; puntos ausentes=NaN, no se rellenan.", "Medidas 2D dependen de perspectiva, ropa y detección; no son R1–R6/R7 ni verdad 3D.", "El proxy de marcha por tobillos no es una fase clínica validada ni identifica apoyo/despegue por sí solo. Este registro usa umbral exploratorio 0.10; los puntos con score <0.30 son baja confianza y NO se usan para ajustar geometría.", "El orden de los primeros 23 puntos se asume COCO: 5/6 hombros, 7/8 codos, 9/10 muñecas, 11/12 caderas, 13/14 rodillas, 15/16 tobillos. Se elige la detección con mean x de los primeros 6 puntos <520 más a la izquierda (figura frontal del tríptico); invalidar si la coordenada sale del frame.", "No se validó todavía un ajuste geométrico con estas medidas; measurement_fit sigue false."]}
    (OUT / "POSE_GAIT_REGISTRY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    # gráfica de step_signal y fases
    im = Image.new("RGB", (1100, 360), (18, 22, 30)); dr = ImageDraw.Draw(im); vals = np.array([np.nan if r.get("step_signal") is None else r["step_signal"] for r in records], float); vmax = max(0.05, float(np.nanmax(np.abs(vals))) if np.isfinite(vals).any() else 0.05); pts = []
    for i, v in enumerate(vals):
        if np.isfinite(v): pts.append((30 + int(i * 1040 / max(1, len(vals) - 1)), 170 - int(v / vmax * 110)))
    if len(pts) > 1: dr.line(pts, fill=(90, 200, 255), width=2)
    y0 = 170; dr.line((30, y0, 1070, y0), fill=(100, 110, 125), width=1); dr.line((30, y0 - int(PHASE_THRESHOLD / vmax * 110), 1070, y0 - int(PHASE_THRESHOLD / vmax * 110)), fill=(160, 130, 70), width=1); dr.line((30, y0 + int(PHASE_THRESHOLD / vmax * 110), 1070, y0 + int(PHASE_THRESHOLD / vmax * 110)), fill=(160, 130, 70), width=1)
    dr.text((30, 10), "step_signal = (tobillo L.y - tobillo R.y) / tronco · proxy de marcha por fotograma", fill=(235, 240, 250)); dr.text((30, 335), "frame 0", fill=(150, 160, 175)); dr.text((1000, 335), "frame 191", fill=(150, 160, 175)); im.save(OUT / "gait_proxy_signal.png")
    print("POSE_GAIT_OK", json.dumps({"frames": len(records), "pose_available": len(pose_av), "pose_missing": len(records) - len(pose_av), "valid_per_frame": summary["valid_landmarks_per_frame"], "phase_counts": phase_counts, "step_signal": summary["step_signal"], "periodicity": periodicity, "flow_corr": flow_corr}, ensure_ascii=False))


if __name__ == "__main__":
    main()
