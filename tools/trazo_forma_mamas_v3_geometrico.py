"""Medición geométrica v3 del perfil mamario usando sólo máscara Sapiens2.

Sin RTMW: área y contorno torsal determinan escala, ápice y ventanas relativas.
Es un observador alternativo al de anclas; NO es un segundo modelo de pose ni
verdad anatómica. Proporciones normalizadas por sqrt(área torsal clase22).
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seg", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    lab = np.load(a.seg, allow_pickle=False); torso = lab == 22; area = int(torso.sum()); S = float(np.sqrt(area))
    all_y = np.where(torso.any(axis=1))[0]; ylo, yhi = int(all_y.min()), int(all_y.max()); ys = np.arange(ylo, yhi + 1)
    front = np.array([float(np.where(torso[y])[0].max()) if torso[y].any() else np.nan for y in ys])
    if not np.isfinite(front).all(): raise SystemExit("TORSO_DISCONTINUO")
    smooth = np.array([np.median(front[max(0, i - 2):min(len(front), i + 3)]) for i in range(len(front))])
    def x(y): return float(smooth[int(round(y)) - ylo])
    # El extremo anterior derecho del torso sano es el pecho; el brazo está en clase20.
    xmax = float(smooth.max()); plateau = [int(ys[i]) for i in np.where(smooth >= xmax - .5)[0]]; apex_y = int(round(float(np.mean(plateau)))); x_apex = x(apex_y)
    upper_offset = .208 * S; upper_y = int(round(apex_y - upper_offset)); x_upper = x(upper_y)
    search_radius = .267 * S; fold_hi = int(round(apex_y + search_radius)); fold_lo = apex_y + 8
    fold_roi = [(x(y), y) for y in range(fold_lo, fold_hi + 1)]; x_fold = min(v for v, _ in fold_roi); fold_y = min(y for v, y in fold_roi if v == x_fold)
    rows = np.arange(upper_y, fold_y + 1); baseline = np.interp(rows, [upper_y, fold_y], [x_upper, x_fold]); contour = np.array([x(y) for y in rows]); proj = np.clip(contour - baseline, 0, None); ia = apex_y - upper_y
    up, dn = float(proj[:ia + 1].sum()), float(proj[ia:].sum()); total = up + dn; ul, dl = apex_y - upper_y, fold_y - apex_y
    out = {"schema": "trazo.medida_forma_mamaria_v3_geometrico_sin_rtmw/1", "fecha": "2026-12-26", "status": "MEDICION_GEOMETRICA_V3_SIN_RTMW_EXPLORATORIA_NO_VALIDADA", "source": {"seg_npy": str(Path(a.seg)).replace("\\", "/"), "sha256": sha(a.seg), "shape": [int(lab.shape[0]), int(lab.shape[1])], "class": 22, "class_name": "torso Sapiens2", "uses_rtmw": False},
           "escala_relativa": {"area_torsal_px2": area, "sqrt_area_px": round(S, 3), "y_torso_min": ylo, "y_torso_max": yhi},
           "anclas_geometricas_sin_rtmw": {"upper_takeoff_y": upper_y, "upper_takeoff_x": round(x_upper, 2), "upper_offset_rule_px": round(upper_offset, 3), "apex_y": apex_y, "apex_x": round(x_apex, 2), "apex_plateau_rows": plateau, "fold_y": fold_y, "fold_x": round(x_fold, 2), "fold_search_radius_px": round(search_radius, 3)},
           "raw_px": {"max_anterior_projection": round(float((contour - baseline).max()), 3), "vertical_relief_extent": int(fold_y - upper_y), "upper_pole_length": int(ul), "lower_pole_length": int(dl), "upper_projection_area_px2": round(up, 2), "lower_projection_area_px2": round(dn, 2)},
           "proporciones_sobre_sqrt_area_sapiens": {"max_anterior_projection": round(float((contour - baseline).max()) / S, 5), "vertical_relief_extent": round((fold_y - upper_y) / S, 5), "upper_pole_length": round(ul / S, 5), "lower_pole_length": round(dl / S, 5), "apex_position_in_relief": round(ul / max(1, ul + dl), 4), "lower_over_upper_length": round(dl / max(1, ul), 4), "upper_area_fraction": round(up / total, 5), "lower_area_fraction": round(dn / total, 5)},
           "independencia": {"pose_model_used": None, "anchors_rtmw_used": False, "contour_model": "Sapiens2 segmentation,already used by O2 v2", "comparison_role": "prueba de sensibilidad al eliminar RTMW por completo; no nueva arquitectura neural ni segunda opinión independiente del contorno"}, "limits": ["Comparte contorno Sapiens2 con O2 v2,por lo que acuerdo entre O2 y O3 no añade evidencia de contorno", "Sapiens2 puede incluir regiones no mamarias;extremo derecho global coincide con pecho en esta foto", "Reglas de ventana relativas al área son heurísticas provisionales", "No calibración3D ni precisión clínica;no aplica dosis"]}
    p = Path(a.out); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("OUT", p, "SHA", sha(p)); print("ANCLAS", out["anclas_geometricas_sin_rtmw"]); print("PROP", out["proporciones_sobre_sqrt_area_sapiens"])


if __name__ == "__main__": main()
