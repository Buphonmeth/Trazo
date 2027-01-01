#!/usr/bin/env python3
"""TrazoIntake — admisión LOCAL de una imagen de referencia (IA local, sin Internet).

Flujo:
  imagen local elegida por el usuario
  → copia intacta + SHA-256 en docs/references/local_intake/<id>/
  → segmentación con BiRefNet-general-lite ONNX en CPU (TrazoMeasure.exe local)
  → detección/separación de paneles (single/multi/triptych) mediante proyección de columnas
  → TrazoMeasure por panel: máscara, foreground, bbox, ancho/alto, centroide, 21 bandas
  → measurements.json + INTAKE_REGISTRY.json reutilizable por TrazoFit/TrazoReview.

NO hay peticiones de red, descargas, APIs ni servicios externos. El modelo ONNX
debe existir ya en dist/measure; si falta, falla y lo dice (no lo descarga).
Uso: python tools/trazo_intake.py --image "C:\\ruta\\imagen.jpg" [--layout auto|single|triptych]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MEASURE = ROOT / "dist/measure/TrazoMeasure.exe"
MODEL = ROOT / "dist/measure/birefnet-general-lite.onnx"
DEFAULT_ROOT = ROOT / "docs/references/local_intake"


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


def measure(image: Path, mask: Path, out_json: Path) -> dict:
    if not MEASURE.exists() or not MODEL.exists():
        raise SystemExit("FALTA_MODELO_LOCAL: se requiere dist/measure/TrazoMeasure.exe y birefnet-general-lite.onnx; este script no descarga nada")
    r = subprocess.run([str(MEASURE), str(MODEL), str(image), str(mask), str(out_json)],
                       cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    txt = r.stdout.decode("utf-8", "replace")
    if r.returncode != 0 or not out_json.exists():
        raise SystemExit(f"MEDICION_LOCAL_FALLIDA: {txt[-1200:]}")
    d = json.loads(out_json.read_text(encoding="utf-8"))
    return {"stdout": txt.strip().splitlines()[-2:], "measure": d}


def panel_boxes(mask: np.ndarray, layout: str) -> tuple[str, list[tuple[int, int]]]:
    w = mask.shape[1]
    if layout == "single":
        return "single", [(0, w)]
    col = (mask > 0).any(axis=0)
    # unir huecos estrechos (pelo/brazos no deben partir una figura)
    gap = max(3, int(w * 0.012))
    idx = np.where(col)[0]
    if len(idx) == 0:
        return "single", [(0, w)]
    runs = []
    start = prev = int(idx[0])
    for x in idx[1:]:
        x = int(x)
        if x - prev > gap:
            runs.append((start, prev)); start = x
        prev = x
    runs.append((start, prev))
    runs = [(a, b) for a, b in runs if (b - a + 1) >= max(8, int(w * 0.04))]
    if layout == "triptych":
        if len(runs) == 3:
            return "triptych", runs
        # si el modelo no separó lo suficiente, usar tercios con muesca interna
        return "triptych", [(0, w // 3), (w // 3, 2 * w // 3), (2 * w // 3, w)]
    if layout == "auto" and 2 <= len(runs) <= 4:
        return ("triptych" if len(runs) == 3 else "multi"), runs
    return "single", [(0, w)]


def summarize(d: dict) -> dict:
    bx = d.get("bbox") or [0, 0, 0, 0]
    return {"foreground_px": d.get("foreground_px"), "bbox": bx, "width_px": bx[2] - bx[0] + 1,
            "height_px": bx[3] - bx[1] + 1, "centroid": d.get("centroid"),
            "max_row_width_px": d.get("max_row_width_px"), "max_row_width_y": d.get("max_row_width_y"),
            "bands_pct_height": d.get("bands_pct_height")}


def mask_from_file(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def boundary_edge_score(gray: np.ndarray, m: np.ndarray) -> float:
    """Media de gradiente de imagen en el borde de la máscara (0..1 aprox)."""
    g = gray.astype(np.float32) / 255.0
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.sqrt(gx * gx + gy * gy)
    u = m.astype(np.uint8)
    er = cv2.erode(u, np.ones((3, 3), np.uint8), iterations=1) > 0
    di = cv2.dilate(u, np.ones((3, 3), np.uint8), iterations=1) > 0
    band = (u > 0) & ~er | (di & ~(u > 0))
    return float(mag[band].mean()) if band.any() else 0.0


def _clean_mask(m: np.ndarray) -> np.ndarray:
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    keep = np.zeros(m.shape, np.uint8); minarea = max(12, int(m.shape[0] * m.shape[1] * 0.0005))
    for j in range(1, n):
        if int(st[j, cv2.CC_STAT_AREA]) >= minarea: keep |= (lab == j).astype(np.uint8)
    return keep.astype(bool)


def _grabcut_candidate(bgr: np.ndarray, base: np.ndarray, radius: int, iters: int = 3) -> np.ndarray:
    """Refinamiento clásico local (GrabCut, OpenCV) en la banda del borde; no IA/generativo."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1, 2 * radius + 1))
    u = base.astype(np.uint8)
    sure_fg = cv2.erode(u, k, iterations=1) > 0
    dil = cv2.dilate(u, k, iterations=1) > 0
    gc = np.full(u.shape, cv2.GC_BGD, np.uint8)
    gc[sure_fg] = cv2.GC_FGD
    gc[dil & ~sure_fg] = cv2.GC_PR_FGD
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, gc, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    return _clean_mask(np.isin(gc, [cv2.GC_FGD, cv2.GC_PR_FGD]))


