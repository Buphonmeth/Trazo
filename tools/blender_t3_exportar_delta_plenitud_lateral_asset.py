"""Exporta la delta de trazo_mama_plenitud_lateral_v1 y verifica el Basis de la T3 base."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "build/mama_plenitud_lateral_v01/t3_pose_v1_mama_plenitud_lateral_v1.0.blend"
KEY = "trazo_mama_plenitud_lateral_v1"
OUTDIR = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1"
DELTA = OUTDIR / "trazo_mama_plenitud_lateral_v1_delta.npy"
META = OUTDIR / "MAMA_PLENITUD_LATERAL_V1_ASSET.json"
SOURCE = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def coords(block):
    arr = np.empty(len(block.data) * 3, np.float32)
    block.data.foreach_get("co", arr)
    return arr.reshape(-1, 3).astype(np.float64)


def basis_of(obj):
    return coords(obj.data.shape_keys.key_blocks["Basis"])


if Path(bpy.data.filepath).resolve() != TEMPLATE.resolve():
    raise SystemExit("DEBE_PARTIR_DE_PLANTILLA")
obj = bpy.data.objects["Mujer_Base_MPFB"]
kb = obj.data.shape_keys.key_blocks
if len(kb) != 92 or KEY not in kb:
    raise SystemExit("CLAVE_AUSENTE")
basis_t = basis_of(obj); data = coords(kb[KEY]); delta = data - basis_t
if delta.shape != (19158, 3):
    raise SystemExit("FORMA_INESPERADA")
mag = np.linalg.norm(delta, axis=1)
OUTDIR.mkdir(parents=True, exist_ok=True)
np.save(DELTA, delta.astype(np.float32))
# Leer la T3 base original y comparar Basis (misma topología esperada).
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
obj_s = bpy.data.objects["Mujer_Base_MPFB"]; kb_s = obj_s.data.shape_keys.key_blocks
if len(obj_s.data.vertices) != 19158 or len(kb_s) != 82:
    raise SystemExit(f"BASE_INESPERADA:{len(obj_s.data.vertices)}:{len(kb_s)}")
basis_s = basis_of(obj_s)
if basis_s.shape != basis_t.shape:
    raise SystemExit("BASIS_FORMA_INESPERADA")
diff = np.linalg.norm(basis_s - basis_t, axis=1) * 1000.0
maxdiff = float(diff.max())
if maxdiff > 0.01:
    raise SystemExit(f"BASIS_DIFIERE_DEMASIADO_MM:{maxdiff}")
meta = {"schema": "trazo.t3.mama_plenitud_lateral_asset/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "ASSET_EXPERIMENTAL_PARA_EDITOR_APPLY",
        "key": KEY, "source_template": str(TEMPLATE.relative_to(ROOT)).replace("\\", "/"),
        "source_template_sha256": sha(TEMPLATE), "delta_npy": str(DELTA.relative_to(ROOT)).replace("\\", "/"),
        "delta_sha256": sha(DELTA), "shape": list(delta.shape),
        "affected_vertices_gt_0p001mm": int((mag > 1e-6).sum()),
        "max_delta_mm": round(float(mag.max() * 1000.0), 5),
        "mean_delta_mm_over_affected": round(float(mag[mag > 1e-6].mean() * 1000.0), 5),
        "only_x": bool(np.max(np.abs(delta[:, 1:])) < 1e-9),
        "t3_base": str(SOURCE.relative_to(ROOT)).replace("\\", "/"), "t3_base_sha256": sha(SOURCE),
        "t3_base_shape_keys": len(kb_s), "basis_max_diff_vs_t3_base_mm": round(maxdiff, 6),
        "ranges": {"slider": [0.0, 1.0], "valor_inicial": 0.0},
        "nota": "Delta geométrico experimental de plenitud lateral superior; el editor apply lo carga y crea la clave en la copia candidata sin modificar la T3 base."}
META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("DELTA_PLENITUD_OK", sha(DELTA), "max_mm", meta["max_delta_mm"], "basis_diff_mm", meta["basis_max_diff_vs_t3_base_mm"], flush=True)
