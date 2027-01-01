"""Exporta la base visible POSADA y las respuestas dosis 0/1 de los 10 controles mamarios.

Lee sin guardar la copia experimental de build con rig limpio v03 en pose y MASK
visible. No toca el candidato aplicado, el estado, la app ni el GLB.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend"
SRC_SHA = "d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198"
OUTDIR = ROOT / "build/campana_mama_poseada"
OUT = OUTDIR / "T3_BASE_POSEADA_VISIBLE_CONTROLES.npz"
META = OUTDIR / "T3_BASE_POSEADA_VISIBLE_CONTROLES.json"
NAMES = [
    "measure-bust-circ-incr",
    "breast-point-decr",
    "breast-volume-vert-down",
    "breast-trans-down",
    "breast-dist-decr",
    "trazo_breast_scale_v1",
    "trazo_mama_proyeccion_local_v1",
    "trazo_mama_apice_anterior_v1",
    "trazo_mama_retraer_polo_superior_v1",
    "trazo_mama_retraer_polo_inferior_v1",
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical_tris(tri):
    t = np.sort(np.asarray(tri, dtype=np.int32), axis=1)
    order = np.lexsort((t[:, 2], t[:, 1], t[:, 0]))
    return t[order]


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
    ap.add_argument("--expected-blend-sha", default=SRC_SHA)
    a = ap.parse_args(raw)
    blend = Path(bpy.data.filepath).resolve()
    before = sha(blend)
    if before != a.expected_blend_sha:
        raise SystemExit(f"BLEND_SHA_INESPERADO:{before}")
    obj = bpy.data.objects["Mujer_Base_MPFB"]
    kb = obj.data.shape_keys.key_blocks
    arm = obj.modifiers["Armature"].object
    if len(obj.data.vertices) != 19158 or len(kb) != 91 or arm.name != "TrazoRigLimpio_v03" or len(arm.data.bones) != 163:
        raise SystemExit("ESTRUCTURA_INESPERADA")
    if any(n not in kb for n in NAMES):
        raise SystemExit("CLAVES_CONTROL_AUSENTES")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    if not masks or not all(m.show_viewport for m in masks):
        raise SystemExit("MASK_NO_ACTIVO")
    if arm.data.pose_position != "POSE":
        raise SystemExit("POSE_POSITION_INESPERADA")
    base_values = {n: float(kb[n].value) for n in NAMES}
    other_names = [k.name for k in kb if k.name != "Basis" and k.name not in NAMES]
    other_before = np.array([float(kb[n].value) for n in other_names], dtype=np.float64)
    if len(other_names) != 80:
        raise SystemExit("NUMERO_DE_OTRAS_CLAVES_INESPERADO")
    pose_nonidentity = []
    for pb in arm.pose.bones:
        mb = pb.matrix_basis
        if not all(abs(mb[i][j] - (1.0 if i == j else 0.0)) < 1e-5 for i in range(4) for j in range(4)):
            pose_nonidentity.append(pb.name)

    base, triangles = eval_visible(obj)
    if len(base) != 13380 or len(triangles) != 26756:
        raise SystemExit(f"MALLA_VISIBLE_INESPERADA:{len(base)}:{len(triangles)}")
    # Mismo blend, claves base, pero armadura en reposo: sólo para medir el efecto de la pose.
    saved_basis = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    rest_visible, rest_tri = eval_visible(obj)
    if len(rest_visible) != len(base) or len(rest_tri) != len(triangles):
        raise SystemExit("RECUENTO_CAMBIA_ENTRE_POSE_Y_REPOSO")
    rest_tri_diff = int(len(set(map(tuple, canonical_tris(triangles).tolist())) ^ set(map(tuple, canonical_tris(rest_tri).tolist()))) // 2)
    for pb in arm.pose.bones:
        pb.matrix_basis = saved_basis[pb.name]
    bpy.context.view_layer.update()
    pose_delta_mm = np.linalg.norm((base.astype(np.float64) - rest_visible.astype(np.float64)) * 1000.0, axis=1)
    if float(pose_delta_mm.max()) > 1000.0:
        raise SystemExit("DESPLAZAMIENTO_DE_POSE_ANOMALO")

    low = np.empty((len(NAMES), len(base), 3), dtype=np.float32)
    high = np.empty_like(low)
    rows = []
    for j, name in enumerate(NAMES):
        x0 = base_values[name]
        if not (0.0 < x0 < 1.0):
            raise SystemExit(f"BASE_FUERA_DE_INTERIOR_SIN_CUERDA:{name}:{x0}")
        vals = []
        tri_diffs = []
        for target in (0.0, 1.0):
            kb[name].value = target
            bpy.context.view_layer.update()
            actual = float(kb[name].value)
            vv, tt = eval_visible(obj)
            if len(vv) != len(base) or len(tt) != len(triangles):
                raise SystemExit(f"RECUENTO_VISIBLE_CAMBIA:{name}:{target}")
            tri_diffs.append(int(len(set(map(tuple, canonical_tris(triangles).tolist())) ^ set(map(tuple, canonical_tris(tt).tolist()))) // 2))
            vals.append((actual, vv))
        kb[name].value = x0
        bpy.context.view_layer.update()
        (a0, v0), (a1, v1) = vals
        if a0 != 0.0 or a1 != 1.0:
            raise SystemExit(f"EXTREMO_RECORTADO:{name}:{a0}:{a1}")
        low[j] = ((v0.astype(np.float64) - base.astype(np.float64)) / (0.0 - x0)).astype(np.float32)
        high[j] = ((v1.astype(np.float64) - base.astype(np.float64)) / (1.0 - x0)).astype(np.float32)
        rows.append({"control": name, "valor_base_en_blend": x0, "valor_0_leido": a0, "valor_1_leido": a1,
                     "vertices": len(base), "triangulos": len(triangles),
                     "triangulos_distintos_dosis0": tri_diffs[0], "triangulos_distintos_dosis1": tri_diffs[1],
                     "desplazamiento_max_dosis0_mm": round(float(np.linalg.norm(low[j].astype(np.float64) * x0, axis=1).max() * 1000.0), 4),
                     "desplazamiento_max_dosis1_mm": round(float(np.linalg.norm(high[j].astype(np.float64) * (1.0 - x0), axis=1).max() * 1000.0), 4)})
        print("BASE_POSEADA_CONTROL", j, name, "x0", x0, "OK", flush=True)

    for n, v in base_values.items():
        kb[n].value = v
    bpy.context.view_layer.update()
    other_after = np.array([float(kb[n].value) for n in other_names], dtype=np.float64)
    if not np.array_equal(other_before, other_after):
        raise SystemExit("OTRAS_CLAVES_CAMBIARON")
    after = sha(blend)
    if after != before:
        raise SystemExit("BLEND_CAMBIADO")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out,
        base_vertices_m=base,
        rest_visible_m=rest_visible,
        triangles_vertex_indices=triangles,
        low_slopes_m_per_dose=low,
        high_slopes_m_per_dose=high,
        base_doses=np.array([base_values[n] for n in NAMES], dtype=np.float64),
        control_names=np.array(NAMES),
    )
    meta = {
        "schema": "trazo.t3.base_poseada_visible_controles/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "BASE_VISIBLE_POSEADA_Y_RESPUESTAS_MAMARIAS_EXPORTADAS",
        "blend": str(blend.relative_to(ROOT)).replace("\\", "/"), "blend_sha256": before,
        "blend_sin_cambios": before == after, "objeto": obj.name, "rig": arm.name,
        "huesos_rig": len(arm.data.bones), "huesos_pose_no_identidad": pose_nonidentity,
        "vertices_visibles": len(base), "triangulos_visibles": len(triangles),
        "vertices_datos_completos": 19158, "shape_keys": 91,
        "modificadores": [[m.name, m.type] for m in obj.modifiers],
        "controles": rows, "base_doses": {n: base_values[n] for n in NAMES},
        "efecto_pose": {"desplazamiento_max_mm": round(float(pose_delta_mm.max()), 4),
                        "vertices_gt_0p001mm": int((pose_delta_mm > 0.001).sum()),
                        "vertices_gt_0p1mm": int((pose_delta_mm > 0.1).sum()),
                        "triangulos_distintos_reposo_vs_pose": rest_tri_diff},
        "npz": str(out.relative_to(ROOT)).replace("\\", "/"), "npz_sha256": sha(out),
        "nota": "Base visible real con Armature en pose y MASK activo; pendientes por control entre dosis 0/1 con las demás claves fijas. No se guardó el blend; no se aplica al editor.",
    }
    mp = Path(a.meta)
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BASE_POSEADA_PARETO_OK", "vertices", len(base), "controls", len(NAMES),
          "pose_nonidentity", len(pose_nonidentity), "npz_sha", meta["npz_sha256"], flush=True)


if __name__ == "__main__":
    main()