def summarize_mask(m: np.ndarray) -> dict:
    ys, xs = np.where(m)
    if len(xs) == 0: return {"foreground_px": 0, "bbox": [0, 0, 0, 0], "width_px": 0, "height_px": 0,
                             "centroid": None, "max_row_width_px": 0, "max_row_width_y": 0, "bands_pct_height": []}
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()); h, w = m.shape
    rows = {}
    for y in range(y0, y1 + 1):
        rx = np.where(m[y])[0]
        if len(rx): rows[y] = (int(rx.min()), int(rx.max()))
    mw = max(rows.items(), key=lambda kv: kv[1][1] - kv[1][0] + 1)
    bands = []
    for k in range(21):
        y = int(round(y0 + (y1 - y0) * k / 20)); lr = rows.get(y)
        wid = (lr[1] - lr[0] + 1) if lr else 0
        bands.append([k * 5, y, wid, round(wid / max(1, w), 4)])
    return {"foreground_px": int(m.sum()), "bbox": [x0, y0, x1, y1], "width_px": x1 - x0 + 1, "height_px": y1 - y0 + 1,
            "centroid": [round(float(xs.mean()), 2), round(float(ys.mean()), 2)], "max_row_width_px": int(mw[1][1] - mw[1][0] + 1),
            "max_row_width_y": int(mw[0]), "bands_pct_height": bands}


