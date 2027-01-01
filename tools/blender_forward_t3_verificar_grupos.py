# -*- coding: utf-8 -*-
"""Reabre una copia T3 y verifica grupos med_* contra el JSON del operador.

blender -b T3_LIMPIO_MEDICION.blend -P este.py -- --medidas medidas.json --out validacion.json
"""
import bpy
import sys
import json
import hashlib
from pathlib import Path
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
medidas_path = Path(argv[argv.index("--medidas") + 1]).resolve()
report_path = Path(argv[argv.index("--out") + 1]).resolve()
source_path = Path(argv[argv.index("--source") + 1]).resolve() if "--source" in argv else None
medidas = json.loads(medidas_path.read_text(encoding="utf-8"))

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

ob = bpy.data.objects["Mujer_Base_MPFB"]
arm = bpy.data.objects["Mujer_Base_MPFB.rig"]
me = ob.data
obs = medidas.get("observations", {})
expected = {}
for key, r in obs.items():
    if "vertex_group" in r and "vertex_ids" in r:
        expected[r["vertex_group"]] = r["vertex_ids"]
anchor = medidas.get("anchor", {})
if "vertex_group" in anchor and "vertex_ids" in anchor:
    expected[anchor["vertex_group"]] = anchor["vertex_ids"]

actual = {}
weights = {}
for v in me.vertices:
    for g in v.groups:
        name = ob.vertex_groups[g.group].name
        if name in expected:
            actual.setdefault(name, []).append(int(v.index))
            weights.setdefault(name, []).append(float(g.weight))

group_checks = {}
for name, ids in expected.items():
    ids = [int(x) for x in ids]
    got = actual.get(name, [])
    ws = weights.get(name, [])
    group_checks[name] = {
        "expected_count": len(ids),
        "actual_count": len(got),
        "expected_ids_unique": len(ids) == len(set(ids)),
        "actual_ids_unique": len(got) == len(set(got)),
        "same_ids": set(ids) == set(got),
        "all_weights_one": len(ws) == len(got) and all(abs(w - 1.0) < 1e-7 for w in ws),
        "ids_in_range": all(0 <= x < len(me.vertices) for x in ids),
    }

co = np.empty(len(me.vertices) * 3, dtype="<f4")
me.vertices.foreach_get("co", co)
h = hashlib.sha256(np.ascontiguousarray(co).tobytes())
for poly in me.polygons:
    h.update(np.asarray(poly.vertices, dtype="<i4").tobytes())
geometry_sha256 = h.hexdigest()

actual_blend = Path(bpy.data.filepath).resolve()
source_sha256 = sha256_file(source_path) if source_path and source_path.exists() else None
expected_source = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
structure = {
    "vertices": len(me.vertices),
    "polygons": len(me.polygons),
    "shape_keys": len(me.shape_keys.key_blocks) if me.shape_keys else 0,
    "bones": len(arm.data.bones),
    "uv_layers": len(me.uv_layers),
    "geometry_fingerprint_sha256": geometry_sha256,
}
checks = {
    "C1_nine_groups_exist": len(expected) == 9 and set(actual) == set(expected),
    "C2_ids_counts_weights_exact": (
        len(group_checks) == 9
        and all(all(v for k, v in c.items() if k not in ("expected_count", "actual_count")) and c["expected_count"] == c["actual_count"] for c in group_checks.values())
    ),
    "C3_structure_and_mesh_preserved": (
        structure["vertices"] == 19158
        and structure["shape_keys"] == 82
        and structure["bones"] == 163
        and structure["uv_layers"] == 1
        and geometry_sha256 == medidas.get("geometry_fingerprint_sha256")
    ),
    "C4_eight_sections_complete": (
        len(obs) == 8
        and all(
            r.get("vertex_ids")
            and len(r["vertex_ids"]) == r.get("n_vertices")
            and len(r["vertex_ids"]) == len(set(r["vertex_ids"]))
            and all(isinstance(x, int) and 0 <= x < 19158 for x in r["vertex_ids"])
            for r in obs.values()
        )
    ),
    "C5_source_sha_unchanged": source_sha256 == expected_source if source_sha256 else False,
    "C6_saved_copy_matches_json": (
        actual_blend == Path(medidas.get("blend_out", "")).resolve()
        and actual_blend.exists()
        and medidas_path.exists()
    ),
}
report = {
    "schema": "trazo.forward_T3.measure_groups_validation/1",
    "status": "GRUPOS_MEDICION_VERIFICADOS" if all(checks.values()) else "GRUPOS_MEDICION_FALLO",
    "blend_copy": str(actual_blend),
    "blend_copy_sha256": sha256_file(actual_blend),
    "medidas_json": str(medidas_path),
    "source_blend": str(source_path) if source_path else None,
    "source_sha256": source_sha256,
    "source_expected_sha256": expected_source,
    "structure": structure,
    "group_checks": group_checks,
    "checks": checks,
    "limits": ["Comprueba persistencia y forma de grupos, no equivalencia BODY2.", "T3 sigue NO APROBADO; no valida R1-R6/R7."],
}
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(("FORWARD_GROUPS_VERIFY_OK" if all(checks.values()) else "FORWARD_GROUPS_VERIFY_FAIL"), report_path)
if not all(checks.values()):
    raise SystemExit(1)
