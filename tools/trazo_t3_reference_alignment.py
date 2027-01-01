#!/usr/bin/env python
"""Primer cotejo §67: alinea la proyección 2D de T3 a un panel anotado usando 23 landmarks
homólogos por índice semántico (afín + TPS), y mide deformación 2D por triángulo T3.
No modifica T3, no afirma que el TPS sea una verdad 3D ni una homologación de todas las piezas.
Uso: python tools/trazo_t3_reference_alignment.py
"""
from pathlib import Path
import json, csv, hashlib
from datetime import datetime, timezone
import numpy as np
from PIL import Image
import cv2
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt

ROOT = Path(__file__).resolve().parents[1]
T3DIR = ROOT / "docs/references/t3_triangle_annotations/checkpoint_008_front"
OUT = ROOT / "docs/references/reference_adaptation/giro_front_t3_v01"
REF_PANEL = "referencia_giro_3vistas.png · p1"
VALID = {"torso_cabeza": [0, 1, 2, 3, 4, 5, 6, 11, 12], "brazos": [7, 8, 9, 10], "piernas": [13, 14, 15, 16, 17, 18, 19, 20, 21, 22]}

def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def affine_fit(src, dst):
    X = np.column_stack([src, np.ones(len(src))]); coef, *_ = np.linalg.lstsq(X, dst, rcond=None)
    return coef

def tps_fit(src, dst, lam=1e-8):
    mu = src.mean(axis=0); sc = src.std()
    s = (src - mu) / sc
    n = len(s); d2 = ((s[:, None, :] - s[None, :, :]) ** 2).sum(axis=2)
    K = d2 * np.log(d2 + 1e-12)
    P = np.column_stack([np.ones(n), s])
    L = np.zeros((n + 3, n + 3)); L[:n, :n] = K + lam * np.eye(n); L[:n, n:] = P; L[n:, :n] = P.T
    rhs = np.vstack([dst, np.zeros((3, 2))]); sol = np.linalg.solve(L, rhs)
    return {"weights": sol[:n], "poly": sol[n:], "mu": mu, "scale": sc}

def tps_apply(pt, model):
    s = (pt - model["mu"]) / model["scale"]; n = len(model["weights"])
    d2 = ((s[:, None, :] - model["_s"][None, :, :]) ** 2).sum(axis=2); K = d2 * np.log(d2 + 1e-12)
    return K @ model["weights"] + np.column_stack([np.ones(len(s)), s]) @ model["poly"]

def rasterize(pts_px, tris_keep, w, h):
    m = np.zeros((h, w), np.uint8)
    for tri in tris_keep:
        poly = np.round(pts_px[tri] * 8).astype(np.int32)
        cv2.fillPoly(m, [poly], 1, lineType=cv2.LINE_8, shift=3)
    return m.astype(bool)

def iou_stats(pred, ref):
    inter = int((pred & ref).sum()); union = int((pred | ref).sum()); a = int(pred.sum()); b = int(ref.sum())
    return {"iou": round(inter / union, 6) if union else 0.0, "precision_T3_dentro_ref": round(inter / a, 6) if a else 0.0, "recall_T3_cubre_ref": round(inter / b, 6) if b else 0.0, "intersection_px": inter, "union_px": union, "pred_area_px": a, "ref_area_px": b}

def pct(a, qs=(0, 1, 5, 25, 50, 75, 95, 99, 100)):
    return {str(q): float(np.percentile(a, q)) for q in qs}

