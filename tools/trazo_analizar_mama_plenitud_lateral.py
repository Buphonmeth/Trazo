"""Analiza la clave de plenitud lateral mamaria: frente, lateral, IoU y guardas."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_pareto_mama_poseada as camp
import trazo_auditar_pareto_multivista as raster

OUTDIR = ROOT / "build/mama_plenitud_lateral_v01"
GEOM = OUTDIR / "VALORES_REALES.npz"
REST = OUTDIR / "BASIS_FULL.npz"
GEN = OUTDIR / "MAMA_PLENITUD_LATERAL_V01.json"
ORIG = ROOT / "build/campana_forma_tren_inferior/CAMPANA_FORMA_GEOMETRIA.json"
REFS = ROOT / "build/pruebas_multivista/privadas"
OUT = OUTDIR / "ANALISIS_MAMA_PLENITUD_LATERAL.json"
VALUES = [0.0, 0.25, 0.5, 0.75, 1.0]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def alpha(p):
    return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127


def main():
    lat = json.loads(camp.LATERAL.read_text(encoding="utf-8")); front = json.loads(camp.FRONTAL.read_text(encoding="utf-8"))
    ev = camp.EvaluadorPoseado(lat, front)
    gen = json.loads(GEN.read_text(encoding="utf-8"))
    obs = np.array(front["observed_bulge_px"], dtype=float); rows = np.array(front["rows_y"], dtype=int)
    z = np.load(GEOM, allow_pickle=False)
    rest = np.load(REST, allow_pickle=False)["basis_full"].astype(float)
    g0 = next(c["geometria"] for c in json.loads(ORIG.read_text(encoding="utf-8"))["candidatos"] if c["id"] == "base")
    refs = {"front": np.asarray(Image.open(REFS / "frontal_mask_fg.png").convert("L")) > 127,
            "lateral": np.asarray(Image.open(REFS / "lateral_izquierdo_mask_fg.png").convert("L")) > 127}
    x, y, zz = rest.T
    zones = {
        "cintura_R4": (zz > 0.94) & (zz < 1.00) & (np.abs(x) < 0.24),
        "cadera_R5": (zz > 0.76) & (zz < 0.86) & (np.abs(x) < 0.25),
        "gluteo_post": (zz > 0.65) & (zz < 0.95) & (y > 0.02) & (np.abs(x) < 0.24),
        "muslo_L": (zz > 0.48) & (zz < 0.73) & (x > 0.015) & (x < 0.30),
        "muslo_R": (zz > 0.48) & (zz < 0.73) & (x < -0.015) & (x > -0.30),
        "pantorrilla_L": (zz > 0.15) & (zz < 0.38) & (x > 0.015) & (x < 0.30),
        "pantorrilla_R": (zz > 0.15) & (zz < 0.38) & (x < -0.015) & (x > -0.30),
    }
    base_vis = z["visible__0.00"].astype(float)
    base_mask = {k: alpha(ROOT / gen["pruebas"][0]["renders"][k]["file"]) for k in ("front", "lateral")}
    base_iou = {k: float((base_mask[k] & refs[k]).sum() / (base_mask[k] | refs[k]).sum()) for k in ("front", "lateral")}
    cases = []
    for idx, val in enumerate(VALUES):
        v = z[f"visible__{val:.2f}"].astype(float); full = z[f"full__{val:.2f}"].astype(float)
        fr = raster.frontal_residual(v, ev.tri_front, front); lr = raster.lateral_residual(v, ev.tri_lateral, lat)
        mt = raster.metrics(lr, fr); pb = obs + fr
        gm = {}
        for n, ix in zones.items():
            p = full[ix]
            gm[n] = {"n": int(ix.sum()), "ancho_x_mm": float((p[:, 0].max() - p[:, 0].min()) * 1000.0),
                     "profundidad_y_mm": float((p[:, 1].max() - p[:, 1].min()) * 1000.0),
                     "mean_y_m": float(p[:, 1].mean())}
        acum = {"waist_width_delta_mm": gm["cintura_R4"]["ancho_x_mm"] - g0["cintura_R4"]["ancho_x_mm"],
                "waist_depth_delta_mm": gm["cintura_R4"]["profundidad_y_mm"] - g0["cintura_R4"]["profundidad_y_mm"],
                "hip_width_delta_mm": gm["cadera_R5"]["ancho_x_mm"] - g0["cadera_R5"]["ancho_x_mm"],
                "glute_mean_y_growth_mm": (gm["gluteo_post"]["mean_y_m"] - g0["gluteo_post"]["mean_y_m"]) * 1000.0,
                "thigh_max_growth_mm": max(gm["muslo_L"]["ancho_x_mm"] - g0["muslo_L"]["ancho_x_mm"], gm["muslo_L"]["profundidad_y_mm"] - g0["muslo_L"]["profundidad_y_mm"]),
                "calf_max_growth_mm": max(gm["pantorrilla_L"]["ancho_x_mm"] - g0["pantorrilla_L"]["ancho_x_mm"], gm["pantorrilla_L"]["profundidad_y_mm"] - g0["pantorrilla_L"]["profundidad_y_mm"])}
        r4 = max(abs(acum["waist_width_delta_mm"]), abs(acum["waist_depth_delta_mm"])) <= 0.25
        hip = acum["hip_width_delta_mm"]
        r5 = hip <= 0.50 and (hip <= 0.0 or hip <= 0.25 * max(acum["glute_mean_y_growth_mm"], acum["thigh_max_growth_mm"]))
        masks = {k: alpha(ROOT / gen["pruebas"][idx]["renders"][k]["file"]) for k in ("front", "lateral")}
        iou = {k: float((masks[k] & refs[k]).sum() / (masks[k] | refs[k]).sum()) for k in ("front", "lateral")}
        dmm = np.linalg.norm(v - base_vis, axis=1) * 1000.0
        cases.append({"valor": val, "desplazamiento_max_vs_cero_mm": round(float(dmm.max()), 4),
                      "movidos_gt_0p001mm_vs_cero": int((dmm > 0.001).sum()),
                      "ridge_peak_px": round(float(pb.max()), 4), "ridge_peak_row": int(rows[int(pb.argmax())]),
                      "frontal_rmse_train_px": round(float(mt["train"]["frontal_bulge_rmse"]), 4),
                      "frontal_rmse_holdout_px": round(float(mt["test"]["frontal_bulge_rmse"]), 4),
                      "frontal_rmse_all_px": round(float(mt["all"]["frontal_bulge_rmse"]), 4),
                      "frontal_max_abs_train_px": round(float(mt["train"]["frontal_bulge_max"]), 4),
                      "frontal_residual_por_fila_px": {str(int(rows[i])): round(float(fr[i]), 3) for i in range(len(rows))},
                      "lateral_rmse_train_px": round(float(mt["train"]["lateral_rmse"]), 4),
                      "lateral_rmse_holdout_px": round(float(mt["test"]["lateral_rmse"]), 4),
                      "lateral_max_abs_train_px": round(float(mt["train"]["lateral_max"]), 4),
                      "lateral_cambio_max_abs_vs_base_px": round(float(np.max(np.abs(lr - raster.lateral_residual(base_vis, ev.tri_lateral, lat)))), 6),
                      "front_iou_full_silhouette": round(iou["front"], 5), "lateral_iou_full_silhouette": round(iou["lateral"], 5),
                      "delta_front_iou_vs_base": round(iou["front"] - base_iou["front"], 5),
                      "delta_lateral_iou_vs_base": round(iou["lateral"] - base_iou["lateral"], 5),
                      "pixeles_alfa_cambiados_front": int((masks["front"] ^ base_mask["front"]).sum()),
                      "pixeles_alfa_cambiados_lateral": int((masks["lateral"] ^ base_mask["lateral"]).sum()),
                      "guardas_acumuladas_vs_pose_original": acum, "R4_pasa": bool(r4), "R5_pasa": bool(r5),
                      "geometria_proxies": gm})
    base = cases[0]
    out = {"schema": "trazo.analisis_mama_plenitud_lateral/1",
           "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "status": "ANALISIS_EXPERIMENTAL_PENDIENTE_REVISION_VISUAL",
           "base": {"front_iou": round(base_iou["front"], 5), "lateral_iou": round(base_iou["lateral"], 5),
                    "frontal_rmse_train_px": base["frontal_rmse_train_px"], "ridge_peak_px": base["ridge_peak_px"]},
           "referencia_frontal": {"obs_peak_px": round(float(obs.max()), 4), "obs_peak_row": int(rows[int(obs.argmax())])},
           "casos": cases,
           "mejora": [{"valor": c["valor"], "delta_rmse_frontal_train_px": round(c["frontal_rmse_train_px"] - base["frontal_rmse_train_px"], 4),
                       "delta_ridge_peak_px": round(c["ridge_peak_px"] - base["ridge_peak_px"], 4)} for c in cases],
           "nota": "El objetivo frontal es el mismo de la campaña poseada. El perfil lateral puro no cambia por construcción X; el IoU lateral se mide del render real. R4/R5 son proxies.",
           "limites": ["Clave geométrica local experimental, no anatomía validada.", "Revisión visual pendiente; no se elige por métrica sola.",
                       "T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233."],
           "script_sha256": sha(__file__)}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ANALISIS_PLENITUD_OK", sha(OUT))
    print("BASE", out["base"], "OBS_PEAK", out["referencia_frontal"])
    for c in cases:
        print("DOSE", c["valor"], "peak", c["ridge_peak_px"], "row", c["ridge_peak_row"], "fr_rmse", c["frontal_rmse_train_px"],
              "lat_rmse", c["lateral_rmse_train_px"], "IoU", c["front_iou_full_silhouette"], c["lateral_iou_full_silhouette"],
              "R4/R5", c["R4_pasa"], c["R5_pasa"], "maxmm", c["desplazamiento_max_vs_cero_mm"])


if __name__ == "__main__":
    main()
