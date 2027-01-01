"""Exporta pesos de deformación de grupos axiales para particionar T3 por anatomía real del rig."""
import json, sys
from pathlib import Path
import bpy
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
obj = next(o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys is not None and len(o.data.shape_keys.key_blocks) >= 80)
patterns = ["pelvis", "spine", "breast", "clavicle", "shoulder", "upperarm", "lowerarm", "wrist", "neck", "head", "thigh", "upperleg", "lowerleg", "foot"]
sel = [g for g in obj.vertex_groups if any(p in g.name.lower() for p in patterns)]; names = [g.name for g in sel]; ids = {g.index: i for i, g in enumerate(sel)}; arr = np.zeros((len(obj.data.vertices), len(names)), np.float32)
for v in obj.data.vertices:
    for g in v.groups:
        j = ids.get(g.group)
        if j is not None: arr[v.index, j] = g.weight
out = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos/T3_PESOS_ANATOMICOS.npz"; np.savez_compressed(out, weights=arr, groups=np.asarray(names)); meta = {"schema": "trazo.t3_pesos_atlas/1", "vertices": len(obj.data.vertices), "groups": names, "source": "vertex groups T3 fuente", "sha256": __import__("hashlib").sha256(out.read_bytes()).hexdigest()}; out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("EXPORT_WEIGHTS", arr.shape, len(names), meta["sha256"])
