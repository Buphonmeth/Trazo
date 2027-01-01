"""Analiza los candidatos mamarios experimentales: silueta completa, alfa e IoU."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "build/campana_mama_poseada/candidatos"
GEOM = OUTDIR / "GEOMETRIA_CANDIDATOS_MAMA.json"
RESULT = OUTDIR / "RESULTADO_CANDIDATOS_MAMA.json"
REFS = ROOT / "build/pruebas_multivista/privadas"
PREV_MEDIAL = ROOT / "build/relleno_medial_suave_v02/privadas/medial_v1.0_{kind}.png"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def alpha(p):
    return np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127


def main():
    d = json.loads(GEOM.read_text(encoding="utf-8"))
    regs = d["registros"]
    refs = {"front": np.asarray(Image.open(REFS / "frontal_mask_fg.png").convert("L")) > 127,
            "lateral": np.asarray(Image.open(REFS / "lateral_izquierdo_mask_fg.png").convert("L")) > 127}
    base_rec = next(r for r in regs if r["id"] == "base")
    base = {k: alpha(ROOT / base_rec["renders"][k]["file"]) for k in ("front", "lateral")}
    casos = []
    for r in regs:
        tag = r["id"]
        masks = {k: alpha(ROOT / r["renders"][k]["file"]) for k in ("front", "lateral")}
        iou = {k: float((masks[k] & refs[k]).sum() / (masks[k] | refs[k]).sum()) for k in ("front", "lateral")}
        camb = {k: int((masks[k] ^ base[k]).sum()) for k in ("front", "lateral")}
        extra = {
            "id": tag,
            "front_iou": round(iou["front"], 5), "lateral_iou": round(iou["lateral"], 5),
            "delta_front_iou_vs_base": round(iou["front"] - float((base["front"] & refs["front"]).sum() / (base["front"] | refs["front"]).sum()), 5),
            "delta_lateral_iou_vs_base": round(iou["lateral"] - float((base["lateral"] & refs["lateral"]).sum() / (base["lateral"] | refs["lateral"]).sum()), 5),
            "pixeles_alfa_cambiados_front": camb["front"], "pixeles_alfa_cambiados_lateral": camb["lateral"],
            "area_alpha_front": int(masks["front"].sum()), "area_alpha_lateral": int(masks["lateral"].sum()),
            "R4_pasa": r["R4_pasa"], "R5_pasa": r["R5_pasa"],
            "acumulados": {k: r["acumulados_vs_pose_original"][k] for k in ("waist_width_delta_mm", "waist_depth_delta_mm", "hip_width_delta_mm")},
            "delta_geometria_vs_base": r["delta_vs_base_v1"],
            "renders_sha256": {k: r["renders"][k]["sha256"] for k in ("front", "lateral")},
            "archivo_candidato": (r["archivo_candidato"] or {}).get("file"),
            "archivo_candidato_sha256": (r["archivo_candidato"] or {}).get("sha256"),
        }
        # Verificación de que la base de esta pasada reproduce el render medial v1.0.
        if tag == "base":
            prev = {k: alpha(PREV_MEDIAL.parent / f"medial_v1.0_{k}.png") for k in ("front", "lateral")}
            extra["coincide_alfa_render_medial_v1"] = {k: bool(np.array_equal(masks[k], prev[k])) for k in ("front", "lateral")}
        casos.append(extra)
    base_iou = {c["id"]: c for c in casos if c["id"] == "base"}
    print("BASE_IOU", base_iou["base"]["front_iou"], base_iou["base"]["lateral_iou"])
    out = {
        "schema": "trazo.resultado_candidatos_mama_pareto/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CANDIDATOS_EXPERIMENTALES_PARA_REVISION_VISUAL_NO_APLICADOS",
        "entrada_geometria": str(GEOM.relative_to(ROOT)).replace("\\", "/"), "entrada_geometria_sha256": sha(GEOM),
        "casos": casos,
        "nota": "Silueta completa contra las máscaras foreground privadas existentes; no valida anatomía ni estética. R4/R5 son proxies geométricos.",
    }
    RESULT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RESULTADO_CANDIDATOS_MAMA_OK", sha(RESULT))
    for c in casos:
        print(c["id"], "IoU", c["front_iou"], c["lateral_iou"], "d", c["delta_front_iou_vs_base"], c["delta_lateral_iou_vs_base"],
              "pix", c["pixeles_alfa_cambiados_front"], c["pixeles_alfa_cambiados_lateral"], "R4/R5", c["R4_pasa"], c["R5_pasa"])


if __name__ == "__main__":
    main()
