#!/usr/bin/env python
"""Trazo — comprobación inversa y visual de landmarks densos rejilla2D↔T3.

Lee las 989 correspondencias interiores automáticas, resume error de predicción
inverso y de ida y vuelta por región, y monta una hoja lado a lado con la foto
de referencia enrejada, T3 enrejado y el overlay TPS existente.
No modifica mallas ni valida R1–R7.
"""
from __future__ import annotations
import csv, json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
AL = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01"
OUT = AL / "interior_dense"
REF_IMG = ROOT / "docs/references/wireframe_mesh/referencia_giro_3vistas_8bf6850033_panel_1.png"
T3_IMG = ROOT / "docs/references/t3_triangle_annotations/checkpoint_008_front/t3_triangles_overlay.png"
OVERLAY = AL / "overlay_ref_t3_tps_triangles.png"


def stats(v):
    v = np.asarray(v, float)
    return {"n": int(len(v)), "mean": float(v.mean()), "median": float(np.median(v)), "p95": float(np.percentile(v, 95)), "max": float(v.max()), "gt2": int((v > 2).sum()), "gt5": int((v > 5).sum()), "gt8": int((v > 8).sum())} if len(v) else {}


def main():
    rows = list(csv.DictReader((OUT / "all_dense_landmark_correspondences.csv").open(encoding="utf-8")))
    inner = [r for r in rows if r["kind"] == "AUTO_INTERIOR"]
    err = np.array([float(r["inverse_prediction_error_px"]) for r in inner])
    rt = np.array([float(r["roundtrip_error_px"]) for r in inner])
    regions = sorted(set(r["anatomical_region_ref"] for r in inner))
    summary = {"schema": "trazo.inverse_wireframe_check/1", "status": "COMPROBACION_INVERSA_AUTOMATICA / NO_VERIFICACION_ANATOMICA", "n_interior": len(inner), "prediction_error_px": stats(err), "roundtrip_error_px": stats(rt), "by_region": {g: {"n": sum(r["anatomical_region_ref"] == g for r in inner), "inverse_prediction_error_px": stats([float(r["inverse_prediction_error_px"]) for r in inner if r["anatomical_region_ref"] == g]), "roundtrip_error_px": stats([float(r["roundtrip_error_px"]) for r in inner if r["anatomical_region_ref"] == g])} for g in regions}, "uniqueness": {"t3_ids_unique": len(set(r["t3_vertex_id"] for r in inner)) == len(inner), "ref_ids_unique": len(set(r["ref_vertex_id"] for r in inner)) == len(inner)}, "worst_roundtrip": max(inner, key=lambda r: float(r["roundtrip_error_px"])), "limits": ["Los puntos interiores fueron inducidos por TPS; error bajo no prueba correspondencia anatómica correcta (puede ser circular).", "Hoja visual para revisión humana; no es validación automática de detalle anatómico.", "No toca malla/T3 ni R1–R7; measurement_fit=false."]}
    (OUT / "inverse_consistency_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    # Hoja visual (BGR). Escalar cada panel a alto1200.
    H = 1200
    def fit_h(im):
        return cv2.resize(im, (max(1, round(im.shape[1] * H / im.shape[0])), H), interpolation=cv2.INTER_AREA if im.shape[0] > H else cv2.INTER_CUBIC)
    ref = fit_h(cv2.imread(str(REF_IMG))); t3 = fit_h(cv2.imread(str(T3_IMG)))
    def col(r):
        e = float(r["roundtrip_error_px"])
        return (0, 190, 0) if e <= 2 else ((0, 180, 255) if e <= 5 else (0, 0, 255))
    sy = H / 1024.0
    for r in inner:
        c = col(r)
        p = (int(round(float(r["ref_x_px"]) * sy)), int(round(float(r["ref_y_px"]) * sy)))
        cv2.circle(ref, p, 2, c, -1, cv2.LINE_AA)
        p2 = (int(round(float(r["t3_x_px"]))), int(round(float(r["t3_y_px"]))))
        cv2.circle(t3, p2, 2, c, -1, cv2.LINE_AA)
    panels = [(ref, "REF 2D wireframe + matched points"), (t3, "T3 3D projected wireframe + matched points")]
    if OVERLAY.exists():
        ov = fit_h(cv2.imread(str(OVERLAY)))
        panels.append((ov, "TPS overlay ref/3D wireframe (existing)"))
    # Banner y concat horizontal con separación.
    gap = 12; h0 = H + 42
    W = sum(im.shape[1] for im, _ in panels) + gap * (len(panels) - 1)
    sheet = np.full((h0, W, 3), 24, np.uint8)
    x = 0
    for im, title in panels:
        sheet[42:42 + H, x:x + im.shape[1]] = im
        cv2.putText(sheet, title, (x + 8, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (235, 235, 235), 1, cv2.LINE_AA)
        x += im.shape[1] + gap
    # leyenda
    cv2.circle(sheet, (W - 350, 22), 5, (0, 190, 0), -1); cv2.putText(sheet, "rt<=2px", (W - 335, 28), cv2.FONT_HERSHEY_SIMPLEX, .5, (220, 220, 220), 1)
    cv2.circle(sheet, (W - 240, 22), 5, (0, 180, 255), -1); cv2.putText(sheet, "2-5px", (W - 225, 28), cv2.FONT_HERSHEY_SIMPLEX, .5, (220, 220, 220), 1)
    cv2.circle(sheet, (W - 150, 22), 5, (0, 0, 255), -1); cv2.putText(sheet, ">5px", (W - 135, 28), cv2.FONT_HERSHEY_SIMPLEX, .5, (220, 220, 220), 1)
    cv2.imwrite(str(OUT / "inverse_wireframe_visual_check.png"), sheet)
    print("INVERSE_WIREFRAME_CHECK_OK", json.dumps({"n": len(inner), "pred": summary["prediction_error_px"], "rt": summary["roundtrip_error_px"], "by_region": {g: {"n": v["n"], "rt_med": v["roundtrip_error_px"]["median"], "rt_p95": v["roundtrip_error_px"]["p95"], "rt_max": v["roundtrip_error_px"]["max"]} for g, v in summary["by_region"].items()}, "unique": summary["uniqueness"], "visual": str(OUT / "inverse_wireframe_visual_check.png")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
