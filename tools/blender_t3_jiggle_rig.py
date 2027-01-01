#!/usr/bin/env python3
"""Alternativa ligera al Soft Body: huesos de resorte horneados.

No es simulación de cuerpos deformables. Es cinemática secundaria determinista:
osciladores amortiguados en los huesos breast.L/R (existentes, con peso
reforzado) y trazo_jiggle_glute.L/R (nuevos) forzados por la aceleración de una
demostración suave de la armadura. El candidato estático de entrada no se
sobrescribe; la salida es un derivado experimental separado.
"""
from __future__ import annotations
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
ARM = "Mujer_Base_MPFB.rig"
T3_EXPECTED = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
APPLY_MANIFEST = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_aplicar_R1/EDITOR_APPLY_STATE.json"
EDIT_STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
FPS = 24
DRIVE_FRAMES = 48
FRAMES = 84
SUBSTEPS = 24
# Movimiento de demostración de la armadura (bob vertical + vaivén lateral).
AX, AZ, HZ = 0.018, 0.024, 1.0
BONES = {
    "breast.L": {"region": "breast", "fn_hz": 2.15, "zeta": 0.18, "drive": 3.1, "existing": True},
    "breast.R": {"region": "breast", "fn_hz": 2.15, "zeta": 0.18, "drive": 3.1, "existing": True},
    "trazo_jiggle_glute.L": {"region": "glute", "fn_hz": 2.52, "zeta": 0.22, "drive": 10.0, "existing": False},
    "trazo_jiggle_glute.R": {"region": "glute", "fn_hz": 2.52, "zeta": 0.22, "drive": 10.0, "existing": False},
    "trazo_jiggle_thigh.L": {"region": "thigh", "fn_hz": 2.10, "zeta": 0.22, "drive": 2.8, "existing": False},
    "trazo_jiggle_thigh.R": {"region": "thigh", "fn_hz": 2.10, "zeta": 0.22, "drive": 2.8, "existing": False},
    "trazo_jiggle_calf.L": {"region": "calf", "fn_hz": 2.70, "zeta": 0.24, "drive": 3.4, "existing": False},
    "trazo_jiggle_calf.R": {"region": "calf", "fn_hz": 2.70, "zeta": 0.24, "drive": 3.4, "existing": False},
}
BREAST_ADD = 0.50
GLUTE_ADD = 1.20
THIGH_ADD = 0.90
CALF_ADD = 0.85
NEW_BONES = {
    "trazo_jiggle_glute.L": {"head": (.045, .062, .900), "tail": (.096, .108, .820), "parent": "root"},
    "trazo_jiggle_glute.R": {"head": (-.045, .062, .900), "tail": (-.096, .108, .820), "parent": "root"},
    "trazo_jiggle_thigh.L": {"head": (.128, -.020, .815), "tail": (.140, -.025, .620), "parent": "upperleg02.L"},
    "trazo_jiggle_thigh.R": {"head": (-.128, -.020, .815), "tail": (-.140, -.025, .620), "parent": "upperleg02.R"},
    "trazo_jiggle_calf.L": {"head": (.168, -.006, .455), "tail": (.180, -.006, .330), "parent": "lowerleg01.L"},
    "trazo_jiggle_calf.R": {"head": (-.168, -.006, .455), "tail": (-.180, -.006, .330), "parent": "lowerleg01.R"},
}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")

