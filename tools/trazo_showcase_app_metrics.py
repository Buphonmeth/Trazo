#!/usr/bin/env python3
"""Medición nativa de la muestra T3 v02 (7 variantes ×3 vistas) con TrazoCompare.exe."""
from __future__ import annotations
import hashlib, json, subprocess
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "docs/references/morph_candidates/T3_SHOWCASE_V02.json"
OUT = ROOT / "docs/references/app_candidate_metrics/t3_morph_v02_showcase"
COMPARE = ROOT / "dist/compare/TrazoCompare.exe"
VIEWS = ("front", "side", "back")


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    reg = json.loads(REG.read_text(encoding="utf-8")); OUT.mkdir(parents=True, exist_ok=True)
    if reg.get("source", {}).get("hash_match") is not True: raise SystemExit("hash de fuente no coincide")
    rows = []; allreports = {}
    for tag, v in reg["variants"].items():
        rrow = {"variant": tag, "purpose": v["purpose"], "views": {}}
        for view in VIEWS:
            ref = ROOT / reg["baseline_renders"][view]; mod = ROOT / v["renders"][view]; rp = OUT / f"{tag}_{view}.json"
            r = subprocess.run([str(COMPARE), str(ref), str(mod), str(rp)], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
            if r.returncode != 0 or not rp.exists(): raise SystemExit(f"TrazoCompare falló {tag} {view}: rc={r.returncode} {r.stdout.decode('utf-8','replace')[-300:]}")
            d = json.loads(rp.read_text(encoding="utf-8")); br = d.get("bands_ref", []) or []; bm = d.get("bands_model", []) or []; diffs = [float(b) - float(a) for a, b in zip(br, bm)]
            rrow["views"][view] = {"iou": d.get("iou"), "boundary_error_px_median": d.get("boundary_error_px_median"), "boundary_error_px_p95": d.get("boundary_error_px_p95"), "reference_foreground_px": d.get("reference_foreground_px"), "model_foreground_px": d.get("model_foreground_px"), "best_alignment": d.get("best_alignment"), "n_bands": len(diffs), "max_abs_band_delta_px_at_512": round(max(abs(x) for x in diffs), 4) if diffs else None}
            allreports[f"{tag}_{view}"] = f"docs/references/app_candidate_metrics/t3_morph_v02_showcase/{tag}_{view}.json"
        ious = [rrow["views"][v]["iou"] for v in VIEWS]; rrow["mean_iou"] = round(float(sum(ious) / len(ious)), 5); rrow["min_iou"] = round(float(min(ious)), 5); rrow["max_boundary_p95"] = max(rrow["views"][v]["boundary_error_px_p95"] for v in VIEWS); rows.append(rrow)
        print("SHOWCASE_APP", tag, json.dumps({"mean_iou": rrow["mean_iou"], "ious": {v: rrow["views"][v]["iou"] for v in VIEWS}, "p95": {v: rrow["views"][v]["boundary_error_px_p95"] for v in VIEWS}}, ensure_ascii=False), flush=True)
    summary = {"schema": "trazo.showcase_app_metrics/1", "generated_at": now(), "status": "MEDIDO_POR_APP_TRAZOSCOMPARE / MUESTRA_EXPERIMENTAL_PARA_DECISION / NO APROBADA", "showcase_registry": "docs/references/morph_candidates/T3_SHOWCASE_V02.json", "native_tool": "dist/compare/TrazoCompare.exe", "reference_meaning": "render baseline T3 v01 de la misma vista (regresión/cambio de forma, no verdad anatómica)", "rows": rows, "reports": allreports, "interpretation": {"note": "A mayor cambio de dosis, la comparación nativa cuantifica cuánto se separa del baseline; IoU menor no significa menos calidad por sí solo, ni valida R1–R6/R7.", "no_approval": True}}
    # Hoja matriz baseline + todos los variantes
    tile_w, tile_h = 250, 333; gap = 16; header = 76; rowstep = tile_h + 34; labels = [("baseline_v01", "BASELINE T3 v01 (referencia)")] + [(k, k + " · " + v["purpose"][:44]) for k, v in reg["variants"].items()]
    W = gap + 3 * (tile_w + gap); H = header + len(labels) * rowstep + 30; sheet = Image.new("RGB", (W, H), (22, 26, 33)); dr = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 18); small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 14)
    except Exception: font = small = ImageFont.load_default()
    dr.text((gap, 8), "Trazo · MUESTRA T3 v02 de dosis alta · 7 variantes × 3 vistas · NO APROBADA", fill=(255, 195, 90), font=font)
    for ri, (tag, label) in enumerate(labels):
        y = header + ri * rowstep; dr.text((gap, y - 24), label, fill=(235, 240, 250), font=small)
        for ci, view in enumerate(VIEWS):
            p = ROOT / (reg["baseline_renders"][view] if tag == "baseline_v01" else reg["variants"][tag]["renders"][view]); im = Image.open(p).convert("RGB").resize((tile_w - 2, tile_h), Image.LANCZOS); x = gap + ci * (tile_w + gap); sheet.paste(im, (x, y)); dr.text((x + 2, y + 3), view, fill=(190, 200, 215), font=small)
    sheetp = OUT / "showcase_matrix.png"; sheet.save(sheetp)
    # Hoja grande baseline vs global
    big_w, big_h = 420, 560; big = Image.new("RGB", (gap + 3 * (big_w + gap), 2 * (big_h + 30) + header + 10), (22, 26, 33)); bd = ImageDraw.Draw(big)
    try: bfont = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 20)
    except Exception: bfont = font
    bd.text((gap, 8), "Trazo · baseline vs muestra GLOBAL v02 · NO CANDIDATA / NO APROBADA", fill=(255, 195, 90), font=bfont)
    for ri, (tag, title) in enumerate([("baseline_v01", "BASELINE T3 v01"), ("global_showcase", "GLOBAL v02 · muestra para decisión")]):
        y = header + 10 + ri * (big_h + 30); bd.text((gap, y - 24), title, fill=(235, 240, 250), font=bfont)
        for ci, view in enumerate(VIEWS):
            p = ROOT / (reg["baseline_renders"][view] if tag == "baseline_v01" else reg["variants"][tag]["renders"][view]); im = Image.open(p).convert("RGB").resize((big_w, big_h), Image.LANCZOS); big.paste(im, (gap + ci * (big_w + gap), y))
    bigp = OUT / "baseline_vs_global.png"; big.save(bigp)
    summary["showcase_matrix"] = str(sheetp.relative_to(ROOT)).replace("\\", "/"); summary["baseline_vs_global"] = str(bigp.relative_to(ROOT)).replace("\\", "/"); (OUT / "APP_SHOWCASE_METRICS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SHOWCASE_APP_OK", json.dumps({"status": summary["status"], "rows": [{"variant": r["variant"], "mean_iou": r["mean_iou"], "min_iou": r["min_iou"], "max_p95": r["max_boundary_p95"]} for r in rows], "matrix": summary["showcase_matrix"], "big": summary["baseline_vs_global"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
