#!/usr/bin/env python3
"""Reference measurement library: validate, render overlays, derive measurements.

Usage:
  python tools/measure_references.py validate
  python tools/measure_references.py overlay [id ...]
  python tools/measure_references.py report
  python tools/measure_references.py list
  python tools/measure_references.py init <id> <relative-image-path>

A reference is a JSON record in reference_library.json:
  image, size [w,h], head_height_px, landmarks [{id,name,x,y,conf}], measures
  [{id,name,type,p1,p2}], curves {name:{points:[[y,x1,x2],...]}}.
Capture workflow for a new image:
  1. copy image to docs/references/<id>.png and create a coordinate grid:
     PIL draw lines every 25 px (the overlay command draws the same grid).
  2. add landmarks/measures/curves to reference_library.json (or call
     add_landmarks() in another script); keep 'conf' honest.
  3. run validate, overlay, report. Measurements are in pixels; head-normalized
     values are px/head_height_px. Never claim mm absolute without scale.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "docs" / "references" / "reference_library.json"
OUT = ROOT / "docs" / "media" / "3d"
CONF = {"visible", "visible_parcial", "estimado", "oculto_vestido", "oculto_pelo", "visible_zapato", "estimado_pose", "visible_vestido", "estimado_vestido", "visible_parcial", "estimado", "contorno_vestido"}
TYPES = {"distance", "horizontal", "vertical", "ratio"}

def load():
    return json.loads(LIB.read_text(encoding="utf-8"))

def landmarks_map(rec):
    return {p["id"]: p for p in rec["landmarks"]}

def measure(rec, m):
    by = landmarks_map(rec)
    if m["type"] == "ratio":
        bym = {mm["id"]: mm for mm in rec["measures"]}
        a = measure(rec, bym[m["p1"]]); b = measure(rec, bym[m["p2"]])
        return a / b if b else None
    p, q = by[m["p1"]], by[m["p2"]]
    dx, dy = q["x"] - p["x"], q["y"] - p["y"]
    if m["type"] == "distance": val = math.hypot(dx, dy)
    elif m["type"] == "horizontal": val = abs(dx)
    elif m["type"] == "vertical": val = abs(dy)
    else: raise ValueError(m["type"])
    return val

def validate():
    lib = load(); errors = []; warnings = []
    for rid, rec in lib["records"].items():
        base = ROOT / rec["image"]
        if not base.exists(): errors.append(f"{rid}: missing image {rec['image']}"); continue
        im = Image.open(base); W, H = im.size
        if list(im.size) != rec["size"]: errors.append(f"{rid}: size {im.size} != {rec['size']}")
        ids = set()
        for p in rec["landmarks"]:
            if p["id"] in ids: errors.append(f"{rid}: duplicate {p['id']}")
            ids.add(p["id"])
            if not (0 <= p["x"] <= W and 0 <= p["y"] <= H): errors.append(f"{rid}: {p['id']} out of bounds")
            if p.get("conf") not in CONF: warnings.append(f"{rid}: {p['id']} unusual conf {p.get('conf')}")
        for m in rec["measures"]:
            if m["type"] == "ratio":
                mids = {mm["id"] for mm in rec["measures"]}
                for k in (m.get("p1"), m.get("p2")):
                    if k not in mids: errors.append(f"{rid}: ratio {m['id']} missing measure {k}")
            else:
                for k in (m["p1"], m["p2"]):
                    if k not in ids: errors.append(f"{rid}: measure {m['id']} missing landmark {k}")
        for cv, obj in rec.get("curves", {}).items():
            for row in obj["points"]:
                if len(row) != 3: errors.append(f"{rid}: curve {cv} bad row {row}")
        print(f"{rid}: {len(rec['landmarks'])} landmarks, {len(rec['measures'])} measures, {len(rec.get('curves',{}))} curves, size {W}x{H}, pose={rec.get('pose')}")
    for w in warnings: print("WARN", w)
    for e in errors: print("ERROR", e)
    print("OK" if not errors else f"FAILED ({len(errors)} errors)")
    return not errors

def overlay():
    lib = load(); OUT.mkdir(parents=True, exist_ok=True)
    for rid in lib["records"]:
        rec = lib["records"][rid]; im = Image.open(ROOT / rec["image"]).convert("RGB")
        W, H = im.size; f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 11); fb = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 11)
        g = im.copy(); d = ImageDraw.Draw(g)
        for x in range(0, W, 25): d.line((x, 0, x, H), fill=(0, 190, 90), width=1); d.text((x + 2, 2), str(x), font=f, fill=(255, 240, 0))
        for y in range(0, H, 25): d.line((0, y, W, y), fill=(0, 190, 90), width=1); d.text((2, y + 2), str(y), font=f, fill=(255, 240, 0))
        for p in rec["landmarks"]:
            X, Y = p["x"], p["y"]; r = 4
            color = (255, 70, 70) if p["conf"].startswith("estimado") or "oculto" in p["conf"] else (80, 220, 255)
            d.ellipse((X-r, Y-r, X+r, Y+r), outline=color, width=2)
            d.text((X+5, Y-13), p["id"], font=fb, fill=(255,255,255), stroke_width=2, stroke_fill=(0,0,0))
        for cv, obj in rec.get("curves", {}).items():
            pts = [(int((a+b)/2), int(y)) for y, a, b in obj["points"]]  # axis guide only
            if len(pts) > 1: d.line(pts, fill=(255, 180, 0), width=1)
        g.save(OUT / f"measure_{rid}_overlay.png")
        print("overlay", rid, "->", OUT / f"measure_{rid}_overlay.png")

def init_record(rid, image_rel):
    lib = load(); base = ROOT / image_rel
    if rid in lib["records"]: raise SystemExit(f"{rid} already exists")
    im = Image.open(base)
    lib["records"][rid] = {"title": rid, "image": image_rel, "size": list(im.size),
        "pose": "fill", "framing": "fill", "curve_role": "sin asignar",
        "head_height_px": None, "landmarks": [], "measures": [], "curves": {},
        "caveats": ["Medidas pendientes de captura y revision."]}
    LIB.write_text(json.dumps(lib, ensure_ascii=False, indent=2), encoding="utf-8")
    print("init", rid, im.size, "-> add landmarks to", LIB)

def report():
    lib = load(); rows = []
    for rid, rec in lib["records"].items():
        print(f"\n## {rid}\n{rec.get('title','')} | pose={rec.get('pose')} | encuadre={rec.get('framing')}")
        head = rec["head_height_px"]; mpx = rec.get("mm_per_px_head_normalized", 238.5 / head)
        for m in rec["measures"]:
            v = measure(rec, m)
            if m["type"] == "ratio":
                print(f"{m['id']:>3} {m['name']:<42} ratio={v:8.3f}")
            else:
                print(f"{m['id']:>3} {m['name']:<42} {v:8.2f} px  {v/head:6.3f} cabezas  {v*mpx:7.1f} mm*")
        print(f"(*) mm sólo si la cabeza se normaliza a 238.5 mm (referencia base). No es estatura real.")
        # save flat metrics
        rec["_derived"] = {m["id"]: round(measure(rec, m), 3) for m in rec["measures"]}
    (ROOT / "docs" / "references" / "reference_library_derived.json").write_text(json.dumps(lib["records"], ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate": sys.exit(0 if validate() else 1)
    elif cmd == "overlay": overlay()
    elif cmd == "report": report()
    elif cmd == "init":
        init_record(sys.argv[2], sys.argv[3])
    elif cmd == "list":
        lib = load()
        for rid, r in lib["records"].items(): print(rid, "\t", r.get("title"), "\t", r.get("curve_role"))
    else: print(__doc__)
