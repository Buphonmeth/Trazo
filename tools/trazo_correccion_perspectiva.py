#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corrección experimental de escala por profundidad para anchos BODY2.

Primer orden: una sección a profundidad z_p se ve multiplicada por ~1/z_p.
Se normaliza a la profundidad mediana del torso:
    w_corr_norm = w_orig_norm * (z_p / z_torso)
La z_p se toma del pointmap Sapiens2 en una ventana local alrededor del
punto de medición BODY2 (snap_point_px). No corrige todavía el acortamiento
por inclinación (foreshortening), que necesita pose/cámara validadas.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
BODY2 = V / "espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json"
OUT_DIR = V / "perspectiva_R1"
POSES = {
    "01": {"pose_id": "01_sentada_pierna_arriba", "pointmap": V / "cp1_observacion01_R1/pointmap01.npz"},
    "04": {"pose_id": "04_sentada_frontal_brazos_abajo", "pointmap": V / "pointmap_nude_probe_R1/04_sentada_frontal_brazos_abajo_pointmap.npz"},
    "05": {"pose_id": "05_sentada_noche", "pointmap": V / "pointmap_nude_probe_R1/05_sentada_noche_pointmap.npz"},
    "07": {"pose_id": "07_arrodillada_lago", "pointmap": V / "cp1_observacion07_R1/pointmap07.npz"},
}
SCHEMA = "trazo.t3_rgb_v2.correccion_perspectiva_escala_profundidad/1"
LOCAL_RADIUS = 6


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(p)


def atomic_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def local_depth(depth, seg, cid, snap, radius=LOCAL_RADIUS):
    """Mediana de profundidad de la misma clase en una ventana local al snap."""
    H, W = depth.shape
    mask_all = (seg == cid) & np.isfinite(depth)
    n_mask = int(mask_all.sum())
    med_mask = float(np.median(depth[mask_all])) if n_mask else None
    if snap is None or len(snap) < 2:
        return med_mask, med_mask, "mask_median_sin_snap", 0, n_mask
    try:
        x = int(round(float(snap[0])))
        y = int(round(float(snap[1])))
    except (TypeError, ValueError):
        return med_mask, med_mask, "mask_median_snap_invalido", 0, n_mask
    x0, x1 = max(0, x - radius), min(W, x + radius + 1)
    y0, y1 = max(0, y - radius), min(H, y + radius + 1)
    win = depth[y0:y1, x0:x1]
    win_mask = (seg[y0:y1, x0:x1] == cid) & np.isfinite(win)
    n_local = int(win_mask.sum())
    if n_local >= 8:
        return float(np.median(win[win_mask])), med_mask, "local_median_misma_clase", n_local, n_mask
    return med_mask, med_mask, "mask_median_fallback_local_escaso", n_local, n_mask


