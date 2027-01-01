#!/usr/bin/env python3
"""Mide un candidato T3 con el binario nativo TrazoCompare.exe de la app.

Referencia = render baseline T3 de la misma vista (regresión de cambio de forma);
modelo = render del candidato. No usa la referencia baseline como verdad
anatómica ni valida R1–R6/R7. Guarda informes nativos, resumen y hoja de contacto.
"""
from __future__ import annotations
import hashlib, json, subprocess
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CAND = ROOT / "docs/references/morph_candidates/T3_MORPH_V03_LEGS_CANDIDATE.json"
OUT = ROOT / "docs/references/app_candidate_metrics/t3_morph_v03_legs"
COMPARE = ROOT / "dist/compare/TrazoCompare.exe"
VIEWS = ("front", "side", "back")


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    c = json.loads(CAND.read_text(encoding="utf-8"))
    if c.get("status") != "CANDIDATO_EXPERIMENTAL_V03_PIERNAS_NO_APROBADO": raise SystemExit("candidato no está en estado experimental esperado: " + str(c.get("status")))
    OUT.mkdir(parents=True, exist_ok=True)
    native = {}; rows = []
    for view in VIEWS:
        ref = ROOT / c["baseline_renders"][view]; mod = ROOT / c["candidate_renders"][view]; rp = OUT / f"{view}.json"
        r = subprocess.run([str(COMPARE), str(ref), str(mod), str(rp)], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
        if r.returncode != 0 or not rp.exists(): raise SystemExit(f"TrazoCompare falló {view}: rc={r.returncode} {r.stdout.decode('utf-8','replace')[-300:]}")
        d = json.loads(rp.read_text(encoding="utf-8")); native[view] = d
        rows.append({"view": view, "iou": d.get("iou"), "boundary_error_px_median": d.get("boundary_error_px_median"), "boundary_error_px_p95": d.get("boundary_error_px_p95"), "reference_foreground_px": d.get("reference_foreground_px"), "model_foreground_px": d.get("model_foreground_px"), "best_alignment": d.get("best_alignment")})
        print("APP_COMPARE", view, json.dumps(rows[-1], ensure_ascii=False), flush=True)
    # native bands: store max abs band delta to make resumen compact; full reports keep arrays
    for row in rows:
        d = native[row["view"]]; br = d.get("bands_ref", []) or []; bm = d.get("bands_model", []) or []; diffs = [float(b) - float(a) for a, b in zip(br, bm)]; row["max_abs_band_delta_px_at_512"] = round(max(abs(x) for x in diffs), 4) if diffs else None; row["n_bands"] = len(diffs)
    status = "MEDIDO_POR_APP_TRAZOSCOMPARE / CAMBIO_RESPECTO_BASELINE / NO_APROBADO"
    summary = {"schema": "trazo.app_candidate_metrics/1", "generated_at": now(), "status": status, "candidate_registry": "docs/references/morph_candidates/T3_MORPH_V01_CANDIDATE.json", "candidate_status": c["status"], "reference_meaning": "render baseline T3 de la misma vista (no verdad anatómica; mide cambio/regresión de forma)", "native_tool": "dist/compare/TrazoCompare.exe", "rows": rows, "informes_nativos": {v: {"report": f"docs/references/app_candidate_metrics/t3_morph_v01/{v}.json", "sha256": sha(OUT / f"{v}.json")} for v in VIEWS}, "source_render_hashes": {"baseline": {v: sha(ROOT / c["baseline_renders"][v]) for v in VIEWS}, "candidate": {v: sha(ROOT / c["candidate_renders"][v]) for v in VIEWS}}, "interpretation": {"what_app_measures": "IoU, error de borde y bandas por altura del render candidato frente al render baseline usando TrazoCompare nativo.", "what_it_does_not_measure": "No valida R1–R6, R7, anatomía 3D real, ni aprobación de base; una diferencia pequeña es esperable por un cambio de morph de muslo poco intenso.", "no_autoapproval": True}}
    (OUT / "APP_CANDIDATE_METRICS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    # contact sheet
    tile_w, tile_h = 300, 400; row_gap = 30; top = 70; sheet = Image.new("RGB", (tile_w * 3 + 80, top + tile_h * 2 + row_gap + 70), (24, 28, 34)); dr = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 20); small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16)
    except Exception: font = small = ImageFont.load_default()
    dr.text((20, 10), "Trazo · candidato T3 experimental v03 · muslo 1.00 + pantorrilla 0.70 · NO APROBADO", fill=(255, 195, 90), font=font)
    for row, tag in enumerate(("BASELINE T3 · columnas: frente | perfil | espalda", "CANDIDATO v03 · muslo 1.00 + pantorrilla 0.70 · columnas: frente | perfil | espalda")):
        y = top + row * (tile_h + row_gap + 24)
        dr.text((20, y - 26), tag, fill=(235, 240, 250), font=font)
        for col, view in enumerate(VIEWS):
            p = ROOT / (c["baseline_renders"][view] if row == 0 else c["candidate_renders"][view]); im = Image.open(p).convert("RGB"); im = im.resize((tile_w - 10, tile_h), Image.LANCZOS); x = 20 + col * (tile_w + 10); sheet.paste(im, (x, y))
    sheet_path = OUT / "contact_sheet.png"; sheet.save(sheet_path)
    summary["contact_sheet"] = str(sheet_path.relative_to(ROOT)).replace("\\", "/"); (OUT / "APP_CANDIDATE_METRICS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("APP_CANDIDATE_METRICS_OK", json.dumps({"status": status, "rows": rows, "contact_sheet": summary["contact_sheet"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
