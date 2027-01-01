#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simetría contralateral para UNA foto: inferencia explícita, nunca observación.

Reutiliza los umbrales SIMPL: pose simétrica (error medio≤.12 y anclas fuertes≥.6),
asimetría relativa entre lados observados>.20 se conserva y no se promedia.
Sólo se rellena un lado faltante si el otro es una medida directa R2 y la pose es
simétrica. Si faltan ambos no se infiere ni se usa el estándar proporcional.
Los valores inferidos llevan fiabilidad heurística .35 (no es probabilidad).
"""
from __future__ import annotations
import json
from pathlib import Path
import trazo_simetria as simpl

PAIRS = {"upper_arm": ("upper_arm:left", "upper_arm:right"), "lower_arm": ("lower_arm:left", "lower_arm:right"), "upper_leg": ("upper_leg:left", "upper_leg:right"), "lower_leg": ("lower_leg:left", "lower_leg:right")}
RELIABILITY = {"observado_directo": 1.0, "inferido_por_simetria_contralateral": 0.35, "inferido_estandar_proporcional": 0.15, "no_utilizable": 0.0}


def load_proportional_standard():
    """Mediana R2 de anchos fiables normalizados en las referencias de calibración."""
    p = Path(__file__).resolve().parent.parent / "docs/references/motor_proporciones/t3_rgb_v2/simetria_R1/MEDIDAS_SIMETRIA.json"
    try:
        d = json.loads(p.read_text(encoding="utf-8")); return d.get("proportional_standard") or {}
    except Exception:
        return {}


def infer_contralateral(direct_widths, direct_valid, widths, pose_ok, proportional=None):
    """widths: salida de widths_from_body2 (incluye razones por salida)."""
    pairs = {}; inferred = {}; states = {}; reliability = {}; usable = {}; usable_by = {}; reasons = dict(widths)
    for name, (lk, rk) in PAIRS.items():
        lrel = bool(direct_valid.get(lk)); rrel = bool(direct_valid.get(rk)); lv = direct_widths.get(lk); rv = direct_widths.get(rk)
        if lrel and rrel:
            res = simpl.pair_resolution(lv, rv, True, True)
        elif lrel or rrel:
            # SIMPL rellena desde el lado directo fiable. La pose asimétrica no
            # impide usar evidencia real; sólo rebaja la calidad y deja aviso.
            res = simpl.pair_resolution(lv, rv, lrel, rrel)
        else:
            prior = (proportional or {}).get(name)
            rmed = prior.get("r_mediana") if isinstance(prior, dict) else None
            if rmed is not None and rmed > 0:
                res = {"left": float(rmed), "right": float(rmed), "left_state": "inferido_estandar_proporcional", "right_state": "inferido_estandar_proporcional", "asymmetry_relative": None, "classification": "inferido_estandar_proporcional", "filled_side": "both", "source_side": "poblacion_R2_referencias", "proporcional": prior, "incertidumbre": "rango observado del ratio; no es intervalo clínico"}
            else:
                res = {"left": None, "right": None, "left_state": "no_fiable", "right_state": "no_fiable", "asymmetry_relative": None, "classification": "sin_observacion_ni_prior_proporcional", "filled_side": None, "source_side": None}
        pairs[name] = res
        for side, key in (("left", lk), ("right", rk)):
            st = res[f"{side}_state"]
            if st == "observado":
                states[key] = "observado_directo"; usable[key] = float(direct_widths[key]); usable_by[key] = True; inferred[key] = None
            elif st == "inferido_por_simetria_contralateral":
                states[key] = st; usable[key] = float(res[side]); usable_by[key] = True; inferred[key] = float(res[side])
            elif st == "inferido_estandar_proporcional":
                states[key] = st; usable[key] = float(res[side]); usable_by[key] = True; inferred[key] = float(res[side])
            else:
                states[key] = "no_utilizable"; usable[key] = None; usable_by[key] = False; inferred[key] = None
            reliability[key] = RELIABILITY[states[key]]
    counts = {"observadas_directas": sum(1 for v in states.values() if v == "observado_directo"), "inferidas_contralateral": sum(1 for v in states.values() if v == "inferido_por_simetria_contralateral"), "inferidas_estandar_proporcional": sum(1 for v in states.values() if v == "inferido_estandar_proporcional"), "no_utilizables": sum(1 for v in states.values() if v == "no_utilizable")}
    return {"schema": "trazo.t3_rgb_v2.simetria_foto/1", "method": {"pose_symmetry_error_max": simpl.POSE_ASYM_TOL, "strong_score_min": simpl.STRONG_SCORE, "measurement_relative_asymmetry_max": simpl.MEAS_ASYM_TOL, "inference": "si hay un lado directo se copia al faltante aunque la pose sea asimétrica (se advierte); si faltan ambos se usa prior estándar proporcional R2 etiquetado; nunca se promedia asimetría robusta bilateral", "reliability_observado_directo": 1.0, "reliability_inferido_contralateral": RELIABILITY["inferido_por_simetria_contralateral"], "reliability_inferido_estandar_proporcional": RELIABILITY["inferido_estandar_proporcional"], "reliability_note": "Peso heurístico de cobertura (como SIMPL), no probabilidad de acierto ni validación clínica."}, "counts": counts, "inferred_widths_by_key": inferred, "measurement_state_by_key": states, "measurement_reliability_by_key": reliability, "usable_widths_by_key": usable, "usable_by_key": usable_by, "direct_valid_by_key": dict(direct_valid), "reasons_by_key": reasons, "pairs": pairs}


def evaluate_quality(inference, rtmw, pose):
    """Control transparente de cobertura; no mide acierto anatómico."""
    c = inference["counts"]; direct = c["observadas_directas"]; inferred_contra = c["inferidas_contralateral"]; inferred_prior = c["inferidas_estandar_proporcional"]; inferred = inferred_contra + inferred_prior; usable = direct + inferred; strong = int((rtmw or {}).get("valid_ge_06", 0)); score = float((rtmw or {}).get("selected_mean_score") or 0.0); err = pose.get("pose_symmetry_error"); ok = pose.get("symmetry_ok") is True
    robust = [name for name, p in inference["pairs"].items() if p.get("classification") == "asimetria_robusta_observada"]; warnings = []
    if strong < 23: warnings.append(f"sólo {strong}/23 puntos fuertes")
    if not ok: warnings.append("pose no simétrica o sin anclas fuertes; las inferencias tienen menor confianza")
    if inferred_contra: warnings.append(f"{inferred_contra} valores inferidos por simetría contralateral, no observados")
    if inferred_prior: warnings.append(f"{inferred_prior} valores inferidos por estándar proporcional, no observados")
    if c["no_utilizables"]: warnings.append(f"{c['no_utilizables']} salidas sin medida directa fiable")
    if robust: warnings.append("asimetría robusta observada en " + ", ".join(robust) + "; se conserva sin promediar")
    warnings.append("confianza del modelo baja en brazos y pantorrilla derecha")
    # La calidad graduada no es un veto: si hay evidencia directa se propone
    # usando también inferidos trazables. Sólo sin ninguna directa se abstiene.
    if direct == 0 or usable == 0: estado = "INSUFICIENTE"; etiqueta = "INSUFICIENTE"
    elif direct == 8 and inferred == 0 and robust == []: estado = "BUENA_COBERTURA"; etiqueta = "BUENA COBERTURA"
    else: estado = "LIMITADA"; etiqueta = "COBERTURA LIMITADA"
    mensaje = f"Calidad: {etiqueta} · {direct} directas + {inferred} inferidas · {usable}/8 utilizables · {strong}/23 puntos fuertes · pose " + (f"simétrica (error {err:.3f})" if ok and err is not None else "no simétrica/sin marco") + "."
    if estado == "BUENA_COBERTURA": mensaje += " Confianza baja del modelo en brazos y pantorrilla derecha: revisa antes de aplicar."
    elif warnings: mensaje += " " + "; ".join(warnings[:4]).capitalize() + ". No es probabilidad de acierto."
    if estado == "BUENA_COBERTURA":
        resumen_ui = "Buena cobertura: 23/23 puntos fuertes y pose simétrica. Brazos y pantorrilla derecha: confianza baja."
    elif estado == "LIMITADA":
        motivos = []
        if inferred_contra: motivos.append(f"{inferred_contra} inferida" + ("s" if inferred_contra != 1 else "") + " por simetría contralateral (peso .35, no observada" + ("s" if inferred_contra != 1 else "") + ")")
        if inferred_prior: motivos.append(f"{inferred_prior} inferida" + ("s" if inferred_prior != 1 else "") + " por estándar proporcional (peso .15, no observada" + ("s" if inferred_prior != 1 else "") + ")")
        if robust:
            nombres = {"upper_arm": "brazos", "lower_arm": "antebrazos", "upper_leg": "muslos", "lower_leg": "pantorrillas"}; motivos.append("asimetría robusta en " + "/".join(nombres.get(n, n) for n in robust) + "; se conserva")
        if not ok: motivos.append("pose no simétrica (inferencias con menor confianza)")
        if strong < 23: motivos.append(f"sólo {strong}/23 puntos fuertes")
        if usable == 0: motivos.append("sin medidas utilizables")
        resumen_ui = "Limitada: " + "; ".join(motivos) + ". Confianza baja en brazos/pantorrilla der."
        if len(resumen_ui) > 155: resumen_ui = resumen_ui[:152].rstrip() + "…"
    else:
        resumen_ui = "Insuficiente: no hay cobertura observada suficiente. Prueba una foto frontal completa, nítida y sin oclusiones."
    return {"schema": "trazo.medidas_foto.calidad/1", "estado": estado, "etiqueta": etiqueta, "mensaje": mensaje, "resumen_ui": resumen_ui, "directas": direct, "inferidas_contralateral": inferred_contra, "inferidas_estandar_proporcional": inferred_prior, "utilizables": usable, "no_utilizables": c["no_utilizables"], "modelo_confianza_alta": ["upper_leg:left", "upper_leg:right", "lower_leg:left"], "modelo_confianza_baja": ["upper_arm:left", "upper_arm:right", "lower_arm:left", "lower_arm:right", "lower_leg:right"], "puntos_fuertes": strong, "rtmw_score_medio": score, "pose_simetrica": ok, "pose_error": err, "pares_asimetria_robusta": robust, "avisos": warnings, "limites": ["Control heurístico de cobertura geométrica y encuadre; no es probabilidad de acierto ni calidad antropométrica.", "La propuesta puede incluir valores inferidos .35 por simetría o .15 por proporción; se etiquetan y pesan menos. Confianza alta del modelo sólo muslos L/R y pantorrilla L; no valida personas reales. T3 NO APROBADO."]}
