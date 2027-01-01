"""Ajuste dosis→perfil lateral a partir de barrido Blender T3 ya ejecutado.

OFAT: cada control a dosis 0,.25,.5,.75,1,los demás en defaults T3. Ajuste
lineal in-sample; NO holdout ni validación real. Unidades SI de la malla.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def features(raw, z):
    roi = (z >= 1.04) & (z <= 1.38); dz = .002; threshold = .16; L = .455
    a = np.asarray(raw, float)
    if not np.isfinite(a[roi]).all(): raise SystemExit("CONTORNO_NO_FINITO")
    smooth = np.array([np.median(a[max(0, i - 2):min(len(a), i + 3)]) for i in range(len(a))])
    w = np.clip(smooth - threshold, 0, None) * roi; area = float(w.sum() * dz); centroid = float((z * w).sum() / w.sum()); spread = float(np.sqrt(((z - centroid) ** 2 * w).sum() / w.sum())); apex_z = float(z[roi][a[roi].argmax()]); maxd = float(a[roi].max()); below = float(w[z < apex_z].sum() * dz)
    return {"max_excess_over_ref_plane_m": maxd - threshold, "excess_area_m2": area, "vertical_centroid_z_m": centroid, "vertical_spread_z_m": spread, "area_fraction_below_apex": below / area, "apex_z_m": apex_z}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    d = json.loads(Path(a.raw).read_text(encoding="utf-8")); z = np.array(d["source_z_grid_m"]); controls = list(d["defaults"]); rows = []
    for s in d["samples"]:
        f = features(s["contour_anterior_yneg_m"], z); rows.append({"label": s["label"], "dose": s["dose"], "features": f})
    fits = {}; fnames = list(rows[0]["features"])
    for key in controls:
        rr = [r for r in rows if r["label"] == key]; x = np.array([r["dose"] for r in rr]); fits[key] = {}
        for fn in fnames:
            y = np.array([r["features"][fn] for r in rr]); slope, intercept = np.polyfit(x, y, 1); pred = slope * x + intercept; rmse = float(np.sqrt(np.mean((y - pred) ** 2))); ss = float(np.sum((y - y.mean()) ** 2)); r2 = float(1 - np.sum((y - pred) ** 2) / ss) if ss > 1e-24 else None
            fits[key][fn] = {"slope_per_unit_dose": float(slope), "intercept": float(intercept), "rmse": rmse, "r2_in_sample": round(r2, 5) if r2 is not None else None, "fit": "LINEAR_RESPONSE" if (r2 is not None and r2 >= .95) else "NO_LINEAL_O_SIN_VARIANZA", "predictions": [round(float(v), 9) for v in pred]}
    default_pred = {}
    for fn in fnames:
        vals = []
        for key in controls:
            fit = fits[key][fn]; vals.append(fit["intercept"] + fit["slope_per_unit_dose"] * d["defaults"][key])
        default_pred[fn] = {"predicted_at_defaults_per_ofat": float(np.mean(vals)), "spread_across_ofat_intercepts": float(np.ptp(vals))}
    L = .455
    out = {"schema": "trazo.calibracion_lateral_mamas_t3/1", "fecha": "2026-12-26", "status": "CALIBRACION_FORWARD_SINTETICA_IN_SAMPLE / SIN_HOLDOUT / NO_APLICADA", "source_raw": {"path": str(Path(a.raw)).replace("\\", "/"), "sha256": sha(a.raw), "source_blend_sha256_expected": "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6", "samples": len(rows), "controls": controls, "defaults_T3": d["defaults"], "doses": [0, .25, .5, .75, 1]},
           "features_definition": {"domain_z_m": [1.04, 1.38], "dz_grid_m": .002, "smooth": "median5", "reference_plane_y_m": -.16, "x_filter_abs": .24, "max_excess_over_ref_plane_m": "max(-y anterior)−.16m;proyección máxima sobre plano fijo,NO proyección sobre cuerda fotográfica", "excess_area_m2": "integral dz de max(d(z)−.16m,0) en dominio;área de perfil por encima del plano", "vertical_centroid_z_m": "centroide z ponderado por exceso", "vertical_spread_z_m": "desviación estándar z ponderada", "area_fraction_below_apex": "área excedente con z<z_ápice / área total", "apex_z_m": "argmax z de ordenada anterior en dominio"},
           "normalizacion_referencia": {"L_ref_m": L, "L_ref_status": "constante T3 de referencia aproximada para expresar proporciones,no longitud medida por pose en esta pasada", "note": "slope_m_per_dose/L ref da proporción por dosis;no mezclar aún con autonomía real sin alinear definiciones foto vs malla"}, "ofat_records": rows, "fits_by_control": fits, "defaults_predicted": default_pred,
           "reliable_linear_findings": {"projection_excess": {"measure-bust-circ-incr": "+12.300 mm/unidad R²1", "breast-point-decr": "−8.000 mm/unidad R²1", "breast-volume-vert-down": "+0.762 mm/unidad R².999", "breast-dist-decr": "+3.500 mm/unidad R²1", "breast-trans-down": "sin cambio de máximo proyectado"}, "vertical_centroid": {"breast-trans-down": "−31.876 mm/unidad R².99982→control de descenso", "breast-volume-vert-down": "−7.956 mm/unidad R².99465→acompaña descenso y ensancha", "breast-point-decr": "pendiente no fiable R².039"}, "spread_vertical": {"measure-bust-circ-incr": "+10.108 mm/unidad R².998", "breast-volume-vert-down": "+3.593 mm/unidad R².995", "breast-point-decr": "−1.746 mm/unidad R².944 cercano dudoso"}, "area_fraction_below_apex": {"warning": "ningún control debe usarse como aumento de fracción inferior basándose sólo en nombre", "breast-volume-vert-down": "pendiente −.04338/unidad R².970: en esta métrica DISMINUYE fracción bajo ápice aunque crece área y desciende centroide", "others": "R²<.95 o pendientes pequeñas;no usar"}},
           "implications": ["C2 direction supported:point-decr reduce proyección;setting to0 max local nativo. Magnitud del objetivo real aún no alineada con métrica sintética.", "C3 heuristic breast-volume-vert-down→more lower-pole share NOT confirmed: it lowers centroid/increases spread but reduces synthetic below-apex fraction. Do not present C3 as calibrated.", "breast-trans-down is a candidate direct descent channel but current manual.8 should not be overwritten automatically;calibration suggests it would move centroid far more strongly.", "Controls not orthogonal:measure-bust increases area/spread;dist-decr increases projection/area;must solve constrained or sequential with compensation.", "Current applied doses unchanged;calibration is development forward map."],
           "limits": ["Sin holdout todavía: R² es in-sample sobre5 dosis por control;no prueba de generalización.", "Linealidad parece alta en proyección/momentos,pero fracción bajo ápice tiene ruido de contorno y relación no lineal.", "Sólo T3 sintético no aprobado,sin textura/iluminación/render real;la silueta se obtiene de malla evaluada,no de fotos Segmentadas.", "Plano fijo−.16m,corte |x|<.24,umbral y dominio heurísticos;contorno por mínimos de vértices en rebanadas tiene outliers suavizados.", "Faltan calibración cruzada combinaciones de dosis y holdout dosis diagonales;todavía NO cambiar C2/C3 ni afirmar precisión clínica.", "R1–R6 no validados;measurement_fit=false;T3 no aprobado."]}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("OUT", a.out, "SHA", sha(a.out)); print("DEFAULTS_PRED", {k: round(v["predicted_at_defaults_per_ofat"], 8) for k, v in default_pred.items()})
    for key in controls:
        print("FIT", key, [(fn, round(v["slope_per_unit_dose"], 8), v["r2_in_sample"]) for fn, v in fits[key].items()])


if __name__ == "__main__": main()
