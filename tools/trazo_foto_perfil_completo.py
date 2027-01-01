#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Perfil 2D completo de la foto y traducción a todos los sliders medibles.

Extiende la traducción de anchos BODY2 (14 controles) con dimensiones 2D
adicionales observables en una foto frontal de pie: hombros, cintura, cadera,
glúteo, longitud de torso, cabeza (ancho/alto), rodillas y forma del muslo
(arriba/abajo). Esas dimensiones se comparan con el mismo perfil medido en el
render base T3 (base_000) y se convierten en dosis usando elasticidades
medidas en la geometría real de los morphs (artefacto SENSIBILIDAD_MORFOS_2D).

Es exploratorio y NO es validación anatómica. Las dimensiones que la pose no
permite observar (cintura/cadera en una pose girada o de rodillas, piernas no
de pie, etc.) se rechazan y no se inventan. Las formas de profundidad,
músculo interno, caída mamaria y rostro no son observables en una única foto
frontal 2D y no se modifican por esta vía.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

if hasattr(__import__("sys").stdout, "reconfigure"):
    try: __import__("sys").stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
BASE_SEG = V / "forward_R1/medicion_BODY2_R1/seg/base_000_seg.npy"
BASE_RTMW = V / "forward_R1/medicion_BODY2_R1/rtmw/base_000.npz"
BASE_PROFILE = ROOT / "assets/models/candidates/t3_foto_perfil_completo/PERFIL_BASE_T3_2D.json"
SENS = ROOT / "assets/models/candidates/t3_foto_perfil_completo/SENSIBILIDAD_MORFOS_2D.json"

# Mismos 44 sliders de la pantalla Tamaño (app/src/main/c/screens_modules.c).
UI_KEYS = [
    "measure-calf-circ-incr", "measure-calf-circ-decr", "measure-thigh-circ-incr", "measure-thigh-circ-decr",
    "measure-waist-circ-incr", "measure-waist-circ-decr", "measure-hips-circ-incr", "hip-scale-horiz-incr",
    "hip-scale-depth-incr", "measure-shoulder-dist-decr", "measure-bust-circ-incr", "breast-point-decr",
    "breast-volume-vert-down", "breast-dist-decr", "stomach-tone-incr", "torso-scale-vert-incr",
    "breast-trans-down", "buttocks-volume-incr", "measure-knee-circ-decr", "l-upperleg-scale-horiz-incr",
    "l-upperleg-scale-depth-incr", "l-lowerleg-scale-horiz-incr", "l-lowerleg-scale-depth-incr",
    "l-upperleg-muscle-incr", "l-lowerleg-muscle-incr", "r-upperleg-scale-horiz-incr",
    "r-upperleg-scale-depth-incr", "r-lowerleg-scale-horiz-incr", "r-lowerleg-scale-depth-incr",
    "r-upperleg-muscle-incr", "r-lowerleg-muscle-incr", "torso-muscle-pectoral-incr", "torso-muscle-dorsi-incr",
    "l-upperarm-muscle-incr", "r-upperarm-muscle-incr", "head-scale-horiz-incr", "head-scale-vert-incr",
    "mouth-lowerlip-volume-incr", "eyebrows-angle-up", "trazo_breast_scale_v1", "trazo_glute_scale_v1",
    "trazo_thigh_depth_sin_cadera_lateral_v1", "trazo_muslo_forma_huso_v1", "trazo_mama_plenitud_lateral_v1",
]
# Pares L/R que deben moverse con la misma dosis (política bilateral).
PAIRS = [
    ("l-upperleg-scale-horiz-incr", "r-upperleg-scale-horiz-incr"),
    ("l-upperleg-scale-depth-incr", "r-upperleg-scale-depth-incr"),
    ("l-lowerleg-scale-horiz-incr", "r-lowerleg-scale-horiz-incr"),
    ("l-lowerleg-scale-depth-incr", "r-lowerleg-scale-depth-incr"),
    ("l-upperleg-muscle-incr", "r-upperleg-muscle-incr"),
    ("l-lowerleg-muscle-incr", "r-lowerleg-muscle-incr"),
    ("l-upperarm-muscle-incr", "r-upperarm-muscle-incr"),
]
FIXED = {"trazo_mama_plenitud_lateral_v1"}  # prior calibrado, no se resuelve aquí
UNIT_BOUND = {"breast-dist-decr", "trazo_mama_plenitud_lateral_v1"}
FORWARD_REL = {
    "upper_arm:left": "uarm_L", "upper_arm:right": "uarm_R",
    "lower_arm:left": "farm_L", "lower_arm:right": "farm_R",
    "upper_leg:left": "thigh_avg", "upper_leg:right": "thigh_avg",
    "lower_leg:left": "calf_L", "lower_leg:right": "calf_R",
}
# dimensión del perfil -> (métricas geométricas cuyo cambio relativo se promedia)
DIMS = {
    "shoulder_n": ["shoulder_w"], "waist_n": ["waist_w"], "hip_n": ["hip_w"], "glute_n": ["glute_w"],
    "torso_len_n": ["torso_len"],
}
LAMBDA_NUEVAS = 0.003
HEAD_DIMS_NO_AUTOMATICAS = ["head_w_n", "head_h_n"]
TARGET_REL_MAX = 0.15
DOSE_DELTA_MAX = 0.35