def compute(pose_key):
    spec = POSES[pose_key]
    body2_path = BODY2
    pm_path = spec["pointmap"]
    body2 = json.loads(body2_path.read_text(encoding="utf-8"))
    pose = next((p for p in body2["poses"] if p["pose_id"] == spec["pose_id"]), None)
    if pose is None:
        raise RuntimeError(f"BODY2 no tiene la pose {spec['pose_id']}")
    z = np.load(pm_path, allow_pickle=False)
    depth = np.asarray(z["depth_z"], float)
    seg = np.asarray(z["seg"], np.int64)
    if depth.shape != seg.shape:
        raise RuntimeError("profundidad y segmentación no tienen la misma forma")
    torso_mask = (seg == 22) & np.isfinite(depth)
    torso_vals = depth[torso_mask]
    if len(torso_vals) < 20:
        raise RuntimeError("torso insuficiente en el pointmap")
    z_torso = float(np.median(torso_vals))
    parts_out = {}
    factors = []
    deltas = []
    for name, rec in pose["parts"].items():
        cid = int(rec["class_id"])
        snap = rec.get("snap_point_px")
        width_norm = rec.get("new_mid_width_norm_by_sqrt_torso_area")
        width_px = rec.get("new_mid_width_px")
        out = {
            "class_id": cid,
            "width_px_original": width_px,
            "width_norm_original": width_norm,
            "side_match_body2": rec.get("side_match"),
            "snap_point_px_body2": snap,
            "depth_torso_median": z_torso,
            "depth_part_local": None,
            "depth_part_mask_median": None,
            "depth_source": None,
            "n_local_depth_pixels": None,
            "n_mask_depth_pixels": 0,
            "factor_profundidad": None,
            "width_norm_corregida": None,
            "cambio_norm": None,
            "cambio_pct": None,
            "status": "SIN_DATO",
            "motivo": None,
        }
        z_part, z_mask, source, n_local, n_mask = local_depth(depth, seg, cid, snap)
        out.update({"depth_part_local": z_part, "depth_part_mask_median": z_mask,
                    "depth_source": source, "n_local_depth_pixels": n_local,
                    "n_mask_depth_pixels": n_mask})
        if width_norm is None or not isinstance(width_norm, (int, float)) or not math.isfinite(float(width_norm)):
            out["motivo"] = "ancho_BODY2_ausente"
        elif z_part is None or not math.isfinite(z_part) or z_part <= 0 or z_torso <= 0:
            out["motivo"] = "profundidad_ausente_o_no_positiva"
        else:
            factor = float(z_part / z_torso)
            corr = float(width_norm) * factor
            out.update({
                "factor_profundidad": factor,
                "width_norm_corregida": corr,
                "cambio_norm": corr - float(width_norm),
                "cambio_pct": (factor - 1.0) * 100.0,
                "status": "CORREGIDA_ESCALA_PROFUNDIDAD",
                "motivo": None if rec.get("side_match") is True else "BODY2_side_match_falso_no_usar_sin_revision",
            })
            factors.append(factor)
            deltas.append((corr - float(width_norm)))
        parts_out[name] = out
    corrected = [p for p in parts_out.values() if p["status"] == "CORREGIDA_ESCALA_PROFUNDIDAD"]
    clean = [p for p in corrected if p["side_match_body2"] is True]
    result = {
        "schema": SCHEMA,
        "generated_at_utc": now(),
        "pose_key": pose_key,
        "pose_id": spec["pose_id"],
        "status": "PERSPECTIVA_ESCALA_DEPTH_EXPERIMENTAL_NO_VALIDADA",
        "method": {
            "name": "escala_por_profundidad_primer_orden",
            "formula": "w_corr_norm = w_orig_norm * (depth_part_local / depth_torso_median)",
            "interpretation": "factor>1 restaura una parte más lejana que el torso; factor<1 reduce una más cercana; todo es adimensional respecto al torso",
            "depth_part": "mediana de depth_z en pixels de la misma clase Sapiens2 dentro de radio local de 6 px alrededor del snap_point BODY2; fallback a mediana de la clase",
            "depth_torso": "mediana de depth_z en píxeles de la clase 22 (Torso)",
            "coordinate_note": "depth_z del pointmap Sapiens2 es profundidad relativa de cámara; sólo se usa la razón z_p/z_torso, no metros absolutos.",
            "not_corrected": "acortamiento por inclinación/foreshortening y errores de segmentación; no sustituye validación 3D",
        },
        "inputs": {
            "body2": rel(body2_path), "body2_sha256": sha(body2_path),
            "pointmap": rel(pm_path), "pointmap_sha256": sha(pm_path),
            "pointmap_scale": float(np.asarray(z["scale"])) if "scale" in z.files else None,
            "shape_hw": list(depth.shape),
        },
        "summary": {
            "n_parts": len(parts_out),
            "n_corregidas": len(corrected),
            "n_corregidas_side_match_true": len(clean),
            "factor_min": min(factors) if factors else None,
            "factor_max": max(factors) if factors else None,
            "factor_mediana": float(np.median(factors)) if factors else None,
            "cambio_abs_norm_mediano": float(np.median(np.abs(deltas))) if deltas else None,
            "n_parts_con_cambio_abs_gt_5pct": sum(1 for p in corrected if abs(p["cambio_pct"] or 0) > 5.0),
            "parts_side_match_falso": [k for k, p in parts_out.items() if p["side_match_body2"] is False],
        },
        "parts": parts_out,
        "limits": [
            "Corrección de escala por profundidad de primer orden; no corrige inclinación/foreshortening ni oclusión.",
            "Usa pointmap monocular Sapiens2; el valor z y el factor son relativos al torso, no verdad métrica 3D.",
            "No corrige la segmentación/landmarks; si el ancho BODY2 original es dudoso, el corregido también lo es.",
            "No validada; no reemplaza los originales ni alimenta todavía CP3/CP4 o la jacobiana.",
            "T3 NO APROBADO; measurement_fit=false; R1-R6 no validados; R7 0/368233.",
        ],
    }
    return result


def write_summary_md(result, path):
    lines = ["# Corrección de escala por profundidad — pose " + result["pose_key"], "",
             f"Generado {result['generated_at_utc']}. Estado: `{result['status']}`.", "",
             "Fórmula: `w_corr_norm = w_BODY2_norm × (profundidad_parte / profundidad_torso)`.", "",
             "| Parte | Ancho BODY2 norm. | Prof. parte | Prof. torso | Factor | Ancho corregido | Cambio |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, p in result["parts"].items():
        fmt = lambda x, d=5: "—" if x is None else f"{x:.{d}f}"
        lines.append(f"| {name} | {fmt(p['width_norm_original'],6)} | {fmt(p['depth_part_local'],4)} | {fmt(p['depth_torso_median'],4)} | {fmt(p['factor_profundidad'],4)} | {fmt(p['width_norm_corregida'],6)} | {fmt(p['cambio_pct'],1)}% |")
    lines += ["", "La profundidad de cada parte es la mediana local del pointmap Sapiens2 en la clase de su máscara (radio 6 px alrededor del punto de medición BODY2); la del torso es la mediana de la clase Torso.", "",
              "Sólo corrige escala por profundidad. No corrige inclinación ni errores de segmentación. No validado.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Corrige la escala por profundidad de los anchos BODY2 de una pose con pointmap.")
    ap.add_argument("--pose", choices=sorted(POSES), default="07")
    ap.add_argument("--out", help="JSON de salida; por defecto perspectiva_R1/PERSPECTIVA_<pose>.json")
    args = ap.parse_args()
    result = compute(args.pose)
    out = Path(args.out).resolve() if args.out else OUT_DIR / f"PERSPECTIVA_{args.pose}.json"
    atomic_json(out, result)
    if out.parent == OUT_DIR.resolve():
        write_summary_md(result, OUT_DIR / f"RESUMEN_PERSPECTIVA_{args.pose}.md")
    print("PERSPECTIVA_ESCALA_DEPTH_OK", json.dumps({
        "pose": args.pose, "status": result["status"], "summary": result["summary"], "out": rel(out)
    }, ensure_ascii=False), flush=True)
    return 0 if result["summary"]["n_corregidas"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
