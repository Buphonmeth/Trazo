#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Traduce anchos normalizados medidos a dosis acotadas de sliders T3.

No es un estimador antropométrico nuevo ni reentrena el forward. Usa J_COMPLETO
tal como existe: ocho salidas de ancho BODY2 normalizado por sqrt(área torso),
con confianza graduada. La inversión es regularizada y exploratoria.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from trazo_politica_bilateral import symmetrize_targets, assert_symmetric_targets, POLICY as BILATERAL_POLICY
from scipy.optimize import least_squares

if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
MODEL = V / "forward_R2/forward_completo_R2/J_COMPLETO_R2.json"
STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
APPLY_STATE = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
DISPATCH = ROOT / "tools/trazo_laboratorio_acciones.py"
OUT_DIR = V / "medidas_R1"
DEFAULT_OUT = OUT_DIR / "TRADUCCION_MEDIDAS.json"
LAST_APPLY = OUT_DIR / "ULTIMA_APLICACION_MEDIDAS.json"
SCHEMA_INPUT = "trazo.medidas_para_modelo/1"
SCHEMA_OUT = "trazo.forma.medidas_a_modelo/1"
LAMBDA_DEFAULT = 0.10
SNAP_EPS = 1e-4
CALIB_PLENITUD = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1/CALIBRACION_PLENITUD_LATERAL_AUTO_V1.json"
KEY_PLENITUD = "trazo_mama_plenitud_lateral_v1"
STATUS_OK = "PROPUESTA_DESDE_MEDIDAS_NO_APLICADA"
STATUS_NO_SIGNAL = "SIN_SENAL_SUFICIENTE_NO_APLICADA"
STATUS_APPLIED = "PROPUESTA_MEDIDAS_APLICADA_Y_RENDERIZADA_NO_APROBADA"

OUTPUTS = {
    "upper_arm:left": "Brazo superior izquierdo · ancho / √área torso",
    "upper_arm:right": "Brazo superior derecho · ancho / √área torso",
    "lower_arm:left": "Antebrazo izquierdo · ancho / √área torso",
    "lower_arm:right": "Antebrazo derecho · ancho / √área torso",
    "upper_leg:left": "Muslo izquierdo · ancho / √área torso",
    "upper_leg:right": "Muslo derecho · ancho / √área torso",
    "lower_leg:left": "Pantorrilla izquierda · ancho / √área torso",
    "lower_leg:right": "Pantorrilla derecha · ancho / √área torso",
    "bust_width": "Busto · ancho frontal de silueta / √área torso",
}
ALIASES = {
    "brazo_superior_izquierdo": "upper_arm:left", "brazo_superior_derecho": "upper_arm:right",
    "antebrazo_izquierdo": "lower_arm:left", "antebrazo_derecho": "lower_arm:right",
    "muslo_izquierdo": "upper_leg:left", "muslo_derecho": "upper_leg:right",
    "pantorrilla_izquierda": "lower_leg:left", "pantorrilla_derecha": "lower_leg:right",
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p)


def atomic_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load_model():
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    controls = list(model["predictores"])
    baseline = {k: float(v) for k, v in model["dosis_baseline_modelo"].items()}
    if set(controls) != set(baseline):
        raise RuntimeError("J_COMPLETO predictores y dosis_baseline_modelo no coinciden")
    # Canal mamario propio: entrenado sólo contra los cuatro controles de busto.
    senos = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos/J_SENOS.json"
    if senos.exists():
        sd = json.loads(senos.read_text(encoding="utf-8"))["modelo"]
        jb = sd["J"]
        model["salidas"]["bust_width"] = {"baseline_observado": float(sd["baseline_observado"]), "J": {c: (float(jb[c]) if c in jb else 0.0) for c in controls}, "sesgo_medio_ofat": float(sd["sesgo_medio_ofat"]), "confianza_modelo": float(sd["confianza_modelo"]), "etiqueta_confianza": "CANAL_MAMARIO_ANCHO_FRONTAL_CV", "canal": "bust_width_solo_controles_mamarios", "artefacto": str(senos.relative_to(ROOT)).replace("\\", "/"), "artefacto_sha256": sha(senos)}
    # Apoyo EXPLORATORIO opcional para salidas cuyo J evaluado quedó en cero.
    # El modelo principal y su confianza no se modifican. El usuario puede
    # exigir que todos los puntos medidos participen; se marca y se pondera bajo.
    support = MODEL.with_name("APOYO_EXPLORATORIO_FORWARD_R2.json")
    if support.exists():
        alt = json.loads(support.read_text(encoding="utf-8"))
        for key, out in model["salidas"].items():
            a = (alt.get("salidas") or {}).get(key)
            if a and not any(abs(float(v)) > 1e-15 for v in out["J"].values()):
                if set(a["J"]) == set(controls):
                    out["J_exploratorio"] = a["J"]; out["apoyo_exploratorio_sha256"] = sha(support)
                    out["etiqueta_exploratoria"] = "EXPLORATORIA_SIN_SKILL_CV"
    return model, controls, baseline