def now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _run(row, center, maxgap=4):
    xs = np.where(row)[0]
    if len(xs) == 0: return None
    runs = []; st = last = int(xs[0])
    for x in xs[1:]:
        x = int(x)
        if x > last + maxgap: runs.append((st, last)); st = x
        last = x
    runs.append((st, last))
    inside = [r for r in runs if r[0] <= center <= r[1]]
    return max(inside, key=lambda r: r[1] - r[0], default=None)


def _leg_run(lab, classes, y):
    yi = int(round(y))
    if yi < 0 or yi >= lab.shape[0]: return None
    xs = np.where(np.isin(lab[yi], classes))[0]
    if len(xs) == 0: return None
    runs = []; st = last = int(xs[0])
    for x in xs[1:]:
        x = int(x)
        if x > last + 6: runs.append((st, last)); st = x
        last = x
    runs.append((st, last))
    r = max(runs, key=lambda r: r[1] - r[0])
    return float(r[1] - r[0] + 1)


def perfil_desde(lab, pts, scores=None, inframe=None, pose=None):
    """Calcula el perfil 2D extendido y su validez por pose. lab HxW, pts 23x2."""
    lab = np.asarray(lab)
    pts = np.asarray(pts, float)
    H, W = lab.shape
    scores = np.ones(23, float) if scores is None else np.asarray(scores, float).reshape(-1)
    inframe = np.isfinite(pts).all(axis=1) if inframe is None else np.asarray(inframe, bool)
    pose = pose or {}
    out = {"schema": "trazo.foto.perfil_2d_completo/1", "generated_at_utc": now(),
           "dims": {}, "valid": {}, "reasons": {}, "gates": {}}
    person = lab > 0
    ys, xs = np.where(person)
    if len(ys) == 0:
        out["error"] = "sin_persona"; out["valid"] = {k: False for k in ("torso", "head", "legs")}
        return out
    top = float(ys.min()); bottom = float(ys.max()); height = bottom - top + 1.0
    sy = (float(pts[5][1]) + float(pts[6][1])) * 0.5
    hy = (float(pts[11][1]) + float(pts[12][1])) * 0.5
    cx = (float(pts[11][0]) + float(pts[12][0])) * 0.5
    shoulder_dist = float(np.hypot(*(pts[5] - pts[6])))
    hip_dist = float(np.hypot(*(pts[11] - pts[12])))
    knees_ok_scores = all(scores[i] >= 0.6 and inframe[i] for i in (5, 6, 11, 12))
    shoulders_ok = all(scores[i] >= 0.6 and inframe[i] for i in (5, 6)) and shoulder_dist / height >= 0.10 and abs(float(pts[5][1] - pts[6][1])) / max(1.0, shoulder_dist) <= 0.12
    hips_ok = all(scores[i] >= 0.6 and inframe[i] for i in (11, 12)) and hip_dist / height >= 0.10 and abs(float(pts[11][1] - pts[12][1])) / max(1.0, hip_dist) <= 0.15
    sym = bool(pose.get("symmetry_ok")) and float(pose.get("pose_symmetry_error") or 9.0) <= 0.12
    ears_ok = all(scores[i] >= 0.6 and inframe[i] for i in (3, 4)) and all(scores[i] >= 0.6 and inframe[i] for i in (0, 1, 2))
    ear_dist = float(np.hypot(*(pts[3] - pts[4])))
    face_yaw = abs((float(pts[3][0]) - float(pts[0][0])) - (float(pts[0][0]) - float(pts[4][0]))) / max(1.0, ear_dist)
    head_frontal = ears_ok and ear_dist / height >= 0.07 and ear_dist / height <= 0.28 and face_yaw <= 0.30
    ankle_ok = all(scores[i] >= 0.5 and inframe[i] for i in (13, 14, 15, 16))
    standing = ankle_ok and (float(pts[13][1]) - hy) >= 0.12 * height and (float(pts[15][1]) - float(pts[13][1])) >= 0.10 * height and (float(pts[14][1]) - hy) >= 0.12 * height and (float(pts[16][1]) - float(pts[14][1])) >= 0.10 * height and hips_ok
    g = {"pose_frontal": sym, "shoulders_ok": shoulders_ok, "hips_ok": hips_ok, "head_frontal": head_frontal, "standing": standing,
         "pose_symmetry_error": pose.get("pose_symmetry_error"), "height_px": height, "shoulder_dist_px": shoulder_dist, "hip_dist_px": hip_dist,
         "ear_dist_px": ear_dist, "face_yaw": face_yaw, "top_y": top, "shoulder_y": sy, "hip_y": hy, "cx": cx}
    out["gates"] = g
    # filas de tronco: torso + ropa superior/inferior, run que contiene el eje de cadera
    def torso_w(y, classes=(22, 23, 13)):
        yi = int(round(y))
        if yi < 0 or yi >= lab.shape[0]: return None
        r = _run(np.isin(lab[yi], classes), int(round(cx)))
        return float(r[1] - r[0] + 1) if r else None
    torso_vals = {
        "shoulder_px": torso_w(sy + 0.02 * (hy - sy)),
        "waist_px": torso_w(sy + 0.58 * (hy - sy)),
        "hip_px": torso_w(hy + 0.02 * (hy - sy)),
        "glute_px": torso_w(hy + 0.08 * (hy - sy)),
        "torso_len_px": float(np.hypot(*(pts[11:13].mean(0) - pts[5:7].mean(0)))),
    }
    torso_valid = sym and shoulders_ok and hips_ok and all(v is not None for v in torso_vals.values()) and 0.18 <= torso_vals["torso_len_px"] / height <= 0.45
    for k, v in torso_vals.items():
        nm = {"shoulder_px": "shoulder_n", "waist_px": "waist_n", "hip_px": "hip_n", "glute_px": "glute_n", "torso_len_px": "torso_len_n"}[k]
        out["dims"][nm] = (v / height) if v is not None else None
        out["valid"][nm] = bool(torso_valid and v is not None)
        out["reasons"][nm] = "ok" if out["valid"][nm] else ("pose_no_frontal" if not sym else ("hombros_no_validos" if not shoulders_ok else ("caderas_no_validas" if not hips_ok else "silueta_no_disponible")))
    out["dims"]["shoulder_px"] = torso_vals["shoulder_px"]; out["dims"]["waist_px"] = torso_vals["waist_px"]
    out["dims"]["hip_px"] = torso_vals["hip_px"]; out["dims"]["glute_px"] = torso_vals["glute_px"]
    out["dims"]["torso_len_px"] = torso_vals["torso_len_px"]
    # cabeza: ancho entre orejas y alto desde coronilla hasta línea de hombros
    head_w_px = ear_dist; head_h_px = sy - top
    head_valid = sym and head_frontal and head_w_px > 0 and head_h_px > 0
    for nm, v in (("head_w_n", head_w_px / height), ("head_h_n", head_h_px / height)):
        out["dims"][nm] = v; out["valid"][nm] = bool(head_valid)
        out["reasons"][nm] = "ok" if head_valid else ("pose_no_frontal" if not sym else ("cara_no_frontal_o_puntos_debiles" if not head_frontal else "cabeza_no_medible"))
    out["dims"]["head_w_px"] = head_w_px; out["dims"]["head_h_px"] = head_h_px
    # piernas: solo de pie, rodillas/ankles por debajo de cadera
    kyL, kyR = float(pts[13][1]), float(pts[14][1])
    hyL, hyR = float(pts[11][1]), float(pts[12][1])
    leg_px = {}
    for side, classes, y_hip, y_knee in (("L", (12, 8), hyL, kyL), ("R", (21, 17), hyR, kyR)):
        leg_px[f"thigh_up_{side}_px"] = _leg_run(lab, classes, y_hip + 0.30 * (y_knee - y_hip))
        leg_px[f"thigh_lo_{side}_px"] = _leg_run(lab, classes, y_hip + 0.70 * (y_knee - y_hip))
        leg_px[f"knee_{side}_px"] = _leg_run(lab, classes, y_knee)
    leg_valid = sym and standing and all(v is not None for v in leg_px.values())
    for nm, sides in (("thigh_up_n", ("thigh_up_L_px", "thigh_up_R_px")), ("thigh_lo_n", ("thigh_lo_L_px", "thigh_lo_R_px")), ("knee_n", ("knee_L_px", "knee_R_px"))):
        vals = [leg_px[s] for s in sides if leg_px.get(s)]
        out["dims"][nm] = (sum(vals) / len(vals) / height) if vals else None
        out["valid"][nm] = bool(leg_valid and vals)
        out["reasons"][nm] = "ok" if out["valid"][nm] else ("pose_no_frontal" if not sym else ("no_de_pie_o_puntos_debiles" if not standing else "silueta_pierna_no_disponible"))
    for k, v in leg_px.items(): out["dims"][k] = v
    out["dims"]["height_px"] = height
    return out


