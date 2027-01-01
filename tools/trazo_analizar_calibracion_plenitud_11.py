#!/usr/bin/env python3
"""Resume la campaña de 11 controles y la calibración OFAT de la clave nueva."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build/calibracion_plenitud_lateral_11"
CAMPAIGN = B / "CAMPANA_PARETO_MAMA_POSEADA_11.json"
VERIFICATION = B / "VERIFICACION_CALIBRACION_11.json"
OUT = B / "RESUMEN_CALIBRACION_11.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def point(p):
    m = p["objetivos_train_px"]
    h = p["metricas_holdout_filas_alternas"]
    return {"id": p["id_geometria"], "dosis_clave_nueva": p["dosis_clave_nueva"],
            "lateral_train_px": round(float(m["lateral_rmse"]), 4), "frontal_train_px": round(float(m["frontal_bulge_rmse"]), 4),
            "lateral_holdout_px": round(float(h["lateral_rmse"]), 4), "frontal_holdout_px": round(float(h["frontal_bulge_rmse"]), 4),
            "mejora_ambos_train": bool(p["mejora_ambos_train_vs_poseada"]), "mejora_ambos_holdout": bool(p["mejora_ambos_holdout_vs_poseada"]),
            "frontal_max_train_px": round(float(p["metricas_train"]["frontal_bulge_max"]), 4)}


def main():
    d = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
    v = json.loads(VERIFICATION.read_text(encoding="utf-8"))
    prior = json.loads((ROOT / "build/campana_mama_poseada/CAMPANA_PARETO_MAMA_POSEADA.json").read_text(encoding="utf-8"))
    front = d["frente"]["puntos"]
    rows = sorted(front, key=lambda p: (p["objetivos_train_px"]["lateral_rmse"], p["objetivos_train_px"]["frontal_bulge_rmse"]))
    base = d["inicio"]["objetivos_train_px"]
    base_test = d["inicio"]["metricas"]["test"]
    f_lat = [p["objetivos_train_px"]["lateral_rmse"] for p in front]
    f_fro = [p["objetivos_train_px"]["frontal_bulge_rmse"] for p in front]
    kd = [p["dosis_clave_nueva"] for p in front]
    budget = []
    for cap in (4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0):
        cands = [p for p in front if p["objetivos_train_px"]["lateral_rmse"] <= cap]
        if cands:
            best = min(cands, key=lambda p: (p["objetivos_train_px"]["frontal_bulge_rmse"], p["objetivos_train_px"]["lateral_rmse"]))
            b = point(best)
            b["limite_lateral_train_px"] = cap
            budget.append(b)
    out = {
        "schema": "trazo.resumen_calibracion_plenitud_11/1", "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": d["status"], "verificacion_status": v["status"], "verificacion_checks": sum(1 for x in v["checks"].values() if x), "verificacion_checks_total": len(v["checks"]),
        "campaign_json_sha256": sha(CAMPAIGN), "verification_json_sha256": sha(VERIFICATION), "dataset_sha256": sha(B / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz"),
        "base": {"lateral_train_px": round(float(base[0]), 4), "frontal_train_px": round(float(base[1]), 4),
                 "lateral_holdout_px": round(float(base_test["lateral_rmse"]), 4), "frontal_holdout_px": round(float(base_test["frontal_bulge_rmse"]), 4)},
        "frente": {"n": len(front), "rango_lateral_train_px": [round(min(f_lat), 4), round(max(f_lat), 4)], "rango_frontal_train_px": [round(min(f_fro), 4), round(max(f_fro), 4)],
                   "mejor_lateral": point(min(front, key=lambda p: p["objetivos_train_px"]["lateral_rmse"])),
                   "mejor_frontal": point(min(front, key=lambda p: p["objetivos_train_px"]["frontal_bulge_rmse"])),
                   "mejoran_ambos_train_n": sum(1 for p in front if p["mejora_ambos_train_vs_poseada"]),
                   "mejoran_ambos_holdout_n": sum(1 for p in front if p["mejora_ambos_holdout_vs_poseada"]),
                   "clave_nueva": {"con_dosis_mayor_0_05_n": sum(1 for x in kd if x > 0.05), "dosis_min": round(min(kd), 4), "dosis_max": round(max(kd), 4), "dosis_mediana": round(float(sorted(kd)[len(kd) // 2]), 4)}},
        "mejor_por_limite_lateral": budget,
        "ofat_clave": d["calibracion_clave_nueva"]["respuesta_ofat"], "resumen_ofat": d["calibracion_clave_nueva"]["resumen_ofat"],
        "continuidad_frente_10": d["continuidad_frente_10"],
        "frente_previo_10_rango": {"lateral_train_px": [round(min(float(p["objetivos_train_px"]["lateral_rmse"]) for p in prior["frente"]["puntos"]), 4), round(max(float(p["objetivos_train_px"]["lateral_rmse"]) for p in prior["frente"]["puntos"]), 4)],
                                  "frontal_train_px": [round(min(float(p["objetivos_train_px"]["frontal_bulge_rmse"]) for p in prior["frente"]["puntos"]), 4), round(max(float(p["objetivos_train_px"]["frontal_bulge_rmse"]) for p in prior["frente"]["puntos"]), 4)]},
        "frente_ordenado": [point(p) for p in rows],
        "limites": d.get("limites", []),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RESUMEN_CALIBRACION_11_OK", "frente", out["frente"]["n"], "mejor_lateral", out["frente"]["mejor_lateral"], "mejor_frontal", out["frente"]["mejor_frontal"], "sha", sha(OUT), flush=True)
    for row in budget:
        print("LIMITE", row["limite_lateral_train_px"], "->", row, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
