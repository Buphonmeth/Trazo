#!/usr/bin/env python3
"""Prepara checkpoint de sesión de escultura: vertex groups/máscaras, render front y métricas malla.

No esculpe ni remalla. Uso:
blender --background build/sculpt_sessions/s01/checkpoint_000.blend --python tools/blender_t3_sculpt_session_init.py -- --session-dir build/sculpt_sessions/s01 --render docs/media/sculpt_sessions/s01/checkpoint_000_front.png --metrics build/sculpt_sessions/s01/checkpoint_000_metrics.json
"""
from __future__ import annotations
import argparse, json, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"; GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
AREX, AREZ = .1324, 1.0648


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--session-dir", required=True); ap.add_argument("--render", required=True); ap.add_argument("--metrics", required=True); ap.add_argument("--name", default="s01"); a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    obj = bpy.data.objects[OBJ]; kb = obj.data.shape_keys.key_blocks; basis = kb["Basis"]; VB = np.asarray([tuple(basis.data[i].co) for i in range(len(basis.data))], float); V = VB.copy()
    for k in kb:
        if k.name == "Basis": continue
        kv = float(k.value)
        if abs(kv) > 1e-9:
            kd = np.asarray([tuple(k.data[i].co) for i in range(len(k.data))], float); V += kv * (kd - VB)
    ax = np.abs(V[:, 0]); x, y, z = V[:, 0], V[:, 1], V[:, 2]
    areola = (np.sqrt((ax - AREX) ** 2 + (z - AREZ) ** 2) <= .065) & (y < .020)
    editable = (ax >= .020) & (ax <= .240) & (z >= .975) & (z <= 1.165) & (y < .015) & ~areola
    rest = ~(editable | areola)
    # grupos 1.0/0.0 en índices de la malla completa Basis
    names = {"SCULPT_EDITABLE_BREAST": editable, "PROTECT_AREOLA": areola, "PROTECT_REST": rest}; counts = {}
    for name, mask in names.items():
        vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name); ids = np.where(mask)[0].tolist(); vg.add(ids, 1.0, "REPLACE"); counts[name] = len(ids)
    obj["trazo_sculpt_session"] = a.name; obj["trazo_sculpt_editable_group"] = "SCULPT_EDITABLE_BREAST"; obj["trazo_sculpt_protected_groups"] = "PROTECT_AREOLA,PROTECT_REST"
    overlap = int(np.sum(editable & areola))
    # métricas de malla de la malla evaluada visible
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); Vv = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], float); oe.to_mesh_clear(); return Vv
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
    VM = verts(); M = metrics(VM); deltas = {k: round((M[k] - gbase[k]["value_m"] if isinstance(gbase.get(k), dict) and "value_m" in gbase[k] else 0) * 1000, 3) for k in M}
    # sólo calcular deltas si baseline numérico está disponible
    deltas = {}
    for k in M:
        gv = gbase.get(k); gv = gv.get("value_m") if isinstance(gv, dict) else gv
        try: deltas[k] = round((M[k] - float(gv)) * 1000, 3)
        except Exception: deltas[k] = None
    # render front fijo
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False; loc = Vector((0, -5.092, .779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); outp = ROOT / a.render; outp.parent.mkdir(parents=True, exist_ok=True); scene.render.filepath = str(outp); bpy.ops.render.render(write_still=True)
    src_copy = str(bpy.data.filepath); bpy.ops.wm.save_as_mainfile(filepath=src_copy)
    data = {"schema": "trazo.sculpt_checkpoint_blend/1", "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "session": a.name, "checkpoint": "checkpoint_000", "source_copy": src_copy, "source_copy_sha256_after_save": hashlib.sha256(Path(src_copy).read_bytes()).hexdigest(), "vertex_groups": counts, "full_mesh_vertices": int(len(VB)), "editable_overlap_areola": overlap, "masks_scope": {"editable": "abs(x) .020-.240, z .975-1.165, y<.015", "areola_protect": "sqrt((abs(x)-.1324)^2+(z-1.0648)^2)<=.065, y<.020", "rest": "complement"}, "shape_keys": len(kb), "uv_layers": len(obj.data.uv_layers), "mesh_metrics": M, "mesh_deltas_vs_T3_guide_mm": deltas, "render": a.render, "sculpting_done": False, "note": "Checkpoint 0 con máscaras/protecciones; no se aplicó ningún pincel/remesh/cambio de forma."}
    Path(a.session_dir).joinpath("checkpoint_000_blend_metrics.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"); print("SCULPT_SESSION_INIT_OK", json.dumps({"vertex_groups": counts, "overlap_editable_areola": overlap, "shape_keys": len(kb), "uv_layers": len(obj.data.uv_layers), "render": a.render}, ensure_ascii=False))


if __name__ == "__main__": main()
