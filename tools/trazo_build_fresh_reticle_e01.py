#!/usr/bin/env python3
"""E2: retícula interna visible para el corpus fresco E01 (144 vistas).

Mismo método A2 congelado (K=2,7 muestras, fracción≥.5, distancia interna≥3px);
solo cambia el banco a benchmark_fresco_E01. No modifica observaciones_v2 ni T3.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
FRESH = MOTOR / "benchmark_fresco_E01"
OUT = MOTOR / "observaciones_frescas_E01/internal_reticle"
DATA = OUT / "data"
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import trazo_build_visible_reticle_v2 as base

EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_FRESH_MANIFEST = "f0e2972de571165a827e0d4eab23fe96c363648a3d087d6242234ce9de257d14"
K = base.K
N = base.N_EDGE_SAMPLES
FRAC = base.EDGE_VISIBLE_FRAC
DIST = base.INTERNAL_MIN_DIST


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT)).replace("\\", "/")


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    mp = FRESH / "FRESH_CORPUS_MANIFEST.json"
    if sha(mp) != EXPECTED_FRESH_MANIFEST:
        raise SystemExit("MANIFIESTO_FRESCO_CAMBIADO")
    manifest = json.loads(mp.read_text(encoding="utf-8"))
    views = manifest["views"]
    ids = [s["id"] for s in manifest["states"]]
    if len(views) != 144 or len(ids) != 12:
        raise SystemExit("VISTAS_FRESCAS_INESPERADAS")
    t3 = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    if sha(t3) != EXPECTED_T3:
        raise SystemExit("T3_CAMBIADO")
    base.BENCH = FRESH
    topo = base.load_state_topology(ids)
    rows = []
    for v in views:
        cid, sid = v["case_id"], v["state_id"]
        st = topo[sid]
        tris, edges, world, nrm, cen, inc = st["triangles"], st["edges"], st["world"], st["normals"], st["centers"], st["inc"]
        T, E = len(tris), len(edges)
        pj = np.load(ROOT / v["projection_npz"])
        xy = pj["vertices_xy"].astype(np.float64)
        H, W = v["camera"]["resolution"][1], v["camera"]["resolution"][0]
        gt = cv2.imread(str(ROOT / v["mask_gt"]), cv2.IMREAD_GRAYSCALE) > 127
        camloc = np.asarray(v["camera"]["location_world"], dtype=np.float64)
        tocam = camloc[None, :] - cen
        facing_dot = np.einsum("ij,ij->i", nrm, tocam) / np.maximum(st["nlen"], 1e-30)
        front = facing_dot > 0.0
        vdepth = np.linalg.norm(world - camloc[None, :], axis=1)
        tri_depth = vdepth[tris].mean(axis=1)
        idbig = np.zeros((H * K, W * K), dtype=np.int32)
        front_idx = np.where(front)[0]
        order = front_idx[np.argsort(-tri_depth[front_idx])]
        pts_big = np.rint(xy * K).astype(np.int32)
        pts_big[:, 0] = np.clip(pts_big[:, 0], 0, W * K - 1)
        pts_big[:, 1] = np.clip(pts_big[:, 1], 0, H * K - 1)
        for ti in order:
            cv2.fillPoly(idbig, [pts_big[tris[ti]].reshape(3, 2).astype(np.int32)], int(ti + 1))
        vis_ids = np.unique(idbig)
        vis_ids = vis_ids[vis_ids > 0] - 1
        cov = cv2.resize((idbig > 0).astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_AREA) > 127
        inter = int((cov & gt).sum())
        union = int((cov | gt).sum())
        iou = float(inter / union) if union else 0.0
        recall = float(inter / int(gt.sum()))
        gt_dil = cv2.dilate(gt.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1) > 0
        spill = int((cov & ~gt_dil).sum())
        a, b = edges[:, 0], edges[:, 1]
        tsamp = np.arange(1, N + 1, dtype=np.float64) / (N + 1)
        px = xy[a, 0:1] * (1 - tsamp[None, :]) + xy[b, 0:1] * tsamp[None, :]
        py = xy[a, 1:2] * (1 - tsamp[None, :]) + xy[b, 1:2] * tsamp[None, :]
        bix = np.clip(np.rint(px * K).astype(np.int32), 0, W * K - 1)
        biy = np.clip(np.rint(py * K).astype(np.int32), 0, H * K - 1)
        sample_ids = idbig[biy, bix] - 1
        matches = np.zeros((E, N), dtype=bool)
        for j in range(inc.shape[1]):
            tj = inc[:, j]
            valid = tj >= 0
            matches[valid] |= sample_ids[valid] == tj[valid, None]
        frac = matches.mean(axis=1)
        visible_edge = frac >= FRAC
        bgdist = cv2.distanceTransform(gt.astype(np.uint8), cv2.DIST_L2, 5)
        midx = np.clip(np.rint((xy[a, 0] + xy[b, 0]) * 0.5).astype(np.int32), 0, W - 1)
        midy = np.clip(np.rint((xy[a, 1] + xy[b, 1]) * 0.5).astype(np.int32), 0, H - 1)
        middist = bgdist[midy, midx]
        is_internal = visible_edge & (middist >= DIST)
        vis_idx = np.where(visible_edge)[0].astype(np.int32)
        int_idx = np.where(is_internal)[0].astype(np.int32)
        bd_idx = np.where(visible_edge & ~is_internal)[0].astype(np.int32)
        vis_mask = base.draw_edge_mask(xy, edges, vis_idx, W, H)
        int_mask = base.draw_edge_mask(xy, edges, int_idx, W, H)
        impx = int((int_mask > 0).sum())
        in_gt = int(((int_mask > 0) & gt).sum())
        in_dil = int(((int_mask > 0) & gt_dil).sum())
        out_gt = impx - in_gt
        out_dil = impx - in_dil
        inside_frac = float(in_gt / impx) if impx else 0.0
        counts = np.bincount(idbig.ravel(), minlength=T + 1).astype(np.int32)
        npz_path = DATA / f"{cid}.npz"
        np.savez_compressed(npz_path, front_facing_triangle_ids=np.where(front)[0].astype(np.int32), visible_triangle_ids=vis_ids.astype(np.int32), triangle_visible_pixel_count=counts[1:], visible_edge_indices=vis_idx, internal_visible_edge_indices=int_idx, boundary_visible_edge_indices=bd_idx, edge_visibility_fraction=frac.astype(np.float32), edge_mid_distance_to_background_px=middist.astype(np.float32), visible_edge_mask=vis_mask, internal_visible_edge_mask=int_mask, coverage_mask=cov.astype(np.uint8) * 255)
        row = {"case_id": cid, "state_id": sid, "azimuth_deg": int(v["azimuth_deg"]), "split": v["split"], "resolution": [W, H], "triangles_total": int(T), "triangles_front_facing": int(front.sum()), "triangles_back_facing": int((~front).sum()), "triangles_visible": int(len(vis_ids)), "edges_total": int(E), "edges_visible": int(len(vis_idx)), "edges_internal_visible": int(len(int_idx)), "edges_boundary_visible": int(len(bd_idx)), "coverage_iou_vs_gt": round(iou, 8), "coverage_recall_inside_gt": round(recall, 8), "coverage_pixels_outside_gt_dilated1px": int(spill), "internal_mask_pixels": int(impx), "internal_mask_pixels_inside_gt": in_gt, "internal_mask_fraction_inside_gt": round(inside_frac, 8), "internal_mask_pixels_outside_gt_dilated1px": int(out_dil), "npz": rel(npz_path), "npz_sha256": sha(npz_path)}
        rows.append(row)
        print("FRESH_RETICLE_VIEW", cid, "edges", len(vis_idx), "internal", len(int_idx), "recall", round(recall, 6), "IoU", round(iou, 6), "inside", round(inside_frac, 6), "elapsed", round(time.time() - t0, 1), flush=True)
    # Demo en cuatro estados frescos variados.
    demo_ids = ["F05_global_ancho__az000", "F06_global_estrecho__az060", "F10_cadera_redonda_gluteos__az090", "F12_desafio_controlado_extremos__az180"]
    tiles = []
    for cid in demo_ids:
        row = next(r for r in rows if r["case_id"] == cid)
        vv = next(v for v in views if v["case_id"] == cid)
        rgba = np.asarray(Image.open(ROOT / vv["render_rgba"]).convert("RGBA"))
        af = rgba[:, :, 3:4].astype(np.float32) / 255.0
        bg = np.array([30.0, 34.0, 42.0], np.float32)[None, None, :]
        rgb = np.clip(rgba[:, :, :3].astype(np.float32) * af + bg * (1 - af), 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        data = np.load(ROOT / row["npz"])
        xy = np.load(ROOT / vv["projection_npz"])["vertices_xy"]
        ed = topo[row["state_id"]]["edges"]
        for i in data["boundary_visible_edge_indices"]:
            aa, bb = xy[ed[i, 0]], xy[ed[i, 1]]
            cv2.line(bgr, tuple(np.rint(aa).astype(int)), tuple(np.rint(bb).astype(int)), (70, 190, 230), 1, cv2.LINE_AA)
        for i in data["internal_visible_edge_indices"]:
            aa, bb = xy[ed[i, 0]], xy[ed[i, 1]]
            cv2.line(bgr, tuple(np.rint(aa).astype(int)), tuple(np.rint(bb).astype(int)), (255, 230, 50), 1, cv2.LINE_AA)
        cv2.putText(bgr, f"{cid} | internal visible edges {row['edges_internal_visible']} / {row['edges_total']}", (8, 742), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (238, 242, 248), 1, cv2.LINE_AA)
        tiles.append(bgr)
    demo_path = OUT / "DEMO_RETICULA_FRESCA_E01.png"
    cv2.imwrite(str(demo_path), cv2.vconcat([cv2.hconcat(tiles[0:2]), cv2.hconcat(tiles[2:4])]))
    # Validación E2.
    recmin = min(r["coverage_recall_inside_gt"] for r in rows)
    ioumin = min(r["coverage_iou_vs_gt"] for r in rows)
    spillmax = max(r["coverage_pixels_outside_gt_dilated1px"] for r in rows)
    inside_min = min(r["internal_mask_fraction_inside_gt"] for r in rows)
    outmax = max(r["internal_mask_pixels_outside_gt_dilated1px"] for r in rows)
    internal_min = min(r["edges_internal_visible"] for r in rows)
    internal_max = max(r["edges_internal_visible"] for r in rows)
    all_ok = bool(len(rows) == 144 and all(r["resolution"] == [512, 768] and r["triangles_total"] == 26756 and r["edges_total"] == 26756 for r in rows) and recmin >= 0.99 and ioumin >= 0.97 and spillmax == 0 and inside_min >= 0.99 and outmax == 0 and internal_min > 0 and all(0 < r["edges_internal_visible"] < r["edges_visible"] for r in rows))
    validation = {"schema": "trazo.fresh_E01.reticle_validation/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": "PASA" if all_ok else "FALLA", "views_ok": sum(1 for r in rows if r["resolution"] == [512, 768] and r["triangles_total"] == 26756), "views_total": len(rows), "thresholds": {"recall_min": 0.99, "iou_min": 0.97, "internal_inside_fraction_min": 0.99, "spill_max": 0}, "metrics": {"recall_min": recmin, "iou_min": ioumin, "spill_max": spillmax, "internal_inside_fraction_min": inside_min, "internal_outside_dilated_max": outmax, "internal_edges_min": internal_min, "internal_edges_max": internal_max}, "source_fresh_manifest_sha256": sha(mp), "t3_sha256": sha(t3), "method": "same frozen A2 algorithm: K=2,7 samples, frac>=.5, midpoint distance>=3px; geometry/truth fresh T3", "rows": rows}
    vp = OUT / "VALIDACION_RETICULA_E01.json"
    vp.write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    fresh_reticle_manifest = {"schema": "trazo.fresh_E01.reticle_manifest/1", "created_at_utc": validation["generated_at_utc"], "parent_fresh_corpus_manifest": rel(mp), "parent_fresh_corpus_manifest_sha256": sha(mp), "t3_sha256": sha(t3), "source_raw_index_sha256": manifest["source_raw_index_sha256"], "parameters": {"zbuffer_supersampling": K, "edge_samples_internal": N, "edge_visible_fraction_min": FRAC, "internal_min_midpoint_distance_to_background_px": DIST}, "summary": {"views": len(rows), "views_ok": validation["views_ok"], "result": validation["result"], "recall_min": recmin, "iou_min": ioumin, "internal_inside_fraction_min": inside_min, "internal_edges_min": internal_min, "internal_edges_max": internal_max, "demo": rel(demo_path)}, "views": rows, "temporal": "fresh E01"}
    fmp = OUT / "FRESH_RETICLE_MANIFEST.json"
    fmp.write_text(json.dumps(fresh_reticle_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FRESH_RETICLE_DONE", json.dumps({"result": validation["result"], "views": len(rows), "metrics": validation["metrics"], "manifest": rel(fmp), "manifest_sha": sha(fmp), "elapsed": round(time.time() - t0, 2)}, ensure_ascii=False), flush=True)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
