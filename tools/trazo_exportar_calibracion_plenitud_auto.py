#!/usr/bin/env python3
"""Exporta el artefacto de calibración que usa el worker automático de foto.

Regla determinista: entre los puntos del frente no dominado que mejoran AMBOS
objetivos (lateral RMSE y frontal bulge RMSE) frente a la base en train y en
holdout, se toma el de menor RMSE frontal train; desempate por lateral train e id.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "build/calibracion_plenitud_lateral_11"
CAMPAIGN = B / "CAMPANA_PARETO_MAMA_POSEADA_11.json"
VERIFICATION = B / "VERIFICACION_CALIBRACION_11.json"
DATASET = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz"
OUT = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1/CALIBRACION_PLENITUD_LATERAL_AUTO_V1.json"
KEY = "trazo_mama_plenitud_lateral_v1"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    campaign = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
    ver = json.loads(VERIFICATION.read_text(encoding="utf-8"))
    checks = {
        "campana_11_ejecutada": campaign.get("schema") == "trazo.campana_pareto_mama_poseada_11/1" and str(campaign.get("status", "")).startswith("CAMPANA_MAMA_POSEADA_11_CONTROLES_EJECUTADA"),
        "no_aplicada": campaign.get("aplicado") is False,
        "verificacion_ok": ver.get("status") == "CALIBRACION_11_VERIFICADA" and all(bool(x) for x in ver.get("checks", {}).values()),
        "hashes_de_verificacion_coinciden": ver.get("campaign_json_sha256") == sha(CAMPAIGN) and ver.get("dataset_sha256") == sha(DATASET),
        "verificacion_17_checks": len(ver.get("checks", {})) == 17 and sum(1 for x in ver.get("checks", {}).values() if x) == 17,
    }
    if not all(checks.values()):
        raise SystemExit("CALIBRACION_NO_VERIFICADA: " + json.dumps(checks, ensure_ascii=True))
    points = campaign["frente"]["puntos"]
    eligible = [p for p in points if p.get("mejora_ambos_train_vs_poseada") and p.get("mejora_ambos_holdout_vs_poseada")]
    if not eligible:
        raise SystemExit("SIN_PUNTOS_QUE_MEJOREN_AMBOS_TRAIN_Y_HOLDOUT")
    sel = min(eligible, key=lambda p: (p["objetivos_train_px"]["frontal_bulge_rmse"], p["objetivos_train_px"]["lateral_rmse"], p["id_geometria"]))
    if KEY not in sel["dosis"]:
        raise SystemExit("CLAVE_NUEVA_AUSENTE_EN_PUNTO")
    dose = float(sel["dosis"][KEY])
    if not (0.0 <= dose <= 1.0):
        raise SystemExit("DOSIS_FUERA_DE_RANGO")
    out = {
        "schema": "trazo.calibracion_plenitud_lateral_auto/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CALIBRACION_FRONTAL_PRIOR_PARA_WORKER_AUTOMATICO",
        "clave": KEY,
        "rango": [0.0, 1.0],
        "dosis": dose,
        "dosis_redondeada_6": round(dose, 6),
        "punto_calibrado_id": int(sel["id_geometria"]),
        "regla_seleccion": "Entre los puntos del frente no dominado que mejoran ambos objetivos (lateral y frontal) frente a la base en train y en holdout, tomar el de menor RMSE frontal train; desempate por lateral train e id.",
        "evaluados": {"frente_n": len(points), "elegibles_mejoran_ambos_train_y_holdout": len(eligible)},
        "punto": {"dosis_11": sel["dosis"], "metricas_train": sel["metricas_train"], "metricas_holdout": sel["metricas_holdout_filas_alternas"], "mejora_ambos_train_vs_poseada": True, "mejora_ambos_holdout_vs_poseada": True},
        "fuentes": {"campaign": {"path": str(CAMPAIGN.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(CAMPAIGN)}, "verification": {"path": str(VERIFICATION.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(VERIFICATION)}, "dataset": {"path": str(DATASET.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(DATASET)}},
        "verificacion": {"status": ver["status"], "checks": "17/17", "max_objective_recalc_error_px": ver.get("max_objective_recalc_error_px"), "max_metric_recalc_error": ver.get("max_metric_recalc_error")},
        "uso": "El worker automático de foto fija esta dosis en la clave nueva. La deformación de la clave es sólo X y la malla lateral no la observa; el valor proviene de la calibración frontal/lateral sobre la referencia (punto id 626), no de una inferencia individual de la foto. Pose y cámara no validadas; no es validación anatómica ni estética.",
        "checks": checks,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_name(OUT.name + ".tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(OUT)
    print("CALIBRACION_AUTO_EXPORTADA", "id", out["punto_calibrado_id"], "dose", repr(dose), "eligible", len(eligible), "out_sha", sha(OUT), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
