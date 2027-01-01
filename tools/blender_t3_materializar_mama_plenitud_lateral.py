"""Materializa en copia build la clave de plenitud lateral mamaria a valor 1,0."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "build/mama_plenitud_lateral_v01/t3_pose_v1_mama_plenitud_lateral_v01.blend"
TEMPLATE_SHA = "a1f69fd96472f00dbff1c8fe1a8cfc0afa30fe934a03171c93ac15f01cb931b7"
OUT = ROOT / "build/mama_plenitud_lateral_v01/t3_pose_v1_mama_plenitud_lateral_v1.0.blend"
MANIFEST = ROOT / "build/mama_plenitud_lateral_v01/MAMA_PLENITUD_LATERAL_V1_CANDIDATO.json"
KEY = "trazo_mama_plenitud_lateral_v1"
VALUE = 1.0


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


if Path(bpy.data.filepath).resolve() != TEMPLATE.resolve() or sha(TEMPLATE) != TEMPLATE_SHA:
    raise SystemExit("TEMPLATE_INESPERADO")
obj = bpy.data.objects["Mujer_Base_MPFB"]; kb = obj.data.shape_keys.key_blocks
arm = obj.modifiers["Armature"].object
if len(kb) != 92 or KEY not in kb or arm.name != "TrazoRigLimpio_v03":
    raise SystemExit("ESTRUCTURA_INESPERADA")
key = kb[KEY]
others = {k.name: float(k.value) for k in kb if k.name != KEY}
key.value = VALUE
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
cand_sha = sha(OUT)
bpy.ops.wm.open_mainfile(filepath=str(OUT))
obj2 = bpy.data.objects["Mujer_Base_MPFB"]; kb2 = obj2.data.shape_keys.key_blocks; arm2 = obj2.modifiers["Armature"].object
key2 = kb2[KEY]
pose_nonid = 0
for pb in arm2.pose.bones:
    mb = pb.matrix_basis
    if not all(abs(mb[i][j] - (1.0 if i == j else 0.0)) < 1e-5 for i in range(4) for j in range(4)):
        pose_nonid += 1
other_diff = max(abs(float(kb2[n].value) - v) for n, v in others.items())
reopen = {"key_value": float(key2.value), "shape_keys_total": len(kb2), "key_relative": key2.relative_key.name,
          "slider_range": [float(key2.slider_min), float(key2.slider_max)], "rig": arm2.name,
          "pose_bones_total": len(arm2.pose.bones), "pose_nonidentity": pose_nonid,
          "max_other_key_value_diff": float(other_diff), "otras_claves_preservadas": other_diff <= 1e-6}
if abs(reopen["key_value"] - VALUE) > 1e-9 or reopen["shape_keys_total"] != 92 or not reopen["otras_claves_preservadas"] or pose_nonid != 4:
    raise SystemExit("VERIFICACION_FALLIDA:" + repr(reopen))
manifest = {"schema": "trazo.t3.mama_plenitud_lateral_candidato/1",
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "CANDIDATO_EXPERIMENTAL_BUILD_NO_APLICADO",
            "key": KEY, "valor": VALUE, "template": {"file": str(TEMPLATE.relative_to(ROOT)).replace("\\", "/"), "sha256": TEMPLATE_SHA},
            "candidato": {"file": str(OUT.relative_to(ROOT)).replace("\\", "/"), "sha256": cand_sha},
            "verificacion_reapertura": reopen, "script_sha256": sha(__file__),
            "limites": ["Copia experimental en build; no añadida al editor/app ni al candidato principal.",
                        "Clave geométrica de plenitud lateral mamaria; no es anatomía validada ni R1–R6/R7.",
                        "La revisión visual del usuario sigue pendiente; T3 NO APROBADO."]}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("MATERIALIZAR_PLENITUD_OK", sha(MANIFEST), "candidate", cand_sha, "reopen", reopen, flush=True)
