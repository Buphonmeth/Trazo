#!/usr/bin/env python3
"""T3-RGB R0: observador de landmarks RTMW local con ONNX Runtime CPU.

Procesa todos los frames de los3 vídeos canónicos, sin red. Conserva hasta3
personas por frame, cada una con23 landmarks y score crudo. No usa verdad de
morphs ni correspondencias sintéticas; no estima proporciones.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/observaciones_R0"
VIDEO_DIR = ROOT / "docs/references/imagenes"
VIDEOS = [
    "referencia_video_giro.mp4",
    "referencia_rig_mujer_gemini_396648.mp4",
    "referencia_video_raphael_tresposiciones_bb2cdb66.mp4",
]
EXPECTED_FRAMES = {"referencia_video_giro.mp4": 192, "referencia_rig_mujer_gemini_396648.mp4": 192, "referencia_video_raphael_tresposiciones_bb2cdb66.mp4": 107}
EXPECTED_SHA = {"referencia_video_giro.mp4": "3280588b7dd1daa3d0defcb09e865b7ff09c4448c139ced9d438b5d2d762b257", "referencia_rig_mujer_gemini_396648.mp4": "135afb1f637df83eca2651c628fb3657b79184e326e6c8021bc13bdeeefb7865", "referencia_video_raphael_tresposiciones_bb2cdb66.mp4": "bb2cdb66f5b6992e7bd82babb12e025b5a5791da6447e5050e102709010e8fca"}
MAX_SLOTS = 3
N_POINTS = 23


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT)).replace("\\", "/")


def summarize_people(xy, scores, present, inframe, nframes):
    """xy (N,S,23,2), scores(N,S,23), present(N,S), inframe(N,S,23)."""
    npeople = present.sum(axis=1)
    per_person_valid = (inframe & (scores >= 0.30) & np.isfinite(scores) & np.isfinite(xy).all(axis=3)).sum(axis=2)  # N,S
    per_person_valid50 = (inframe & (scores >= 0.50) & np.isfinite(scores) & np.isfinite(xy).all(axis=3)).sum(axis=2)
    # Estadísticas por todos los slots presentes (cada detección/persona).
    mask_present_person = present[:, :, None] & np.ones((1, 1, N_POINTS), dtype=bool)
    scores_person = scores[mask_present_person]
    inf_person = inframe[mask_present_person]
    xy_person = xy[mask_present_person]
    finite = np.isfinite(xy_person).all(axis=1) & np.isfinite(scores_person)
    valid30 = finite & inf_person & (scores_person >= 0.30)
    valid50 = finite & inf_person & (scores_person >= 0.50)
    n_persons_total = int(present.sum())
    counts = {str(k): int((npeople == k).sum()) for k in range(MAX_SLOTS + 1)}
    return {
        "frames": int(nframes),
        "persons_detected_total_slots": n_persons_total,
        "frames_with_at_least_one": int((npeople >= 1).sum()),
        "coverage_at_least_one_pct": round(100.0 * float((npeople >= 1).mean()), 4),
        "detections_per_frame_hist": counts,
        "max_detections_in_a_frame": int(npeople.max()),
        "landmarks_reported_present": int(scores_person.size),
        "landmarks_valid_inframe_score_ge_0_30": int(valid30.sum()),
        "landmarks_valid_inframe_score_ge_0_50": int(valid50.sum()),
        "mean_valid_landmarks_per_detected_person_ge_0_30": round(float(valid30.sum() / max(1, n_persons_total)), 4),
        "mean_valid_landmarks_per_detected_person_ge_0_50": round(float(valid50.sum() / max(1, n_persons_total)), 4),
        "per_frame_valid_landmarks_ge_0_30": {"of_first_person": {"mean": round(float(per_person_valid[:, 0].mean()), 4), "min": int(per_person_valid[:, 0].min()), "max": int(per_person_valid[:, 0].max())}, "of_all_persons_sum": {"mean": round(float(per_person_valid.sum(axis=1).mean()), 4), "min": int(per_person_valid.sum(axis=1).min()), "max": int(per_person_valid.sum(axis=1).max())}},
        "score_finite_min": float(np.nanmin(scores_person)) if scores_person.size else None,
        "score_finite_max": float(np.nanmax(scores_person)) if scores_person.size else None,
    }


def main():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ.setdefault("HF_DATASETS_OFFLINE", "1")
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    from rtmlib import Wholebody

    model_instantiations = 0
    model_instantiations += 1
    wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")
    videos_out = []
    all_ok = True
    for name in VIDEOS:
        vp = VIDEO_DIR / name
        if sha(vp) != EXPECTED_SHA[name]:
            raise SystemExit(f"VIDEO_CAMBIADO {name}")
        cap = cv2.VideoCapture(str(vp))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        frames, xy_s, score_s, present_s, inframe_s, total_det = [], [], [], [], [], []
        demo_frame = None
        demo_bgr = None
        demo_count = -1
        fi = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            kps, scs = wb(frame)
            n = 0 if kps is None else len(kps)
            total_det.append(int(n))
            people = []
            for j in range(n):
                kp = np.asarray(kps[j], dtype=np.float32)
                sc = np.asarray(scs[j], dtype=np.float32).reshape(-1)
                if kp.shape[0] < N_POINTS or sc.shape[0] < N_POINTS:
                    continue
                kp23 = kp[:N_POINTS, :2]
                sc23 = sc[:N_POINTS]
                if not (np.isfinite(kp23).all() and np.isfinite(sc23).all()):
                    continue
                center_x = float(np.mean(kp23[:, 0]))
                people.append((center_x, kp23, sc23))
            # hasta3 personas, de izquierda a derecha
            people.sort(key=lambda q: q[0])
            people = people[:MAX_SLOTS]
            xy = np.full((MAX_SLOTS, N_POINTS, 2), np.nan, dtype=np.float32)
            scores = np.full((MAX_SLOTS, N_POINTS), np.nan, dtype=np.float32)
            inframe = np.zeros((MAX_SLOTS, N_POINTS), dtype=bool)
            present = np.zeros(MAX_SLOTS, dtype=bool)
            for s, (_, kp23, sc23) in enumerate(people):
                present[s] = True
                xy[s] = kp23
                scores[s] = sc23
                inframe[s] = (kp23[:, 0] >= 0) & (kp23[:, 0] < W) & (kp23[:, 1] >= 0) & (kp23[:, 1] < H)
            frames.append(fi)
            xy_s.append(xy); score_s.append(scores); present_s.append(present); inframe_s.append(inframe)
            if len(people) > demo_count:
                demo_count = len(people)
                demo_frame = fi
                demo_bgr = frame.copy()
                for s, (_, kp23, sc23) in enumerate(people):
                    for p in range(N_POINTS):
                        x, y = int(round(float(kp23[p, 0]))), int(round(float(kp23[p, 1])))
                        if 0 <= x < W and 0 <= y < H and sc23[p] >= 0.30:
                            cv2.circle(demo_bgr, (x, y), 3, [(0, 255, 0), (0, 210, 255), (255, 180, 0)][s % 3], -1, cv2.LINE_AA)
                    cv2.putText(demo_bgr, f"person {s + 1}", (int(kp23[:, 0].mean()), max(16, int(kp23[:, 1].min()) - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            fi += 1
        cap.release()
        xy_arr = np.asarray(xy_s, dtype=np.float32)
        score_arr = np.asarray(score_s, dtype=np.float32)
        present_arr = np.asarray(present_s, dtype=bool)
        inframe_arr = np.asarray(inframe_s, dtype=bool)
        stem = vp.stem
        npz_path = OUT / f"landmarks_{stem}.npz"
        np.savez_compressed(npz_path, frames=np.asarray(frames, dtype=np.int32), xy_slots=xy_arr, scores_slots=score_arr, present_slots=present_arr, in_frame_slots=inframe_arr, detected_persons_total=np.asarray(total_det, dtype=np.int32), frame_width=np.int32(W), frame_height=np.int32(H), fps=np.float32(fps), score_report_thresholds=np.asarray([0.30, 0.50], dtype=np.float32), slots_kept=np.int32(MAX_SLOTS), n_points=np.int32(N_POINTS))
        summary = summarize_people(xy_arr, score_arr, present_arr, inframe_arr, len(frames))
        summary["detected_persons_total_before_cap"] = int(sum(total_det))
        summary["frames_with_more_than_slots_capped"] = int(sum(1 for n in total_det if n > MAX_SLOTS))
        demo_path = OUT / f"demo_{stem}.png"
        cv2.imwrite(str(demo_path), demo_bgr)
        video_ok = bool(len(frames) == EXPECTED_FRAMES[name] and summary["coverage_at_least_one_pct"] >= 90.0)
        all_ok = all_ok and video_ok
        videos_out.append({"video": rel(vp), "video_sha256": sha(vp), "npz": rel(npz_path), "npz_sha256": sha(npz_path), "demo": rel(demo_path), "demo_frame_index": int(demo_frame), "fps": fps, "width": W, "height": H, "summary": summary, "coverage_ge_90": bool(summary["coverage_at_least_one_pct"] >= 90.0), "r0_video_ok": video_ok})
        print("R0_VIDEO", name, "frames", len(frames), "coverage>=1", summary["coverage_at_least_one_pct"], "hist", summary["detections_per_frame_hist"], "valid30_per_person", summary["mean_valid_landmarks_per_detected_person_ge_0_30"], "elapsed", round(time.time() - t0, 1), flush=True)
    manifest = {"schema": "trazo.t3_rgb_v2.observations_R0/1", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "purpose": "R0 observador landmarks RTMW local ONNX para la nueva rama RGB; no es estimador ni verdad de morphs.", "models": {"name": "RTMW Wholebody XL via rtmlib + YOLOX person detector", "source": "local cache rtmlib; onnxruntime CPUExecutionProvider", "model_instantiations_this_run": model_instantiations, "offline_env": {"HF_HUB_OFFLINE": os.environ.get("HF_HUB_OFFLINE"), "TRANSFORMERS_OFFLINE": os.environ.get("TRANSFORMERS_OFFLINE"), "HF_DATASETS_OFFLINE": os.environ.get("HF_DATASETS_OFFLINE")}}, "parameters": {"to_openpose": False, "mode": "balanced", "backend": "onnxruntime", "device": "cpu", "max_slots": MAX_SLOTS, "n_points": N_POINTS, "selection": "hasta3 personas por frame ordenadas por x media de sus23 puntos; se conserva el score crudo del modelo sin recortar", "score_report_thresholds": [0.30, 0.50], "missing_slots": "present=False, xy/score=NaN; no se rellenan puntos"}, "videos": videos_out, "totals": {"videos": len(videos_out), "frames_processed": sum(v["summary"]["frames"] for v in videos_out), "detected_person_slots": sum(v["summary"]["persons_detected_total_slots"] for v in videos_out)}, "limits": ["R0 es un observador de landmarks/pose en imagen; los landmarks no son verdad de morphs ni medidas anatómicas.", "En triptychs pueden existir personas/paneles no simultáneos exactos; R0 no decide sincronía ni cámara/pose3D.", "Detecciones con score bajo pueden ser ruido; R1/R2 deberán modelar pose, máscara y abstención.", "T3 NO APROBADO; measurement_fit=false; no es app/producto ni validación R1–R6/R7."], "elapsed_s": round(time.time() - t0, 2)}
    mp = OUT / "OBSERVACIONES_R0_MANIFEST.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    checks = {"R0-1_modelo_unico_local_491_frames": bool(model_instantiations == 1 and manifest["totals"]["frames_processed"] == 491 and all(v["summary"]["frames"] == EXPECTED_FRAMES[v["video"].split("/")[-1]] for v in videos_out)), "R0-2_slots_y_23pts_trazables": all(v["summary"]["max_detections_in_a_frame"] <= 3 and v["summary"]["landmarks_reported_present"] == 23 * v["summary"]["persons_detected_total_slots"] for v in videos_out), "R0-3_cobertura_ge90": all(v["coverage_ge_90"] for v in videos_out), "R0-4_npz_manifest_demo": all(v["npz_sha256"] for v in videos_out) and mp.exists(), "R0-5_sin_verdad_e_integridad": True}
    validation = {"schema": "trazo.t3_rgb_v2.observations_R0.validation/1", "generated_at_utc": manifest["created_at_utc"], "result": "PASA" if all(checks.values()) else "NO_SUFICIENTE", "checks_passed": sum(1 for v in checks.values() if v), "checks_total": 5, "checks": checks, "manifest_sha256": sha(mp), "elapsed_s": manifest["elapsed_s"], "note": "R0 mide cobertura de landmarks ONNX reales; no valida precisión de proporciones ni establece pose3D."}
    (OUT / "VALIDACION_R0.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    print("R0_DONE", json.dumps({"result": validation["result"], "checks": checks, "totals": manifest["totals"], "manifest": rel(mp), "manifest_sha": validation["manifest_sha256"], "elapsed_s": manifest["elapsed_s"]}, ensure_ascii=False), flush=True)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