def refine_candidates(crop_bgr: np.ndarray, raw: np.ndarray, correction: np.ndarray | None, prior: dict) -> tuple[np.ndarray, list[dict], str, str]:
    """Evalúa crudo + refinamientos GrabCut y elige. Score no supervisado: borde - lambda*|log(área rel)|.
    Con corrección del usuario, la verdad local (Dice) manda. El perfil histórico solo desempata."""
    gray = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY); raw_area = max(1, int(raw.sum()))
    cands = [("raw_local_ai", raw)]
    for radius in (4, 6, 8):
        try: cands.append((f"grabcut_borde_r{radius}", _grabcut_candidate(crop_bgr, raw, radius)))
        except Exception:
            pass
    rows = []
    for name, m in cands:
        area = max(1, int(m.sum())); edge = boundary_edge_score(gray, m)
        rel = float(np.log(area / raw_area)); heur = edge - 0.15 * abs(rel)
        changed = float((m != raw).mean())
        row = {"candidate": name, "foreground_px": int(area), "area_delta_pct": round(100 * (area - raw_area) / raw_area, 3),
               "changed_fraction_vs_raw": round(changed, 5), "boundary_edge_score": round(edge, 6),
               "heuristic_score": round(heur, 6)}
        if correction is not None and correction.shape == m.shape:
            inter = int((m & correction).sum()); den = int(m.sum() + correction.sum())
            row["dice_vs_user_correction"] = round(2 * inter / den, 5) if den else None
        rows.append(row)
    if any("dice_vs_user_correction" in r for r in rows):
        # verdad local del usuario: máximo Dice; empate → mayor heurística
        best = max(rows, key=lambda r: ((r.get("dice_vs_user_correction") is not None), r.get("dice_vs_user_correction") or 0, r["heuristic_score"]))
        mode = "user_correction_dice"
    else:
        best = max(rows, key=lambda r: r["heuristic_score"])
        # empates casi exactos: desempata el perfil histórico local
        close = [r for r in rows if r["heuristic_score"] >= best["heuristic_score"] - 0.0005]
        if len(close) > 1:
            pref = prior.get("preferred_candidate")
            pm = next((r for r in close if r["candidate"] == pref), None)
            if pm is not None: best = pm
        mode = "heuristic_edge_area"
    chosen = next(m for name, m in cands if name == best["candidate"])
    return chosen, rows, best["candidate"], mode


