#!/usr/bin/env python3
"""TrazoWireDense — malla densa 2D que sigue el contorno real de la máscara.

Genera por panel:
  - 401 filas uniformes sobre el bbox visible;
  - para cada fila, TODOS los tramos [x0,x1] de la máscara (brazos/piernas separados);
  - 9 vértices u=0..1 por tramo (x=x0+u*(x1-x0)) = muchos puntos de medición;
  - TODOS los contornos de la máscara remuestreados cada 2 px de longitud de arco;
  - aristas longitudinales entre filas consecutivas con solapamiento suficiente;
  - NPZ con arrays completos + JSON resumen + PNG overlay.
No es malla 3D ni anatomía interna: sigue la silueta observada (ropa/pelo/pose).
Uso: python tools/trazo_wireframe_dense.py --all
     python tools/trazo_wireframe_dense.py --image p.png --mask m.bmp --out-prefix build/.../p
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "docs/references/WIREFRAME_DENSE_PLAN.json"
DB_PATH = ROOT / "docs/references/reference_database/REFERENCE_DB.json"
INTAKE_REG = ROOT / "docs/references/local_intake/INTAKE_REGISTRY.json"
SPARSE_DIR = ROOT / "docs/references/wireframe"
OUTDIR = ROOT / "docs/references/wireframe_dense"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    try: return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception: return str(p)


def runs_of(row: np.ndarray) -> list[tuple[int, int]]:
    a = np.r_[False, row.astype(bool), False].astype(np.int8); d = np.diff(a)
    starts = np.where(d == 1)[0]; ends = np.where(d == -1)[0] - 1
    return [(int(s), int(e)) for s, e in zip(starts, ends)]


def resample_contour(contour: np.ndarray, step_px: float = 2.0):
    pts = contour.reshape(-1, 2).astype(np.float64)
    if len(pts) < 2: return pts.astype(np.float32)
    if not np.allclose(pts[0], pts[-1]): pts = np.vstack([pts, pts[0]])
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.r_[0.0, np.cumsum(seg)]
    total = float(s[-1])
    if total <= 1e-6: return pts[:1].astype(np.float32)
    n = max(3, int(round(total / step_px)))
    t = np.linspace(0.0, total, n, endpoint=False)
    return np.c_[np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])].astype(np.float32)


def generate(image_path: Path, mask_path: Path, out_prefix: Path, label: str, plan: dict,
             reference_scale_px: float | None = None, reference_scale_source: str | None = None,
             reference_extra: dict | None = None) -> dict:
    img = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if img is None: raise RuntimeError("imagen ilegible")
    mraw = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
    if mraw is None: raise RuntimeError("máscara ilegible")
    H, W = img.shape[:2]
    mask = cv2.resize(mraw, (W, H), interpolation=cv2.INTER_NEAREST) > 127 if mraw.shape != (H, W) else mraw > 127
    ys, xs = np.where(mask)
    if len(xs) == 0: raise RuntimeError("máscara vacía")
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    par = plan["parameters"]; N = int(par["scan_rows"]); U = [float(u) for u in par["grid_columns_u"]]
    rows = sorted(set(int(round(y0 + (y1 - y0) * i / (N - 1))) for i in range(N)))
    grid_xy = []; grid_u = []; grid_row = []; grid_row_idx = []; grid_run = []
    run_x0 = []; run_x1 = []; run_row = []; run_width = []; run_row_idx = []; row_run_ids = []
    for ri, y in enumerate(rows):
        runs = runs_of(mask[y]); ids = []
        for (l, r) in runs:
            run_id = len(run_x0)
            run_x0.append(l); run_x1.append(r); run_row.append(y); run_width.append(r - l + 1); run_row_idx.append(ri); ids.append(run_id)
            for ui, u in enumerate(U):
                grid_xy.append([l + u * (r - l), float(y)]); grid_u.append(u); grid_row.append(y); grid_row_idx.append(ri); grid_run.append(run_id)
        row_run_ids.append(ids)
    grid_xy = np.asarray(grid_xy, dtype=np.float32); grid_u = np.asarray(grid_u, dtype=np.float32); grid_row = np.asarray(grid_row, dtype=np.int32)
    grid_row_idx = np.asarray(grid_row_idx, dtype=np.int32); grid_run = np.asarray(grid_run, dtype=np.int32)
    run_x0 = np.asarray(run_x0, dtype=np.int32); run_x1 = np.asarray(run_x1, dtype=np.int32); run_row = np.asarray(run_row, dtype=np.int32); run_width = np.asarray(run_width, dtype=np.int32); run_row_idx = np.asarray(run_row_idx, dtype=np.int32)
    # longitudinal edges: same u between consecutive rows, only overlapping runs
    edges = []; minov = float(par.get("longitudinal_edge_min_overlap_fraction", 0.2)); nU = len(U)
    for ri in range(1, len(rows)):
        for a in row_run_ids[ri - 1]:
            for b in row_run_ids[ri]:
                overlap = min(int(run_x1[a]), int(run_x1[b])) - max(int(run_x0[a]), int(run_x0[b])) + 1
                if overlap > 0 and overlap / max(1, min(int(run_width[a]), int(run_width[b]))) >= minov:
                    for ui in range(nU): edges.append([a * nU + ui, b * nU + ui])
    edges = np.asarray(edges, dtype=np.int32).reshape(-1, 2) if edges else np.zeros((0, 2), np.int32)
    # contours (all, outer + holes)
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    step = float(par.get("contour_resample_step_px", 2.0)); cparts = []; offsets = [0]; raw_count = 0
    for c in cnts:
        if cv2.contourArea(c) <= 0 and len(c) < 4: continue
        rs = resample_contour(c, step)
        if len(rs) == 0: continue
        cparts.append(rs); offsets.append(offsets[-1] + len(rs)); raw_count += 1
    contour_xy = np.vstack(cparts).astype(np.float32) if cparts else np.zeros((0, 2), np.float32)
    contour_offsets = np.asarray(offsets, dtype=np.int32)
    # normalización fija del informe v1
    if reference_scale_px and reference_scale_px > 0:
        grid_norm = (grid_xy / np.float32(reference_scale_px)).astype(np.float32)
        run_width_norm = (run_width / np.float32(reference_scale_px)).astype(np.float32)
    else:
        grid_norm = np.full_like(grid_xy, np.nan); run_width_norm = np.full_like(run_width, np.nan, dtype=np.float32)
    # overlay
    lines = np.zeros_like(img)
    for ri in range(len(rows)):
        y = rows[ri]
        for (l, r) in runs_of(mask[y]): cv2.line(lines, (l, y), (r, y), (120, 210, 120), 1)
    for e in edges: cv2.line(lines, tuple(np.rint(grid_xy[e[0]]).astype(int)), tuple(np.rint(grid_xy[e[1]]).astype(int)), (0, 170, 255), 1, cv2.LINE_AA)
    for ci in range(len(contour_offsets) - 1):
        pts = contour_xy[contour_offsets[ci]:contour_offsets[ci + 1]]; cv2.polylines(lines, [np.rint(pts).astype(np.int32)], True, (255, 220, 0), 2, cv2.LINE_AA)
    ov = img.copy(); lm = lines.any(axis=2)
    if lm.any(): ov[lm] = cv2.addWeighted(img[lm], 0.38, lines[lm], 0.72, 0)
    cv2.putText(ov, f"TrazoWire Denso {plan.get('version')} · {label}", (8, max(18, H - 12)), cv2.FONT_HERSHEY_SIMPLEX, max(0.32, min(0.75, W / 1000.0)), (20, 20, 20), 2, cv2.LINE_AA)
    out_prefix.parent.mkdir(parents=True, exist_ok=True); png = out_prefix.with_suffix(".png"); npz = out_prefix.with_suffix(".npz"); js = out_prefix.with_suffix(".json")
    cv2.imwrite(str(png), ov)
    np.savez_compressed(npz, grid_xy=grid_xy, grid_xyz_norm=grid_norm, grid_u=grid_u, grid_row=grid_row, grid_row_idx=grid_row_idx, grid_run=grid_run,
                        run_x0=run_x0, run_x1=run_x1, run_row=run_row, run_row_idx=run_row_idx, run_width=run_width, run_width_norm=run_width_norm,
                        grid_edges=edges, contour_xy=contour_xy, contour_offsets=contour_offsets, scan_rows=np.asarray(rows, dtype=np.int32))
    ws = run_width.astype(float) if len(run_width) else np.array([0.0])
    rec = {"schema": "trazo.wireframe_dense_measurements/1", "plan_version": plan.get("version"), "plan_sha256": sha(PLAN_PATH),
           "image": rel(image_path), "image_sha256": sha(image_path), "mask": rel(mask_path), "mask_sha256": sha(mask_path), "label": label,
           "width": W, "height": H, "bbox": [x0, y0, x1, y1], "scan_rows_parameter": N, "scan_rows_with_mask": int(sum(1 for ids in row_run_ids if ids)),
           "grid_columns_u": U, "run_count": int(len(run_width)), "grid_points": int(len(grid_xy)),
           "longitudinal_edges": int(len(edges)), "contour_count": int(len(contour_offsets) - 1), "contour_points": int(len(contour_xy)),
           "contour_resample_step_px": step,
           "width_px_summary": {"min": float(ws.min()), "p50": float(np.percentile(ws, 50)), "max": float(ws.max()), "mean": round(float(ws.mean()), 3)},
           "reference_scale_px": reference_scale_px, "reference_scale_source": reference_scale_source,
           "height_over_reference_scale": round(float((y1 - y0 + 1) / reference_scale_px), 5) if reference_scale_px else None,
           "overlay": rel(png), "npz": rel(npz), "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "reference_extra": reference_extra or {},
           "limits": plan.get("limits", [])}
    js.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8"); rec["json"] = rel(js)
    return rec


def main():
    ap = argparse.ArgumentParser(description="TrazoWireDense — malla densa 2D contorno-conforme")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--db", default=str(DB_PATH)); ap.add_argument("--out-dir", default=str(OUTDIR))
    ap.add_argument("--image"); ap.add_argument("--mask"); ap.add_argument("--out-prefix"); ap.add_argument("--label", default="panel")
    ap.add_argument("--reference-scale", type=float); ap.add_argument("--reference-scale-source")
    args = ap.parse_args()
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    if args.all:
        db = json.loads(Path(args.db).read_text(encoding="utf-8")) if Path(args.db).is_absolute() else json.loads((ROOT / args.db).read_text(encoding="utf-8"))
        intake = {r["id"]: r for r in json.loads(INTAKE_REG.read_text(encoding="utf-8")).get("records", [])}
        outdir = Path(args.out_dir) if Path(args.out_dir).is_absolute() else ROOT / args.out_dir; outdir.mkdir(parents=True, exist_ok=True)
        entries = []
        for p in db.get("panels", []):
            rid = p.get("reference_id"); pi = p.get("panel_index")
            try:
                recin = intake[rid]; panel = next(x for x in recin["panels"] if x["panel_index"] == pi)
                imgp = ROOT / panel["panel_image"]; maskp = ROOT / p["chosen_mask"]
                sp = SPARSE_DIR / f"{rid}_panel_{pi}.json"; scale = None; ssource = None
                if sp.exists():
                    sj = json.loads(sp.read_text(encoding="utf-8")); scale = (sj.get("reference_scale") or {}).get("px"); ssource = (sj.get("reference_scale") or {}).get("source")
                op = outdir / f"{rid}_panel_{pi}"
                rec = generate(imgp, maskp, op, f"{recin.get('source_name','panel')} · p{pi}", plan, scale, ssource, {"reference_id": rid, "panel_index": pi, "source_name": recin.get("source_name")})
                entries.append(rec); print("WIREFRAME_DENSE_PANEL_OK", rid, pi, rec["grid_points"], rec["longitudinal_edges"], rec["contour_points"], flush=True)
            except Exception as e:
                entries.append({"reference_id": rid, "panel_index": pi, "error": repr(e)}); print("WIREFRAME_DENSE_PANEL_ERROR", rid, pi, repr(e), flush=True)
        agg = {"schema": "trazo.wireframe_dense_measurements_all/1", "plan": rel(PLAN_PATH), "plan_sha256": sha(PLAN_PATH), "plan_version": plan.get("version"),
               "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "panel_count": len(entries),
               "valid_panels": sum(1 for e in entries if "error" not in e), "error_panels": sum(1 for e in entries if "error" in e),
               "total_grid_points": sum(int(e.get("grid_points", 0)) for e in entries if "error" not in e),
               "total_contour_points": sum(int(e.get("contour_points", 0)) for e in entries if "error" not in e),
               "total_longitudinal_edges": sum(int(e.get("longitudinal_edges", 0)) for e in entries if "error" not in e),
               "total_runs": sum(int(e.get("run_count", 0)) for e in entries if "error" not in e), "entries": entries,
               "note": "Malla densa 2D de silueta (contornos+curvas de barrido); no anatomía interna, no 3D, no validación R1–R6/R7."}
        out = outdir / "WIREFRAME_DENSE_MEASUREMENTS.json"; out.write_text(json.dumps(agg, ensure_ascii=False, indent=2), encoding="utf-8")
        print("WIREFRAME_DENSE_OK", json.dumps({"panels": len(entries), "valid": agg["valid_panels"], "errors": agg["error_panels"], "grid_points": agg["total_grid_points"], "contour_points": agg["total_contour_points"], "edges": agg["total_longitudinal_edges"], "out": str(out)}, ensure_ascii=False)); return 0
    if not (args.image and args.mask and args.out_prefix): raise SystemExit("Indica --image --mask --out-prefix, o usa --all")
    op = Path(args.out_prefix) if Path(args.out_prefix).is_absolute() else ROOT / args.out_prefix
    imgp = Path(args.image) if Path(args.image).is_absolute() else ROOT / args.image; maskp = Path(args.mask) if Path(args.mask).is_absolute() else ROOT / args.mask
    rec = generate(imgp, maskp, op, args.label, plan, args.reference_scale, args.reference_scale_source)
    print("WIREFRAME_DENSE_OK", json.dumps({"json": rec["json"], "grid_points": rec["grid_points"], "contour_points": rec["contour_points"], "edges": rec["longitudinal_edges"]}, ensure_ascii=False)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
