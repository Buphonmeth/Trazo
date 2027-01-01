"""Materializa en build la combinación recomendada por la segunda ronda OFAT.

Sólo suma profundidad de muslo bilateral +0.16 y pantorrilla +0.07 a la pose
afinada v03. No toca estado, candidato aplicado, app, rig ni cámara.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build/campana_forma_tren_inferior/t3_pose_afinada_forma_tren_v01.blend"
SRC_SHA = "29f74833cb3e517666b01bba4c728c787af35fd7de174657bf302ac0e1399afe"
OUT = ROOT / "build/campana_forma_tren_inferior_v02/t3_pose_afinada_forma_tren_v02.blend"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
DELTAS = {"l-upperleg-scale-depth-incr": 0.24, "r-upperleg-scale-depth-incr": 0.24, "measure-calf-circ-incr": 0.14}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != SRC_SHA or src.resolve() != SRC.resolve():
        raise SystemExit("POSE_SRC_INESPERADO:" + src0)
    obj = bpy.data.objects["Mujer_Base_MPFB"]; arm = obj.modifiers["Armature"].object; kb = obj.data.shape_keys.key_blocks
    if arm.name != "TrazoRigLimpio_v03":
        raise SystemExit("RIG_INESPERADO")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    def coords():
        st = {m.name: bool(m.show_viewport) for m in masks}
        for m in masks: m.show_viewport = False
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        eo = obj.evaluated_get(dg); me = eo.to_mesh()
        arr = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", arr); eo.to_mesh_clear()
        for m in masks: m.show_viewport = st[m.name]
        bpy.context.view_layer.update(); return arr.reshape(-1, 3).astype(float)
    before_geom = coords()
    before = {n: float(kb[n].value) for n in DELTAS}
    for n, d in DELTAS.items():
        kb[n].value = float(kb[n].value) + d
    bpy.context.view_layer.update()
    after = {n: float(kb[n].value) for n in DELTAS}
    after_geom = coords()
    moved = np.linalg.norm(after_geom - before_geom, axis=1) * 1000.0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    pose = {n: {"matrix_basis": [[round(float(x), 8) for x in row] for row in arm.pose.bones[n].matrix_basis]}
            for n in ("upperarm01.L", "upperarm01.R", "upperleg01.L", "upperleg01.R")}
    manifest = {
        "schema": "trazo.t3.forma_candidata_tren_inferior_v02/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CANDIDATO_EXPERIMENTAL_FORMA_TREN_INFERIOR_V02_EN_BUILD_NO_APLICADO",
        "source_pose": str(SRC.relative_to(ROOT)).replace("\\", "/"), "source_pose_sha256": src0,
        "source_unchanged": sha(src) == src0, "state_unchanged": sha(STATE) == state0,
        "rig": arm.name, "huesos": len(arm.data.bones), "shape_keys": len(kb),
        "deltas_solicitados": DELTAS, "valores_antes": before, "valores_despues": after,
        "cambios_de_dosis": {n: after[n] - before[n] for n in DELTAS},
        "geometria": {"vertices_completos": len(after_geom), "movidos_gt_1mm": int((moved > 1).sum()),
                      "desplazamiento_max_mm": round(float(moved.max()), 4),
                      "desplazamiento_rms_mm": round(float(np.sqrt(np.mean(moved ** 2))), 4)},
        "pose_conservada": pose,
        "candidate_blend": {"path": str(OUT.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(OUT), "solo_build": True},
        "evidencia_campana": {"resultado": "build/campana_forma_tren_inferior_v02/RESULTADO_CAMPANA_FORMA.json",
                              "resultado_sha256": sha(ROOT / "build/campana_forma_tren_inferior_v02/RESULTADO_CAMPANA_FORMA.json"),
                              "id": "combo_muscle024_calf014"},
        "limites": ["Sólo copia de trabajo en build; no aplicado al estado, editor, app o GLB.",
                    "Mejora lateral adicional ~+0.0084 IoU y frontal ~+0.0003 sobre v01; sigue siendo modesta y no resuelve el déficit lateral.",
                    "R4/R5 son proxies geométricos predeclarados en la campaña, no validación anatómica. T3 NO APROBADO.",
                    "El estado editor aún no contiene estos cambios ni se ha exportado nada."],
        "script_sha256": sha(__file__),
    }
    mp = OUT.parent / "FORMA_TREN_CANDIDATO_V02.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FORMA_CANDIDATO_OK", sha(mp), "blend", sha(OUT), "maxmm", manifest["geometria"]["desplazamiento_max_mm"], flush=True)


if __name__ == "__main__":
    main()
