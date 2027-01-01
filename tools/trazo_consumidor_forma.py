#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Objetivos ponderados para el solver de forma y progreso utilizable.

No invierte todavía morphs. Deja la función de pérdida que el solver debe consumir
cuando exista el forward de medidas y publica el éxito útil de completitud, que
incluye los valores inferidos trazables con menor confianza.
"""
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
SRC = V / "simetria_R1/MEDIDAS_SIMETRIA.json"
OUT = V / "forma_R1/OBJETIVOS_PONDERADOS.json"
PROGRESS = V / "forma_R1/PROGRESO_UTIL_FORMA.json"
WEIGHTS = {
    "observado_directo": 1.0,
    "inferido_por_simetria_contralateral": 0.35,
    "inferido_estandar_proporcional": 0.15,
}
STATE_LABELS = {
    "observado": "observado_directo",
    "inferido_por_simetria_contralateral": "inferido_por_simetria_contralateral",
    "inferido_estandar_proporcional": "inferido_estandar_proporcional",
}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def useful_progress(observations, total_expected=None):
    """Nivel de éxito útil: completitud utilizable, no precisión ni validación.

    - éxito útil: objetivos con valor finito y peso >0, incluidas inferencias trazables.
    - observado directo: sólo objetivos con state == observado.
    - confianza ponderada: Σweights / nº total de objetivos ×100.
    """
    total = int(total_expected) if total_expected is not None else len(observations)
    usable = []
    for o in observations:
        try:
            v = float(o.get("target_normalized"))
            w = float(o.get("weight"))
        except (TypeError, ValueError):
            continue
        if math.isfinite(v) and math.isfinite(w) and w > 0 and len(usable) < total:
            usable.append(o)
    weights = [float(o["weight"]) for o in usable]
    weight_sum = sum(weights)
    direct = [o for o in usable if o.get("state") == "observado"]
    n_direct = len(direct)
    by_state = {}
    for state, label in STATE_LABELS.items():
        items = [o for o in usable if o.get("state") == state]
        weights_state = [float(o.get("weight", 0)) for o in items]
        by_state[label] = {
            "n": len(items),
            "peso_unitario": WEIGHTS.get(label),
            "peso_total": round(sum(weights_state), 6),
            "pct_objetivos": round(100.0 * len(items) / total, 6) if total else 0.0,
            "aporta_a_exito_util": len(items),
            "aporta_a_confianza_ponderada_pp": round(100.0 * sum(weights_state) / total, 6) if total else 0.0,
        }
    inferred_states = ("inferido_por_simetria_contralateral", "inferido_estandar_proporcional")
    n_inferred = sum(by_state[s]["n"] for s in inferred_states)
    exito = 100.0 * len(usable) / total if total else 0.0
    direct_pct = 100.0 * n_direct / total if total else 0.0
    conf = 100.0 * weight_sum / total if total else 0.0
    if total and len(usable) == total:
        status = "COBERTURA_UTIL_COMPLETA_CON_INFERENCIAS_TRAZABLES" if n_inferred else "COBERTURA_UTIL_COMPLETA_SIN_INFERENCIAS"
    else:
        status = "COBERTURA_UTIL_PARCIAL"
    return {
        "schema": "trazo.forma.progreso_util/1",
        "created_at_utc": _now(),
        "status": status,
        "definicion": "éxito útil = porcentaje de objetivos con valor finito y peso>0; incluye inferencias trazables. Mide completitud utilizable, no precisión, exactitud ni aprobación.",
        "exito_util_pct": round(exito, 6),
        "cobertura_observado_directo_pct": round(direct_pct, 6),
        "confianza_ponderada_pct": round(conf, 6),
        "n_total": total,
        "n_usables": len(usable),
        "n_sin_valor_utilizable": max(0, total - len(usable)),
        "n_observado_directo": n_direct,
        "n_inferidos": n_inferred,
        "n_inferido_por_simetria_contralateral": by_state["inferido_por_simetria_contralateral"]["n"],
        "n_inferido_estandar_proporcional": by_state["inferido_estandar_proporcional"]["n"],
        "peso_total": round(weight_sum, 6),
        "peso_maximo_posible": float(total),
        "aporte_inferido_a_exito_util_pp": round(exito - direct_pct, 6),
        "incremento_confianza_sobre_observado_pp": round(conf - direct_pct, 6),
        "por_estado": by_state,
        "weights": WEIGHTS,
        "limits": [
            "El éxito útil mide completitud de objetivos ponderados; no es precisión anatómica ni probabilidad de acierto.",
            "La confianza ponderada usa pesos heurísticos 1,0 / 0,35 / 0,15; no es porcentaje de acierto ni validación.",
            "Los inferidos siguen etiquetados por procedencia y no son observación directa.",
            "No desbloquea measurement_fit ni R1–R6/R7; T3 sigue NO APROBADO.",
        ],
    }


def build():
    src = json.loads(SRC.read_text(encoding="utf-8"))
    obs = []
    n_planned = 0
    for pose in src["poses"]:
        for part, pair in pose["pairs"].items():
            for side in ("left", "right"):
                n_planned += 1
                val = pair.get(side)
                st = pair.get(side + "_state")
                if val is None:
                    continue
                if st == "observado":
                    w = WEIGHTS["observado_directo"]
                elif st == "inferido_por_simetria_contralateral":
                    w = WEIGHTS["inferido_por_simetria_contralateral"]
                elif st == "inferido_estandar_proporcional":
                    w = WEIGHTS["inferido_estandar_proporcional"]
                else:
                    continue
                obs.append({
                    "id": f"{pose['pose_id']}:{part}:{side}",
                    "pose_id": pose["pose_id"], "part": part, "side": side,
                    "target_normalized": val, "state": st, "weight": w,
                    "uncertainty_rel": round(1.0 / math.sqrt(w) - 1.0, 4),
                    "classification": pair.get("classification"),
                })
    counts = {
        "total": len(obs),
        "observado_directo": sum(o["state"] == "observado" for o in obs),
        "simetria": sum(o["state"] == "inferido_por_simetria_contralateral" for o in obs),
        "proporcional": sum(o["state"] == "inferido_estandar_proporcional" for o in obs),
    }
    progress = useful_progress(obs, total_expected=n_planned)
    now = _now()
    out = {
        "schema": "trazo.forma.objetivos_ponderados/1",
        "created_at_utc": now,
        "source": str(SRC.relative_to(ROOT)).replace("\\", "/"),
        "weights": WEIGHTS,
        "principle": "Los dos lados observados se conservan por separado; la asimetría robusta no se promedia. Un valor inferido por simetría pesa 0.35 y uno proporcional 0.15 frente a observado directo 1.0. Para éxito útil, toda inferencia trazable cuenta como cobertura con menor confianza.",
        "observations": obs,
        "counts": counts,
        "n_objetivos_previstos": n_planned,
        "progress_file": str(PROGRESS.relative_to(ROOT)).replace("\\", "/"),
        "progress": {k: progress[k] for k in ("status", "exito_util_pct", "cobertura_observado_directo_pct", "confianza_ponderada_pct")},
        "limits": [
            "Objetivos y pesos listos para el solver; falta el forward de medidas para estimar dosis de morphs.",
            "No es validación de forma ni medición directa de los lados inferidos.",
            "El éxito útil incluye inferencias trazables y mide completitud, no precisión ni exactitud anatómica.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    progress["source"] = str(SRC.relative_to(ROOT)).replace("\\", "/")
    progress["source_sha256"] = __import__("hashlib").sha256(SRC.read_bytes()).hexdigest()
    progress["generated_at_utc"] = now
    PROGRESS.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def weighted_loss(observations, predicted):
    """predicted: id→valor normalizado predicho por el forward del candidato."""
    return sum(o["weight"] * (float(predicted[o["id"]]) - o["target_normalized"]) ** 2 for o in observations if o["id"] in predicted)


if __name__ == "__main__":
    o = build()
    p = o["progress"]
    print("OBJETIVOS_FORMA_OK", json.dumps({"counts": o["counts"], "progress": p}, ensure_ascii=True))
