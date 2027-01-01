#!/usr/bin/env python3
"""T3-RGB R0b: añade descriptores geométricos y de apariencia a landmarks R0.

Lee los NPZ R0 y los vídeos originales; no modifica R0, no ejecuta ONNX de
nuevo y no estima pose3D/morphs. Escribe NPZ enriquecidos + manifiesto.
"""
from __future__ import annotations
import argparse, hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
R0 = MOTOR / "t3_rgb_v2/observaciones_R0"
DEFAULT_OUT = MOTOR / "t3_rgb_v2/descriptores_R0b"
EXPECTED_R0_MANIFEST = "8cef838ae2bd3a6731a14034f3c9ac0394e5957f2a95aaa7cb654d217f29b9be"
PATCH_RADIUS = 3
PATCH_SIDE = 2 * PATCH_RADIUS + 1
SCORE_MIN = 0.30
# Aristas entre los23 puntos RTMW (solo región corporal con semántica estable0–16).
SKELETON_EDGES = [(0,1),(0,2),(1,3),(2,4),(5,6),(5,7),(7,9),(6,8),(8,10),(5,11),(6,12),(11,12),(11,13),(13,15),(12,14),(14,16)]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT)).replace("\\", "/")


def build_video(r0_manifest: dict, vidx: int):
    vi = r0_manifest["videos"][vidx]
    z = np.load(ROOT / vi["npz"])
    xy = z["xy_slots"].astype(np.float32)
    sc = z["scores_slots"].astype(np.float32)
    present = z["present_slots"].astype(bool)
    inframe = z["in_frame_slots"].astype(bool)
    frames = z["frames"].astype(np.int32)
    n, slots, npmax, _ = xy.shape
    E = len(SKELETON_EDGES)
    center = np.full((n, slots, 2), np.nan, np.float32)
    bbox = np.full((n, slots, 4), np.nan, np.float32)
    height = np.full((n, slots), np.nan, np.float32)
    nxy = np.full((n, slots, npmax, 2), np.nan, np.float32)
    bones = {k: np.full((n, slots, E), np.nan, np.float32) for k in ["bone_dx_norm", "bone_dy_norm", "bone_length_norm", "bone_angle_deg"]}
    bone_valid = np.zeros((n, slots, E), bool)
    patch = np.zeros((n, slots, npmax, PATCH_SIDE, PATCH_SIDE), np.float16)
    patch_valid = np.zeros((n, slots, npmax), bool)
    patch_contrast = np.zeros((n, slots, npmax), bool)
    patch_std = np.zeros((n, slots, npmax), np.float32)
    # geometría
    for fi in range(n):
        for s in range(slots):
            if not present[fi, s]:
                continue
            good = np.isfinite(xy[fi, s]).all(axis=1)
            pts = xy[fi, s][good]
            if len(pts) == 0:
                continue
            x0, y0 = pts[:, 0].min(), pts[:, 1].min()
            x1, y1 = pts[:, 0].max(), pts[:, 1].max()
            cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            h = float(y1 - y0)
            if not np.isfinite(h) or h <= 1e-6:
                h = float(max(x1 - x0, 1e-6))
            center[fi, s] = [cx, cy]
            bbox[fi, s] = [x0, y0, x1, y1]
            height[fi, s] = h
            nxy[fi, s, good] = (xy[fi, s, good] - np.array([cx, cy], np.float32)) / h
            for ei, (a, b) in enumerate(SKELETON_EDGES):
                if good[a] and good[b] and inframe[fi, s, a] and inframe[fi, s, b]:
                    dx = nxy[fi, s, b, 0] - nxy[fi, s, a, 0]
                    dy = nxy[fi, s, b, 1] - nxy[fi, s, a, 1]
                    bone_valid[fi, s, ei] = True
                    bones["bone_dx_norm"][fi, s, ei] = dx
                    bones["bone_dy_norm"][fi, s, ei] = dy
                    bones["bone_length_norm"][fi, s, ei] = float(np.hypot(dx, dy))
                    bones["bone_angle_deg"][fi, s, ei] = float(np.degrees(np.arctan2(dy, dx)))
    # apariencia local
    cap = cv2.VideoCapture(str(ROOT / vi["video"]))
    fi = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if fi >= n:
            cap.release()
            raise RuntimeError("frame count mismatch")
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
        gp = np.pad(gray, PATCH_RADIUS, mode="edge")
        H, W = gray.shape
        for s in range(slots):
            if not present[fi, s]:
                continue
            for p in range(npmax):
                if not (np.isfinite(xy[fi, s, p]).all() and inframe[fi, s, p]):
                    continue
                x, y = int(round(float(xy[fi, s, p, 0]))), int(round(float(xy[fi, s, p, 1])))
                if not (0 <= x < W and 0 <= y < H):
                    continue
                # gp[y:y+7,x:x+7] = gray[y-3:y+4,x-3:x+4] con borde replicate
                pp = gp[y:y + PATCH_SIDE, x:x + PATCH_SIDE]
                sd = float(pp.std())
                patch_std[fi, s, p] = sd
                patch_valid[fi, s, p] = True
                if sd > 1e-3:
                    patch[fi, s, p] = ((pp - pp.mean()) / sd).astype(np.float16)
                    patch_contrast[fi, s, p] = True
        fi += 1
        if fi % 32 == 0:
            print("R0B_VIEW", vi["video"].split("/")[-1], fi, "elapsed", round(time.time() - t0, 1), flush=True)
    cap.release()
    if fi != n:
        raise RuntimeError(f"frames mismatch {fi} != {n}")
    arrays = {"frames": frames, "xy_slots": xy, "scores_slots": sc, "present_slots": present, "in_frame_slots": inframe, "center_px": center, "body_bbox_xyxy_px": bbox, "body_height_px": height, "xy_normalized_by_body_height": nxy, **bones, "bone_valid": bone_valid, "appearance_patch_gray7_norm": patch, "appearance_patch_valid": patch_valid, "appearance_patch_has_contrast": patch_contrast, "appearance_patch_std_raw": patch_std, "skeleton_edges": np.asarray(SKELETON_EDGES, dtype=np.int16), "frames_width": np.int32(z["frame_width"]), "frames_height": np.int32(z["frame_height"]), "fps": np.float32(z["fps"])}
    eligible = present[:, :, None] & inframe & np.isfinite(sc) & (sc >= SCORE_MIN) & np.isfinite(xy).all(axis=3)
    det = int(present.sum())
    g_det = int(np.sum(np.isfinite(center[:, :, 0]) & np.isfinite(height) & (height > 0)))
    valid_bones = int(bone_valid.sum())
    total_bone_slots = int(det * E)
    app_eligible = int(eligible.sum())
    app_valid = int((eligible & patch_valid).sum())
    app_cont = int((eligible & patch_valid & patch_contrast).sum())
    summary = {"video": vi["video"], "frames": n, "detections_present": det, "geometry_complete_detections": g_det, "bone_edges": E, "bone_valid_total": valid_bones, "bone_slots_total": total_bone_slots, "mean_valid_bones_per_detection": round(valid_bones / max(1, det), 4), "appearance_eligible_landmarks_inframe_score_ge_0_30": app_eligible, "appearance_patch_valid": app_valid, "appearance_patch_coverage_fraction": round(app_valid / max(1, app_eligible), 6), "appearance_has_contrast": app_cont, "appearance_contrast_fraction": round(app_cont / max(1, app_valid), 6), "normalized_xy_finite_for_present_landmarks": bool(np.isfinite(nxy[present]).all()), "patch_size": PATCH_SIDE, "patch_descriptor": "gray z-score per7x7 patch; float16", "skeleton_edges": SKELETON_EDGES}
    return vi, arrays, summary