def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def tissue_masks(obj):
    kb = obj.data.shape_keys.key_blocks
    B = np.asarray([tuple(v.co) for v in kb["Basis"].data], dtype=np.float64)
    P = B.copy()
    for block in kb:
        if block.name != "Basis":
            P += float(block.value) * (np.asarray([tuple(v.co) for v in block.data], dtype=np.float64) - B)
    wb = np.zeros(len(P)); wg = np.zeros(len(P)); wt = np.zeros(len(P)); wc = np.zeros(len(P))
    for sign, sel in ((1.0, P[:, 0] > 0), (-1.0, P[:, 0] < 0)):
        cb = np.array([sign * .0878, -.11987, 1.2099]); rb = np.array([.12, .125, .22])
        rho = np.linalg.norm((P - cb) / rb, axis=1); wb += sel * (1.0 - smooth(.45, 1.0, rho))
        cg = np.array([sign * .093, .022, .84]); rg = np.array([.115, .115, .20])
        rho = np.linalg.norm((P - cg) / rg, axis=1)
        wg += sel * (1.0 - smooth(.45, 1.0, rho)) * smooth(0.0, .035, P[:, 1]) * (1.0 - smooth(.90, .945, P[:, 2]))
        # Muslo: volumen local de cada lado, sin invadir el glúteo posterior ya
        # cubierto por wg ni el muslo interno del otro lado.
        ct = np.array([sign * .137, -.030, .640]); rt = np.array([.116, .112, .185])
        rho = np.linalg.norm((P - ct) / rt, axis=1)
        th = (1.0 - smooth(.45, 1.0, rho)) * smooth(.455, .505, P[:, 2]) * (1.0 - smooth(.800, .865, P[:, 2]))
        wt += sel * th
        # Pantorrilla: vientre muscular posterior/lateral, separado del pie y la rodilla.
        cc = np.array([sign * .180, -.006, .345]); rc = np.array([.125, .102, .155])
        rho = np.linalg.norm((P - cc) / rc, axis=1)
        ca = (1.0 - smooth(.45, 1.0, rho)) * smooth(.175, .225, P[:, 2]) * (1.0 - smooth(.430, .480, P[:, 2]))
        wc += sel * ca
    wt *= (1.0 - np.clip(wg, 0.0, 1.0))
    wc *= (1.0 - np.clip(wt, 0.0, 1.0))
    return wb, wg, wt, wc

