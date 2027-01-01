#!/usr/bin/env python3
"""Paleta multirreferencia de areola/pezón a partir de las 8 poses sin ropa.

Recorta alrededor de centros existentes de breast_separation_reference_metrics.json,
audita visualmente estados (usable/flagged/rejected), genera tiles RGBA con alfa
suavizado, atlas usable y manifiesto trazable. No modifica originales ni malla.
"""
from __future__ import annotations
import cv2, hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "docs/references/breast_separation_reference_metrics.json"
SRC_DIR = ROOT / "docs/references/imagenes/elfa_poses"
DEST = ROOT / "assets/textures/anatomy/areola_palette_v01"
REVIEW = ROOT / "docs/media/textures/areola_palette_v01"
HALF = 56
TILE = 256
# Auditoría visual realizada sobre build/areola_probe/areola_crops_probe.png (16 recortes half=56px)
FLAGGED = {"07_1": "FLAGGED_POSE07_OCCLUSION_NOT_IN_MAIN_ATLAS"}
REJECTED = {"07_2": "REJECTED_NO_AREOLA_VISIBLE_EN_EL_RECORTE"}


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    for d in (DEST, DEST / "raw", DEST / "tiles_rgba", DEST / "flagged", DEST / "rejected", REVIEW): d.mkdir(parents=True, exist_ok=True)
    ref = json.loads(REF.read_text(encoding="utf-8")); poses = ref["poses"]
    entries = []; usable = []
    for pose, v in poses.items():
        imgp = SRC_DIR / f"{pose}.jpg"; im = Image.open(imgp).convert("RGB"); W, H = im.size; src_sha = sha(imgp)
        for j, center in enumerate(v["areola_centers_px"], start=1):
            cid = f"{pose[:2]}_{j}"; cx, cy = int(center[0]), int(center[1]); box = (cx - HALF, cy - HALF, cx + HALF, cy + HALF); inside = box[0] >= 0 and box[1] >= 0 and box[2] <= W and box[3] <= H
            rawp = DEST / "raw" / f"{cid}_areola_native_{2*HALF}.png"; crop = im.crop(box); crop.save(rawp)
            # stats Lab/RGB en círculo central r=24
            arr = np.asarray(crop); yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]; disk = (xx - HALF) ** 2 + (yy - HALF) ** 2 <= 24 ** 2; lab = cv2.cvtColor(arr, cv2.COLOR_RGB2Lab); color = {"mean_lab_l_a_b": [round(float(lab[:, :, k][disk].mean()), 2) for k in range(3)], "mean_rgb": [round(float(arr[:, :, k][disk].mean()), 2) for k in range(3)], "central_disk_radius_px": 24}
            status = "USABLE_VARIANT"; visual = "areola/pezón visibles en el recorte"
            if pose.startswith("07"):
                if cid == "07_1": status = "FLAGGED_POSE07"; visual = "areola/pezón visibles en mama oblicua, pero pose07 marcada por calidad/oclusión; no incluida en atlas usable"
                else: status = "REJECTED_NO_AREOLA_VISIBLE"; visual = "recorte solo de piel; no se ve areola/pezón; rechazado del atlas"
            up = crop.resize((TILE, TILE), Image.LANCZOS); yy2, xx2 = np.mgrid[0:TILE, 0:TILE]; rr = np.sqrt((xx2 - (TILE - 1) / 2) ** 2 + (yy2 - (TILE - 1) / 2) ** 2); alpha = np.clip((127.0 - rr) / 22.0, 0.0, 1.0) * 255.0; rgba = np.dstack([np.asarray(up), alpha.astype(np.uint8)]); tile = Image.fromarray(rgba, "RGBA")
            if status == "USABLE_VARIANT": tilp = DEST / "tiles_rgba" / f"{cid}_areola_rgba_256.png"; tile.save(tilp); usable.append((cid, tile, color)); tilrel = str(tilp.relative_to(ROOT)).replace("\\", "/")
            elif status == "FLAGGED_POSE07": tilp = DEST / "flagged" / f"{cid}_areola_flagged_rgba_256.png"; tile.save(tilp); tilrel = str(tilp.relative_to(ROOT)).replace("\\", "/")
            else: tilrel = None
            if status == "REJECTED_NO_AREOLA_VISIBLE": shutil.copy2(rawp, DEST / "rejected" / rawp.name)
            entries.append({"id": cid, "pose": pose, "side_index": j, "center_px": [cx, cy], "crop_box_px": list(box), "crop_half_px": HALF, "source_image": str(imgp.relative_to(ROOT)).replace("\\", "/"), "source_sha256": src_sha, "source_size": [W, H], "source_confidence": v.get("confidence"), "quality_flags": [] if not pose.startswith("07") else ["POSE07_EXCLUDED_FROM_R6_MEDIAN"], "status": status, "included_in_main_atlas": status == "USABLE_VARIANT", "visual_audit": visual, "raw_patch": str(rawp.relative_to(ROOT)).replace("\\", "/"), "rgba_tile": tilrel, "color_stats_center": color})
    # Atlas usable: 4×4 tiles 256 RGBA, 14 usables; últimos dos transparentes
    atlas = Image.new("RGBA", (TILE * 4, TILE * 4), (0, 0, 0, 0)); tile_index = []
    for i, (cid, tile, _) in enumerate(usable):
        x, y = (i % 4) * TILE, (i // 4) * TILE; atlas.alpha_composite(tile, (x, y)); tile_index.append({"id": cid, "atlas_xywh": [x, y, TILE, TILE]})
    atlasp = DEST / "areola_palette_v01_atlas_rgba.png"; atlas.save(atlasp)
    # Hoja de revisión 4x4 con todos los candidatos y estado
    sheet_tile = 180; gap = 16; cell = sheet_tile + 34; Ws = 4 * cell + 2 * gap; Hs = 4 * cell + 76; sheet = Image.new("RGB", (Ws, Hs), (24, 27, 34)); dr = ImageDraw.Draw(sheet)
    try: fp = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 18); fs = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
    except Exception: fp = fs = ImageFont.load_default()
    dr.text((gap, 12), "Trazo · paleta areola/pezón v01 · 16 recortes auditados · 14 usables / 1 flagged / 1 rechazado", fill=(245, 205, 130), font=fp)
    for i, e in enumerate(entries):
        x = gap + (i % 4) * cell; y = 52 + (i // 4) * cell; bbox = (x, y, x + sheet_tile, y + sheet_tile); crop = Image.open(ROOT / e["raw_patch"]).convert("RGB").resize((sheet_tile, sheet_tile), Image.LANCZOS); sheet.paste(crop, (x, y)); col = {"USABLE_VARIANT": (90, 220, 150), "FLAGGED_POSE07": (255, 190, 70), "REJECTED_NO_AREOLA_VISIBLE": (255, 90, 90)}[e["status"]]; dr.rectangle(bbox, outline=col, width=4); label = {"USABLE_VARIANT": "USABLE", "FLAGGED_POSE07": "FLAGGED · pose07", "REJECTED_NO_AREOLA_VISIBLE": "RECHAZADO · sin areola"}[e["status"]]; dr.text((x, y + sheet_tile + 3), f"{e['id']} · {label}", fill=col, font=fs)
    sheetp = REVIEW / "areola_palette_v01_review_sheet.png"; sheet.save(sheetp)
    # Hoja del atlas usable sobre fondo oscuro para inspección
    bg = Image.new("RGB", (TILE * 4, TILE * 4), (35, 38, 45)); bg.paste(atlas, (0, 0), atlas); bg.paste(Image.new("RGB", (TILE * 4, TILE * 4), (35, 38, 45)), (0, 0)); bg.paste(atlas, (0, 0), atlas); bgp = REVIEW / "areola_palette_v01_atlas_preview.png"; bg.save(bgp)
    counts = {"candidates": len(entries), "usable_variants": sum(e["status"] == "USABLE_VARIANT" for e in entries), "flagged_pose07": sum(e["status"] == "FLAGGED_POSE07" for e in entries), "rejected_no_visible_areola": sum(e["status"] == "REJECTED_NO_AREOLA_VISIBLE" for e in entries)}
    manifest = {"schema": "trazo.areola_palette/1", "generated_at": now(), "status": "PALETA_AREOLAS_MULTIREFERENCIA_V01 / 14_USABLES + 1_FLAGGED + 1_REJECTED", "purpose": "Paleta de variantes reales de areola/pezón extraídas de muchas referencias para evitar una única textura universal", "source_registry": {"path": str(REF.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(REF), "method": ref.get("method")}, "crop_spec": {"half_px": HALF, "native_size_px": [112, 112], "resize_to": [TILE, TILE], "resampler": "LANCZOS", "alpha": "máscara radial: opaca hasta r≈105px sobre 256, transición a 0 en r≈127px; esquinas transparentes", "orientation": "recorte tal cual la referencia; sin rotar ni espejar"}, "counts": counts, "atlas_usable": {"path": str(atlasp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(atlasp), "size_px": [TILE * 4, TILE * 4], "tile_size_px": TILE, "layout": "4×4, 14 tiles usables; celdas 15–16 transparentes", "tiles": tile_index}, "review_files": {"sheet_all_candidates": str(sheetp.relative_to(ROOT)).replace("\\", "/"), "atlas_preview": str(bgp.relative_to(ROOT)).replace("\\", "/")}, "entries": entries, "legacy_single_texture": {"path": "assets/textures/detalles_piel_ref04_rgba.png", "status": "SELECCION_UNICA_LEGACY_CONSERVADA_NO_UNIVERSAL", "note": "No se borra; no debe presentarse como areola universal; usar la paleta multirreferencia con variante declarada."}, "limits": ["Los recortes tienen iluminación, inclinación y oclusión variables de las referencias; no son tiles fotogramétricos perfectamente alineados.", "Los centros son aproximados (Lab a* picos rojos, confianza media-aproximada).", "07_1 flagged y 07_2 rechazado no están en el atlas usable.", "La paleta no establece una verdad anatómica universal ni valida R1–R6/R7; no se aplicó aún a UV de la malla."], "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    (DEST / "AREOLA_PALETTE_V01.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("AREOLA_PALETTE_OK", json.dumps({"status": manifest["status"], "counts": counts, "atlas": manifest["atlas_usable"]["path"], "atlas_sha256": manifest["atlas_usable"]["sha256"], "sheet": manifest["review_files"]["sheet_all_candidates"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
