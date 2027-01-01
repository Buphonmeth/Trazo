"""Hipótesis inicial de pose de brazos y cámara ortográfica; guarda sólo copia en build.

No toca la fuente. Rota los segmentos deformantes upperarm02/lowerarm02 con pivotes
comprobados; evita los huesos 01 cuya cabeza de reposo no coincide con sus vértices.
"""
import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/pose_camara_general_R1"
EXPECTED = "6246ee2c22a4e6a1115eed012bd372c03da7eeaa4f90abee2c6cb4807736d82c"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
NAMES = ["clavicle.L", "shoulder01.L", "upperarm01.L", "upperarm02.L", "lowerarm01.L", "lowerarm02.L",
         "wrist.L", "clavicle.R", "shoulder01.R", "upperarm01.R", "upperarm02.R", "lowerarm01.R", "lowerarm02.R", "wrist.R"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def eval_visible(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = oe.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(n, 3).astype(float)
    mw = np.asarray(oe.matrix_world, dtype=float)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    oe.to_mesh_clear()
    return co


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--expected-blend-sha", default=EXPECTED)
    ap.add_argument("--shoulder-yaw-deg", type=float, default=15.0)
    ap.add_argument("--forearm-yaw-deg", type=float, default=40.0, help="adicional al shoulder-yaw")
    ap.add_argument("--arm-back-x-deg", type=float, default=35.0)
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve()
    src_before = sha(src)
    if src_before != a.expected_blend_sha:
        raise SystemExit("BLEND_SHA_INESPERADO:" + src_before)
    state_before = sha(STATE)
    arm = bpy.data.objects["Mujer_Base_MPFB.rig"]
    obj = bpy.data.objects["Mujer_Base_MPFB"]
    scene = bpy.context.scene
    if len(arm.data.bones) != 163 or len(obj.data.vertices) != 19158:
        raise SystemExit("ESTRUCTURA_T3_INESPERADA")

    # Diagnóstico de rest: distancia entre cabeza de hueso y centro de vértices
    # de su grupo real de deformación. No se modifica nada.
    rig_rows = []
    group_ids = {}
    for name in NAMES:
        pb = arm.pose.bones[name]
        gi = obj.vertex_groups[name].index
        ids = [v.index for v in obj.data.vertices
               if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
        group_ids[name] = ids
        cen = np.array([list(obj.data.vertices[i].co) for i in ids]).mean(axis=0)
        head = np.array(list(pb.head))
        rig_rows.append({
            "bone": name, "head_rest_world_m": head.round(6).tolist(),
            "affected_vertices_weight_gt_0p5": len(ids), "group_centroid_rest_world_m": cen.round(6).tolist(),
            "distance_head_to_group_centroid_m": round(float(np.linalg.norm(cen - head)), 6),
        })

    def coords():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        oe = obj.evaluated_get(dg)
        me = oe.to_mesh()
        arr = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", arr)
        oe.to_mesh_clear()
        return arr.reshape(-1, 3).astype(float)

    # Para el diagnóstico de vértices se usa la malla completa; se restaura el
    # modificador MASK antes de guardar/renderizar.
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    old_show = {m.name: bool(m.show_viewport) for m in masks}
    for m in masks:
        m.show_viewport = False
    rest_full = coords()
    for m in masks:
        m.show_viewport = old_show[m.name]
    bpy.context.view_layer.update()
    rest_vis = eval_visible(obj)
    angles = {"shoulder_yaw_deg": a.shoulder_yaw_deg, "forearm_extra_yaw_deg": a.forearm_yaw_deg,
              "forearm_total_yaw_deg": a.shoulder_yaw_deg + a.forearm_yaw_deg,
              "arm_back_x_deg": a.arm_back_x_deg, "laterality": "L +yaw, R -yaw; misma rotación X hacia atrás"}
    # Manos de matriz absolutas, en el orden padre→hijo. Se conserva la cabeza
    # actual como pivote; se comprueba el resultado numéricamente abajo.
    bones_before = {}
    for side, sign in ((".L", 1.0), (".R", -1.0)):
        upper = arm.pose.bones["upperarm02" + side]
        ru = upper.bone.matrix_local.to_3x3()
        rwu = Matrix.Rotation(math.radians(a.arm_back_x_deg), 3, "X") @ Matrix.Rotation(
            math.radians(a.shoulder_yaw_deg * sign), 3, "Y")
        head = upper.head.copy()
        upper.matrix = Matrix.Translation(head) @ (rwu @ ru).to_4x4()
    bpy.context.view_layer.update()
    for side, sign in ((".L", 1.0), (".R", -1.0)):
        lower = arm.pose.bones["lowerarm02" + side]
        rl = lower.bone.matrix_local.to_3x3()
        rwl = Matrix.Rotation(math.radians(a.arm_back_x_deg), 3, "X") @ Matrix.Rotation(
            math.radians((a.shoulder_yaw_deg + a.forearm_yaw_deg) * sign), 3, "Y")
        head = lower.head.copy()
        lower.matrix = Matrix.Translation(head) @ (rwl @ rl).to_4x4()
    bpy.context.view_layer.update()
    for m in masks:
        m.show_viewport = False
    posed_full = coords()
    for m in masks:
        m.show_viewport = old_show[m.name]
    bpy.context.view_layer.update()
    posed_vis = eval_visible(obj)
    displacement = np.linalg.norm(posed_full - rest_full, axis=1) * 1000.0
    surface_centroids_posed = {
        name: posed_full[group_ids[name]].mean(axis=0).round(6).tolist()
        for name in ("upperarm02.L", "lowerarm02.L", "wrist.L", "upperarm02.R", "lowerarm02.R", "wrist.R")
    }
    bone_heads_posed = {name: [round(float(x), 6) for x in arm.pose.bones[name].head]
                        for name in ("upperarm02.L", "lowerarm02.L", "wrist.L", "upperarm02.R", "lowerarm02.R", "wrist.R")}
    for side in (".L", ".R"):
        for bn in ("upperarm02" + side, "lowerarm02" + side):
            pb = arm.pose.bones[bn]
            bones_before[bn] = {"matrix_basis": [[round(float(x), 8) for x in row] for row in pb.matrix_basis],
                                "location": [round(float(x), 8) for x in pb.location],
                                "rotation_quaternion": [round(float(x), 8) for x in pb.rotation_quaternion],
                                "scale": [round(float(x), 8) for x in pb.scale]}
    pose_bbox_vis = [posed_vis.min(axis=0).tolist(), posed_vis.max(axis=0).tolist()]
    work = out / "t3_pose_brazos_hipotesis_v01.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(work), copy=True)
    work_sha = sha(work)
    # Cámara de la pasada de contraste registrado; se varía después sólo en un
    # script de calibración, no se cambia el modelo.
    render_man = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8"))
    cam = bpy.data.objects["Camara"]
    lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_lights = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.use_compositing = False
    files = {}
    for kind in ("front", "lateral"):
        spec = render_man["cameras"][kind]
        w, h = spec["resolution"]
        scene.render.resolution_x, scene.render.resolution_y = w, h
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = spec["ortho_scale_m"]
        cam.location = Vector(spec["camera_location_m"])
        cam.rotation_euler = (Vector(spec["target_m"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
        th = 0.0 if kind == "front" else -math.pi / 2.0
        c, s = math.cos(th), math.sin(th)
        for o in lights:
            lx, ly, lz = orig_lights[o.name][0]
            o.location = (lx * c - ly * s, lx * s + ly * c, lz)
            rr = orig_lights[o.name][1]
            o.rotation_euler = (rr.x, rr.y, rr.z + th)
        fp = out / ("pose_brazos_v01_" + kind + ".png")
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp), "bytes": fp.stat().st_size}
        print("POSE_CAM_RENDER", kind, fp.stat().st_size, flush=True)
    # Restaurar memoria de cámara/luces no es imprescindible para un proceso
    # headless, pero deja el estado en memoria limpio y se verifica el disco.
    for o in lights:
        o.location, o.rotation_euler = orig_lights[o.name]
    if sha(src) != src_before or sha(STATE) != state_before:
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    manifest = {
        "schema": "trazo.t3_pose_camara_general_trabajo/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "HIPOTESIS_POSE_BRAZOS_Y_CAMARA_REGISTRADA_EN_COPIA_DE_BUILD_NO_APROBADA",
        "source_blend": str(src.relative_to(ROOT)).replace("\\", "/"), "source_sha256": sha(src),
        "source_unchanged": sha(src) == src_before, "state_unchanged": sha(STATE) == state_before,
        "pose_channels_applied_to_work_copy": bones_before,
        "angles": angles, "rig_diagnostic": rig_rows,
        "posed_mesh_group_centroids_world_m": surface_centroids_posed,
        "posed_bone_heads_world_m": bone_heads_posed,
        "mesh": {"rest_full_vertices": 19158, "visible_render_vertices": len(rest_vis),
                 "rest_bbox_world_minmax": [rest_vis.min(axis=0).round(6).tolist(), rest_vis.max(axis=0).round(6).tolist()],
                 "posed_bbox_world_minmax_visible": pose_bbox_vis,
                 "displaced_vertices_gt_1mm": int((displacement > 1).sum()), "displacement_max_mm": round(float(displacement.max()), 4)},
        "work_blend": {"path": str(work.relative_to(ROOT)).replace("\\", "/"), "sha256": work_sha,
                       "solo_en_build": True, "no_aplicado_al_estado": True},
        "renders": files, "camera_manifest": str(RENDER_MANIFEST.relative_to(ROOT)).replace("\\", "/"),
        "limits": ["Pose hipótesis inicial de brazos; no coincidencia validada con la referencia.",
                   "Los huesos01 no se usaron: su cabeza de reposo no coincide con sus vértices y producen distorsiones grandes.",
                   "Cámara usada es la registrada de la campaña anterior; la calibración general y el ajuste de piernas/torso quedan pendientes.",
                   "El .blend de trabajo está sólo en build y no se aplica al editor; no es aprobación anatómica."],
    }
    mp = out / "POSE_RIG_TRABAJO_V01.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("POSE_RIG_TRABAJO_OK", sha(mp), "work_sha", work_sha, "maxmm", manifest["mesh"]["displacement_max_mm"], flush=True)


if __name__ == "__main__":
    main()
