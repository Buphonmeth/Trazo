#!/usr/bin/env python3
"""Verifica de forma independiente la campaña Pareto de 11 controles.

Recalcula con el mismo raster todas las geometrías del archivo evaluado y
comprueba objetivos, métricas, frente no dominado, calibración OFAT, hashes y
que el estado/aplicación no cambiaron. No modifica nada salvo su JSON de salida.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_pareto_mama_poseada_11 as camp
import trazo_campana_multivista_auto as motor

B = ROOT / "build/calibracion_plenitud_lateral_11"
OUT = B / "CAMPANA_PARETO_MAMA_POSEADA_11.json"
DATASET = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz"
DATASET_META = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.json"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RESULT = B / "VERIFICACION_CALIBRACION_11.json"
EXPECTED_PREP_SHA = "0ce8a151d1fce9923699d157087ebe4094b3309ded09eac3a9afc4990f3c8731"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    t0 = time.perf_counter()
    if not OUT.is_file():
        raise SystemExit(f"CAMPANIA_NO_DISPONIBLE: {OUT}")
    d = json.loads(OUT.read_text(encoding="utf-8"))
    lateral = json.loads(camp.LATERAL.read_text(encoding="utf-8"))
    frontal = json.loads(camp.FRONTAL.read_text(encoding="utf-8"))
    ev = camp.Evaluador11(lateral, frontal)
    archive = d["archivo_evaluado"]
    # Recalcular todo el archivo (los ids deben ser 0..N-1 en orden).
    max_obj_err = 0.0
    max_metric_err = 0.0
    ids_ok = [int(r["id"]) for r in archive] == list(range(len(archive)))
    x_ok = True
    bounds_ok = True
    for r in archive:
        x = np.asarray(r["x"], dtype=float)
        if x.shape != (camp.DIM,) or x.tolist() != [float(v) for v in r["x"]]:
            x_ok = False
        if np.any(x < -1e-9) or np.any(x > 1 + 1e-9):
            bounds_ok = False
        rec = ev.evaluar(x)
        max_obj_err = max(max_obj_err, abs(rec["objetivos"][0] - r["objetivos"][0]), abs(rec["objetivos"][1] - r["objetivos"][1]))
        for g in ("train", "test", "all"):
            for k in ("lateral_rmse", "frontal_bulge_rmse", "lateral_max", "frontal_bulge_max"):
                max_metric_err = max(max_metric_err, abs(round(float(rec["metricas"][g][k]), 4) - float(r["metricas"][g][k])))
    recalculated_front = motor.pareto_front(ev.records)
    front_ids_calc = [int(r["id"]) for r in recalculated_front]
    front_ids_json = [int(p["id_geometria"]) for p in d["frente"]["puntos"]]
    pts = np.array([r["objetivos"] for r in ev.records], dtype=float)
    front = motor.pareto_front(ev.records)
    fpts = np.array([r["objetivos"] for r in front], dtype=float)
    front_ok = all(not motor.dominates(fpts[i], fpts[j]) for i in range(len(fpts)) for j in range(len(fpts)) if i != j)
    key_index = camp.NAMES.index(camp.KEY)
    # Verificar los metadatos de calibración OFAT contra el archivo recalculado.
    ofat = d["calibracion_clave_nueva"]["respuesta_ofat"]
    ofat_ok = len(ofat) == 5 and [round(float(x["dosis_clave"]), 2) for x in ofat] == [0.0, 0.25, 0.5, 0.75, 1.0]
    for item in ofat:
        rec = ev.evaluar(np.asarray(archive[item["id_geometria"]]["x"], dtype=float))
        ofat_ok = ofat_ok and abs(rec["metricas"]["train"]["frontal_bulge_rmse"] - float(item["frontal_rmse_train_px"])) <= 0.001 and abs(rec["metricas"]["test"]["frontal_bulge_rmse"] - float(item["frontal_rmse_holdout_px"])) <= 0.001
    state = json.loads(STATE.read_text(encoding="utf-8"))
    state_now = sha(STATE)
    base_rec = ev.evaluar(ev.initial)
    key_final = {k: v for k, v in state["morphs"].items() if k == camp.KEY}
    checks = {
        "schema_y_estado_de_campana": d.get("schema") == "trazo.campana_pareto_mama_poseada_11/1" and d.get("status", "").startswith("CAMPANA_MAMA_POSEADA_11_CONTROLES_EJECUTADA"),
        "dataset_esperado": sha(DATASET) == EXPECTED_PREP_SHA and d["entradas_sha256"]["base_poseada"] == EXPECTED_PREP_SHA,
        "dataset_meta_coincide": d["entradas_sha256"]["base_poseada_meta"] == sha(DATASET_META),
        "archivo_ids_contiguos": ids_ok,
        "archivo_dimension_11": x_ok and bounds_ok and all(len(r["x"]) == 11 for r in archive),
        "archivo_conteos_coinciden": len(archive) == int(d["cache"]["geometrias_unicas"]) == int(d["presupuesto"]["geometrias_unicas"]),
        "archivo_recalculado_objetivos": max_obj_err <= 0.001,
        "archivo_recalculado_metricas": max_metric_err <= 0.0002,
        "frente_sin_dominadas": front_ok and bool(d["validaciones_tecnicas"]["frente_sin_dominadas"]),
        "frente_json_igual_al_recalculado": front_ids_calc == front_ids_json and len(front_ids_json) == int(d["frente"]["n"]) == len(front),
        "cache_reutilizada": bool(d["validaciones_tecnicas"]["cache_reutilizada"]),
        "estado_sin_cambios_en_campana": d["state_sha256_antes"] == d["state_sha256_despues"] == state_now,
        "clave_nueva_sigue_en_0_en_estado": list(key_final.values()) == [0.0],
        "no_aplicado": d.get("aplicado") is False,
        "ofat_calibracion_5_puntos_recalculada": bool(ofat_ok),
        "continuidad_10_controles_sembrada": int(d["continuidad_frente_10"]["sembrados_en_poblacion_inicial"]) >= 1,
        "base_reproducida": abs(base_rec["objetivos"][0] - d["inicio"]["objetivos_train_px"][0]) <= 0.001 and abs(base_rec["objetivos"][1] - d["inicio"]["objetivos_train_px"][1]) <= 0.001,
    }
    out = {"schema": "trazo.verificacion_calibracion_plenitud_lateral_11/1", "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "status": "CALIBRACION_11_VERIFICADA" if all(checks.values()) else "CALIBRACION_11_CON_FALLOS",
           "campaign_json_sha256": sha(OUT), "dataset_sha256": sha(DATASET), "state_sha256": state_now,
           "checks": checks, "max_objective_recalc_error_px": round(max_obj_err, 8), "max_metric_recalc_error": round(max_metric_err, 8),
           "archive_n": len(archive), "front_n": len(front_ids_json), "front_ids": front_ids_json, "ofat_calibracion": ofat,
           "resumen_calibracion": d.get("resumen_calibracion"), "continuidad_frente_10": d.get("continuidad_frente_10"),
           "elapsed_s": round(time.perf_counter() - t0, 2),
           "nota": "Recalculo independiente de todo el archivo con el mismo raster; no es validación anatómica ni estética."}
    RESULT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("VERIFICACION_CALIBRACION_OK" if all(checks.values()) else "VERIFICACION_CALIBRACION_FALLA", json.dumps(checks, ensure_ascii=True), "archive", len(archive), "front", len(front_ids_json), "sha", sha(RESULT), flush=True)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
