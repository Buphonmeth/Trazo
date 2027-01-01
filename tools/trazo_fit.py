#!/usr/bin/env python3
"""TrazoFit — evaluador local de encaje de la base (silueta + semántica + opcionales).

Capas:
  1. silueta: TrazoMeasure nativo (BiRefNet) + TrazoCompare nativo (IoU/borde/bandas).
  2. landmarks: RTMW Wholebody XL local (23 puntos corporales), RANSAC similarity,
     error por landmark y por grupo corporal; calidad/incertidumbre explícitas.
  3. regiones: NPZ opcional de máscaras por región (referencia/modelo), Dice tras alineación.
  4. profundidad: NPY/NPZ opcional relativa; nunca se interpreta como metros.

No declara validación R1–R6/R7 ni cambia measurement_fit. Un PASS de vista es solo
una señal diagnóstica; la aprobación de la base sigue siendo otra puerta.

Uso:
  python tools/trazo_fit.py --reference build/ref000_front.png --model \
    docs/media/3d/video_hull_frame0_clean_front.png --view front --out-dir build/trazo_fit/front \
    --ref-mask build/ref000_front_mask.png
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MEASURE = ROOT / "dist/measure/TrazoMeasure.exe"
MODEL = ROOT / "dist/measure/birefnet-general-lite.onnx"
COMPARE = ROOT / "dist/compare/TrazoCompare.exe"
GROUPS = {
    "hombros": [5, 6], "codos": [7, 8], "munecas": [9, 10], "caderas": [11, 12],
    "rodillas": [13, 14], "tobillos": [15, 16], "cabeza_cuello": [0, 1, 14, 15, 16, 17],
    "pies": list(range(18, 23)),
}
BONES = {
    "ancho_hombros": (5, 6), "ancho_caderas": (11, 12),
    "brazo_sup_izq": (5, 7), "brazo_sup_der": (6, 8), "antebrazo_izq": (7, 9), "antebrazo_der": (8, 10),
    "muslo_izq": (11, 13), "muslo_der": (12, 14), "pierna_izq": (13, 15), "pierna_der": (14, 16),
    "tronco_izq": (5, 11), "tronco_der": (6, 12),
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve(p: str | None) -> Path | None:
    if not p:
        return None
    q = Path(p)
    return q if q.is_absolute() else ROOT / q


def run(cmd: list[str], timeout: int = 600) -> str:
    r = subprocess.run([str(x) for x in cmd], cwd=str(ROOT), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=timeout)
    txt = r.stdout.decode("utf-8", "replace")
    if r.returncode != 0:
        raise RuntimeError(f"command failed ({r.returncode}): {' '.join(map(str, cmd))}\n{txt[-2000:]}")
    return txt


def ensure_mask(image: Path, out_mask: Path, out_json: Path, supplied: Path | None) -> dict:
    if supplied and supplied.exists():
        info = {"source": "supplied", "mask": str(supplied), "measure_json": None,
                "sha256": sha(supplied)}
        return info
    out_mask.parent.mkdir(parents=True, exist_ok=True)
    cmd = [MEASURE, MODEL, image, out_mask, out_json]
    txt = run(cmd)
    return {"source": "TrazoMeasure-native", "mask": str(out_mask.relative_to(ROOT)) if out_mask.is_relative_to(ROOT) else str(out_mask),
            "measure_json": json.loads(out_json.read_text(encoding="utf-8")), "sha256": sha(out_mask),
            "stdout_tail": txt.strip().splitlines()[-2:]}


def mask_bbox(mask_path: Path) -> tuple[int, int, int, int] | None:
    a = np.asarray(Image.open(mask_path).convert("L"))
    ys, xs = np.where(a > 128)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def stats(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "median_px": None, "p95_px": None, "max_px": None}
    a = np.asarray(values, dtype=float)
    return {"n": int(len(a)), "median_px": round(float(np.median(a)), 3),
            "p95_px": round(float(np.percentile(a, 95)), 3), "max_px": round(float(a.max()), 3)}


def detect_landmarks(image_path: Path) -> dict:
    """RTMW Wholebody XL local; devuelve 23 puntos corporales (OpenPose order) con score."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    try:
        from rtmlib import Wholebody
        im = cv2.imread(str(image_path))
        if im is None:
            return {"available": False, "reason": "image_decode_failed"}
        wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")
        kp, sc = wb(im)
        kp = np.asarray(kp[0] if kp is not None and len(kp) else np.zeros((133, 2)), dtype=float)
        sc = np.asarray(sc[0] if sc is not None and len(sc) else np.zeros(133), dtype=float)
        h, w = im.shape[:2]
        pts = [{"index": i, "x": round(float(kp[i, 0]), 2), "y": round(float(kp[i, 1]), 2),
                "score": round(float(sc[i]), 4),
                "in_frame": bool(0 <= kp[i, 0] < w and 0 <= kp[i, 1] < h)} for i in range(23)]
        return {"available": True, "model": "RTMW Wholebody XL via rtmlib (local cache)", "width": w, "height": h,
                "points": pts}
    except Exception as e:  # noqa: BLE001
        return {"available": False, "reason": repr(e)}


