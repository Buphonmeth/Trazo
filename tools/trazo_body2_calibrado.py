#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BODY2 calibrado R2 reutilizable: una máscara + 23 landmarks → anchos 2D.

Réplica de la fórmula aprobada en trazo_body_thickness_calibrated.py (R2):
- el lado se comprueba por centroide de la clase frente al punto medio RTMW;
- se salta al núcleo de la máscara (DT>=0.6*DTmax) más cercano al punto medio;
- se mide la intersección continua perpendicular al hueso en ese punto.
No es circunferencia ni verdad3D. Un side_match falso impide llamarlo medida directa.
"""
from __future__ import annotations
import numpy as np
import cv2

MAP = {"left_upper_arm": (11, 5, 7), "left_lower_arm": (7, 7, 9), "right_upper_arm": (20, 6, 8), "right_lower_arm": (16, 8, 10), "left_upper_leg": (12, 11, 13), "left_lower_leg": (8, 13, 15), "right_upper_leg": (21, 12, 14), "right_lower_leg": (17, 14, 16)}
OPP = {"left_upper_arm": "right_upper_arm", "left_lower_arm": "right_lower_arm", "right_upper_arm": "left_upper_arm", "right_lower_arm": "left_lower_arm", "left_upper_leg": "right_upper_leg", "left_lower_leg": "right_lower_leg", "right_upper_leg": "left_upper_leg", "right_lower_leg": "left_lower_leg"}
PART_TO_FKEY = {"left_upper_arm": "upper_arm:left", "right_upper_arm": "upper_arm:right", "left_lower_arm": "lower_arm:left", "right_lower_arm": "lower_arm:right", "left_upper_leg": "upper_leg:left", "right_upper_leg": "upper_leg:right", "left_lower_leg": "lower_leg:left", "right_lower_leg": "lower_leg:right"}


def width_perp(mask, ce, di, max_t=250, step=.5):
    c = np.asarray(ce, float); d = np.asarray(di, float); n = np.array([-d[1], d[0]], float); z = np.linalg.norm(n)
    if z < 1e-9:
        return None, "direccion_nula"
    n /= z
    ts = np.arange(-max_t, max_t + step * .5, step); xs = np.rint(c[0] + ts * n[0]).astype(int); ys = np.rint(c[1] + ts * n[1]).astype(int)
    ok = (xs >= 0) & (xs < mask.shape[1]) & (ys >= 0) & (ys < mask.shape[0]); val = np.zeros(len(ts), bool); val[ok] = mask[ys[ok], xs[ok]]; mid = len(ts) // 2
    if not val[mid]:
        return None, "centro_fuera_mascara_parte"
    l = mid
    while l > 0 and val[l - 1]: l -= 1
    r = mid
    while r < len(ts) - 1 and val[r + 1]: r += 1
    if l == 0 or r == len(ts) - 1:
        return None, "ancho_toca_limite_muestreo"
    return float((r - l) * step), "ok"


def measure_calibrated(lab, pts, legacy_parts=None, precision=6):
    """Devuelve el mismo esquema `body2` con new_mid_width_norm_by_sqrt_torso_area."""
    a = np.asarray(lab)
    if a.shape != (1200, 900) and a.ndim != 2:
        raise ValueError("Máscara de segmentación inválida")
    pts = np.asarray(pts, float)
    if pts.shape[0] < 22 or pts.shape[1] < 2 or not np.isfinite(pts[:22, :2]).all():
        raise ValueError("Se necesitan los primeros22 landmarks RTMW finitos para BODY2 calibrado")
    torso = (a == 22).astype(np.uint8); ta = int(torso.sum()); scale = float(np.sqrt(max(1, ta))); parts = {}
    for name, (cid, i0, i1) in MAP.items():
        mask = (a == cid).astype(np.uint8); area = int(mask.sum()); rec = {"class_id": cid, "present": bool(area > 0)}
        if legacy_parts and name in legacy_parts:
            old = legacy_parts[name]
            rec.update({"old_mid_width_px": old.get("mid_width_px"), "old_width_valid": old.get("mid_width_px") is not None})
        if area == 0:
            rec.update({"side_match": None, "new_mid_width_px": None, "new_mid_width_norm_by_sqrt_torso_area": None, "abstention": "clase_ausente"}); parts[name] = rec; continue
        ys, xs = np.where(mask > 0); cx = float(xs.mean()); p0 = np.array(pts[i0][:2]); p1 = np.array(pts[i1][:2]); midexp = (p0 + p1) / 2; opp = OPP[name]; o0 = np.array(pts[MAP[opp][1]][:2]); o1 = np.array(pts[MAP[opp][2]][:2]); midopp = (o0 + o1) / 2
        d_exp = abs(cx - midexp[0]); d_opp = abs(cx - midopp[0]); side = bool(d_exp <= d_opp)
        dt = cv2.distanceTransform(mask, cv2.DIST_L2, 5); dtmax = float(dt.max()); core = (dt >= 0.6 * dtmax) & (mask > 0); cy, cx2 = np.where(core); dist = np.sqrt((cx2 - midexp[0]) ** 2 + (cy - midexp[1]) ** 2); j = int(np.argmin(dist)); snap = np.array([float(cx2[j]), float(cy[j])]); snapdist = float(dist[j]); pw, why = width_perp(mask, snap, p1 - p0)
        rec.update({"side_match": side, "centroid_x": round(cx, 2), "expected_mid_x": round(float(midexp[0]), 2), "opposite_mid_x": round(float(midopp[0]), 2), "distance_expected_side_px": round(float(d_exp), 2), "distance_opposite_side_px": round(float(d_opp), 2), "dt_max_px": round(dtmax, 3), "snap_point_px": [round(float(snap[0]), 2), round(float(snap[1]), 2)], "snap_distance_px": round(snapdist, 3), "snap_distance_norm_by_sqrt_torso_area": round(snapdist / scale, 6), "new_mid_width_px": None if pw is None else round(pw, 4), "new_mid_width_norm_by_sqrt_torso_area": None if pw is None else round(pw / scale, precision), "abstention": None if pw is not None else why}); parts[name] = rec
    return {"torso_area_px": ta, "sqrt_torso_area": scale, "parts": parts, "formula_kind": "BODY2_CALIBRADO_R2"}


def widths_from_body2(b2):
    widths = {}; valid = {}; reasons = {}
    for part, fkey in PART_TO_FKEY.items():
        q = b2["parts"][part]; val = q.get("new_mid_width_norm_by_sqrt_torso_area")
        geometric = bool(q.get("present") and val is not None and np.isfinite(val) and float(val) > 0)
        v = bool(geometric and q.get("side_match") is True)
        widths[fkey] = float(val) if val is not None and np.isfinite(val) else None
        valid[fkey] = v
        reasons[fkey] = "ok" if v else (q.get("abstention") or ("side_match_falso" if geometric else "sin_ancho_valido"))
    return widths, valid, reasons
