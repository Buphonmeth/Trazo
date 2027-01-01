#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera forward BODY2 para las ocho salidas con los datos disponibles.

- Tres salidas verificadas: conserva el J parcial (controles causales auditados).
- Cinco salidas restantes: Ridge con baseline fijo sobre 14 controles; lambda y
  confianza por validación cruzada 5-fold agrupada por morph/dosis.
- Si Ridge no supera la predicción baseline en CV, se reduce a baseline (J=0)
  y se declara sin señal aprovechable.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
F = V / "forward_R1"
MED = F / "medicion_BODY2_R1/measurements"
PARTIAL = F / "forward_parcial_R1/J_PARCIAL.json"
QUEUE = F / "COLA_MUESTREO.jsonl"
PROTOCOL = F / "PROTOCOLO_MUESTREO.json"
OUT_DIR = F / "forward_completo_R1"
MODEL_PATH = OUT_DIR / "J_COMPLETO.json"
VALIDATION_PATH = OUT_DIR / "VALIDACION_FORWARD_COMPLETO.json"
OUTPUTS = ["upper_arm:left", "upper_arm:right", "lower_arm:left", "lower_arm:right",
           "upper_leg:left", "upper_leg:right", "lower_leg:left", "lower_leg:right"]
LAMBDAS = [0.001, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0, 20.0, 100.0]
SCHEMA = "trazo.forma.forward_T3_completo_graduado/1"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")


def atomic_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def rmse(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.sqrt(np.mean((a - b) ** 2)))