def compare_landmarks(ref: dict, mod: dict, ref_height: int, score_min: float, ransac_px: float) -> dict:
    result = {"available": bool(ref.get("available") and mod.get("available")),
              "score_min": score_min, "ransac_reproj_threshold_px": ransac_px,
              "valid_pairs": 0, "inliers": 0, "transform": None, "quality": "NO_DISPONIBLE",
              "points": [], "groups": {}, "bones": {}, "warnings": []}
    if not result["available"]:
        result["warnings"].append(f"landmarks no disponibles: ref={ref.get('reason')} model={mod.get('reason')}")
        return result
    rp = ref["points"]; mp = mod["points"]
    pairs = [i for i in range(23) if rp[i]["score"] >= score_min and mp[i]["score"] >= score_min
             and rp[i]["in_frame"] and mp[i]["in_frame"]]
    result["valid_pairs"] = len(pairs)
    if len(pairs) < 4:
        result["quality"] = "BAJA"; result["warnings"].append("menos de 4 correspondencias válidas"); return result
    src = np.float32([[mp[i]["x"], mp[i]["y"]] for i in pairs])
    dst = np.float32([[rp[i]["x"], rp[i]["y"]] for i in pairs])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=ransac_px,
                                         maxIters=3000, confidence=0.99, refineIters=20)
    if M is None:
        result["quality"] = "BAJA"; result["warnings"].append("RANSAC no encontró transformación"); return result
    inl = inl.reshape(-1).astype(bool) if inl is not None else np.ones(len(pairs), dtype=bool)
    result["transform"] = {"matrix_2x3": [[round(float(x), 6) for x in row] for row in M],
                           "scale": round(float(np.hypot(M[0, 0], M[1, 0])), 5),
                           "rotation_deg": round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 3),
                           "tx_px": round(float(M[0, 2]), 3), "ty_px": round(float(M[1, 2]), 3),
                           "model": "similarity 2D (scale+rotation+translation), RANSAC"}
    inlier_map = {pairs[j]: bool(inl[j]) for j in range(len(pairs))}
    pred = cv2.transform(np.float32([[mp[i]["x"], mp[i]["y"]] for i in range(23)]).reshape(-1, 1, 2), M).reshape(-1, 2)
    errors = []
    for i in range(23):
        if i in inlier_map:
            e = float(np.linalg.norm(pred[i] - np.array([rp[i]["x"], rp[i]["y"]])))
            errors.append(e)
            result["points"].append({"index": i, "ref": [rp[i]["x"], rp[i]["y"]],
                                     "model_pred": [round(float(pred[i, 0]), 2), round(float(pred[i, 1]), 2)],
                                     "error_px": round(e, 3), "error_pct_ref_height": round(100 * e / max(1, ref_height), 3),
                                     "score_ref": rp[i]["score"], "score_model": mp[i]["score"],
                                     "inlier": bool(inlier_map[i])})
        else:
            result["points"].append({"index": i, "inlier": False, "reason": "score/in_frame invalid or not in valid pairs"})
    result["inliers"] = int(inl.sum())
    result["inlier_ratio"] = round(float(inl.mean()), 4) if len(inl) else 0.0
    result["error"] = stats([p["error_px"] for p in result["points"] if p.get("inlier")])
    result["error_pct_ref_height"] = stats([p["error_pct_ref_height"] for p in result["points"] if p.get("inlier")])
    for gname, idxs in GROUPS.items():
        vals = [p["error_px"] for p in result["points"] if p.get("inlier") and p["index"] in idxs]
        result["groups"][gname] = stats(vals)
    # longitudes derivadas entre puntos inlier (px de referencia)
    for bname, (ia, ib) in BONES.items():
        if ia not in inlier_map or ib not in inlier_map or not (inlier_map[ia] and inlier_map[ib]):
            result["bones"][bname] = {"valid": False}; continue
        rlen = float(np.linalg.norm(np.array([rp[ia]["x"], rp[ia]["y"]]) - np.array([rp[ib]["x"], rp[ib]["y"]])))
        mlen = float(np.linalg.norm(pred[ia] - pred[ib]))
        result["bones"][bname] = {"valid": True, "ref_px": round(rlen, 3), "model_pred_px": round(mlen, 3),
                                   "diff_px": round(mlen - rlen, 3),
                                   "diff_pct_ref": round(100 * (mlen - rlen) / max(1e-9, rlen), 3)}
    med_pct = result["error_pct_ref_height"]["median_px"]
    p95_pct = result["error_pct_ref_height"]["p95_px"]
    if result["inliers"] >= 12 and result["inlier_ratio"] >= 0.75 and med_pct is not None and med_pct <= 1.5:
        result["quality"] = "ALTA"
    elif result["inliers"] >= 8 and result["inlier_ratio"] >= 0.50:
        result["quality"] = "MEDIA"
    else:
        result["quality"] = "BAJA"
    if result["quality"] != "ALTA":
        result["warnings"].append("calidad de landmarks no ALTA: no usar el error semántico como veredicto definitivo")
    result["warnings"].append("RANSAC similarity 2D no corrige perspectiva, oclusión ni diferencias de pose; solo mide residuo tras alinear")
    return result


