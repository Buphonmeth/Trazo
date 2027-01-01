#!/usr/bin/env python3
"""TrazoAnatomyTargets — contrato de objetivos R1–R6 y auditoría basal T3.

Solo agrega evidencia existente y verificada (SHA-256). No inventa objetivos
numéricos para R1–R3, no modifica blends, no aplica morphs y no desbloquea
measurement_fit. Los proxies 2D de poses/render no validan R1–R6 completos.
"""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/references/anatomy_targets"
SOURCES = {
    "rasgos": "docs/RASGOS_DUROS.md",
    "poses": "docs/references/elfa_poses_auto.json",
    "r6_ref": "docs/references/breast_separation_reference_metrics.json",
    "t3_manifest": "docs/references/t3_body_integrator.json",
    "v4_fit": "docs/references/mpfb_base_fit_metrics_v4.json",
    "v4_profiles": "docs/references/mpfb_R5_profile_metrics.json",
    "v4_r6": "docs/references/mpfb_R5v4_R6_breast_separation_metrics.json",
    "v2_curves": "docs/references/mpfb_R5v2_candidate_metrics.json",
}


def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def stats(vals):
    a = np.asarray(vals, dtype=float); return {"n": int(len(a)), "median": round(float(np.median(a)), 4), "min": round(float(a.min()), 4), "max": round(float(a.max()), 4)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    poses = load(SOURCES["poses"]); pos_valid = {k: v for k, v in poses.items() if k != "07_arrodillada_lago" and v.get("shoulder_hip_ratio") is not None}; excluded_poses = [k for k, v in poses.items() if v.get("quality_flags") or k == "07_arrodillada_lago"]
    hip = stats([v["shoulder_hip_ratio"] for v in pos_valid.values()])
    r6_ref = load(SOURCES["r6_ref"]); r6poses = r6_ref.get("poses", r6_ref); r6valid = {k: v for k, v in r6poses.items() if isinstance(v, dict) and "separation_over_shoulder" in v and k != "07_arrodillada_lago"}
    sep_sh = stats([v["separation_over_shoulder"] for v in r6valid.values()]); sep_to = stats([v["separation_over_torso"] for v in r6valid.values()])
    fit = load(SOURCES["v4_fit"]); r6 = load(SOURCES["v4_r6"]); manifest = load(SOURCES["t3_manifest"])
    src_path = Path(manifest["source"]["file"]); src_rel = str(src_path.relative_to(ROOT)).replace("\\", "/") if src_path.is_absolute() else str(src_path); src_sha_actual = sha(src_rel)
    curves = {}
    for c in ("6", "8", "10", "12"):
        curves[c] = {"hip_over_shoulder": fit[c]["hip_over_shoulder"], "sep_over_torso": r6[f"v4_{c}"]["sep_over_torso"], "sep_over_shoulder_derived": round(r6[f"v4_{c}"]["center_sep_px"] / fit[c]["shoulders_px"], 4), "shoulders_px": fit[c]["shoulders_px"], "hips_px": fit[c]["hips_px"], "center_sep_px": r6[f"v4_{c}"]["center_sep_px"]}
    hip_t3 = fit["10"]["hip_over_shoulder"]; sep_t3 = r6["v4_10"]["sep_over_torso"]
    targets = {
        "R1": {"status": "CUALITATIVO_SIN_TARGET_NUMERICO", "definition": "Busto grande, lleno y con caída natural como referencias sin ropa", "numeric_target": None, "existing_check": "volumen, perfil, caída del polo inferior, pliegue inframamario, altura del pezón; vistas frontal y lateral", "blocking_reason": "No existe umbral numérico aprobado comparable entre referencias y T3; no inventar."},
        "R2": {"status": "CUALITATIVO_SIN_TARGET_NUMERICO", "definition": "Glúteos llenos y con proyección", "numeric_target": None, "existing_check": "volumen y proyección sagital en perfil vs poses sin ropa", "blocking_reason": "No hay objetivo de volumen/proyección aprobado; el perfil 322 mide busto/glúteo sobre vestido, no anatomía."},
        "R3": {"status": "CUALITATIVO_SIN_TARGET_NUMERICO", "definition": "Muslos y pantorrillas con masa muscular/volumen, no delgados", "numeric_target": None, "existing_check": "contorno y ancho a varias alturas; perfil; comparar poses sin ropa", "blocking_reason": "No hay umbral numérico de masa muscular aprobado; no usar el hull vestido como verdad."},
        "R4": {"status": "PROXY_NUMERICO_DISPONIBLE_TARGET_DIRECTO_PENDIENTE", "definition": "Cintura independiente del nivel de curvas", "numeric_target": None, "proxy": {"name": "hip_over_shoulder de poses (shoulder_hip_ratio archivado)", "evidence": SOURCES["poses"], "excluded_poses": excluded_poses, "stats": hip}, "functional_check_required": "Un morph de busto/cadera no debe cambiar la cintura; tolerancia directa pendiente de fijar.", "blocking_reason": "El proxy de proporción no mide independencia funcional de la cintura; no es target directo."},
        "R5": {"status": "PROXY_NUMERICO_DISPONIBLE_REGLA_MULTICURVA_PENDIENTE", "definition": "La cadera crece mucho menos que busto, glúteos, muslos y pantorrillas", "numeric_target": None, "proxy": {"name": "hip_over_shoulder de poses", "evidence": SOURCES["poses"], "excluded_poses": excluded_poses, "stats": hip}, "growth_rule": "Debe compararse crecimiento de pelvis frente a busto, glúteo, muslos y pantorrillas entre curvas; si la cadera es la que más crece, no vale.", "blocking_reason": "Proxy de rango disponible; falta contrato multicurva aprobado."},
        "R6": {"status": "EVIDENCIA_PARCIAL_NO_VALIDADA", "definition": "Senos nunca tan separados; plenitud interna y escote continuo", "numeric_target": None, "reference_evidence": {"source": SOURCES["r6_ref"], "valid_poses": sorted(r6valid), "excluded_pose": "07_arrodillada_lago", "separation_over_shoulder": sep_sh, "separation_over_torso": sep_to}, "candidate_measurement": {"source": SOURCES["v4_r6"], "curve10_sep_over_torso": sep_t3, "curve10_centers_px": r6["v4_10"]["centers"], "curve10_center_sep_px": r6["v4_10"]["center_sep_px"], "curve10_torso_width_px": r6["v4_10"]["torso_width_px"], "sep_over_shoulder_derived_from_v4_fit_and_centers": curves["10"]["sep_over_shoulder_derived"], "derivation_note": "center_sep_px de v4_r6 / shoulders_px de v4_fit; mezcla dos artefactos del mismo render v4, no validada", "status": "normalizaciones discrepan: sep_over_torso .656 > ref max .637; sep_over_shoulder derivado .782 dentro de rango .707-.843"}, "flags": ["sep_over_torso .656 > ref max .637 y mediana .56", "sep_over_shoulder derivado .782 dentro de rango .707-.843 (derivado de dos artefactos; no validado)", "t4 audit previo citaba sep/shoulder .774->.758; no se reproduce exactamente con el archivo R6 actual"], "blocking_reason": "Discrepancia de normalización: los resultados R6 dependen de si se normaliza por tronco o por hombros. Falta medición homogénea de sep_over_shoulder en T3 y umbral aprobado; no validar ni usar breast-dist-incr positivo."},
    }
    contract = {"schema": "trazo.anatomy_targets/1", "generated_at": now(), "status": "CONTRATO_R1_R6_PARCIAL / CALIBRACION_MORPHS_BLOQUEADA", "purpose": "Registrar objetivos R1–R6 existentes antes de aplicar morphs; no inventar números faltantes.", "sources": {k: {"path": p, "sha256": sha(p)} for k, p in SOURCES.items()}, "targets": targets, "blocking_gaps": ["R1 sin target numérico aprobado", "R2 sin target numérico aprobado", "R3 sin target numérico aprobado", "R4 target directo/funcional de cintura y tolerancia pendiente", "R5 regla multicurva/tolerancias pendiente", "R6 candidato sep_over_torso fuera de rango de referencia; falta medir sep_over_shoulder homogéneo y aprobar umbral"], "calibration_decision": "BLOQUEADA_NO_INICIAR_MORPHS: usar un morph y medir sin targets aprobados sería calibrar a ciegas. No se aplicó ningún morph en esta pasada.", "measurement_fit": False, "r7_applied": 0, "r8": "NO_APLICA", "t8": "BLOQUEADO"}
    (OUT / "R1_R6_TARGETS.json").write_text(json.dumps(contract, ensure_ascii=False, indent=2), encoding="utf-8")
    baseline = {"schema": "trazo.t3_baseline_audit/1", "generated_at": now(), "status": "MEDICION_BASAL_DE_PROXIES / R1_R6_NO_VALIDADOS", "t3": {"source_blend": src_rel, "source_sha256_manifest": manifest["source"]["sha256"], "source_sha256_actual": src_sha_actual, "hash_match": src_sha_actual == manifest["source"]["sha256"], "verts": manifest["source"]["stats"].get("verts"), "faces": manifest["source"]["stats"].get("faces"), "shape_keys": manifest["source"]["stats"].get("shape_keys"), "uv_layers": manifest["source"]["stats"].get("uv_layers"), "rig": manifest.get("rig_added"), "rig_name": manifest.get("rig_name"), "manifest": SOURCES["t3_manifest"], "rigged_blend": "assets/models/base_t3/trazo_base_t3_v01_rigged.blend", "note": "T3 técnico, no base anatómica aprobada; no aplicados morphs nuevos."}, "measured_on": "métricas v4 existentes (render silueta/pose y peaks de areola); no nueva medición 3D de la malla", "curves": curves, "candidate_curve10": {"hip_over_shoulder": hip_t3, "hip_over_shoulder_reference": hip, "hip_over_shoulder_position": "DENTRO_DEL_RANGO .588-.745, POR_ENCIMA_DE_MEDIANA .687" if hip["min"] <= hip_t3 <= hip["max"] else "FUERA", "hip_over_shoulder_gap_to_median": round(hip_t3 - hip["median"], 4), "sep_over_torso": sep_t3, "sep_over_torso_reference": sep_to, "sep_over_torso_position": "POR_ENCIMA_DEL_MAXIMO_DE_REFERENCIA .637" if sep_t3 > sep_to["max"] else "DENTRO_DEL_RANGO", "sep_over_shoulder_derived": curves["10"]["sep_over_shoulder_derived"], "sep_over_shoulder_position": "DENTRO_DEL_RANGO .707-.843 (DERIVADO de center_sep_px de v4_r6 / shoulders_px de v4_fit, no validado)" if sep_sh["min"] <= curves["10"]["sep_over_shoulder_derived"] <= sep_sh["max"] else "FUERA", "sep_over_shoulder_status": "DERIVADO_DE_DOS_ARTEFACTOS; no medición homogénea, no validado"}, "other_curves": {"hip_over_shoulder": {c: curves[c]["hip_over_shoulder"] for c in curves}, "hip_over_shoulder_out_of_reference_range": [c for c in curves if not (hip["min"] <= curves[c]["hip_over_shoulder"] <= hip["max"])], "sep_over_torso": {c: curves[c]["sep_over_torso"] for c in curves}, "sep_over_shoulder_derived": {c: curves[c]["sep_over_shoulder_derived"] for c in curves}, "normalization_discrepancy": "sep/torso por encima de rango de referencia; sep/shoulder derivado dentro. No usar como validación."}, "validation": {"R1": False, "R2": False, "R3": False, "R4": False, "R5": False, "R6": False, "note": "NINGUNA REGLA R1–R6 ESTÁ VALIDADA por estos proxies."}, "decision": {"morph_calibration_started": False, "reason": "targets R1–R3/R4/R6 incompletos; R6 con bandera fuera de rango; no calibrar a ciegas", "next_required": ["decisión/medición de usuario para R1–R3 y tolerancias", "medir R6 sep_over_shoulder homogéneo en T3 y resolver bandera sep_over_torso", "después: un morph por pasada sobre copia segura, midiendo antes/después y sin tocar R7"]}, "sources": {k: {"path": p, "sha256": sha(p)} for k, p in SOURCES.items()}, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    (OUT / "T3_BASELINE_AUDIT.json").write_text(json.dumps(baseline, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ANATOMY_TARGETS_OK", json.dumps({"targets_status": contract["status"], "hip_over_shoulder": hip, "sep_over_shoulder_derived_curve10": curves["10"]["sep_over_shoulder_derived"], "sep_over_shoulder": sep_sh, "sep_over_torso": sep_to, "t3_curve10_hip_over_shoulder": hip_t3, "t3_curve10_sep_over_torso": sep_t3, "t3_curve10_sep_over_torso_position": baseline["candidate_curve10"]["sep_over_torso_position"], "curve12_hip_over_shoulder": curves["12"]["hip_over_shoulder"], "calibration_decision": contract["calibration_decision"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
