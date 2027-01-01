#!/usr/bin/env python3
"""TrazoConsensus — consenso cruzado de mediciones, con experimentos y verdad sintética.

- Benchmark: 24 vistas del phantom §21; alfa GT; anchuras exteriores a 401 alturas.
- Variantes: sesgo global, Fourier LOO, vecinos, erosión, GrabCut r4/r6/r8,
  corrección de sesgo por altura (mediana de las otras vistas, LOO).
- Solo se acepta una variante que reduzca MAE y aumente exactitud LOO.
- Referencias reales: cruda BiRefNet, elegida, corrigida por perfil aceptado,
  consenso ponderado por error sintético; verificación estructural densa/topo.
- NO sustituye la fuente canónica ni valida R1–R6/R7. La exactitud real no se conoce.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_intake as ti

OUT = ROOT / "docs/references/consensus"
CAL = ROOT / "docs/references/synthetic_calibration"
CAL_NPZ = CAL / "calibration_measurements.npz"
CAL_REG = CAL / "SYNTHETIC_CALIBRATION_REGISTRY.json"
DB_PATH = ROOT / "docs/references/reference_database/REFERENCE_DB.json"
N = 401


def sha(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def rel(p: Path):
    try: return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception: return str(p)


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def widths_at_rows(mask, scan_rows=None):
    """outer=extensión exterior del foreground; total=suma de tramos; en las mismas filas."""
    m = (mask.astype(bool) if mask.dtype == bool else mask > 127)
    ys, xs = np.where(m)
    if len(xs) == 0: return np.zeros(N, np.float32), np.zeros(N, np.float32)
    if scan_rows is None:
        y0, y1 = int(ys.min()), int(ys.max()); scan_rows = np.rint(y0 + (y1 - y0) * np.linspace(0, 1, N)).astype(int)
    outer = np.zeros(N, np.float32); total = np.zeros(N, np.float32)
    for i, y in enumerate(scan_rows):
        row = m[int(y)]
        if not row.any(): continue
        idx = np.where(row)[0]; outer[i] = float(idx.max() - idx.min() + 1); total[i] = float(row.sum())
    return outer, total


def widths_from_run_npz(z):
    rows = z["scan_rows"]; outer = np.zeros(N, np.float32)
    for i in range(N):
        sel = z["grid_row_idx"] == i
        if sel.any(): outer[i] = float(z["grid_xy"][sel, 0].max() - z["grid_xy"][sel, 0].min() + 1)
    return outer


def metrics(pred, gt):
    valid = gt > 0; d = (pred.astype(float) - gt.astype(float))[valid]; den = float(gt[valid].sum())
    return {"n_rows": int(valid.sum()), "mae_px": round(float(np.abs(d).mean()), 4), "bias_px": round(float(d.mean()), 4),
            "p95_abs_px": round(float(np.percentile(np.abs(d), 95)), 4), "rmse_px": round(float(np.sqrt((d * d).mean())), 4),
            "accuracy_pct": round(float(100.0 * (1.0 - np.abs(d).sum() / den)), 4)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(CAL_NPZ); G = z["gt_outer_width"].astype(float); M = z["meas_outer_width"].astype(float); az = z["azimuth_deg"].astype(float); th = np.radians(az)
    if G.shape != (24, N): raise SystemExit("calibration arrays inesperados")
    baseline = metrics(M, G); reg = json.loads(CAL_REG.read_text(encoding="utf-8")); base_iou = float(reg["aggregate"]["iou"]["mean"])
    D = M - G; variants = []
    def add(id_, desc, P, extra=None):
        m = metrics(P, G); improved = (m["mae_px"] < baseline["mae_px"] and m["accuracy_pct"] > baseline["accuracy_pct"])
        row = {"id": id_, "description": desc, **m, "delta_mae_px": round(m["mae_px"] - baseline["mae_px"], 4), "delta_accuracy_pct": round(m["accuracy_pct"] - baseline["accuracy_pct"], 4), "decision": "ACEPTADA" if improved else "RECHAZADA"}
        if extra: row.update(extra)
        variants.append(row); print("CONSENSUS_VARIANT", id_, row["mae_px"], row["accuracy_pct"], row["decision"], flush=True)
    # 1) corrección de sesgo global LOO
    P = M.copy()
    for i in range(len(az)):
        bias = float(np.concatenate([D[j][G[j] > 0] for j in range(len(az)) if j != i]).mean()); P[i] = M[i] - bias
    add("global_bias_LOO", "restar sesgo medio global (vistas de entrenamiento LOO)", P)
    # 2) Fourier multi-vista LOO
    for K in (2, 4, 6, 8):
        P = np.zeros_like(M)
        for i in range(len(az)):
            jj = [j for j in range(len(az)) if j != i]
            A = np.column_stack([np.ones(len(jj))] + [v for k in range(1, K + 1) for v in (np.cos(k * th[jj]), np.sin(k * th[jj]))])
            B = np.column_stack([np.ones(len(az))] + [v for k in range(1, K + 1) for v in (np.cos(k * th), np.sin(k * th))])
            for r in range(N):
                y = M[jj, r]; ok = y > 0
                P[i, r] = max(0.0, float(B[i] @ np.linalg.lstsq(A[ok], y[ok], rcond=None)[0])) if ok.sum() >= A.shape[1] else M[i, r]
        add(f"fourier_LOO_K{K}", f"ajuste de Fourier angular K={K} entrenado con las otras vistas (LOO)", P)
    # 3) media de vecinos vecinos (circular)
    P = np.stack([(M[(i - 1) % len(az)] + M[(i + 1) % len(az)]) / 2.0 for i in range(len(az))]); add("neighbor_avg_LOO", "promedio de las dos vistas vecinas ±15° (LOO)", P)
    # 4) erosión de máscaras medidas
    masks = [cv2.imread(str(CAL / "measured_masks" / f"az{int(a):03d}_measured.bmp"), cv2.IMREAD_GRAYSCALE) for a in az]
    for k in (1, 2):
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)); E = []
        for m in masks: E.append(widths_at_rows(cv2.erode(m, ker))[0])
        add(f"erode_{k}px", f"erosionar la máscara medida {k} px (corrección de borde)", np.stack(E))
    # 5) GrabCut r4/r6/r8 (mismo refinamiento local que TrazoIntake)
    gc_by_radius = {}
    for radius in (4, 6, 8):
        P = []; ious = []
        for i, a in enumerate(az):
            bgr = cv2.imread(str(CAL / "inputs" / f"az{int(a):03d}_input.png")); raw = masks[i] > 127
            gm = ti._grabcut_candidate(bgr, raw, radius)
            P.append(widths_at_rows(gm)[0])
            # IoU del candidato contra alfa en el bbox de la máscara medida; solo diagnóstico de silueta
            gt = cv2.imread(str(CAL / "gt_masks" / f"az{int(a):03d}_alpha.png"), cv2.IMREAD_GRAYSCALE) > 127
            if gm.shape != gt.shape: continue
            ious.append(float((gm & gt).sum()) / max(1, int((gm | gt).sum())))
        P = np.stack(P); gc_by_radius[radius] = (P, float(np.mean(ious)))
        add(f"grabcut_r{radius}", f"GrabCut local r{radius} sobre la máscara BiRefNet cruda (evaluado contra alfa)", P, {"mask_iou_mean_vs_alpha": round(float(np.mean(ious)), 5)})
    # 6) promedio simple crudo + GrabCut r8: se incluye para mostrar si el promedio ciego sirve
    add("raw_plus_grabcut_r8_avg", "promedio simple 50/50 de anchura cruda y GrabCut r8", 0.5 * M + 0.5 * gc_by_radius[8][0])
    # 7) corrección por altura: mediana del sesgo de las OTRAS vistas, LOO
    P = np.zeros_like(M)
    for i in range(len(az)):
        bias_rows = np.median(np.delete(D, i, axis=0), axis=0); P[i] = M[i] - bias_rows
    add("height_bias_LOO", "restar por fila la mediana del sesgo (medido−alfa) de las 23 vistas de entrenamiento; la vista retenida no aporta su verdad", P)
    accepted = [v for v in variants if v["decision"] == "ACEPTADA"]; selected = max(accepted, key=lambda v: v["accuracy_pct"]) if accepted else None
    if not selected or selected["id"] != "height_bias_LOO": raise SystemExit("La regla predefinida no seleccionó height_bias_LOO; no se aplica corrección")
    # perfil final entrenado con todas las 24 vistas; sus métricas in-sample son solo diagnóstico
    bias_all = np.median(D, axis=0).astype(np.float32); mad_all = np.median(np.abs(D - bias_all), axis=0).astype(np.float32)
    corrected_all = M - bias_all; prof_metrics = metrics(corrected_all, G)
    np.savez_compressed(OUT / "HEIGHT_BIAS_PROFILE.npz", height_pct=np.linspace(0, 100, N).astype(np.float32), bias_px=bias_all, mad_px=mad_all, rows_px=np.arange(N, dtype=np.int32))
    (OUT / "HEIGHT_BIAS_PROFILE.json").write_text(json.dumps({"schema": "trazo.height_bias_profile/1", "created_at": now(), "plan": "consenso §24", "source_truth": rel(CAL_REG), "calibration_npz_sha256": sha(CAL_NPZ), "views": 24, "rows": N, "method": "mediana del sesgo (anchura exterior medida − alfa GT) por fila de altura relativa", "loo_validation": selected, "in_sample_metrics_DIAGNOSTIC_ONLY": prof_metrics, "profile_npz": "docs/references/consensus/HEIGHT_BIAS_PROFILE.npz", "limitations": ["Perfil específico de este phantom MPFB T3, fondo sintético, 24 vistas y segmentación BiRefNet local; no es una corrección universal.", "En las referencias reales no hay verdad geométrica: la corrección y el consenso son estimadores provisionales con incertidumbre, no verdad ni validación R1–R6/R7.", "La validación LOO es dentro del mismo phantom; no prueba generalización a otras personas, ropa, fondos o poses."]}, ensure_ascii=False, indent=2), encoding="utf-8")
    exp = {"schema": "trazo.consensus_experiments/1", "generated_at": now(), "truth": "alfa del render RGBA del phantom MP3 T3; anchura exterior a 401 alturas", "metric_definition": "accuracy_pct = 100*(1 − sum|pred−GT|/sum GT) en anchuras exteriores, 24×401 filas con GT>0", "baseline": {**baseline, "mask_iou_mean_vs_alpha": base_iou, "source": "TrazoMeasure BiRefNet local, calibración §21"}, "acceptance_rule": "ACEPTADA solo si reduce mae_px y aumenta accuracy_pct frente a baseline; la decisión se fija antes de aplicar y las variantes que empeoran se conservan como RECHAZADAS", "variants": variants, "selected": selected["id"], "profile_file": "docs/references/consensus/HEIGHT_BIAS_PROFILE.json", "notes": ["No se busca ni se declara 100 % exacto; se cuantifica el error restante.", "Una capa derivada de la misma máscara (densa/topología) no es un estimador independiente y no se promedia como si lo fuera.", "Los pesos del consenso real usan el error sintético de cada candidato; no son una garantía en fotos reales."]}
    (OUT / "EXPERIMENTS.json").write_text(json.dumps(exp, ensure_ascii=False, indent=2), encoding="utf-8")
    # --- consenso real por panel ---
    db = json.loads(DB_PATH.read_text(encoding="utf-8")); mesh = json.loads((ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json").read_text(encoding="utf-8"))
    mesh_by = {(e.get("reference_extra", {}).get("reference_id"), e.get("reference_extra", {}).get("panel_index")): e for e in mesh.get("entries", [])}
    mae_by_candidate = {"raw_local_ai": baseline["mae_px"]}
    for v in variants:
        if v["id"].startswith("grabcut_r"): mae_by_candidate["grabcut_borde_r" + v["id"].split("_r", 1)[1]] = v["mae_px"]
    # el candidato crudo corregido usa su MAE LOO validado; GrabCut usa su MAE sintético respectivo
    raw_mae = float(selected["mae_px"]); panels_json = []; total_high = 0; all_dense_errs = []; all_topo_ok = True
    for pi_, p in enumerate(db.get("panels", [])):
        rid = p["reference_id"]; pi = p["panel_index"]; chosen_path = ROOT / p["chosen_mask"]; raw_path = ROOT / p["raw_mask"]
        c_mask = cv2.imread(str(chosen_path), cv2.IMREAD_GRAYSCALE); r_mask = cv2.imread(str(raw_path), cv2.IMREAD_GRAYSCALE)
        if c_mask is None or r_mask is None: raise SystemExit(f"máscara ilegible panel {rid}/{pi}")
        dn = ROOT / f"docs/references/wireframe_dense/{rid}_panel_{pi}.npz"; dz = np.load(dn); scan_rows = dz["scan_rows"]
        raw_w, _ = widths_at_rows(r_mask, scan_rows); chosen_w, _ = widths_at_rows(c_mask, scan_rows); dense_w = widths_from_run_npz(dz)
        raw_corr = np.maximum(0.0, raw_w - bias_all); candidate = p.get("chosen_candidate", "grabcut_borde_r8"); chosen_mae = mae_by_candidate.get(candidate, raw_mae)
        if candidate == "raw_local_ai":
            consensus = raw_corr.copy(); wr, wc = 1.0, 0.0
        else:
            wr = 1.0 / max(raw_mae, 1e-6); wc = 1.0 / max(float(chosen_mae), 1e-6); consensus = (wr * raw_corr + wc * chosen_w) / (wr + wc)
        spread = np.abs(raw_corr - chosen_w); threshold = 2.0 * float(reg["aggregate"]["boundary_p95_px"]["mean"]) + float(selected["mae_px"])
        high = spread > threshold; total_high += int(high.sum())
        dense_err = float(np.max(np.abs(dense_w - chosen_w))); all_dense_errs.append(dense_err)
        me = mesh_by.get((rid, pi), {}); tchecks = bool(me.get("checks")) and all(bool(v) for v in me.get("checks", {}).values()); all_topo_ok &= tchecks
        npz = OUT / f"{rid}_panel_{pi}_consensus.npz"
        np.savez_compressed(npz, rows_pct=np.linspace(0, 100, N).astype(np.float32), row_y_px=scan_rows.astype(np.int32), raw_outer_width_px=raw_w, chosen_outer_width_px=chosen_w, raw_corrected_width_px=raw_corr, consensus_width_px=consensus.astype(np.float32), spread_px=spread.astype(np.float32), dense_outer_width_px=dense_w)
        pj = {"reference_id": rid, "panel_index": pi, "reference_extra": {"source_name": p.get("label", rid), "reference_id": rid, "panel_index": pi}, "chosen_candidate": candidate, "estimator_weights": {"raw_corrected": round(wr, 5), "chosen": round(wc, 5)}, "mask_agreement": {"mean_abs_raw_vs_chosen_px": round(float(np.mean(np.abs(raw_w - chosen_w))), 4), "max_abs_raw_vs_chosen_px": round(float(np.max(np.abs(raw_w - chosen_w))), 3), "mean_spread_after_cal_px": round(float(spread.mean()), 4), "max_spread_after_cal_px": round(float(spread.max()), 3), "rows_flagged_spread_gt_threshold": int(high.sum()), "flag_threshold_px": round(threshold, 3)}, "mean_consensus_outer_width_px": round(float(consensus.mean()), 3), "structural_checks": {"dense_vs_chosen_outer_max_abs_px": round(dense_err, 5), "topology_checks_pass": bool(tchecks), "annotations_valid": bool((me.get("annotation_validation") or {}).get("valid"))}, "npz": rel(npz)}
        panels_json.append(pj); print("CONSENSUS_PANEL", rid, pi, "raw-chosen mean", pj["mask_agreement"]["mean_abs_raw_vs_chosen_px"], "spread after cal", pj["mask_agreement"]["mean_spread_after_cal_px"], "dense max", round(dense_err, 4), flush=True)
    agg = {"schema": "trazo.consensus_measurements/1", "generated_at": now(), "inputs": {"db": rel(DB_PATH), "calibration": rel(CAL_REG), "profile": "docs/references/consensus/HEIGHT_BIAS_PROFILE.json", "experiments": "docs/references/consensus/EXPERIMENTS.json"}, "panel_count": len(panels_json), "valid_panels": len(panels_json), "rows_per_panel": N, "estimators": {"raw_local_ai": "máscara cruda BiRefNet local medida a las filas del panel", "raw_corrected": "raw − perfil de sesgo por altura validado en LOO sintético", "chosen": "máscara elegida por TrazoIntake", "dense": "ancho exterior derivado de la malla densa (misma máscara elegida; verificación, no estimador independiente)", "topology": "topológica v3.1: verificación estructural/anotaciones, no se usa como estimador de anchura"}, "accuracy": {"baseline_synthetic": baseline, "selected_improvement_LOO": selected, "note": "La exactitud medida es solo contra el alfa del phantom sintético; no es exactitud en las referencias reales ni una garantía de 100 %."}, "summary": {"mean_abs_raw_vs_chosen_px": round(float(np.mean([x["mask_agreement"]["mean_abs_raw_vs_chosen_px"] for x in panels_json])), 4), "max_abs_raw_vs_chosen_px": round(float(np.max([x["mask_agreement"]["max_abs_raw_vs_chosen_px"] for x in panels_json])), 3), "mean_spread_after_cal_px": round(float(np.mean([x["mask_agreement"]["mean_spread_after_cal_px"] for x in panels_json])), 4), "rows_flagged_spread_gt_threshold": int(total_high), "dense_vs_chosen_max_abs_px": round(float(max(all_dense_errs)), 5), "topology_checks_all_pass": bool(all_topo_ok), "experiments_accepted": [v["id"] for v in variants if v["decision"] == "ACEPTADA"], "experiments_rejected": [v["id"] for v in variants if v["decision"] == "RECHAZADA"]}, "panels": panels_json, "limitations": ["En referencias reales no existe alfa/verdad geométrica: no se puede afirmar su exactitud exacta ni 100 %.", "El perfil de sesgo y los pesos se calibraron en un phantom MPFB T3 sintético; cambio de cuerpo, ropa, fondo, iluminación o segmentador exige recalibrar.", "Raw y elegida pueden discrepar; el consenso ponderado no sustituye la máscara elegida ni las mediciones canónicas. Las banderas de discrepancia señalan filas a revisar.", "Densa y elegida son dependientes (misma máscara); su coincidencia 0 px es verificación de integridad, no evidencia independiente de exactitud.", "No es malla 3D ni valida R1–R6/R7; measurement_fit sigue false, R7 0, T8 bloqueado."]}
    (OUT / "CONSENSUS_MEASUREMENTS.json").write_text(json.dumps(agg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("CONSENSUS_OK", json.dumps({"panels": len(panels_json), "accepted": agg["summary"]["experiments_accepted"], "rejected": agg["summary"]["experiments_rejected"], "baseline_accuracy": baseline["accuracy_pct"], "improved_accuracy": selected["accuracy_pct"], "baseline_mae": baseline["mae_px"], "improved_mae": selected["mae_px"], "mean_spread": agg["summary"]["mean_spread_after_cal_px"], "dense_max_err": agg["summary"]["dense_vs_chosen_max_abs_px"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