def aligned_regions(ref_npz: Path | None, model_npz: Path | None, M: list | None) -> dict:
    out = {"status": "NO_SUMINISTRADO", "note": "Pasar --regions-ref y --regions-model (.npz con arrays booleanos 2D por región)"}
    if not ref_npz or not model_npz:
        return out
    try:
        r = np.load(ref_npz); m = np.load(model_npz)
        keys = sorted(set(r.files) & set(m.files))
        if not keys:
            out.update(status="SIN_CLAVES_COMUNES", keys_ref=r.files, keys_model=m.files); return out
        if M is None:
            out.update(status="SIN_ALINEACION", keys=keys); return out
        mat = np.asarray(M, dtype=np.float32)
        per = {}
        for k in keys:
            ra = r[k].astype(bool); ma = m[k].astype(bool)
            mt = cv2.warpAffine(ma.astype(np.uint8), mat, (ra.shape[1], ra.shape[0]), flags=cv2.INTER_NEAREST).astype(bool)
            inter = int((ra & mt).sum()); denom = int(ra.sum() + mt.sum())
            per[k] = {"dice": round(2 * inter / denom, 4) if denom else None,
                      "ref_px": int(ra.sum()), "model_px": int(mt.sum())}
        out.update(status="EVALUADO", regions=per, alignment="similarity landmarks")
    except Exception as e:  # noqa: BLE001
        out.update(status="ERROR", error=repr(e))
    return out


