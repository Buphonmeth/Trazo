"""Aplica una hipótesis paramétrica de brazos/piernas/tronco sobre rig limpio v03.

Lee el blend rest v03 sellado, no guarda sobre él y escribe sólo la copia y
renders indicados en build. No toca el candidato aplicado ni el estado.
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
REST = ROOT / "build/rig_limpio_v03/t3_rig_limpio_v03_rest.blend"
REST_SHA = "76de9f8c7870f931cc4fd50bb44a08226bab7819a7cc61356e11ed53ac1e6611"
OUT = ROOT / "build/pose_afinada_v03"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--expected-rest-sha", default=REST_SHA)
    ap.add_argument("--arm-yaw-deg", type=float, default=35.0)
    ap.add_argument("--arm-back-x-deg", type=float, default=25.0)
    ap.add_argument("--hip-yaw-deg", type=float, default=0.0)
    ap.add_argument("--hip-back-x-deg", type=float, default=0.0)
    ap.add_argument("--knee-yaw-deg", type=float, default=0.0)
    ap.add_argument("--knee-back-x-deg", type=float, default=0.0)
    ap.add_argument("--spine-back-x-deg", type=float, default=0.0)
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != a.expected_rest_sha:
        raise SystemExit("REST_SHA_INESPERADO:" + src0)
    if src.resolve() != REST.resolve():
        raise SystemExit("DEBE_PARTIR_DEL_REST_V03")
    scene = bpy.context.scene
    obj = bpy.data.objects["Mujer_Base_MPFB"]; arm = obj.modifiers["Armature"].object
    if arm.name != "TrazoRigLimpio_v03" or len(arm.data.bones) != 163:
        raise SystemExit("RIG_INESPERADO")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    mask_state = {m.name: bool(m.show_viewport) for m in masks}

    def coords(full=False):
        if full:
            for m in masks:
                m.show_viewport = False
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        eo = obj.evaluated_get(dg); me = eo.to_mesh()
        arr = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", arr)
        eo.to_mesh_clear()
        if full:
            for m in masks:
                m.show_viewport = mask_state[m.name]
            bpy.context.view_layer.update()
        return arr.reshape(-1, 3).astype(float)

    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    rest_full = coords(full=True)
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)

    def rotate(bone, rx_deg, ry_deg):
        bpy.context.view_layer.update()
        pb = arm.pose.bones[bone]
        rw = Matrix.Rotation(math.radians(rx_deg), 3, "X") @ Matrix.Rotation(math.radians(ry_deg), 3, "Y")
        pb.matrix = Matrix.Translation(pb.head.copy()) @ ((rw @ pb.bone.matrix_local.to_3x3()).to_4x4())

    applied = {}
    # Orden padre→hijo. Si el giro de un impulsor es cero no se toca.
    for side, sg in ((".L", 1.0), (".R", -1.0)):
        if a.spine_back_x_deg:
            pass  # spine05 es único, se aplica una vez fuera del bucle
        if a.arm_yaw_deg or a.arm_back_x_deg:
            rotate("upperarm01" + side, a.arm_back_x_deg, a.arm_yaw_deg * sg)
            applied["upperarm01" + side] = {"rx_deg": a.arm_back_x_deg, "ry_deg": a.arm_yaw_deg * sg}
    if a.spine_back_x_deg:
        rotate("spine05", a.spine_back_x_deg, 0.0)
        applied["spine05"] = {"rx_deg": a.spine_back_x_deg, "ry_deg": 0.0}
    for side, sg in ((".L", 1.0), (".R", -1.0)):
        if a.hip_yaw_deg or a.hip_back_x_deg:
            rotate("upperleg01" + side, a.hip_back_x_deg, a.hip_yaw_deg * sg)
            applied["upperleg01" + side] = {"rx_deg": a.hip_back_x_deg, "ry_deg": a.hip_yaw_deg * sg}
        if a.knee_back_x_deg or a.knee_yaw_deg:
            rotate("lowerleg01" + side, a.knee_back_x_deg, a.knee_yaw_deg * sg)
            applied["lowerleg01" + side] = {"rx_deg": a.knee_back_x_deg, "ry_deg": a.knee_yaw_deg * sg}
    bpy.context.view_layer.update()
    posed_full = coords(full=True)
    moved_mm = np.linalg.norm(posed_full - rest_full, axis=1) * 1000.0
    blend = out / "t3_pose_afinada.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), copy=True); blend_sha = sha(blend)

    # Render RGBA con cámara registrada; luces co-rotadas como en la pasada previa.
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8")); cam = bpy.data.objects["Camara"]
    lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_l = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True; scene.render.use_compositing = False
    files = {}
    for kind in ("front", "lateral"):
        spec = rm["cameras"][kind]; w, h = spec["resolution"]
        scene.render.resolution_x, scene.render.resolution_y = w, h
        cam.data.type = "ORTHO"; cam.data.ortho_scale = spec["ortho_scale_m"]; cam.location = Vector(spec["camera_location_m"])
        cam.rotation_euler = (Vector(spec["target_m"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
        th = 0.0 if kind == "front" else -math.pi / 2.0; c, s = math.cos(th), math.sin(th)
        for o in lights:
            lx, ly, lz = orig_l[o.name][0]; o.location = (lx * c - ly * s, lx * s + ly * c, lz)
            rr = orig_l[o.name][1]; o.rotation_euler = (rr.x, rr.y, rr.z + th)
        fp = out / ("pose_afinada_" + kind + ".png"); scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp), "bytes": fp.stat().st_size}
        print("POSE_AFIN_RENDER", kind, fp.stat().st_size, flush=True)
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("REST_O_ESTADO_CAMBIARON")
    manifest = {
        "schema": "trazo.t3.pose_afinada_v03/1", "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "HIPOTESIS_POSE_AFINADA_EN_BUILD_NO_APROBADA",
        "rest_input": str(REST.relative_to(ROOT)).replace("\\", "/"), "rest_sha256": src0, "rest_unchanged": sha(src) == src0,
        "state_sha256": sha(STATE), "state_unchanged": sha(STATE) == state0,
        "parametros": {"arm_yaw_deg": a.arm_yaw_deg, "arm_back_x_deg": a.arm_back_x_deg,
                       "hip_yaw_deg": a.hip_yaw_deg, "hip_back_x_deg": a.hip_back_x_deg,
                       "knee_yaw_deg": a.knee_yaw_deg, "knee_back_x_deg": a.knee_back_x_deg,
                       "spine_back_x_deg": a.spine_back_x_deg},
        "huesos_rotados": applied,
        "work_blend": {"file": str(blend.relative_to(ROOT)).replace("\\", "/"), "sha256": blend_sha, "solo_build": True},
        "mesh": {"vertices_completos": len(posed_full), "movidos_gt_1mm": int((moved_mm > 1).sum()),
                 "desplazamiento_max_mm": round(float(moved_mm.max()), 4)},
        "renders": files,
        "limites": ["Hipótesis pose2D de desarrollo; no validada anatómicamente.", "Cámara registrada fija para comparar; cámara general sólo se ajusta después como similitud2D.", "No se aplica al candidato/editor/app."],
        "script_sha256": sha(__file__),
    }
    mp = out / "POSE_AFINADA_MANIFEST.json"; mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("POSE_AFINADA_OK", sha(mp), "blend_sha", blend_sha, flush=True)


if __name__ == "__main__":
    main()