def cargar_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def aptitud_pose_foto(lab, pts, scores=None, inframe=None, pose=None):
    """Decide si la foto sirve para aplicar proporciones corporales.

    Exige persona de pie, frontal y completa: cadena cadera→rodilla→tobillo
    vertical en ambos lados, hombros/caderas/rodillas/tobillos/muñecas fuertes,
    hombros y caderas nivelados, simetría de pose y pies dentro de la imagen
    (sin tocar el borde inferior). Una foto sentada, arrodillada, girada o
    cortada deja `apta=false` con motivos y no debe traducirse ni aplicarse.
    """
    lab = np.asarray(lab); pts = np.asarray(pts, float); H, W = lab.shape
    scores = np.ones(23, float) if scores is None else np.asarray(scores, float).reshape(-1)
    inframe = np.isfinite(pts).all(axis=1) if inframe is None else np.asarray(inframe, bool)
    pose = pose or {}
    person = lab > 0
    ys, xs = np.where(person)
    out = {"schema": "trazo.foto.aptitud_pose_proporciones/1", "apta": False, "de_pie": False,
           "frontal": False, "cuerpo_completo": False, "reasons": [], "resumen_ui": ""}
    if len(ys) == 0:
        out["reasons"] = ["sin_persona"]; out["resumen_ui"] = "No se detectó persona en la imagen."
        return out
    top = float(ys.min()); bottom = float(ys.max()); height = bottom - top + 1.0
    margin_bottom = float((H - 1) - bottom)
    def strong(i, thr=0.5):
        return bool(scores[i] >= thr and inframe[i] and np.isfinite(pts[i]).all())
    hombros = all(strong(i, 0.6) for i in (5, 6)); caderas = all(strong(i, 0.6) for i in (11, 12))
    rodillas = all(strong(i, 0.5) for i in (13, 14)); tobillos = all(strong(i, 0.5) for i in (15, 16))
    munecas = all(strong(i, 0.5) for i in (9, 10))
    sy = (float(pts[5][1]) + float(pts[6][1])) * 0.5; hy = (float(pts[11][1]) + float(pts[12][1])) * 0.5
    tronco_vertical = bool(hombros and caderas and (hy - sy) >= 0.18 * height)
    piernas = {}; legs_ok = True
    for side, (hip_i, knee_i, ankle_i) in (("L", (11, 13, 15)), ("R", (12, 14, 16))):
        dy_m = float(pts[knee_i][1] - pts[hip_i][1]); dy_p = float(pts[ankle_i][1] - pts[knee_i][1])
        ok = bool(dy_m >= 0.10 * height and dy_p >= 0.08 * height)
        piernas[side] = {"dy_muslo_px": round(dy_m, 2), "dy_pantorrilla_px": round(dy_p, 2), "ok": ok}
        legs_ok = legs_ok and ok
    de_pie = bool(hombros and caderas and rodillas and tobillos and legs_ok and tronco_vertical)
    pies_visibles = bool(margin_bottom >= 3.0 and tobillos)
    cuerpo_completo = bool(pies_visibles and rodillas and munecas)
    sym = bool(pose.get("symmetry_ok")) and float(pose.get("pose_symmetry_error") or 9.0) <= 0.12
    sh_d = float(np.hypot(*(pts[5] - pts[6]))); hp_d = float(np.hypot(*(pts[11] - pts[12])))
    hombros_nivel = bool(hombros and abs(float(pts[5][1] - pts[6][1])) / max(1.0, sh_d) <= 0.12 and sh_d / height >= 0.12)
    caderas_nivel = bool(caderas and abs(float(pts[11][1] - pts[12][1])) / max(1.0, hp_d) <= 0.15 and hp_d / height >= 0.08)
    frontal = bool(sym and hombros_nivel and caderas_nivel and pose.get("torso_anchors_strong", True))
    reasons = []
    if not frontal: reasons.append("pose_no_frontal_o_asimetrica")
    if not de_pie:
        if not (rodillas and tobillos): reasons.append("rodillas_o_tobillos_no_visibles_o_debiles")
        elif not legs_ok: reasons.append("piernas_no_verticales_pose_sentada_arrodillada_o_recostada")
        if not tronco_vertical: reasons.append("torso_no_vertical_o_puntos_debiles")
    if not pies_visibles: reasons.append("imagen_cortada_sin_pies_visibles")
    if not cuerpo_completo: reasons.append("cuerpo_no_completo_en_la_imagen")
    out.update({"de_pie": bool(de_pie), "frontal": bool(frontal), "cuerpo_completo": bool(cuerpo_completo),
                "hombros": hombros, "caderas": caderas, "rodillas": rodillas, "tobillos": tobillos, "munecas": munecas,
                "tronco_vertical": tronco_vertical, "piernas": piernas,
                "height_px": height, "top_y": top, "bottom_y": bottom, "margen_inferior_px": margin_bottom,
                "image_h": H, "image_w": W, "reasons": reasons})
    out["apta"] = bool(de_pie and frontal and cuerpo_completo)
    if out["apta"]:
        out["resumen_ui"] = "Pose apta: persona de pie, frontal y completa."
    else:
        partes = []
        if not de_pie: partes.append("la persona no está de pie")
        if not pies_visibles or not cuerpo_completo: partes.append("la imagen no muestra el cuerpo completo con pies")
        if not frontal: partes.append("la pose no es frontal/simétrica")
        out["resumen_ui"] = "Foto no apta para proporciones: " + "; ".join(partes) + ". Usa una foto de cuerpo entero, de pie y de frente."
    return out