def relative_depth(ref_npy: Path | None, model_npy: Path | None, M: list | None) -> dict:
    out = {"status": "NO_SUMINISTRADO", "note": "Pasar --depth-ref y --depth-model (.npy 2D) relativos; no son metros"}
    if not ref_npy or not model_npy:
        return out
    try:
        r = np.load(ref_npy, allow_pickle=True); m = np.load(model_npy, allow_pickle=True)
        if isinstance(r, np.lib.npyio.NpzFile):
            r = r[r.files[0]]
        if isinstance(m, np.lib.npyio.NpzFile):
            m = m[m.files[0]]
        r = np.asarray(r, dtype=np.float32); m = np.asarray(m, dtype=np.float32)
        if M is not None:
            mat = np.asarray(M, dtype=np.float32)
            m = cv2.warpAffine(m, mat, (r.shape[1], r.shape[0]), flags=cv2.INTER_LINEAR)
        if m.shape != r.shape:
            m = cv2.resize(m, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR)
        rr = r.reshape(-1); mm = m.reshape(-1)
        ok = np.isfinite(rr) & np.isfinite(mm)
        corr = None
        if ok.sum() >= 10:
            corr = round(float(np.corrcoef(rr[ok], mm[ok])[0, 1]), 4)
        out.update(status="EVALUADO", pearson_after_alignment=corr, note="relativa; no métrica, no volumen; no equivale a R1–R6")
    except Exception as e:  # noqa: BLE001
        out.update(status="ERROR", error=repr(e))
    return out


def draw_landmarks(ref_image: Path, ref: dict, land: dict, out: Path):
    im = cv2.imread(str(ref_image))
    if im is None:
        return False
    pts = land.get("points", []); rp = ref.get("points", [])
    for i, p in enumerate(pts):
        if i >= len(rp) or not p.get("inlier"):
            continue
        rx, ry = int(rp[i]["x"]), int(rp[i]["y"]); mx, my = int(p["model_pred"][0]), int(p["model_pred"][1])
        cv2.line(im, (rx, ry), (mx, my), (230, 200, 40), 1, cv2.LINE_AA)
        cv2.circle(im, (rx, ry), 4, (60, 210, 80), -1); cv2.circle(im, (mx, my), 3, (255, 180, 0), -1)
    cv2.imwrite(str(out), im); return True