def main():
    ap = argparse.ArgumentParser(description="TrazoIntake — admisión local de referencia; IA ONNX local, sin red")
    ap.add_argument("--image", required=True); ap.add_argument("--layout", choices=["auto", "single", "triptych"], default="auto")
    ap.add_argument("--out-root", default=str(DEFAULT_ROOT)); ap.add_argument("--force", action="store_true")
    ap.add_argument("--note", default="")
    ap.add_argument("--correction-mask", help="Máscara corregida por el usuario para una imagen de UN panel: verdad local para Dice")
    ap.add_argument("--corrections-dir", help="Carpeta con panel_1_correction.png, panel_2_correction.png... para feedback multípanel")
    args = ap.parse_args()
    image = Path(args.image).expanduser()
    if not image.is_absolute(): image = (ROOT / image).resolve()
    if not image.exists(): raise SystemExit(f"IMAGEN_NO_ENCONTRADA {image}")
    outroot = Path(args.out_root).expanduser(); outroot = outroot if outroot.is_absolute() else (ROOT / outroot)
    outroot.mkdir(parents=True, exist_ok=True)
    # Solo se permiten utilidades locales: comprobar que el modelo está antes de tocar nada
    if not MEASURE.exists() or not MODEL.exists():
        raise SystemExit("FALTA_MODELO_LOCAL: falta TrazoMeasure.exe o birefnet-general-lite.onnx; no se descarga por red")
    source_sha = sha(image); im = cv2.imread(str(image), cv2.IMREAD_COLOR)
    if im is None: raise SystemExit("IMAGEN_ILEGIBLE")
    h, w = im.shape[:2]
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", image.stem).strip("_")[:48] or "referencia"
    ident = f"{slug}_{source_sha[:10]}"
    entry = outroot / ident
    reg_path = outroot / "INTAKE_REGISTRY.json"
    try: reg = json.loads(reg_path.read_text(encoding="utf-8"))
    except Exception: reg = {"schema": "trazo.local_intake_registry/1", "records": []}
    for old in reg.get("records", []):
        if old.get("source_sha256") == source_sha and old.get("id") == ident and not args.force:
            print("TRAZO_INTAKE_EXISTING", json.dumps({"id": ident, "measurements": old.get("measurements_path")}, ensure_ascii=False))
            return 0
    entry.mkdir(parents=True, exist_ok=True)
    # copia intacta de la fuente
    src_copy = entry / ("source" + image.suffix.lower())
    shutil.copyfile(image, src_copy)
    if sha(src_copy) != source_sha: raise SystemExit("COPIA_NO_IDENTICA")
    # 1) máscara completa local (solo BiRefNet local, CPU ONNX)
    full_mask = entry / "full_mask.bmp"; full_json = entry / "full_measure.json"
    full = measure(image, full_mask, full_json)
    mask_arr = np.asarray(Image.open(full_mask).convert("L")) > 127
    layout_used, boxes = panel_boxes(mask_arr, args.layout)
    # Perfil de calibración local: se adapta con las imágenes procesadas (no toca los pesos ONNX)
    profile_path = outroot / "CALIBRATION_PROFILE.json"
    try: profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except Exception: profile = {"schema": "trazo.intake_calibration/1", "version": 1, "processed_images": 0,
                                  "candidates": {}, "history": [], "mechanism": "selección local de refinamiento + feedback de corrección del usuario"}
    profile.setdefault("candidates", {}); profile.setdefault("history", [])
    panels = []
    if args.correction_mask and len(boxes) != 1:
        raise SystemExit("USA --corrections-dir para una referencia con varios paneles (la máscara única no corresponde a todos)")
    for i, (x0, x1) in enumerate(boxes, 1):
        x0 = max(0, x0 - 2); x1 = min(w, x1 + 3)
        crop = im[:, x0:x1].copy(); cp = entry / f"panel_{i}.png"; cv2.imwrite(str(cp), crop)
        raw_mask = entry / f"panel_{i}_raw_mask.bmp"; mj = entry / f"panel_{i}_measure.json"
        res = measure(cp, raw_mask, mj)
        raw = mask_from_file(raw_mask)
        # verdad local opcional del usuario (feedback real, no autoetiquetado)
        correction = None; correction_file = None
        if args.correction_mask:
            correction_file = Path(args.correction_mask); correction_file = correction_file if correction_file.is_absolute() else (ROOT / correction_file)
        elif args.corrections_dir:
            cd = Path(args.corrections_dir); cd = cd if cd.is_absolute() else (ROOT / cd)
            cand = cd / f"panel_{i}_correction.png"
            if cand.exists(): correction_file = cand
        if correction_file and correction_file.exists():
            c = cv2.imread(str(correction_file), cv2.IMREAD_GRAYSCALE)
            if c is not None:
                if c.shape != raw.shape: c = cv2.resize(c, (raw.shape[1], raw.shape[0]), interpolation=cv2.INTER_NEAREST)
                correction = c > 127
                shutil.copyfile(correction_file, entry / f"panel_{i}_correction.png")
        chosen, rows, chosen_name, mode = refine_candidates(crop, raw, correction, profile)
        mask = entry / f"panel_{i}_mask.bmp"; cv2.imwrite(str(mask), (chosen.astype(np.uint8) * 255))
        # actualizar perfil local con la evidencia de ESTA imagen
        for row in rows:
            nm = row["candidate"]; c = profile["candidates"].setdefault(nm, {"evaluations": 0, "wins": 0, "score_sum": 0.0, "score_ema": None, "feedback_examples": 0, "dice_sum": 0.0, "dice_mean": None})
            c["evaluations"] += 1; c["wins"] += int(nm == chosen_name)
            c["score_sum"] = round(float(c.get("score_sum", 0.0)) + row["heuristic_score"], 6)
            c["score_ema"] = row["heuristic_score"] if c.get("score_ema") is None else round(0.8 * float(c["score_ema"]) + 0.2 * row["heuristic_score"], 6)
            if "dice_vs_user_correction" in row and row["dice_vs_user_correction"] is not None:
                c["feedback_examples"] = int(c.get("feedback_examples", 0)) + 1; c["dice_sum"] = round(float(c.get("dice_sum", 0.0)) + row["dice_vs_user_correction"], 6)
                c["dice_mean"] = round(c["dice_sum"] / c["feedback_examples"], 5)
            c["win_rate"] = round(c["wins"] / max(1, c["evaluations"]), 4); c["mean_heuristic_score"] = round(c["score_sum"] / max(1, c["evaluations"]), 6)
        # preferido histórico: Dice si hay feedback; si no, tasa de victorias y luego score
        cands = list(profile["candidates"].items())
        def prefkey(kv):
            name, c = kv
            if int(c.get("feedback_examples", 0)) > 0: return (2, c.get("dice_mean") or 0.0, c.get("win_rate") or 0.0)
            return (1, c.get("win_rate") or 0.0, c.get("score_ema") or 0.0)
        pref = max(cands, key=prefkey)[0] if cands else "raw_local_ai"
        profile["preferred_candidate"] = pref
        panels.append({"panel_index": i, "label": f"vista_{i}", "crop_x_range": [x0, x1], "panel_image": rel(cp),
                       "raw_mask": rel(raw_mask), "mask": rel(mask), "measure_json": rel(mj),
                       "native_measure_json": rel(mj), "native_measure_raw": summarize(res["measure"]),
                       "measure_sha256": sha(mj), "mask_sha256": sha(mask),
                       "measure": summarize_mask(chosen),
                       "adaptive": {"candidates": rows, "chosen_candidate": chosen_name, "selection_mode": mode,
                                    "user_correction_used": bool(correction is not None), "history_preferred_before": profile.get("preferred_candidate")}})
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    profile["processed_images"] = int(profile.get("processed_images", 0)) + 1; profile["updated"] = created
    profile["history"].append({"id": ident, "at": created, "panels": len(panels),
                               "chosen": [p["adaptive"]["chosen_candidate"] for p in panels],
                               "feedback_panels": sum(1 for p in panels if p["adaptive"]["user_correction_used"]),
                               "preferred_after": profile.get("preferred_candidate")})
    profile["history"] = profile["history"][-100:]
    profile["note"] = "Calibración local: evalúa candidatos de refinamiento por imagen; aprende preferencias de las imágenes procesadas y de correcciones del usuario. No reentrena ni modifica los pesos ONNX; sin Internet; no valida R1–R6/R7."
    profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    record = {"id": ident, "created_at": created, "source_name": image.name, "original_path": str(image),
              "archived_source": rel(src_copy), "source_sha256": source_sha, "bytes": image.stat().st_size,
              "width": w, "height": h, "layout_requested": args.layout, "layout_used": layout_used,
              "panel_count": len(panels), "ai_local": True, "network_used": False,
              "model": "BiRefNet-general-lite ONNX local en CPU (dist/measure/birefnet-general-lite.onnx)",
              "segmentation_engine": "TrazoMeasure.exe nativo local; sin descargas ni API", "full_mask": rel(full_mask),
              "full_measure_json": rel(full_json), "panels": panels,
              "adaptive_calibration": {"profile": rel(profile_path), "preferred_candidate": profile.get("preferred_candidate"),
                                        "processed_images": profile.get("processed_images"), "weights_frozen": True,
                                        "note": "El perfil local adapta la selección de refinamiento; no reentrena la red. La máscara cruda se conserva."},
              "note": args.note, "status": "ADMITIDA_Y_MEDIDA_LOCALMENTE", "validation": "NO_VALIDA_R1-R6/R7; measurement_fit sigue false"}
    mpath = entry / "measurements.json"; mpath.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    record["measurements_path"] = rel(mpath); record["measurements_sha256"] = sha(mpath)
    # registro: reemplazar por id (idempotente) y escribir
    recs = [r for r in reg.get("records", []) if r.get("id") != ident]; recs.append(record); recs.sort(key=lambda r: r.get("created_at", ""))
    reg.update({"schema": "trazo.local_intake_registry/1", "updated": created, "records": recs,
                "note": "Registro de referencias admitidas localmente. IA local (ONNX CPU) permitida; sin Internet. No valida R1–R6/R7."})
    reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("TRAZO_INTAKE_OK", json.dumps({"id": ident, "layout": layout_used, "panels": [{"index": p["panel_index"], "fg": p["measure"]["foreground_px"], "bbox": p["measure"]["bbox"], "chosen": p["adaptive"]["chosen_candidate"]} for p in panels], "profile": profile.get("preferred_candidate"), "measurements": rel(mpath), "registry": rel(reg_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
