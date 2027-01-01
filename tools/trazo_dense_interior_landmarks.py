#!/usr/bin/env python
"""Trazo — densificación automática de correspondencias interiores 2D.

A partir de las 264 correspondencias actuales (23 RTMW + 241 contorno), ajusta un
TPS inverso referencia→T3, busca el vértice T3 frontal real más cercano para cada
vértice interior de la rejilla 2D de referencia, impone uno-a-uno y mide error de
predicción y de ida y vuelta. NO son landmarks anatómicos verificados ni verdad 3D.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "tools"))
from trazo_regularized_pilot import fit_tps, apply_tps

OUT = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01/interior_dense"
REF_NPZ = ROOT / "docs/references/wireframe_mesh/referencia_giro_3vistas_8bf6850033_panel_1.npz"
T3_NPZ = ROOT / "docs/references/t3_triangle_annotations/checkpoint_008_front/t3_triangle_projection.npz"
AL = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01"
TOL = 10.0
LAM = 0.01

def region_for(y):
    return "torso_upper" if y < 500 else ("abdomen_pelvis" if y < 650 else "legs_feet")



def main():
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(T3_NPZ, allow_pickle=False)
    xy = np.stack([z["vertices_px"], z["vertices_py"]], axis=1).astype(float)
    ids = np.array([str(x) for x in z["vertex_ids"]])
    tk = z["triangles"][z["triangle_front_facing"].astype(bool) & z["triangle_in_frame"].astype(bool)]
    used_t3 = np.unique(tk)
    r = np.load(REF_NPZ, allow_pickle=True)
    rxy = r["vertices_xy"].astype(float)
    rids = np.array([str(x) for x in r["vertex_ids"]])
    rboundary = r["vertex_is_boundary"].astype(bool)
    al = np.load(AL / "t3_reference_alignment.npz", allow_pickle=False)
    src1 = al["landmark_src_t3"].astype(float)
    dst1 = al["landmark_dst_ref"].astype(float)
    contour = list(csv.DictReader((AL / "dense_contour/contour_landmarks_registered.csv").open(encoding="utf-8")))
    src2 = np.array([[float(q["t3_original_x_px"]), float(q["t3_original_y_px"])] for q in contour])
    dst2 = np.array([[float(q["ref_boundary_x_px"]), float(q["ref_boundary_y_px"])] for q in contour])
    src = np.vstack([src1, src2]); dst = np.vstack([dst1, dst2])
    fwd = fit_tps(src, dst, LAM)
    inv = fit_tps(dst, src, LAM)
    # IDs existentes que no se deben duplicar.
    # Vecinos frontales y de referencia que se usan TAMBIÉN al escribir las semillas.
    t3seed_idx = used_t3[cKDTree(xy[used_t3]).query(src1)[1]].astype(int)
    ref_tree = cKDTree(rxy)
    seed_ref_idx = ref_tree.query(dst1)[1].astype(int)
    cand_c = list(csv.DictReader((AL / "dense_contour/contour_landmark_candidates.csv").open(encoding="utf-8")))
    t3contour_idx = np.array([int(next(q["t3_vertex_index"] for q in cand_c if q["candidate_id"] == row["candidate_id"])) for row in contour])
    refcontour_idx = np.array([int(np.where(rids == row["ref_boundary_vertex_id"])[0][0]) for row in contour])
    used_t3_idx = set(t3seed_idx.tolist()) | set(t3contour_idx.tolist())
    used_ref_idx = set(seed_ref_idx.tolist()) | set(refcontour_idx.tolist())
    candidates = np.where(~rboundary)[0]
    pred = apply_tps(rxy[candidates], inv)
    tree = cKDTree(xy[used_t3])
    dist, local = tree.query(pred, k=1)
    actual_idx = used_t3[local]
    order = np.argsort(dist)
    accepted = []
    for k in order:
        if dist[k] > TOL: break
        ti = int(actual_idx[k]); ri = int(candidates[k])
        if ti in used_t3_idx or ri in used_ref_idx: continue
        rt = float(np.linalg.norm(apply_tps(xy[ti][None, :], fwd)[0] - rxy[ri]))
        if rt > TOL: continue
        used_t3_idx.add(ti); used_ref_idx.add(ri)
        accepted.append({"landmark_id": f"LI{len(accepted)+1:05d}", "status": "AUTO_INTERIOR_NO_VERIFICADO", "anatomical_region_ref": region_for(float(rxy[ri, 1])), "anatomical_label_verified": False, "ref_vertex_index": ri, "ref_vertex_id": rids[ri], "ref_x_px": float(rxy[ri, 0]), "ref_y_px": float(rxy[ri, 1]), "t3_vertex_index": ti, "t3_vertex_id": ids[ti], "t3_x_px": float(xy[ti, 0]), "t3_y_px": float(xy[ti, 1]), "inverse_prediction_error_px": float(dist[k]), "roundtrip_error_px": rt})
    with (OUT / "interior_landmark_candidates.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(accepted[0]) if accepted else ["landmark_id", "status"])
        w.writeheader(); w.writerows(accepted)
    # correspondencias combinadas, incluyendo las 264 actuales con tipo e IDs.
    # semillas: buscar su vértice de referencia más cercano para trazabilidad, no se inventa mapeo semántico.
    rows = []
    for i in range(len(src1)):
        rj = int(seed_ref_idx[i]); tj = int(t3seed_idx[i])
        rows.append({"pair_id": f"L{i+1:05d}", "kind": "RTMW_SEED", "anatomical_region_ref": region_for(float(dst1[i, 1])), "anatomical_label_verified": False, "t3_vertex_id": ids[tj], "ref_vertex_id": rids[rj], "t3_x_px": src1[i, 0], "t3_y_px": src1[i, 1], "ref_x_px": dst1[i, 0], "ref_y_px": dst1[i, 1], "inverse_prediction_error_px": "", "roundtrip_error_px": ""})
    for i, q in enumerate(contour):
        rows.append({"pair_id": q["landmark_id"], "kind": "CONTOUR", "anatomical_region_ref": q.get("region_ref", region_for(float(q["ref_boundary_y_px"]))), "anatomical_label_verified": False, "t3_vertex_id": q["t3_vertex_id"], "ref_vertex_id": q["ref_boundary_vertex_id"], "t3_x_px": q["t3_original_x_px"], "t3_y_px": q["t3_original_y_px"], "ref_x_px": q["ref_boundary_x_px"], "ref_y_px": q["ref_boundary_y_px"], "inverse_prediction_error_px": "", "roundtrip_error_px": q.get("distance_px", "")})
    for q in accepted:
        rows.append({"pair_id": q["landmark_id"], "kind": "AUTO_INTERIOR", "anatomical_region_ref": q["anatomical_region_ref"], "anatomical_label_verified": False, "t3_vertex_id": q["t3_vertex_id"], "ref_vertex_id": q["ref_vertex_id"], "t3_x_px": q["t3_x_px"], "t3_y_px": q["t3_y_px"], "ref_x_px": q["ref_x_px"], "ref_y_px": q["ref_y_px"], "inverse_prediction_error_px": q["inverse_prediction_error_px"], "roundtrip_error_px": q["roundtrip_error_px"]})
    with (OUT / "all_dense_landmark_correspondences.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    t3acc = np.array([q["t3_vertex_index"] for q in accepted], int); refacc = np.array([q["ref_vertex_index"] for q in accepted], int)
    np.savez_compressed(OUT / "all_dense_landmark_correspondences.npz", t3_xy=np.array([[float(q["t3_x_px"]), float(q["t3_y_px"])] for q in rows]), ref_xy=np.array([[float(q["ref_x_px"]), float(q["ref_y_px"])] for q in rows]), t3_index=np.array([int(np.argmin(np.linalg.norm(xy - np.array([float(q["t3_x_px"]), float(q["t3_y_px"])]), axis=1))) for q in rows]), kind=np.array([q["kind"] for q in rows]), interior_t3_index=t3acc, interior_ref_index=refacc, interior_t3_vertex_ids=np.array([q["t3_vertex_id"] for q in accepted]), interior_ref_vertex_ids=np.array([q["ref_vertex_id"] for q in accepted]))
    errs = np.array([q["inverse_prediction_error_px"] for q in accepted], float); rts = np.array([q["roundtrip_error_px"] for q in accepted], float)
    reg = {"schema": "trazo.dense_interior_landmarks/1", "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": "CANDIDATOS_INTERIORES_AUTOMATICOS_NO_VERIFICADOS / NO_APLICADO_A_MALLA", "method": f"TPS inverso ref→T3 λ={LAM}; vecino T3 frontal real; uno-a-uno; umbral{TOL}px; error ida-vuelta≤{TOL}px", "source": {"ref_npz": str(REF_NPZ.relative_to(ROOT)).replace("\\", "/"), "ref_sha256": hashlib.sha256(REF_NPZ.read_bytes()).hexdigest(), "t3_npz": str(T3_NPZ.relative_to(ROOT)).replace("\\", "/"), "t3_sha256": hashlib.sha256(T3_NPZ.read_bytes()).hexdigest()}, "reference_vertices_total": int(len(rxy)), "reference_interior_vertices": int(len(candidates)), "existing_correspondences": {"rtmw_seed": len(src1), "contour": len(src2), "total": len(src)}, "auto_interior_added": len(accepted), "combined_total": len(rows), "errors_px": {"inverse_prediction_median": float(np.median(errs)) if len(errs) else None, "inverse_prediction_p95": float(np.percentile(errs, 95)) if len(errs) else None, "roundtrip_median": float(np.median(rts)) if len(rts) else None, "roundtrip_p95": float(np.percentile(rts, 95)) if len(rts) else None}, "coverage": {"reference_vertices_with_any_landmark_pct": round(100.0 * (len(src2) + len(accepted)) / len(rxy), 2), "reference_interior_matched_pct": round(100.0 * len(accepted) / max(1, len(candidates)), 2)}, "anatomical_labels": {"scheme": "region_for(ref_y_px): y<500 torso_upper; y<650 abdomen_pelvis; resto legs_feet", "interior_counts": {k: sum(1 for q in accepted if q["anatomical_region_ref"] == k) for k in ["torso_upper", "abdomen_pelvis", "legs_feet"]}, "combined_counts": {k: sum(1 for q in rows if q["anatomical_region_ref"] == k) for k in ["torso_upper", "abdomen_pelvis", "legs_feet"]}, "verified": False, "note": "Etiqueta geométrica gruesa; no es diagnóstico anatómico ni marca verificada."}, "limitations": ["Correspondencias automáticas derivadas del TPS actual: no son landmarks anatómicos verificados ni ground truth independiente.", "El error ida-vuelta mide consistencia del registro, no precisión anatómica; puede ser circular si se reajusta el mismo TPS.", "No toca T3 ni valida R1–R7; measurement_fit=false."], "geometry_changed": False, "measurement_fit": False, "r7_applied": 0}
    (OUT / "interior_dense_registry.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("INTERIOR_DENSE_OK", json.dumps({"existing": len(src), "interior_ref_total": int(len(candidates)), "auto_interior_added": len(accepted), "combined": len(rows), "errors": reg["errors_px"], "coverage": reg["coverage"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
