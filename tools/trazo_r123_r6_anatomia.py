#!/usr/bin/env python3
"""Trazo — propuesta de targets R1–R3 y medición R6 del candidato actual.

Pasada BASE_ANATOMICA / T1 (instrumento de medición y cotejo). No aplica
morphs, no modifica blends, apps, estado ni T3 canónica.

Instrumentos:
- R1: caída vertical del centro de areola respecto al eje hombro–cadera,
  adimensional, en 2D. Referencias: 7 poses adultas sin ropa válidas.
- R2: proxy frontal cadera/hombro (distancia entre articulaciones RTMW).
- R3: espesor 2D calibrado de muslo/pantorrilla normalizado por sqrt(área
  torso), tomado del registro BODY2 ya medido sobre las referencias sin ropa.
- R6: definición corregida (pliegue/plenitud interna): centros de areola por
  Lab a* (DoG), hombros y caderas por RTMW local, run central del torso,
  cleft_depth_ratio con la fórmula de tools/trazo_r6_cleft.py.

Nada aquí valida R1–R6: solo el usuario aprueba. Los rangos propuestos quedan
PENDIENTES_DE_APROBACION y no desbloquean measurement_fit ni R7.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_LIB = ROOT / "build" / "pylibs"
if _LIB.is_dir():
    sys.path.insert(0, str(_LIB))
_TMP = ROOT / "build" / "tmp_anat"
_TMP.mkdir(parents=True, exist_ok=True)
for _k in ("TMP", "TEMP", "TMPDIR"):
    os.environ[_k] = str(_TMP)
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import cv2  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OUT = ROOT / "docs" / "references" / "anatomy_targets"
EVID = OUT / "evidencia_R1"
RESULT_PATH = OUT / "R1_R3_R6_MEDICION_ACTUAL.json"
PROPOSAL_PATH = OUT / "R1_R3_TARGETS_PROPUESTA.json"
BASELINE_3D_PATH = OUT / "T3_CANDIDATO_3D_BASELINE.json"

SOURCES = {
    "poses": "docs/references/elfa_poses_auto.json",
    "separacion": "docs/references/breast_separation_reference_metrics.json",
    "pliegue": "docs/references/r6_cleft/R6_CLEFT_PROFILE.json",
    "espesores": "docs/references/motor_proporciones/t3_rgb_v2/espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json",
    "targets_vigentes": "docs/references/anatomy_targets/R1_R6_TARGETS.json",
    "candidate_blend": "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend",
    "candidate_glb": "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb",
    "render_after": "docs/media/3d/candidates/t3_editor_state/after_custom_front.png",
    "render_before": "docs/media/3d/candidates/t3_editor_state/before_front.png",
    "state": "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json",
    "t3_canonica": "assets/models/base_t3/trazo_base_t3_v01_rigged.blend",
    "base_calibrada_v03": "assets/models/base_t3/trazo_base_t3_v03_calibrada.blend",
    "base_antigua_v02": "assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend",
    "bin_motor": "assets/models/motor/t3_modelo_motor_v1.bin",
    "manifiesto_motor": "assets/models/motor/T3_MODELO_MOTOR_V1.json",
}

# ROI de busto para el render actual (900x1200). El ROI histórico (340,360,560,440)
# se diseñó para areolas en y=400 x=381/520 y no sirve para este candidato.
ROI_BUSTO = (380, 390, 520, 465)
INVENTARIO_R7_PX = 368233


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def info(rel: str) -> dict:
    p = ROOT / rel
    if not p.exists():
        return {"path": rel, "exists": False}
    return {"path": rel, "exists": True, "sha256": sha(p), "bytes": p.stat().st_size}


def load_json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def r4(x) -> float:
    return round(float(x), 4)


def stats(vals) -> dict:
    a = [float(v) for v in vals if v is not None]
    return {
        "n": len(a),
        "median": r4(np.median(a)),
        "min": r4(min(a)),
        "max": r4(max(a)),
    }


def verdict(value: float, st: dict) -> str:
    if st["min"] <= value <= st["max"]:
        return "DENTRO_DE_RANGO"
    return "POR_DEBAJO_DEL_MINIMO" if value < st["min"] else "POR_ENCIMA_DEL_MAXIMO"


def landmarks(pose: dict) -> dict:
    return {int(d["i"]): (float(d["x"]), float(d["y"])) for d in pose["pose_points_0_22"]}


def reference_block() -> dict:
    poses = load_json(SOURCES["poses"])
    sep = load_json(SOURCES["separacion"])["poses"]
    valid = sorted(t for t in poses if not poses[t].get("quality_flags"))
    excluded = sorted(t for t in poses if t not in valid)
    rows = []
    for t in valid:
        pts = landmarks(poses[t])
        ar = sep[t]["areola_centers_px"]
        y_ar = (float(ar[0][1]) + float(ar[1][1])) / 2.0
        y_sh = (pts[5][1] + pts[6][1]) / 2.0
        y_hip = (pts[11][1] + pts[12][1]) / 2.0
        drop = (y_ar - y_sh) / (y_hip - y_sh)
        sh = float(np.hypot(pts[5][0] - pts[6][0], pts[5][1] - pts[6][1]))
        hip = float(np.hypot(pts[11][0] - pts[12][0], pts[11][1] - pts[12][1]))
        hip_over_sh = hip / sh
        rows.append({
            "pose": t,
            "areola_centers_px": ar,
            "y_shoulder_px": r4(y_sh),
            "y_hip_px": r4(y_hip),
            "y_areola_mid_px": r4(y_ar),
            "areola_drop_over_torso": r4(drop),
            "shoulder_joint_px": r4(sh),
            "hip_joint_px": r4(hip),
            "hip_over_shoulder_rtmw": r4(hip_over_sh),
            "hip_over_shoulder_archivado": poses[t].get("shoulder_hip_ratio"),
            "hip_over_shoulder_delta_vs_archivado": r4(hip_over_sh - float(poses[t].get("shoulder_hip_ratio", hip_over_sh))),
            "sep_over_shoulder_archivado": sep[t].get("separation_over_shoulder"),
            "sep_over_torso_archivado": sep[t].get("separation_over_torso"),
        })
    r1 = stats(r["areola_drop_over_torso"] for r in rows)
    r2 = stats(r["hip_over_shoulder_rtmw"] for r in rows)
    r2_archivado = stats(
        float(poses[r["pose"]]["shoulder_hip_ratio"])
        for r in rows
        if poses[r["pose"]].get("shoulder_hip_ratio") is not None
    )
    sep_sh = stats(r["sep_over_shoulder_archivado"] for r in rows)
    sep_to = stats(r["sep_over_torso_archivado"] for r in rows)
    cleft = load_json(SOURCES["pliegue"])["reference_stats"]
    return {
        "n_refs_validas": len(valid),
        "poses_validas": valid,
        "poses_excluidas": excluded,
        "nota_exclusion": "07_arrodillada_lago excluida por POSE_IMPLAUSIBLE_HIP_SHOULDER (pose lateral/ocluida).",
        "rows": rows,
        "R1_areola_drop_over_torso": r1,
        "R2_hip_over_shoulder": r2_archivado,
        "R2_hip_over_shoulder_recalculado": r2,
        "R2_nota": "R2 reutiliza el proxy archivado shoulder_hip_ratio de elfa_poses_auto.json (mismo proxy R4/R5); el recalculado con los landmarks coincide dentro de 0,001. Es frontal, no mide proyección sagital.",
        "R6_sep_over_shoulder": sep_sh,
        "R6_sep_over_torso": sep_to,
        "R6_cleft_depth_ratio": {
            "n": cleft.get("n"),
            "median": r4(cleft.get("median")),
            "min": r4(cleft.get("min")),
            "max": r4(cleft.get("max")),
            "excluded": cleft.get("excluded"),
        },
        "nota_r1_r2": "R1/R2 se calculan con los mismos landmarks RTMW (5/6 hombros, 11/12 caderas) que la referencia; las areolas vienen del archivo de separación. 2D, no 3D.",
    }


def body2_block() -> dict:
    d = load_json(SOURCES["espesores"])
    summary = d["summary_descriptive"]
    per = {"left_upper_leg": [], "right_upper_leg": [], "left_lower_leg": [], "right_lower_leg": []}
    for pose in d["poses"]:
        for name in per:
            p = pose["parts"].get(name)
            if p and p.get("new_mid_width_norm_by_sqrt_torso_area") is not None:
                per[name].append({
                    "pose": pose["pose_id"],
                    "width_px": p.get("new_mid_width_px"),
                    "norm": float(p["new_mid_width_norm_by_sqrt_torso_area"]),
                    "side_match": p.get("side_match"),
                })
    def blk(name):
        s = summary[name]
        vals = [x["norm"] for x in per[name]]
        return {
            "source_field": name,
            "n_observaciones": s.get("new_width_valid"),
            "side_match_count": s.get("side_match_count"),
            "median": r4(s.get("new_width_median_norm")),
            "q25": r4(s.get("new_width_norm_q25")),
            "q75": r4(s.get("new_width_norm_q75")),
            "min": r4(s.get("new_width_norm_min")),
            "max": r4(s.get("new_width_norm_max")),
            "values": [{"pose": x["pose"], "norm": r4(x["norm"]), "width_px": x["width_px"], "side_match": x["side_match"]} for x in per[name]],
            "recomputed": stats(vals),
        }
    thigh_vals = [x["norm"] for x in per["left_upper_leg"] + per["right_upper_leg"]]
    return {
        "method": d.get("method"),
        "purpose": d.get("purpose"),
        "thigh_left": blk("left_upper_leg"),
        "thigh_right": blk("right_upper_leg"),
        "calf_left": blk("left_lower_leg"),
        "calf_right": blk("right_lower_leg"),
        "thigh_combined": stats(thigh_vals),
        "calf_usable": {
            "left": {"n": len(per["left_lower_leg"]), "range": stats(x["norm"] for x in per["left_lower_leg"]), "usable": len(per["left_lower_leg"]) >= 3},
            "right": {
                "n": len(per["right_lower_leg"]),
                "range": stats(x["norm"] for x in per["right_lower_leg"]),
                "usable": False,
                "reason": "cobertura/clases parciales: valores 0,0019-0,3694 y anchos de 1,0-57 px; no se usa como target.",
            },
        },
        "limits": d.get("limits"),
    }


def measure_render(rel: str, label: str, wb, roi=ROI_BUSTO) -> dict:
    path = ROOT / rel
    im = cv2.imread(str(path))
    if im is None:
        raise SystemExit(f"RENDER_NO_LEIBLE: {rel}")
    H, W = im.shape[:2]

    # --- RTMW local (hombros 5/6, caderas 11/12) ---
    kp, sc = wb(im)
    k = np.asarray(kp[0], dtype=float)
    s = np.asarray(sc[0], dtype=float)
    lm = {
        "5_hombro_izq": {"x": r4(k[5, 0]), "y": r4(k[5, 1]), "score": r4(s[5])},
        "6_hombro_der": {"x": r4(k[6, 0]), "y": r4(k[6, 1]), "score": r4(s[6])},
        "11_cadera_izq": {"x": r4(k[11, 0]), "y": r4(k[11, 1]), "score": r4(s[11])},
        "12_cadera_der": {"x": r4(k[12, 0]), "y": r4(k[12, 1]), "score": r4(s[12])},
    }
    sh_px = float(np.hypot(k[5, 0] - k[6, 0], k[5, 1] - k[6, 1]))
    hip_px = float(np.hypot(k[11, 0] - k[12, 0], k[11, 1] - k[12, 1]))
    y_sh = (k[5, 1] + k[6, 1]) / 2.0
    y_hip = (k[11, 1] + k[12, 1]) / 2.0
    hip_over_sh = hip_px / sh_px

    # --- areolas: Lab a* DoG (rosado local), dos picos separados >= 40 px ---
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2Lab)
    a = lab[:, :, 1].astype(np.float32)
    dog = cv2.GaussianBlur(a, (0, 0), 2.0) - cv2.GaussianBlur(a, (0, 0), 8.0)
    x0, y0, x1, y1 = roi
    rd = dog[y0:y1, x0:x1]
    mx = cv2.dilate(rd, np.ones((25, 25), np.uint8))
    yy, xx = np.where(rd == mx)
    cand = sorted(((float(rd[y, x]), int(x + x0), int(y + y0)) for x, y in zip(xx, yy)), reverse=True)
    peaks = []
    for v, x, y in cand:
        if all(abs(x - p[1]) > 40 for p in peaks):
            peaks.append((v, x, y))
        if len(peaks) == 2:
            break
    if len(peaks) != 2:
        raise SystemExit(f"AREOLAS_NO_DETECTADAS: {rel} peaks={peaks}")
    peaks.sort(key=lambda p: p[1])
    (vL, xL, yL), (vR, xR, yR) = peaks
    sep = xR - xL
    y_ar = (yL + yR) / 2.0
    mid = int(round((xL + xR) / 2.0))
    hs = sep / 2.0

    # --- pliegue interno: fórmula exacta de trazo_r6_cleft.py ---
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    prof = g[max(0, int(round(y_ar)) - 6):int(round(y_ar)) + 7].mean(axis=0)
    sm = cv2.GaussianBlur(prof.reshape(1, -1), (0, 0), 2).ravel()
    lo, hi = int(mid - 0.30 * hs), int(mid + 0.30 * hs)
    central_min = float(sm[lo:hi + 1].min())
    flank = np.r_[sm[int(mid - 0.40 * hs):int(mid - 0.25 * hs)], sm[int(mid + 0.25 * hs):int(mid + 0.40 * hs)]]
    flank_med = float(np.median(flank))
    center = float(sm[mid])
    cleft = 1.0 - central_min / flank_med
    center_dark = 1.0 - center / flank_med

    # --- run central del torso a la fila de areolas ---
    bg = im[5, 5].astype(float)
    diff = np.linalg.norm(im.astype(float) - bg, axis=2)
    mask = diff > 18.0
    yrow = int(round(y_ar))
    row = np.where(mask[yrow])[0]
    splits = np.where(np.diff(row) > 1)[0]
    runs = [
        (int(row[a0]), int(row[b0]), int(row[b0] - row[a0] + 1))
        for a0, b0 in zip(np.r_[0, splits + 1], np.r_[splits, len(row) - 1])
    ] if len(row) else []
    central_run = next((q for q in runs if q[0] <= W // 2 <= q[1]), None)
    torso_px = central_run[2] if central_run else None
    sep_over_sh = sep / sh_px
    sep_over_torso = (sep / torso_px) if torso_px else None
    torso_clean = bool(torso_px is not None and torso_px <= 1.35 * sh_px)
    drop = (y_ar - y_sh) / (y_hip - y_sh)

    result = {
        "id": label,
        "render": rel,
        "render_info": info(rel),
        "image_size": [W, H],
        "rtmw": {
            "model": "Wholebody rtmlib 0.0.16 / yolox_m_8xb8-humanart + rtmw-dw-x-l_simcc-cocktail14 (ONNX local, CPU)",
            "landmarks": lm,
            "shoulder_joint_px": r4(sh_px),
            "hip_joint_px": r4(hip_px),
            "shoulder_min_score": r4(min(s[5], s[6])),
            "hip_min_score": r4(min(s[11], s[12])),
        },
        "areolas": {
            "method": "Lab a* (cv2 8-bit), DoG sigma 2.0-8.0, máximo local con filtro 25x25, dos picos con separación >= 40 px, ROI de busto; verificado sobre overlay.",
            "roi_xyxy": list(roi),
            "peak_dog": {"izq": r4(vL), "der": r4(vR)},
            "centers_px": {"izq": [xL, yL], "der": [xR, yR]},
            "center_separation_px": sep,
            "areola_y_mid_px": r4(y_ar),
        },
        "r1_areola_drop_over_torso": r4(drop),
        "r2_hip_over_shoulder_rtmw": r4(hip_over_sh),
        "r6": {
            "half_separation_px": r4(hs),
            "areola_center_sep_px": sep,
            "torso_runs_at_row": runs,
            "torso_central_run_px": torso_px,
            "torso_run_clean": torso_clean,
            "sep_over_torso_comparable": torso_clean,
            "sep_over_shoulder": r4(sep_over_sh),
            "sep_over_torso": r4(sep_over_torso) if sep_over_torso is not None else None,
            "center_luminance_gray": r4(center),
            "flank_median_luminance_gray": r4(flank_med),
            "central_min_luminance_gray": r4(central_min),
            "cleft_depth_ratio": r4(cleft),
            "center_dark_ratio": r4(center_dark),
        },
    }

    # --- overlay de auditoría visual ---
    EVID.mkdir(parents=True, exist_ok=True)
    pil = Image.open(path).convert("RGB")
    dr = ImageDraw.Draw(pil)
    dr.line([(xL, yL), (xR, yR)], fill=(0, 220, 255), width=2)
    for (cx, cy) in ((xL, yL), (xR, yR)):
        dr.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=(255, 0, 0), width=2)
    dr.line([(int(k[5, 0]), int(k[5, 1])), (int(k[6, 0]), int(k[6, 1]))], fill=(255, 200, 0), width=2)
    dr.line([(int(k[11, 0]), int(k[11, 1])), (int(k[12, 0]), int(k[12, 1]))], fill=(0, 255, 120), width=2)
    if central_run:
        dr.rectangle([central_run[0], yrow - 4, central_run[1], yrow + 4], outline=(0, 255, 120), width=2)
    ov_rel = f"docs/references/anatomy_targets/evidencia_R1/{label}_overlay.png"
    pil.save(ROOT / ov_rel)
    crop_box = (max(0, x0 - 70), max(0, min(yL, yR) - 50), min(W, x1 + 70), min(H, max(yL, yR) + 70))
    crop = pil.crop(crop_box)
    crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
    crop_rel = f"docs/references/anatomy_targets/evidencia_R1/{label}_bust_crop.png"
    crop.save(ROOT / crop_rel)
    result["evidence"] = {"overlay": ov_rel, "bust_crop": crop_rel}
    return result


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    EVID.mkdir(parents=True, exist_ok=True)

    from rtmlib import Wholebody
    wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")

    refs = reference_block()
    body2 = body2_block()

    # Medición del candidato actual (render de la pasada de producción) y
    # diagnóstico del render previo de la base calibrada.
    after = measure_render(SOURCES["render_after"], "after", wb)
    before = measure_render(SOURCES["render_before"], "before", wb)
    before["diagnostico_nota"] = (
        "Render previo de la base calibrada antes de aplicar la medición C; su run central en la fila de areolas "
        f"incluye brazos (torso_run_clean={before['r6']['torso_run_clean']}), por lo que sep_over_torso no es comparable; "
        "se conserva solo como referencia de pliegue/areolas."
    )

    base_3d = load_json(BASELINE_3D_PATH.relative_to(ROOT).as_posix()) if BASELINE_3D_PATH.exists() else None

    r1_ref = refs["R1_areola_drop_over_torso"]
    r2_ref = refs["R2_hip_over_shoulder"]
    r6_sh = refs["R6_sep_over_shoulder"]
    r6_to = refs["R6_sep_over_torso"]
    r6_cl = refs["R6_cleft_depth_ratio"]

    r1_v = after["r1_areola_drop_over_torso"]
    r2_v = after["r2_hip_over_shoulder_rtmw"]
    r6 = after["r6"]
    flags_r6 = {
        "cleft_in_range": r6_cl["min"] <= r6["cleft_depth_ratio"] <= r6_cl["max"],
        "cleft_at_least_median": r6["cleft_depth_ratio"] >= r6_cl["median"],
        "sep_over_shoulder_in_range": r6_sh["min"] <= r6["sep_over_shoulder"] <= r6_sh["max"],
        "sep_over_torso_in_range": r6_to["min"] <= (r6["sep_over_torso"] or -1) <= r6_to["max"],
    }
    cleft_in = flags_r6["cleft_in_range"]
    if not cleft_in:
        r6_status = "R6_NO_VALIDADO / PLIEGUE_INTERNO_FUERA_DE_RANGO_" + (
            "POR_DEBAJO" if r6["cleft_depth_ratio"] < r6_cl["min"] else "POR_ENCIMA"
        )
    else:
        r6_status = "R6_PROXY_DENTRO_DE_RANGO / NO_VALIDADO"
    r6_proxy_ok = all(flags_r6.values())
    r6_cerrable_en_verde = bool(r6_proxy_ok)

    integrity = {k: info(v) for k, v in SOURCES.items()}

    result = {
        "schema": "trazo.anatomy_medicion_r1_r3_r6/1",
        "generated_at": now(),
        "status": "MEDICION_R1_R3_R6_EJECUTADA / R1-R3 PROPUESTOS PENDIENTES DE APROBACION / R6 NO VALIDADO",
        "purpose": "Definir targets métricos R1–R3 con instrumento y rango de referencia, y medir R6 en el candidato actual para decidir su cierre. Nada se autoaprueba.",
        "references": refs,
        "body2": body2,
        "candidate_2d": after,
        "diagnostico_antes_medicion_c": before,
        "candidate_3d_baseline": base_3d,
        "comparison": {
            "R1_candidate": r1_v,
            "R1_reference_range": [r1_ref["min"], r1_ref["max"]],
            "R1_reference_median": r1_ref["median"],
            "R1_verdict": verdict(r1_v, r1_ref),
            "R2_candidate_proxy_frontal": r2_v,
            "R2_reference_range_proxy": [r2_ref["min"], r2_ref["max"]],
            "R2_reference_median_proxy": r2_ref["median"],
            "R2_verdict_proxy": verdict(r2_v, r2_ref),
            "R2_sagittal_projection": "PENDIENTE: no hay perfil desnudo de referencia; el perfil vestido 322 no sirve como verdad anatómica.",
            "R3": "Target propuesto solo para muslo (BODY2, espesor 2D calibrado); pantorrilla insuficiente (L n=3, R no usable). El candidato no tiene medida 2D con el instrumento Sapiens2 en esta pasada; se adjunta baseline 3D con cotas de T3_MORPH_TESTS si existe.",
        },
        "r6": {
            "definition": "R6 se evalúa por plenitud interna/pliegue/hueco entre bordes mediales a la altura de areola; no por mover centros de areola.",
            "proxy_metric": "cleft_depth_ratio = 1 - min(perfil central ±30% halfsep) / mediana(flancos ±25-40% halfsep)",
            "candidate_measured": {
                "cleft_depth_ratio": r6["cleft_depth_ratio"],
                "sep_over_shoulder": r6["sep_over_shoulder"],
                "sep_over_torso": r6["sep_over_torso"],
                "sep_px": r6["areola_center_sep_px"],
                "shoulder_px": after["rtmw"]["shoulder_joint_px"],
                "torso_central_run_px": r6["torso_central_run_px"],
            },
            "reference_ranges": {"cleft_depth_ratio": r6_cl, "sep_over_shoulder": r6_sh, "sep_over_torso": r6_to},
            "flags": flags_r6,
            "status": r6_status,
            "proxy_completo_en_rango": r6_proxy_ok,
            "cerrable_en_verde_con_este_candidato": r6_cerrable_en_verde,
            "decision": (
                "R6 NO se valida ni se cierra en verde: el pliegue interno del candidato actual ("
                f"{r6['cleft_depth_ratio']:.4f}) está por debajo del mínimo de referencia ({r6_cl['min']:.4f}). "
                "La separación por hombros también queda por debajo del rango y la de torso dentro. "
                "Se propone fijar el proxy corregido como criterio numérico de R6 (pendiente de aprobación del usuario) y no cerrar R6 como cumplida mientras no cambie la geometría."
            ),
            "limits": [
                "Proxy de luminancia dependiente de iluminación/render; no es distancia anatómica ni verdad 3D.",
                "Los centros de areola del render actual se detectaron con ROI de busto y DoG de a*, verificados en overlay; el render de la órbita (turn_000) no permitió detección automática fiable y no se usó.",
                "El render previo (base calibrada antes de la medición C) se midió como diagnóstico, no como candidato.",
            ],
        },
        "decision_requerida_al_usuario": [
            "Aprobar o ajustar el rango propuesto de R1: areola_drop_over_torso en [0.2260, 0.4530] (mediana 0.3260, n=7).",
            "Aprobar o ajustar el proxy frontal de R2: hip_over_shoulder en [0.588, 0.745] (mediana 0.687, n=7), aceptando que la proyección sagital sigue pendiente.",
            "Aprobar o ajustar el target parcial de R3: muslo normalizado BODY2 (L [0.3927,0.6227] mediana 0.5325; R [0.2809,0.5933] mediana 0.4589; n=8 por lado), con pantorrilla pendiente.",
            "Decidir R6: se propone fijar cleft_depth_ratio [0.5922,0.7801] (mediana 0.7211, n=7) como criterio numérico corregido; el candidato actual (0.088) NO lo cumple y no puede cerrarse en verde.",
        ],
        "gates": {
            "T3": "NO APROBADO",
            "measurement_fit": False,
            "R1_R6": "NO VALIDADOS",
            "R7_applied_px": 0,
            "R7_inventory_px": INVENTARIO_R7_PX,
            "T8": "BLOQUEADO",
            "aprobado_por_usuario": False,
        },
        "integrity_actual": integrity,
        "limits": [
            "Todo es 2D (poses, renders) o 3D declarado (baseline de malla si existe); no se presenta 2D como 3D.",
            "R1/R2 usan landmarks RTMW y posición de areola; dependen de pose, iluminación y detector. Las 7 referencias no son vistas del mismo cuerpo.",
            "R1 y R2 son proxies parciales: no cubren volumen/proyección sagital, cobertura que exige perfil desnudo de referencia inexistente.",
            "R3 muslo es espesor 2D calibrado con máscaras Sapiens2 ya registradas; la dispersión es alta y no es circunferencia. Pantorrilla no tiene cobertura fiable.",
            "R6 es proxy de luminancia; no sustituye revisión visual/3D ni validación.",
            "Esta pasada no aplica morphs ni modifica mallas; los estados R1–R6 no cambian a validados.",
        ],
    }
    RESULT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    proposal = {
        "schema": "trazo.anatomy_targets_propuesta/1",
        "generated_at": now(),
        "status": "TARGETS_R1_R3_PROPUESTOS / PENDIENTES_DE_APROBACION_DEL_USUARIO",
        "purpose": "Propuesta numérica de targets R1–R3 y del criterio numérico de R6, derivada de las referencias adultas sin ropa y de registros de medición existentes. No sustituye al contrato vigente hasta aprobación del usuario.",
        "approval": {
            "required": True,
            "approved_by_user": False,
            "note": "Solo el usuario aprueba. Mientras no apruebe, todo queda PROPUESTO y no autoriza calibrar morphs, validar R1–R6 ni desbloquear R7/measurement_fit.",
        },
        "R1": {
            "status": "TARGET_PROPUESTO_PENDIENTE_APROBACION",
            "definition": "Busto grande, lleno y con caída natural como referencias sin ropa",
            "numeric_target_propuesto": {
                "metric": "areola_drop_over_torso",
                "formula": "(y_centro_areola - y_hombros)/(y_caderas - y_hombros), con y de landmarks RTMW 5/6 y 11/12 y centros de areola",
                "coordinate_space": "2D imagen (adimensional)",
                "denominator": "longitud vertical hombro–cadera del mismo sujeto/pose",
                "range": [r1_ref["min"], r1_ref["max"]],
                "median": r1_ref["median"],
                "n": r1_ref["n"],
                "meaning": "Mayor valor = areola más baja respecto al torso (más caída). Rango = dispersión observada en 7 referencias sin ropa válidas.",
                "source": [SOURCES["poses"], SOURCES["separacion"]],
                "candidate_actual": r1_v,
                "candidate_verdict": verdict(r1_v, r1_ref),
            },
            "pending_components": [
                "Proyección sagital del busto y llenado/volumen 3D: no hay perfil desnudo de referencia; no se define target numérico ni se usa el perfil vestido 322 como verdad.",
            ],
            "limits": ["Proxy 2D dependiente de pose y del detector; las 7 referencias no son vistas del mismo cuerpo.", "No valida R1 por sí solo."],
        },
        "R2": {
            "status": "TARGET_PROXY_FRONTAL_PROPUESTO_PENDIENTE_APROBACION",
            "definition": "Glúteos llenos y con proyección",
            "numeric_target_propuesto": {
                "metric": "hip_over_shoulder_rtmw",
                "formula": "distancia entre articulaciones de cadera (RTMW 11/12) / distancia entre hombros (RTMW 5/6)",
                "coordinate_space": "2D imagen (adimensional)",
                "range": [r2_ref["min"], r2_ref["max"]],
                "median": r2_ref["median"],
                "n": r2_ref["n"],
                "meaning": "Proxy frontal de anchura pelvis/cadera; NO mide proyección sagital del glúteo.",
                "source": [SOURCES["poses"]],
                "candidate_actual": r2_v,
                "candidate_verdict": verdict(r2_v, r2_ref),
            },
            "pending_components": [
                "Proyección sagital/volumen del glúteo: sin perfil desnudo de referencia y sin verdad 3D; pendiente. No usar el perfil vestido 322 como anatomía.",
            ],
            "limits": ["Reutiliza el mismo proxy cadera/hombro que R4/R5; no es independiente de esas reglas.", "La anchura frontal no equivale a llenado/proyección glútea."],
        },
        "R3": {
            "status": "TARGET_PARCIAL_MUSLO_PROPUESTO / PANTORRILLA_PENDIENTE",
            "definition": "Muslos y pantorrillas con masa muscular/volumen, no delgados",
            "numeric_target_propuesto": {
                "metric": "ancho_2d_calibrado_perpendicular_al_hueso / sqrt(area_torso)",
                "instrument": "Registro BODY2 (tools/trazo_body2_calibrado.py; máscaras Sapiens2 + landmarks RTMW; ancho perpendicular al hueso en el núcleo DT>=0.6*DTmax, saltando al píxel del núcleo más cercano al punto medio del hueso)",
                "coordinate_space": "2D imagen normalizada (adimensional)",
                "thigh_left": {"range": [body2["thigh_left"]["min"], body2["thigh_left"]["max"]], "median": body2["thigh_left"]["median"], "n": body2["thigh_left"]["n_observaciones"]},
                "thigh_right": {"range": [body2["thigh_right"]["min"], body2["thigh_right"]["max"]], "median": body2["thigh_right"]["median"], "n": body2["thigh_right"]["n_observaciones"]},
                "thigh_combined": {"range": [body2["thigh_combined"]["min"], body2["thigh_combined"]["max"]], "median": body2["thigh_combined"]["median"], "n": body2["thigh_combined"]["n"]},
                "calf_left": {"range": [body2["calf_left"]["min"], body2["calf_left"]["max"]], "median": body2["calf_left"]["median"], "n": body2["calf_left"]["n_observaciones"], "usable": body2["calf_usable"]["left"]["usable"]},
                "calf_right": {"range": [body2["calf_right"]["min"], body2["calf_right"]["max"]], "median": body2["calf_right"]["median"], "n": body2["calf_right"]["n_observaciones"], "usable": False, "reason": body2["calf_usable"]["right"]["reason"]},
                "meaning": "Menor ancho = pierna más delgada. Rangos observados en 8 poses adultas sin ropa (lado L/R por separado; alta dispersión por pose/oclusión).",
                "source": [SOURCES["espesores"]],
                "candidate_actual_2d": None,
                "candidate_actual_2d_reason": "El instrumento Sapiens2/BODY2 no está disponible en disco en esta pasada para segmentar el render del candidato; no se imita con otra máscara ni se inventa la comparación.",
            },
            "pending_components": [
                "Pantorrilla: cobertura insuficiente (L n=3; R n=6 con valores 0,0019-0,3694 y clases parciales de 1,0 px); no se define rango de pantorrilla.",
                "Medición 2D del candidato con el mismo instrumento BODY2 (requiere restaurar Sapiens2); baseline 3D del candidato solo como referencia geométrica, no comparable.",
            ],
            "limits": ["Espesor 2D semántico, no circunferencia ni músculo; depende de segmentación/oclusión/pose.", "Los rangos son amplios y no están aprobados; no validan R3."],
        },
        "R6": {
            "status": "CRITERIO_NUMERICO_CORREGIDO_PROPUESTO_PENDIENTE_APROBACION",
            "definition": "Senos nunca tan separados; plenitud interna y escote continuo",
            "numeric_target_propuesto": {
                "metric": "cleft_depth_ratio (proxy de pliegue/plenitud interna)",
                "formula": "1 - min(perfil gris central ±30% halfsep) / mediana(flancos ±25-40% halfsep); perfil promedio y±6 px, suavizado gaussiano sigma=2; mayor = más pliegue",
                "coordinate_space": "2D imagen (adimensional, luminancia gris)",
                "range": [r6_cl["min"], r6_cl["max"]],
                "median": r6_cl["median"],
                "n": r6_cl["n"],
                "source": [SOURCES["pliegue"]],
                "secondary_evidence": {"sep_over_shoulder": r6_sh, "sep_over_torso": r6_to},
                "candidate_actual": r6["cleft_depth_ratio"],
                "candidate_verdict": r6_status,
                "candidate_cerrable_en_verde": r6_cerrable_en_verde,
            },
            "closure_recommendation": "No cerrar R6 como cumplida con el candidato actual: pliegue interno 0,088 < mínimo 0,5922; sep/hombro 0,387 < mínimo 0,707; sep/torso 0,478 dentro. Se propone fijar el proxy corregido como criterio numérico de R6 (pendiente de aprobación); el candidato no lo cumple.",
            "limits": [
                "Proxy de luminancia dependiente de iluminación/render; no es distancia física ni verdad 3D.",
                "No valida R6 por sí solo; requiere aprobación del usuario.",
            ],
        },
        "sources": [info(v) for v in SOURCES.values()],
        "measurement_fit": False,
        "r7_applied": 0,
        "t8": "BLOQUEADO",
    }
    PROPOSAL_PATH.write_text(json.dumps(proposal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("R1_R3_R6_ANATOMIA_OK", json.dumps({
        "status": result["status"],
        "R1": {"ref": [r1_ref["min"], r1_ref["median"], r1_ref["max"]], "candidate": r1_v, "verdict": verdict(r1_v, r1_ref)},
        "R2": {"ref": [r2_ref["min"], r2_ref["median"], r2_ref["max"]], "candidate": r2_v, "verdict": verdict(r2_v, r2_ref)},
        "R6": {"cleft": r6["cleft_depth_ratio"], "sep_sh": r6["sep_over_shoulder"], "sep_torso": r6["sep_over_torso"], "flags": flags_r6, "status": r6_status},
        "before": {"cleft": before["r6"]["cleft_depth_ratio"], "sep_sh": before["r6"]["sep_over_shoulder"], "sep_torso": before["r6"]["sep_over_torso"], "drop": before["r1_areola_drop_over_torso"]},
        "result": str(RESULT_PATH.relative_to(ROOT)).replace("\\", "/"),
        "proposal": str(PROPOSAL_PATH.relative_to(ROOT)).replace("\\", "/"),
        "baseline_3d_present": base_3d is not None,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
