#!/usr/bin/env python
"""Trazo — reauditoría tras corregir los hallazgos MED-01…MED-05."""
from __future__ import annotations
import csv, hashlib, json
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/references/measurement_audit"
AL = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01"
PC = ROOT / "docs/references/pose_carving"


def main():
    src = {n: (ROOT / "tools" / n).read_text(encoding="utf-8") for n in ["trazo_t3_reference_alignment.py", "trazo_regularized_pilot.py", "trazo_carve_normalized.py", "trazo_carve_sync_frames.py", "trazo_constrained_deform.py", "trazo_dense_interior_landmarks.py"]}
    checks = {
        "MED-01_alignment_same_space": ("orig_ref = aff_xy[tris_keep]" in src["trazo_t3_reference_alignment.py"] and "aorig = areas(orig_ref)" in src["trazo_t3_reference_alignment.py"] and "lo = lengths(orig_ref)" in src["trazo_t3_reference_alignment.py"] and "ang_o = angles(orig_ref)" in src["trazo_t3_reference_alignment.py"]),
        "MED-02_pilot_same_space": ("base_area=areas(base[tk])" in src["trazo_regularized_pilot.py"] and "orig_area=areas(orig_tri)" not in src["trazo_regularized_pilot.py"]),
        "MED-03a_carve_spans": ("xv.min()" in src["trazo_carve_normalized.py"] and "fp[z,np.clip(cx+xs_i[sel]" not in src["trazo_carve_normalized.py"]),
        "MED-03b_sync_spans": ("for z in np.unique(zz)" in src["trazo_carve_sync_frames.py"] and "for z,y,x in zip(zz,yy,xx)" not in src["trazo_carve_sync_frames.py"]),
        "MED-04_generator_reserves_seed_ids": ("seed_ref_idx" in src["trazo_dense_interior_landmarks.py"] and "used_ref_idx = set(seed_ref_idx.tolist()) | set(refcontour_idx.tolist())" in src["trazo_dense_interior_landmarks.py"] and "t3seed_idx = used_t3[cKDTree(xy[used_t3]).query(src1)[1]].astype(int)" in src["trazo_dense_interior_landmarks.py"]),
        "MED-05_solver_no_uncalibrated_area_threshold": ("valid=(flips==0 and iou>=.6171)" in src["trazo_constrained_deform.py"] and "NO_USADO_PENDIENTE_CALIBRAR_UMBRALES" in src["trazo_constrained_deform.py"]),
    }
    align = json.loads((AL / "alignment_summary.json").read_text(encoding="utf-8"))
    pilot = json.loads((AL / "regularized_pilot/regularized_field_choice.json").read_text(encoding="utf-8"))
    carve = json.loads((PC / "carving_norm_v01/normalized_voxel_summary.json").read_text(encoding="utf-8"))
    sync = json.loads((PC / "carving_sync_v02/sync_normalized_carving_summary.json").read_text(encoding="utf-8"))
    solver = json.loads((AL / "constrained_pilot/constrained_solver_result.json").read_text(encoding="utf-8"))
    dense = json.loads((AL / "regularized_dense_v02/dense_filtered_retest_summary.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader((AL / "interior_dense/all_dense_landmark_correspondences.csv").open(encoding="utf-8")))
    meas = list(csv.DictReader((AL / "interior_dense/landmarks_measurement_set.csv").open(encoding="utf-8")))
    ct3 = Counter(r["t3_vertex_id"] for r in rows); cref = Counter(r["ref_vertex_id"] for r in rows)
    mt3 = Counter(r["t3_vertex_id"] for r in meas); mref = Counter(r["ref_vertex_id"] for r in meas)
    mrefdup = [k for k, v in mref.items() if v > 1]
    # Recomprobación independiente del área del TPS inicial en un mismo espacio.
    z = np.load(AL / "t3_reference_alignment.npz", allow_pickle=False)
    def area(a): return .5 * ((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
    tri = z["tris_keep"]; ab = area(z["t3_vertices_ref_affine"][tri]); aw = area(z["t3_vertices_ref_tps"][tri]); rat = np.abs(aw) / np.abs(ab)
    t3sha = hashlib.sha256((ROOT / "build/sculpt_sessions/s01/checkpoint_008.blend").read_bytes()).hexdigest()
    recheck = {"schema": "trazo.measurement_audit_postfix/1", "status": "REAUDITORIA_POST_FIX", "checks": checks, "all_code_checks_pass": all(checks.values()), "resolved_values": {"alignment_area_ratio_same_space": {"median": float(np.median(rat)), "p95": float(np.percentile(rat, 95)), "p99": float(np.percentile(rat, 99)), "flips": int((np.sign(aw) != np.sign(ab)).sum())}, "alignment_reported_median": align["triangle_deformation_after_tps"]["area_ratio"]["50"], "pilot_status_after_fix": pilot.get("status"), "pilot_area_ratio_semantics": "same reference space; see grid", "carve_iou_after_fix": carve["reprojection_iou"], "sync_iou_after_fix": sync["reprojection_iou_vs_consensus"], "dense_after_fix": dense.get("best_by_iou"), "solver_status_after_fix": solver.get("status"), "solver_criteria": solver.get("criteria_predeclared"), "solver_flips": solver.get("final", {}).get("flips")}, "id_uniqueness": {"all_rows": len(rows), "auto_interior": sum(r["kind"] == "AUTO_INTERIOR" for r in rows), "all_t3_duplicate_excess": sum(v - 1 for v in ct3.values() if v > 1), "all_ref_duplicate_excess": sum(v - 1 for v in cref.values() if v > 1), "measurement_rows": len(meas), "measurement_t3_duplicate_excess": sum(v - 1 for v in mt3.values() if v > 1), "measurement_ref_duplicate_excess": sum(v - 1 for v in mref.values() if v > 1), "measurement_ref_duplicate_ids": mrefdup, "explicacion": "El ID de referencia repetido restante es entre una semilla RTMW y un contorno previos; corresponde a un mapeo aproximado de la misma zona, no a un interior nuevo ni a un duplicado de entrenamiento T3. Los interiores nuevos ya no colisionan."}, "t3_sha256": t3sha, "t3_intact": t3sha == "59d51fe2ab3807a5487abd08afe519ae18c3ee452f2a211774afb29b2f488a8a", "remaining": ["El ref ID V05960 sigue repetido entre RTMW_SEED L00022 y CONTOUR CL00145, ambos previos; no se borró porque son correspondencias previas distintas del mismo punto anatómico aproximado.", "La auditoría de fórmulas no valida R1–R7 ni la base; measurement_fit=false."]}
    (OUT / "AUDIT_MEDICION_20261222_POSTFIX.json").write_text(json.dumps(recheck, ensure_ascii=False, indent=2), encoding="utf-8")
    md = ["# Reauditoría post-fix — 2026-12-22", "", "**Código corregido:** " + ("sí" if recheck["all_code_checks_pass"] else "NO") + ".", "", "## Comprobaciones", ""]
    for k, v in checks.items(): md.append(f"- `{k}`: `{v}`")
    md += ["", "## Salidas regeneradas", "", f"- TPS inicial área mediana recalculada: `{np.median(rat):.4f}`, p95 `{np.percentile(rat,95):.4f}`, flips `{int((np.sign(aw)!=np.sign(ab)).sum())}`.", f"- TPS regularizado: `{pilot.get('status')}`.", f"- Carving normalizado IoU: `{carve['reprojection_iou']}`.", f"- Carving sincronizado IoU: `{sync['reprojection_iou_vs_consensus']}`.", f"- TPS denso 918: `{dense.get('best_by_iou',{}).get('918_filtradas_unicas')}`.", f"- Solver: `{solver.get('status')}`, flips `{solver.get('final',{}).get('flips')}`.", f"- Medición: {len(meas)} filas; duplicados T3 `{sum(v-1 for v in mt3.values() if v>1)}`; duplicados ref `{sum(v-1 for v in mref.values() if v>1)}` ({mrefdup}).", "", "## Pendiente real", "", "V05960 entre RTMW_SEED y CONTOUR previos sigue repetido por mapeo aproximado; no se borró. La base anatómica no está validada; T3 intacto; R6/R7 no validados; measurement_fit=false."]
    (OUT / "AUDIT_MEDICION_20261222_POSTFIX.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("MEASUREMENT_AUDIT_POSTFIX", json.dumps({"all_code_checks_pass": recheck["all_code_checks_pass"], "checks": checks, "alignment_median": float(np.median(rat)), "measurement_rows": len(meas), "t3dup": sum(v - 1 for v in mt3.values() if v > 1), "refdup": sum(v - 1 for v in mref.values() if v > 1), "t3_intact": recheck["t3_intact"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
