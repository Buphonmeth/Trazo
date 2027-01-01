#!/usr/bin/env python
"""Trazo — normalizador articulado de landmarks 2D (T1, línea base anatómica).

Lee las 23 landmarks RTMW por fotograma, alinea el tronco a un canon vertical y
mide cadenas articuladas (hombro-codo-muñeca, cadera-rodilla-tobillo). Guarda
coordenadas normalizadas, validez por punto y ángulos/longitudes de hueso.
No modifica mallas, no es una reconstrucción 3D ni validación anatómica.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/references/pose_gait_metrics/pose_landmarks.npz"
OUT = ROOT / "docs/references/pose_carving/articulated_v01"
NAMES = ["nose", "eye_l", "eye_r", "ear_l", "ear_r", "shoulder_l", "shoulder_r", "elbow_l", "elbow_r", "wrist_l", "wrist_r", "hip_l", "hip_r", "knee_l", "knee_r", "ankle_l", "ankle_r", "toe_big_l", "toe_small_l", "toe_big_r", "toe_small_r", "heel_l", "heel_r"]
TORSO = [5, 6, 11, 12]
CHAINS = {
    "arm_l": [5, 7, 9], "arm_r": [6, 8, 10],
    "leg_l": [11, 13, 15], "leg_r": [12, 14, 16],
}


def angle_deg(v):
    return float(np.degrees(np.arctan2(v[1], v[0])))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(SRC, allow_pickle=True)
    xy = z["xy_px"].astype(float)
    sc = z["scores"].astype(float)
    frames = z["frames"].astype(int)
    H, W = float(z["frame_height"][0]), float(z["frame_width"][0])
    n, k, _ = xy.shape
    valid = np.isfinite(xy).all(axis=2) & (sc >= 0.10)
    c1 = np.array([W / 2.0, 0.30 * H])
    c2 = np.array([W / 2.0, 0.70 * H])
    canon = np.full((n, k, 2), np.nan, np.float32)
    transforms = []
    rows = []
    avail = np.zeros(k, dtype=int)
    for i in range(n):
        ok = valid[i, TORSO].all()
        if not ok:
            rows.append({"frame": int(frames[i]), "status": "TORSO_INVALIDO"})
            continue
        p0 = xy[i, [5, 6]].mean(axis=0)
        p1 = xy[i, [11, 12]].mean(axis=0)
        v = p1 - p0
        L = float(np.linalg.norm(v))
        if L < 20:
            rows.append({"frame": int(frames[i]), "status": "TORSO_COLAPSADO"})
            continue
        ang = angle_deg(v) - np.pi / 2.0
        th = np.radians(ang)
        Rm = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        s = float((c2 - c1)[1] / L)
        M = s * Rm
        t = c1 - M @ p0
        transforms.append({"frame": int(frames[i]), "matrix2x3": np.hstack([M, t.reshape(2, 1)]).tolist(), "angle_correction_deg": float(ang * 180 / np.pi), "scale": s, "torso_len_px": L})
        # Los landmarks válidos se transforman; los inválidos quedan NaN (no se inventan).
        good = valid[i]
        canon[i, good] = (xy[i, good] @ M.T) + t
        avail += good.astype(int)
        row = {"frame": int(frames[i]), "status": "NORMALIZADO_TORSO", "landmarks_valid": int(good.sum()), "torso_len_px": round(L, 3), "scale": round(s, 6), "angle_correction_deg": round(float(ang * 180 / np.pi), 4)}
        # Ángulos de cadena en el sistema ya normalizado del torso.
        for chain, idx in CHAINS.items():
            a, b, c = idx
            if good[a] and good[b] and good[c]:
                qa, qb, qc = canon[i, a], canon[i, b], canon[i, c]
                r1 = qb - qa
                r2 = qc - qb
                ang1, ang2 = angle_deg(r1), angle_deg(r2)
                row[f"{chain}_upper_deg"] = round(ang1, 3)
                row[f"{chain}_lower_deg"] = round(ang2, 3)
                row[f"{chain}_flexion_deg"] = round((ang2 - ang1 + 180) % 360 - 180, 3)
                row[f"{chain}_upper_len_px"] = round(float(np.linalg.norm(r1)), 3)
                row[f"{chain}_lower_len_px"] = round(float(np.linalg.norm(r2)), 3)
        rows.append(row)
    np.savez_compressed(OUT / "articulated_landmarks_normalized.npz", frames=frames, canonical_xy_px=canon, valid=valid, scores=sc, names=np.array(NAMES))
    with (OUT / "articulation_frames.csv").open("w", newline="", encoding="utf-8") as f:
        cols = sorted({k for r in rows for k in r})
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    (OUT / "torso_transforms.json").write_text(json.dumps(transforms, ensure_ascii=False), encoding="utf-8")
    valid_frames = sum(r["status"] == "NORMALIZADO_TORSO" for r in rows)
    reg = {
        "schema": "trazo.articulated_pose_2d/1",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "NORMALIZADOR_ARTICULADO_LANDMARKS_2D / NO_MALLA / NO_3D",
        "source": "docs/references/pose_gait_metrics/pose_landmarks.npz",
        "frames": n,
        "frames_torso_normalized": int(valid_frames),
        "frames_torso_invalid": n - int(valid_frames),
        "landmark_availability_frames": {NAMES[j]: int(avail[j]) for j in range(k)},
        "landmark_names": NAMES,
        "chains": {"arm_l": [5, 7, 9], "arm_r": [6, 8, 10], "leg_l": [11, 13, 15], "leg_r": [12, 14, 16]},
        "measures": "similitud de tronco (hombros5/6 y caderas11/12) y ángulos/longitudes de cadenas articuladas; NaN para landmarks no válidos, sin inventar.",
        "limitations": [
            "Es normalización de landmarks: no deforma máscaras ni rotan segmentos en la malla.",
            "Los ángulos de cadena son 2D dependientes de la vista; no son pose 3D ni verdad anatómica.",
            "No valida R1–R6/R7 ni desbloquea measurement_fit; T3 no se modifica.",
        ],
        "geometry_changed": False, "measurement_fit": False, "r7_applied": 0,
    }
    (OUT / "articulated_pose_registry.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ARTICULATED_POSE_OK", json.dumps({"frames": n, "normalized": int(valid_frames), "availability": reg["landmark_availability_frames"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
