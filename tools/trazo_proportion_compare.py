#!/usr/bin/env python3
"""Cotejador cuantitativo 3D<->2D de Trazo (Parte 2, T1).

Compara la malla 3D proyectada de un caso del banco sintetico contra la
referencia 2D observada (alfa del render de otro caso) y devuelve:
  IoU de silueta, error de borde simetrico mediano/p95, centroides, bbox,
  IoU por cinco bandas verticales, criterios y dictamen COINCIDE/NO_COINCIDE.
Opcionalmente genera overlay verde=coincide, rojo=solo verdad 2D, cian=solo 3D.

Uso:
  python tools/trazo_proportion_compare.py single \
    --projected-case S02_caderas_llenas__az000 \
    --observed-case S02_caderas_llenas__az000 \
    --out-json build/compare_single.json --overlay build/compare_single.png

  python tools/trazo_proportion_compare.py suite \
    --out-dir docs/references/motor_proporciones/cotejador_v01

Requiere Python con numpy, opencv y Pillow. No modifica el banco ni el .blend.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
RASTER_SCALE = 8
THRESHOLDS = {"iou_min": 0.995, "boundary_median_px_max": 2.0, "boundary_p95_px_max": 6.0}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(path.resolve()).replace("\\", "/")


class Comparator:
    def __init__(self, bench: Path):
        self.bench = bench.resolve()
        self.manifest_path = self.bench / "BENCHMARK_MANIFEST.json"
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.views = {v["case_id"]: v for v in self.manifest["views"]}
        self.state_ids = [s["id"] for s in self.manifest["states"]]
        topo_path = ROOT / self.manifest["topology"]["path"]
        topo = np.load(topo_path)
        self.triangles_by_state = {sid: topo[f"triangles__{sid}"].astype(np.int32) for sid in self.state_ids}
        self._pred_cache = {}
        self._gt_cache = {}
        self._rgba_cache = {}
        self._size = (512, 768)

    def _resolve(self, value: str) -> Path:
        p = Path(value)
        return p if p.is_absolute() else ROOT / p

    def _observed_rgba(self, case_id: str):
        if case_id not in self._rgba_cache:
            v = self.views[case_id]
            rgba = np.asarray(Image.open(self._resolve(v["render_rgba"])).convert("RGBA"))
            self._rgba_cache[case_id] = rgba
        return self._rgba_cache[case_id]

    def _gt(self, case_id: str) -> np.ndarray:
        if case_id not in self._gt_cache:
            alpha = self._observed_rgba(case_id)[:, :, 3]
            self._gt_cache[case_id] = alpha > 127
        return self._gt_cache[case_id]

    def _pred(self, projected_case: str) -> np.ndarray:
        if projected_case not in self._pred_cache:
            v = self.views[projected_case]
            W, H = v["camera"]["resolution"]
            data = np.load(self._resolve(v["projection_npz"]))
            xy = data["vertices_xy"].astype(np.float32)
            tris = self.triangles_by_state[v["state_id"]]
            k = RASTER_SCALE
            tri = np.rint(xy * k).astype(np.int32)[tris]
            big = np.zeros((H * k, W * k), np.uint8)
            for t in tri:
                cv2.fillPoly(big, [t], 255)
            cov = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
            self._pred_cache[projected_case] = cov > 0.5
        return self._pred_cache[projected_case]

    @staticmethod
    def _boundary(mask: np.ndarray) -> np.ndarray:
        u = mask.astype(np.uint8)
        er = cv2.erode(u, np.ones((3, 3), np.uint8), iterations=1) > 0
        return (u > 0) & ~er

    @classmethod
    def _boundary_stats(cls, gt: np.ndarray, pred: np.ndarray):
        bg = cls._boundary(gt)
        bp = cls._boundary(pred)
        if not bg.any() or not bp.any():
            return {"median_px": None, "p95_px": None, "max_px": None, "mean_px": None}
        dt_g = cv2.distanceTransform((~bg).astype(np.uint8), cv2.DIST_L2, 5)
        dt_p = cv2.distanceTransform((~bp).astype(np.uint8), cv2.DIST_L2, 5)
        errors = np.r_[dt_g[bp], dt_p[bg]].astype(np.float64)
        return {
            "median_px": round(float(np.median(errors)), 6),
            "p95_px": round(float(np.percentile(errors, 95)), 6),
            "max_px": round(float(errors.max()), 6),
            "mean_px": round(float(errors.mean()), 6),
            "samples": int(len(errors)),
        }

    @staticmethod
    def _bbox(mask: np.ndarray):
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return None
        return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

    @staticmethod
    def _centroid(mask: np.ndarray):
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return None
        return [float(xs.mean()), float(ys.mean())]

    @staticmethod
    def _bands(gt: np.ndarray, pred: np.ndarray, n: int = 5):
        bb = Comparator._bbox(gt)
        if bb is None:
            return []
        _, y0, _, y1 = bb
        h = y1 - y0 + 1
        out = []
        for i in range(n):
            a = y0 + int(round(h * i / n))
            b = y0 + int(round(h * (i + 1) / n))
            b = max(b, a + 1)
            b = min(b, gt.shape[0])
            g = gt[a:b]
            p = pred[a:b]
            inter = int((g & p).sum())
            union = int((g | p).sum())
            out.append(
                {
                    "band": i + 1,
                    "rows": [int(a), int(b - 1)],
                    "height_fraction": round(float((b - a) / h), 6),
                    "gt_px": int(g.sum()),
                    "pred_px": int(p.sum()),
                    "iou": (round(float(inter / union), 8) if union else None),
                }
            )
        return out

    @staticmethod
    def _overlay(rgba: np.ndarray, gt: np.ndarray, pred: np.ndarray, path: Path, title: str):
        H, W = gt.shape
        alpha = rgba[:, :, 3:4].astype(np.float32) / 255.0
        bg = np.array([32.0, 38.0, 48.0], np.float32)[None, None, :]
        rgb = np.clip(rgba[:, :, :3].astype(np.float32) * alpha + bg * (1 - alpha), 0, 255).astype(np.uint8)
        both = gt & pred
        only_gt = gt & ~pred
        only_pred = pred & ~gt
        diff = np.full_like(rgb, (22, 27, 34))
        diff[both] = (60, 175, 80)
        diff[only_gt] = (225, 70, 65)
        diff[only_pred] = (50, 185, 220)
        # Tres paneles: render, mascaras superpuestas, diferencia.
        panel1 = rgb.copy()
        panel2 = rgb.copy()
        # contorno pred en cian y contorno gt en amarillo claro
        bgd = Comparator._boundary(gt)
        bpd = Comparator._boundary(pred)
        panel2[bgd] = (255, 200, 40)
        panel2[bpd] = (40, 220, 255)
        blank = np.full((H, 3, 3), 20, np.uint8)
        full = np.concatenate([panel1, blank, panel2, blank, diff], axis=1)
        # Etiqueta pequena y barra inferior.
        bar = np.full((44, full.shape[1], 3), (16, 21, 28), np.uint8)
        cv2.putText(bar, title, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (235, 240, 246), 1, cv2.LINE_AA)
        out = np.concatenate([full, bar], axis=0)
        path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(path), cv2.cvtColor(out, cv2.COLOR_RGB2BGR))

    def compare(self, projected_case: str, observed_case: str, overlay: Path | None = None):
        if projected_case not in self.views:
            raise KeyError(f"case proyectado inexistente: {projected_case}")
        if observed_case not in self.views:
            raise KeyError(f"case observado inexistente: {observed_case}")
        pv, ov = self.views[projected_case], self.views[observed_case]
        if pv["camera"]["resolution"] != ov["camera"]["resolution"]:
            raise ValueError("Resoluciones distintas entre proyección y observación")
        gt = self._gt(observed_case)
        pred = self._pred(projected_case)
        H, W = gt.shape
        inter = int((gt & pred).sum())
        union = int((gt | pred).sum())
        iou_v = float(inter / union) if union else None
        boundary = self._boundary_stats(gt, pred)
        cg, cp = self._centroid(gt), self._centroid(pred)
        bg, bp = self._bbox(gt), self._bbox(pred)
        if cg is not None and cp is not None:
            centroid_delta = [round(cp[0] - cg[0], 6), round(cp[1] - cg[1], 6)]
        else:
            centroid_delta = None
        if bg is not None and bp is not None:
            bbox_delta = {
                "x0": bp[0] - bg[0],
                "y0": bp[1] - bg[1],
                "x1": bp[2] - bg[2],
                "y1": bp[3] - bg[3],
                "width": (bp[2] - bp[0] + 1) - (bg[2] - bg[0] + 1),
                "height": (bp[3] - bp[1] + 1) - (bg[3] - bg[1] + 1),
            }
        else:
            bbox_delta = None
        criteria = {
            "iou_ge_0.995": bool(iou_v is not None and iou_v >= THRESHOLDS["iou_min"]),
            "boundary_median_le_2px": bool(boundary["median_px"] is not None and boundary["median_px"] <= THRESHOLDS["boundary_median_px_max"]),
            "boundary_p95_le_6px": bool(boundary["p95_px"] is not None and boundary["p95_px"] <= THRESHOLDS["boundary_p95_px_max"]),
        }
        decision = "COINCIDE" if all(criteria.values()) else "NO_COINCIDE"
        result = {
            "schema": "trazo.proportion_compare.result/1",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "projected_case": projected_case,
            "observed_case": observed_case,
            "projected_state": pv["state_id"],
            "observed_state": ov["state_id"],
            "azimuth_projected_deg": int(pv["azimuth_deg"]),
            "azimuth_observed_deg": int(ov["azimuth_deg"]),
            "split_projected": pv["split"],
            "split_observed": ov["split"],
            "same_state": pv["state_id"] == ov["state_id"],
            "same_azimuth": int(pv["azimuth_deg"]) == int(ov["azimuth_deg"]),
            "same_case": projected_case == observed_case,
            "resolution": [W, H],
            "thresholds": dict(THRESHOLDS),
            "metrics": {
                "iou": round(iou_v, 8) if iou_v is not None else None,
                "gt_pixels": int(gt.sum()),
                "projected_pixels": int(pred.sum()),
                "intersection_pixels": inter,
                "union_pixels": union,
                "xor_pixels": int((gt ^ pred).sum()),
                "boundary_symmetric": boundary,
                "centroid_gt_xy": cg,
                "centroid_projected_xy": cp,
                "centroid_delta_projected_minus_gt_px": centroid_delta,
                "bbox_gt_xyxy": bg,
                "bbox_projected_xyxy": bp,
                "bbox_delta_projected_minus_gt_px": bbox_delta,
                "silhouette_bands_from_gt_bbox": self._bands(gt, pred),
                "landmarks": {
                    "status": "NO_SUMINISTRADO",
                    "reason": "El banco sintetico de la Parte 1 no anota landmarks semanticos 2D; no se inventan.",
                    "projected_vertices_used": int(self.manifest["topology"]["evaluated_vertices"]),
                },
            },
            "criteria": criteria,
            "decision": decision,
            "overlay": None,
            "note": "Cotejo de silueta sintetica de desarrollo; no valida R1-R6/R7 ni measurement_fit.",
        }
        if overlay is not None:
            overlay = Path(overlay).resolve()
            title = f"{projected_case} vs {observed_case} | {decision} | IoU {iou_v:.6f} | med {boundary['median_px']} p95 {boundary['p95_px']}"
            self._overlay(self._observed_rgba(observed_case), gt, pred, overlay, title)
            result["overlay"] = rel(overlay)
        return result


def cmd_single(args):
    comp = Comparator(Path(args.bench_dir))
    overlay = Path(args.overlay).resolve() if args.overlay else None
    res = comp.compare(args.projected_case, args.observed_case, overlay=overlay)
    if args.out_json:
        p = Path(args.out_json).resolve()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"projected_case": res["projected_case"], "observed_case": res["observed_case"], "decision": res["decision"], "iou": res["metrics"]["iou"], "boundary_median_px": res["metrics"]["boundary_symmetric"]["median_px"], "boundary_p95_px": res["metrics"]["boundary_symmetric"]["p95_px"], "overlay": res["overlay"]}, ensure_ascii=False))
    return 0


def cmd_suite(args):
    comp = Comparator(Path(args.bench_dir))
    outdir = Path(args.out_dir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    overlays_dir = outdir / "overlays"
    overlays_dir.mkdir(parents=True, exist_ok=True)
    cases = []
    # 72 positivos: mismo estado y mismo azimut (la vista completa de verdad).
    for v in comp.manifest["views"]:
        cases.append({"case_type": "positivo_mismo_estado_vista", "expected": "COINCIDE", "projected_case": v["case_id"], "observed_case": v["case_id"]})
    # 30 negativos de proporcion: estado proyectado distinto del estado observado, az=0.
    for s in comp.state_ids:
        for o in comp.state_ids:
            if s != o:
                cases.append({"case_type": "negativo_proporcion", "expected": "NO_COINCIDE", "projected_case": f"{s}__az000", "observed_case": f"{o}__az000"})
    # 6 negativos de vista/pose observada: mismo estado, proyeccion az0 frente a render az30.
    for s in comp.state_ids:
        cases.append({"case_type": "negativo_vista_pose", "expected": "NO_COINCIDE", "projected_case": f"{s}__az000", "observed_case": f"{s}__az030"})
    assert len(cases) == 108
    rows = []
    full = []
    for i, c in enumerate(cases):
        r = comp.compare(c["projected_case"], c["observed_case"])
        correct = r["decision"] == c["expected"]
        row = {
            "case_index": i,
            "case_type": c["case_type"],
            "expected": c["expected"],
            "projected_case": c["projected_case"],
            "observed_case": c["observed_case"],
            "decision": r["decision"],
            "correct": int(correct),
            "iou": r["metrics"]["iou"],
            "boundary_median_px": r["metrics"]["boundary_symmetric"]["median_px"],
            "boundary_p95_px": r["metrics"]["boundary_symmetric"]["p95_px"],
            "boundary_max_px": r["metrics"]["boundary_symmetric"]["max_px"],
            "centroid_dx_px": r["metrics"]["centroid_delta_projected_minus_gt_px"][0] if r["metrics"]["centroid_delta_projected_minus_gt_px"] else None,
            "centroid_dy_px": r["metrics"]["centroid_delta_projected_minus_gt_px"][1] if r["metrics"]["centroid_delta_projected_minus_gt_px"] else None,
            "bbox_width_delta_px": r["metrics"]["bbox_delta_projected_minus_gt_px"]["width"] if r["metrics"]["bbox_delta_projected_minus_gt_px"] else None,
            "bbox_height_delta_px": r["metrics"]["bbox_delta_projected_minus_gt_px"]["height"] if r["metrics"]["bbox_delta_projected_minus_gt_px"] else None,
        }
        rows.append(row)
        full.append({"case_type": c["case_type"], "expected": c["expected"], "correct": bool(correct), "result": r})
        if (i + 1) % 20 == 0:
            print(f"SUITE_PROGRESS {i+1}/108", flush=True)
    # Overlays representativos.
    representative = []
    # Mejor evidencia positiva: base frontal y el positivo con peor IoU.
    pos_rows = [x for x in full if x["case_type"] == "positivo_mismo_estado_vista"]
    worst_pos = min(pos_rows, key=lambda x: x["result"]["metrics"]["iou"])
    for label, item in [("positivo_base_az000", next(x for x in pos_rows if x["result"]["projected_case"] == "S00_base__az000")), ("positivo_peor_iou", worst_pos)]:
        rr = item["result"]
        op = overlays_dir / f"{label}.png"
        comp.compare(rr["projected_case"], rr["observed_case"], overlay=op)
        representative.append({"label": label, **{"projected_case": rr["projected_case"], "observed_case": rr["observed_case"], "decision": rr["decision"], "expected": item["expected"], "iou": rr["metrics"]["iou"]}, "overlay": rel(op)})
    # Negativo de proporcion mas cercano (mayor IoU) y negativo de vista base.
    neg_rows = [x for x in full if x["case_type"] == "negativo_proporcion"]
    closest_neg = max(neg_rows, key=lambda x: x["result"]["metrics"]["iou"])
    neg_cases = [("negativo_proporcion_mas_parecido", closest_neg), ("negativo_vista_base_az000_vs_az030", next(x for x in full if x["case_type"] == "negativo_vista_pose" and x["result"]["projected_case"] == "S00_base__az000"))]
    for label, item in neg_cases:
        rr = item["result"]
        op = overlays_dir / f"{label}.png"
        comp.compare(rr["projected_case"], rr["observed_case"], overlay=op)
        representative.append({"label": label, **{"projected_case": rr["projected_case"], "observed_case": rr["observed_case"], "decision": rr["decision"], "expected": item["expected"], "iou": rr["metrics"]["iou"]}, "overlay": rel(op)})
    # CSV de casos.
    csv_path = outdir / "CASOS_SUITE.csv"
    fieldnames = list(rows[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        wri = csv.DictWriter(f, fieldnames=fieldnames)
        wri.writeheader()
        wri.writerows(rows)
    positives = [r for r in rows if r["expected"] == "COINCIDE"]
    negatives = [r for r in rows if r["expected"] == "NO_COINCIDE"]
    fp = sum(1 for r in negatives if r["decision"] == "COINCIDE")
    fn = sum(1 for r in positives if r["decision"] != "COINCIDE")
    correct = sum(r["correct"] for r in rows)
    total = len(rows)
    pos_iou = [r["iou"] for r in positives]
    pos_bmed = [r["boundary_median_px"] for r in positives]
    pos_bp95 = [r["boundary_p95_px"] for r in positives]
    neg_iou = [r["iou"] for r in negatives]
    summary = {
        "schema": "trazo.proportion_compare.suite/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tool": "tools/trazo_proportion_compare.py",
        "bench_manifest_sha256": sha256_file(comp.manifest_path),
        "thresholds": THRESHOLDS,
        "definition": {
            "total": 108,
            "positives": 72,
            "negatives": 36,
            "positive_definition": "mismo estado y mismo azimut: cada vista del banco",
            "negative_proportion": "estado proyectado distinto del estado observado a az=0 (6*5=30)",
            "negative_view_pose": "mismo estado, proyeccion az=0 contra render observado az=30 (6)",
        },
        "accuracy": {
            "correct": int(correct),
            "total": total,
            "success_rate": round(correct / total, 8),
            "true_positives": len(positives) - fn,
            "false_negatives": fn,
            "true_negatives": len(negatives) - fp,
            "false_positives": fp,
            "critical_failures": fp + fn,
            "pass_criteria": "108/108 correctos y 0 falsos positivos / 0 falsos negativos",
            "pass": bool(total == 108 and fp == 0 and fn == 0),
        },
        "positive_metrics": {
            "iou_mean": round(float(np.mean(pos_iou)), 8),
            "iou_min": round(float(np.min(pos_iou)), 8),
            "iou_max": round(float(np.max(pos_iou)), 8),
            "boundary_median_px_max": round(float(max(pos_bmed)), 6),
            "boundary_p95_px_max": round(float(max(pos_bp95)), 6),
        },
        "negative_metrics": {
            "iou_max": round(float(max(neg_iou)), 8),
            "iou_mean": round(float(np.mean(neg_iou)), 8),
            "false_positives": fp,
            "false_negatives": fn,
        },
        "worst_positive": next({"projected_case": x["result"]["projected_case"], "iou": x["result"]["metrics"]["iou"], "boundary": x["result"]["metrics"]["boundary_symmetric"], "decision": x["result"]["decision"]} for x in pos_rows if x is worst_pos),
        "closest_negative_proportion": {"projected_case": closest_neg["result"]["projected_case"], "observed_case": closest_neg["result"]["observed_case"], "iou": closest_neg["result"]["metrics"]["iou"], "boundary": closest_neg["result"]["metrics"]["boundary_symmetric"], "decision": closest_neg["result"]["decision"]},
        "representative_overlays": representative,
        "cases_csv": rel(csv_path),
        "cases_full": "incrustados en este JSON",
        "results": full,
        "limits": [
            "Prueba de instrumento sobre banco sintetico controlado de T3 de desarrollo; no es validacion anatomica R1-R6/R7.",
            "No estima proporciones ni procesa video real; eso sera Parte 3/4 con nuevas puertas.",
            "Los negativos de vista usan un cambio de azimut de 30 grados a nivel de imagen observada; no es una pose articular nueva.",
            "El campo landmarks es NO_SUMINISTRADO: el banco no tiene landmarks semanticos 2D; no se inventan.",
        ],
    }
    suite_json = outdir / "RESULTADO_COTEJADOR.json"
    suite_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SUITE_DONE", json.dumps({"pass": summary["accuracy"]["pass"], "correct": correct, "total": total, "false_positives": fp, "false_negatives": fn, "pos_iou_min": summary["positive_metrics"]["iou_min"], "pos_boundary_median_max": summary["positive_metrics"]["boundary_median_px_max"], "pos_boundary_p95_max": summary["positive_metrics"]["boundary_p95_px_max"], "neg_iou_max": summary["negative_metrics"]["iou_max"], "out": rel(suite_json)}, ensure_ascii=False), flush=True)
    return 0 if summary["accuracy"]["pass"] else 1


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    s = sub.add_parser("single")
    s.add_argument("--bench-dir", default=str(DEFAULT_BENCH))
    s.add_argument("--projected-case", required=True)
    s.add_argument("--observed-case", required=True)
    s.add_argument("--out-json", default=None)
    s.add_argument("--overlay", default=None)
    s.set_defaults(func=cmd_single)
    su = sub.add_parser("suite")
    su.add_argument("--bench-dir", default=str(DEFAULT_BENCH))
    su.add_argument("--out-dir", default=str(ROOT / "docs/references/motor_proporciones/cotejador_v01"))
    su.set_defaults(func=cmd_suite)
    return ap


if __name__ == "__main__":
    args = build_parser().parse_args()
    raise SystemExit(args.func(args))
