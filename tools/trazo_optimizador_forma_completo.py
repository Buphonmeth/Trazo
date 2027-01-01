#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consumo extremo a extremo de los 64 objetivos ponderados con forward completo.

Usa J_COMPLETO (8 salidas, confianza graduada). Cada salida aporta al optimizador
peso_objetivo_ponderado * confianza_modelo. Las salidas con confianza cero se
mapean y muestran, pero no impulsan cambios; nunca se borran del libro.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
F = V / "forward_R1"
OUT_DIR = F / "forward_parcial_R1"
OBJETIVOS = V / "forma_R1/OBJETIVOS_PONDERADOS.json"
J_PATH = F / "forward_completo_R1/J_COMPLETO.json"
BASE_STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
PROPOSAL = OUT_DIR / "PROPUESTA_DOSIS_COMPLETA.json"
PROPOSAL_STATE = OUT_DIR / "PROPUESTA_ESTADO_COMPLETO.json"
LAMBDA = 0.10
SCHEMA = "trazo.forma.consumo_y_optimizador_completo/1"
STATE_ORDER = ["observado", "inferido_por_simetria_contralateral", "inferido_estandar_proporcional"]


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


def counts(items):
    return {
        "n": len(items),
        "observado_directo": sum(o["state"] == "observado" for o in items),
        "inferido_por_simetria_contralateral": sum(o["state"] == "inferido_por_simetria_contralateral" for o in items),
        "inferido_estandar_proporcional": sum(o["state"] == "inferido_estandar_proporcional" for o in items),
        "inferidos_total": sum(o["state"] != "observado" for o in items),
        "suma_pesos": round(sum(float(o["weight"]) for o in items), 6),
    }


def predict(model, x, controls, baseline_doses):
    out = {}
    for k, o in model["salidas"].items():
        y = float(o["baseline_observado"])
        for c, xj in zip(controls, x):
            y += float(o["J"].get(c, 0.0)) * (float(xj) - float(baseline_doses[c]))
        y += float(o.get("sesgo_medio_ofat", 0.0))
        out[k] = y
    return out


