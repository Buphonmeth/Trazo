"""Rehace brazos, piernas y cadena espinal/cuello en copia desde pesos reales T3.

Conserva malla, shape keys, UV, grupos y el rig fuente. Crea TrazoRigLimpio_v03,
prueba reposo y aislamiento de cadenas, guarda blends sólo en build y renderiza.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_t3_rig_facial_reparar import repair_facial_rig

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/rig_limpio_v03"
EXPECTED = "6246ee2c22a4e6a1115eed012bd372c03da7eeaa4f90abee2c6cb4807736d82c"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--expected-blend-sha", default=EXPECTED)
    ap.add_argument("--yaw-deg", type=float, default=35.0)
    ap.add_argument("--back-x-deg", type=float, default=25.0)
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve()
    src0, state0 = sha(src), sha(STATE)
    if src0 != a.expected_blend_sha:
        raise SystemExit("BLEND_SHA_INESPERADO:" + src0)
    scene = bpy.context.scene
    old = bpy.data.objects["Mujer_Base_MPFB.rig"]
    obj = bpy.data.objects["Mujer_Base_MPFB"]
    if len(old.data.bones) != 163 or len(obj.data.vertices) != 19158:
        raise SystemExit("ESTRUCTURA_INESPERADA")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    mask_state = {m.name: bool(m.show_viewport) for m in masks}

    def full_coords():
        for m in masks:
            m.show_viewport = False
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        eo = obj.evaluated_get(dg)
        me = eo.to_mesh()
        arr = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", arr)
        eo.to_mesh_clear()
        for m in masks:
            m.show_viewport = mask_state[m.name]
        bpy.context.view_layer.update()
        return arr.reshape(-1, 3).astype(float)

    rest_before = full_coords()
    # Copia íntegra de la armadura fuente. La nueva se enlaza a la malla de la
    # copia y la antigua se retira sólo de esta sesión en memoria.
    new = old.copy(); new.data = old.data.copy()
    new.name = "TrazoRigLimpio_v03"; new.data.name = "TrazoRigLimpio_v03"
    scene.collection.objects.link(new)
    pivots = {}
    for side, sg in ((".L", 1.0), (".R", -1.0)):
        pivots["shoulder" + side] = [sg * 0.1558, -0.0184, 1.3252]
        pivots["elbow" + side] = [sg * 0.2999, -0.0202, 1.1843]
        pivots["wrist" + side] = [sg * 0.4267, -0.1775, 1.0632]
        pivots["hip" + side] = [sg * 0.0855, -0.0133, 0.8384]
        pivots["knee" + side] = [sg * 0.1598, -0.0218, 0.4368]
        pivots["ankle" + side] = [sg * 0.2196, -0.0136, 0.1104]
    for o in bpy.context.selected_objects:
        o.select_set(False)
    new.select_set(True); bpy.context.view_layer.objects.active = new
    bpy.ops.object.mode_set(mode="EDIT")
    eb = new.data.edit_bones
    # Los cuatro segmentos de cada brazo se colocan sobre su eje real; los 01
    # son los impulsores expuestos para posar y los 02 conservan los pesos.
    for side in (".L", ".R"):
        shoulder = Vector(pivots["shoulder" + side]); elbow = Vector(pivots["elbow" + side]); wrist = Vector(pivots["wrist" + side])
        for name, h, t in (("upperarm01", shoulder, elbow), ("upperarm02", shoulder, elbow),
                           ("lowerarm01", elbow, wrist), ("lowerarm02", elbow, wrist),
                           ("wrist", wrist, wrist + Vector((0.0, -0.015, -0.02)))):
            b = eb[name + side]; b.head = h; b.tail = t; b.use_connect = False
        hip = Vector(pivots["hip" + side]); knee = Vector(pivots["knee" + side]); ankle = Vector(pivots["ankle" + side])
        for name, h, t in (("upperleg01", hip, knee), ("upperleg02", hip, knee),
                           ("lowerleg01", knee, ankle), ("lowerleg02", knee, ankle),
                           ("foot", ankle, ankle + Vector((0.0, -0.13, -0.045)))):
            b = eb[name + side]; b.head = h; b.tail = t; b.use_connect = False
    # Cadena axial: cada cabeza es el centro de transición de pesos con el
    # segmento inferior; la cola apunta al centro de transición siguiente.
    axial = [
        ("spine05", (0.0, -0.0322, 0.8200), (0.0, -0.0322, 0.9571)),
        ("spine04", (0.0, -0.0322, 0.9571), (0.0, -0.0498, 1.0388)),
        ("spine03", (0.0, -0.0498, 1.0388), (0.0, -0.0500, 1.1183)),
        ("spine02", (0.0, -0.0500, 1.1183), (0.0, -0.0657, 1.2314)),
        ("spine01", (0.0, -0.0657, 1.2314), (0.0, -0.0053, 1.4170)),
        ("neck01", (0.0, -0.0053, 1.4170), (0.0, -0.0203, 1.4452)),
        ("neck02", (0.0, -0.0203, 1.4452), (0.0, -0.0060, 1.4919)),
        ("neck03", (0.0, -0.0060, 1.4919), (0.0, -0.0093, 1.4963)),
        ("head", (0.0, -0.0093, 1.4963), (0.0, -0.0941, 1.6500)),
    ]
    for name, h, t in axial:
        b = eb[name]; b.head = Vector(h); b.tail = Vector(t); b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.modifiers["Armature"].object = new
    obj.parent = new; obj.matrix_parent_inverse = Matrix.Identity(4); obj.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    bpy.data.objects.remove(old, do_unlink=True)
    bpy.context.view_layer.update()
    for pb in new.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    # El rig fuente conserva los anclajes faciales MPFB a escala antigua
    # (z~0.70) aunque la malla T3 ya está a z~1.5. Reconstruirlos desde los
    # cubos/vértices MPFB presentes en la malla antes de medir el reposo.
    facial_rig = repair_facial_rig(obj, new)
    rest_after = full_coords()
    rest_max_mm = float(np.linalg.norm(rest_after - rest_before, axis=1).max() * 1000.0)
    if rest_max_mm > 0.005:
        raise SystemExit(f"REPOSO_NO_CONSERVA_MALLA:{rest_max_mm}")
    rest_blend = out / "t3_rig_limpio_v03_rest.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(rest_blend), copy=True)
    rest_sha = sha(rest_blend)

    # Prueba de cadena: grupos de vértices del miembro que deben moverse/no.
    group_names = [vg.name for vg in obj.vertex_groups]
    gidx = {vg.name: vg.index for vg in obj.vertex_groups}
    def weight(v, names):
        return sum(g.weight for g in v.groups if group_names[g.group] in names)
    left = {n for n in group_names if n.endswith(".L") and any(k in n.lower() for k in ("arm", "wrist", "finger", "metacarpal"))}
    right = {n for n in group_names if n.endswith(".R") and any(k in n.lower() for k in ("arm", "wrist", "finger", "metacarpal"))}
    leg_left = {n for n in group_names if n.endswith(".L") and any(k in n.lower() for k in ("leg", "foot", "toe"))}
    leg_right = {n for n in group_names if n.endswith(".R") and any(k in n.lower() for k in ("leg", "foot", "toe"))}
    # Índices de las nubes de cada lado (suficiente para la prueba de aislamiento).
    # Sólo vértices exclusivos de un lado: el torso central puede tener pesos
    # pequeños mezclados de ambas cadenas y no debe contarse como brazo opuesto.
    left_idx = [v.index for v in obj.data.vertices if weight(v, left) > 0.05 and weight(v, right) < 1e-4]
    right_idx = [v.index for v in obj.data.vertices if weight(v, right) > 0.05 and weight(v, left) < 1e-4]
    leg_left_idx = [v.index for v in obj.data.vertices if weight(v, leg_left) > 0.05 and weight(v, leg_right) < 1e-4]
    leg_right_idx = [v.index for v in obj.data.vertices if weight(v, leg_right) > 0.05 and weight(v, leg_left) < 1e-4]
    axial_names = {"spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"}
    leg_static_idx = [v.index for v in obj.data.vertices
                      if weight(v, leg_left | leg_right) > 0.05 and weight(v, axial_names | left | right) < 1e-4]
    torso_static_idx = [v.index for v in obj.data.vertices
                        if weight(v, {"spine05", "spine04", "spine03", "spine02", "spine01"}) > 0.05
                        and weight(v, {"neck01", "neck02", "neck03", "head"} | left | right) < 1e-4]

    def reset():
        for pb in new.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()

    tests = []
    for bone, deg, sign in (("upperarm01.L", 12.0, 1.0), ("upperarm01.R", 12.0, -1.0),
                            ("lowerarm01.L", 24.0, 1.0), ("lowerarm01.R", 24.0, -1.0),
                            ("upperleg01.L", 12.0, 1.0), ("upperleg01.R", 12.0, -1.0),
                            ("lowerleg01.L", 24.0, 1.0), ("lowerleg01.R", 24.0, -1.0)):
        reset()
        pb = new.pose.bones[bone]
        Rw = Matrix.Rotation(math.radians(deg), 3, "Y")
        pb.matrix = Matrix.Translation(pb.head.copy()) @ ((Rw @ pb.bone.matrix_local.to_3x3()).to_4x4())
        bpy.context.view_layer.update()
        ch = full_coords()
        norm = np.linalg.norm(ch - rest_after, axis=1) * 1000.0
        moved = norm > 0.001
        is_left = bone.endswith(".L")
        if "leg" in bone:
            own, other = (leg_left_idx, leg_right_idx) if is_left else (leg_right_idx, leg_left_idx)
        else:
            own, other = (left_idx, right_idx) if is_left else (right_idx, left_idx)
        tests.append({"hueso": bone, "giro_y_deg": deg, "vertices_movidos_gt_0p001mm": int(moved.sum()),
                      "desplazamiento_max_mm": round(float(norm.max()), 4),
                      "nube_propia_n": len(own), "nube_propia_max_mm": round(float(norm[own].max()), 4),
                      "nube_contraria_n": len(other), "nube_contraria_max_mm": round(float(norm[other].max()), 4),
                      "cruce_contralateral": bool(norm[other].max() > 0.001)})
        if norm[other].max() > 0.001 or norm[own].max() <= 0.001:
            raise SystemExit(f"CADENA_NO_AISLADA:{bone}:{norm[other].max()}:{norm[own].max()}")
    reset()

    # Pruebas de cadena axial: cada impulsor debe mover su grupo/descendencia,
    # sin tocar piernas exclusivas; cuello/cabeza no mueven tronco sin esos pesos.
    torso_tests = []
    for bone in ("spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck02", "neck03", "head"):
        reset()
        pb = new.pose.bones[bone]
        Rw = Matrix.Rotation(math.radians(8.0), 3, "X")
        pb.matrix = Matrix.Translation(pb.head.copy()) @ ((Rw @ pb.bone.matrix_local.to_3x3()).to_4x4())
        bpy.context.view_layer.update()
        ch = full_coords()
        norm = np.linalg.norm(ch - rest_after, axis=1) * 1000.0
        own_idx = [v.index for v in obj.data.vertices if weight(v, {bone}) > 0.05]
        own_max = float(norm[own_idx].max()) if own_idx else 0.0
        rec = {"hueso": bone, "giro_x_deg": 8.0, "vertices_movidos_gt_0p001mm": int((norm > 0.001).sum()),
               "desplazamiento_max_mm": round(float(norm.max()), 4), "nube_peso_propio": len(own_idx),
               "nube_propia_max_mm": round(own_max, 4),
               "piernas_exclusivas_n": len(leg_static_idx),
               "piernas_exclusivas_max_mm": round(float(norm[leg_static_idx].max()), 4)}
        if bone.startswith("neck") or bone == "head":
            rec["tronco_sin_peso_cuello_n"] = len(torso_static_idx)
            rec["tronco_sin_peso_cuello_max_mm"] = round(float(norm[torso_static_idx].max()), 4)
        torso_tests.append(rec)
        if norm.max() <= 0.001 or norm[leg_static_idx].max() > 0.001:
            raise SystemExit(f"CADENA_AXIAL_NO_AISLADA:{bone}:{norm.max()}:{norm[leg_static_idx].max()}")
        if rec.get("tronco_sin_peso_cuello_max_mm", 0.0) > 0.001:
            raise SystemExit(f"CUELLO_MUEVE_TRONCO_ESTATICO:{bone}:{rec['tronco_sin_peso_cuello_max_mm']}")
    reset()

    # Pose hipótesis de los dos hombros corregidos; no se gira ningún hueso02.
    for side, sign in ((".L", 1.0), (".R", -1.0)):
        pb = new.pose.bones["upperarm01" + side]
        rw = Matrix.Rotation(math.radians(a.back_x_deg), 3, "X") @ Matrix.Rotation(math.radians(a.yaw_deg * sign), 3, "Y")
        pb.matrix = Matrix.Translation(pb.head.copy()) @ ((rw @ pb.bone.matrix_local.to_3x3()).to_4x4())
    bpy.context.view_layer.update()
    posed_full = full_coords()
    pose_disp = np.linalg.norm(posed_full - rest_after, axis=1) * 1000.0
    pose_bones = {n: {"matrix_basis": [[round(float(x), 8) for x in row] for row in new.pose.bones[n].matrix_basis],
                      "euler_xyz_rad": [round(float(x), 8) for x in new.pose.bones[n].rotation_euler]}
                  for n in ("upperarm01.L", "upperarm01.R")}
    pose_blend = out / "t3_rig_limpio_v03_pose.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(pose_blend), copy=True)
    pose_sha = sha(pose_blend)

    # Render real privado con la cámara ortográfica registrada de la pasada previa.
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8"))
    cam = bpy.data.objects["Camara"]; lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_l = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True; scene.render.use_compositing = False
    files = {}
    for kind in ("front", "lateral"):
        spec = rm["cameras"][kind]; w, h = spec["resolution"]
        scene.render.resolution_x, scene.render.resolution_y = w, h
        cam.data.type = "ORTHO"; cam.data.ortho_scale = spec["ortho_scale_m"]
        cam.location = Vector(spec["camera_location_m"])
        cam.rotation_euler = (Vector(spec["target_m"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
        th = 0.0 if kind == "front" else -math.pi / 2.0
        c, s = math.cos(th), math.sin(th)
        for o in lights:
            lx, ly, lz = orig_l[o.name][0]
            o.location = (lx * c - ly * s, lx * s + ly * c, lz)
            rr = orig_l[o.name][1]; o.rotation_euler = (rr.x, rr.y, rr.z + th)
        fp = out / ("rig_limpio_v03_pose_" + kind + ".png")
        scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True)
        files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp), "bytes": fp.stat().st_size}
        print("RIG_LIMPIO_RENDER", kind, fp.stat().st_size, flush=True)
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    manifest = {
        "schema": "trazo.t3.rig_limpio_v03/1", "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "RIG_LIMPIO_BRAZOS_PIERNAS_TRONCO_CUELLO_Y_POSE_EN_BUILD_NO_APROBADO",
        "source_blend": str(src.relative_to(ROOT)).replace("\\", "/"), "source_sha256": src0,
        "source_unchanged": sha(src) == src0, "state_unchanged": sha(STATE) == state0,
        "armature": {"nombre": new.name, "huesos": len(new.data.bones), "base": "copia de TrazoRig; pivotes de brazos, piernas y cadena axial reconstruidos",
                     "pivotes_m": pivots, "huesos_impulsores": ["upperarm01.L", "upperarm01.R"],
                     "huesos_impulsores_piernas": ["upperleg01.L", "upperleg01.R", "lowerleg01.L", "lowerleg01.R"],
                     "huesos_impulsores_tronco": [x[0] for x in axial],
                     "huesos_auxiliares02": "conservados y recolocados en el eje; no se ofrecen como controles independientes",
                     "reposo_reemplaza_modificador_y_parent_en_copia": True},
        "rest": {"vertices_completos": len(rest_after), "vertices_visibles": 13380,
                 "max_delta_reposo_respecto_fuente_mm": round(rest_max_mm, 8),
                 "conserva_geometria_en_reposo": rest_max_mm <= 0.005},
        "tests_cadena": tests,
        "tests_tronco_cuello": torso_tests,
        "rig_facial": facial_rig,
        "pose": {"yaw_grados": a.yaw_deg, "back_x_grados": a.back_x_deg, "huesos_girados": pose_bones,
                 "vertices_con_desplazamiento_gt_1mm": int((pose_disp > 1).sum()),
                 "desplazamiento_max_mm": round(float(pose_disp.max()), 4)},
        "blends": {"rest": {"path": str(rest_blend.relative_to(ROOT)).replace("\\", "/"), "sha256": rest_sha},
                   "pose": {"path": str(pose_blend.relative_to(ROOT)).replace("\\", "/"), "sha256": pose_sha},
                   "solo_en_build": True, "no_aplicado_al_estado": True},
        "renders": files, "camera_manifest": str(RENDER_MANIFEST.relative_to(ROOT)).replace("\\", "/"),
        "limites": ["Rig limpio v03 cubre pivotes impulsores de brazos, piernas y cadena axial; dedos, pies, faciales y huesos auxiliares conservan herencia/pesos sin ser controles limpios independientes.",
                    "Los centros de articulación son estimaciones por transiciones de pesos y pueden diferir de anatomía.",
                    "Pose inicial de hombros sin flexión de codo; no coincide todavía con las referencias en todas las vistas.",
                    "No se ha aplicado al candidato, editor, app ni GLB; T3 NO APROBADO; measurement_fit=false; R1–R6/R7 pendientes."],
    }
    mp = out / "RIG_LIMPIO_V03.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RIG_LIMPIO_V03_OK", sha(mp), "rest_max_mm", rest_max_mm, "pose_sha", pose_sha, flush=True)


if __name__ == "__main__":
    main()