def predict(model, x, controls, baseline):
    x = np.asarray(x, dtype=float)
    out = {}
    for k, o in model["salidas"].items():
        y = float(o["baseline_observado"])
        J = o.get("J_exploratorio") or o["J"]
        y += sum(float(J.get(c, 0.0)) * (float(v) - baseline[c]) for c, v in zip(controls, x))
        y += float(o.get("sesgo_medio_ofat", 0.0))
        out[k] = y
    return out


def parse_measurements(doc, keys):
    """Devuelve valores usables y su procedencia; no confunde inferido con directo."""
    raw = doc.get("widths_by_key") if isinstance(doc, dict) and "widths_by_key" in doc else (doc.get("medidas") if isinstance(doc, dict) and "medidas" in doc else doc)
    if not isinstance(raw, dict):
        raise ValueError("El archivo debe contener medidas por nombre o widths_by_key BODY2")
    mapped = {}
    for k, v in raw.items():
        kk = ALIASES.get(str(k), str(k))
        if kk in keys:
            mapped[kk] = v
    valid_flags = doc.get("valid_by_key") if isinstance(doc, dict) and isinstance(doc.get("valid_by_key"), dict) else {}
    states = doc.get("measurement_state_by_key") if isinstance(doc, dict) and isinstance(doc.get("measurement_state_by_key"), dict) else {}
    reliabilities = doc.get("measurement_reliability_by_key") if isinstance(doc, dict) and isinstance(doc.get("measurement_reliability_by_key"), dict) else {}
    vals, valid, invalid, provenance, measure_reliability = {}, {}, {}, {}, {}
    for k in keys:
        v = mapped.get(k)
        flag = valid_flags.get(k, True)
        try:
            f = float(v)
            finite = math.isfinite(f) and f > 0
        except Exception:
            f = None; finite = False
        vals[k] = f
        ok = bool(flag) and finite
        valid[k] = ok
        state = str(states.get(k, "observado_directo" if ok else "no_utilizable"))
        try:
            rel = float(reliabilities.get(k, 1.0 if state == "observado_directo" else 0.0))
        except Exception:
            rel = 0.0
        rel = max(0.0, min(1.0, rel))
        provenance[k] = state
        measure_reliability[k] = rel if ok and rel > 0 else 0.0
        if ok and rel <= 0:
            ok = False; valid[k] = False
        if not ok:
            invalid[k] = "ausente" if v is None else ("marcada inválida" if not flag else ("fiabilidad cero para valor inferido" if finite else "valor no positivo/no finito"))
    return vals, valid, invalid, raw, provenance, measure_reliability


def cmd_listar(args):
    model, controls, baseline = load_model()
    rows = []
    for k, o in model["salidas"].items():
        rows.append({"key": k, "medida": OUTPUTS.get(k, k), "unidad": "ancho_px / sqrt(área_torso_px), adimensional", "confianza_modelo": float(o.get("confianza_modelo", 0.0)), "etiqueta_confianza": o.get("etiqueta_confianza", ""), "baseline_predicho": float(o["baseline_observado"]) + float(o.get("sesgo_medio_ofat", 0.0))})
    print("MEDIDAS SOPORTADAS -> SLIDERS T3 (forward existente; no validación anatómica)")
    print("Unidad: ancho normalizado = ancho_medio_px / sqrt(área_torso_px). No son centímetros ni perímetros.")
    for r in rows:
        print(f"  {r['key']:<20} base={r['baseline_predicho']:.6f}  confianza={r['confianza_modelo']:.3f}  {r['etiqueta_confianza']}  · {r['medida']}")
    print("Controles disponibles:", len(controls), "dosis [0,1]")
    if args.json:
        atomic_json(Path(args.json), {"generated_at_utc": now(), "model": rel(MODEL), "model_sha256": sha(MODEL), "unidad": "normalizado_por_sqrt_area_torso", "salidas": rows, "controles": controls, "dosis_baseline_modelo": baseline, "limits": ["Sólo8 anchos2D normalizados; no perímetros3D, no estatura, no grasa/músculo, no forma mamaria/glútea nueva, no jiggle.", "T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233."]})
    return 0