def main():
    ap = argparse.ArgumentParser(description="TrazoFit — encaje local de base: silueta + landmarks + capas opcionales")
    ap.add_argument("--reference", required=True); ap.add_argument("--model", required=True)
    ap.add_argument("--view", default="front"); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--ref-mask"); ap.add_argument("--model-mask")
    ap.add_argument("--iou-min", type=float, default=0.97); ap.add_argument("--boundary-p95-max", type=float, default=5.0)
    ap.add_argument("--score-min", type=float, default=0.55); ap.add_argument("--ransac-px", type=float, default=12.0)
    ap.add_argument("--landmark-p95-pct", type=float, default=2.5)
    ap.add_argument("--regions-ref"); ap.add_argument("--regions-model")
    ap.add_argument("--depth-ref"); ap.add_argument("--depth-model")
    ap.add_argument("--no-landmarks", action="store_true")
    args = ap.parse_args()
    ref = resolve(args.reference); mod = resolve(args.model); refm = resolve(args.ref_mask); modm = resolve(args.model_mask)
    if not ref.exists() or not mod.exists(): raise SystemExit("reference/model no encontrados")
    out = resolve(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    stem = args.view
    # 1) silueta con binarios nativos
    ri = ensure_mask(ref, out / f"{stem}_ref_mask.bmp", out / f"{stem}_ref_measure.json", refm)
    mi = ensure_mask(mod, out / f"{stem}_model_mask.bmp", out / f"{stem}_model_measure.json", modm)
    rep = out / f"{stem}_native_compare.json"
    txt = run([COMPARE, ref, mod, rep, ri["mask"], mi["mask"]])
    native = json.loads(rep.read_text(encoding="utf-8"))
    sil = {"iou": native.get("iou"), "boundary_error_px_median": native.get("boundary_error_px_median"),
           "boundary_error_px_p95": native.get("boundary_error_px_p95"), "best_alignment": native.get("best_alignment")}
    diffs = [round((m - r) * 512, 2) for r, m in zip(native.get("bands_ref", []), native.get("bands_model", []))]
    sil["bands_model_minus_ref_px_at_512"] = diffs
    sil["bands_abs_px"] = [round(abs(x), 2) for x in diffs]
    sil["worst_bands_pct"] = sorted([{"pct_height": k * 5, "model_minus_ref_px": diffs[k], "abs_px": abs(diffs[k])}
                                      for k in range(min(21, len(diffs)))], key=lambda x: -x["abs_px"])[:5]
    sil["passed_iou"] = bool(sil["iou"] is not None and sil["iou"] >= args.iou_min)
    sil["passed_boundary_p95"] = bool(sil["boundary_error_px_p95"] is not None and sil["boundary_error_px_p95"] <= args.boundary_p95_max)
    # 2) landmarks
    if args.no_landmarks:
        land = {"available": False, "quality": "OMITIDO", "warnings": ["--no-landmarks"]}
        ref_land = mod_land = {}
    else:
        ref_land = detect_landmarks(ref); mod_land = detect_landmarks(mod)
        rb = mask_bbox(Path(ri["mask"])); ref_h = (rb[3] - rb[1] + 1) if rb else (ref_land.get("height") or 1)
        land = compare_landmarks(ref_land, mod_land, ref_h, args.score_min, args.ransac_px)
        if land.get("error_pct_ref_height", {}).get("p95_px") is not None:
            land["passed_p95"] = bool(land["error_pct_ref_height"]["p95_px"] <= args.landmark_p95_pct)
        else:
            land["passed_p95"] = False
    # 3/4) capas opcionales
    M = (land.get("transform") or {}).get("matrix_2x3") if land.get("available") else None
    reg = aligned_regions(resolve(args.regions_ref), resolve(args.regions_model), M)
    dep = relative_depth(resolve(args.depth_ref), resolve(args.depth_model), M)
    # overlay silueta + landmarks
    overlay_src = Path(str(rep) + ".overlay.bmp")
    if overlay_src.exists():
        Image.open(overlay_src).convert("RGB").save(out / f"{stem}_silhouette_overlay.png")
    if ref_land.get("available"):
        draw_landmarks(ref, ref_land, land, out / f"{stem}_landmarks_overlay.png")
    # conformance diagnóstica: no es measurement_fit
    if land.get("available") is False or land.get("quality") == "OMITIDO":
        conf = "INCOMPLETA_SIN_LANDMARKS"
    elif not (sil["passed_iou"] and sil["passed_boundary_p95"]):
        conf = "FALLA_SILUETA"
    elif land.get("quality") != "ALTA" or not land.get("passed_p95"):
        conf = "FALLA_LANDMARKS_O_CALIDAD"
    else:
        conf = "PASA_CAPA_2D_DIAGNOSTICA"
    report = {
        "schema": "trazo.fit_report/1", "tool": "TrazoFit", "view": args.view,
        "inputs": {"reference": str(ref), "model": str(mod), "ref_mask": ri["mask"], "model_mask": mi["mask"],
                   "reference_sha256": sha(ref), "model_sha256": sha(mod)},
        "native": {"measure_reference": {"source": ri["source"], "measure_json": ri.get("measure_json")},
                   "measure_model": {"source": mi["source"], "measure_json": mi.get("measure_json")},
                   "compare": native, "compare_stdout_tail": txt.strip().splitlines()[-2:]},
        "silhouette": sil,
        "landmarks": {"ref": ref_land, "model": mod_land, "alignment": land},
        "regions": reg, "relative_depth": dep,
        "thresholds": {"iou_min": args.iou_min, "boundary_p95_max_px": args.boundary_p95_max,
                       "score_min": args.score_min, "ransac_px": args.ransac_px, "landmark_p95_max_pct_ref_height": args.landmark_p95_pct,
                       "note": "umbrales diagnósticos provisionales de esta versión; no sustituyen la puerta de medidas ni la aprobación"},
        "conformance_2d": {"status": conf, "silhouette_pass": bool(sil["passed_iou"] and sil["passed_boundary_p95"]),
                           "landmark_quality": land.get("quality"), "landmark_pass": bool(land.get("passed_p95")),
                           "does_not_unlock": True},
        "gate_unchanged": {"measurement_fit": False, "base_approved": False, "t8": "BLOQUEADO"},
        "limitations": ["Solo 2D: no mide volumen, profundidad métrica ni coordenadas 3D.",
                         "Silueta con ropa, pelo, calzado y pose; no anatomía desnuda.",
                         "RANSAC similarity no corrige perspectiva, oclusión, pose ni corresponde vértebras/estructura interna.",
                         "Regiones y profundidad son opcionales y deben ser datos reales suministrados; nunca se inventan.",
                         "No valida R1–R6 ni R7; no cambia measurement_fit."],
    }
    jp = out / f"{stem}_fit_report.json"; jp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    # resumen Markdown
    lines = [f"# TrazoFit — vista {args.view}", "", f"Estado diagnóstico: **{conf}** (no desbloquea la base).", "",
             "## Silueta nativa", "", "| IoU | borde mediano px | borde p95 px | mejor escala | mejor dx |", "|---:|---:|---:|---:|---:|",
             f"| {sil['iou']} | {sil['boundary_error_px_median']} | {sil['boundary_error_px_p95']} | {(sil['best_alignment'] or {}).get('scale')} | {(sil['best_alignment'] or {}).get('dx_px')} |", "",
             "Peores bandas (ancho modelo−referencia en px normalizados 512): " + ", ".join(f"{b['pct_height']}%:{b['model_minus_ref_px']:+.2f}" for b in sil['worst_bands_pct']), "",
             "## Landmarks RTMW (23 puntos, alineación similarity RANSAC)", ""]
    if land.get("available"):
        e = land.get("error", {}); ep = land.get("error_pct_ref_height", {}); tr = land.get("transform", {})
        lines += [f"- pares válidos: {land['valid_pairs']}; inliers: {land['inliers']} ({land.get('inlier_ratio')}); calidad: **{land['quality']}**",
                  f"- error px mediana/p95/max: {e.get('median_px')}/{e.get('p95_px')}/{e.get('max_px')}",
                  f"- error % altura ref mediana/p95: {ep.get('median_px')}/{ep.get('p95_px')}",
                  f"- transformación: escala {tr.get('scale')}, rotación {tr.get('rotation_deg')}°, tx {tr.get('tx_px')} px, ty {tr.get('ty_px')} px", "",
                  "| Grupo | n | mediana px | p95 px | max px |", "|---|---:|---:|---:|---:|"]
        for gname, s in land.get("groups", {}).items():
            lines.append(f"| {gname} | {s.get('n')} | {s.get('median_px')} | {s.get('p95_px')} | {s.get('max_px')} |")
        if land.get("warnings"): lines += ["", "Avisos: " + "; ".join(land["warnings"])]
    else:
        lines.append(f"No disponible: {land.get('reason', land.get('warnings'))}")
    lines += ["", "## Capas opcionales", "", f"- regiones: **{reg.get('status')}**", f"- profundidad relativa: **{dep.get('status')}**", "",
              "Límites: 2D, silueta con ropa/pose; no es 3D ni valida R1–R6/R7. `measurement_fit` sigue false."]
    (out / f"{stem}_fit_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("TRAZOFIT_OK", json.dumps({"view": args.view, "status": conf, "iou": sil["iou"], "landmark_quality": land.get("quality"),
                                      "landmarks_inliers": land.get("inliers"), "landmarks_error_p95_px": land.get("error", {}).get("p95_px"),
                                      "report": str(jp)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
