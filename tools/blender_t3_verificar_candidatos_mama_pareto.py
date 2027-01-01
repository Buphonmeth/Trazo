"""Reabre las copias experimentales mamarias y verifica dosis, claves, rig y pose."""
import hashlib
import json
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "build/campana_mama_poseada/candidatos"
GEOM = OUTDIR / "GEOMETRIA_CANDIDATOS_MAMA.json"
OUT = OUTDIR / "VERIFICACION_CANDIDATOS_MAMA.json"
NAMES = [
    "measure-bust-circ-incr", "breast-point-decr", "breast-volume-vert-down",
    "breast-trans-down", "breast-dist-decr", "trazo_breast_scale_v1",
    "trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1",
    "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1",
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


d = json.loads(GEOM.read_text(encoding="utf-8"))
regs = {r["id"]: r for r in d["registros"]}
out = {"schema": "trazo.verificacion_candidatos_mama_pareto/1", "casos": []}
all_ok = True
for cid in d["ids"]:
    r = regs[cid]
    fp = ROOT / r["archivo_candidato"]["file"]
    exp_sha = r["archivo_candidato"]["sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(fp))
    obj = bpy.data.objects["Mujer_Base_MPFB"]
    kb = obj.data.shape_keys.key_blocks
    arm = obj.modifiers["Armature"].object
    pose_nonid = 0
    for pb in arm.pose.bones:
        mb = pb.matrix_basis
        if not all(abs(mb[i][j] - (1.0 if i == j else 0.0)) < 1e-5 for i in range(4) for j in range(4)):
            pose_nonid += 1
    exp = {n: float(r["dosis"][n]) for n in NAMES}
    dif = {n: abs(float(kb[n].value) - exp[n]) for n in NAMES}
    preserved = {
        "trazo_muslo_medial_volumen_suave_v2": float(kb["trazo_muslo_medial_volumen_suave_v2"].value) if "trazo_muslo_medial_volumen_suave_v2" in kb else None,
        "l-upperleg-scale-depth-incr": float(kb["l-upperleg-scale-depth-incr"].value),
        "r-upperleg-scale-depth-incr": float(kb["r-upperleg-scale-depth-incr"].value),
        "measure-calf-circ-incr": float(kb["measure-calf-circ-incr"].value),
    }
    ok = len(obj.data.vertices) == 19158 and len(kb) == 91 and arm.name == "TrazoRigLimpio_v03" and pose_nonid == 4
    ok = ok and max(dif.values()) <= 1e-6
    ok = ok and preserved["trazo_muslo_medial_volumen_suave_v2"] == 1.0
    ok = ok and abs(preserved["l-upperleg-scale-depth-incr"] - 0.529333) < 1e-5
    ok = ok and abs(preserved["r-upperleg-scale-depth-incr"] - 0.529333) < 1e-5
    ok = ok and abs(preserved["measure-calf-circ-incr"] - 0.366675) < 1e-5
    ok = ok and sha(fp) == exp_sha
    all_ok = all_ok and ok
    out["casos"].append({
        "id": cid, "file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp),
        "sha_esperado": exp_sha, "shape_keys": len(kb), "vertices": len(obj.data.vertices),
        "rig": arm.name, "pose_no_identidad": pose_nonid,
        "max_abs_diferencia_dosis_solicitada": float(max(dif.values())),
        "dosis_verificadas": exp, "claves_preservadas": preserved, "pasa": bool(ok),
    })
    print("VERIF_CANDIDATO_MAMA", cid, ok, len(kb), arm.name, pose_nonid, max(dif.values()), flush=True)
out["status"] = "CANDIDATOS_MAMA_VERIFICADOS_AL_REABRIR" if all_ok else "VERIFICACION_FALLIDA"
out["pasa"] = bool(all_ok)
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERIFICACION_CANDIDATOS_MAMA_OK" if all_ok else "VERIFICACION_CANDIDATOS_MAMA_FALLA", sha(OUT), flush=True)