def main():
    obs_doc = json.loads(OBJETIVOS.read_text(encoding="utf-8"))
    observations = obs_doc["observations"]
    model = json.loads(J_PATH.read_text(encoding="utf-8"))
    base_state = json.loads(BASE_STATE.read_text(encoding="utf-8"))
    outputs = model["salidas"]
    controls = list(model["predictores"])
    if "dosis_baseline_modelo" not in model:
        raise RuntimeError("J_COMPLETO no declara dosis_baseline_modelo; regenerar el forward antes de optimizar")
    baseline_doses = {k: float(v) for k, v in model["dosis_baseline_modelo"].items()}
    current_doses = {k: float(v) for k, v in base_state["morphs"].items()}
    x0 = np.asarray([baseline_doses[c] for c in controls], float)
    x_current = np.asarray([current_doses[c] for c in controls], float)
    supported = set(outputs)
    keys = []
    for o in observations:
        k = f"{o['part']}:{o['side']}"
        if k not in keys:
            keys.append(k)

    aggregates = {}
    for k in keys:
        rr = [o for o in observations if f"{o['part']}:{o['side']}" == k]
        ws = sum(float(o["weight"]) for o in rr)
        mu = sum(float(o["weight"]) * float(o["target_normalized"]) for o in rr) / ws
        var = sum(float(o["weight"]) * (float(o["target_normalized"]) - mu) ** 2 for o in rr) / ws
        conf = float(outputs[k]["confianza_modelo"]) if k in outputs else 0.0
        aggregates[k] = {
            "key": k, "n": len(rr), "suma_pesos": ws,
            "peso_evidencia_objetivo": ws / 8.0,
            "confianza_modelo": conf,
            "peso_efectivo_optimizador": (ws / 8.0) * conf,
            "target_ponderado": mu,
            "desviacion_ponderada": float(np.sqrt(max(0.0, var))),
            "min_target": float(min(float(o["target_normalized"]) for o in rr)),
            "max_target": float(max(float(o["target_normalized"]) for o in rr)),
            "conteo_por_estado": {st: sum(1 for o in rr if o["state"] == st) for st in STATE_ORDER},
            "inferidos_incluidos": sum(1 for o in rr if o["state"] != "observado"),
        }
    output_keys = list(outputs.keys())
    targets = np.asarray([aggregates[k]["target_ponderado"] for k in output_keys], float)
    weights_eff = np.asarray([aggregates[k]["peso_efectivo_optimizador"] for k in output_keys], float)

    used_items = [o for o in observations if f"{o['part']}:{o['side']}" in supported]
    pending_items = [o for o in observations if f"{o['part']}:{o['side']}" not in supported]
    positive_ids = {k for k in output_keys if weights_eff[output_keys.index(k)] > 0}
    positive_items = [o for o in observations if f"{o['part']}:{o['side']}" in positive_ids]
    zero_weight_items = [o for o in observations if f"{o['part']}:{o['side']}" in supported and f"{o['part']}:{o['side']}" not in positive_ids]
    ledger = {
        "total": counts(observations),
        "conectados_a_forward": counts(used_items),
        "con_peso_efectivo_positivo": counts(positive_items),
        "con_confianza_modelo_cero": counts(zero_weight_items),
        "pendientes_por_falta_de_forward": counts(pending_items),
        "salidas_conectadas": output_keys,
        "salidas_con_peso_positivo": [k for k in output_keys if k in positive_ids],
        "salidas_con_confianza_modelo_cero": [k for k in output_keys if k not in positive_ids],
        "inferidos_conectados_ids": [o["id"] for o in used_items if o["state"] != "observado"],
        "inferidos_con_peso_positivo_ids": [o["id"] for o in positive_items if o["state"] != "observado"],
        "inferidos_con_peso_cero_ids": [o["id"] for o in zero_weight_items if o["state"] != "observado"],
    }

    pred0 = predict(model, x0, controls, baseline_doses)
    y0 = np.asarray([pred0[k] for k in output_keys], float)

    def objective(x):
        pred = predict(model, x, controls, baseline_doses)
        y = np.asarray([pred[k] for k in output_keys], float)
        return np.r_[np.sqrt(weights_eff) * (y - targets), np.sqrt(LAMBDA) * (x - x0)]

    opt = least_squares(objective, x0, bounds=(np.zeros(len(controls)), np.ones(len(controls))),
                        method="trf", xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=10000)
    x1 = np.asarray(opt.x, float)
    pred1 = predict(model, x1, controls, baseline_doses)
    y1 = np.asarray([pred1[k] for k in output_keys], float)
    loss_before = float(np.sum(weights_eff * (y0 - targets) ** 2))
    loss_after = float(np.sum(weights_eff * (y1 - targets) ** 2))
    reg_after = float(LAMBDA * np.sum((x1 - x0) ** 2))
    output_summary = {}
    for i, k in enumerate(output_keys):
        a = aggregates[k]
        output_summary[k] = {
            "target_ponderado": a["target_ponderado"],
            "desviacion_ponderada": a["desviacion_ponderada"],
            "conteo_por_estado": a["conteo_por_estado"],
            "inferidos_incluidos": a["inferidos_incluidos"],
            "peso_evidencia_objetivo": a["peso_evidencia_objetivo"],
            "confianza_modelo": a["confianza_modelo"],
            "peso_efectivo_optimizador": a["peso_efectivo_optimizador"],
            "prediccion_compensada_actual": float(y0[i]),
            "residuo_actual": float(y0[i] - targets[i]),
            "prediccion_compensada_propuesta": float(y1[i]),
            "residuo_propuesta": float(y1[i] - targets[i]),
        }
    all64 = len(observations)
    proposal = {
        "schema": SCHEMA,
        "generated_at_utc": now(),
        "status": "PROPUESTA_EXPLORATORIA_COMPLETA_NO_APLICADA",
        "pipeline": ["OBJETIVOS_PONDERADOS(64)", "agregado_ponderado_por_salida", "J_COMPLETO(8 salidas)",
                     "prediccion_compensada", "optimizador_regularizado", "propuesta_dosis_borrador"],
        "ledger": ledger,
        "agregado_todos_los_objetivos": aggregates,
        "salidas": output_summary,
        "optimizador": {
            "metodo": "scipy.optimize.least_squares trust-region reflective con límites [0,1]",
            "perdida": "Σ_salidas (peso_evidencia_objetivo*confianza_modelo)*(prediccion - target_ponderado)^2 + 0.10*Σ((dosis-baseline)^2)",
            "lambda_ridge": LAMBDA,
            "controles": controls,
            "anclaje_modelo": "dosis_baseline_modelo de J_COMPLETO (base de entrenamiento); el estado editable actual no se usa como baseline de predicción",
            "dosis_modelo_canonica": {c: float(v) for c, v in zip(controls, x0)},
            "dosis_estado_editable_actual": {c: float(v) for c, v in zip(controls, x_current)},
            "dosis_baseline": {c: float(v) for c, v in zip(controls, x0)},
            "dosis_propuesta": {c: float(v) for c, v in zip(controls, x1)},
            "delta_dosis": {c: float(v) for c, v in zip(controls, x1 - x0)},
            "delta_desde_estado_actual": {c: float(v) for c, v in zip(controls, x1 - x_current)},
            "reemplaza_estado_actual": True,
            "exito_numerico": bool(opt.success), "mensaje": str(opt.message), "nfev": int(opt.nfev),
            "controles_en_limite": [c for c, v in zip(controls, x1) if v <= 1e-8 or v >= 1 - 1e-8],
        },
        "perdidas": {"datos_antes": loss_before, "datos_despues": loss_after,
                     "mejora_datos_pct": (100.0 * (loss_before - loss_after) / loss_before) if loss_before > 0 else None,
                     "regularizacion_despues": reg_after, "total_despues": loss_after + reg_after},
        "inputs": {"objetivos": rel(OBJETIVOS), "objetivos_sha256": sha(OBJETIVOS),
                   "j_completo": rel(J_PATH), "j_completo_sha256": sha(J_PATH),
                   "estado_editable_actual": rel(BASE_STATE), "estado_editable_actual_sha256": sha(BASE_STATE),
                   "protocolo_sha256": model.get("inputs", {}).get("protocol_sha256", "")},
        "no_aplicado": True,
        "limits": [
            "Los objetivos son promedios ponderados de 8 poses heterogéneas; no hay normalización de pose ni equivalencia3D.",
            "El forward completo gradúa confianza: sólo tres salidas tienen validación directa; brazos y pierna derecha tienen confianza mínima o cero.",
            "64/64 objetivos están conectados a alguna predicción; 8 de lower_arm:right tienen peso efectivo cero por confianza cero y no impulsan dosis.",
            "La propuesta es exploratoria, regularizada y no aplicada; no usar como candidato aprobado. T3 NO APROBADO; measurement_fit=false; R7 0/368233.",
        ],
    }
    atomic_json(PROPOSAL, proposal)
    prop_state = copy.deepcopy(base_state)
    prop_state["mode"] = "personalizado"
    prop_state["applied_to_mesh"] = False
    prop_state["saved_at_utc"] = now()
    prop_state["note"] = "BORRADOR DE PROPUESTA del optimizador completo; NO aplicado a malla. Controla confianza graduada y pesos efectivos."
    for c, v in zip(controls, x1):
        prop_state["morphs"][c] = float(v)
    prop_state["proposal"] = {"schema": SCHEMA, "source": rel(PROPOSAL), "proposal_sha256": sha(PROPOSAL), "applied_to_mesh": False}
    atomic_json(PROPOSAL_STATE, prop_state)
    md = ["# Propuesta exploratoria desde forward completo (8 salidas)", "",
          f"Generado {proposal['generated_at_utc']}. `{proposal['status']}`.", "",
          f"Objetivos conectados: {ledger['conectados_a_forward']['n']}/64; con peso efectivo >0: {ledger['con_peso_efectivo_positivo']['n']}/64 "
          f"({ledger['con_peso_efectivo_positivo']['observado_directo']} directos + {ledger['con_peso_efectivo_positivo']['inferidos_total']} inferidos); "
          f"confianza cero: {ledger['con_confianza_modelo_cero']['n']}; pendientes sin forward: {ledger['pendientes_por_falta_de_forward']['n']}.", "",
          "## Salidas conectadas", "", "| Salida | Confianza | Peso efectivo | Target | Pred. antes | Pred. después | Res. después |", "|---|---:|---:|---:|---:|---:|---:|"]
    for k in output_keys:
        s = output_summary[k]
        md.append(f"| {k} | {s['confianza_modelo']:.3f} | {s['peso_efectivo_optimizador']:.4f} | {s['target_ponderado']:.6f} | {s['prediccion_compensada_actual']:.6f} | {s['prediccion_compensada_propuesta']:.6f} | {s['residuo_propuesta']:+.6f} |")
    md += ["", "## Dosis propuestas (borrador no aplicado)", "", "| Control | Baseline | Propuesta | Δ |", "|---|---:|---:|---:|"]
    for c in controls:
        md.append(f"| {c} | {baseline_doses[c]:.6f} | {proposal['optimizador']['dosis_propuesta'][c]:.6f} | {proposal['optimizador']['delta_dosis'][c]:+.6f} |")
    md += ["", f"Pérdida de datos {loss_before:.8f} → {loss_after:.8f} ({proposal['perdidas']['mejora_datos_pct']:.2f}% de reducción relativa); regularización {reg_after:.8f}.", "",
           "Límite: el forward completo incluye salidas de confianza mínima/cero; los pesos efectivos evitan que dirijan la dosis. No es un candidato validado ni se aplica automáticamente.", ""]
    (OUT_DIR / "RESUMEN_PROPUESTA_COMPLETA.md").write_text("\n".join(md), encoding="utf-8")
    print("OPTIMIZADOR_COMPLETO_OK", json.dumps({
        "status": proposal["status"], "ledger": {k: ledger[k] for k in ("total", "conectados_a_forward", "con_peso_efectivo_positivo", "con_confianza_modelo_cero", "pendientes_por_falta_de_forward")},
        "dosis_propuesta": proposal["optimizador"]["dosis_propuesta"], "perdidas": proposal["perdidas"]}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
