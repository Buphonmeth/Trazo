"""Exporta base visible real y respuestas dosis0/1 de diez controles para la campaña corregida.

No guarda el blend ni toca el estado. La geometría visible es la que evalúa Blender
con el modificador Hide helpers/MASK activo sobre la copia aplicada actual.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
CAMPAIGN = V / "CAMPANA_PARETO_MULTIVISTA_ULTIMA.json"
OUT = V / "T3_BASE_ACTIVA_VISIBLE_CONTROLES.npz"
META = V / "T3_BASE_ACTIVA_VISIBLE_CONTROLES.json"
EXPECTED_BLEND = "6246ee2c22a4e6a1115eed012bd372c03da7eeaa4f90abee2c6cb4807736d82c"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def eval_visible(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = oe.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(n, 3).astype(np.float64)
    mw = np.asarray(oe.matrix_world, dtype=np.float64)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    if len(me.loop_triangles) == 0:
        me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    oe.to_mesh_clear()
    return co.astype(np.float32), tri


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--meta", default=str(META))
    ap.add_argument("--campaign", default=str(CAMPAIGN))
    ap.add_argument("--expected-blend-sha", default=EXPECTED_BLEND)
    a = ap.parse_args(raw)
    campaign = json.loads(Path(a.campaign).read_text(encoding="utf-8"))
    names = campaign["controles"]["nombres"]
    blend = Path(bpy.data.filepath).resolve()
    before = sha(blend)
    if before != a.expected_blend_sha:
        raise SystemExit(f"BLEND_SHA_INESPERADO:{before}")
    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys is not None]
    obj = max(objs, key=lambda o: len(o.data.vertices))
    kb = obj.data.shape_keys.key_blocks
    if len(obj.data.vertices) != 19158 or len(kb) != 90 or any(n not in kb for n in names):
        raise SystemExit("ESTRUCTURA_INESPERADA")
    base_values = {n: float(kb[n].value) for n in names}
    base, triangles = eval_visible(obj)
    if len(base) != 13380 or len(triangles) != 26756:
        raise SystemExit(f"MALLA_VISIBLE_INESPERADA:{len(base)}:{len(triangles)}")
    low = np.empty((len(names), len(base), 3), dtype=np.float32)
    high = np.empty_like(low)
    rows = []
    for j, name in enumerate(names):
        x0 = base_values[name]
        vals = []
        for target in (0.0, 1.0):
            kb[name].value = target
            bpy.context.view_layer.update()
            actual = float(kb[name].value)
            vv, tt = eval_visible(obj)
            if len(vv) != len(base):
                raise SystemExit(f"TOPOLOGIA_VISIBLE_CAMBIA:{name}:{target}")
            vals.append((actual, vv))
        kb[name].value = x0
        bpy.context.view_layer.update()
        (a0, v0), (a1, v1) = vals
        if a0 != 0.0 or a1 != 1.0:
            raise SystemExit(f"EXTREMO_RECORTADO:{name}:{a0}:{a1}")
        low[j] = (v0.astype(np.float64) - base.astype(np.float64)) / (0.0 - x0)
        high[j] = (v1.astype(np.float64) - base.astype(np.float64)) / (1.0 - x0)
        rows.append({"control": name, "valor_base_en_blend": x0, "valor_0_leido": a0,
                     "valor_1_leido": a1, "vertices": len(base), "triangulos": len(triangles)})
        print("BASE_ACTIVA_CONTROL", j, name, "x0", x0, "OK", flush=True)
    # Restaurar valores base en memoria; nada se guarda.
    for n, v in base_values.items():
        kb[n].value = v
    bpy.context.view_layer.update()
    after = sha(blend)
    if after != before:
        raise SystemExit("BLEND_CAMBIADO")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, base_vertices_m=base, triangles_vertex_indices=triangles,
                        low_slopes_m_per_dose=low, high_slopes_m_per_dose=high,
                        base_doses=np.array([base_values[n] for n in names], dtype=np.float64),
                        control_names=np.array(names))
    meta = {
        "schema": "trazo.t3.base_activa_visible_controles/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "BASE_REAL_VISIBLE_Y_RESPUESTAS_POR_CONTROL_EXPORTADAS",
        "blend": str(blend.relative_to(ROOT)).replace("\\", "/"), "blend_sha256": before,
        "blend_sin_cambios": before == after, "objeto": obj.name,
        "vertices_visibles": len(base), "triangulos_visibles": len(triangles),
        "vertices_datos_completos": 19158, "shape_keys": 90,
        "modificadores": [[m.name, m.type] for m in obj.modifiers],
        "controles": rows, "base_doses": {n: base_values[n] for n in names},
        "npz": str(out.relative_to(ROOT)).replace("\\", "/"), "npz_sha256": sha(out),
        "nota": "La base incluye los36 morphs activos ajenos a la campaña y la geometría visible del render. Las pendientes son cuerdas por control entre dosis0, actual y1; reproducen los extremos individuales, pero no demuestran aditividad para combinaciones. No se guardó el blend.",
    }
    mp = Path(a.meta)
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BASE_ACTIVA_PARETO_OK", "vertices", len(base), "controls", len(names), "npz_sha", meta["npz_sha256"], flush=True)


if __name__ == "__main__":
    main()
