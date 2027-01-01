"""Exporta vértices visibles y completos de la clave de plenitud lateral mamaria por dosis."""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build/mama_plenitud_lateral_v01/t3_pose_v1_mama_plenitud_lateral_v01.blend"
SRC_SHA = "a1f69fd96472f00dbff1c8fe1a8cfc0afa30fe934a03171c93ac15f01cb931b7"
OUT = ROOT / "build/mama_plenitud_lateral_v01/VALORES_REALES.npz"
META = ROOT / "build/mama_plenitud_lateral_v01/VALORES_REALES.json"
KEY = "trazo_mama_plenitud_lateral_v1"
VALUES = [0.0, 0.25, 0.5, 0.75, 1.0]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def eval_mesh(obj, mask_on):
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    old = {m.name: m.show_viewport for m in masks}
    for m in masks:
        m.show_viewport = mask_on
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg); me = eo.to_mesh()
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(float)
    mw = np.asarray(eo.matrix_world, dtype=float); co = co @ mw[:3, :3].T + mw[:3, 3]
    tri = np.empty(len(me.loop_triangles) * 3, np.int32) if len(me.loop_triangles) else None
    eo.to_mesh_clear()
    for m in masks:
        m.show_viewport = old[m.name]
    bpy.context.view_layer.update()
    return co


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(OUT)); ap.add_argument("--meta", default=str(META))
    a = ap.parse_args(raw)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src)
    if src0 != SRC_SHA or src.resolve() != SRC.resolve():
        raise SystemExit("TEMPLATE_INESPERADO")
    obj = bpy.data.objects["Mujer_Base_MPFB"]; kb = obj.data.shape_keys.key_blocks
    arm = obj.modifiers["Armature"].object
    if len(kb) != 92 or KEY not in kb or arm.name != "TrazoRigLimpio_v03":
        raise SystemExit("ESTRUCTURA_INESPERADA")
    other_names = [k.name for k in kb if k.name not in ("Basis", KEY)]
    other_vals = np.array([float(kb[n].value) for n in other_names], dtype=float)
    arrays = {}; rows = []
    for val in VALUES:
        kb[KEY].value = val; bpy.context.view_layer.update()
        v = eval_mesh(obj, True); full = eval_mesh(obj, False)
        if len(v) != 13380 or len(full) != 19158:
            raise SystemExit(f"VERTICES_INESPERADOS:{val}:{len(v)}:{len(full)}")
        arrays[f"visible__{val:.2f}"] = v.astype(np.float32)
        arrays[f"full__{val:.2f}"] = full.astype(np.float32)
        now = np.array([float(kb[n].value) for n in other_names], dtype=float)
        if not np.array_equal(other_vals, now):
            raise SystemExit("OTRAS_CLAVES_CAMBIARON")
        rows.append({"valor": val, "leido": float(kb[KEY].value), "visible": len(v), "full": len(full),
                     "movidos_visibles_gt_0p001mm": int((np.linalg.norm(v - arrays["visible__0.00"], axis=1) > 0.001).sum())
                     if "visible__0.00" in arrays else 0,
                     "max_mm_vs_cero": round(float(np.linalg.norm(v - arrays["visible__0.00"], axis=1).max() * 1000.0), 4) if "visible__0.00" in arrays else 0.0})
        print("VALOR_REAL", val, "visible", len(v), flush=True)
    kb[KEY].value = 0.0; bpy.context.view_layer.update()
    if sha(src) != src0:
        raise SystemExit("TEMPLATE_CAMBIO")
    np.savez_compressed(a.out, **arrays)
    meta = {"schema": "trazo.t3.mama_plenitud_lateral_valores/1",
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "VERTICES_REALES_POR_DOSIS_EXPORTADOS", "template": str(SRC.relative_to(ROOT)).replace("\\", "/"),
            "template_sha256": src0, "template_unchanged": sha(src) == src0, "shape_keys": len(kb),
            "key": KEY, "valores": rows, "npz": str(Path(a.out).relative_to(ROOT)).replace("\\", "/"),
            "npz_sha256": sha(a.out),
            "nota": "Visible con MASK activo y completa sin MASK; pose v03 activa. No se guardó el blend."}
    Path(a.meta).write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("VALORES_REALES_OK", sha(Path(a.meta)), flush=True)


if __name__ == "__main__":
    main()