def summarize_proposal(prop):
    lines = ["# Traducción de medidas tomadas → dosis del modelo T3", "",
             f"Generado {prop['generated_at_utc']}. Estado: `{prop['status']}`.", "",
             f"Medidas válidas usadas con peso>0: {prop['resumen']['medidas_validas']} válidas / {prop['resumen']['medidas_con_peso_positivo']} con peso positivo / {prop['resumen']['medidas_invalidas']} ausentes o inválidas.", "",
             "Unidad: ancho normalizado 2D (`ancho_px / sqrt(área_torso_px)`); no centímetros ni perímetro3D.", "",
             "## Ajuste esperado por el forward", "", "| Salida | Medida | Procedencia | Fiabilidad | Confianza modelo | Peso efectivo | Antes | Después | Residuo antes | Residuo después |", "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, s in prop["salidas"].items():
        if s["valida"]:
            lines.append(f"| {k} | {s['medida']:.6f} | {s.get('procedencia_medida','observado_directo')} | {s.get('fiabilidad_medida',1.0):.2f} | {s['confianza_modelo']:.3f} | {s['peso_control']:.3f} | {s['prediccion_antes']:.6f} | {s['prediccion_despues']:.6f} | {s['residuo_antes']:+.6f} | {s['residuo_despues']:+.6f} |")
        else:
            lines.append(f"| {k} | — | {s.get('procedencia_medida','no_utilizable')} | 0 | {s['confianza_modelo']:.3f} | 0 | {s['prediccion_antes']:.6f} | {s['prediccion_despues']:.6f} | — | — |")
    lines += ["", f"Error cuadrático ponderado por confianza: {prop['perdidas']['datos_antes']:.9f} → {prop['perdidas']['datos_despues']:.9f}" + (f" ({prop['perdidas']['mejora_datos_pct']:.2f} % de reducción)." if prop['perdidas']['mejora_datos_pct'] is not None else "."), "",
              "## Dosis de sliders", "", "| Control nativo | Modelo canónico | Estado al traducir | Propuesta | Δ vs canónico |", "|---|---:|---:|---:|---:|"]
    for c in prop["optimizador"]["controles"]:
        o = prop["optimizador"]
        lines.append(f"| {c} | {o['dosis_modelo_canonica'][c]:.6f} | {o['dosis_estado_editable_actual'][c]:.6f} | {o['dosis_propuesta'][c]:.6f} | {o['delta_vs_canonico'][c]:+.6f} |")
    lines += ["", "## Límites", ""] + [f"- {x}" for x in prop["limits"]] + [""]
    return "\n".join(lines)


def cmd_traducir(args):
    model, controls, baseline = load_model()
    keys = list(model["salidas"].keys())
    mp = Path(args.medidas).resolve()
    if not mp.exists():
        print("MEDIDAS_NO_ENCONTRADAS", mp); return 2
    doc = json.loads(mp.read_text(encoding="utf-8"))
    apt = doc.get("aptitud_pose_para_proporciones")
    if apt is None and isinstance(doc.get("perfil_2d_completo"), dict):
        g = doc["perfil_2d_completo"].get("gates") or {}
        if "standing" in g:
            apt = {"apta": bool(g.get("standing") and g.get("pose_frontal")), "reasons": ["perfil_sin_aptitud_explicita"], "resumen_ui": "Pose no apta según el perfil 2D."}
    if isinstance(apt, dict) and apt.get("apta") is False:
        print("MEDIDAS_RECHAZADAS_POSE_NO_APTA", json.dumps({"reasons": apt.get("reasons"), "resumen": apt.get("resumen_ui")}, ensure_ascii=False)); return 5
    vals, valid, invalid, raw, provenance, measure_reliability = parse_measurements(doc, keys)
    provenance_original = dict(provenance); reliability_original = dict(measure_reliability)
    # Simetría bilateral obligatoria: un objetivo por par, nunca dosis L/R independientes.
    vals, valid, provenance, measure_reliability, bilateral = symmetrize_targets(vals, valid, provenance, measure_reliability)
    state = json.loads(STATE.read_text(encoding="utf-8"))
    state_morphs = state.get("morphs") or {}
    x0 = np.asarray([baseline[c] for c in controls], float)
    x_current = np.asarray([float(state_morphs.get(c, baseline[c])) for c in controls], float)
    conf = np.asarray([float(model["salidas"][k].get("confianza_modelo", 0.0)) for k in keys], float)
    EXPLORATORY_FLOOR = 0.05
    alt_keys = {k for k in keys if "J_exploratorio" in model["salidas"][k]}
    wt = np.asarray([max(conf[i] * measure_reliability[k], EXPLORATORY_FLOOR * measure_reliability[k]) if valid[k] and (conf[i] > 0.0 or k in alt_keys) else 0.0 for i, k in enumerate(keys)], float)
    ytarget = np.asarray([vals[k] if valid[k] else np.nan for k in keys], float)
    p0 = predict(model, x0, controls, baseline); v0 = np.array([p0[k] for k in keys], float)
    ridge = float(args.ridge)
    if ridge < 0.0:
        print("RIDGE_INVALIDO", ridge); return 2
    numerical = True; message = "Sin optimización: no hay medidas válidas con confianza positiva."
    nfev = 0
    if float(np.sum(wt)) > 0.0:
        def residual(x):
            p = predict(model, x, controls, baseline); y = np.array([p[k] for k in keys], float)
            mask = wt > 0
            return np.r_[np.sqrt(wt[mask]) * (y[mask] - ytarget[mask]), np.sqrt(ridge) * (x - x0)]
        opt = least_squares(residual, x0, bounds=(np.zeros(len(controls)), np.ones(len(controls))), method="trf", xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=10000)
        x1 = np.asarray(opt.x, float); numerical = bool(opt.success); message = str(opt.message); nfev = int(opt.nfev)
    else:
        x1 = x0.copy()
    x1 = np.clip(x1, 0.0, 1.0)
    # No ensuciar controles no involucrados con ruido numérico mínimo.
    x1 = np.where(np.abs(x1 - x0) < SNAP_EPS, x0, x1)
    p1 = predict(model, x1, controls, baseline); v1 = np.array([p1[k] for k in keys], float)
    def data_loss(v):
        return float(np.sum(wt[valid_array] * (v[valid_array] - ytarget[valid_array]) ** 2))
    valid_array = np.array([valid[k] for k in keys], dtype=bool)
    before, after = data_loss(v0), data_loss(v1)
    summary = {}
    n_positive_valid = int(np.sum((wt > 0) & valid_array))
    for i, k in enumerate(keys):
        summary[k] = {"etiqueta": OUTPUTS.get(k, k), "unidad": "ancho_normalizado_2d", "valida": bool(valid[k]), "motivo_invalida": invalid.get(k), "procedencia_medida": provenance_original[k], "fiabilidad_medida": float(reliability_original[k]), "procedencia_bilateral": provenance[k], "fiabilidad_bilateral_efectiva": float(measure_reliability[k]), "medida": float(vals[k]) if valid[k] else None, "confianza_modelo": float(conf[i]), "peso_control": float(wt[i]), "prediccion_antes": float(v0[i]), "prediccion_despues": float(v1[i]), "residuo_antes": float(v0[i] - ytarget[i]) if valid[k] else None, "residuo_despues": float(v1[i] - ytarget[i]) if valid[k] else None, "prediccion_exploratoria": k in alt_keys, "etiqueta_exploratoria": model["salidas"][k].get("etiqueta_exploratoria", "COEFICIENTES_R2_PRINCIPALES"), "peso_exploratorio_minimo": EXPLORATORY_FLOOR * float(measure_reliability[k]) if k in alt_keys or float(conf[i]) < EXPLORATORY_FLOOR else 0.0}
    changed = [c for c, a, b in zip(controls, x0, x1) if abs(b - a) > SNAP_EPS]
    status = STATUS_OK if (n_positive_valid > 0 and changed) else STATUS_NO_SIGNAL
    n_direct = sum(1 for k in keys if valid[k] and provenance_original[k] == "observado_directo")
    n_inferred_contra = sum(1 for k in keys if valid[k] and provenance_original[k] == "inferido_por_simetria_contralateral")
    n_inferred_prior = sum(1 for k in keys if valid[k] and provenance_original[k] == "inferido_estandar_proporcional")
    prop = {
        "schema": SCHEMA_OUT, "generated_at_utc": now(), "status": status, "no_aplicado": True,
        "entrada": {"path": rel(mp), "sha256": sha(mp), "schema_origen": doc.get("schema") if isinstance(doc, dict) else None, "widths_by_key_present": bool(isinstance(doc, dict) and "widths_by_key" in doc), "medidas_en_archivo": len(raw), "medidas_reconocidas": int(sum(valid.values()))},
        "modelo": {"path": rel(MODEL), "sha256": sha(MODEL), "formula": model.get("formula"), "estado": model.get("status"), "confianza_graduada": True, "modo": "TODOS_LOS_PUNTOS_CON_PISO_EXPLORATORIO", "peso_exploratorio_minimo": EXPLORATORY_FLOOR, "salidas_con_coeficientes_exploratorios": sorted(alt_keys), "advertencia": "Salidas con confianza cero o mínima usan un piso de peso .05 para que participen; los coeficientes alternativos sin skill CV no son validados. Confianza_modelo sigue siendo la evaluada."},
        "unidad": "ancho_medio_px / sqrt(area_torso_px) = adimensional; no cm ni perímetro3D",
        "salidas": summary,
        "simetria_bilateral": bilateral,
        "resumen": {"medidas_validas": int(sum(valid.values())), "medidas_observadas_directas": n_direct, "medidas_inferidas_contralateral": n_inferred_contra, "medidas_inferidas_estandar_proporcional": n_inferred_prior, "medidas_invalidas": len(invalid), "medidas_con_peso_positivo": n_positive_valid, "medidas_con_peso_cero": int(sum(1 for k in keys if valid[k] and wt[keys.index(k)] == 0)), "controles_cambiados": len(changed), "controles_limitados_cambiados": [c for c, a, v in zip(controls, x0, x1) if abs(v - a) > SNAP_EPS and (v <= 1e-8 or v >= 1 - 1e-8)]},
        "optimizador": {"metodo": "scipy.optimize.least_squares trust-region reflective; dosis[0,1]", "lambda_ridge": ridge, "objetivo": "Σ medidas_usables peso_control*(predicción−medida)² + λ*Σ(dosis−baseline_modelo)²; peso=max(confianza_modelo×fiabilidad, piso_exploratorio .05×fiabilidad)", "peso_exploratorio_minimo": EXPLORATORY_FLOOR, "salidas_exploratorias": sorted(alt_keys), "fiabilidad_por_procedencia": {"observado_directo": 1.0, "inferido_por_simetria_contralateral": 0.35, "inferido_estandar_proporcional": 0.15}, "controles": controls, "dosis_modelo_canonica": {c: float(v) for c, v in zip(controls, x0)}, "dosis_estado_editable_actual": {c: float(v) for c, v in zip(controls, x_current)}, "dosis_propuesta": {c: float(v) for c, v in zip(controls, x1)}, "delta_vs_canonico": {c: float(v) for c, v in zip(controls, x1 - x0)}, "delta_vs_estado_actual": {c: float(v) for c, v in zip(controls, x1 - x_current)}, "exito_numerico": numerical, "mensaje": message, "nfev": nfev, "reemplaza_solo_controles_con_forward": True},
        "perdidas": {"datos_antes": before, "datos_despues": after, "mejora_datos_pct": (100.0 * (before - after) / before) if before > 0 else None, "regularizacion_despues": float(ridge * np.sum((x1 - x0) ** 2)), "nota": "Residual del forward en unidades normalizadas; no es error antropométrico ni valida medidas3D."},
        "inputs": {"estado_editable_actual": rel(STATE), "estado_editable_actual_sha256": sha(STATE), "j_completo_sha256": sha(MODEL)},
        "limits": ["Las medidas son anchos normalizados 2D por sqrt(área torso) de BODY2; no son perímetros, grasa/músculo ni verdades3D.", "SIMETRÍA BILATERAL OBLIGATORIA: los cuatro pares reciben objetivo idéntico. Con ambos lados válidos se usa media geométrica y el peso se multiplica por (1−discrepancia relativa); con un solo lado se espeja con fiabilidad .35. Es una política estética conservadora, no una afirmación de que toda persona sea simétrica.", "Un valor inferido por simetría contralateral es una hipótesis (fiabilidad heurística .35), no observación directa ni probabilidad de acierto. Sólo se infiere con pose simétrica y lado opuesto directo; no se promedia asimetría robusta.", "Sólo ocho salidas tienen forward. En modo TODOS_LOS_PUNTOS las salidas de confianza cero o mínima usan un piso exploratorio .05; el antebrazo derecho usa coeficientes alternativos sin skill CV (CV 3% peor que baseline). Que cambie la predicción no demuestra que cambie la anatomía correcta ni que sea visible.", "La inversión es regularizada y aproximada: varias dosis pueden producir medidas parecidas; no recupera necesariamente la dosis real de origen.", "Sólo se traducen los14 controles nativos gobernados por J_COMPLETO. Las25 formas extra, las2 escalas independientes nuevas y el jiggle no tienen forward/calibración para estas medidas.", "Propuesta exploratoria; no aprobada anatómicamente. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233."],
    }
    # Perfil 2D completo: ampliar la propuesta a todos los sliders medibles.
    try:
        from trazo_foto_perfil_completo import enriquecer_propuesta
        prop, meta_perfil = enriquecer_propuesta(prop, doc, state, model, controls, baseline, vals, valid, provenance, measure_reliability, ridge=ridge, weights=wt, targets=ytarget)
    except Exception as exc:
        meta_perfil = {"usado": False, "error": repr(exc)}
    final_controls = list(prop["optimizador"]["controles"])
    final_doses = prop["optimizador"]["dosis_propuesta"]
    final_canon = prop["optimizador"].get("dosis_modelo_canonica", {})
    changed = [c for c in final_controls if abs(float(final_doses.get(c, 0.0)) - float(final_canon.get(c, final_doses.get(c, 0.0)))) > SNAP_EPS]
    prop["resumen"]["controles_cambiados"] = len(changed)
    prop["status"] = STATUS_OK if (n_positive_valid > 0 and changed) else STATUS_NO_SIGNAL
    status = prop["status"]
    prop["perfil_completo_aplicado"] = meta_perfil
    if apt is not None:
        prop["aptitud_pose"] = apt
    out_p = Path(args.salida).resolve() if args.salida else DEFAULT_OUT
    if out_p.exists() and not args.forzar:
        # Se permite regenerar el archivo por defecto del flujo; otros destinos requieren --forzar.
        if out_p != DEFAULT_OUT.resolve():
            print("SALIDA_YA_EXISTE_USA_FORZAR", out_p); return 2
    out_p.parent.mkdir(parents=True, exist_ok=True)
    draft_p = out_p.with_name(out_p.stem + "_estado_borrador.json"); md_p = out_p.with_suffix(".md")
    draft = copy.deepcopy(state); draft["mode"] = "borrador_medidas_no_aplicado"; draft["applied_to_mesh"] = False; draft["saved_at_utc"] = now()
    for c, v in final_doses.items():
        draft.setdefault("morphs", {})[c] = float(v)
    if meta_perfil.get("usado"):
        draft["perfil_completo"] = {k: meta_perfil.get(k) for k in ("usado", "dims_usadas", "dims_rechazadas")}
    draft["propuesta_medidas"] = {"schema": SCHEMA_OUT, "source": rel(out_p), "measurements": rel(mp), "measurements_sha256": sha(mp), "no_aplicado": True}
    atomic_json(out_p, prop); draft["propuesta_medidas"]["proposal_sha256"] = sha(out_p); atomic_json(draft_p, draft); md_p.write_text(summarize_proposal(prop), encoding="utf-8")
    print("MEDIDAS_A_MODELO_OK", json.dumps({"status": status, "directas": n_direct, "inferidas_contralateral": n_inferred_contra, "validas": int(sum(valid.values())), "con_peso": n_positive_valid, "invalidas": len(invalid), "controles_cambiados": len(changed), "perdidas": prop["perdidas"], "propuesta": rel(out_p), "borrador": rel(draft_p), "perfil_usado": bool(meta_perfil.get("usado")), "dims_perfil": len(meta_perfil.get("dims_usadas") or []), "cambios": {c: round(float(final_doses[c]) - float(final_canon.get(c, 0.0)), 6) for c in final_controls if abs(float(final_doses[c]) - float(final_canon.get(c, 0.0))) > SNAP_EPS}}, ensure_ascii=False))
    if args.aplicar:
        return cmd_aplicar(argparse.Namespace(propuesta=str(out_p), log=str(out_p.parent / "aplicar.log")))
    return 0


def cmd_aplicar(args):
    pp = Path(args.propuesta).resolve() if args.propuesta else DEFAULT_OUT
    if not pp.exists():
        print("PROPUESTA_NO_ENCONTRADA", pp); return 2
    prop = json.loads(pp.read_text(encoding="utf-8"))
    if prop.get("schema") != SCHEMA_OUT:
        print("PROPUESTA_SCHEMA_INVALIDO"); return 2
    _apt = prop.get("aptitud_pose") or {}
    _gates = ((prop.get("perfil_completo") or {}).get("gates") or {})
    if _apt.get("apta") is False or _gates.get("standing") is False or _gates.get("pose_frontal") is False:
        print("APLICACION_RECHAZADA_POSE_NO_APTA", json.dumps({"reasons": _apt.get("reasons") or ["gates_no_aptos"], "perfil": _gates}, ensure_ascii=False)); return 8
    try:
        assert_symmetric_targets(prop)
    except ValueError as exc:
        print(str(exc)); return 7
    if prop.get("modelo", {}).get("sha256") != sha(MODEL):
        print("APLICACION_RECHAZADA_MODELO_CAMBIO", "regenera la traducción"); return 3
    if prop.get("inputs", {}).get("estado_editable_actual_sha256") != sha(STATE):
        print("APLICACION_RECHAZADA_ESTADO_CAMBIO", "el estado cambió desde la traducción; vuelve a traducir"); return 3
    controls = prop["optimizador"]["controles"]; doses = prop["optimizador"]["dosis_propuesta"]
    _modelo_aplicar, controles_forward, _base_aplicar = load_model()
    unit_keys = set(controles_forward) | {"breast-dist-decr", "trazo_mama_plenitud_lateral_v1"}
    def _dosis_valida(c, v):
        if not isinstance(v, (int, float)) or not math.isfinite(float(v)): return False
        lo, hi = (0.0, 1.0) if c in unit_keys else (-3.0, 3.0)
        return lo <= float(v) <= hi
    if set(controls) != set(doses) or any(not _dosis_valida(c, v) for c, v in doses.items()):
        print("APLICACION_RECHAZADA_DOSIS_FUERA_DE_RANGO"); return 4
    OUT_DIR.mkdir(parents=True, exist_ok=True); (OUT_DIR / "historial").mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"); before_sha = sha(STATE); backup = OUT_DIR / "historial" / f"EDITOR_TAMANO_STATE_ANTES_MEDIDAS_{stamp}.json"
    shutil.copyfile(STATE, backup)
    if sha(backup) != before_sha:
        print("APLICACION_ERROR_BACKUP"); return 5
    prior_plen = None
    if CALIB_PLENITUD.exists():
        try:
            cal = json.loads(CALIB_PLENITUD.read_text(encoding="utf-8"))
            if cal.get("clave") == KEY_PLENITUD and cal.get("status") == "CALIBRACION_FRONTAL_PRIOR_PARA_WORKER_AUTOMATICO":
                d = float(cal.get("dosis", -1.0))
                if 0.0 <= d <= 1.0:
                    prior_plen = {"clave": KEY_PLENITUD, "dosis": round(d, 6), "punto_calibrado_id": cal.get("punto_calibrado_id"), "archivo": str(CALIB_PLENITUD.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(CALIB_PLENITUD), "nota": "prior calibrado frontal; no inferido de la malla 2D"}
        except Exception:
            prior_plen = None
    record = {"schema": "trazo.forma.aplicar_medidas/1", "started_at_utc": now(), "status": "APLICANDO_PROPUESTA_MEDIDAS", "propuesta": rel(pp), "propuesta_sha256": sha(pp), "estado_previo_sha256": before_sha, "respaldo": rel(backup), "modelo_sha256": sha(MODEL)}
    if prior_plen:
        record["prior_plenitud_lateral"] = prior_plen
    atomic_json(LAST_APPLY, record)
    try:
        subprocess.run([sys.executable, str(ROOT / "tools/trazo_ui_status.py")], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    except Exception:
        pass
    state = json.loads(STATE.read_text(encoding="utf-8")); prior = dict(state.get("morphs") or {})
    for c in controls: state.setdefault("morphs", {})[c] = float(doses[c])
    if prior_plen:
        state.setdefault("morphs", {})[KEY_PLENITUD] = float(prior_plen["dosis"])
    state["mode"] = "personalizado_medidas"; state["applied_to_mesh"] = False; state["saved_at_utc"] = now()
    state["propuesta_medidas"] = {"schema": SCHEMA_OUT, "source": rel(pp), "proposal_sha256": sha(pp), "aplicada_al_estado": True, "solo_controles_con_forward": set(controls).issubset(set(controles_forward))}
    if prior_plen:
        state["propuesta_medidas"]["prior_plenitud_lateral"] = prior_plen
    atomic_json(STATE, state); new_sha = sha(STATE)
    logp = Path(args.log).resolve() if args.log else OUT_DIR / "ultimo_aplicar.log"; logp.parent.mkdir(parents=True, exist_ok=True)
    t = time.time(); rc = -1
    with logp.open("w", encoding="utf-8") as fh:
        rr = subprocess.run([sys.executable, str(DISPATCH), "aplicar"], cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT); rc = int(rr.returncode)
    record.update({"apply_returncode": rc, "apply_elapsed_s": round(time.time() - t, 2), "estado_nuevo_sha256": new_sha, "log": rel(logp), "cambios_respecto_al_estado_previo": {c: float(float(doses[c]) - float(prior.get(c, doses[c]))) for c in controls if abs(float(doses[c]) - float(prior.get(c, doses[c]))) > 1e-9}})
    if rc == 0 and APPLY_STATE.exists():
        app = json.loads(APPLY_STATE.read_text(encoding="utf-8")); applied = app.get("state", {}).get("sha256") == new_sha and sha(STATE) == new_sha
        record.update({"apply_generated_at_utc": app.get("generated_at_utc"), "apply_status": app.get("status"), "estado_coincide_con_manifiesto": bool(applied), "render_changed": bool((app.get("renders") or {}).get("changed")), "glb_import_ok": bool(((app.get("candidate") or {}).get("glb_import") or {}).get("ok")), "final_status": STATUS_APPLIED if applied else "ERROR_APLICACION_NO_COINCIDE"})
        status = record["final_status"]
    else:
        record.update({"final_status": "ERROR_AL_APLICAR_MEDIDAS"}); status = "ERROR_AL_APLICAR_MEDIDAS"
    record["finished_at_utc"] = now(); record["status"] = status
    atomic_json(LAST_APPLY, record)
    prop["no_aplicado"] = False; prop["aplicacion"] = {"status": status, "started_at_utc": record["started_at_utc"], "finished_at_utc": record["finished_at_utc"], "estado_previo_sha256": before_sha, "estado_nuevo_sha256": new_sha, "apply_returncode": rc, "respaldo": rel(backup), "registro": rel(LAST_APPLY)}; atomic_json(pp, prop)
    record["propuesta_sha256_despues"] = sha(pp)
    atomic_json(LAST_APPLY, record)
    # Refrescar el estado que lee la app después de escribir el veredicto final
    # (el despachador ya actualiza antes de que exista este veredicto).
    try:
        subprocess.run([sys.executable, str(ROOT / "tools/trazo_ui_status.py")], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    except Exception:
        pass
    print("MEDIDAS_APLICADAS" if status == STATUS_APPLIED else "MEDIDAS_APLICACION_FALLIDA", json.dumps({"status": status, "returncode": rc, "estado_nuevo": new_sha, "registro": rel(LAST_APPLY), "log": rel(logp)}, ensure_ascii=True))
    return 0 if status == STATUS_APPLIED else 6


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("listar", help="Lista medidas soportadas, confianza y baseline")
    p.add_argument("--json", default="")
    p.set_defaults(func=cmd_listar)
    p = sub.add_parser("traducir", help="Convierte un archivo de medidas tomadas en dosis de sliders")
    p.add_argument("--medidas", required=True); p.add_argument("--salida", default=""); p.add_argument("--ridge", type=float, default=LAMBDA_DEFAULT); p.add_argument("--forzar", action="store_true"); p.add_argument("--aplicar", action="store_true")
    p.set_defaults(func=cmd_traducir)
    p = sub.add_parser("aplicar", help="Aplica una propuesta explícitamente, con respaldo y regeneración del jiggle")
    p.add_argument("--propuesta", default=""); p.add_argument("--log", default="")
    p.set_defaults(func=cmd_aplicar)
    a = ap.parse_args()
    return int(a.func(a))


if __name__ == "__main__":
    raise SystemExit(main())
