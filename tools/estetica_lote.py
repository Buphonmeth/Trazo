#!/usr/bin/env python3
"""
Lee la estética del repositorio privado y genera un perfil para Trazo.

No describe el contenido de las fotos: mide color, luz, contraste, textura,
encuadre y paleta. Los píxeles no salen del equipo y no se guardan imágenes.

Salidas:
    refs_privadas/estetica_auto.json
    refs_privadas/estetica_auto.csv
    refs_privadas/estetica_perfil.txt   (formato compacto para la app)

Uso:
    python tools/estetica_lote.py
    python tools/estetica_lote.py --dir refs_privadas/imagenes --limit 20
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter

from PIL import Image, ImageFilter
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "refs_privadas")
IMG = os.path.join(REF, "imagenes")
OUT_JSON = os.path.join(REF, "estetica_auto.json")
OUT_CSV = os.path.join(REF, "estetica_auto.csv")
OUT_PROFILE = os.path.join(REF, "estetica_perfil.txt")
EXTS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
OUT_POSE_JSONL = os.path.join(REF, "pose_auto.jsonl")
OUT_POSE_CSV = os.path.join(REF, "pose_auto.csv")
OUT_POSE_PROFILE = os.path.join(REF, "pose_perfil.json")
OUT_TRAINING = os.path.join(REF, "entrenamiento_auto.txt")
OUT_POSE_DB = os.path.join(REF, "poses_db.txt")
OUT_FRAME_MAP = os.path.join(REF, "frame_auto.txt")

JOINTS = ["cabeza", "barbilla", "cuello", "hombro_i", "hombro_d",
          "codo_i", "codo_d", "muneca_i", "muneca_d", "cadera_i",
          "cadera_d", "rodilla_i", "rodilla_d", "tobillo_i", "tobillo_d"]


def list_images(folder: str) -> list[str]:
    if not os.path.isdir(folder):
        return []
    names = [n for n in os.listdir(folder)
             if n.lower().endswith(EXTS) and
             os.path.isfile(os.path.join(folder, n))]
    names.sort()
    return [os.path.join(folder, n) for n in names]


def hex_rgb(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % rgb


def palette_of(im: Image.Image, colors: int = 5) -> list[dict]:
    q = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    raw = q.getpalette() or []
    counts = q.getcolors() or []
    total = sum(c for c, _ in counts) or 1
    out = []
    for count, idx in sorted(counts, reverse=True):
        r, g, b = raw[idx * 3:idx * 3 + 3]
        out.append({"hex": hex_rgb((r, g, b)), "peso": round(count / total, 3),
                    "rgb": [r, g, b]})
    return out


def stats_of(im: Image.Image) -> dict:
    small = im.resize((256, 256), Image.Resampling.LANCZOS)
    arr = np.asarray(small.convert("RGB"), dtype=np.float32)
    gray = arr.mean(axis=2)
    hsv = np.asarray(small.convert("HSV"), dtype=np.float32)
    sat = float(hsv[:, :, 1].mean())
    r, g, b = arr[:, :, 0].mean(), arr[:, :, 1].mean(), arr[:, :, 2].mean()

    blur = small.convert("L").filter(ImageFilter.GaussianBlur(1.2))
    high = np.asarray(small.convert("L"), dtype=np.float32) - np.asarray(
        blur, dtype=np.float32)
    grain = float(high.std())

    gx = np.abs(np.diff(gray, axis=1)).mean()
    gy = np.abs(np.diff(gray, axis=0)).mean()
    edges = float((gx + gy) * 0.5)

    border = np.concatenate([
        arr[:10].reshape(-1, 3), arr[-10:].reshape(-1, 3),
        arr[:, :10].reshape(-1, 3), arr[:, -10:].reshape(-1, 3)])
    border_std = float(border.std(axis=0).mean())
    border_lum = float(border.mean())

    left = arr[:, :128].mean()
    right = arr[:, 128:].mean()
    top = arr[:128].mean()
    bottom = arr[128:].mean()

    return {
        "brillo": round(float(gray.mean()), 1),
        "contraste": round(float(gray.std()), 1),
        "saturacion": round(sat, 1),
        "calidez": round(float((r - b) / 255.0), 3),
        "grano": round(grain, 2),
        "bordes": round(edges, 2),
        "fondo_std": round(border_std, 1),
        "fondo_lum": round(border_lum, 1),
        "luz_izq": round(float(left - right), 1),
        "luz_sup": round(float(top - bottom), 1),
    }


def cat_contrast(v: float) -> str:
    return "bajo" if v < 38 else ("medio" if v < 68 else "alto")


def cat_sat(v: float) -> str:
    return "apagada" if v < 35 else ("natural" if v < 90 else "saturada")


def cat_temp(w: float) -> str:
    return "fria" if w < -0.035 else ("calida" if w > 0.045 else "neutra")


def cat_texture(g: float) -> str:
    if g < 2.0:
        return "limpia"
    if g < 4.5:
        return "grano_fino"
    if g < 8.0:
        return "grano_grueso"
    return "pelicula"


def cat_bg(std: float, lum: float) -> str:
    if std < 14:
        return "papel" if lum > 155 else "color_plano"
    if std < 38:
        return "degradado"
    return "ambiente"


def cat_frame(w: int, h: int) -> str:
    ar = h / max(1, w)
    if ar > 1.30:
        return "cuerpo entero"
    if ar > 0.92:
        return "medio cuerpo"
    return "retrato"


# --- Pose por persona -------------------------------------------------------

def foreground(im: Image.Image) -> np.ndarray:
    small = im.resize((256, 256), Image.Resampling.LANCZOS)
    arr = np.asarray(small.convert("RGB"), dtype=np.float32)
    # Fondo por fila: los bordes laterales suelen ser fondo incluso en retrato.
    left = arr[:, :12].mean(axis=1)
    right = arr[:, -12:].mean(axis=1)
    bg = (left + right) * 0.5
    diff = ((arr - bg[:, None, :]) ** 2).sum(axis=2)
    return diff > 46.0 ** 2


def components(mask: np.ndarray) -> list[tuple[int, int, int, int, int]]:
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            stack = [(x, y)]
            seen[y, x] = True
            x0 = x1 = x
            y0 = y1 = y
            area = 0
            while stack:
                cx, cy = stack.pop()
                area += 1
                x0 = min(x0, cx)
                x1 = max(x1, cx)
                y0 = min(y0, cy)
                y1 = max(y1, cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy),
                               (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and mask[ny, nx] \
                            and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((nx, ny))
            out.append((x0, y0, x1, y1, area))
    return out


def box_span(mask: np.ndarray, y: int, x0: int, x1: int) -> tuple[int, int]:
    row = mask[y, x0:x1 + 1]
    idx = np.flatnonzero(row)
    if idx.size == 0:
        return -1, -1
    return int(x0 + idx[0]), int(x0 + idx[-1])


def pose_full(mask: np.ndarray, box: tuple[int, int, int, int]) -> dict | None:
    x0, y0, x1, y1 = box
    h = y1 - y0 + 1
    if h < 8:
        return None
    widths = []
    for y in range(y0, y1 + 1):
        a, b = box_span(mask, y, x0, x1)
        widths.append((b - a + 1) if a >= 0 else 0)
    if max(widths) < 4:
        return None
    top = y0
    while top < y1 and widths[top - y0] == 0:
        top += 1
    bottom = y1
    while bottom > top and widths[bottom - y0] == 0:
        bottom -= 1
    H = bottom - top + 1
    if H < 8:
        return None

    def row_w(y):
        return widths[min(max(0, y - y0), len(widths) - 1)]

    head_band = top + int(H * 0.14)
    head_row = max(range(top, min(top + int(H * 0.14), bottom) + 1),
                   key=row_w)
    head_w = row_w(head_row)
    if head_w < 3:
        return None
    head_h = min(max(head_w * 1.26, H * 0.10), H * 0.16)
    head_top = float(top)
    chin_y = head_top + head_h

    sh_row = max(range(int(chin_y), min(top + int(H * 0.34), bottom) + 1),
                 key=row_w)
    sh_w = max(row_w(sh_row), head_w)
    wa_rows = range(sh_row + int(H * 0.06),
                    min(top + int(H * 0.50), bottom) + 1)
    waist_row = min(wa_rows, key=lambda y: row_w(y) if row_w(y) > 3 else 10**9)
    hip_row = max(range(waist_row, min(top + int(H * 0.66), bottom) + 1),
                  key=row_w)
    hip_w = max(row_w(hip_row), 4)

    head_cx = (lambda a, b: (a + b) * 0.5)(*box_span(mask, head_row, x0, x1))
    sh_cx = (lambda a, b: (a + b) * 0.5)(*box_span(mask, sh_row, x0, x1))
    hip_cx = (lambda a, b: (a + b) * 0.5)(*box_span(mask, hip_row, x0, x1))

    knee_y = hip_row + (bottom - hip_row) * 0.55
    ankle_y = bottom - max(2.0, H * 0.02)
    stance = max(hip_w * 0.20, H * 0.03)

    def nj(x, y):
        return [round(float(x) / 256.0, 4), round(float(y) / 256.0, 4)]

    pts = {
        "cabeza": nj(head_cx, head_top + head_h * 0.45),
        "barbilla": nj(head_cx, chin_y),
        "cuello": nj(head_cx, chin_y + H * 0.025),
        "hombro_i": nj(sh_cx - sh_w * 0.50, sh_row),
        "hombro_d": nj(sh_cx + sh_w * 0.50, sh_row),
        "codo_i": nj(sh_cx - sh_w * 0.60, sh_row + H * 0.18),
        "codo_d": nj(sh_cx + sh_w * 0.60, sh_row + H * 0.18),
        "muneca_i": nj(sh_cx - sh_w * 0.66, sh_row + H * 0.35),
        "muneca_d": nj(sh_cx + sh_w * 0.66, sh_row + H * 0.35),
        "cadera_i": nj(hip_cx - hip_w * 0.50, hip_row),
        "cadera_d": nj(hip_cx + hip_w * 0.50, hip_row),
        "rodilla_i": nj(hip_cx - hip_w * 0.32, knee_y),
        "rodilla_d": nj(hip_cx + hip_w * 0.32, knee_y),
        "tobillo_i": nj(hip_cx - stance, ankle_y),
        "tobillo_d": nj(hip_cx + stance, ankle_y),
    }
    head_unit = max(1.0, chin_y - head_top)
    canon = (ankle_y - head_top) / head_unit
    shoulder_hip = sh_w / max(1.0, hip_w)
    waist_hip = row_w(waist_row) / max(1.0, float(hip_w))
    torso_leg = (hip_row - sh_row) / max(1.0, ankle_y - hip_row)
    return {
        "encuadre": "cuerpo entero",
        "puntos": pts,
        "canon": round(float(np.clip(canon, 4.0, 11.0)), 2),
        "hombro_cadera": round(float(shoulder_hip), 3),
        "cintura_cadera": round(float(waist_hip), 3),
        "torso_pierna": round(float(torso_leg), 3),
        "pose": {
            "inclinacion": round(float(np.clip((sh_cx - hip_cx) /
                                               max(1.0, hip_row - sh_row) *
                                               1.15, -1, 1)), 3),
            "cabeza": 0.0,
            "brazo_i": 0.0, "brazo_d": 0.0,
            "postura": round(float(np.clip(stance / max(1.0, hip_w), 0, 1)), 3),
        },
        "confianza": 0.75,
    }


def pose_partial(mask: np.ndarray, box: tuple[int, int, int, int],
                 frame: str) -> dict | None:
    x0, y0, x1, y1 = box
    bw = max(1, x1 - x0)
    bh = max(1, y1 - y0)
    if frame == "medio cuerpo":
        rel = [(0.50, 0.08), (0.50, 0.22), (0.50, 0.26), (0.34, 0.30),
               (0.66, 0.30), (0.30, 0.48), (0.70, 0.48), (0.28, 0.66),
               (0.72, 0.66), (0.40, 0.64), (0.60, 0.64), (0.40, 0.84),
               (0.60, 0.84), (0.40, 0.98), (0.60, 0.98)]
        conf = 0.45
    else:
        rel = [(0.50, 0.20), (0.50, 0.38), (0.50, 0.43), (0.32, 0.50),
               (0.68, 0.50), (0.26, 0.68), (0.74, 0.68), (0.24, 0.84),
               (0.76, 0.84), (0.38, 0.95), (0.62, 0.95), (0.38, 1.00),
               (0.62, 1.00), (0.38, 1.00), (0.62, 1.00)]
        conf = 0.35
    pts = {}
    for name, (rx, ry) in zip(JOINTS, rel):
        pts[name] = [round((x0 + rx * bw) / 256.0, 4),
                     round((y0 + ry * bh) / 256.0, 4)]
    return {
        "encuadre": frame, "puntos": pts,
        "canon": 0.0, "hombro_cadera": 0.0, "cintura_cadera": 0.0,
        "torso_pierna": 0.0,
        "pose": {"inclinacion": 0.0, "cabeza": 0.0, "brazo_i": 0.0,
                  "brazo_d": 0.0, "postura": 0.0},
        "confianza": conf,
    }


def merge_boxes(boxes: list[tuple[int, int, int, int]]) -> list[tuple]:
    boxes = list(boxes)
    changed = True
    while changed:
        changed = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                ax0, ay0, ax1, ay1 = boxes[i]
                bx0, by0, bx1, by1 = boxes[j]
                overlap_x = min(ax1, bx1) - max(ax0, bx0)
                gap_y = max(ay0, by0) - min(ay1, by1)
                if overlap_x > 4 and gap_y < 8:
                    boxes[i] = (min(ax0, bx0), min(ay0, by0),
                                max(ax1, bx1), max(ay1, by1))
                    boxes.pop(j)
                    changed = True
                    break
            if changed:
                break
    return boxes


def pose_of(im: Image.Image, basename: str) -> list[dict]:
    mask = foreground(im)
    blobs = components(mask)
    boxes = []
    for x0, y0, x1, y1, area in blobs:
        bw = x1 - x0 + 1
        bh = y1 - y0 + 1
        if area < 256 * 256 * 0.015:
            continue
        if bh < 256 * 0.35 or bw < 256 * 0.08:
            continue
        if bh < bw * 1.2:
            continue
        if bw > 250 and bh > 250:
            continue
        if area / float(bw * bh) < 0.22:
            continue
        boxes.append((x0, y0, x1, y1))
    boxes = merge_boxes(boxes)
    boxes.sort(key=lambda b: b[0])
    out = []
    total = len(boxes)
    for idx, box in enumerate(boxes, 1):
        bh = box[3] - box[1] + 1
        bw = box[2] - box[0] + 1
        full = bh > 256 * 0.62 and bw > 256 * 0.12
        frame = "cuerpo entero" if full else "retrato"
        pose = pose_full(mask, box) if full else None
        if pose is None:
            pose = pose_partial(mask, box, "medio cuerpo"
                                if bh > 256 * 0.42 else "retrato")
        if not pose:
            continue
        out.append({
            "archivo": basename,
            "persona": idx,
            "personas_total": total,
            "caja": [round(box[0] / 256, 4), round(box[1] / 256, 4),
                     round((box[2] - box[0] + 1) / 256, 4),
                     round((box[3] - box[1] + 1) / 256, 4)],
            **pose,
        })
    return out



def shade_for(contrast: str, texture: str) -> str:
    if texture in ("grano_grueso", "pelicula"):
        return "hatch"
    if contrast == "alto":
        return "cel"
    if contrast == "bajo":
        return "flat"
    return "tone"


def ink_for(texture: str, contrast: str) -> str:
    if texture in ("grano_grueso", "pelicula"):
        return "rough"
    if contrast == "alto":
        return "heavy"
    return "clean"


def analyze(paths: list[str]) -> tuple[list[dict], dict, list[dict]]:
    rows = []
    thumbs = []
    poses = []
    for path in paths:
        try:
            with Image.open(path) as im:
                im = im.convert("RGB")
                im.thumbnail((512, 512))
                st = stats_of(im)
                pal = palette_of(im, 5)
                w, h = im.size
                row = {
                    "archivo": os.path.basename(path),
                    "ancho": w, "alto": h,
                    "encuadre": cat_frame(w, h),
                    **st,
                    "temperatura": cat_temp(st["calidez"]),
                    "contraste_cat": cat_contrast(st["contraste"]),
                    "saturacion_cat": cat_sat(st["saturacion"]),
                    "textura": cat_texture(st["grano"]),
                    "fondo": cat_bg(st["fondo_std"], st["fondo_lum"]),
                    "paleta": pal,
                }
                rows.append(row)
                thumbs.append(im.resize((64, 64), Image.Resampling.LANCZOS))
                poses.extend(pose_of(im, os.path.basename(path)))
        except Exception as exc:
            print(f"  ! {os.path.basename(path)}: {exc}", file=sys.stderr)

    if not rows:
        raise SystemExit("No hay imágenes válidas en el repositorio.")

    n = len(rows)
    med = lambda key: sorted(r[key] for r in rows)[n // 2]
    mode = lambda key: Counter(r[key] for r in rows).most_common(1)[0][0]

    # Paleta global: mosaico de miniaturas y cuantización.
    cols = 8
    grid = Image.new("RGB", (cols * 64, ((n + cols - 1) // cols) * 64),
                     (18, 18, 18))
    for i, t in enumerate(thumbs):
        grid.paste(t, ((i % cols) * 64, (i // cols) * 64))
    global_pal = palette_of(grid, 6)

    contrast = mode("contraste_cat")
    texture = mode("textura")
    profile = {
        "version": 1,
        "count": n,
        "fuente": os.path.abspath(paths[0]).rsplit(os.sep, 1)[0]
        if paths else IMG,
        "paleta": [p["hex"] for p in global_pal],
        "paleta_peso": [p["peso"] for p in global_pal],
        "temperatura": mode("temperatura"),
        "contraste": contrast,
        "saturacion": mode("saturacion_cat"),
        "shading": shade_for(contrast, texture),
        "fondo": mode("fondo"),
        "tinta": ink_for(texture, contrast),
        "textura": texture,
        "brillo": med("brillo"),
        "contraste_num": med("contraste"),
        "saturacion_num": med("saturacion"),
        "calidez": med("calidez"),
        "grano": med("grano"),
        "encuadre": mode("encuadre"),
        "luz": {
            "direccion": ("izquierda" if med("luz_izq") > 4 else
                          "derecha" if med("luz_izq") < -4 else "frontal"),
            "az": 135 if med("luz_izq") > 4 else
                  (45 if med("luz_izq") < -4 else 0),
            "el": 35 if med("luz_sup") > 4 else 22,
            "int": round(max(0.8, min(1.4, 0.9 + med("contraste") / 180.0)), 2),
        },
        "excluidas": 0,
    }
    return rows, profile, poses


def write_csv(rows: list[dict], path: str) -> None:
    fields = ["archivo", "ancho", "alto", "encuadre", "brillo", "contraste",
              "saturacion", "calidez", "grano", "bordes", "temperatura",
              "contraste_cat", "saturacion_cat", "textura", "fondo",
              "revisar", "paleta"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            out = dict(r)
            out["revisar"] = 1 if (r["contraste"] < 15 or r["brillo"] < 20 or
                                   r["brillo"] > 245) else 0
            out["paleta"] = " ".join(p["hex"] for p in r["paleta"])
            w.writerow(out)


def write_profile(profile: dict, path: str) -> None:
    luz = profile["luz"]
    lines = [
        "version=1",
        f"count={profile['count']}",
        "paleta=" + ",".join(profile["paleta"]),
        f"temperatura={profile['temperatura']}",
        f"contraste={profile['contraste']}",
        f"saturacion={profile['saturacion']}",
        f"shading={profile['shading']}",
        f"fondo={profile['fondo']}",
        f"tinta={profile['tinta']}",
        f"textura={profile['textura']}",
        f"encuadre={profile['encuadre']}",
        f"luz_az={luz['az']}",
        f"luz_el={luz['el']}",
        f"luz_int={luz['int']}",
        f"brillo={profile['brillo']}",
        f"grano={profile['grano']}",
    ]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def pose_metrics(p: dict) -> dict:
    pts = p["puntos"]

    def dx(a, b):
        return pts[a][0] - pts[b][0]

    def dy(a, b):
        return pts[a][1] - pts[b][1]

    head = ((dx("cabeza", "barbilla")) ** 2 +
            (dy("cabeza", "barbilla")) ** 2) ** 0.5 * 2.0
    if head <= 1e-4:
        head = 0.02
    sh = ((dx("hombro_i", "hombro_d")) ** 2 +
          (dy("hombro_i", "hombro_d")) ** 2) ** 0.5
    hip = ((dx("cadera_i", "cadera_d")) ** 2 +
           (dy("cadera_i", "cadera_d")) ** 2) ** 0.5
    arm = (((dx("hombro_i", "muneca_i")) ** 2 +
            (dy("hombro_i", "muneca_i")) ** 2) ** 0.5 +
           ((dx("hombro_d", "muneca_d")) ** 2 +
            (dy("hombro_d", "muneca_d")) ** 2) ** 0.5) * 0.5
    leg = (((dx("cadera_i", "tobillo_i")) ** 2 +
            (dy("cadera_i", "tobillo_i")) ** 2) ** 0.5 +
           ((dx("cadera_d", "tobillo_d")) ** 2 +
            (dy("cadera_d", "tobillo_d")) ** 2) ** 0.5) * 0.5
    return {
        "shoulder_w": round(sh / head, 3),
        "hip_w": round(hip / head, 3),
        "arm_len": round(arm / head, 3),
        "leg_len": round(leg / head, 3),
    }


def write_poses(poses: list[dict], profile: dict, rows: list[dict]) -> dict:
    with open(OUT_POSE_JSONL, "w", encoding="utf-8") as f:
        for p in poses:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    fields = ["archivo", "persona", "personas_total", "encuadre", "caja",
              "canon", "hombro_cadera", "cintura_cadera", "torso_pierna",
              "confianza", "revisar"] + [f"p_{k}" for k in JOINTS]
    with open(OUT_POSE_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for p in poses:
            row = dict(p)
            row["caja"] = " ".join(str(round(v, 4)) for v in p["caja"])
            row["revisar"] = 1 if p["confianza"] < 0.5 else 0
            for k in JOINTS:
                row[f"p_{k}"] = f"{p['puntos'][k][0]},{p['puntos'][k][1]}"
            w.writerow(row)

    full = [p for p in poses if p["encuadre"] == "cuerpo entero" and
            p["canon"] > 0]
    metrics = [pose_metrics(p) for p in full] or [
        {"shoulder_w": 0, "hip_w": 0, "arm_len": 0, "leg_len": 0}]

    def med(vals):
        vals = sorted(vals)
        return vals[len(vals) // 2] if vals else 0.0

    prof = {
        "version": 1,
        "fotos": len({p["archivo"] for p in poses}),
        "personas": len(poses),
        "cuerpo_entero": len(full),
        "cabezas": round(med([p["canon"] for p in full]), 2) or 7.5,
        "hombro_cadera": round(med([p["hombro_cadera"] for p in full]), 3),
        "cintura_cadera": round(med([p["cintura_cadera"] for p in full]), 3),
        "torso_pierna": round(med([p["torso_pierna"] for p in full]), 3),
        "hombro_cabeza": round(med([m["shoulder_w"] for m in metrics]), 3),
        "cadera_cabeza": round(med([m["hip_w"] for m in metrics]), 3),
        "brazo_cabeza": round(med([m["arm_len"] for m in metrics]), 3),
        "pierna_cabeza": round(med([m["leg_len"] for m in metrics]), 3),
    }
    with open(OUT_POSE_PROFILE, "w", encoding="utf-8") as f:
        json.dump(prof, f, ensure_ascii=False, indent=2)

    with open(OUT_TRAINING, "w", encoding="utf-8") as f:
        f.write(f"fotos={prof['fotos']}\n")
        f.write(f"cabezas={prof['cabezas']}\n")
        f.write(f"hombro_cadera={prof['hombro_cadera']}\n")
        f.write(f"cintura_cadera={prof['cintura_cadera']}\n")
        f.write(f"torso_pierna={prof['torso_pierna']}\n")
        f.write(f"hombro_cabeza={prof['hombro_cabeza']}\n")
        f.write(f"cadera_cabeza={prof['cadera_cabeza']}\n")
        f.write(f"brazo_cabeza={prof['brazo_cabeza']}\n")
        f.write(f"pierna_cabeza={prof['pierna_cabeza']}\n")

    # Base editable para la app: una línea por persona.
    with open(OUT_POSE_DB, "w", encoding="utf-8") as f:
        f.write("version=1\n")
        for p in poses:
            stem = os.path.splitext(p["archivo"])[0][:28]
            name = f"{stem} P{p['persona']}"
            frame = {"cuerpo entero": 0, "medio cuerpo": 1,
                     "retrato": 2}.get(p["encuadre"], 2)
            box = ",".join(f"{v:.4f}" for v in p["caja"])
            joints = ";".join(f"{p['puntos'][k][0]:.4f},"
                              f"{p['puntos'][k][1]:.4f}" for k in JOINTS)
            f.write(f"pose={name}|{p['archivo']}|{frame}|"
                    f"{p['confianza']:.2f}|{box}|{joints}\n")
    # Mapa de encuadre: solo las fotos de cuerpo entero entrenan proporciones.
    full_files = {p["archivo"] for p in poses
                  if p["encuadre"] == "cuerpo entero"}
    with open(OUT_FRAME_MAP, "w", encoding="utf-8") as f:
        f.write("version=1\n")
        for r in rows:
            name = r["archivo"]
            if name in full_files:
                kind = "full"
            elif name in {p["archivo"] for p in poses}:
                kind = "detail"
            else:
                kind = ("full" if r["encuadre"] == "cuerpo entero"
                        else "detail")
            f.write(f"{name}={kind}\n")
    return prof


def main() -> int:
    ap = argparse.ArgumentParser(description="Estética del lote para Trazo.")
    ap.add_argument("--dir", default=IMG)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    paths = list_images(args.dir)
    if args.limit > 0:
        paths = paths[:args.limit]
    if not paths:
        print(f"No hay imágenes en {args.dir}", file=sys.stderr)
        return 1

    print(f"Analizando {len(paths)} imágenes…")
    rows, profile, poses = analyze(paths)
    os.makedirs(REF, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"perfil": profile, "imagenes": rows}, f,
                  ensure_ascii=False, indent=2)
    write_csv(rows, OUT_CSV)
    write_profile(profile, OUT_PROFILE)
    pose_prof = write_poses(poses, profile, rows)

    print(f"Imágenes: {profile['count']}")
    print(f"Personas con pose: {pose_prof['personas']} "
          f"({pose_prof['cuerpo_entero']} de cuerpo entero)")
    print(f"Paleta: {' '.join(profile['paleta'])}")
    print(f"Temperatura: {profile['temperatura']} · "
          f"contraste: {profile['contraste']} · "
          f"textura: {profile['textura']}")
    print(f"Shading: {profile['shading']} · fondo: {profile['fondo']} · "
          f"tinta: {profile['tinta']}")
    print(f"Luz: az {profile['luz']['az']}°, el {profile['luz']['el']}°, "
          f"int {profile['luz']['int']}")
    print(f"Escrito: {OUT_JSON}")
    print(f"Escrito: {OUT_CSV}")
    print(f"Escrito: {OUT_PROFILE}")
    print(f"Escrito: {OUT_POSE_JSONL}")
    print(f"Escrito: {OUT_POSE_CSV}")
    print(f"Escrito: {OUT_POSE_PROFILE}")
    print(f"Escrito: {OUT_TRAINING}")
    print(f"Escrito: {OUT_POSE_DB}")
    print(f"Escrito: {OUT_FRAME_MAP}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
