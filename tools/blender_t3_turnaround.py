#!/usr/bin/env python3
"""Ocho vistas orbitales reales del candidato, sin guardar ni modificar el blend.

Cámara ortográfica existente + luces co-rotadas para que frente, perfiles,
espalda y tres cuartos conserven iluminación comparable. Uso:
blender -b <candidato.blend> --python tools/blender_t3_turnaround.py -- --out-dir <ruta>
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from pathlib import Path
from datetime import datetime, timezone
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parent.parent

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    raw = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", required=True); ap.add_argument("--angles", default="0,45,90,135,180,225,270,315"); ap.add_argument("--samples", type=int, default=8); a = ap.parse_args(raw)
    out = Path(a.out_dir); out = out if out.is_absolute() else ROOT/out; out.mkdir(parents=True, exist_ok=True)
    blend = Path(bpy.data.filepath).resolve(); sh = sha(blend); scene = bpy.context.scene; cam = bpy.data.objects.get("Camara")
    if cam is None or cam.type != "CAMERA": raise SystemExit("CAMARA_AUSENTE")
    center = Vector((0.0, 0.0, 0.779)); loc = Vector((0.0, -5.092, 0.779)); lights = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name in ("Key", "Fill", "Rim")]
    if len(lights) != 3: raise SystemExit("LUCES_ESPERADAS_AUSENTES")
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False
    originals = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}; views = []
    for angle in [int(x) for x in a.angles.split(",")]:
        th = math.radians(angle); c, s = math.cos(th), math.sin(th)
        for o in lights:
            lx, ly, lz = originals[o.name][0]; o.location = (lx*c - ly*s, lx*s + ly*c, lz); rot = originals[o.name][1]; o.rotation_euler = (rot.x, rot.y, rot.z + th)
        cam.location = (5.092*s, -5.092*c, 0.779); cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
        p = out / f"turn_{angle % 360:03d}.png"; scene.render.filepath = str(p); bpy.ops.render.render(write_still=True)
        if not p.exists(): raise SystemExit("RENDER_ORBITA_FALTANTE")
        views.append({"angle_deg": angle, "file": p.name, "sha256": sha(p), "bytes": p.stat().st_size, "mtime_ns": p.stat().st_mtime_ns})
    if sha(blend) != sh: raise SystemExit("BLEND_CAMBIADO_DURANTE_ORBITAS")
    manifest = {"schema": "trazo.t3_orbita_vistas/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": "VISTAS_ORBITALES_RENDERIZADAS", "source_blend": {"sha256": sh, "unchanged": True}, "resolution": [900, 1200], "engine": "CYCLES CPU", "samples": a.samples, "camera": {"name": cam.name, "type": cam.data.type, "lens_mm": cam.data.lens, "orbit_radius_m": 5.092, "target_m": [0.0, 0.0, 0.779], "axis": "vertical_z"}, "lights_corotated": ["Key", "Fill", "Rim"], "views": views, "ui": {"default_angle": 0, "step_deg": 45, "enabled_only_if_blend_sha_matches_and_orbit_newer_than_front_render": True}, "limits": ["Vistas renderizadas reales del candidato actual; no modifica geometría ni estado.", "La rotación es del punto de vista/iluminación, no live viewport; tras un apply nuevo hay que regenerar orbitas.", "No es validación estética ni anatómica."]}
    mp = out / "TURNAROUND_MANIFEST.json"; mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8"); print("TURNAROUND_OK", json.dumps({"blend_sha256": sh, "views": len(views), "manifest": str(mp), "manifest_sha256": sha(mp), "image_hashes": {v["file"]: v["sha256"] for v in views}}, ensure_ascii=True))
if __name__ == "__main__": main()
