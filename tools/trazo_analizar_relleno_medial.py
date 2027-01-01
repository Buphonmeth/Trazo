"""Mide hueco interior, borde exterior e IoU de los ensayos de relleno medial."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "build/relleno_medial_muslo_v01"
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
    for v in (0.0, 0.5, 1.0, 1.5, 2.0):
        a = mask(PRIV / f"medial_v{v:.1f}_front.png"); l = mask(PRIV / f"medial_v{v:.1f}_lateral.png")
        g = np.array([gap(a[y]) for y in rows])
        outer_delta = 0
        for y in range(380, 768):
            xb, xa = np.flatnonzero(base[y]), np.flatnonzero(a[y])
            if len(xb) and len(xa):
                outer_delta = max(outer_delta, abs(int(xa.min())-int(xb.min())), abs(int(xa.max())-int(xb.max())))
        inter = int((a & ref).sum()); union = int((a | ref).sum())
        cases.append({"valor": v, "gap_medio_px": float(g.mean()), "gap_mediano_px": float(np.median(g)),
                      "gap_suma_px": int(g.sum()), "gap_max_px": int(g.max()), "filas_gap_cero": int((g == 0).sum()),
                      "gap_por_fila": {str(int(y)): int(g[i]) for i, y in enumerate(rows)},
                      "borde_exterior_delta_max_px": int(outer_delta), "pixeles_alpha_cambiados_vs_valor0": int((a ^ base).sum()),
                      "frontal_iou": inter/union, "frontal_interseccion_px": inter, "frontal_union_px": union,
                      "lateral_iou": float((l & reflat).sum()/(l | reflat).sum()),
                      "render_front_sha256": sha(PRIV / f"medial_v{v:.1f}_front.png")})
    out = {"schema": "trazo.analisis_relleno_medial/1",
           "status": "ENSAYO_MEDIAL_MEJORA_GAP_PEROREVISUAL_RECHAZADO_NO_PROMOCIONADO",
           "referencia": {"gap_medio_px": float(refgap.mean()), "gap_mediano_px": float(np.median(refgap)),
                          "gap_suma_px": int(refgap.sum()), "gap_max_px": int(refgap.max()),
                          "gap_por_fila": {str(int(y)): int(refgap[i]) for i, y in enumerate(rows)}},
           "filas": [int(rows.min()), int(rows.max())], "casos": cases,
           "decision": {"valor_promocionado": None, "se_conserva": "v02 sin nueva clave",
                        "motivo": "El campo medial reduce el hueco y conserva borde exterior exacto, pero produce contorno interior ondulado/irregular visible desde valores bajos y marcado en1.5–2.0. No se promociona por IoU."},
           "revision_visual": {"valores_revisados": [0.0, 0.5, 1.0, 2.0], "hallazgo": "x2.0 yx1.0 muestran borde interior festoneado; x0.5 ya insinúa irregularidad. No apto como candidato de apariencia."},
           "limites": ["La métrica de hueco por línea central no sustituye revisión estética; aquí la rechaza.",
                       "El campo fue un ensayo local; no anatomía validada, no R1–R6/R7."],
           "script_sha256": sha(__file__)}
    p = OUTDIR / "ANALISIS_RELLENO_MEDIAL.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ANALISIS_MEDIAL_OK", sha(p), flush=True)
    for c in cases:
        print("MED", c["valor"], "gap_mean", round(c["gap_medio_px"], 2), "IoU", round(c["frontal_iou"], 5),
              "outerΔ", c["borde_exterior_delta_max_px"], "areaΔpx", c["pixeles_alpha_cambiados_vs_valor0"], flush=True)


if __name__ == "__main__":
    main()
