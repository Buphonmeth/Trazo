#!/usr/bin/env python3
"""Diagnóstico reproducible de T2 v1 (T2 v2, Paso 0).

Lee resultados existentes del estimador v1, la base de morphs y el banco
sintético. NO optimiza nada ni modifica archivos de v1/T3/app.
Escribe en diagnostico_t2_v1/: DIAGNOSTICO_T2_V1.json, TABLA_OBJETIVOS.csv,
ERRORES_PARAMETROS.csv.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from trazo_proportion_estimate import Problem  # noqa: E402

EST_DIR = ROOT / "docs/references/motor_proporciones/estimador_v01"
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
DEFAULT_OUT = ROOT / "docs/references/motor_proporciones/diagnostico_t2_v1"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT))
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    raw = json.loads((BENCH / "RAW_INDEX.json").read_text(encoding="utf-8"))
    truth = {s["id"]: s for s in raw["states"]}
    estimates = json.loads((EST_DIR / "ESTIMACIONES.json").read_text(encoding="utf-8"))
    graded = json.loads((EST_DIR / "RESULTADO_ESTIMADOR.json").read_text(encoding="utf-8"))
    geomval = json.loads((EST_DIR / "VALIDACION_GEOMETRICA.json").read_text(encoding="utf-8"))
    basis = np.load(EST_DIR / "morph_basis.npz")
    bm = json.loads((EST_DIR / "BASIS_MANIFEST.json").read_text(encoding="utf-8"))
    keys = bm["allowed_keys"]
    base_vec = np.array([bm["baseline_original_values"][k] for k in keys], dtype=np.float64)
    eff = basis["effects_world_xyz"].astype(np.float64)
    world0 = basis["baseline_world_xyz"].astype(np.float64)
    grade_by = {c["state_id"]: c for c in graded["cases"]}
    geom_by = {c["state_id"]: c for c in geomval["cases"]}

    rows = []
    param_rows = []
    matrix = []
    # Cache Problems once; cada ious() en escala4 es costoso pero acotado.
    for c in estimates["cases"]:
        sid = c["state_id"]
        ts = truth[sid]
        xt = np.array([ts["applied_shape_key_values"][k] for k in keys], dtype=np.float64)
        xe = np.array(c["estimated_values"], dtype=np.float64)
        xb = base_vec.copy()
        p4 = Problem(sid, EST_DIR, 4)
        p8 = Problem(sid, EST_DIR, 8)
        metrics = {}
        for name, x in (("baseline", xb), ("truth", xt), ("estimate", xe)):
            metrics[name] = {"fit_iou_scale4": float(p4.ious(x).mean()), "fit_iou_scale8": float(p8.ious(x).mean())}
        b4, t4, e4 = [metrics[k]["fit_iou_scale4"] for k in ("baseline", "truth", "estimate")]
        b8, t8, e8 = [metrics[k]["fit_iou_scale8"] for k in ("baseline", "truth", "estimate")]
        # Error geométrico del estimado (desde validación real), y desde la base surrogate.
        w_t = world0 + np.tensordot(xt - base_vec, eff, axes=(0, 0))
        w_e = world0 + np.tensordot(xe - base_vec, eff, axes=(0, 0))
        terr = np.linalg.norm(w_e - w_t, axis=1) * 1000.0
        true_disp = np.linalg.norm(w_t - world0, axis=1) * 1000.0
        # Desplazamiento por claves: cuánto se aparta la estimación de la verdad.
        pe = np.abs(xe - xt)
        row = {
            "state_id": sid,
            "baseline_fit_iou_scale4": round(b4, 8),
            "truth_fit_iou_scale4": round(t4, 8),
            "estimate_fit_iou_scale4": round(e4, 8),
            "baseline_fit_iou_scale8": round(b8, 8),
            "truth_fit_iou_scale8": round(t8, 8),
            "estimate_fit_iou_scale8": round(e8, 8),
            "optimization_gap_scale4_truth_minus_estimate": round(t4 - e4, 8),
            "fine_gap_scale8_truth_minus_estimate": round(t8 - e8, 8),
            "estimate_exceeds_truth_at_scale4": bool(e4 > t4 + 1e-6),
            "estimate_falls_below_truth_at_scale8": bool(e8 < t8 - 1e-6),
            "objective_mismatch_inverted_order": bool(e4 > t4 + 1e-6 and e8 < t8 - 1e-6),
            "optimization_gap_positive_at_scale4": bool(t4 > e4 + 1e-6),
            "parameter_abs_error_max": round(float(pe.max()), 8),
            "parameter_abs_error_mean": round(float(pe.mean()), 8),
            "parameter_abs_error_max_key": keys[int(np.argmax(pe))],
            "geometry_error_max_mm_surrogate_vs_truth": round(float(terr.max()), 8),
            "geometry_error_mean_mm_surrogate_vs_truth": round(float(terr.mean()), 8),
            "truth_max_displacement_from_base_mm": round(float(true_disp.max()), 8),
            "holdout_iou_min_actual": grade_by[sid]["holdout_iou"]["min"],
            "holdout_iou_mean_actual": grade_by[sid]["holdout_iou"]["mean"],
            "actual_geometry_error_max_mm": geom_by[sid]["geometry_error_all_vertices_mm"]["max"],
            "verdict_T2_v1": grade_by[sid]["status"],
            "optimizer_nfev": c["optimizer"]["nfev"],
            "optimizer_success": c["optimizer"]["success"],
            "optimizer_elapsed_s": c["optimizer"]["elapsed_s"],
        }
        rows.append(row)
        for i, k in enumerate(keys):
            param_rows.append({"state_id": sid, "key": k, "baseline": float(xb[i]), "truth": float(xt[i]), "estimated": float(xe[i]), "error_est_minus_truth": round(float(xe[i] - xt[i]), 8), "abs_error": round(float(pe[i]), 8)})
        matrix.append([round(b4, 8), round(t4, 8), round(e4, 8), round(b8, 8), round(t8, 8), round(e8, 8)])
        print("DIAG_STATE", sid, "truth_s4", round(t4, 6), "est_s4", round(e4, 6), "truth_s8", round(t8, 6), "est_s8", round(e8, 6), "pgap4", round(t4 - e4, 6), flush=True)

    # Clasificación automática de los estados fallidos.
    failed = [r for r in rows if r["verdict_T2_v1"] != "PASA"]
    passed = [r for r in rows if r["verdict_T2_v1"] == "PASA"]
    failure_classes = {}
    for r in failed:
        if r["optimization_gap_positive_at_scale4"]:
            failure_classes[r["state_id"]] = "OPTIMIZACION_SUBOPTIMA: la verdad tiene mejor objetivo v1 en la misma superficie que el estimado"
        else:
            failure_classes[r["state_id"]] = "SIN_MEJORA_DE_OBJETIVO_OBSERVABLE_EN_LA_MUESTRA"
    mismatch_states = [r["state_id"] for r in rows if r["objective_mismatch_inverted_order"]]
    all_opt_success_false = all(not r["optimizer_success"] for r in rows)

    # Auditoría de componentes frente a los estándares actuales T2 v2 C1–C7.
    components = [
        {
            "component": "Aislamiento de verdad: entradas del ajuste",
            "standard": "T2 v2 C3/C6; verdad solo para evaluar",
            "status": "CUMPLE",
            "evidence": "trazo_proportion_estimate.Problem lee solo máscaras fit, morf_basis y cámaras; no abre RAW_INDEX de verdad, truth_geometry ni holdout. ESTIMACIONES declara truth_parameters_read=false, truth_geometry_read=false, holdout_masks_read=false; revisión de código coincide.",
            "reusable": True,
        },
        {
            "component": "Banco sintético y holdout de vistas",
            "standard": "T2 v2 C3/C6; verdad geométrica y hashes",
            "status": "CUMPLE",
            "evidence": "Parte 1: 6 estados × 12 vistas, 36 fit/36 holdout, 72/72 IoU≥0,995; manifiesto 366 artefactos. T2 v1 usó solo las seis fit por estado y evaluó las seis holdout.",
            "reusable": True,
        },
        {
            "component": "Cotejador T1 como medidor",
            "standard": "T2 v2 C6; IoU, borde, regiones, overlay reproducible",
            "status": "CUMPLE",
            "evidence": "T1 108/108; guarda las métricas; se usó raster ×8/alfa para la evaluación final del estimador.",
            "reusable": True,
        },
        {
            "component": "Base lineal de morphs (surrogate)",
            "standard": "T2 v2 C5/C6; modelo directo exacto y acotado",
            "status": "CUMPLE",
            "evidence": "Linealidad medida contra Blender real: error máximo 0,000162 mm / 0,000110 px, umbral 0,05 mm/0,01 px. 12 controles en [0,1]; T3 intacto.",
            "reusable": True,
        },
        {
            "component": "Evaluación real en Blender e IoU holdout",
            "standard": "T2 v2 C3/C6; verdad geométrica no autocontaminada",
            "status": "CUMPLE",
            "evidence": "VALIDACION_GEOMETRICA.json evalúa T3 real con parámetros estimados y error contra truth_geometry; holdout separado. Fue la base del veredicto 4/6 predefinido.",
            "reusable": True,
        },
        {
            "component": "Observación 2D usada por el optimizador",
            "standard": "T2 v2 C1; más que una silueta binaria",
            "status": "NO_CUMPLE",
            "evidence": "Solo usa máscaras binarias alfa>127 de silueta. No usa contorno ordenado, landmarks con score, aristas visibles, sombreado/normales ni cobertura/incertidumbre.",
            "reusable": False,
        },
        {
            "component": "Cobertura de controles y representación de forma",
            "standard": "T2 v2 C2/C3/C5; recuperar proporciones incluyendo caderas/piernas",
            "status": "PARCIAL",
            "evidence": "12 controles existentes permiten reproducir la geometría con error bajo en 4/6, pero S02 falla; faltan controles/prior de forma para espalda, profundidad y volúmenes; hay cruce de claves opuestas (S05 cambia waist-incr/decr +0,2304/+0,2515 y compensa).",
            "reusable": "PARCIAL_BASE_SI_AMPLIAR",
        },
        {
            "component": "Objetivo de optimización (IoU raster ×4)",
            "standard": "T2 v2 C2/C6; métrica alineada con evaluación fina",
            "status": "NO_CUMPLE",
            "evidence": "Alineación invertida en S00, S01, S04 y S05: el estimado supera a la verdad en el objetivo ×4 pero queda por debajo en la métrica fina ×8. El objetivo grueso recompensa soluciones peores.",
            "reusable": False,
        },
        {
            "component": "Optimizador Powell y presupuesto",
            "standard": "T2 v2 C2/C6; convergencia y eficiencia",
            "status": "NO_CUMPLE",
            "evidence": "Los seis casos terminaron success=false con PRESUPUESTO_AGOTADO (170 evaluaciones; 420 en S01). S02: verdad ×4 0,993707 > estimado 0,988846 y ×8 0,996857 > 0,991144; S03: verdad ×4 0,993933 > estimado 0,993050. La verdad es mejor solución en la misma superficie y el optimizador no llegó.",
            "reusable": "SOLO_COMO_BASELINE",
        },
        {
            "component": "Recuperación de parámetros y de forma",
            "standard": "T2 v2 C2/C5; proporciones estimadas y control de colisión",
            "status": "NO_CUMPLE",
            "evidence": "Errores de parámetro: máximo 0,7352 (S02), 0,2515 (S05), 0,1891 (S01) aun en algunos aprobados. Error geométrico máximo S02=18,843 mm; S03=2,156 mm. No hay control de colisiones, regularización ni incertidumbre; solo bounds [0,1].",
            "reusable": False,
        },
        {
            "component": "Criterio de aceptación y honestidad del resultado",
            "standard": "T2 v2 C3/C4/C6; denominador predefinido y sin ajuste post-hoc",
            "status": "CUMPLE",
            "evidence": "Umbral 6/6, holdout IoU≥0,995 y error geométrico≤3 mm definido en el reporte antes de ejecutar; resultado final 4/6, pass=false; no se cambiaron umbrales.",
            "reusable": True,
        },
        {
            "component": "Incertidumbre y dominio de aplicación",
            "standard": "T2 v2 C4; confianza y abstención controlada",
            "status": "NO_CUMPLE",
            "evidence": "El contrato de salida no tiene incertidumbre por parámetro, confianza global, cobertura de observación ni estado INSUFICIENTE. Un estimado se devuelve igual aunque falle gravemente (S02).",
            "reusable": False,
        },
        {
            "component": "Generalización a estados sintéticos nuevos",
            "standard": "T2 v2 C3; no memorizar seis casos",
            "status": "NO_CUMPLE",
            "evidence": "La evaluación fue solo sobre el mismo conjunto de seis estados; el holdout es de vistas, no de combinaciones nuevas. No se probó cámara/pose distinta ni nuevos morphs. Aprobar cuatro estados no demuestra capacidad general.",
            "reusable": False,
        },
        {
            "component": "Contrato de salida e integración futura",
            "standard": "T2 v2 C6/C7; salida auditable y acoplable",
            "status": "PARCIAL",
            "evidence": "JSON incluye keys, baselines, estimados, deltas, IoU fit, estado del optimizador y ruta de entradas. Es parseable y trazable. Faltan confianza, candidatos/abstención, métricas regionales predictivas y API estable para la app; no integrado.",
            "reusable": "PARCIAL_SI_SE_EXTIENDE",
        },
        {
            "component": "Determinismo, ejecución local y presupuesto",
            "standard": "T2 v2 C6; reproducible/local/acotado",
            "status": "PARCIAL",
            "evidence": "Powell determinista, local, con tope de evaluaciones y registro de elapsed. El coste fue ~0,48 s/eval y ~11,3 min en el total de corridas, no apto aún para vídeo; el presupuesto acotado no convergió.",
            "reusable": True,
        },
        {
            "component": "Integridad de activos y app",
            "standard": "Protocolo: no dañar T3/aprobados; app no declarada producto",
            "status": "CUMPLE",
            "evidence": "T3 SHA-256 d2d1d05d… sin cambios; banco sha256 64eca90b… intacto; app sin cambios (sha256 48fecebb…, selftest 54 OK). No se guardaron mallas ni blends.",
            "reusable": True,
        },
    ]
    result = {
        "schema": "trazo.t2v1.diagnosis/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_hashes": {
            "estimates_sha256": sha(EST_DIR / "ESTIMACIONES.json"),
            "graded_result_sha256": sha(EST_DIR / "RESULTADO_ESTIMADOR.json"),
            "geometry_validation_sha256": sha(EST_DIR / "VALIDACION_GEOMETRICA.json"),
            "basis_sha256": sha(EST_DIR / "morph_basis.npz"),
            "benchmark_manifest_sha256": sha(BENCH / "BENCHMARK_MANIFEST.json"),
            "t3_source_sha256": "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6",
        },
        "scope": "Diagnóstico de solo lectura de T2 v1; no re-optimiza ni modifica T3, banco ni app.",
        "thresholds_unchanged": graded["predeclared_criteria"],
        "v1_result": graded["accuracy"],
        "findings": {
            "failed_states": [r["state_id"] for r in failed],
            "failure_classification": failure_classes,
            "optimization_failures_truth_objective_better_at_scale4": [r["state_id"] for r in rows if r["verdict_T2_v1"] != "PASA" and r["optimization_gap_positive_at_scale4"]],
            "passing_states_with_coarse_fine_inversion": mismatch_states,
            "all_optimizer_runs_budget_exhausted": all_opt_success_false,
            "primary_conclusion": "Los fallos S02 y S03 son brechas de optimización respecto a la función objetivo v1: la verdad sintética obtiene mejor IoU fit ×4 que el estimado en ambos. No son falta de señal de silueta para esos estados dentro del objetivo fijado. Además, en todos los estados que pasaron el umbral, el estimado supera artificialmente a la verdad en el objetivo grueso ×4 pero pierde frente a ella en el objetivo fino ×8: hay desalineación de objetivo, no solo falta de iteraciones.",
            "important_nuance": "Que la verdad obtenga mejor objetivo ×4 demuestra que la superficie de búsqueda contiene una solución mejor; no mide por sí solo cuán fácil es encontrarla ni garantiza identificabilidad única de cada control. Los parámetros pueden compensarse: incluso estados aprobados tienen errores de control hasta 0,2515.",
        },
        "state_table": rows,
        "parameter_errors": param_rows,
        "component_audit_against_T2v2": components,
        "next_use": "Usar como especificación de diseño para T2 v2: nueva arquitectura, objetivo alineado con evaluación fina, observaciones múltiples, más controles/regularización, incertidumbre y corpus sintético nuevo con confirmación retenida.",
    }
    # CSV de objetivos
    cols_obj = ["state_id", "baseline_fit_iou_scale4", "truth_fit_iou_scale4", "estimate_fit_iou_scale4", "baseline_fit_iou_scale8", "truth_fit_iou_scale8", "estimate_fit_iou_scale8", "optimization_gap_scale4_truth_minus_estimate", "fine_gap_scale8_truth_minus_estimate", "estimate_exceeds_truth_at_scale4", "estimate_falls_below_truth_at_scale8", "objective_mismatch_inverted_order", "parameter_abs_error_max", "parameter_abs_error_mean", "geometry_error_max_mm_surrogate_vs_truth", "holdout_iou_min_actual", "actual_geometry_error_max_mm", "verdict_T2_v1"]
    with (outdir / "TABLA_OBJETIVOS.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols_obj, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with (outdir / "ERRORES_PARAMETROS.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["state_id", "key", "baseline", "truth", "estimated", "error_est_minus_truth", "abs_error"])
        w.writeheader()
        w.writerows(param_rows)
    (outdir / "DIAGNOSTICO_T2_V1.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DIAGNOSE_DONE", json.dumps({"failed": result["findings"]["failed_states"], "failure_classification": failure_classes, "mismatch_states": mismatch_states, "all_opt_budget": all_opt_success_false, "components": len(components), "out": str(outdir / "DIAGNOSTICO_T2_V1.json")}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