def main():
    rows = [json.loads(x) for x in QUEUE.read_text(encoding="utf-8").splitlines() if x.strip()]
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    baseline_doses = {x["morph"]: float(x["baseline"]) for x in protocol["design"]["one_factor_at_a_time"]}
    controls = sorted(baseline_doses)
    partial = json.loads(PARTIAL.read_text(encoding="utf-8"))
    verified = list(partial["outputs"].keys())
    measured = {}
    for r in rows:
        p = MED / f"{r['sample_id']}.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        if x.get("status") != "BODY2_MEDIDO":
            raise RuntimeError(f"Medición no válida: {r['sample_id']}")
        measured[r["sample_id"]] = x["widths_by_key"]
    n = len(rows)
    X = np.zeros((n, len(controls)), float)
    by_morph = {}
    for i, r in enumerate(rows):
        if r.get("kind") == "ofat":
            X[i, controls.index(r["morph"])] = float(r["dose"]) - baseline_doses[r["morph"]]
            by_morph.setdefault(r["morph"], []).append(i)
    # 5-fold agrupado por rango de dosis dentro de cada morph; baseline siempre en train.
    folds = [[] for _ in range(5)]
    for m, ids in by_morph.items():
        for rank, i in enumerate(sorted(ids, key=lambda i: float(rows[i]["dose"]))):
            folds[rank % 5].append(i)
    y_by_output = {k: np.asarray([measured[r["sample_id"]][k] for r in rows], float) for k in OUTPUTS}
    base_row = next(i for i, r in enumerate(rows) if r["sample_id"] == "base_000")
    outputs = {}
    for k in OUTPUTS:
        y = y_by_output[k]
        y_base = float(y[base_row])
        if k in verified:
            po = partial["outputs"][k]
            coef_map = {c: float(po["J"].get(c, 0.0)) for c in controls}
            bias_info = po.get("compensacion_promedio") or {}
            bias = float(bias_info.get("sesgo_medio", 0.0))
            pred = y_base + X @ np.asarray([coef_map[c] for c in controls], float) + bias
            training = {
                "r2": float(1.0 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)),
                "rmse": rmse(y, pred), "max_abs": float(np.max(np.abs(y - pred))),
            }
            outputs[k] = {
                "fuente": "J_PARCIAL_verificado_en_criba",
                "baseline_observado": y_base,
                "J": coef_map,
                "predictores_activos": list(po["J"].keys()),
                "sesgo_medio_ofat": bias,
                "confianza_modelo": 1.0,
                "etiqueta_confianza": "VERIFICADA_EN_CRIBA_DIRECTA",
                "cv_rmse": None,
                "cv_rmse_baseline": None,
                "skill_cv": None,
                "ajuste_ofat": training,
            }
            continue
        # Ridge con baseline fijo y lambda elegido por CV agrupada.
        y_delta = y - y_base
        baseline_rmse = float(np.sqrt(np.mean(y_delta ** 2)))
        cv_by_lambda = {}
        for lam in LAMBDAS:
            errs = []
            for test in folds:
                test = np.asarray(test, int)
                train = np.setdiff1d(np.arange(n), test)
                A = X[train].T @ X[train] + lam * np.eye(len(controls))
                try:
                    b = np.linalg.solve(A, X[train].T @ y_delta[train])
                except np.linalg.LinAlgError:
                    b = np.linalg.lstsq(A, X[train].T @ y_delta[train], rcond=None)[0]
                errs.extend((y_delta[test] - X[test] @ b).tolist())
            cv_by_lambda[str(lam)] = float(np.sqrt(np.mean(np.asarray(errs) ** 2)))
        best_lam = min(LAMBDAS, key=lambda lam: (cv_by_lambda[str(lam)], lam))
        cv_best = cv_by_lambda[str(best_lam)]
        skill = 1.0 - cv_best / baseline_rmse if baseline_rmse > 1e-15 else 0.0
        use_ridge = skill > 0.0  # si no supera baseline, no se inventa coeficiente.
        if use_ridge:
            A = X.T @ X + best_lam * np.eye(len(controls))
            coef = np.linalg.solve(A, X.T @ y_delta)
            # Compensación por promedio de residuos OFAT, igual que el modelo parcial.
            pred_raw = y_base + X @ coef
            bias = float(np.mean(y - pred_raw))
        else:
            coef = np.zeros(len(controls), float)
            bias = float(np.mean(y - y_base))
        pred = y_base + X @ coef + bias
        training = {
            "r2": float(1.0 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)),
            "rmse": rmse(y, pred), "max_abs": float(np.max(np.abs(y - pred))),
        }
        conf = float(max(0.0, min(1.0, skill)))
        if not use_ridge:
            label = "SIN_SENAL_CV_MODELO_BASELINE"
        elif conf >= 0.25:
            label = "BAJA_CON_SENAL_CV_APROVECHABLE"
        elif conf >= 0.02:
            label = "MINIMA_SENAL_CV_DEBIL"
        else:
            label = "MINIMA_CASI_SIN_SENAL"
        outputs[k] = {
            "fuente": "ridge_14_controles_cv_por_dosis",
            "baseline_observado": y_base,
            "J": {c: float(v) for c, v in zip(controls, coef)},
            "predictores_activos": controls if use_ridge else [],
            "sesgo_medio_ofat": bias,
            "confianza_modelo": conf,
            "etiqueta_confianza": label,
            "lambda_ridge": float(best_lam) if use_ridge else None,
            "cv_rmse": cv_best,
            "cv_rmse_baseline": baseline_rmse,
            "skill_cv": skill,
            "cv_rmse_grilla": cv_by_lambda,
            "ajuste_ofat": training,
        }
    model = {
        "schema": SCHEMA,
        "generated_at_utc": now(),
        "status": "FORWARD_OCHO_SALIDAS_GENERADO_CON_CONFIANZA_GRADUADA",
        "formula": "y_salida = baseline_observado + sum_j J[salida,j]*(dosis_j - baseline_j) + sesgo_medio_ofat",
        "fit": {
            "verificadas": verified,
            "metodo_resto": "Ridge baseline fijo; lambda seleccionado por CV 5-fold agrupado por morph y rango de dosis",
            "lambdas_evaluadas": LAMBDAS,
            "n_muestras": 70,
            "nota_confianza": "confianza_modelo es 1-skill_CV solo para salidas Ridge; 1.0 para las verificadas en criba. Es peso de fiabilidad relativa, no probabilidad calibrada.",
        },
        "predictores": controls,
        "dosis_baseline_modelo": {c: float(baseline_doses[c]) for c in controls},
        "salidas": outputs,
        "inputs": {"J_PARCIAL": rel(PARTIAL), "J_PARCIAL_sha256": sha(PARTIAL),
                   "mediciones_dir": rel(MED), "queue_sha256": sha(QUEUE), "protocol_sha256": sha(PROTOCOL)},
        "limits": ["Sólo tres salidas tienen validación directa en criba; las cinco Ridge restantes tienen confianza mucho menor.",
                   "Varios brazos tienen skill_CV casi nulo o negativo; el modelo se reduce a baseline cuando CV no mejora.",
                   "No añade datos nuevos: usa las70 mediciones BODY2 actuales; no valida anatomía, pose3D ni morfos.",
                   "T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233."],
    }
    atomic_json(MODEL_PATH, model)

    # Sanity check con los seis holdouts existentes (no se usaron para ajustar).
    hold_dir = F / "forward_parcial_R1/holdout/mediciones_BODY2/measurements"
    hold_rows = []
    for hp in sorted(hold_dir.glob("hold_*.json")):
        hm = json.loads(hp.read_text(encoding="utf-8"))
        hstate = F / "forward_parcial_R1/holdout/states" / f"{hp.stem}.json"
        st = json.loads(hstate.read_text(encoding="utf-8"))
        d = {c: float(st["morphs"].get(c, baseline_doses[c])) - baseline_doses[c] for c in controls}
        pred = {}
        for k, o in outputs.items():
            pred[k] = float(o["baseline_observado"]) + sum(float(o["J"].get(c, 0.0)) * d[c] for c in controls) + float(o["sesgo_medio_ofat"])
        hold_rows.append({"id": hp.stem, "dosis": {c: float(st["morphs"].get(c, baseline_doses[c])) for c in controls},
                          "prediccion": pred, "medido": {k: hm["widths_by_key"].get(k) for k in OUTPUTS}})
    hold_stats = {}
    for k in OUTPUTS:
        pairs = [(h["medido"][k], h["prediccion"][k]) for h in hold_rows if h["medido"].get(k) is not None]
        y = np.asarray([a for a, _ in pairs], float); p = np.asarray([b for _, b in pairs], float)
        hold_stats[k] = {"rmse": rmse(y, p), "mae": float(np.mean(np.abs(y - p))), "max_abs": float(np.max(np.abs(y - p)))}
    validation = {
        "schema": "trazo.forma.forward_T3_completo_validacion/1",
        "generated_at_utc": now(),
        "status": "VALIDACION_DISPONIBLE_SOLO_LEG_VERIFICADAS",
        "holdouts_existentes": 6,
        "note": "Los seis holdouts combinados variaron sobre todo controles de pierna; no validan la sensibilidad de brazos a sus controles. Sirven como control de generalización parcial y de las tres salidas verificadas.",
        "stats_por_salida": hold_stats,
        "model_sha256": sha(MODEL_PATH),
    }
    atomic_json(VALIDATION_PATH, validation)
    md = ["# Forward completo T3-BODY2 con confianza graduada", "",
          f"Generado {model['generated_at_utc']}. Estado `{model['status']}`.", "",
          "| Salida | Fuente | Confianza modelo | CV RMSE | CV baseline | Skill CV | R² ajuste | RMSE ajuste |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    for k in OUTPUTS:
        o = outputs[k]; a = o["ajuste_ofat"]
        md.append(f"| {k} | {o['fuente']} | {o['confianza_modelo']:.3f} | {('—' if o['cv_rmse'] is None else f'{o[chr(99)+chr(118)+chr(95)+chr(114)+chr(109)+chr(115)+chr(101)]:.6f}')} | {('—' if o['cv_rmse_baseline'] is None else f'{o[chr(99)+chr(118)+chr(95)+chr(114)+chr(109)+chr(115)+chr(101)+chr(95)+chr(98)+chr(97)+chr(115)+chr(101)+chr(108)+chr(105)+chr(110)+chr(101)]:.6f}')} | {('—' if o['skill_cv'] is None else f'{o[chr(115)+chr(107)+chr(105)+chr(108)+chr(108)+chr(95)+chr(99)+chr(118)]:.3f}')} | {a['r2']:.4f} | {a['rmse']:.6f} |")
    md += ["", "Las tres salidas verificadas conservan `J_PARCIAL` y su validación holdout existente. Las cinco restantes son Ridge con regularización elegida por CV; varias quedan casi o totalmente en baseline por falta de señal.", "",
           "Límite: el holdout existente varió controles de pierna, no valida la respuesta de brazos. Esta ampliación no crea evidencia nueva ni valida anatomía/pose3D.", ""]
    (OUT_DIR / "RESUMEN_FORWARD_COMPLETO.md").write_text("\n".join(md), encoding="utf-8")
    print("FORWARD_COMPLETO_OK", json.dumps({"status": model["status"], "outputs": {k: {"confianza": round(o["confianza_modelo"], 4), "etiqueta": o["etiqueta_confianza"], "cv_rmse": o["cv_rmse"], "ajuste": o["ajuste_ofat"]} for k, o in outputs.items()}, "out": rel(MODEL_PATH)}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
