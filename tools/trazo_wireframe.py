#!/usr/bin/env python3
"""TrazoWire — generador de wireframe 2D de medición estandarizada.

Lee el plan canónico docs/references/WIREFRAME_MEASUREMENT_PLAN.json y, para una
imagen/panel con máscara elegida de TrazoIntake:
  - detecta 23 landmarks RTMW Wholebody XL en LOCAL (caché local, sin Internet);
  - marca válidos/inválidos por score>=0.55 e in-frame (nunca inventa inválidos);
  - mide 12 segmentos esqueléticos con ratio a reference_scale_px;
  - mide 21 bandas de silueta sobre la máscara elegida;
  - dibuja overlay con esqueleto, 5 estaciones por segmento y bandas;
  - guarda JSON trazable + PNG.
Es 2D: no es mesh 3D, no valida R1–R6/R7 ni desbloquea measurement_fit.

Uso simple:
  python tools/trazo_wireframe.py --image panel.png --mask panel_mask.bmp --out-prefix build/wireframe/test --label test
Todos los paneles de la base de referencias:
  python tools/trazo_wireframe.py --all
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PLAN_PATH = ROOT / "docs/references/WIREFRAME_MEASUREMENT_PLAN.json"
DB_PATH = ROOT / "docs/references/reference_database/REFERENCE_DB.json"
OUTDIR = ROOT / "docs/references/wireframe"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p)


def load_plan() -> dict:
    return json.loads(PLAN_PATH.read_text(encoding="utf-8"))


def generate(image_path: Path, mask_path: Path, out_prefix: Path, label: str, plan: dict, reference_extra: dict | None = None) -> dict:
    import trazo_fit  # utilidades locales existentes: RTMW Wholebody XL en caché local
    img = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if img is None: raise RuntimeError("imagen ilegible")
    m = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
    if m is None: raise RuntimeError("máscara ilegible")
    mask = cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST) > 127 if m.shape != img.shape[:2] else m > 127
    H, W = img.shape[:2]
    det = trazo_fit.detect_landmarks(image_path)
    if not det.get("available"):
        raise RuntimeError(f"RTMW no disponible: {det.get('reason')}")
    pts = det.get("points", [])
    score_min = float(plan.get("confidence_min", 0.55))
    valid = [bool(p.get("in_frame") and float(p.get("score", 0)) >= score_min) for p in pts]
    reasons = []
    for i, p in enumerate(pts):
        if valid[i]: reasons.append(None)
        elif not p.get("in_frame"): reasons.append("outside_frame")
        else: reasons.append(f"score_below_{score_min}")
    # máscara resumen/bbox
    ys, xs = np.where(mask)
    if len(xs):
        bx = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]; bw, bh = bx[2] - bx[0] + 1, bx[3] - bx[1] + 1
        bbox = bx; fg = int(mask.sum())
    else:
        bbox = None; bw = bh = 0; fg = 0
    def dist(i, j):
        if i >= len(pts) or j >= len(pts): return None
        return float(np.hypot(pts[i]["x"] - pts[j]["x"], pts[i]["y"] - pts[j]["y"]))
    # reference_scale: regla fija primaria/fallback; registrar siempre
    ref_scale = None; scale_source = None
    if valid[5] and valid[6] and dist(5, 6) > 5:
        ref_scale = dist(5, 6); scale_source = "SG01_ancho_hombros"
    elif valid[11] and valid[12] and dist(11, 12) > 5:
        ref_scale = dist(11, 12); scale_source = "SG02_ancho_caderas"
    elif bh:
        ref_scale = bh / 3.0; scale_source = "altura_bbox_visible_div_3_fallback"
    else:
        ref_scale = H / 3.0; scale_source = "altura_imagen_div_3_fallback_sin_mascara"
    # origen para coordenadas normalizadas: midpoint de caderas si es válido; si no centro de bbox o imagen
    if valid[11] and valid[12]:
        ox = (pts[11]["x"] + pts[12]["x"]) / 2.0; oy = (pts[11]["y"] + pts[12]["y"]) / 2.0; origin = "midpoint_caderas_validas"
    elif bbox:
        ox = (bbox[0] + bbox[2]) / 2.0; oy = (bbox[1] + bbox[3]) / 2.0; origin = "centro_bbox_mascara_fallback"
    else:
        ox, oy = W / 2.0, H / 2.0; origin = "centro_imagen_fallback"
    landmarks = []
    for i, p in enumerate(pts):
        ok = valid[i]
        landmarks.append({"id": f"P{i:02d}", "index": i, "name": plan["landmarks"][i]["name"],
                          "x_px": round(float(p["x"]), 3), "y_px": round(float(p["y"]), 3),
                          "score": round(float(p["score"]), 4), "in_frame": bool(p.get("in_frame")), "valid": ok,
                          "reason": reasons[i], "norm_x": round((float(p["x"]) - ox) / ref_scale, 5) if ok else None,
                          "norm_y": round((float(p["y"]) - oy) / ref_scale, 5) if ok else None})
    segments = []
    for s in plan["skeleton_segments"]:
        a, b = s["a"], s["b"]; ok = valid[a] and valid[b]
        v = dist(a, b) if ok else None
        segments.append({"id": s["id"], "name": s["name"], "a": a, "b": b, "kind": s["kind"], "valid": ok,
                         "value_px": round(v, 4) if v is not None else None,
                         "ratio_to_reference_scale": round(v / ref_scale, 5) if v is not None else None,
                         "reason": None if ok else f"endpoint_invalid: a={'ok' if valid[a] else reasons[a]}, b={'ok' if valid[b] else reasons[b]}"})
    bands = []
    if len(xs):
        for pct in plan["silhouette_bands_pct"]:
            row = int(round(bbox[1] + (bbox[3] - bbox[1]) * pct / 100.0))
            rx = np.where(mask[row])[0]
            if len(rx):
                l, r = int(rx.min()), int(rx.max()); wid = r - l + 1
                bands.append({"pct_height": pct, "row_y": row, "left_x": l, "right_x": r, "width_px": wid,
                              "width_over_reference_scale": round(wid / ref_scale, 5),
                              "width_over_bbox_height": round(wid / max(1, bh), 5)})
            else:
                bands.append({"pct_height": pct, "row_y": row, "left_x": None, "right_x": None, "width_px": None,
                              "width_over_reference_scale": None, "width_over_bbox_height": None})
    sil = {"foreground_px": fg, "bbox": bbox, "width_px": bw, "height_px": bh,
           "height_over_reference_scale": round(bh / ref_scale, 5) if bh else None,
           "valid_rows": sum(1 for b in bands if b["width_px"] is not None)}
    # overlay
    ov = img.copy()
    if bbox:
        for b in bands:
            if b["left_x"] is not None: cv2.line(ov, (b["left_x"], b["row_y"]), (b["right_x"], b["row_y"]), (130, 130, 130), 1)
    tick = max(2.0, float(plan.get("tick_half_length_fraction_of_scale", 0.035)) * ref_scale)
    for e in plan.get("wireframe_edges", []):
        a, b = e[0], e[1]
        if a < len(pts) and b < len(pts) and valid[a] and valid[b]:
            pa = (int(round(pts[a]["x"])), int(round(pts[a]["y"]))); pb = (int(round(pts[b]["x"])), int(round(pts[b]["y"])))
            cv2.line(ov, pa, pb, (0, 200, 255), 2, cv2.LINE_AA)
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]; L = max(1e-6, float(np.hypot(dx, dy))); nx, ny = -dy / L, dx / L
            for st in plan.get("stations_per_segment", [0, .25, .5, .75, 1]):
                cx = pa[0] + dx * st; cy = pa[1] + dy * st
                cv2.line(ov, (int(round(cx - nx * tick)), int(round(cy - ny * tick))), (int(round(cx + nx * tick)), int(round(cy + ny * tick))), (0, 230, 160), 1, cv2.LINE_AA)
    for i, p in enumerate(pts):
        if valid[i]:
            c = (int(round(p["x"])), int(round(p["y"]))); cv2.circle(ov, c, 4, (255, 200, 0), -1); cv2.circle(ov, c, 4, (30, 30, 30), 1)
    cv2.putText(ov, f"TrazoWire {plan.get('version')} / {label}", (8, max(18, H - 12)), cv2.FONT_HERSHEY_SIMPLEX, max(0.35, min(0.8, W / 900)), (20, 20, 20), 2, cv2.LINE_AA)
    out_prefix.parent.mkdir(parents=True, exist_ok=True); overlay_p = out_prefix.with_suffix(".png"); json_p = out_prefix.with_suffix(".json")
    cv2.imwrite(str(overlay_p), ov)
    rec = {"schema": "trazo.wireframe_measurements/1", "plan_schema": plan.get("schema"), "plan_version": plan.get("version"),
           "plan_sha256": sha(PLAN_PATH), "image": rel(image_path), "image_sha256": sha(image_path), "mask": rel(mask_path), "mask_sha256": sha(mask_path),
           "label": label, "width": W, "height": H, "confidence_min": score_min,
           "reference_scale": {"px": round(ref_scale, 4), "source": scale_source, "origin_x": round(ox, 3), "origin_y": round(oy, 3), "origin_source": origin},
           "landmarks": landmarks, "segments": segments, "silhouette_bands": bands, "silhouette_summary": sil,
           "valid_landmarks": sum(1 for x in valid if x), "total_landmarks": len(valid),
           "valid_segments": sum(1 for s in segments if s["valid"]), "total_segments": len(segments),
           "overlay": rel(overlay_p), "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "reference_extra": reference_extra or {},
           "limitations": plan.get("limitations", [])}
    json_p.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    rec["json"] = rel(json_p)
    return rec


def main():
    ap = argparse.ArgumentParser(description="TrazoWire — generador de wireframe 2D de medición estandarizada")
    ap.add_argument("--image"); ap.add_argument("--mask"); ap.add_argument("--out-prefix"); ap.add_argument("--label", default="panel")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--db", default=str(DB_PATH)); ap.add_argument("--out-dir", default=str(OUTDIR))
    args = ap.parse_args()
    plan = load_plan()
    if args.all:
        dbp = Path(args.db) if Path(args.db).is_absolute() else ROOT / args.db
        db = json.loads(dbp.read_text(encoding="utf-8"))
        outdir = Path(args.out_dir) if Path(args.out_dir).is_absolute() else ROOT / args.out_dir
        outdir.mkdir(parents=True, exist_ok=True)
        entries = []
        intake = {r["id"]: r for r in json.loads((ROOT / "docs/references/local_intake/INTAKE_REGISTRY.json").read_text(encoding="utf-8")).get("records", [])}
        for p in db.get("panels", []):
            rid = p.get("reference_id"); pi = p.get("panel_index")
            try:
                recin = intake[rid]; panel = next(x for x in recin["panels"] if x["panel_index"] == pi)
                imgp = ROOT / panel["panel_image"]; maskp = ROOT / p["chosen_mask"]
                op = outdir / f"{rid}_panel_{pi}"
                rec = generate(imgp, maskp, op, f"{recin.get('source_name','panel')} · p{pi}", plan, {"reference_id": rid, "panel_index": pi, "source_name": recin.get("source_name")})
                entries.append(rec)
                print("WIREFRAME_PANEL_OK", rid, pi, rec["valid_landmarks"], rec["valid_segments"], rec["silhouette_summary"]["valid_rows"], flush=True)
            except Exception as e:
                entries.append({"reference_id": rid, "panel_index": pi, "error": repr(e)}); print("WIREFRAME_PANEL_ERROR", rid, pi, repr(e), flush=True)
        agg = {"schema": "trazo.wireframe_measurements_all/1", "plan": rel(PLAN_PATH), "plan_sha256": sha(PLAN_PATH),
               "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "panel_count": len(entries),
               "valid_panels": sum(1 for e in entries if "error" not in e), "error_panels": sum(1 for e in entries if "error" in e),
               "plan_version": plan.get("version"), "entries": entries,
               "note": "Wireframe 2D de medición; valores normalizados por reference_scale_px de cada panel. No es 3D ni validación R1–R6/R7."}
        out = outdir / "WIREFRAME_MEASUREMENTS.json"; out.write_text(json.dumps(agg, ensure_ascii=False, indent=2), encoding="utf-8")
        print("WIREFRAME_OK", json.dumps({"panels": len(entries), "valid": agg["valid_panels"], "errors": agg["error_panels"], "out": str(out)}, ensure_ascii=False))
        return 0
    if not (args.image and args.mask and args.out_prefix): raise SystemExit("Indica --image --mask --out-prefix, o usa --all")
    imgp = Path(args.image) if Path(args.image).is_absolute() else ROOT / args.image
    maskp = Path(args.mask) if Path(args.mask).is_absolute() else ROOT / args.mask
    op = Path(args.out_prefix) if Path(args.out_prefix).is_absolute() else ROOT / args.out_prefix
    rec = generate(imgp, maskp, op, args.label, plan)
    print("WIREFRAME_OK", json.dumps({"json": rec["json"], "overlay": rec["overlay"], "valid_landmarks": rec["valid_landmarks"], "valid_segments": rec["valid_segments"], "scale_source": rec["reference_scale"]["source"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
