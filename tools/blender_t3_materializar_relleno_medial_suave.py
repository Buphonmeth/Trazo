"""Materializa en copia nueva de build el campo medial suave a valor 1.0.

Lee la plantilla valor 0 sin modificarla, fija la clave experimental a 1.0,
guarda una copia nueva y escribe manifiesto. No toca candidato/editor/app.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v02.blend"
TEMPLATE_SHA = "3e09312b0ad9b517fa56c54c622160e2b1c8ddb3e67b511f8f6653f17f64b714"
OUT = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend"
MANIFEST = ROOT / "build/relleno_medial_suave_v02/RELLENO_MEDIAL_SUAVE_V1_EXPERIMENTAL.json"
ANALYSIS = ROOT / "build/relleno_medial_suave_v02/ANALISIS_RELLENO_MEDIAL_SUAVE.json"
GEOM = ROOT / "build/relleno_medial_suave_v02/GEOMETRIA_VALOR_UNO.json"
GEN_MANIFEST = ROOT / "build/relleno_medial_suave_v02/RELLENO_MEDIAL_SUAVE_V02.json"
KEY = "trazo_muslo_medial_volumen_suave_v2"
VALUE = 1.0


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


if Path(bpy.data.filepath).resolve() != TEMPLATE.resolve() or sha(TEMPLATE) != TEMPLATE_SHA:
    raise SystemExit("TEMPLATE_SHA_INESPERADO")
obj = bpy.data.objects["Mujer_Base_MPFB"]
arm = obj.modifiers["Armature"].object
kb = obj.data.shape_keys.key_blocks
if len(kb) != 91 or KEY not in kb:
    raise SystemExit("CLAVE_MEDIAL_AUSENTE")
key = kb[KEY]
if key.relative_key.name != "Basis" or abs(key.slider_min - 0.0) > 1e-9 or abs(key.slider_max - 1.0) > 1e-9:
    raise SystemExit("RANGO_O_RELATIVA_INESPERADO")
other_values = {k.name: float(k.value) for k in kb if k != key}
key.value = VALUE
bpy.context.view_layer.update()
if abs(float(kb[KEY].value) - VALUE) > 1e-9:
    raise SystemExit("VALOR_NO_FIJADO")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
cand_sha = sha(OUT)

# Verificación por reapertura real del archivo guardado.
bpy.ops.wm.open_mainfile(filepath=str(OUT))
obj2 = bpy.data.objects["Mujer_Base_MPFB"]
arm2 = obj2.modifiers["Armature"].object
kb2 = obj2.data.shape_keys.key_blocks
rig_name = arm2.name
pose_channels = {}
for n in ("upperarm01.L", "upperarm01.R", "upperleg01.L", "upperleg01.R"):
    pb = arm2.pose.bones.get(n)
    if pb is not None:
        pose_channels[n] = {"rotation_mode": pb.rotation_mode,
                            "rotation_euler": [round(float(x), 6) for x in pb.rotation_euler]}
nonidentity = 0
for pb in arm2.pose.bones:
    mb = pb.matrix_basis
    if not all(abs(mb[i][j] - (1.0 if i == j else 0.0)) < 1e-5 for i in range(4) for j in range(4)):
        nonidentity += 1
reopen = {
    "key_value": float(kb2[KEY].value),
    "shape_keys_total": len(kb2),
    "key_relative": kb2[KEY].relative_key.name,
    "slider_range": [float(kb2[KEY].slider_min), float(kb2[KEY].slider_max)],
    "rig": rig_name if rig_name else None,
    "pose_bones_total": len(arm2.pose.bones),
    "pose_nonidentity_bones": nonidentity,
    "pose_samples_rotation": pose_channels,
    "other_keys_values_unchanged": all(abs(float(kb2[n].value) - v) < 1e-6 for n, v in other_values.items()),
}
if abs(reopen["key_value"] - VALUE) > 1e-9 or reopen["shape_keys_total"] != 91 or not reopen["other_keys_values_unchanged"]:
    raise SystemExit("VERIFICACION_REAPERTURA_FALLIDA:" + repr(reopen))
if "TrazoRigLimpio_v03" not in rig_name:
    raise SystemExit("RIG_INESPERADO:" + repr(rig_name))
if reopen["pose_nonidentity_bones"] < 4:
    raise SystemExit("POSE_PERDIDA:" + repr(reopen))

analysis = json.loads(ANALYSIS.read_text(encoding="utf-8"))
geom = json.loads(GEOM.read_text(encoding="utf-8"))
caso = next(c for c in analysis["casos"] if abs(c["valor"] - VALUE) < 1e-9)
manifest = {
    "schema": "trazo.relleno_medial_suave_v1_experimental/1",
    "fecha_utc": datetime.now(timezone.utc).isoformat(),
    "status": "CANDIDATO_EXPERIMENTAL_BUILD_NO_APLICADO",
    "no_aprobado": "T3 sigue NO APROBADO; measurement_fit=false; R1-R6 no validados; R7 0/368233. Aprobación estética final del usuario pendiente.",
    "key": KEY,
    "valor_aplicado": VALUE,
    "plantilla_valor0": {"file": str(TEMPLATE.relative_to(ROOT)).replace("\\", "/"), "sha256": TEMPLATE_SHA},
    "candidato_experimental": {"file": str(OUT.relative_to(ROOT)).replace("\\", "/"), "sha256": cand_sha},
    "verificacion_reapertura": reopen,
    "campo": json.loads(GEN_MANIFEST.read_text(encoding="utf-8")).get("campo", {}),
    "analisis": {"file": str(ANALYSIS.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(ANALYSIS)},
    "geometria_valor1": {"file": str(GEOM.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(GEOM)},
    "metrica_valor1": {k: caso[k] for k in ("gap_medio_px", "gap_mediano_px", "gap_reduccion_media_vs0_px", "gap_max_px", "gap_min_px",
                                             "borde_exterior_delta_max_px", "frontal_iou", "lateral_iou",
                                             "delta_iou_frontal_vs0", "delta_iou_lateral_vs0", "pixeles_alpha_cambiados_vs_valor0")},
    "guardas_acumuladas_valor1_vs_pose_original": analysis["guardas_acumuladas_valor1"],
    "geometria_acumulada": geom.get("acumulados_vs_pose_original", {}),
    "decision": analysis["decision"],
    "revision_visual_agente": analysis["revision_visual"],
    "limites": analysis["limites"],
    "fuentes_intactas": ["EDITOR_TAMANO_STATE.json 8c2a3dba2a506f29b51bdedd4da8133246c59b0bf76ae358b92156b6caf14bec",
                          "trazo_t3_editor_custom_candidate.blend 6246ee2c22a4e6a1115eed012bd372c03da7eeaa4f90abee2c6cb4807736d82c",
                          "t3_pose_afinada_forma_tren_v02.blend 39f8c9355e11cf7c5e6e4e3e66146c6d343c08398439fe48e246936b71c8a218"],
    "script_sha256": sha(__file__),
    "script": "tools/blender_t3_materializar_relleno_medial_suave.py",
}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("MATERIALIZAR_MEDIAL_SUAVE_OK", sha(MANIFEST), "candidate", cand_sha, "reopen", reopen["key_value"], reopen["shape_keys_total"], rig_name, flush=True)
