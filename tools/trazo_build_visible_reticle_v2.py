#!/usr/bin/env python3
"""T2 v2 A2: retícula interna visible del T3 rigado actual para las72 vistas.

Construye una observación sintética de retícula a partir del modelo3D verdadero
del banco v1 (no del checkpoint008):
  - clasifica triángulos frontales/traseros por normal y cámara;
  - pinta triángulos frontales lejos->cerca con z-buffer en ids a 2x;
  - una arista de la malla evaluada es visible si sus muestras internas caen en
    triángulos incidentes del z-buffer;
  - las aristas internas excluyen las que están pegadas al contorno silueta.

No modifica T3, banco, observaciones previas, app ni v1. Las salidas van a
docs/references/motor_proporciones/observaciones_v2/internal_reticle/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
OBS = ROOT / "docs/references/motor_proporciones/observaciones_v2"
DEFAULT_OUT = OBS / "internal_reticle"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_OBS = "9e074ca8e5439008e51a3c0b504802145a82d689197b4c5ae431cb332edf5c8a"
K = 2                      # supersampling del z-buffer de ids
N_EDGE_SAMPLES = 7         # muestras interiores por arista
EDGE_VISIBLE_FRAC = 0.5    # mayoría de muestras en superficie incidente
INTERNAL_MIN_DIST = 3.0    # px de distancia al fondo para considerarla interna (evita aristas que rozan el contorno)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p.resolve()).replace("\\", "/")


def load_state_topology(state_ids):
    topo = np.load(BENCH / "topology.npz")
    out = {}
    # geometry truth arrays
    geom = np.load(BENCH / "truth_geometry.npz")
    for sid in state_ids:
        tris = topo[f"triangles__{sid}"].astype(np.int32)
        edges = topo[f"edges__{sid}"].astype(np.int32)
        world = geom[f"{sid}__world_xyz"].astype(np.float64)
        # normales de mundo por triángulo (orientación del winding)
        v0, v1, v2 = world[tris[:, 0]], world[tris[:, 1]], world[tris[:, 2]]
        nrm = np.cross(v1 - v0, v2 - v0)
        nlen = np.linalg.norm(nrm, axis=1)
        cen = (v0 + v1 + v2) / 3.0
        # mapa arista original -> triángulos incidentes
        emap = {}
        te = np.stack([np.sort(tris[:, [0, 1]], axis=1), np.sort(tris[:, [1, 2]], axis=1), np.sort(tris[:, [2, 0]], axis=1)], axis=1)
        # te: T,3,2
        for ti in range(len(tris)):
            for k in range(3):
                key = (int(te[ti, k, 0]), int(te[ti, k, 1]))
                emap.setdefault(key, []).append(ti)
        maxinc = max((len(emap.get((int(a), int(b)), [])) for a, b in edges), default=0)
        inc = np.full((len(edges), maxinc), -1, dtype=np.int32)
        missing = 0
        for ei, (a, b) in enumerate(edges):
            key = (min(int(a), int(b)), max(int(a), int(b)))
            li = emap.get(key, [])
            if not li:
                missing += 1
            inc[ei, : len(li)] = li
        out[sid] = {"triangles": tris, "edges": edges, "world": world, "normals": nrm, "nlen": nlen, "centers": cen, "inc": inc, "max_inc": maxinc, "missing_incident": missing}
    return out


def draw_edge_mask(xy, edges, selected, W, H):
    mask = np.zeros((H, W), dtype=np.uint8)
    a = np.rint(xy[edges[:, 0]]).astype(np.int32)
    b = np.rint(xy[edges[:, 1]]).astype(np.int32)
    for i in selected:
        cv2.line(mask, (int(a[i, 0]), int(a[i, 1])), (int(b[i, 0]), int(b[i, 1])), 255, 1, cv2.LINE_8)
    return mask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT))
    ap.add_argument("--only-case", default=None)
    args = ap.parse_args()
    outdir = Path(args.out_dir).resolve()
    data_dir = outdir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    bench_path = BENCH / "BENCHMARK_MANIFEST.json"
    obs_path = OBS / "OBSERVATION_MANIFEST.json"
    t3_path = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    if sha(bench_path) != EXPECTED_BENCH or sha(obs_path) != EXPECTED_OBS or sha(t3_path) != EXPECTED_T3:
        raise SystemExit("FUENTE_ALTERADA")
    manifest = json.loads(bench_path.read_text(encoding="utf-8"))
    # Para verdad geométrica usamos el manifiesto de benchmark (no el de observaciones).
    state_ids = [s["id"] for s in manifest["states"]]
    topo = load_state_topology(state_ids)
    views = manifest["views"] if args.only_case is None else [v for v in manifest["views"] if v["case_id"] == args.only_case]
    if not views:
        raise SystemExit("VISTA_NO_ENCONTRADA")
    rows = []
    for v in views:
        cid, sid = v["case_id"], v["state_id"]
        st = topo[sid]
        tris, edges, world, nrm, cen, inc = st["triangles"], st["edges"], st["world"], st["normals"], st["centers"], st["inc"]
        T, E = len(tris), len(edges)
        pj = np.load(ROOT / v["projection_npz"])
        xy = pj["vertices_xy"].astype(np.float64)
        H, W = v["camera"]["resolution"][1], v["camera"]["resolution"][0]
        # GT binaria del render.
        gt = cv2.imread(str(BENCH / "masks_gt" / f"{cid}_mask.png"), cv2.IMREAD_GRAYSCALE) > 127
        camloc = np.asarray(v["camera"]["location_world"], dtype=np.float64)
        # Frente/atrás: normal orientada versus dirección hacia cámara.
        tocam = camloc[None, :] - cen
        facing_dot = np.einsum("ij,ij->i", nrm, tocam) / np.maximum(st["nlen"], 1e-30)
        front = facing_dot > 0.0
        # También calculamos orientación 2D firmada para diagnóstico de winding.
        v0, v1, v2 = xy[tris[:, 0]], xy[tris[:, 1]], xy[tris[:, 2]]
        area2 = (v1[:, 0] - v0[:, 0]) * (v2[:, 1] - v0[:, 1]) - (v2[:, 0] - v0[:, 0]) * (v1[:, 1] - v0[:, 1])
        # Profundidad real desde cámara (distancia euclídea; orto cámara, orden
        # equivalente a profundidad de vista). Menor = más cerca.
        vdepth = np.linalg.norm(world - camloc[None, :], axis=1)
        tri_depth = vdepth[tris].mean(axis=1)
        # Z-buffer de ids a K× solo triángulos frontales, lejos->cerca.
        idbig = np.zeros((H * K, W * K), dtype=np.int32)
        front_idx = np.where(front)[0]
        order = front_idx[np.argsort(-tri_depth[front_idx])]
        pts_big = np.rint(xy * K).astype(np.int32)
        pts_big[:, 0] = np.clip(pts_big[:, 0], 0, W * K - 1)
        pts_big[:, 1] = np.clip(pts_big[:, 1], 0, H * K - 1)
        for ti in order:
            tri = pts_big[tris[ti]].reshape(3, 2).astype(np.int32)
            cv2.fillPoly(idbig, [tri], int(ti + 1))
        vis_ids = np.unique(idbig)
        vis_ids = vis_ids[vis_ids > 0] - 1
        # Cobertura z-buffer (subpíxel ×K) vs GT.
        cov = cv2.resize((idbig > 0).astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_AREA) > 127
        inter = int((cov & gt).sum())
        union = int((cov | gt).sum())
        cov_iou = float(inter / union) if union else 0.0
        recall = float(inter / int(gt.sum()))
        gt_dil = cv2.dilate(gt.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1) > 0
        spill_outside_dil = int((cov & ~gt_dil).sum())
        # Muestras interiores de cada arista original.
        a = edges[:, 0]
        b = edges[:, 1]
        tsamp = (np.arange(1, N_EDGE_SAMPLES + 1, dtype=np.float64)) / (N_EDGE_SAMPLES + 1)
        # coords shape E,S
        px = xy[a, 0:1] * (1 - tsamp[None, :]) + xy[b, 0:1] * tsamp[None, :]
        py = xy[a, 1:2] * (1 - tsamp[None, :]) + xy[b, 1:2] * tsamp[None, :]
        bix = np.clip(np.rint(px * K).astype(np.int32), 0, W * K - 1)
        biy = np.clip(np.rint(py * K).astype(np.int32), 0, H * K - 1)
        sample_ids = idbig[biy, bix] - 1  # E,S; -1 si fondo
        matches = np.zeros((E, N_EDGE_SAMPLES), dtype=bool)
        for j in range(inc.shape[1]):
            tj = inc[:, j]
            valid = tj >= 0
            matches[valid] |= sample_ids[valid] == tj[valid, None]
        frac = matches.mean(axis=1)
        visible_edge = frac >= EDGE_VISIBLE_FRAC
        # Distancia del punto medio de la arista al fondo de la máscara GT.
        # Distancia de cada píxel de foreground (gt=True=1) al fondo (0).
        # cv2.distanceTransform mide distancia al cero más cercano.
        bgdist = cv2.distanceTransform(gt.astype(np.uint8), cv2.DIST_L2, 5)
        midx = np.clip(np.rint((xy[a, 0] + xy[b, 0]) * 0.5).astype(np.int32), 0, W - 1)
        midy = np.clip(np.rint((xy[a, 1] + xy[b, 1]) * 0.5).astype(np.int32), 0, H - 1)
        middist = bgdist[midy, midx]
        is_internal = visible_edge & (middist >= INTERNAL_MIN_DIST)
        vis_idx = np.where(visible_edge)[0].astype(np.int32)
        int_idx = np.where(is_internal)[0].astype(np.int32)
        bd_idx = np.where(visible_edge & ~is_internal)[0].astype(np.int32)
        vis_mask = draw_edge_mask(xy, edges, vis_idx, W, H)
        int_mask = draw_edge_mask(xy, edges, int_idx, W, H)
        # Contamos píxeles de la retícula interna dentro/fuera de GT y GT+1.
        impx = int((int_mask > 0).sum())
        in_gt = int(((int_mask > 0) & gt).sum())
        in_dil = int(((int_mask > 0) & gt_dil).sum())
        out_gt = impx - in_gt
        out_dil = impx - in_dil
        inside_frac = float(in_gt / impx) if impx else 0.0
        # buffer de número de píxeles visibles por triángulo (a resolución K×).
        counts = np.bincount(idbig.ravel(), minlength=T + 1).astype(np.int32)
        tri_vis_px = counts[1:]
        npz_path = data_dir / f"{cid}.npz"
        np.savez_compressed(
            npz_path,
            front_facing_triangle_ids=np.where(front)[0].astype(np.int32),
            visible_triangle_ids=vis_ids.astype(np.int32),
            triangle_visible_pixel_count=tri_vis_px,
            visible_edge_indices=vis_idx,
            internal_visible_edge_indices=int_idx,
            boundary_visible_edge_indices=bd_idx,
            edge_visibility_fraction=frac.astype(np.float32),
            edge_mid_distance_to_background_px=middist.astype(np.float32),
            visible_edge_mask=vis_mask,
            internal_visible_edge_mask=int_mask,
            coverage_mask=(cov.astype(np.uint8) * 255),
        )
        row = {
            "case_id": cid,
            "state_id": sid,
            "azimuth_deg": int(v["azimuth_deg"]),
            "split": v["split"],
            "resolution": [W, H],
            "triangles_total": int(T),
            "triangles_front_facing": int(front.sum()),
            "triangles_back_facing": int((~front).sum()),
            "triangles_visible": int(len(vis_ids)),
            "edges_total": int(E),
            "edges_visible": int(len(vis_idx)),
            "edges_internal_visible": int(len(int_idx)),
            "edges_boundary_visible": int(len(bd_idx)),
            "edges_visible_fraction_of_total": round(float(len(vis_idx) / E), 6),
            "max_incident_triangles_on_mesh_edges": int(inc.shape[1]),
            "edges_without_incident_triangles": int(st["missing_incident"]),
            "coverage_iou_vs_gt": round(cov_iou, 8),
            "coverage_recall_inside_gt": round(recall, 8),
            "coverage_pixels_outside_gt_dilated1px": int(spill_outside_dil),
            "coverage_pixels": int(cov.sum()),
            "gt_pixels": int(gt.sum()),
            "internal_mask_pixels": int(impx),
            "internal_mask_pixels_inside_gt": in_gt,
            "internal_mask_fraction_inside_gt": round(inside_frac, 8),
            "internal_mask_pixels_outside_gt": int(out_gt),
            "internal_mask_pixels_outside_gt_dilated1px": int(out_dil),
            "foreground_triangle_pixel_sum": int(cov.sum()),
            "npz": rel(npz_path),
            "npz_sha256": sha(npz_path),
        }
        rows.append(row)
        print("RETICLE_VIEW", cid, "front", int(front.sum()), "visTri", len(vis_ids), "visEdges", len(vis_idx), "internal", len(int_idx), "covIoU", round(cov_iou, 5), "recall", round(recall, 5), "inside", round(inside_frac, 5), "elapsed", round(time.time() - t0, 1), flush=True)
    elapsed = round(time.time() - t0, 2)
    # Demo visual: cuatro vistas con render + aristas internas visibles (cian) y borde visible (amarillo).
    demo_ids = ["S00_base__az000", "S02_caderas_llenas__az060", "S03_piernas_llenas__az090", "S05_global_compacto__az180"] if args.only_case is None else [args.only_case]
    tiles = []
    for cid in demo_ids:
        row = next((r for r in rows if r["case_id"] == cid), None)
        if row is None:
            continue
        sid = row["state_id"]
        vv = next(v for v in manifest["views"] if v["case_id"] == cid)
        rgba = np.asarray(Image.open(ROOT / vv["render_rgba"]).convert("RGBA"))
        af = rgba[:, :, 3:4].astype(np.float32) / 255.0
        bg = np.array([28.0, 34.0, 44.0], np.float32)[None, None, :]
        rgb = np.clip(rgba[:, :, :3].astype(np.float32) * af + bg * (1 - af), 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        data = np.load(ROOT / row["npz"])
        # Para dibujar sin recargar el npz grande usamos los índices y topo.
        xy = np.load(ROOT / vv["projection_npz"])["vertices_xy"]
        ed = topo[sid]["edges"]
        # boundary amarillo tenue, internal cian
        for i in data["boundary_visible_edge_indices"]:
            aa, bb = xy[ed[i, 0]], xy[ed[i, 1]]
            cv2.line(bgr, tuple(np.rint(aa).astype(int)), tuple(np.rint(bb).astype(int)), (70, 190, 230), 1, cv2.LINE_AA)
        for i in data["internal_visible_edge_indices"]:
            aa, bb = xy[ed[i, 0]], xy[ed[i, 1]]
            cv2.line(bgr, tuple(np.rint(aa).astype(int)), tuple(np.rint(bb).astype(int)), (255, 230, 50), 1, cv2.LINE_AA)
        cv2.putText(bgr, f"{cid} | visible internal edges {row['edges_internal_visible']} / {row['edges_total']}", (8, 742), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (238,242,248), 1, cv2.LINE_AA)
        tiles.append(bgr)
    demo_path = outdir / "DEMO_RETICULA_INTERNA.png"
    if len(tiles) == 4:
        cv2.imwrite(str(demo_path), cv2.vconcat([cv2.hconcat(tiles[0:2]), cv2.hconcat(tiles[2:4])]))
    elif len(tiles) == 1:
        cv2.imwrite(str(outdir / "demo_single.png"), tiles[0])

    # Validación R1-R6 (si full run; only-case devuelve parcial pero mismas fórmulas).
    checks = {}
    full = args.only_case is None and len(rows) == 72
    r1 = full and all(r["resolution"] == [512, 768] and r["triangles_total"] == 26756 and r["edges_total"] == 26756 for r in rows) and all(r["npz_sha256"] for r in rows)
    # reabrir para finitud y no truth filt? geometry arrays finitos
    finite_ok = True
    for r in rows:
        q = np.load(ROOT / r["npz"])
        if not np.isfinite(q["edge_visibility_fraction"]).all() or not np.isfinite(q["edge_mid_distance_to_background_px"]).all():
            finite_ok = False
    r1 = r1 and finite_ok
    checks["R1_cobertura_datos"] = {"pass": bool(r1), "views": len(rows), "expected_views": 72, "finite": finite_ok, "uses_checkpoint008_csv": False}
    r2 = bool(rows) and all(r["coverage_recall_inside_gt"] >= 0.99 and r["coverage_pixels_outside_gt_dilated1px"] == 0 and r["coverage_iou_vs_gt"] >= 0.97 for r in rows)
    checks["R2_zbuffer_vs_gt"] = {"pass": bool(r2), "recall_min": min((r["coverage_recall_inside_gt"] for r in rows), default=None), "recall_threshold": 0.99, "iou_min": min((r["coverage_iou_vs_gt"] for r in rows), default=None), "iou_threshold": 0.97, "outside_dilated_max": max((r["coverage_pixels_outside_gt_dilated1px"] for r in rows), default=None)}
    r3 = full and all(r["triangles_front_facing"] > 0 and r["triangles_back_facing"] > 0 and 0 < r["triangles_visible"] < r["triangles_total"] and 0 < r["edges_visible"] < r["edges_total"] and r["edges_internal_visible"] > 0 for r in rows)
    checks["R3_oclusion_efectiva"] = {"pass": bool(r3), "all_have_front_and_back": all(r["triangles_front_facing"] > 0 and r["triangles_back_facing"] > 0 for r in rows) if rows else False, "all_have_partial_visible_triangles": all(0 < r["triangles_visible"] < r["triangles_total"] for r in rows) if rows else False, "all_have_partial_visible_edges": all(0 < r["edges_visible"] < r["edges_total"] for r in rows) if rows else False, "min_internal_visible_edges": min((r["edges_internal_visible"] for r in rows), default=None)}
    r4 = bool(rows) and all(r["internal_mask_fraction_inside_gt"] >= 0.99 and r["internal_mask_pixels_outside_gt_dilated1px"] == 0 for r in rows)
    checks["R4_aristas_internas_dentro_silueta"] = {"pass": bool(r4), "inside_fraction_min": min((r["internal_mask_fraction_inside_gt"] for r in rows), default=None), "threshold": 0.99, "pixels_outside_gt_dilated1_max": max((r["internal_mask_pixels_outside_gt_dilated1px"] for r in rows), default=None)}
    r5 = full and all(0 < r["edges_internal_visible"] < r["edges_visible"] for r in rows)
    checks["R5_reticula_no_solo_contorno"] = {"pass": bool(r5), "all_internal_gt_0_and_lt_visible": all(0 < r["edges_internal_visible"] < r["edges_visible"] for r in rows) if rows else False, "min_internal": min((r["edges_internal_visible"] for r in rows), default=None), "max_internal": max((r["edges_internal_visible"] for r in rows), default=None)}
    # R6 manifiesto/hashes + fuentes intactas.
    hash_ok = all((ROOT / r["npz"]).exists() and sha(ROOT / r["npz"]) == r["npz_sha256"] for r in rows)
    src_ok = sha(t3_path) == EXPECTED_T3 and sha(bench_path) == EXPECTED_BENCH and sha(obs_path) == EXPECTED_OBS
    r6 = bool(hash_ok and src_ok and full)
    checks["R6_manifiesto_e_integridad"] = {"pass": bool(r6), "npz_hash_all_match": hash_ok, "sources_unchanged": src_ok, "views": len(rows)}
    result = "PASA" if all(c["pass"] for c in checks.values()) else ("PARCIAL_SMOKE" if not full else "FALLA")
    summary = {"schema": "trazo.reticle_visible_v2.validation/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": result, "checks_passed": sum(1 for c in checks.values() if c["pass"]), "checks_total": len(checks), "checks": checks}
    (outdir / "VALIDACION_RETICULA.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if full:
        manifest_out = {"schema": "trazo.observations_v2.internal_reticle/1", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source_benchmark_manifest": "docs/references/motor_proporciones/benchmark_v01/BENCHMARK_MANIFEST.json", "source_benchmark_manifest_sha256": EXPECTED_BENCH, "parent_observation_manifest": "docs/references/motor_proporciones/observaciones_v2/OBSERVATION_MANIFEST.json", "parent_observation_manifest_sha256": EXPECTED_OBS, "t3_source_sha256": EXPECTED_T3, "parameters": {"zbuffer_supersampling": K, "edge_samples_internal": N_EDGE_SAMPLES, "edge_visible_fraction_min": EDGE_VISIBLE_FRAC, "internal_min_midpoint_distance_to_background_px": INTERNAL_MIN_DIST, "front_face_test": "dot(normal_world, camera_location - triangle_center) > 0", "sort": "triangulos frontales lejos->cerca por distancia media a camara; ids z-buffer", "triangulation_source": "topology.npz triangles__<state> evaluada real por estado del T3 rigado actual"}, "views": rows, "summary": {"views": len(rows), "mean_visible_edges": float(np.mean([r["edges_visible"] for r in rows])), "mean_internal_visible_edges": float(np.mean([r["edges_internal_visible"] for r in rows])), "min_internal_visible_edges": min(r["edges_internal_visible"] for r in rows), "max_internal_visible_edges": max(r["edges_internal_visible"] for r in rows), "mean_coverage_iou": float(np.mean([r["coverage_iou_vs_gt"] for r in rows])), "min_coverage_iou": min(r["coverage_iou_vs_gt"] for r in rows), "min_internal_inside_fraction": min(r["internal_mask_fraction_inside_gt"] for r in rows), "demo": rel(demo_path)}, "limits": ["Observacion sintetica construida desde la geometria verdadera del mismo T3; no es una extraccion directa de una retícula en un video real.", "La visibilidad usa z-buffer de ids aproximado (sin interpolación de profundidad por píxel dentro del triángulo); puede tener pequeños errores en siluetas internas muy oblicuas. Validada contra máscara GT.", "Las aristas internas excluyen las cercanas al contorno global por distancia al fondo≥1,5px; otras líneas de oclusión sí pueden estar dentro de la silueta.", "No válida R1–R6/R7 ni measurement_fit; T3 activo de desarrollo NO APROBADO."], "elapsed_s": elapsed}
        (outdir / "RETICLE_MANIFEST.json").write_text(json.dumps(manifest_out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("RETICLE_DONE", json.dumps({"result": result, "checks_passed": summary["checks_passed"], "checks_total": summary["checks_total"], "views": len(rows), "elapsed": elapsed}, ensure_ascii=False), flush=True)
    return 0 if result == "PASA" else (0 if result == "PARCIAL_SMOKE" else 1)


if __name__ == "__main__":
    raise SystemExit(main())
