#!/usr/bin/env python
"""Trazo — auditoría de mediciones recientes (reproduce y registra hallazgos).

No modifica mallas. Recalcula el ratio de área del TPS inicial en referencia y
revisa fórmulas/unidades en scripts y valores guardados que puedan inducir a error.
"""
from __future__ import annotations
import csv, hashlib, json
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/references/measurement_audit"
AL = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01"
PC = ROOT / "docs/references/pose_carving"


def areas(a):
    return .5 * ((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))


def pct(v):
    return {"min": float(np.min(v)), "p05": float(np.percentile(v, 5)), "median": float(np.median(v)), "mean": float(np.mean(v)), "p95": float(np.percentile(v, 95)), "p99": float(np.percentile(v, 99)), "max": float(np.max(v))}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    align = np.load(AL / "t3_reference_alignment.npz", allow_pickle=False)
    tri = align["tris_keep"]
    base = align["t3_vertices_ref_affine"]; tps = align["t3_vertices_ref_tps"]
    abase = areas(base[tri]); atps = areas(tps[tri])
    ratio_same = np.abs(atps) / np.abs(abase)
    align_summary = json.loads((AL / "alignment_summary.json").read_text(encoding="utf-8"))
    align_area_old = align_summary["triangle_deformation_after_tps"]["area_ratio"]
    src_align = (ROOT / "tools/trazo_t3_reference_alignment.py").read_text(encoding="utf-8")
    src_pilot = (ROOT / "tools/trazo_regularized_pilot.py").read_text(encoding="utf-8")
    src_carve = (ROOT / "tools/trazo_carve_normalized.py").read_text(encoding="utf-8")
    src_sync = (ROOT / "tools/trazo_carve_sync_frames.py").read_text(encoding="utf-8")
    # duplicados de correspondencias
    allrows = list(csv.DictReader((AL / "interior_dense/all_dense_landmark_correspondences.csv").open(encoding="utf-8")))
    meas = list(csv.DictReader((AL / "interior_dense/landmarks_measurement_set.csv").open(encoding="utf-8")))
    c_all_t3 = Counter(r["t3_vertex_id"] for r in allrows); c_all_ref = Counter(r["ref_vertex_id"] for r in allrows)
    c_meas_t3 = Counter(r["t3_vertex_id"] for r in meas); c_meas_ref = Counter(r["ref_vertex_id"] for r in meas)
    dup_cross = [k for k, n in c_all_ref.items() if n > 1]
    dup_meas_ref = [k for k, n in c_meas_ref.items() if n > 1]
    sync = json.loads((PC / "carving_sync_v02/sync_normalized_carving_summary.json").read_text(encoding="utf-8"))
    calib = json.loads((PC / "calibrated_v01/calibration_summary.json").read_text(encoding="utf-8"))
    dense = json.loads((AL / "regularized_dense_v02/dense_filtered_retest_summary.json").read_text(encoding="utf-8"))
    old_carve = json.loads((PC / "carving_norm_v01/normalized_voxel_summary.json").read_text(encoding="utf-8"))
    t3sha = hashlib.sha256((ROOT / "build/sculpt_sessions/s01/checkpoint_008.blend").read_bytes()).hexdigest()
    findings = [
        {"id": "MED-01", "severity": "ALTA", "area": "trazo_t3_reference_alignment.py: areas(orig) en fuente T3 vs areas(war) en referencia", "evidence": "aorig=areas(orig); awar=areas(war) en el script; area_ratio guardado con píxeles de dos espacios", "stored_old": align_area_old, "corrected_same_space": pct(ratio_same), "corrected_flips": int((np.sign(atps) != np.sign(abase)).sum()), "impact": "Ratios .595/.418 y percentiles de área del TPS inicial no son comparables como deformación local.", "conclusion_changes": False, "why": "La hipótesis inicial sigue rechazada por IoU .6171 y13 flips; el detalle de área debe reemplazarse por el rango corregido."},
        {"id": "MED-02", "severity": "ALTA", "area": "trazo_regularized_pilot.py area ratio", "evidence": "orig_area=areas(orig_tri) en T3 fuente y war_area=areas(warp[tk]) en referencia; ar=abs(war_area)/abs(orig_area)", "impact": "Criterio y valores de área del piloto §67.10 no son válidos en ese espacio.", "conclusion_changes": False, "why": "El reintento §71 con el conjunto filtrado y comparación en espacio de referencia tampoco halló λ que cumpla; se conserva RECHAZADO."},
        {"id": "MED-03", "severity": "ALTA", "area": "trazo_carve_normalized.py y trazo_carve_sync_frames.py", "evidence": "La reproyección pinta solo posiciones de vóxeles con paso4 y deja huecos; no rellena intervalos ocupados por fila.", "impact": "IoU guardados .4908/.5001/.4440 y .2208/.2489/.2011 estaban artificialmente bajos.", "corrected_values": {"calibrated_baseline": calib["baseline"], "calibrated_best": calib["best"], "sync_filled_spans": sync.get("reprojection_iou_vs_consensus_filled_spans")}, "stale_record": old_carve.get("reprojection_iou"), "conclusion_changes": True, "why": "Los valores corregidos son mucho más altos (media calibrada .9426); la conclusión de que la silueta promete no puede sostenerse con los IoU viejos. La base sigue sin validación anatómica/R6/R7.", "remediation": "Los cálculos corregidos están en trazo_multiview_calibrate.py y en el campo filled_spans; los scripts viejos aún conservan el defecto y el resumen antiguo no se actualizó."},
        {"id": "MED-04", "severity": "MEDIA", "area": "ID de correspondencias densas", "evidence": {"all_rows": len(allrows), "t3_vertex_id_duplicado_count": sum(v - 1 for v in c_all_t3.values() if v > 1), "ref_vertex_id_duplicado_count": sum(v - 1 for v in c_all_ref.values() if v > 1), "measurement_rows": len(meas), "measurement_t3_duplicados": sum(v - 1 for v in c_meas_t3.values() if v > 1), "measurement_ref_duplicados": sum(v - 1 for v in c_meas_ref.values() if v > 1), "measurement_ref_duplicado_ids": dup_meas_ref}, "impact": "Candidatos interiores podían colisionar con semillas RTMW; se excluyeron19 interiores por colisión. Queda un ref ID repetido entre RTMW_SEED y CONTOUR previos por mapeo aproximado.", "remediation": "Filtro aplicado en landmarks_measurement_set.csv (919 filas); el generador trazo_dense_interior_landmarks.py aún produce el CSV combinado con colisiones y requiere corrección."},
        {"id": "MED-05", "severity": "MEDIA", "area": "criterio de área del solver restringido", "evidence": "trazo_constrained_deform.py usa r=(sign*areas_at(pos,tk))/abs_a en píxeles T3 (mismo espacio), pero los umbrales .75/2 procedían del piloto con ratio incomparable.", "impact": "El criterion de área del solver no tiene una justificación calibrada; su fallo por56 flips no cambia.", "conclusion_changes": False, "remediation": "No usar los umbrales como referencia hasta recalibrarlos en espacio consistente."}
    ]
    audit = {"schema": "trazo.measurement_audit/1", "status": "AUDITORIA_CON_ERRORES_CONFIRMADOS / CORRECCIONES PARCIALES / BASE NO VALIDADA", "generated_at": "2026-12-22", "source_t3_sha256": t3sha, "t3_sha_expected": "59d51fe2ab3807a5487abd08afe519ae18c3ee452f2a211774afb29b2f488a8a", "t3_intact": t3sha == "59d51fe2ab3807a5487abd08afe519ae18c3ee452f2a211774afb29b2f488a8a", "alignment_recalculated_same_space": {"n_triangles": int(len(tri)), "area_ratio_same_space": pct(ratio_same), "flipped_signs": int((np.sign(atps) != np.sign(abase)).sum()), "old_reported_area_ratio": align_area_old}, "dense_retest_best_by_iou": dense.get("best_by_iou"), "checks": {"alignment_cross_space_ratio_detected": "aorig = areas(orig); awar = areas(war)" in src_align, "pilot_cross_space_ratio_detected": "orig_area=areas(orig_tri)" in src_pilot and "ar=np.abs(war_area)/np.abs(orig_area)" in src_pilot, "old_carve_sparse_projection_detected": "fp[z,np.clip(cx+xs_i[sel]" in src_carve, "sync_sparse_projection_detected": "for z,y,x in zip(zz,yy,xx)" in src_sync, "old_carve_summary_stale": old_carve.get("reprojection_iou") == {"front": 0.49081364829396323, "lateral": 0.5000596401405673, "back": 0.44396210613662385}}, "findings": findings, "not_concluded": ["No se valida R1–R6/R7; auditoría de fórmulas no es aprobación anatómica.", "STATE_AUDIT documental no detecta estas fórmulas.", "No se modificó T3 ni la malla WIP."]}
    (OUT / "AUDIT_MEDICION_20261222.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    md = ["# Auditoría de medición — 2026-12-22", "", "**Estado:** errores confirmados; correcciones parciales; base NO validada.", "", "## Hallazgos", ""]
    for f in findings:
        md += [f"### {f['id']} — severidad {f['severity']}", f"- **Área:** {f['area']}", f"- **Evidencia:** {f['evidence']}", f"- **Impacto:** {f['impact']}", f"- **¿Cambia la conclusión?** {f.get('conclusion_changes')}. {f.get('why','')}", f"- **Remediación:** {f.get('remediation','')}", ""]
    md += ["## Verificación", "", f"- T3 SHA actual: `{t3sha}`; intacto: `{audit['t3_intact']}`.", f"- TPS inicial ratio de área corregido en referencia: mediana `{pct(ratio_same)['median']:.4f}`, p95 `{pct(ratio_same)['p95']:.4f}`, p99 `{pct(ratio_same)['p99']:.4f}`, flips `{audit['alignment_recalculated_same_space']['flipped_signs']}`.", f"- Conteo de vóxeles y T3 verificado previamente; tests/audit de estado se ejecutan aparte.", "", "## Límites", "", "Esta auditoría verifica fórmulas y registros; no convierte el activo en base aprobada. `measurement_fit=false`, R6/R7 no validados, T3 intacto."]
    (OUT / "AUDIT_MEDICION_20261222.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("MEASUREMENT_AUDIT_OK", json.dumps({"alignment_ratio_median_corrected": pct(ratio_same)["median"], "alignment_ratio_p95_corrected": pct(ratio_same)["p95"], "alignment_flips": audit["alignment_recalculated_same_space"]["flipped_signs"], "checks": audit["checks"], "measurement_dup_t3": sum(v - 1 for v in c_meas_t3.values() if v > 1), "measurement_dup_ref": sum(v - 1 for v in c_meas_ref.values() if v > 1), "t3_intact": audit["t3_intact"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
