#!/usr/bin/env python3
"""Mide/renderiza un checkpoint de escultura s01 sin modificarlo ni guardarlo.
Uso: blender --background --disable-autoexec checkpoint_001.blend --python tools/blender_s01_checkpoint_measure.py -- --render docs/media/sculpt_sessions/s01/checkpoint_001_front.png --metrics build/sculpt_sessions/s01/checkpoint_001_metrics.json --label checkpoint_001
"""
from __future__ import annotations
import argparse, json, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
AREX, AREZ = .1324, 1.0648

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", required=True)
    ap.add_argument("--metrics", required=True)
    ap.add_argument("--label", default="checkpoint")
    ap.add_argument("--samples", type=int, default=12)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    src = str(bpy.data.filepath)
    src_sha = hashlib.sha256(Path(src).read_bytes()).hexdigest()
    obj = bpy.data.objects[OBJ]; me = obj.data; kb = me.shape_keys.key_blocks
    VB = np.asarray([tuple(kb["Basis"].data[i].co) for i in range(len(me.vertices))], float); V = VB.copy()
    for k in kb:
        if k.name == "Basis": continue
        kv = float(k.value)
        if abs(kv) > 1e-9:
            kd = np.asarray([tuple(k.data[i].co) for i in range(len(k.data))], float); V += kv * (kd - VB)
    ax = np.abs(V[:, 0]); x, y, z = V[:, 0], V[:, 1], V[:, 2]
    areola = (np.sqrt((ax - AREX) ** 2 + (z - AREZ) ** 2) <= .065) & (y < .020)
    editable = (ax >= .020) & (ax <= .240) & (z >= .975) & (z <= 1.165) & (y < .015) & ~areola
    rest = ~(editable | areola)
    # evaluar malla visible
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); em = oe.to_mesh(); VM = np.asarray([tuple(oe.matrix_world @ v.co) for v in em.vertices], float); ne = len(VM); oe.to_mesh_clear()
    gd = json.loads(GUIDE.read_text(encoding="utf-8")); guide = gd["mesh_as_spatial_guide"]; gbase = gd["baseline_metrics"]
    def span(q, ax): return float(q[:, ax].max() - q[:, ax].min()) if len(q) else float("nan")
    def central(W, gap):
        if not len(W): return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]; st = np.r_[0, cuts + 1]; en = np.r_[cuts, len(xs) - 1]
        for s, e in zip(st, en):
            if xs[s] <= 0 <= xs[e]: return W[order[s:e + 1]]
        i = int(np.argmin(np.abs(xs))); return W[order[i:i + 1]]
    def metrics(W):
        half = guide["band_half_m"]; zz = guide["z"]
        def band(zv, gap=.015, cent=True, right=False):
            q = W[np.abs(W[:, 2] - zv) <= half]; q = central(q, gap) if cent else q
            if right: q = q[q[:, 0] > 0]
            return span(q, 0), span(q, 1), float(q[:, 1].min()) if len(q) else float("nan"), float(q[:, 1].max()) if len(q) else float("nan")
        b = band(zz["bust"]); w = band(zz["waist"]); h = band(zz["hip"], gap=.030); t = band(zz["thigh"], cent=False, right=True); c = band(zz["calf"], cent=False, right=True)
        return {"bust_width_m": b[0], "bust_projection_front_m": -b[2], "waist_width_m": w[0], "waist_depth_m": w[1], "hip_width_m": h[0], "glute_projection_back_m": h[3], "thigh_width_m": t[0], "calf_width_m": c[0]}
    M = metrics(VM); deltas = {}
    for k in M:
        gv = gbase.get(k); gv = gv.get("value_m") if isinstance(gv, dict) else gv
        try: deltas[k] = round((M[k] - float(gv)) * 1000, 3)
        except Exception: deltas[k] = None
    # render fijo, sin guardar blend
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False; loc = Vector((0, -5.092, .779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); outp = ROOT / a.render; outp.parent.mkdir(parents=True, exist_ok=True); scene.render.filepath = str(outp); bpy.ops.render.render(write_still=True)
    # mask / shape key stats
    mask = np.zeros(len(me.vertices), dtype=np.float32); at = me.attributes.get(".sculpt_mask")
    if at: at.data.foreach_get("value", mask)
    data = {"schema": "trazo.sculpt_checkpoint_blend/1", "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "session": "s01", "checkpoint": a.label, "source_copy": src, "source_copy_sha256": src_sha, "full_mesh_vertices": int(len(me.vertices)), "evaluated_vertices": int(ne), "polygons": int(len(me.polygons)), "shape_keys": len(kb), "active_shape_key_index": obj.active_shape_key_index, "active_shape_key_name": obj.active_shape_key.name if obj.active_shape_key else None, "uv_layers": len(me.uv_layers), "masks": {"editable_geom_count": int(editable.sum()), "areola_geom_count": int(areola.sum()), "rest_geom_count": int(rest.sum()), "masked_count": int((mask > .5).sum()), "unmasked_count": int((mask <= .5).sum()), "mask_matches_editable": bool(np.array_equal(mask <= .5, editable))}, "mesh_metrics": M, "mesh_deltas_vs_T3_guide_mm": deltas, "render": a.render, "saved_blend": False, "sculpting_done": bool((mask > .5).sum() == 18678)}
    Path(a.metrics).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("S01_CHECKPOINT_MEASURE_OK", json.dumps({"label": a.label, "sha": src_sha, "vertices": len(me.vertices), "evaluated": ne, "mesh_metrics": M, "deltas": deltas, "mask": data["masks"]}, ensure_ascii=False))

if __name__ == "__main__": main()
