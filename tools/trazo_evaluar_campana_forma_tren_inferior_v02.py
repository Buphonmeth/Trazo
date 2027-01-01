"""Evalúa la campaña OFAT de forma con guardas R4/R5 y recomienda sólo copias."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN = ROOT / "build/campana_forma_tren_inferior_v02"
GEOM = CAMPAIGN / "CAMPANA_FORMA_GEOMETRIA.json"
REFS = ROOT / "build/pruebas_multivista/privadas"
OUT = CAMPAIGN / "RESULTADO_CAMPANA_FORMA.json"
G = {"r4_waist_max_mm": 0.25, "r5_hip_width_max_mm": 0.50, "r5_hip_fraction_max": 0.25,
     "min_silhouette_delta_meaningful": 1e-4}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def iou_data(p, ref):
    mask = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
    inter = int(np.count_nonzero(mask & ref)); union = int(np.count_nonzero(mask | ref))
    return {"iou": inter / union, "interseccion_px": inter, "union_px": union, "area_render_px": int(mask.sum())}, mask


def main():
    g = json.loads(GEOM.read_text(encoding="utf-8"))
    refs = {
        "front": np.asarray(Image.open(REFS / "frontal_mask_fg.png").convert("L")) > 127,
        "lateral": np.asarray(Image.open(REFS / "lateral_izquierdo_mask_fg.png").convert("L")) > 127,
    }
    rows = []
    base_iou = None; base_masks = None
    for c in g["candidatos"]:
        views = {}
        for k in ("front", "lateral"):
            if sha(ROOT / c["renders"][k]["file"]) != c["renders"][k]["sha256"]:
                raise RuntimeError("RENDER_CAMBIADO:" + c["id"] + ":" + k)
            views[k], mask = iou_data(ROOT / c["renders"][k]["file"], refs[k])
            if c["id"] == "base_v01":
                if base_masks is None: base_masks = {}
                base_masks[k] = mask
            views[k]["pixeles_cambiados_vs_base"] = int(np.count_nonzero(mask ^ base_masks[k])) if base_masks is not None and k in base_masks else 0
        if c["id"] == "base_v01":
            base_iou = {k: views[k]["iou"] for k in ("front", "lateral")}
        rows.append({"id": c["id"], "descripcion": c["descripcion"], "vistas": views,
                     "deltas_solicitados": c["deltas_solicitados"], "valores_finales": c["valores_finales"],
                     "geometria": c["geometria"], "deltas_mm_vs_base": c["deltas_mm_vs_base"]})
    # Segunda pasada: ahora base_masks/base_iou están completos.
    for c, r in zip(g["candidatos"], rows):
        d = c["deltas_mm_vs_base"]
        for k in ("front", "lateral"):
            mask = np.asarray(Image.open(ROOT / c["renders"][k]["file"]).convert("RGBA"))[:, :, 3] > 127
            r["vistas"][k]["delta_iou_vs_base"] = r["vistas"][k]["iou"] - base_iou[k]
            r["vistas"][k]["pixeles_cambiados_vs_base"] = int(np.count_nonzero(mask ^ base_masks[k]))
        waist_x, waist_y = d["cintura_R4"]["ancho_x_mm"], d["cintura_R4"]["profundidad_y_mm"]
        hip_x = d["cadera_R5"]["ancho_x_mm"]
        glute_growth = max(0.0, d["gluteo_post"]["mean_y_mm"])
        thigh_growth = max(0.0, d["muslo_L"]["ancho_x_mm"], d["muslo_L"]["profundidad_y_mm"])
        calf_growth = max(0.0, d["pantorrilla_L"]["ancho_x_mm"], d["pantorrilla_L"]["profundidad_y_mm"])
        r4_pass = abs(waist_x) <= G["r4_waist_max_mm"] and abs(waist_y) <= G["r4_waist_max_mm"]
        r5_pass = hip_x <= G["r5_hip_width_max_mm"] and (hip_x <= 0.0 or hip_x <= G["r5_hip_fraction_max"] * max(glute_growth, thigh_growth))
        r2_pass = d["gluteo_post"]["mean_y_mm"] >= -0.01 and d["gluteo_post"]["profundidad_y_mm"] >= -0.01
        r3_pass = (d["muslo_L"]["profundidad_y_mm"] >= -0.01 and d["muslo_L"]["ancho_x_mm"] >= -0.01
                   and d["pantorrilla_L"]["profundidad_y_mm"] >= -0.01 and d["pantorrilla_L"]["ancho_x_mm"] >= -0.01)
        r["guardas"] = {"R4_pasa": bool(r4_pass), "R5_pasa": bool(r5_pass), "R2_proxy_no_empeora": bool(r2_pass),
                        "R3_proxy_no_empeora": bool(r3_pass),
                        "waist_delta_max_abs_mm": max(abs(waist_x), abs(waist_y)), "hip_width_delta_mm": hip_x,
                        "glute_mean_y_growth_mm": glute_growth, "thigh_max_growth_mm": thigh_growth, "calf_max_growth_mm": calf_growth,
                        "nota": "R4/R5 son guardas duras geométricas proxy predeclaradas; R2/R3 se comprueban como no reducción de proxies, no validación anatómica."}
        df = r["vistas"]["front"]["delta_iou_vs_base"]; dl = r["vistas"]["lateral"]["delta_iou_vs_base"]
        r["silueta_mejora_significativa"] = bool(df > G["min_silhouette_delta_meaningful"] and dl > G["min_silhouette_delta_meaningful"])
        r["recomendado_para_copia_build"] = bool(r4_pass and r5_pass and r2_pass and r3_pass and r["silueta_mejora_significativa"] and r["id"] != "base_v01")
    rec = [r["id"] for r in rows if r["recomendado_para_copia_build"]]
    out = {
        "schema": "trazo.resultado_campana_forma_tren_inferior/1", "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CAMPANA_EVALUADA_GUARDAS_APLICADAS_PROPUESTAS_SOLO_BUILD",
        "geometria_sha256": sha(GEOM), "pose_input_sha256": g["pose_input_sha256"], "state_sha256": g["state_sha256"],
        "reposo_pose_afinada": {"front_iou": base_iou["front"], "lateral_iou": base_iou["lateral"]},
        "guardas_predeclaradas": G, "casos": rows,
        "recomendados_copia_build": rec,
        "lectura": [
            "Los aumentos de glúteo nativo y circunferencia/músculo de muslo mejoran IoU algo pero violan R4 o R5; no se promocionan.",
            "Los aumentos de profundidad de muslo y pantorrilla pasan las guardas y no cambian cintura/cadera; la mejora lateral es pequeña, frontal aún menor.",
            "La única combinación permitida (profundidad de muslo bilateral +0.16 y pantorrilla +0.07) recomienda copia de trabajo en build, no aplicación al editor.",
        ],
        "limites": ["Proxies geográficos por bandas y pesos, no verdad anatómica; R4/R5 no validados formalmente.",
                    "IoU con máscara foreground incluye pelo/pose/forma no idénticos; mejoras pequeñas pueden ser sensibles a antialias.",
                    "Todos los candidatos se evaluaron en misma pose/cámara; no se recalibró cámara por variante."],
        "script_sha256": sha(__file__),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RESULTADO_FORMA_OK", sha(OUT), "recomendados", rec, flush=True)
    for r in rows:
        v = r["vistas"]; gg = r["guardas"]
        print("FORMA_CASE", r["id"], "IoU", round(v["front"]["iou"], 5), round(v["lateral"]["iou"], 5),
              "dIoU", round(v["front"]["delta_iou_vs_base"], 5), round(v["lateral"]["delta_iou_vs_base"], 5),
              "R4", gg["R4_pasa"], "R5", gg["R5_pasa"], "REC", r["recomendado_para_copia_build"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
