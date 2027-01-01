#!/usr/bin/env python3
"""Auditoría de movimiento del video de referencia (walking/triptych).

Mide flujo óptico local Farneback entre fotogramas consecutivos por tercio
(frente/perfil/espalda) y bandas tronco/piernas. No es segmentación de marcha
validada; si no hay separación suficiente se declara y no se inventan fases.
Marca el ajuste geométrico como INVALIDADO_POR_MOVIMIENTO_NO_MODELADO.
"""
from __future__ import annotations
import csv, json
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "docs/references/imagenes/referencia_video_giro.mp4"
OUT = ROOT / "docs/references/video_motion_audit"
MULTI = ROOT / "docs/references/video_hulls_multiframe_projection_metrics.json"
FIT = ROOT / "docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json"
W, H = 640, 360
VIEWS = {"front": (0.0, 1 / 3), "side": (1 / 3, 2 / 3), "back": (2 / 3, 1.0)}
BANDS = {"torso": (0.08, 0.50), "legs": (0.52, 0.98), "all": (0.05, 0.98)}


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def stats(v):
    a = np.asarray(v, float); return {"mean": round(float(a.mean()), 4), "min": round(float(a.min()), 4), "max": round(float(a.max()), 4), "p95": round(float(np.percentile(a, 95)), 4)}