def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-blend", required=True)
    ap.add_argument("--out-glb", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--label", default="jiggle_bones_v1")
    a = ap.parse_args(raw)
    def resolve(s):
        p = Path(s); return p if p.is_absolute() else ROOT / p
    out_blend, out_glb, manifest_p = resolve(a.out_blend), resolve(a.out_glb), resolve(a.manifest)
    for p in (out_blend, out_glb, manifest_p): p.parent.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve(); sh_in = sha(src)
    t3 = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    if not APPLY_MANIFEST.exists() or not EDIT_STATE.exists(): raise SystemExit("MANIFIESTO_ESTATICO_O_ESTADO_AUSENTE")
    apply_manifest = json.loads(APPLY_MANIFEST.read_text(encoding="utf-8"))
    static_expected = ((apply_manifest.get("candidate") or {}).get("blend") or {}).get("sha256")
    state_expected = (apply_manifest.get("state") or {}).get("sha256")
    state_current = sha(EDIT_STATE)
    if not static_expected or sh_in != static_expected:
        raise SystemExit(f"STATIC_CANDIDATE_NO_COINCIDE_CON_MANIFIESTO_VIGENTE: actual={sh_in} manifiesto={static_expected}")
    if not state_expected or state_current != state_expected:
        raise SystemExit(f"ESTADO_NO_COINCIDE_CON_MANIFIESTO_VIGENTE: actual={state_current} manifiesto={state_expected}")
    if out_blend.resolve() == src: raise SystemExit("OUT_BLEND_NO_PUEDE_SER_LA_ENTRADA")
    t3_before = sha(t3)
    if t3_before != T3_EXPECTED: raise SystemExit("T3_SOURCE_SHA_INESPERADA")
    obj = bpy.data.objects[OBJ]; arm = bpy.data.objects.get(ARM); scene = bpy.context.scene
    if arm is None:
        arm = next((m.object for m in obj.modifiers if m.type == "ARMATURE" and m.object is not None), None)
    if arm is None:
        raise SystemExit("JIGGLE_ARMATURE_MISSING")
    kb = obj.data.shape_keys.key_blocks
    mama_names = ["trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1", "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1"]
    custom_ok = (
        len(kb) == 84
        or (len(kb) == 85 and "trazo_thigh_depth_sin_cadera_lateral_v1" in kb)
        or (len(kb) == 86 and "trazo_thigh_depth_sin_cadera_lateral_v1" in kb and "trazo_muslo_forma_huso_v1" in kb)
        or (len(kb) == 90 and all(n in kb for n in mama_names))
        or (len(kb) == 91 and all(n in kb for n in mama_names) and "trazo_mama_plenitud_lateral_v1" in kb)
        or (len(kb) == 92 and all(n in kb for n in mama_names) and "trazo_mama_plenitud_lateral_v1" in kb and "trazo_muslo_medial_volumen_suave_v2" in kb)
        or (
            len(kb) == 96
            and all(n in kb for n in mama_names)
            and "trazo_mama_plenitud_lateral_v1" in kb
            and "trazo_muslo_medial_volumen_suave_v2" in kb
            and "trazo_base_humano_real_v1" in kb
            and "measure-chest-circ-decr" in kb
            and "measure-upperarm-circ-decr" in kb
            and "measure-forearm-circ-decr" in kb
        )
    )
    if not custom_ok: raise SystemExit("CANDIDATO_ESTRUCTURA_INESPERADA")
    before = {"shape_keys": len(kb), "bones": len(arm.data.bones), "vertex_groups": len(obj.vertex_groups), "modifiers": [m.type for m in obj.modifiers]}
    wb, wg, wt, wc = tissue_masks(obj)
    # --- new deform bones for glutes and legs (existing breast bones are reused) ---
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = arm.data.edit_bones
    for name, cfg in NEW_BONES.items():
        if ebs.get(name) is not None: raise SystemExit("JIGGLE_BONE_ALREADY_EXISTS")
        eb = ebs.new(name)
        eb.head = Vector(cfg["head"])
        eb.tail = Vector(cfg["tail"])
        if ebs.get(cfg["parent"]) is None: raise SystemExit("JIGGLE_PARENT_MISSING: " + cfg["parent"])
        eb.parent = ebs[cfg["parent"]]
        eb.use_connect = False
        eb.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    # --- skin weights: reinforce existing breast bones; new local deform groups for glutes and legs ---
    weights_meta = {}
    for side, sign in (("L", 1.0), ("R", -1.0)):
        gb = obj.vertex_groups.get("breast." + side)
        if gb is None: raise SystemExit("BREAST_GROUP_MISSING")
        targets = [("breast." + side, wb, BREAST_ADD, True), ("trazo_jiggle_glute." + side, wg, GLUTE_ADD, False), ("trazo_jiggle_thigh." + side, wt, THIGH_ADD, False), ("trazo_jiggle_calf." + side, wc, CALF_ADD, False)]
        for name, arr, gain, existing in targets:
            group = gb if existing else obj.vertex_groups.new(name=name)
            sel = [int(i) for i in range(len(arr)) if arr[i] > 1e-4 and ((obj.data.shape_keys.key_blocks["Basis"].data[i].co.x > 0) == (sign > 0))]
            for i in sel: group.add([i], float(gain * arr[i]), "ADD" if existing else "REPLACE")
            weights_meta[name] = {"vertices_added": len(sel), "peak_on_mask": round(float(gain * max((arr[i] for i in sel), default=0.0)), 5), "operation": "ADD_existing" if existing else "NEW_GROUP"}
    # --- reference static mesh at rest, before any animation ---
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh()
        W = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); oe.to_mesh_clear(); return W
    scene.frame_set(1); rest = verts()
    # --- spring oscillators: baked, deterministic, bounded ---
    w = 2.0 * math.pi * HZ
    def arm_location(t):
        if t >= DRIVE_FRAMES / FPS: return (0.0, 0.0, 0.0)
        return (AX * math.sin(w * t), 0.0, AZ * math.sin(w * t))
    def arm_accel(t):
        if t >= DRIVE_FRAMES / FPS: return (0.0, 0.0, 0.0)
        return (-AX * w * w * math.sin(w * t), 0.0, -AZ * w * w * math.sin(w * t))
    armed = math.radians(0.0)
    sim = {}
    for name, cfg in BONES.items():
        w0 = 2.0 * math.pi * cfg["fn_hz"]; dt = 1.0 / (FPS * SUBSTEPS)
        u = np.zeros(3); v = np.zeros(3); arr = [u.copy()]
        for frame in range(2, FRAMES + 1):
            for sub in range(SUBSTEPS):
                t = ((frame - 2) + (sub + 1) / SUBSTEPS) / FPS
                acc = arm_accel(t)
                for ax in range(3):
                    force = -w0 * w0 * u[ax] - 2.0 * cfg["zeta"] * w0 * v[ax] - cfg["drive"] * acc[ax]
                    v[ax] += force * dt; u[ax] += v[ax] * dt
            arr.append(u.copy())
        sim[name] = arr
    # create armature object action with demo root motion
    arm.animation_data_clear(); arm.animation_data_create(); action = bpy.data.actions.new("Trazo_Jiggle_Ligero_Demo")
    arm.animation_data.action = action
    action_name = action.name
    for frame in range(1, FRAMES + 1):
        t = (frame - 1) / FPS; loc = arm_location(t); arm.location = loc; arm.keyframe_insert(data_path="location", frame=frame, group="Trazo_RootMotion")
    pose_report = {}
    for name, cfg in BONES.items():
        pb = arm.pose.bones[name]; pb.rotation_mode = "XYZ"
        bone = arm.data.bones[name]; rot = bone.matrix_local.to_3x3()
        maxloc = 0.0
        for frame in range(1, FRAMES + 1):
            world_u = Vector([float(x) for x in sim[name][frame - 1]])
            local = rot.inverted() @ world_u
            pb.location = local; maxloc = max(maxloc, world_u.length)
            pb.keyframe_insert(data_path="location", frame=frame, group=name)
        pose_report[name] = {"natural_hz": cfg["fn_hz"], "damping_ratio": cfg["zeta"], "drive_gain": cfg["drive"], "max_world_displacement_mm": round(maxloc * 1000.0, 6), "rest_location": [0.0, 0.0, 0.0], "bone": {"head_rest_m": [round(float(x), 6) for x in bone.head_local], "tail_rest_m": [round(float(x), 6) for x in bone.tail_local], "parent": bone.parent.name if bone.parent else None}}
    arm.location = arm_location(0.0)
    scene.frame_start = 1; scene.frame_end = FRAMES; scene.render.fps = FPS; scene.frame_set(1)
    # documentation inside the asset
    arm["trazo_jiggle_version"] = "trazo.jiggle_bones/1"
    arm["trazo_jiggle_type"] = "CINEMATICA_SECUNDARIA_HORNEADA_NO_SOFT_BODY_FISICO"
    arm["trazo_jiggle_action"] = action.name
    arm["trazo_jiggle_limits"] = "Aproximacion ligera; no es aprobacion anatomica ni simulacion de cuerpos deformables."
    # save derived blend (input file untouched)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    # glTF with animation; keep the static skin and shape keys too
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in bpy.data.objects:
        if o.type in ("MESH", "ARMATURE"): o.select_set(True)
    bpy.context.view_layer.objects.active = obj
    glb_error = None
    try:
        bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB", use_selection=True, export_apply=False,
                                  export_morph=True, export_morph_normal=True, export_animations=True,
                                  export_skins=True, export_cameras=False, export_lights=False)
    except Exception as ex: glb_error = repr(ex)
    # reopen derived and check persistence
    reopen = {}; reopen_error = None
    try:
        bpy.ops.wm.open_mainfile(filepath=str(out_blend)); arm2 = bpy.data.objects[ARM]; obj2 = bpy.data.objects[OBJ]; act2 = arm2.animation_data.action if arm2.animation_data else None
        reopen = {"shape_keys": len(obj2.data.shape_keys.key_blocks), "bones": len(arm2.data.bones), "new_bones_present": all(arm2.data.bones.get(n) is not None for n in BONES if not BONES[n]["existing"]), "action": act2.name if act2 else None, "action_frame_range": [float(act2.frame_range[0]), float(act2.frame_range[1])] if act2 else None, "fps": bpy.context.scene.render.fps, "armature_custom_properties": {k: arm2[k] for k in arm2.keys() if k.startswith("trazo_jiggle_")}}
        arm2.animation_data.action = None
        for name in BONES:
            if name in arm2.pose.bones: arm2.pose.bones[name].location = (0.0, 0.0, 0.0)
    except Exception as ex: reopen_error = repr(ex)
    # import exported GLB in a clean scene just to record what survived
    glb_info = {}
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(out_glb))
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]; arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        glb_info = {"ok": True, "meshes": len(meshes), "armatures": len(arms), "shape_key_counts": [len(o.data.shape_keys.key_blocks) for o in meshes if o.data.shape_keys], "actions": [a.name for a in bpy.data.actions], "armature_bones": [len(a.data.bones) for a in arms]}
    except Exception as ex: glb_info = {"ok": False, "error": repr(ex)}
    t3_after = sha(t3)
    manifest = {"schema": "trazo.t3_rgb_v2.jiggle_rig/1", "generated_at_utc": now(), "label": a.label,
                "status": "CINEMATICA_SECUNDARIA_LIGERA_EXPERIMENTAL_NO_SOFT_BODY",
                "kind": "huesos de resorte horneados (osciladores amortiguados); NO es Soft Body fisico",
                "static_input": {"path": str(src.relative_to(ROOT)).replace("\\", "/"), "manifest": str(APPLY_MANIFEST.relative_to(ROOT)).replace("\\", "/"), "manifest_sha256": sha(APPLY_MANIFEST), "manifest_generated_at_utc": apply_manifest.get("generated_at_utc"), "sha256_before": sh_in, "sha256_after": sha(src), "unchanged": sh_in == sha(src) == static_expected, "state_sha256": state_expected, "state_current_sha256": state_current, "validation": "candidate.blend y state contra EDITOR_APPLY_STATE.json vigente; sin hash congelado"},
                "t3_source": {"status": "NO_APROBADO", "measurement_fit": False, "R1_R6_validated": False, "R7": "0/368233", "sha256_before": t3_before, "sha256_after": t3_after, "unchanged": t3_before == t3_after == T3_EXPECTED},
                "before": before, "after": {"shape_keys": before["shape_keys"], "bones": before["bones"] + len(NEW_BONES), "vertex_groups": before["vertex_groups"] + len(NEW_BONES)}, "weights": weights_meta,
                "animation": {"name": action_name, "kind": "Trazo_Rig_Jiggle_Osciladores_Amortiguados", "fps": FPS, "frame_start": 1, "frame_end": FRAMES, "drive_frames": DRIVE_FRAMES, "settle_frames": FRAMES - DRIVE_FRAMES, "root_motion": {"x_amplitude_m": AX, "z_amplitude_m": AZ, "frequency_hz": HZ}, "formula": "u'' + 2*zeta*w0*u' + w0^2*u = -drive*a_armature durante frames 1..48; despues drive=0 y decae amortiguado. integracion semi-implicita dt=1/(24*24)", "bones": pose_report, "substeps_per_frame": SUBSTEPS},
                "reopen": reopen, "reopen_error": reopen_error, "candidate": {"blend": {"path": str(out_blend.relative_to(ROOT)).replace("\\", "/"), "bytes": out_blend.stat().st_size, "sha256": sha(out_blend)}, "glb": {"path": str(out_glb.relative_to(ROOT)).replace("\\", "/"), "bytes": out_glb.stat().st_size, "sha256": sha(out_glb) if out_glb.exists() else None}, "glb_export_error": glb_error, "glb_reimport": glb_info},
                "limits": ["Cinemática secundaria ligera, no soft body físico ni validación anatómica.", "La acción de demostración mueve la armadura 18 mm lateral y 24 mm vertical a 1 Hz; no es una pose de producto ni validación de animación general.", "El candidato estático principal y la T3 fuente no se modifican.", "Los sliders de escala/forma siguen siendo estáticos; esta variante necesita reproductor/exportador de animación para usarse."]}
    manifest_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("JIGGLE_RIG_DONE", json.dumps({"status": manifest["status"], "weights": weights_meta, "poses": pose_report, "reopen": reopen, "reopen_error": reopen_error, "glb": glb_info, "static_unchanged": manifest["static_input"]["unchanged"], "t3_unchanged": manifest["t3_source"]["unchanged"], "manifest": str(manifest_p)}, ensure_ascii=True), flush=True)

if __name__ == "__main__":
    main()