def perfil_base():
    if not BASE_SEG.exists() or not BASE_RTMW.exists():
        return None
    lab = np.load(BASE_SEG, allow_pickle=False)
    z = np.load(BASE_RTMW, allow_pickle=False)
    pts = z["xy23"]; scores = z["scores"]; inframe = z["in_frame"]
    try:
        import trazo_simetria as simpl
        pose = simpl.pose_check(pts[:23, :2], scores[:23], inframe[:23])
    except Exception:
        pose = {"symmetry_ok": True, "pose_symmetry_error": 0.0}
    return perfil_desde(lab, pts[:23, :2], scores[:23] if scores.size >= 23 else None, inframe[:23] if inframe.size >= 23 else None, pose)


def _grupos(ui_keys, base_dosis, current):
    """Agrupa pares L/R en una sola dosis y deja fijos los priores."""
    pairs_l = {a: b for a, b in PAIRS}
    pairs_r = {b: a for a, b in PAIRS}
    groups = []; seen = set()
    for k in ui_keys:
        if k in seen or k in FIXED: continue
        if k in pairs_l and pairs_l[k] in ui_keys:
            a, b = k, pairs_l[k]; seen.update((a, b))
            bd = 0.5 * (float(base_dosis.get(a, 0.0)) + float(base_dosis.get(b, 0.0)))
            cu = 0.5 * (float(current.get(a, bd)) + float(current.get(b, bd)))
            groups.append({"members": [a, b], "base": bd, "current": cu})
        elif k in pairs_r and pairs_r[k] in ui_keys:
            continue
        else:
            seen.add(k)
            bd = float(base_dosis.get(k, 0.0)); cu = float(current.get(k, bd))
            groups.append({"members": [k], "base": bd, "current": cu})
    return groups