def main():
    OUT.mkdir(parents=True, exist_ok=True); cap = cv2.VideoCapture(str(VIDEO)); frames = []
    while True:
        ok, bgr = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(bgr, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); frames.append(g)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0); cap.release()
    if len(frames) < 2: raise SystemExit("video sin fotogramas suficientes")
    n = len(frames); records = []
    for i in range(1, n):
        flow = cv2.calcOpticalFlowFarneback(frames[i - 1], frames[i], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2) * 2.0  # half-res -> original px/frame
        rec = {"frame": i}
        for view, (a, b) in VIEWS.items():
            x0, x1 = int(W * a), int(W * b)
            for band, (ya, yb) in BANDS.items():
                y0, y1 = int(H * ya), int(H * yb); m = mag[y0:y1, x0:x1]; rec[f"{view}_{band}_mean"] = round(float(m.mean()), 4); rec[f"{view}_{band}_p95"] = round(float(np.percentile(m, 95)), 4); rec[f"{view}_{band}_moving_frac"] = round(float((m > 0.5).mean()), 5)
        records.append(rec)
    keys = list(records[0].keys()); csvp = OUT / "motion_metrics_by_frame.csv"
    with open(csvp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(records)
    arr = np.array([[r[k] for k in keys] for r in records], float)
    np.savez_compressed(OUT / "motion_audit.npz", keys=np.array(keys), values=arr, fps=np.array([fps]), frame_count=np.array([n]))
    summary = {"frame_count": n, "transitions": len(records), "fps": fps, "duration_s": round(n / fps, 3), "views": list(VIEWS), "bands": list(BANDS), "method": "Farneback local; (640x360 half-res)-->x2 px/frame original; por tercio y banda de altura; sin verdad de pose", "per_view_band": {}, "moving_frames": {}, "periodicity_flow_only": {}}
    for view in VIEWS:
        for band in BANDS:
            summary["per_view_band"][f"{view}_{band}_mean_flow_px"] = stats([r[f"{view}_{band}_mean"] for r in records])
            summary["per_view_band"][f"{view}_{band}_moving_frac"] = stats([r[f"{view}_{band}_moving_frac"] for r in records])
    for view in ("front", "side", "back"):
        sig = np.array([r[f"{view}_legs_mean"] for r in records]); order = np.argsort(sig); low = [int(records[j]["frame"]) for j in order[:5]]; high = [int(records[j]["frame"]) for j in order[-5:][::-1]]; summary["moving_frames"][view] = {"lowest_leg_flow_frames": low, "highest_leg_flow_frames": high, "lowest_leg_flow": round(float(sig[order[0]]), 4), "highest_leg_flow": round(float(sig[order[-1]]), 4)}
    # periodicidad candidata del flujo de piernas (solo candidato, no segmentación de marcha validada)
    for view in ("front", "side", "back"):
        sig = np.array([r[f"{view}_legs_mean"] for r in records], float); x = sig - sig.mean(); spec = np.abs(np.fft.rfft(x)); freqs = np.fft.rfftfreq(len(x), d=1.0 / fps); k = int(np.argmax(spec[1:]) + 1) if len(spec) > 2 else 0; summary["periodicity_flow_only"][view] = {"dominant_freq_hz": round(float(freqs[k]), 4), "period_frames": round(float(1.0 / freqs[k] * fps), 2) if freqs[k] > 0 else None, "period_s": round(float(1.0 / freqs[k]), 3) if freqs[k] > 0 else None, "spectral_peak_strength_vs_median": round(float(spec[k] / max(1e-9, np.median(spec[1:]))), 3) if k else None, "validated_gait_phase": False, "note": "candidato de periodicidad a partir de flujo; no se usa como clasificación de fase"}
    multi = json.loads(MULTI.read_text(encoding="utf-8")) if MULTI.exists() else {}
    coherence = {k: {"mean": round(float(v.get("mean", 0)), 4), "min": round(float(v.get("min", 0)), 4)} for k, v in multi.items()}
    invalidation = {"status": "INVALIDADO_POR_MOVIMIENTO_NO_MODELADO", "reason": "El video muestra una persona caminando/moviéndose. El hull/ajuste v0.1/v0.2 usaron el tríptico del frame0 como pose estática y la espalda del mismo tríptico como holdout; no modelaron movimiento, fase de marcha, ropa/brazos ni correspondencia temporal. No son válidos como medida de forma anatómica.", "geometry_fit_registry": "docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json", "coherence_multiframe": coherence, "coherence_drop_frame0_to_frame25_mean": round(float(coherence.get("0", {}).get("mean", 0)) - float(coherence.get("25", {}).get("mean", 0)), 4) if coherence else None, "required_next": ["adquirir pose/landmarks locales por fotograma o normalización de pose comparable", "separar fases de marcha antes de medir forma", "repetir medida con coordenadas ligadas a la pose y holdout por instante/fase", "no usar como forma la anchura global de fotograma movido"]}
    audit = {"schema": "trazo.video_motion_audit/1", "generated_at": now(), "video": "docs/references/imagenes/referencia_video_giro.mp4", "summary": summary, "coherence_multiframe_hull": coherence, "invalidation": invalidation, "limitations": ["El flujo óptico no identifica por sí solo pies en contacto ni fase de marcha; cualquier fase queda como candidata no validada.", "El tiro es un tríptico generado; los paneles pueden no ser simultáneos con exactitud. No se asume estática la pose.", "No se mide identidad, salud ni anatomía; auditoría técnica de movimiento para validez de medidas."], "files": {"csv": "docs/references/video_motion_audit/motion_metrics_by_frame.csv", "npz": "docs/references/video_motion_audit/motion_audit.npz"}}
    (OUT / "MOTION_AUDIT.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    # plot simple for inspection
    sig = np.array([r["front_legs_mean"] for r in records]); im = Image.new("RGB", (1000, 330), (18, 22, 30)); dr = ImageDraw.Draw(im); pts = [(30 + int(i * 940 / max(1, len(sig) - 1)), 300 - int(min(1.0, v / max(1e-6, sig.max())) * 240)) for i, v in enumerate(sig)]; dr.line(pts, fill=(255, 190, 50), width=2); dr.text((30, 10), "Front legs mean optical flow (px/frame) por fotograma - movimiento de marcha", fill=(230, 235, 245)); dr.text((30, 306), "frame 0", fill=(150, 160, 175)); dr.text((890, 306), f"frame {n-1}", fill=(150, 160, 175)); im.save(OUT / "motion_front_legs.png")
    # marcar registro del ajuste geométrico como invalidado por movimiento
    if FIT.exists():
        fit = json.loads(FIT.read_text(encoding="utf-8")); fit["invalidated_by_movement"] = True; fit["invalidation_reason"] = invalidation["reason"]; fit["movement_audit"] = "docs/references/video_motion_audit/MOTION_AUDIT.json"; fit["status_before_movement_audit"] = fit.get("status"); fit["status"] = invalidation["status"]; FIT.write_text(json.dumps(fit, ensure_ascii=False, indent=2), encoding="utf-8")
    print("MOTION_AUDIT_OK", json.dumps({"frames": n, "front_legs_flow": summary["per_view_band"]["front_legs_mean_flow_px"], "front_legs_low_frames": summary["moving_frames"]["front"]["lowest_leg_flow_frames"], "front_legs_high_frames": summary["moving_frames"]["front"]["highest_leg_flow_frames"], "front_periodicity": summary["periodicity_flow_only"]["front"], "coherence_drop_0_to_25": invalidation["coherence_drop_frame0_to_frame25_mean"], "status": invalidation["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