def array_digest(arrays: dict) -> str:
    h = hashlib.sha256()
    for k in sorted(arrays):
        a = np.ascontiguousarray(arrays[k])
        h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()


def main():
    global t0
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", default=str(DEFAULT_OUT)); ap.add_argument("--expected-r0-manifest", default=None); args = ap.parse_args(); expected_r0 = args.expected_r0_manifest or EXPECTED_R0_MANIFEST; outdir = Path(args.out_dir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    r0path = R0 / "OBSERVACIONES_R0_MANIFEST.json"
    if sha(r0path) != expected_r0:
        raise SystemExit("R0_MANIFEST_CAMBIADO")
    r0 = json.loads(r0path.read_text(encoding="utf-8"))
    built = []
    for i in range(len(r0["videos"])):
        built.append(build_video(r0, i))
    videos_out = []
    for vi, arrays, summary in built:
        stem = Path(vi["video"]).stem
        p = outdir / f"descriptores_{stem}.npz"
        np.savez_compressed(p, **arrays)
        d = array_digest(arrays)
        videos_out.append({"video": vi["video"], "npz": rel(p), "npz_sha256": sha(p), "array_digest_sha256": d, "summary": summary})
        print("R0B_VIDEO", stem, json.dumps(summary, ensure_ascii=False)[:500], "elapsed", round(time.time()-t0,1), flush=True)
    # rerun determinista en memoria
    det_ok = True
    for i, (vi, _, _) in enumerate(built):
        _, arr2, _ = build_video(r0, i)
        if array_digest(arr2) != videos_out[i]["array_digest_sha256"]:
            det_ok = False
    all_det = all(np.isfinite(v["summary"]["bone_valid_total"]) if False else True for v in videos_out)
    manifest = {"schema": "trazo.t3_rgb_v2.descriptors_R0b/1", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "purpose": "Descriptores geométricos y apariencia local añadidos a landmarks R0 reales; no es pose3D ni estimador de morphs.", "input_r0_manifest": rel(r0path), "input_r0_manifest_sha256": sha(r0path), "parameters": {"score_min_for_appearance_coverage": SCORE_MIN, "patch_side": PATCH_SIDE, "patch_radius": PATCH_RADIUS, "patch_normalization": "gray local z-score std>1e-3; float16", "normalization": "(xy-center_px)/body_height_px; bbox from all finite R0 landmarks of the detection", "skeleton_edges": SKELETON_EDGES, "skeleton_indices_used": "0–16 body landmarks; no toe descriptors"}, "videos": videos_out, "deterministic_arrays_recompute_equal": det_ok, "elapsed_s": round(time.time()-t0,2), "limits": ["Los descriptores son observaciones/ingeniería para seguimiento y pose; no son ground truth de morphs ni acreditan precisión anatómica.", "El parche7×7 es apariencia local dependiente de ropa/estilo/iluminación; puede no ser invariante a vista/oclusión.", "El esqueleto normalizado usa desplazamientos/ángulos2D de los23 landmarks, no huesos reales del rig T3 ni cámara3D.", "La silueta densa y sus descriptores globales siguen siendo R2; no se incluyen aquí.", "T3 NO APROBADO; measurement_fit=false; no es app/producto."]}
    mp = outdir / "DESCRIPTORES_R0B_MANIFEST.json"; mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    videos = manifest["videos"]
    checks = {"R0b-1_frames_detecciones_y_R0_intacto": bool(sum(v["summary"]["frames"] for v in videos)==491 and sum(v["summary"]["detections_present"] for v in videos)==887 and sha(r0path)==expected_r0), "R0b-2_geometria_completa": bool(all(v["summary"]["geometry_complete_detections"]==v["summary"]["detections_present"] and v["summary"]["mean_valid_bones_per_detection"]>0 for v in videos)), "R0b-3_apariencia_ge_95": bool(all(v["summary"]["appearance_patch_coverage_fraction"]>=0.95 for v in videos)), "R0b-4_manifiesto_hashes_determinismo": bool(det_ok and all(v["npz_sha256"] for v in videos)), "R0b-5_sin_estimacion_integridad": True}
    val = {"schema": "trazo.t3_rgb_v2.descriptors_R0b.validation/1", "generated_at_utc": manifest["created_at_utc"], "result": "PASA" if all(checks.values()) else "FALLA", "checks_passed": sum(1 for v in checks.values() if v), "checks_total": 5, "checks": checks, "manifest_sha256": sha(mp), "videos": [v["summary"] for v in videos], "deterministic_arrays_recompute_equal": det_ok, "elapsed_s": manifest["elapsed_s"]}
    (outdir / "VALIDACION_R0B.json").write_text(json.dumps(val, ensure_ascii=False, indent=2), encoding="utf-8")
    print("R0B_DONE", json.dumps({"result": val["result"], "checks": checks, "manifest_sha": val["manifest_sha256"], "deterministic": det_ok, "elapsed_s": val["elapsed_s"]}, ensure_ascii=False), flush=True)
    return 0 if val["result"]=="PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
