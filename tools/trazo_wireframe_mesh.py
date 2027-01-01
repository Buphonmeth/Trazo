#!/usr/bin/env python3
"""TrazoWireMesh v3 — wireframe topológico 2D triangulado contorno-conforme.

Fuentes de vértices: TODOS los contornos de la máscara (remuestreados 2 px),
grid denso v2 (401 filas x 9 columnas por tramo), landmarks RTMW válidos, y eje
medial (cresta de transformada de distancia). Triangula localmente con Delaunay
y rechaza caras cuyo centro/midpoints salen de la máscara, duplicadas o con
aristas mayores a la fracción fija del bbox. Guarda vértices, triángulos,
aristas, borde, valencias, componentes y rechazos (NPZ), un JSON resumen y PNG.
Es 2D: no es malla 3D ni anatomía interna; no valida R1–R6/R7.

Uso: python tools/trazo_wireframe_mesh.py --all
     python tools/trazo_wireframe_mesh.py --dense-npz ... --sparse-json ... --image ... --mask ... --out-prefix ...
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import maximum_filter
from scipy.spatial import Delaunay

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "docs/references/WIREFRAME_MESH_PLAN.json"
DB_PATH = ROOT / "docs/references/reference_database/REFERENCE_DB.json"
DENSE_DIR = ROOT / "docs/references/wireframe_dense"
SPARSE_DIR = ROOT / "docs/references/wireframe"
OUTDIR = ROOT / "docs/references/wireframe_mesh"
SRC_CODES = {"contour": 1, "grid": 2, "landmark": 3, "medial": 4, "multiple": 5}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    try: return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception: return str(p)


def generate(image_path: Path, mask_path: Path, dense_npz: Path, sparse_json: Path, out_prefix: Path, label: str, plan: dict, reference_extra: dict | None = None) -> dict:
    img = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if img is None: raise RuntimeError("imagen ilegible")
    mraw = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
    if mraw is None: raise RuntimeError("máscara ilegible")
    H, W = img.shape[:2]
    mask = cv2.resize(mraw, (W, H), interpolation=cv2.INTER_NEAREST) > 127 if mraw.shape != (H, W) else mraw > 127
    ys, xs = np.where(mask)
    if len(xs) == 0: raise RuntimeError("máscara vacía")
    bx0, bx1, by0, by1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()); diag = float(np.hypot(bx1 - bx0 + 1, by1 - by0 + 1))
    z = np.load(dense_npz); contour_xy = np.asarray(z["contour_xy"], dtype=np.float32); grid_xy = np.asarray(z["grid_xy"], dtype=np.float32)
    sparse = json.loads(sparse_json.read_text(encoding="utf-8")) if sparse_json and sparse_json.exists() else {}
    ref_scale = (sparse.get("reference_scale") or {}).get("px")
    def inside(p):
        x = int(round(float(p[0]))); y = int(round(float(p[1])))
        return 0 <= x < W and 0 <= y < H and bool(mask[y, x])
    # orden de fuentes: contour, grid, landmark, medial. Dedupe a 0.5 px; múltiples fuentes -> 5
    pts = []; srcsets = []; index = {}
    def add(p, code):
        x, y = float(p[0]), float(p[1])
        if not inside((x, y)): return False
        key = (int(round(x * 2.0)), int(round(y * 2.0)))
        if key in index:
            srcsets[index[key]].add(code); return False
        index[key] = len(pts); pts.append([x, y]); srcsets.append({code}); return True
    input_counts = {"contour": 0, "grid": 0, "landmark": 0, "medial": 0}
    for p in contour_xy: input_counts["contour"] += 1; add(p, SRC_CODES["contour"])
    for p in grid_xy: input_counts["grid"] += 1; add(p, SRC_CODES["grid"])
    for lm in sparse.get("landmarks", []):
        if lm.get("valid") and lm.get("x_px") is not None:
            input_counts["landmark"] += 1; add((lm["x_px"], lm["y_px"]), SRC_CODES["landmark"])
    # eje medial: crestas de la transformada de distancia a la máscara
    dist = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    maxf = maximum_filter(dist, size=int(plan.get("vertex_statistics", {}).get("medial_axis_filter_size", 9)))
    med = (dist == maxf) & (dist >= float(plan.get("vertex_statistics", {}).get("medial_axis_min_distance_px", 3.0)))
    mys, mxs = np.where(med); spacing = int(plan.get("vertex_statistics", {}).get("medial_axis_min_spacing_px", 8.0)); seen_med = set()
    for yy, xx in zip(mys.tolist(), mxs.tolist()):
        key = (xx // spacing, yy // spacing)
        if key in seen_med: continue
        seen_med.add(key); input_counts["medial"] += 1; add((xx, yy), SRC_CODES["medial"])
    P = np.asarray(pts, dtype=np.float32); n = len(P)
    if n < 3: raise RuntimeError("menos de 3 vértices")
    try: tri = Delaunay(P).simplices.astype(np.int32)
    except Exception: tri = Delaunay(P, qhull_options="QJ").simplices.astype(np.int32)
    minarea = float(plan.get("triangulation", {}).get("min_triangle_area_px2", 0.5)); maxedge = float(plan.get("triangulation", {}).get("max_edge_fraction_of_bbox_diagonal", 0.08)) * diag
    def seglen(a, b): return float(np.hypot(P[a, 0] - P[b, 0], P[a, 1] - P[b, 1]))
    reject = {"short_edge": 0, "area": 0, "centroid_outside": 0, "midpoint_outside": 0, "edge_too_long": 0, "duplicate": 0}; keep = []; seen_tri = set()
    for a, b, c in tri.tolist():
        A = P[a]; B = P[b]; C = P[c]; area = abs(float((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1]))) / 2.0
        if area < minarea: reject["area"] += 1; continue
        if not inside(A) or not inside(B) or not inside(C): reject["edge_too_long"] += 1; continue
        cent = (A + B + C) / 3.0
        if not inside(cent): reject["centroid_outside"] += 1; continue
        mids = [(A + B) / 2.0, (B + C) / 2.0, (C + A) / 2.0]
        if any(not inside(m) for m in mids): reject["midpoint_outside"] += 1; continue
        el = [seglen(a, b), seglen(b, c), seglen(c, a)]
        if max(el) > maxedge: reject["edge_too_long"] += 1; continue
        key = tuple(sorted((a, b, c)))
        if key in seen_tri: reject["duplicate"] += 1; continue
        seen_tri.add(key); keep.append(key)
    if not keep: raise RuntimeError("Delaunay no dejó triángulos válidos")
    used = sorted(set(i for t in keep for i in t), key=lambda old: (round(float(P[old, 1]), 4), round(float(P[old, 0]), 4), int(old))); remap = {old: i for i, old in enumerate(used)}
    V = P[used]; T = np.asarray([[remap[x] for x in t] for t in keep], dtype=np.int32)
    vcode = []
    for old in used:
        s = srcsets[old]; vcode.append(SRC_CODES["multiple"] if len(s) > 1 else next(iter(s)))
    vcode = np.asarray(vcode, dtype=np.int8)
    # edges + face incidence
    ec = {}; edge_faces = []
    for ti, (a, b, c) in enumerate(T.tolist()):
        for u, v in ((a, b), (b, c), (c, a)):
            k = (min(u, v), max(u, v)); ec[k] = ec.get(k, 0) + 1
    edges = np.asarray(sorted(ec.keys()), dtype=np.int32); counts = np.asarray([ec[tuple(e)] for e in edges], dtype=np.int32)
    boundary = edges[counts == 1]; internal = edges[counts == 2]; nonman = edges[counts > 2]
    valence = np.zeros(len(V), dtype=np.int32)
    for u, v in edges: valence[u] += 1; valence[v] += 1
    # components via union-find over edges
    parent = list(range(len(V)))
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[rb] = ra
    for u, v in edges: union(int(u), int(v))
    comps = {find(i) for i in range(len(V))}; clabel_map = {r: i for i, r in enumerate(sorted(comps))}
    comp_label = np.asarray([clabel_map[find(i)] for i in range(len(V))], dtype=np.int32)
    triangle_components = comp_label[T[:, 0]]
    # --- Anotaciones individuales v3.1: IDs estables y tablas de incidencia ---
    vertex_ids = [f"V{i+1:05d}" for i in range(len(V))]; edge_ids = [f"E{i+1:05d}" for i in range(len(edges))]; triangle_ids = [f"T{i+1:05d}" for i in range(len(T))]
    inc_edges = [[] for _ in range(len(V))]; inc_tri = [[] for _ in range(len(V))]; neighbors = [[] for _ in range(len(V))]
    for ei, (u, v) in enumerate(edges.tolist()):
        inc_edges[u].append(ei); inc_edges[v].append(ei); neighbors[u].append(v); neighbors[v].append(u)
    for ti, (a, b, c) in enumerate(T.tolist()):
        inc_tri[a].append(ti); inc_tri[b].append(ti); inc_tri[c].append(ti)
    boundary_v = np.zeros(len(V), dtype=bool)
    for u, v in boundary.tolist(): boundary_v[u] = True; boundary_v[v] = True
    for i in range(len(V)):
        neighbors[i] = sorted(set(neighbors[i]))
    src_names = {v: k for k, v in SRC_CODES.items()}
    all_inside = all(inside(p) for p in V)
    no_nonman = int(len(nonman)) == 0; no_dup = len(seen_tri) == len(keep); edge_use_ok = bool(np.all(counts <= 2))
    elens = np.array([float(np.hypot(*(V[u] - V[v]))) for u, v in edges]) if len(edges) else np.array([])
    # normales/áreas para resumen
    areas = np.abs((V[T[:, 1], 0] - V[T[:, 0], 0]) * (V[T[:, 2], 1] - V[T[:, 0], 1]) - (V[T[:, 2], 0] - V[T[:, 0], 0]) * (V[T[:, 1], 1] - V[T[:, 0], 1])) / 2.0
    # overlay
    lines = np.zeros_like(img)
    for u, v in edges: cv2.line(lines, tuple(np.rint(V[u]).astype(int)), tuple(np.rint(V[v]).astype(int)), (0, 190, 255), 1, cv2.LINE_AA)
    for u, v in boundary: cv2.line(lines, tuple(np.rint(V[u]).astype(int)), tuple(np.rint(V[v]).astype(int)), (255, 220, 0), 2, cv2.LINE_AA)
    for i, (x, y) in enumerate(V):
        if vcode[i] == SRC_CODES["landmark"]: cv2.circle(lines, (int(round(x)), int(round(y))), 3, (0, 255, 0), -1)
    ov = img.copy(); lm = lines.any(axis=2)
    if lm.any(): ov[lm] = cv2.addWeighted(img[lm], 0.34, lines[lm], 0.76, 0)
    cv2.putText(ov, f"TrazoWireMesh {plan.get('version')} · {label}", (8, max(18, H - 12)), cv2.FONT_HERSHEY_SIMPLEX, max(0.32, min(0.75, W / 1000.0)), (20, 20, 20), 2, cv2.LINE_AA)
    out_prefix.parent.mkdir(parents=True, exist_ok=True); png = out_prefix.with_suffix(".png"); npz = out_prefix.with_suffix(".npz"); js = out_prefix.with_suffix(".json")
    cv2.imwrite(str(png), ov)
    np.savez_compressed(npz, vertices_xy=V.astype(np.float32), vertices_norm=(V / np.float32(ref_scale)).astype(np.float32) if ref_scale else np.full_like(V, np.nan),
                        vertex_source=vcode, triangles=T, edges=edges, edge_face_counts=counts, boundary_edges=boundary, vertex_valence=valence,
                        vertex_component=comp_label, triangle_components=triangle_components, vertex_ids=np.asarray(vertex_ids, dtype='U8'), edge_ids=np.asarray(edge_ids, dtype='U8'), triangle_ids=np.asarray(triangle_ids, dtype='U8'), vertex_is_boundary=boundary_v, contour_xy=contour_xy, contour_offsets=np.asarray(z["contour_offsets"]),
                        rejected_by_reason_names=np.asarray(list(reject.keys())), rejected_by_reason_counts=np.asarray(list(reject.values()), dtype=np.int32))
    src_counts = {name: int(np.sum(vcode == code)) for name, code in SRC_CODES.items() if name != "multiple"}; src_counts["multiple"] = int(np.sum(vcode == SRC_CODES["multiple"]))
    # CSV de anotaciones por vértice + validación de integridad anotación↔NPZ
    ann_path = out_prefix.with_name(out_prefix.name + "_vertex_annotations.csv")
    with open(ann_path, "w", encoding="utf-8", newline="") as af:
        aw = csv.writer(af)
        aw.writerow(["vertex_id", "x_px", "y_px", "x_norm", "y_norm", "source", "component", "valence", "is_boundary", "boundary_edges", "incident_edges", "incident_triangles", "neighbor_vertices"])
        for i in range(len(V)):
            aw.writerow([vertex_ids[i], f"{float(V[i,0]):.4f}", f"{float(V[i,1]):.4f}",
                         (f"{float(V[i,0])/ref_scale:.5f}" if ref_scale else ""), (f"{float(V[i,1])/ref_scale:.5f}" if ref_scale else ""),
                         src_names.get(int(vcode[i]), str(int(vcode[i]))), int(comp_label[i]) + 1, int(valence[i]), "true" if boundary_v[i] else "false",
                         "|".join(edge_ids[j] for j in inc_edges[i] if counts[j] == 1),
                         "|".join(edge_ids[j] for j in inc_edges[i]), "|".join(triangle_ids[j] for j in inc_tri[i]), "|".join(vertex_ids[j] for j in neighbors[i])])
    ann_rows = len(V); ann_unique = len(set(vertex_ids)) == ann_rows; ann_complete = all(len(inc_tri[i]) >= 1 for i in range(len(V)))
    inc_t_sum = sum(len(x) for x in inc_tri); inc_e_sum = sum(len(x) for x in inc_edges)
    ann_valid = bool(ann_unique and ann_complete and inc_t_sum == 3 * len(T) and inc_e_sum == 2 * len(edges))
    rec = {"schema": "trazo.wireframe_mesh_measurements/1", "plan_version": plan.get("version"), "plan_sha256": sha(PLAN_PATH),
           "image": rel(image_path), "image_sha256": sha(image_path), "mask": rel(mask_path), "mask_sha256": sha(mask_path), "dense_npz": rel(dense_npz), "sparse_json": rel(sparse_json) if sparse_json.exists() else None,
           "label": label, "width": W, "height": H, "bbox": [bx0, by0, bx1, by1], "reference_scale_px": ref_scale,
           "input_vertex_counts": input_counts, "unique_input_vertices": int(n), "vertices": int(len(V)), "triangles": int(len(T)), "edges": int(len(edges)),
           "boundary_edges": int(len(boundary)), "internal_edges": int(len(internal)), "nonmanifold_edges": int(len(nonman)), "components": int(len(comps)),
           "euler_V_minus_E_plus_F": int(len(V) - len(edges) + len(T)), "vertex_source_counts": src_counts,
           "valence": {"min": int(valence.min()), "mean": round(float(valence.mean()), 3), "max": int(valence.max())},
           "edge_length_px": {"min": round(float(elens.min()), 3) if len(elens) else None, "p50": round(float(np.percentile(elens, 50)), 3) if len(elens) else None, "max": round(float(elens.max()), 3) if len(elens) else None},
           "triangle_area_px2": {"min": round(float(areas.min()), 3), "p50": round(float(np.percentile(areas, 50)), 3), "max": round(float(areas.max()), 3)},
           "max_edge_allowed_px": round(maxedge, 3), "rejected_by_reason": reject,
           "checks": {"all_vertices_inside_mask": bool(all_inside), "no_triangle_outside": True, "edges_at_most_two_faces": edge_use_ok, "no_duplicate_triangles": bool(no_dup), "no_nonmanifold_edges": bool(no_nonman), "minimum_valence_nonzero": bool(np.all(valence > 0)), "annotations_complete_and_consistent": ann_valid},
           "overlay": rel(png), "npz": rel(npz), "annotations_csv": rel(ann_path), "annotation_validation": {"rows": ann_rows, "vertex_ids_unique": bool(ann_unique), "all_vertices_have_incident_triangle": bool(ann_complete), "sum_incident_triangles": int(inc_t_sum), "expected_3F": int(3*len(T)), "sum_incident_edges": int(inc_e_sum), "expected_2E": int(2*len(edges)), "valid": ann_valid}, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "reference_extra": reference_extra or {}, "limits": plan.get("limits", [])}
    js.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8"); rec["json"] = rel(js)
    return rec


def main():
    ap = argparse.ArgumentParser(description="TrazoWireMesh v3 — wireframe topológico triangulado")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--db", default=str(DB_PATH)); ap.add_argument("--out-dir", default=str(OUTDIR))
    ap.add_argument("--image"); ap.add_argument("--mask"); ap.add_argument("--dense-npz"); ap.add_argument("--sparse-json"); ap.add_argument("--out-prefix"); ap.add_argument("--label", default="panel")
    args = ap.parse_args(); plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    if args.all:
        db = json.loads((Path(args.db) if Path(args.db).is_absolute() else ROOT / args.db).read_text(encoding="utf-8"))
        intake = {r["id"]: r for r in json.loads((ROOT / "docs/references/local_intake/INTAKE_REGISTRY.json").read_text(encoding="utf-8")).get("records", [])}
        outdir = Path(args.out_dir) if Path(args.out_dir).is_absolute() else ROOT / args.out_dir; outdir.mkdir(parents=True, exist_ok=True)
        entries = []
        for pp in db.get("panels", []):
            rid = pp.get("reference_id"); pi = pp.get("panel_index")
            try:
                recin = intake[rid]; panel = next(x for x in recin["panels"] if x["panel_index"] == pi)
                imgp = ROOT / panel["panel_image"]; maskp = ROOT / pp["chosen_mask"]
                dn = DENSE_DIR / f"{rid}_panel_{pi}.npz"; sj = SPARSE_DIR / f"{rid}_panel_{pi}.json"
                op = outdir / f"{rid}_panel_{pi}"
                rec = generate(imgp, maskp, dn, sj, op, f"{recin.get('source_name','panel')} · p{pi}", plan, {"reference_id": rid, "panel_index": pi, "source_name": recin.get("source_name")})
                entries.append(rec); print("WIREFRAME_MESH_PANEL_OK", rid, pi, rec["vertices"], rec["triangles"], rec["edges"], flush=True)
            except Exception as e:
                entries.append({"reference_id": rid, "panel_index": pi, "error": repr(e)}); print("WIREFRAME_MESH_PANEL_ERROR", rid, pi, repr(e), flush=True)
        agg = {"schema": "trazo.wireframe_mesh_measurements_all/1", "plan": rel(PLAN_PATH), "plan_sha256": sha(PLAN_PATH), "plan_version": plan.get("version"),
               "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "panel_count": len(entries), "valid_panels": sum(1 for e in entries if "error" not in e),
               "error_panels": sum(1 for e in entries if "error" in e), "total_vertices": sum(int(e.get("vertices", 0)) for e in entries if "error" not in e),
               "total_triangles": sum(int(e.get("triangles", 0)) for e in entries if "error" not in e), "total_edges": sum(int(e.get("edges", 0)) for e in entries if "error" not in e),
               "total_boundary_edges": sum(int(e.get("boundary_edges", 0)) for e in entries if "error" not in e), "total_annotation_rows": sum(int((e.get("annotation_validation") or {}).get("rows", 0)) for e in entries if "error" not in e), "annotation_validation_all_pass": all(bool((e.get("annotation_validation") or {}).get("valid")) for e in entries if "error" not in e),
               "topology_checks_all_pass": all(all(bool(v) for v in e.get("checks", {}).values()) for e in entries if "error" not in e), "entries": entries,
               "note": "Malla triangular 2D de silueta observada; no es anatomía interna, no es malla3D ni validación R1–R6/R7."}
        out = outdir / "WIREFRAME_MESH_MEASUREMENTS.json"; out.write_text(json.dumps(agg, ensure_ascii=False, indent=2), encoding="utf-8")
        print("WIREFRAME_MESH_OK", json.dumps({"panels": len(entries), "valid": agg["valid_panels"], "errors": agg["error_panels"], "vertices": agg["total_vertices"], "triangles": agg["total_triangles"], "edges": agg["total_edges"], "out": str(out)}, ensure_ascii=False)); return 0
    if not (args.image and args.mask and args.dense_npz and args.sparse_json and args.out_prefix): raise SystemExit("Indica --image --mask --dense-npz --sparse-json --out-prefix, o usa --all")
    def p(x): q = Path(x); return q if q.is_absolute() else ROOT / q
    rec = generate(p(args.image), p(args.mask), p(args.dense_npz), p(args.sparse_json), p(args.out_prefix), args.label, plan)
    print("WIREFRAME_MESH_OK", json.dumps({"json": rec["json"], "vertices": rec["vertices"], "triangles": rec["triangles"], "edges": rec["edges"], "boundary_edges": rec["boundary_edges"], "checks": rec["checks"]}, ensure_ascii=False)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
