"""Exporta Basis y deltas de shape keys nativas mamarias para calcular geometría local."""
import argparse, json, sys
from pathlib import Path
import bpy
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--include-custom", action="store_true"); a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
obj = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices)); kb = obj.data.shape_keys.key_blocks
names = ["measure-bust-circ-incr", "breast-point-decr", "breast-volume-vert-down", "breast-trans-down", "breast-dist-decr"]
if a.include_custom and "trazo_breast_scale_v1" not in names and "trazo_breast_scale_v1" in kb: names.append("trazo_breast_scale_v1")
n = len(obj.data.vertices)
def coords(block):
    x = np.empty(n * 3, np.float32); block.data.foreach_get("co", x); return x.reshape(n, 3)
basis = coords(kb["Basis"]); obj.data.calc_loop_triangles(); tris = np.empty(len(obj.data.loop_triangles) * 3, np.int32); obj.data.loop_triangles.foreach_get("vertices", tris); tris = tris.reshape(-1, 3); arrays = {"basis_xyz_m": basis, "triangles_vertex_indices": tris}; defaults = {}; ranges = {}
for name in names:
    arrays["delta__" + name] = coords(kb[name]) - basis; defaults[name] = float(kb[name].value); ranges[name] = [float(kb[name].slider_min), float(kb[name].slider_max)]
out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True); np.savez_compressed(out, **arrays)
meta = {"schema": "trazo.t3.geometria_mamas_native/2", "object": obj.name, "vertices": n, "triangles": int(len(tris)), "keys": names, "defaults_T3": defaults, "ranges_at_source": ranges, "relative_key_all": all(kb[name].relative_key.name == "Basis" for name in names), "source_blend_sha256": "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6", "note": "geometría de shape data local; armadura en reposo; útil para forward geométrico no verdad anatómica;triangles=loop_triangles reales"}
out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("EXPORTED", out, n, names)