def main():
    OUT.mkdir(parents=True, exist_ok=True); now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    agg = json.loads((ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json").read_text(encoding="utf-8"))
    entry = next(e for e in agg["entries"] if e["label"] == REF_PANEL)
    ref_npz_path = ROOT / entry["npz"]; ref_json_path = ROOT / entry["sparse_json"]; ref_mesh_json_path = ROOT / entry["json"]
    ref_npz = np.load(ref_npz_path, allow_pickle=False); ref_xy = ref_npz["vertices_xy"].astype(np.float64); ref_tris = ref_npz["triangles"]
    ref_json = json.loads(ref_json_path.read_text(encoding="utf-8")); ref_mesh_json = json.loads(ref_mesh_json_path.read_text(encoding="utf-8"))
    ref_mask_path = ROOT / ref_mesh_json["mask"]; ref_img_path = ROOT / ref_mesh_json["image"]
    ref_mask = np.array(Image.open(ref_mask_path).convert("L")) > 127; Href, Wref = ref_mask.shape
    if (Wref, Href) != (ref_mesh_json["width"], ref_mesh_json["height"]): raise RuntimeError("dims máscara != malla")
    t3z = np.load(T3DIR / "t3_triangle_projection.npz", allow_pickle=False); t3xy = np.stack([t3z["vertices_px"], t3z["vertices_py"]], axis=1).astype(np.float64); tt = t3z["triangles"]; t3ids = t3z["vertex_ids"]; ttids = t3z["triangle_ids"]
    front = t3z["triangle_front_facing"].astype(bool); inframe = t3z["triangle_in_frame"].astype(bool); keep = front & inframe; tris_keep = tt[keep]
    t3lm = json.loads((T3DIR / "t3_landmarks_rtmw.json").read_text(encoding="utf-8"))["points"]; rlm = ref_json["landmarks"]
    t3_by = {int(p["index"]): p for p in t3lm}; r_by = {int(p["index"]): p for p in rlm}
    ids = sorted(set(t3_by) & set(r_by)); valid_ids = [i for i in ids if t3_by[i].get("in_frame", True) and r_by[i].get("valid", False)]
    src = np.array([[float(t3_by[i]["x"]), float(t3_by[i]["y"])] for i in valid_ids]); dst = np.array([[float(r_by[i]["x_px"]), float(r_by[i]["y_px"])] for i in valid_ids])
    if len(valid_ids) != 23: raise RuntimeError(f"Se esperaban23 landmarks válidos, hay {len(valid_ids)}")
    names = [r_by[i]["name"] for i in valid_ids]
    coef = affine_fit(src, dst); aff = np.column_stack([src, np.ones(len(src))]) @ coef
    tps = tps_fit(src, dst); tps["_s"] = (src - tps["mu"]) / tps["scale"]; tps_aff = tps_apply(src, tps)
    res_aff = np.linalg.norm(aff - dst, axis=1); res_tps = np.linalg.norm(tps_aff - dst, axis=1)
    # correspondencias por landmark
    with (OUT / "landmark_correspondences.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["landmark_index", "name", "t3_x_px", "t3_y_px", "ref_x_px", "ref_y_px", "affine_x_px", "affine_y_px", "residual_affine_px", "tps_x_px", "tps_y_px", "residual_tps_px"])
        for k, i in enumerate(valid_ids): wr.writerow([i, names[k], f"{src[k,0]:.5f}", f"{src[k,1]:.5f}", f"{dst[k,0]:.5f}", f"{dst[k,1]:.5f}", f"{aff[k,0]:.5f}", f"{aff[k,1]:.5f}", f"{res_aff[k]:.5f}", f"{tps_aff[k,0]:.5f}", f"{tps_aff[k,1]:.5f}", f"{res_tps[k]:.5f}"])
    aff_xy = np.column_stack([t3xy, np.ones(len(t3xy))]) @ coef; warp_xy = tps_apply(t3xy, tps)
    pred_aff = rasterize(aff_xy, tris_keep, Wref, Href); pred_tps = rasterize(warp_xy, tris_keep, Wref, Href)
    mask_stats = {"affine": iou_stats(pred_aff, ref_mask), "tps_landmarks": iou_stats(pred_tps, ref_mask)}
    # distancias y deformación por triángulo
    signed_inside = distance_transform_edt(ref_mask).astype(np.float64) - distance_transform_edt(~ref_mask).astype(np.float64)
    ref_tree = cKDTree(ref_xy); orig = t3xy[tris_keep]; orig_ref = aff_xy[tris_keep]; war = warp_xy[tris_keep]
    def areas(a):
        return 0.5 * ((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]))
    aorig = areas(orig_ref); awar = areas(war)
    edges = [(0, 1), (1, 2), (2, 0)]
    def lengths(a):
        return np.stack([np.linalg.norm(a[:, b] - a[:, a0], axis=1) for a0, b in edges], axis=1)
    lo = lengths(orig_ref); lw = lengths(war); ratios = lw / lo
    def angles(a):
        ls = lengths(a); out = []
        for k in range(3):
            u = ls[:, (k + 1) % 3]; v = ls[:, (k + 2) % 3]; opp = ls[:, k]; cosv = np.clip((u * u + v * v - opp * opp) / (2 * u * v), -1, 1); out.append(np.degrees(np.arccos(cosv)))
        return np.stack(out, axis=1)
    ang_o = angles(orig_ref); ang_w = angles(war); angled = ang_w - ang_o
    cen = war.mean(axis=1); cen_orig = orig_ref.mean(axis=1)
    sq_dist = np.sum((cen_orig - cen) ** 2, axis=1); signed = signed_inside[np.clip(np.round(cen[:, 1]).astype(int), 0, Href - 1), np.clip(np.round(cen[:, 0]).astype(int), 0, Wref - 1)]
    near_v, near_idx = ref_tree.query(cen)
    flipped = np.sign(aorig) != np.sign(awar); degenerate_w = np.abs(awar) < 1e-6
    # CSV por triángulo T3 real
    with (OUT / "t3_triangle_deformation_2d.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["triangle_id", "v0_id", "v1_id", "v2_id", "orig_centroid_x", "orig_centroid_y", "warped_centroid_x", "warped_centroid_y", "warp_dx", "warp_dy", "orig_area_px2", "warped_area_px2", "area_ratio", "edge01_ratio", "edge12_ratio", "edge20_ratio", "max_abs_angle_change_deg", "orientation_orig_sign", "orientation_warp_sign", "flipped", "degenerate_warp", "inside_ref_mask", "signed_inside_ref_px", "nearest_ref_mesh_vertex_px"])
        for j in range(len(tris_keep)):
            ii = tris_keep[j]; wr.writerow([ttids[np.flatnonzero(keep)[j]], t3ids[ii[0]], t3ids[ii[1]], t3ids[ii[2]], f"{cen_orig[j,0]:.4f}", f"{cen_orig[j,1]:.4f}", f"{cen[j,0]:.4f}", f"{cen[j,1]:.4f}", f"{cen[j,0]-cen_orig[j,0]:.4f}", f"{cen[j,1]-cen_orig[j,1]:.4f}", f"{aorig[j]:.5f}", f"{awar[j]:.5f}", f"{awar[j]/aorig[j]:.6f}", f"{ratios[j,0]:.6f}", f"{ratios[j,1]:.6f}", f"{ratios[j,2]:.6f}", f"{np.max(np.abs(angled[j])):.5f}", int(np.sign(aorig[j])), int(np.sign(awar[j])), bool(flipped[j]), bool(degenerate_w[j]), bool(signed[j] > 0), f"{signed[j]:.4f}", f"{near_v[j]:.4f}"])
    np.savez_compressed(OUT / "t3_reference_alignment.npz", t3_vertices_ref_affine=aff_xy.astype(np.float32), t3_vertices_ref_tps=warp_xy.astype(np.float32), landmark_src_t3=src, landmark_dst_ref=dst, pred_mask_affine=pred_aff.astype(np.uint8), pred_mask_tps=pred_tps.astype(np.uint8), ref_mask=ref_mask.astype(np.uint8), tris_keep=tris_keep, t3_landmark_indices=np.array(valid_ids))
    # overlay: imagen de referencia + malla T3 deformada (cyan) y contorno predicho
    base = Image.open(ref_img_path).convert("RGB").resize((Wref, Href)); b = np.array(base).astype(np.float32); ov = b.copy()
    edges_unique = np.unique(np.sort(np.concatenate([tris_keep[:, [0, 1]], tris_keep[:, [1, 2]], tris_keep[:, [2, 0]]]), axis=1), axis=0)
    for ia, ib_ in edges_unique:
        cv2.line(ov, tuple(np.round(warp_xy[ia]).astype(int)), tuple(np.round(warp_xy[ib_]).astype(int)), (0, 220, 255), 1, cv2.LINE_AA)
    blended = np.clip(0.72 * b + 0.28 * ov, 0, 255).astype(np.uint8); outpng = OUT / "overlay_ref_t3_tps_triangles.png"; Image.fromarray(blended).save(outpng)
    # comparación visual: referencia | aff | tps
    def tint(mask, img):
        a = img.astype(np.float32).copy(); a[mask] = 0.65 * a[mask] + (0.35 * np.array([255, 80, 80])); return np.clip(a, 0, 255).astype(np.uint8)
    tri = np.concatenate([b.astype(np.uint8), tint(pred_aff, b), tint(pred_tps, b)], axis=1); Image.fromarray(tri).save(OUT / "comparison_ref_affine_tps.png")
    # summary
    def group_stats(a):
        out = {}
        for g, inds in VALID.items():
            sel = [valid_ids.index(i) for i in inds if i in valid_ids]; out[g] = {"n": len(sel), "mean_px": round(float(res_aff[sel].mean()), 4), "p95_px": round(float(np.percentile(res_aff[sel], 95)), 4), "max_px": round(float(res_aff[sel].max()), 4)}
        return out
    ar = np.abs(awar) / np.abs(aorig); all_ratios = ratios.ravel(); all_ang_abs = np.abs(angled).ravel()
    summary = {"schema": "trazo.t3_reference_alignment_2d/1", "generated_at": now, "status": "COTEJO_2D_INICIAL_EJECUTADO / CAMPO_TPS_DE_LANDMARKS / HIPOTESIS_2D_NO_APLICADA_3D", "panel": REF_PANEL, "coordinate_space": "IMAGE_2D_PIXEL_REF_287x1024", "sources": {"t3_projection": str((T3DIR / "t3_triangle_projection.npz").relative_to(ROOT)).replace("\\", "/"), "t3_projection_sha256": sha(T3DIR / "t3_triangle_projection.npz"), "t3_landmarks": str((T3DIR / "t3_landmarks_rtmw.json").relative_to(ROOT)).replace("\\", "/"), "ref_mesh_npz": str(ref_npz_path.relative_to(ROOT)).replace("\\", "/"), "ref_mesh_npz_sha256": sha(ref_npz_path), "ref_image": str(ref_img_path.relative_to(ROOT)).replace("\\", "/"), "ref_image_sha256": sha(ref_img_path), "ref_mask": str(ref_mask_path.relative_to(ROOT)).replace("\\", "/"), "ref_mask_sha256": sha(ref_mask_path), "ref_sparse_json": str(ref_json_path.relative_to(ROOT)).replace("\\", "/"), "ref_sparse_json_sha256": sha(ref_json_path)}, "reference_mesh_2d": {"vertices": int(len(ref_xy)), "triangles": int(len(ref_tris)), "foreground_mask_px": int(ref_mask.sum())}, "t3_triangles_tested": int(len(tris_keep)), "t3_triangles_total": int(len(tt)), "correspondences": {"method": "RTMW Wholebody XL local en ambas imágenes; mismo índice y nombre semántico; sin matching por cercanía ni por IDs de vértice", "n_pairs": len(valid_ids), "landmarks": [{"index": i, "name": names[k]} for k, i in enumerate(valid_ids)], "affine_residual_px": {"mean": round(float(res_aff.mean()), 4), "median": round(float(np.median(res_aff)), 4), "p95": round(float(np.percentile(res_aff, 95)), 4), "max": round(float(res_aff.max()), 4), "by_group": group_stats(res_aff)}, "tps_control_residual_px": {"max": float(res_tps.max()), "mean": float(res_tps.mean())}}, "warp_model": {"affine_t3_to_ref_matrix_3x2": coef.tolist(), "tps": "Thin Plate Spline 2D, r² log r²; lambda=1e-8; 23 controles homólogos; interpola los controles (no es medición independiente en los landmarks)"}, "mask_comparison_T3_silhouette_front_facing_vs_reference": mask_stats, "mask_iou_delta_tps_minus_affine": round(mask_stats["tps_landmarks"]["iou"] - mask_stats["affine"]["iou"], 6), "triangle_deformation_after_tps": {"n": int(len(tris_keep)), "area_ratio": pct(ar), "abs_area_ratio_deviation": pct(np.abs(ar - 1.0)), "edge_ratio": pct(all_ratios), "max_abs_angle_change_deg": pct(all_ang_abs), "flipped_count": int(flipped.sum()), "degenerate_warp_count": int(degenerate_w.astype(bool).sum()), "centroid_inside_reference_mask_count": int((signed > 0).sum()), "centroid_inside_reference_mask_fraction": round(float((signed > 0).mean()), 6), "signed_inside_ref_boundary_px": pct(signed), "nearest_ref_mesh_vertex_px": pct(near_v)}, "limits": ["T3 se anota en su cámara fija; el warp afín/TPS es una HIPÓTESIS de deformación 2D inducida por 23 landmarks homólogos, no una deformación 3D aplicada ni una verdad observada por triángulo.", "La referencia frontal viste vestido; la silueta incluye ropa, pelo y tacones. T3 está en pose A con brazos separados; la TPS de landmarks incluye cambio de pose 2D aproximado, no rigging.", "La máscara predicha se obtiene rasterizando triángulos front-facing de T3; la referencia2D se toma de su máscara/NPZ ya existente.", "No se ha aplicado ningún cambio a la malla3D/checkpoint008; R6/R7 no validados, measurement_fit=false."], "files": {"landmark_correspondences": "docs/references/reference_adaptation/giro_front_t3_v01/landmark_correspondences.csv", "triangle_deformation": "docs/references/reference_adaptation/giro_front_t3_v01/t3_triangle_deformation_2d.csv", "alignment_arrays": "docs/references/reference_adaptation/giro_front_t3_v01/t3_reference_alignment.npz", "overlay": "docs/references/reference_adaptation/giro_front_t3_v01/overlay_ref_t3_tps_triangles.png", "comparison": "docs/references/reference_adaptation/giro_front_t3_v01/comparison_ref_affine_tps.png"}, "geometry_changed": False, "checkpoint008_sha256": sha(ROOT / "build/sculpt_sessions/s01/checkpoint_008.blend"), "r6_validated": False, "r7_applied": 0, "measurement_fit": False}
    (OUT / "alignment_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("T3_REFERENCE_ALIGNMENT_OK", json.dumps({"pairs": len(valid_ids), "affine_mean_px": summary["correspondences"]["affine_residual_px"]["mean"], "iou_affine": mask_stats["affine"]["iou"], "iou_tps": mask_stats["tps_landmarks"]["iou"], "iou_delta": summary["mask_iou_delta_tps_minus_affine"], "triangles": int(len(tris_keep)), "flipped": int(flipped.sum()), "inside_frac": summary["triangle_deformation_after_tps"]["centroid_inside_reference_mask_fraction"], "area_ratio_median": summary["triangle_deformation_after_tps"]["area_ratio"]["50"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