def enriquecer_propuesta(prop, doc, state, model, controls, baseline, vals, valid, provenance, measure_reliability, ridge=None, weights=None, targets=None):
    """Amplía una propuesta ya calculada de los 14 controles a todos los medibles.

    - Los 14 controles del forward calibrado se conservan EXACTAMENTE con la
      dosis que ya calculó el traductor (no se perturba el ajuste de las 8
      salidas BODY2 ni del canal de busto).
    - Las dimensiones 2D nuevas de tronco/cabeza (hombros, cintura, cadera,
      glúteo, longitud de torso, ancho y alto de cabeza) se resuelven con los
      controles no-forward usando elasticidades geométricas de los morphs, y
      descuentan la contribución que ya aportan los 14 controles del forward.
    - Los controles no gobernados se conservan en su valor actual.
    - La propuesta pasa a declarar los 44 sliders de la pantalla Tamaño.
    """
    perfil = doc.get("perfil_2d_completo") if isinstance(doc, dict) else None
    if not isinstance(perfil, dict) or not SENS.exists() or not BASE_PROFILE.exists():
        return prop, {"status": "SIN_PERFIL_O_SENSIBILIDADES", "usado": False}
    sens = cargar_json(SENS)
    basep = cargar_json(BASE_PROFILE)
    elast = sens.get("elasticidades") or {}
    blend_dosis = {k: float(v) for k, v in (sens.get("dosis_base_blend") or {}).items() if v is not None}
    blend_dosis.setdefault("trazo_mama_plenitud_lateral_v1", 0.0)
    control_set = set(controls)
    base_f = {c: float(baseline.get(c, blend_dosis.get(c, 0.0))) for c in controls}
    _morphs = state.get("morphs") or {}
    current = {}
    for k in UI_KEYS:
        cv = _morphs.get(k)
        if cv is None: cv = blend_dosis.get(k, 0.0)
        current[k] = float(cv)
    old_doses = (prop.get("optimizador") or {}).get("dosis_propuesta") or {}
    forward_doses = {}
    for c in controls:
        v = old_doses.get(c)
        forward_doses[c] = float(v) if v is not None else base_f.get(c, 0.0)
    # --- grupos no-forward (pares L/R con una sola dosis) ---
    pairs_l = {a: b for a, b in PAIRS}; pairs_r = {b: a for a, b in PAIRS}
    groups = []; seen = set()
    for k in UI_KEYS:
        if k in seen or k in FIXED or k in control_set: continue
        if k in pairs_l and pairs_l[k] in UI_KEYS:
            a, b = k, pairs_l[k]; seen.update((a, b))
            groups.append({"members": [a, b], "base": 0.5 * (blend_dosis.get(a, 0.0) + blend_dosis.get(b, 0.0)), "current": 0.5 * (current[a] + current[b])})
        elif k in pairs_r and pairs_r[k] in UI_KEYS:
            continue
        else:
            seen.add(k)
            groups.append({"members": [k], "base": blend_dosis.get(k, 0.0), "current": current[k]})
    n = len(groups)
    # --- dimensiones 2D nuevas válidas ---
    base_dims = basep.get("dims") or {}
    dims_new = []
    for nm in DIMS:
        if not (perfil.get("valid") or {}).get(nm): continue
        pv = (perfil.get("dims") or {}).get(nm); bv = base_dims.get(nm)
        if pv is None or bv is None or float(bv) <= 0: continue
        raw = float(pv) / float(bv) - 1.0
        target = max(-TARGET_REL_MAX, min(TARGET_REL_MAX, raw))
        dims_new.append({"nombre": nm, "tipo": "perfil_geometrico", "target_rel": target, "target_rel_original": raw,
                         "objetivo_acotado": abs(raw) > TARGET_REL_MAX, "weight": 0.60, "base": float(bv),
                         "photo": float(pv), "geom": DIMS[nm]})
    A = []; t = []; w = []; offsets = []
    for d in dims_new:
        offset = 0.0
        for c in controls:
            for gm in d["geom"]:
                offset += float((elast.get(c) or {}).get(gm, 0.0)) * (forward_doses[c] - base_f[c])
        row = np.zeros(n)
        for j, g in enumerate(groups):
            acc = [sum(float((elast.get(c) or {}).get(gm, 0.0)) for c in g["members"]) for gm in d["geom"]]
            row[j] = float(np.mean(acc))
        A.append(row); t.append(d["target_rel"] - offset); w.append(d["weight"]); offsets.append(offset)
    # --- resolver solo los controles no-forward; el forward queda fijo ---
    from scipy.optimize import least_squares
    x0 = np.asarray([g["current"] for g in groups], float)
    lo = np.asarray([0.0 if g["members"][0] in UNIT_BOUND else -3.0 for g in groups], float)
    hi = np.asarray([1.0 if g["members"][0] in UNIT_BOUND else 3.0 for g in groups], float)
    x0 = np.clip(x0, lo, hi)
    base_rel = np.asarray([g["base"] for g in groups], float)
    if A and n:
        Am = np.vstack(A); tv = np.asarray(t, float); wv = np.asarray(w, float)
        def resid(v):
            return np.r_[np.sqrt(wv) * (Am @ (v - base_rel) - tv), np.sqrt(LAMBDA_NUEVAS) * (v - x0)]
        opt = least_squares(resid, x0, bounds=(lo, hi), method="trf", xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=5000)
        x1 = np.asarray(opt.x, float)
        x1 = np.clip(x1, x0 - DOSE_DELTA_MAX, x0 + DOSE_DELTA_MAX)
        x1 = np.clip(x1, lo, hi)
        x1 = np.where(np.abs(x1 - x0) < 1e-4, x0, x1)
    else:
        x1 = x0.copy()
    # --- dosis por control (44 sliders) ---
    doses = {}
    for c in controls: doses[c] = forward_doses[c]
    for j, g in enumerate(groups):
        for c in g["members"]: doses[c] = float(x1[j])
    for k in UI_KEYS:
        if k in FIXED: doses[k] = current[k]
        elif k not in doses: doses[k] = current[k]
    # Claves mamarias protegidas por el estado (p. ej. la curva inferior): el
    # flujo de foto no las reescribe aunque el forward tenga un control sobre
    # ellas. Se conserva su valor actual y se deja constancia en la propuesta.
    _mama_curva = (state.get("mama_curva") or {}) if isinstance(state, dict) else {}
    protect = list(_mama_curva.get("proteger_controles") or [])
    if not protect and _mama_curva.get("version") == "2026-12-30":
        protect = ["breast-trans-down", "breast-volume-vert-down"]
    protected_applied = []
    for k in protect:
        if k in doses and k in current:
            doses[k] = float(current[k]); protected_applied.append(k)
    base_vec = {}
    for k in UI_KEYS:
        bv = baseline.get(k)
        if bv is None: bv = blend_dosis.get(k, 0.0)
        base_vec[k] = float(bv)
    current_vec = {k: float(current.get(k, base_vec.get(k, 0.0))) for k in UI_KEYS}
    optp = prop.setdefault("optimizador", {})
    optp["controles"] = list(UI_KEYS)
    optp["dosis_modelo_canonica"] = base_vec
    optp["dosis_estado_editable_actual"] = current_vec
    optp["dosis_propuesta"] = doses
    optp["delta_vs_canonico"] = {k: doses[k] - base_vec[k] for k in UI_KEYS}
    optp["delta_vs_estado_actual"] = {k: doses[k] - current_vec[k] for k in UI_KEYS}
    optp["reemplaza_solo_controles_con_forward"] = False
    optp["perfil_completo"] = {"metodo": "forward calibrado intacto (8 salidas BODY2 + busto) + elasticidades geométricas para dimensiones 2D nuevas de tronco/cabeza con controles no-forward; exploratorio",
                               "lambda_ridge_nuevas": LAMBDA_NUEVAS, "forward_fijo": {c: forward_doses[c] for c in controls},
                               "controles_protegidos_por_estado": protected_applied,
                               "dosis_por_grupo": [{"miembros": g["members"], "dosis": float(x1[j])} for j, g in enumerate(groups)],
                               "n_grupos": n, "n_controles": len(UI_KEYS)}
    changed = [k for k in UI_KEYS if abs(doses[k] - base_vec[k]) > 1e-4]
    resumen = prop.setdefault("resumen", {})
    resumen["controles_cambiados"] = len(changed)
    resumen["controles_limitados_cambiados"] = []
    dims_meta = []
    for i, d in enumerate(dims_new):
        pred = offsets[i] + (float(Am[i] @ (x1 - base_rel)) if A and n else 0.0)
        dims_meta.append({"dim": d["nombre"], "tipo": d["tipo"], "target_rel": d["target_rel"],
                          "target_rel_original": d.get("target_rel_original", d["target_rel"]),
                          "objetivo_acotado": bool(d.get("objetivo_acotado", False)), "weight": d["weight"],
                          "aporte_forward": offsets[i], "pred_rel": pred})
    used_nf = sorted({m for j, g in enumerate(groups) if abs(float(x1[j]) - float(x0[j])) > 1e-4 for m in g["members"]})
    prop["perfil_completo"] = {"usado": True, "base_perfil_sha256": sha(BASE_PROFILE), "sensibilidades_sha256": sha(SENS),
                               "n_dims_nuevas_usadas": len(dims_meta), "n_salidas_body2_usadas": int(sum(1 for k in model["salidas"] if k in valid and valid.get(k))),
                               "dims": dims_meta, "dims_no_usadas_por_diseno": HEAD_DIMS_NO_AUTOMATICAS,
                               "limites": {"target_rel_max": TARGET_REL_MAX, "dose_delta_max": DOSE_DELTA_MAX},
                               "controles_no_forward_movidos": used_nf,
                               "dims_validas": sorted([k for k, v in (perfil.get("valid") or {}).items() if v]),
                               "dims_rechazadas": {k: r for k, r in (perfil.get("reasons") or {}).items() if not (perfil.get("valid") or {}).get(k)},
                               "perfil_foto": perfil.get("dims"), "gates": perfil.get("gates")}
    prop.setdefault("limits", []).append("Perfil 2D completo: el forward calibrado se conserva intacto para las 8 salidas BODY2 y el canal de busto; las dimensiones adicionales de tronco (hombros, cintura, cadera, glúteo, longitud de torso) usan elasticidades geométricas de los morphs con controles no-forward, no un forward validado contra render. Es exploratorio.")
    prop["limits"].append("La cabeza (ancho y alto) NO se ajusta automáticamente desde la foto: el pelo, la coronilla y el estilo hacen la medida poco fiable; se ajusta con los sliders manuales. Los objetivos de las dimensiones nuevas de tronco se acotan a ±15 % y el cambio de dosis a ±0,35 por aplicación.")
    prop["limits"].append("Sólo se usan dimensiones con pose frontal simétrica, de pie y puntos fuertes; una foto girada, sentada o de rodillas deja fuera las medidas de tronco/cabeza (no se inventan). Los morphs de extremidades ya calibrados por el forward, y las formas de profundidad, músculo interno, caída mamaria y rostro, no se infieren de nuevo en esta vía.")
    draft_meta = {"usado": True, "dims_usadas": [d["nombre"] for d in dims_new],
                  "controles_no_forward_movidos": used_nf,
                  "dims_rechazadas": prop["perfil_completo"]["dims_rechazadas"],
                  "salidas_body2": int(sum(1 for k in model["salidas"] if k in valid and valid.get(k)))}
    return prop, draft_meta

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("base", help="genera el perfil 2D del render base T3")
    sub.add_parser("mostrar", help="muestra el perfil base")
    a = ap.parse_args()
    if a.cmd == "base":
        p = perfil_base()
        if p is None: print("SIN_RENDER_BASE"); return 2
        p["base_seg_sha256"] = sha(BASE_SEG); p["base_rtmw_sha256"] = sha(BASE_RTMW)
        BASE_PROFILE.parent.mkdir(parents=True, exist_ok=True)
        BASE_PROFILE.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
        print("PERFIL_BASE_OK", BASE_PROFILE)
        return 0
    if a.cmd == "mostrar":
        p = cargar_json(BASE_PROFILE)
        print(json.dumps({"dims": p.get("dims"), "valid": p.get("valid"), "gates": p.get("gates")}, ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
