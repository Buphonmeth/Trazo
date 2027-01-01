"""Analiza hueco/borde/IoU de la clave medial suave y aplica criterios predeclarados."""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "build/relleno_medial_suave_v02"
PRIV = OUTDIR / "privadas"
REF = ROOT / "build/pruebas_multivista/privadas"


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def mask(p): return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
def gap(row, c=256):
    if row[c]: return 0
    l = c
    while l >= 0 and not row[l]: l -= 1
    r = c
    while r < len(row) and not row[r]: r += 1
    return r - l - 1


def main():
    ref = np.asarray(Image.open(REF / "frontal_mask_fg.png").convert("L")) > 127
    reflat = np.asarray(Image.open(REF / "lateral_izquierdo_mask_fg.png").convert("L")) > 127
    rows = np.arange(470, 761)
    refgap = np.array([gap(ref[y]) for y in rows])
    base = mask(PRIV / "medial_v0.0_front.png")
    cases = []
    for v in (0.0, 0.25, 0.5, 0.75, 1.0):
        a = mask(PRIV / f"medial_v{v:.1f}_front.png"); l = mask(PRIV / f"medial_v{v:.1f}_lateral.png")
        g = np.array([gap(a[y]) for y in rows])
        outer = 0
        for y in range(380, 768):
            xb, xa = np.flatnonzero(base[y]), np.flatnonzero(a[y])
            if len(xb) and len(xa):
                outer = max(outer, abs(int(xa.min())-int(xb.min())), abs(int(xa.max())-int(xb.max())))
        inter = int((a & ref).sum()); union = int((a | ref).sum())
        cases.append({"valor": v, "gap_medio_px": float(g.mean()), "gap_mediano_px": float(np.median(g)),
                      "gap_reduccion_media_vs0_px": None,
                      "gap_suma_px": int(g.sum()), "gap_max_px": int(g.max()), "gap_min_px": int(g.min()),
                      "gap_por_fila": {str(int(y)): int(g[i]) for i, y in enumerate(rows)},
                      "borde_exterior_delta_max_px": int(outer), "pixeles_alpha_cambiados_vs_valor0": int((a ^ base).sum()),
                      "frontal_iou": inter/union, "frontal_interseccion_px": inter, "frontal_union_px": union,
                      "lateral_iou": float((l & reflat).sum()/(l | reflat).sum()),
                      "render_front_sha256": sha(PRIV / f"medial_v{v:.1f}_front.png")})
    basegap = cases[0]["gap_medio_px"]
    for c in cases:
        c["gap_reduccion_media_vs0_px"] = basegap - c["gap_medio_px"]
        c["delta_iou_frontal_vs0"] = c["frontal_iou"] - cases[0]["frontal_iou"]
        c["delta_iou_lateral_vs0"] = c["lateral_iou"] - cases[0]["lateral_iou"]
    geom = json.loads((OUTDIR / "GEOMETRIA_VALOR_UNO.json").read_text(encoding="utf-8"))
    d = geom["acumulados_vs_pose_original"]
    r4 = max(abs(d["waist_width_delta_mm"]), abs(d["waist_depth_delta_mm"])) <= 0.25
    hip = d["hip_width_delta_mm"]
    r5 = hip <= 0.50 and (hip <= 0.0 or hip <= 0.25 * max(d["glute_mean_y_growth_mm"], d["thigh_max_growth_mm"]))
    best = cases[-1]
    passes_gap = best["gap_reduccion_media_vs0_px"] >= 1.0
    passes_outer = best["borde_exterior_delta_max_px"] <= 1
    passes_iou = best["delta_iou_frontal_vs0"] > 1e-4 and best["delta_iou_lateral_vs0"] > 1e-4
    visual_ok = True  # revisión privada: v1.0 piernas continuas, sin festón apreciable; pendiente revisión usuario
    promote = bool(passes_gap and passes_outer and passes_iou and r4 and r5 and geom["template_unchanged"] and visual_ok)
    out = {
        "schema": "trazo.analisis_relleno_medial_suave/1",
        "status": "CAMPO_MEDIAL_SUAVE_RECOMENDADO_PARA_COPIA_BUILD" if promote else "CAMPO_MEDIAL_SUAVE_NO_RECOMENDADO",
        "referencia": {"gap_medio_px": float(refgap.mean()), "gap_mediano_px": float(np.median(refgap)),
                       "gap_suma_px": int(refgap.sum()), "gap_max_px": int(refgap.max())},
        "filas": [int(rows.min()), int(rows.max())], "casos": cases,
        "geometria_valor1": geom, "guardas_acumuladas_valor1": {
            "R4_pasa": bool(r4), "R5_pasa": bool(r5), "hip_width_delta_mm": hip,
            "waist_delta_max_mm": max(abs(d["waist_width_delta_mm"]), abs(d["waist_depth_delta_mm"])),
            "nota": "Deltas acumulados respecto a pose original; v02 previo ya tenía R4/R5 a cero."},
        "criterios_valor1": {"gap_reduccion_ge_1px": bool(passes_gap), "outer_delta_le_1px": bool(passes_outer),
                              "mejora_iou_ambas_vistas": bool(passes_iou), "revision_visual_sin_festoneado_apreciable": visual_ok},
        "decision": {"valor_recomendado": 1.0 if promote else None,
                     "se_puede_materializar_copia_en_build": promote,
                     "nota": "Revisión automática+visual limitada del agente; aprobación estética final del usuario. No aplicar al editor."},
        "revision_visual": {"hallazgo": "v1.0 muestra contorno interior continuo, sin las muescas rítmicas del campo v1; las pantorrillas conservan separación interior pequeña. No se observan pliegues o colapso gruesos."},
        "limites": ["El campo es un relleno artificial local; no es anatomía validada ni R1–R6/R7.",
                    "La métrica de hueco por línea central no sustituye revisión global estética; se revisó render privado pero falta validación usuario.",
                    "R4/R5 son proxies geométricos predeclarados no auditoría antropométrica."],
        "script_sha256": sha(__file__),
    }
    p = OUTDIR / "ANALISIS_RELLENO_MEDIAL_SUAVE.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ANALISIS_MEDIAL_SUAVE_OK", sha(p), "PROMOTE", promote, "R4", r4, "R5", r5)
    for c in cases:
        print("SUAVE", c["valor"], "gap", round(c["gap_medio_px"],2), "dGap", round(c["gap_reduccion_media_vs0_px"],2),
              "IoU", round(c["frontal_iou"],5), round(c["lateral_iou"],5), "outerΔ", c["borde_exterior_delta_max_px"])


if __name__ == "__main__":
    main()
