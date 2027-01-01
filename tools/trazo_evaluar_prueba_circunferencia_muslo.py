"""Evalúa la prueba circunferencial con gap interno y guardas R4/R5 acumuladas."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "build/prueba_circunferencia_muslo"
GEOM = OUTDIR / "CAMPANA_FORMA_GEOMETRIA.json"
ORIG = ROOT / "build/campana_forma_tren_inferior/CAMPANA_FORMA_GEOMETRIA.json"
REFS = ROOT / "build/pruebas_multivista/privadas"


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def m(p): return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
def gap(row, c=256):
    if row[c]: return 0
    l = c
    while l >= 0 and not row[l]: l -= 1
    r = c
    while r < len(row) and not row[r]: r += 1
    return r - l - 1


def main():
    d = json.loads(GEOM.read_text(encoding="utf-8"))
    orig_d = json.loads(ORIG.read_text(encoding="utf-8"))
    g0 = next(c["geometria"] for c in orig_d["candidatos"] if c["id"] == "base")
    ref = np.asarray(Image.open(REFS / "frontal_mask_fg.png").convert("L")) > 127
    reflat = np.asarray(Image.open(REFS / "lateral_izquierdo_mask_fg.png").convert("L")) > 127
    rows = np.arange(470, 761)
    refgap = np.array([gap(ref[y]) for y in rows])
    base = None; basegap = None; baseiou = None
    cases = []
    for c in d["candidatos"]:
        a = m(ROOT / c["renders"]["front"]["file"]); l = m(ROOT / c["renders"]["lateral"]["file"])
        iou = {"front": float((a & ref).sum() / (a | ref).sum()), "lateral": float((l & reflat).sum() / (l | reflat).sum())}
        g = np.array([gap(a[y]) for y in rows])
        if base is None:
            base = a; basegap = g.copy(); baseiou = iou.copy()
        outer_delta = 0
        for y in range(380, 768):
            xb, xa = np.flatnonzero(base[y]), np.flatnonzero(a[y])
            if len(xb) and len(xa):
                outer_delta = max(outer_delta, abs(int(xa.min())-int(xb.min())), abs(int(xa.max())-int(xb.max())))
        gm = c["geometria"]; cur = c["id"]
        waist_x = gm["cintura_R4"]["ancho_x_mm"] - g0["cintura_R4"]["ancho_x_mm"]
        waist_y = gm["cintura_R4"]["profundidad_y_mm"] - g0["cintura_R4"]["profundidad_y_mm"]
        hip = gm["cadera_R5"]["ancho_x_mm"] - g0["cadera_R5"]["ancho_x_mm"]
        glute = (gm["gluteo_post"]["mean_y_m"] - g0["gluteo_post"]["mean_y_m"]) * 1000.0
        thigh = max(gm["muslo_L"]["ancho_x_mm"] - g0["muslo_L"]["ancho_x_mm"],
                    gm["muslo_L"]["profundidad_y_mm"] - g0["muslo_L"]["profundidad_y_mm"])
        calf = max(gm["pantorrilla_L"]["ancho_x_mm"] - g0["pantorrilla_L"]["ancho_x_mm"],
                   gm["pantorrilla_L"]["profundidad_y_mm"] - g0["pantorrilla_L"]["profundidad_y_mm"])
        r4 = max(abs(waist_x), abs(waist_y)) <= 0.25
        r5 = hip <= 0.50 and (hip <= 0.0 or hip <= 0.25 * max(glute, thigh))
        r2 = glute >= -0.01
        r3 = thigh >= -0.01 and calf >= -0.01
        gap_reduction = float(basegap.mean() - g.mean())
        delta_iou = {k: iou[k] - baseiou[k] for k in iou}
        meaningful_gap = gap_reduction >= 1.0
        both_iou = delta_iou["front"] > 1e-4 and delta_iou["lateral"] > 1e-4
        rec = bool(cur != "v02_base" and r4 and r5 and r2 and r3 and meaningful_gap and both_iou)
        cases.append({
            "id": cur, "dosis_delta": c["deltas_solicitados"], "valores_finales": c["valores_finales"],
            "iou_front": iou["front"], "iou_lateral": iou["lateral"],
            "delta_iou_front_vs_v02": delta_iou["front"], "delta_iou_lateral_vs_v02": delta_iou["lateral"],
            "pixeles_alpha_cambiados_front_vs_v02": int((a ^ base).sum()),
            "gap_medio_px": float(g.mean()), "gap_reduccion_media_px": gap_reduction,
            "gap_suma_px": int(g.sum()), "gap_max_px": int(g.max()), "gap_filas_cero": int((g == 0).sum()),
            "gap_por_fila": {str(int(y)): int(g[i]) for i, y in enumerate(rows)},
            "borde_exterior_delta_max_px": int(outer_delta),
            "guardas_acumuladas_vs_pose_original": {
                "waist_width_delta_mm": waist_x, "waist_depth_delta_mm": waist_y, "hip_width_delta_mm": hip,
                "glute_mean_y_growth_mm": glute, "thigh_max_growth_mm": thigh, "calf_max_growth_mm": calf,
                "R4_pasa": bool(r4), "R5_pasa": bool(r5), "R2_proxy_no_empeora": bool(r2), "R3_proxy_no_empeora": bool(r3)},
            "gap_reduccion_apreciable_predeclarada_ge_1px": bool(meaningful_gap),
            "recomendado_para_copia_build": rec,
        })
    out = {
        "schema": "trazo.resultado_prueba_circunferencia_muslo/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "PRUEBA_EJECUTADA_SIN_MEJORA_INTERNA_APRECIABLE_NO_PROMOCIONADA",
        "geometria_sha256": sha(GEOM), "pose_input_sha256": d["pose_input_sha256"], "state_sha256": d["state_sha256"],
        "referencia_gap": {"gap_medio_px": float(refgap.mean()), "gap_mediano_px": float(np.median(refgap)),
                           "gap_suma_px": int(refgap.sum()), "gap_max_px": int(refgap.max())},
        "casos": cases, "recomendados": [x["id"] for x in cases if x["recomendado_para_copia_build"]],
        "mejor_dentro_guardas_R4_R5": "thigh_circ_p004",
        "lectura": [
            "El morph circunferencial nativo es suave y no produjo el festoneado del campo medial manual.",
            "A dosis+0.04 acumulada R4/R5 pasa, pero gap medio solo baja0.14px (~0.54% relativo) y IoU gana ~0.0009 en cada vista.",
            "A dosis+0.05/+0.06 falla R5 acumulada (ancho cadera+.512/+.614mm >.50) y tampoco logra reducir el gap ni0.3px. No compensa.",
            "No se promociona ninguna dosis: el morph circunferencial reparte el crecimiento sobre todo hacia el exterior; no es solución práctica al hueco interno.",
        ],
        "limites": ["Guardas R4/R5 geométricas proxy predeclaradas, no validadas anatómicamente.",
                    "La referencia foregound incluye pelo/pose/forma; gap se mide por línea central de máscara alfa.",
                    "No se creó nueva copia experimental porque ningún candidato alcanzó el criterio de gap apreciable ≥1px medio."],
        "script_sha256": sha(__file__),
    }
    p = OUTDIR / "RESULTADO_PRUEBA_CIRCUNFERENCIA.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RESULTADO_CIRC_OK", sha(p), "recomendados", out["recomendados"])
    for c in cases:
        print(c["id"], "IoU", round(c["iou_front"],5), round(c["iou_lateral"],5),
              "gap", round(c["gap_medio_px"],2), "reduccion", round(c["gap_reduccion_media_px"],2),
              "R4", c["guardas_acumuladas_vs_pose_original"]["R4_pasa"], "R5", c["guardas_acumuladas_vs_pose_original"]["R5_pasa"])


if __name__ == "__main__":
    main()
