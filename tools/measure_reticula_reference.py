#!/usr/bin/env python3
"""Mide la referencia ilustrativa de retícula en tres vistas (Gemini, 585025 Dm7).
Consume las máscaras/medidas nativas de TrazoMeasure y produce JSON + overlay.
No interpreta la retícula como coordenadas 3D ni como escala métrica."""
from pathlib import Path
import json, hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs/references/imagenes/referencia_reticula_tresvistas_gemini_585025.png"
OUT = ROOT / "docs/references/reticula_tresvistas_gemini_measurements.json"
MEDIA = ROOT / "docs/media/3d/reticula_gemini"
NAMES = ["frontal", "perfil", "espalda"]

full = Image.open(SRC).convert("RGB")
panels = []
overlay = full.copy()
dr = ImageDraw.Draw(overlay)
for i, name in enumerate(NAMES):
    crop = full.crop((i * 341, 0, (i + 1) * 341, 1024)); crop.save(MEDIA / f"panel_{i}.png")
    d = json.loads((ROOT / f"docs/references/reticula_gemini_native/measure_{i}.json").read_text(encoding="utf-8"))
    rows = {int(r[0]): (int(r[1]), int(r[2])) for r in d["rows"]}
    bx = d["bbox"]; w = bx[2] - bx[0] + 1; h = bx[3] - bx[1] + 1
    bands = []
    for pct in range(0, 101, 5):
        y = bx[1] + round((bx[3] - bx[1]) * pct / 100)
        if y in rows:
            x0, x1 = rows[y]; width = x1 - x0 + 1
            bands.append({"pct_height": pct, "row": y, "x0": x0, "x1": x1, "width_px": width,
                          "width_over_visible_height": round(width / h, 4)})
    # banda de ancho máximo (fila ya medida por el nativo)
    max_row = d["max_row_width_y"]; max_x = rows.get(max_row); max_w = max_x[1] - max_x[0] + 1
    panels.append({"name": name, "panel_index": i, "panel_x_offset": i * 341, "panel_width": 341,
                   "bbox_local_including_panel_x": bx, "bbox_global": [bx[0] + i * 341, bx[1], bx[2] + i * 341, bx[3]],
                   "foreground_px": d["foreground_px"], "visible_height_px": h, "width_px": w,
                   "width_over_visible_height": round(w / h, 4), "max_row_width_px": max_w,
                   "max_row_y_local": max_row, "max_row_pct_height": round((max_row - bx[1]) / h * 100, 1),
                   "bands_every_5pct": bands})
    ox = i * 341
    dr.rectangle((ox + bx[0], bx[1], ox + bx[2], bx[3]), outline=(255, 60, 60), width=2)
    dr.line((ox + bx[0], max_row, ox + bx[2], max_row), fill=(255, 200, 0), width=1)
    dr.text((ox + 8, 4), f"{name}  bbox {w}x{h}px", fill=(0, 0, 0))
overlay.save(MEDIA / "overlay_nativo_tres_paneles.png")

obj = {
    "schema": "trazo.reticula_reference_measurements/1",
    "source": "docs/references/imagenes/referencia_reticula_tresvistas_gemini_585025.png",
    "source_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
    "source_size": [1024, 1024],
    "provenance": {"created_with": "Google AI (metadata 'Made with Google AI' / trainedAlgorithmicMedia)", "kind": "imagen generada e ilustrativa de tres vistas con retícula dibujada"},
    "panel_split": {"strategy": "tercios horizontales 0..340, 341..681, 682..1023; 341 px cada uno", "labels_visible": ["De frente", "De perfil", "De espalda"]},
    "measurement_method": {"native_worker": "TrazoMeasure.exe / birefnet-general-lite.onnx", "masks_dir": "docs/references/reticula_gemini_native", "rows": "por fila [y,x0,x1]; bands every 5% from native rows"},
    "panels": panels,
    "results_summary": {p["name"]: {"foreground_px": p["foreground_px"], "bbox_px": [p["width_px"], p["visible_height_px"]],
                                    "max_width_px": p["max_row_width_px"], "max_width_pct_height": p["max_row_pct_height"],
                                    "width_over_visible_height": p["width_over_visible_height"]} for p in panels},
    "limitations": [
        "Imagen generada por IA (metadatos Google AI); no es fotografía ni escaneo 3D.",
        "La retícula está dibujada sobre ropa/pelo y sigue pliegues deformados; no es una malla 3D, no tiene spacing documentado, ni origen/escala, ni calibración métrica.",
        "No hay tercera dimensión ni profundidad; con tres vistas ilustrativas no se pueden calcular coordenadas 3D exactas sin modelo/cámara/calibración y correspondencias verificadas.",
        "Los contornos son la silueta visible con vestido, pelo, tacones y pose; no miden anatomía desnuda ni volumen real.",
        "El perfil puede no ser una proyección ortográfica exacta ni una misma pose geométricamente rigurosa.",
        "Los tres paneles se separan por tercios de la imagen; los recortes incluyen etiquetas de texto que el medidor nativo ignora.",
        "No sirve para validar identidad de la elfa, R1–R6 ni R7; es insumo aproximado de estructura y proporciones.",
    ],
    "usage": "Usar solo como referencia cruzada aproximada de proporciones/estructura; no usar sus píxeles como coordenadas exactas de mesh. Las medidas verificables para R1–R6/R7 siguen siendo las de las referencias fuente.",
}
OUT.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
print("RETICULA_MEASURED", [(p["name"], p["width_px"], p["visible_height_px"], p["max_row_width_px"]) for p in panels])
