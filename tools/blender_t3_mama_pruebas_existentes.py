"""Pruebas acotadas de claves existentes de torso/mama sobre la base v1.0 poseada.

No guarda el blend; exporta sólo vértices visibles evaluados por variante para
medir el relieve frontal/lateral con el mismo raster de la campaña activa.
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
SRC = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend"
SRC_SHA = "d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198"
OUT = ROOT / "build/mama_plenitud_lateral_v01/PRUEBAS_EXISTENTES.npz"
META = ROOT / "build/mama_plenitud_lateral_v01/PRUEBAS_EXISTENTES.json"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"

VARIANTS = [
    ("base", {}, "base v1.0"),
    ("pectoral_0", {"torso-muscle-pectoral-incr": 0.0}, "pectoral 0"),
    ("pectoral_1", {"torso-muscle-pectoral-incr": 1.0}, "pectoral 1"),
    ("pectoral_2", {"torso-muscle-pectoral-incr": 2.0}, "pectoral 2"),
    ("pectoral_3", {"torso-muscle-pectoral-incr": 3.0}, "pectoral 3"),
    ("dorsi_0", {"torso-muscle-dorsi-incr": 0.0}, "dorsi 0"),
    ("dorsi_1", {"torso-muscle-dorsi-incr": 1.0}, "dorsi 1"),
    ("dorsi_2", {"torso-muscle-dorsi-incr": 2.0}, "dorsi 2"),
    ("dorsi_3", {"torso-muscle-dorsi-incr": 3.0}, "dorsi 3"),
    ("bust_1p5", {"measure-bust-circ-incr": 1.5}, "bust 1.5 fuera de cota de campaña"),
    ("bust_2", {"measure-bust-circ-incr": 2.0}, "bust 2.0 fuera de cota de campaña"),
    ("bust_3", {"measure-bust-circ-incr": 3.0}, "bust 3.0 fuera de cota de campaña"),
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def eval_visible(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(n, 3).astype(float)
    mw = np.asarray(oe.matrix_world, dtype=float); co = co @ mw[:3, :3].T + mw[:3, 3]
    if len(me.loop_triangles) == 0:
        me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    oe.to_mesh_clear()
    return co.astype(np.float32), tri


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT)); ap.add_argument("--meta", default=str(META))
    a = ap.parse_args(raw)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != SRC_SHA or src.resolve() != SRC.resolve():
        raise SystemExit("BASE_INESPERADA")
    obj = bpy.data.objects["Mujer_Base_MPFB"]; kb = obj.data.shape_keys.key_blocks
    arm = obj.modifiers["Armature"].object
    names = sorted({k for _, d, _ in VARIANTS for k in d})
    basevals = {n: float(kb[n].value) for n in names}
    if arm.name != "TrazoRigLimpio_v03" or len(kb) != 91:
        raise SystemExit("ESTRUCTURA_INESPERADA")
    arrays = {}; rows = []
    for tag, doses, desc in VARIANTS:
        for n, v in basevals.items():
            kb[n].value = v
        for n, v in doses.items():
            kb[n].value = v
        bpy.context.view_layer.update()
        co, tri = eval_visible(obj)
        if len(co) != 13380 or len(tri) != 26756:
            raise SystemExit(f"MALLA_INESPERADA:{tag}:{len(co)}:{len(tri)}")
        arrays["v__" + tag] = co
        rows.append({"tag": tag, "descripcion": desc, "dosis": doses,
                     "valores_leidos": {n: float(kb[n].value) for n in doses},
                     "vertices": int(len(co))})
        print("EXISTENTE", tag, "ok", flush=True)
    for n, v in basevals.items():
        kb[n].value = v
    bpy.context.view_layer.update()
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    np.savez_compressed(a.out, **arrays)
    meta = {"schema": "trazo.t3.pruebas_mama_existentes/1",
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "PRUEBAS_ACOTADAS_DE_CLAVES_EXISTENTES_EXPORTADAS",
            "source_blend": str(SRC.relative_to(ROOT)).replace("\\", "/"), "source_sha256": src0,
            "state_sha256": state0, "state_unchanged": sha(STATE) == state0, "source_unchanged": sha(src) == src0,
            "variantes": rows, "npz": str(Path(a.out).relative_to(ROOT)).replace("\\", "/"),
            "npz_sha256": sha(a.out),
            "limites": ["Sólo lectura del blend; no se guardó. Medición frontal/lateral pendiente con el raster de campaña.",
                        "Las dosis >1 de measure-bust-circ-incr son diagnóstico, no candidatas; el resto de variantes usa el rango nativo -3..3.",
                        "No toca estado, candidato aplicado, app ni GLB."]}
    mp = Path(a.meta); mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PRUEBAS_EXISTENTES_OK", len(arrays), "variantes", sha(mp), flush=True)


if __name__ == "__main__":
    main()
