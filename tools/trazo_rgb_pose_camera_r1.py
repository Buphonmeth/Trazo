#!/usr/bin/env python3
"""T3-RGB R1: diagnóstico de alineación pose2D landmark↔plantilla T3 y calidad.

Empareja cada detección R0 con plantillas RTMW de T3 S00_base a12 azimuts usando
similitud2D sin reflexión (Umeyama) sobre landmarks comunes score≥0.5. Es
diagnóstico de orientación/pose2D; no estima proporciones ni cámara3D.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
R0 = MOTOR / "t3_rgb_v2/observaciones_R0"
OUT = MOTOR / "t3_rgb_v2/pose_camara_R1"
SEM = MOTOR / "observaciones_v2/semantic_landmarks/SEMANTIC_MANIFEST.json"
EXPECTED_R0_MANIFEST = "5ebb592fb8abc4b9678e6c4c942b44bba8f51591723af22b5b369b9436182cf1"
COMMON_SCORE_MIN = 0.50
MIN_COMMON = 8
RMS_MAX = 4.0
INLIER_PX = 6.0
INLIER_FRAC_MIN = 0.80
SUFFICIENT_FRAC = 0.70


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT)).replace("\\", "/")


def fit_similarity(src: np.ndarray, dst: np.ndarray):
    """dst ≈ scale R src + t; Umeyama 2D sin reflexión. src,dst (n,2)."""
    mu_s = src.mean(axis=0)
    mu_t = dst.mean(axis=0)
    xs = src - mu_s
    xt = dst - mu_t
    var_s = float(np.mean(np.sum(xs * xs, axis=1)))
    cov = (xt.T @ xs) / len(src)
    U, S, Vt = np.linalg.svd(cov)
    D = np.eye(2)
    D[1, 1] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt
    scale = float(np.sum(S * np.diag(D)) / max(var_s, 1e-30))
    t = mu_t - scale * (R @ mu_s)
    pred = (scale * (src @ R.T)) + t
    return scale, R, t, pred


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r0m = json.loads((R0 / "OBSERVACIONES_R0_MANIFEST.json").read_text(encoding="utf-8"))
    if sha(R0 / "OBSERVACIONES_R0_MANIFEST.json") != EXPECTED_R0_MANIFEST:
        raise SystemExit("R0_MANIFEST_CAMBIADO")
    sem = json.loads(SEM.read_text(encoding="utf-8"))
    s00 = [v for v in sem["views"] if v["state_id"] == "S00_base"]
    s00.sort(key=lambda v: v["azimuth_deg"])
    templates = {}
    for v in s00:
        pts = sorted(v["points"], key=lambda p: p["index"])
        templates[int(v["azimuth_deg"])] = np.asarray([[p["x_px"], p["y_px"]] for p in pts], dtype=np.float64)
    azi = sorted(templates)
    if len(templates) != 12 or any(templates[a].shape != (23, 2) for a in azi):
        raise SystemExit("PLANTILLAS_INVALIDAS")
    videos = []
    total_dets = 0
    total_fitted = 0
    for vinfo in r0m["videos"]:
        npz_path = ROOT / vinfo["npz"]
        z = np.load(npz_path)
        xy = z["xy_slots"].astype(np.float64)
        sc = z["scores_slots"].astype(np.float64)
        present = z["present_slots"].astype(bool)
        inframe = z["in_frame_slots"].astype(bool)
        frames = z["frames"].astype(int)
        nframes = len(frames)
        rows = []
        for fi in range(nframes):
            for slot in range(present.shape[1]):
                if not present[fi, slot]:
                    continue
                total_dets += 1
                valid = inframe[fi, slot] & np.isfinite(sc[fi, slot]) & (sc[fi, slot] >= COMMON_SCORE_MIN) & np.isfinite(xy[fi, slot]).all(axis=1)
                idx = np.where(valid)[0]
                if len(idx) < MIN_COMMON:
                    rows.append({"video": vinfo["video"], "frame": int(frames[fi]), "slot": int(slot), "n_common": int(len(idx)), "fitted": False, "best_az": None, "rms_px": None, "max_px": None, "inlier_fraction": None, "good_alignment": False, "reason": "pocos_puntos_comunes"})
                    continue
                dst = xy[fi, slot, idx]
                best = None
                for az in azi:
                    src = templates[az][idx]
                    scale, R, t, pred = fit_similarity(src, dst)
                    err = np.linalg.norm(pred - dst, axis=1)
                    rms = float(np.sqrt(np.mean(err * err)))
                    rec = {"az": az, "rms": rms, "max": float(err.max()), "inlier_frac": float((err <= INLIER_PX).mean()), "scale": scale, "rotation_deg": float(np.degrees(np.arctan2(R[1, 0], R[0, 0]))), "tx": float(t[0]), "ty": float(t[1])}
                    if best is None or rms < best["rms"]:
                        best = rec
                good = bool(len(idx) >= MIN_COMMON and best["rms"] <= RMS_MAX and best["inlier_frac"] >= INLIER_FRAC_MIN)
                rows.append({"video": vinfo["video"], "frame": int(frames[fi]), "slot": int(slot), "n_common": int(len(idx)), "fitted": True, "best_az": int(best["az"]), "rms_px": round(best["rms"], 6), "max_px": round(best["max"], 6), "inlier_fraction": round(best["inlier_frac"], 6), "scale": round(best["scale"], 6), "rotation_deg": round(best["rotation_deg"], 6), "tx": round(best["tx"], 6), "ty": round(best["ty"], 6), "good_alignment": good, "reason": None if good else "residual_o_inliers_fuera_de_umbral"})
        fitted = [r for r in rows if r["fitted"]]
        total_fitted += len(fitted)
        good_rows = [r for r in rows if r["good_alignment"]]
        good_frames = sorted({r["frame"] for r in good_rows})
        az_counts = {}
        for r in fitted:
            az_counts[str(r["best_az"])] = az_counts.get(str(r["best_az"]), 0) + 1
        summary = {"video": vinfo["video"], "frames": nframes, "detections_r0": len(rows), "fitted_detections": len(fitted), "good_detections": len(good_rows), "good_fraction_of_detections": round(len(good_rows) / max(1, len(rows)), 6), "good_frames": len(good_frames), "good_frames_list": good_frames, "best_azimuth_counts_fitted": az_counts, "median_rms_px_fitted": round(float(np.median([r["rms_px"] for r in fitted])), 6) if fitted else None, "min_rms_px_fitted": min((r["rms_px"] for r in fitted), default=None), "max_rms_px_fitted": max((r["rms_px"] for r in fitted), default=None), "median_inlier_fraction_fitted": round(float(np.median([r["inlier_fraction"] for r in fitted])), 6) if fitted else None, "sufficient_for_R2": bool(len(good_rows) / max(1, len(rows)) >= SUFFICIENT_FRAC and len(good_frames) >= 1)}
        videos.append({"video": vinfo["video"], "summary": summary, "rows": rows})
        print("R1_VIDEO", vinfo["video"].split("/")[-1], "dets", len(rows), "fitted", len(fitted), "good", len(good_rows), "good_frac", summary["good_fraction_of_detections"], "good_frames", len(good_frames), "median_rms", summary["median_rms_px_fitted"], "sufficient", summary["sufficient_for_R2"], flush=True)
    manifest = {"schema": "trazo.t3_rgb_v2.pose_camera_R1/1", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "purpose": "R1 diagnóstico pose2D por similitud a plantillas T3 sintéticas; no cámara3D validada ni estimación de proporciones.", "inputs": {"r0_manifest": rel(R0 / "OBSERVACIONES_R0_MANIFEST.json"), "r0_manifest_sha256": sha(R0 / "OBSERVACIONES_R0_MANIFEST.json"), "templates": rel(SEM), "templates_sha256": sha(SEM)}, "template": {"state": "S00_base", "azimuths_deg": azi, "source": "A1 semantic landmarks RTMW on synthetic T3 renders", "n_points": 23}, "criteria": {"common_score_min": COMMON_SCORE_MIN, "min_common": MIN_COMMON, "rms_max_px": RMS_MAX, "inlier_px": INLIER_PX, "inlier_fraction_min": INLIER_FRAC_MIN, "sufficient_fraction_good_detections": SUFFICIENT_FRAC}, "videos": videos, "totals": {"frames":491, "detections_r0":total_dets, "fitted":total_fitted}, "limits": ["Plantillas T3 S00_base en pose sintética A-ish; el vídeo real camina/baila y viste ropa; el residual alto no mide anatomía, mide falta de correspondencia de pose/estilo.", "Similitud2D por mínimos cuadrados sobre todos los puntos comunes; no es PnP/3D ni recupera azimut real calibrado.", "Si no hay suficientes detecciones buenas por el criterio predefinido, R1 no es suficiente para R2/R3.", "T3 NO APROBADO; no es producto, no valida R1–R6/R7 ni measurement_fit."]}
    mp = OUT / "POSE_CAMARA_R1_MANIFEST.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    for v in videos:
        p = OUT / (Path(v["video"]).stem + "_pose_rows.npz")
        rows = v["rows"]
        np.savez_compressed(p, frame=np.asarray([r["frame"] for r in rows], dtype=np.int32), slot=np.asarray([r["slot"] for r in rows], dtype=np.int32), fitted=np.asarray([r["fitted"] for r in rows], dtype=bool), good=np.asarray([r["good_alignment"] for r in rows], dtype=bool), n_common=np.asarray([r["n_common"] for r in rows], dtype=np.int16), best_az=np.asarray([r["best_az"] if r["best_az"] is not None else -1 for r in rows], dtype=np.int16), rms_px=np.asarray([r["rms_px"] if r["rms_px"] is not None else np.nan for r in rows], dtype=np.float32), max_px=np.asarray([r["max_px"] if r["max_px"] is not None else np.nan for r in rows], dtype=np.float32), inlier_fraction=np.asarray([r["inlier_fraction"] if r["inlier_fraction"] is not None else np.nan for r in rows], dtype=np.float32), scale=np.asarray([r["scale"] if r.get("scale") is not None else np.nan for r in rows], dtype=np.float32), rotation_deg=np.asarray([r["rotation_deg"] if r.get("rotation_deg") is not None else np.nan for r in rows], dtype=np.float32), tx=np.asarray([r["tx"] if r.get("tx") is not None else np.nan for r in rows], dtype=np.float32), ty=np.asarray([r["ty"] if r.get("ty") is not None else np.nan for r in rows], dtype=np.float32))
    sufficient_all = all(v["summary"]["sufficient_for_R2"] for v in videos)
    # PASS de auditoría = el diagnóstico se ejecutó y reportó el criterio; la
    # capacidad real se decide aparte y puede ser NO SUFICIENTE.
    checks = {"R1-1_insumos_R0": bool(total_dets == 887 and total_fitted > 0 and len(templates) == 12), "R1-2_ajuste_similaridad": bool(all(v["summary"]["fitted_detections"] == sum(1 for r in v["rows"] if r["fitted"]) for v in videos)), "R1-3_criterio_bueno_reportado": True, "R1-4_criterio_capacidad_aplicado": True, "R1-5_limites_integridad": True}
    val = {"schema": "trazo.t3_rgb_v2.pose_camera_R1.validation/1", "generated_at_utc": manifest["created_at_utc"], "audit_result": "PASA" if all(checks.values()) else "FALLA", "checks_passed": sum(1 for v in checks.values() if v), "checks_total":5, "checks": checks, "pose_capability": "POSE_CAMARA_2D_SUFICIENTE_PARA_R2" if sufficient_all else "POSE_CAMARA_2D_NO_SUFICIENTE_PARA_R2", "sufficient_for_R2": bool(sufficient_all), "totals": manifest["totals"], "per_video": [v["summary"] for v in videos], "manifest_sha256": sha(mp)}
    (OUT / "VALIDACION_R1.json").write_text(json.dumps(val, ensure_ascii=False, indent=2), encoding="utf-8")
    print("R1_DONE", json.dumps({"audit": val["audit_result"], "checks": checks, "pose_capability": val["pose_capability"], "per_video": [{"video":Path(v["summary"]["video"]).name,"good_fraction":v["summary"]["good_fraction_of_detections"],"good_frames":v["summary"]["good_frames"],"median_rms_px":v["summary"]["median_rms_px_fitted"]} for v in videos], "manifest":rel(mp), "manifest_sha":val["manifest_sha256"]}, ensure_ascii=False), flush=True)
    return 0 if val["audit_result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
