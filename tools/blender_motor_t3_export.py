#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exporta el T3 a un binario para el motor en C de la app (solo lectura del blend).

Uso:
  blender -b <candidato.blend> --python tools/blender_motor_t3_export.py -- \
      --out assets/models/motor/t3_modelo_motor_v1.bin \
      --manifest assets/models/motor/T3_MODELO_MOTOR_V1.json

Incluye: malla (Basis, triángulos), 92 shape keys (deltas y valores actuales),
163 huesos (matrices de deformación de la pose guardada), pesos de piel (máximo 8
influencias por vértice), máscara del modificador Hide helpers (grupo body),
cámara ortográfica de la órbita 0, referencias evaluadas por Blender (estado actual
y con una dosis conocida de un shape key) y px/py de la anotación angle_000.
El motor de medición se ejecuta en C; este script solo prepara y verifica los datos.
"""
from __future__ import annotations
import argparse, hashlib, json, math, struct, sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
MAGIC = b"TRZ3MOT1"
HDR_FMT = "<8sIIIIIIIIf3f3f3ffIIII16f"
HDR_SIZE = struct.calcsize(HDR_FMT)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def eval_masked(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    oe = obj.evaluated_get(dg)
    em = oe.to_mesh()
    n = len(em.vertices)
    co = np.empty(n * 3, np.float64)
    em.vertices.foreach_get("co", co)
    co = co.reshape(n, 3)
    mw = np.array(obj.matrix_world, dtype=np.float64)
    world = co @ mw[:3, :3].T + mw[:3, 3]
    oe.to_mesh_clear()
    return world


def lbs(p, skin_idx, skin_w, bone_mats, normalize):
    n = len(p)
    ph = np.concatenate([p, np.ones((n, 1), np.float64)], axis=1)
    acc = np.zeros((n, 3), np.float64)
    wsum = np.zeros(n, np.float64)
    for j in range(skin_idx.shape[1]):
        idx = skin_idx[:, j]
        w = skin_w[:, j].astype(np.float64)
        M = bone_mats[idx]
        q = np.einsum("nij,nj->ni", M, ph)[:, :3]
        acc += w[:, None] * q
        wsum += w
    out = p.copy()
    m = wsum > 1e-9
    out[m] = (acc[m] / wsum[m, None]) if normalize else acc[m]
    return out, wsum


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", default=str(ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"))
    ap.add_argument("--obj", default="Mujer_Base_MPFB")
    ap.add_argument("--out", default=str(ROOT / "assets/models/motor/t3_modelo_motor_v1.bin"))
    ap.add_argument("--manifest", default=str(ROOT / "assets/models/motor/T3_MODELO_MOTOR_V1.json"))
    ap.add_argument("--dose-key", default="measure-thigh-circ-incr")
    ap.add_argument("--dose-add", type=float, default=0.25)
    ap.add_argument("--angle", type=int, default=0)
    a = ap.parse_args(raw)
    blend = str(Path(a.blend).resolve())
    if not bpy.data.filepath or Path(bpy.data.filepath).resolve() != Path(blend):
        bpy.ops.wm.open_mainfile(filepath=blend)
    obj = bpy.data.objects[a.obj]
    arm = None
    for m in obj.modifiers:
        if m.type == "ARMATURE" and m.object is not None:
            arm = m.object
            break
    if arm is None:
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    mesh = obj.data
    skim = mesh.shape_keys
    kbs = skim.key_blocks
    n_verts = len(mesh.vertices)
    n_keys = len(kbs)
    assert kbs[0].name == "Basis"
    n_bones = len(arm.data.bones)
    n_tris = sum(len(p.vertices) - 2 for p in mesh.polygons)

    rest = np.empty(n_verts * 3, np.float32)
    kbs[0].data.foreach_get("co", rest)
    rest = rest.reshape(n_verts, 3).astype(np.float64)
    deltas = np.zeros((n_keys, n_verts, 3), np.float32)
    for k in range(1, n_keys):
        buf = np.empty(n_verts * 3, np.float32)
        kbs[k].data.foreach_get("co", buf)
        deltas[k] = (buf.reshape(n_verts, 3).astype(np.float64) - rest).astype(np.float32)
    cur_values = np.array([kb.value for kb in kbs], np.float32)
    key_names = np.zeros((n_keys, 64), np.uint8)
    for i, kb in enumerate(kbs):
        b = kb.name.encode("utf-8")[:63]
        key_names[i, :len(b)] = np.frombuffer(b, np.uint8)

    mesh.calc_loop_triangles()
    tris = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("vertices", tris)
    tris = tris.reshape(-1, 3)
    assert len(tris) == n_tris

    # máscara del modificador Hide helpers: vértices del grupo "body"
    body = obj.vertex_groups["body"].index
    keep = np.zeros(n_verts, np.uint8)
    for v in mesh.vertices:
        if any(g.group == body for g in v.groups):
            keep[v.index] = 1
    n_kept = int(keep.sum())
    kept_idx = np.nonzero(keep > 0)[0]

    # huesos y matrices de deformación de la pose guardada
    bone_names = [b.name for b in arm.data.bones]
    bmap = {n: i for i, n in enumerate(bone_names)}
    arm_mw = np.array(arm.matrix_world, dtype=np.float64)
    arm_inv = np.linalg.inv(arm_mw)
    bone_mats = np.zeros((n_bones, 4, 4), np.float64)
    for i, b in enumerate(arm.data.bones):
        pb = arm.pose.bones[b.name]
        bone_mats[i] = arm_mw @ np.array(pb.matrix, dtype=np.float64) @ np.linalg.inv(np.array(b.matrix_local, dtype=np.float64)) @ arm_inv

    # Esqueleto para estimar pose y cámara en C: padre de cada hueso, cabeza
    # de reposo y las 15 articulaciones manuales (PH_* de la app, L = imagen-izq).
    bone_parent = np.array([bmap[b.parent.name] if b.parent is not None else -1
                            for b in arm.data.bones], np.int32)
    bone_rest_head = np.array([arm_mw[:3, :3] @ np.array(b.head_local, dtype=np.float64) + arm_mw[:3, 3]
                               for b in arm.data.bones], np.float32)
    joint_defs = [
        ("head", "head", "tail"), ("chin", "jaw", "tail"), ("neck", "neck01", "head"),
        ("sh_l", "upperarm01.R", "head"), ("sh_r", "upperarm01.L", "head"),
        ("el_l", "lowerarm01.R", "head"), ("el_r", "lowerarm01.L", "head"),
        ("wr_l", "wrist.R", "head"), ("wr_r", "wrist.L", "head"),
        ("hip_l", "upperleg01.R", "head"), ("hip_r", "upperleg01.L", "head"),
        ("kn_l", "lowerleg01.R", "head"), ("kn_r", "lowerleg01.L", "head"),
        ("ank_l", "foot.R", "head"), ("ank_r", "foot.L", "head"),
    ]
    joint_rest = np.zeros((15, 3), np.float32)
    joint_bone = np.zeros(15, np.uint16)
    for i, (_, bn, end) in enumerate(joint_defs):
        b = arm.data.bones[bn]
        joint_rest[i] = arm_mw[:3, :3] @ np.array(b.tail_local if end == "tail" else b.head_local, dtype=np.float64) + arm_mw[:3, 3]
        joint_bone[i] = bmap[bn]
    # Guard duro de semántica: el indice 1 es la barbilla (cola de jaw) y el 2
    # el cuello (cabeza de neck01). Si el rig vuelve a copiar los anclajes MPFB
    # antiguos, la barbilla queda por debajo del cuello y debe fallar la
    # exportacion en vez de alimentar el solver con una anatomia invertida.
    chin_z = float(joint_rest[1, 2])
    neck_z = float(joint_rest[2, 2])
    head_z = float(joint_rest[0, 2])
    jaw = arm.data.bones["jaw"]
    jaw_head_w = arm_mw[:3, :3] @ np.array(jaw.head_local, dtype=np.float64) + arm_mw[:3, 3]
    jaw_tail_w = arm_mw[:3, :3] @ np.array(jaw.tail_local, dtype=np.float64) + arm_mw[:3, 3]
    joint_validation = {
        "head_z_m": head_z, "chin_z_m": chin_z, "neck_z_m": neck_z,
        "chin_minus_neck_z_m": chin_z - neck_z,
        "head_minus_chin_z_m": head_z - chin_z,
        "jaw_head_z_m": float(jaw_head_w[2]),
        "jaw_tail_z_m": float(jaw_tail_w[2]),
    }
    if not (joint_validation["head_z_m"] > chin_z > neck_z + 0.005):
        raise SystemExit("T3_JOINT_BARBILLA_CUELLO_INVALIDO:" + json.dumps(joint_validation, ensure_ascii=True))
    if not (joint_validation["jaw_head_z_m"] > joint_validation["jaw_tail_z_m"]):
        raise SystemExit("T3_JOINT_PIVOTE_MANDIBULA_INVALIDO:" + json.dumps(joint_validation, ensure_ascii=True))
    # Restricciones (target, parent observado; -1 = usar cabeza del hueso, hueso a rotar)
    constraints = [
        (5, 3, "upperarm01.R"), (7, 5, "lowerarm01.R"),
        (6, 4, "upperarm01.L"), (8, 6, "lowerarm01.L"),
        (11, 9, "upperleg01.R"), (13, 11, "lowerleg01.R"),
        (12, 10, "upperleg01.L"), (14, 12, "lowerleg01.L"),
        (0, 2, "neck01"), (1, -1, "jaw"),
    ]
    c_target = np.array([c[0] for c in constraints], np.uint16)
    c_parent = np.array([c[1] for c in constraints], np.int16)
    c_bone = np.array([bmap[c[2]] for c in constraints], np.uint16)

    # pesos de piel: grupos que son huesos, máximo 8 y orden descendente
    vg_names = [g.name for g in obj.vertex_groups]
    K = 8
    skin_idx = np.zeros((n_verts, K), np.uint16)
    skin_w = np.zeros((n_verts, K), np.float32)
    infl_max = 0
    for v in mesh.vertices:
        ws = []
        for g in v.groups:
            nm = vg_names[g.group]
            if nm in bmap and g.weight > 0.0:
                ws.append((g.weight, bmap[nm]))
        ws.sort(reverse=True)
        infl_max = max(infl_max, len(ws))
        for j, (w, bi) in enumerate(ws[:K]):
            skin_idx[v.index, j] = bi
            skin_w[v.index, j] = w
    mesh_mw = np.array(obj.matrix_world, np.float64)

    # evaluación actual y con dosis conocida (verdad de Blender)
    p_local = rest + np.einsum("k,knc->nc", cur_values.astype(np.float64), deltas.astype(np.float64))
    p_world = p_local @ mesh_mw[:3, :3].T + mesh_mw[:3, 3]
    q_raw, wsum = lbs(p_world, skin_idx, skin_w, bone_mats, False)
    q_norm, _ = lbs(p_world, skin_idx, skin_w, bone_mats, True)
    ref_actual = eval_masked(obj)
    assert len(ref_actual) == n_kept
    err_raw_masked = float(np.abs(q_raw[kept_idx] - ref_actual).max())
    err_norm_masked = float(np.abs(q_norm[kept_idx] - ref_actual).max())
    # orden de la máscara: los vértices evaluados deben ser los kept en orden ascendente
    order_err = float(np.abs(q_norm[kept_idx] - ref_actual).max())
    use_norm = err_norm_masked <= err_raw_masked
    err_eval = min(err_raw_masked, err_norm_masked)

    # dosis: elegir un shape key con efecto medible
    dose_key = -1
    dose_new = 0.0
    ref_dose = None
    preferred = []
    if a.dose_key in kbs:
        preferred.append(next((i for i, kb in enumerate(kbs) if kb.name == a.dose_key), -1))
        preferred = [i for i in preferred if i >= 0]
    for i, kb in enumerate(kbs):
        if i == 0:
            continue
        if any(s in kb.name for s in ("measure-", "thigh", "calf", "waist", "hip", "breast")):
            if i not in preferred:
                preferred.append(i)
    for i in preferred:
        kb = kbs[i]
        old = kb.value
        cand = old + a.dose_add
        if cand > 1.0:
            cand = old - a.dose_add
        if cand < 0.0:
            continue
        kb.value = cand
        stuck = abs(kb.value - cand) < 1e-6
        try:
            test = eval_masked(obj)
            disp = float(np.abs(test - ref_actual).max())
        except Exception:
            test = None; disp = 0.0
        kb.value = old
        bpy.context.view_layer.update()
        if disp > 1e-4 and stuck:
            dose_key = i; dose_new = float(cand); break
    if dose_key < 0:
        raise SystemExit("NO_DOSE_KEY_WITH_EFFECT")
    kb = kbs[dose_key]
    old = kb.value
    kb.value = dose_new
    ref_dose = eval_masked(obj)
    kb.value = old
    bpy.context.view_layer.update()
    cur_after_restore = eval_masked(obj)
    restore_err = float(np.abs(cur_after_restore - ref_actual).max())
    dose_disp = float(np.abs(ref_dose - ref_actual).max())

    # cámara de la órbita 0 (la de las anotaciones angle_000)
    cam = bpy.data.objects.get("Camara")
    ortho = float(cam.data.ortho_scale) if cam is not None else 1.9605164527893066
    W, H = 900, 1200
    px_per_m = float(max(W, H)) / ortho
    cam_pos = np.array([0.0, -5.092, 0.779], np.float64)
    cam_right = np.array([1.0, 0.0, 0.0], np.float64)
    cam_up = np.array([0.0, 0.0, 1.0], np.float64)
    if a.angle != 0:
        raise SystemExit("ONLY_ANGLE_0_FOR_FIRST_PIECE")
    # Referencia de proyección de Blender sobre la malla evaluada ACTUAL.
    # (La anotación angle_000 es de un candidato anterior; no se usa como verdad.)
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    rad = math.radians(a.angle)
    cam.location = Vector((5.092 * math.sin(rad), -5.092 * math.cos(rad), 0.779))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.779)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    ref_px = np.empty((n_kept, 2), np.float64)
    for i, p in enumerate(ref_actual):
        q = world_to_camera_view(scene, cam, Vector((float(p[0]), float(p[1]), float(p[2]))))
        ref_px[i] = (float(q.x) * W, (1.0 - float(q.y)) * H)
    rel = ref_actual - cam_pos
    px = W * 0.5 + (rel @ cam_right) * px_per_m
    py = H * 0.5 - (rel @ cam_up) * px_per_m
    err_px = float(np.abs(np.stack([px, py], 1) - ref_px).max())

    # esquema de piel elegido
    if use_norm:
        sw = skin_w.copy()
        ssum = sw.sum(axis=1, keepdims=True)
        sw = np.where(ssum > 1e-9, sw / np.maximum(ssum, 1e-9), sw)
        skin_w_out = sw.astype(np.float32)
        flags = 1
    else:
        skin_w_out = skin_w
        flags = 0

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    hdr = struct.pack(
        HDR_FMT, MAGIC, 2, n_verts, n_tris, n_keys, n_bones, n_kept, n_kept,
        int(dose_key), float(dose_new), *[float(x) for x in cam_pos], *[float(x) for x in cam_right],
        *[float(x) for x in cam_up], float(px_per_m), W, H, K, flags,
        *[float(x) for x in mesh_mw.reshape(-1)])
    assert len(hdr) == HDR_SIZE
    with out.open("wb") as f:
        f.write(hdr)
        np.ascontiguousarray(rest, np.float32).tofile(f)
        np.ascontiguousarray(tris, np.int32).tofile(f)
        np.ascontiguousarray(deltas, np.float32).tofile(f)
        np.ascontiguousarray(cur_values, np.float32).tofile(f)
        key_names.tofile(f)
        np.ascontiguousarray(mesh_mw, np.float32).reshape(-1).tofile(f)
        np.ascontiguousarray(bone_mats, np.float32).reshape(-1).tofile(f)
        np.ascontiguousarray(skin_idx, np.uint16).tofile(f)
        np.ascontiguousarray(skin_w_out, np.float32).tofile(f)
        keep.tofile(f)
        np.ascontiguousarray(ref_actual, np.float32).tofile(f)
        np.ascontiguousarray(ref_dose, np.float32).tofile(f)
        np.ascontiguousarray(ref_px, np.float32).tofile(f)
        # v2: esqueleto y definiciones para pose/cámara
        np.ascontiguousarray(bone_parent, np.int32).tofile(f)
        np.ascontiguousarray(bone_rest_head, np.float32).tofile(f)
        np.ascontiguousarray(joint_rest, np.float32).tofile(f)
        np.ascontiguousarray(joint_bone, np.uint16).tofile(f)
        np.ascontiguousarray(c_target, np.uint16).tofile(f)
        np.ascontiguousarray(c_parent, np.int16).tofile(f)
        np.ascontiguousarray(c_bone, np.uint16).tofile(f)

    manifest = {
        "schema": "trazo.motor_t3_modelo/1", "version": 1,
        "blend": blend, "blend_sha256": sha(blend), "exporter": "tools/blender_motor_t3_export.py",
        "exporter_sha256": sha(Path(__file__)),
        "bin": str(out.relative_to(ROOT)).replace("\\", "/"), "bin_sha256": sha(out), "bin_bytes": out.stat().st_size,
        "counts": {"verts": n_verts, "tris": n_tris, "shape_keys": n_keys, "bones": n_bones,
                   "kept_body": n_kept, "max_bone_influences": infl_max, "skin_k": K},
        "mask": {"modifier": "Hide helpers", "vertex_group": "body", "kept": n_kept},
        "skin": {"normalized_in_blender_order": bool(use_norm), "flags": flags,
                 "err_raw_m": err_raw_masked, "err_norm_m": err_norm_masked, "err_eval_m": err_eval},
        "dose": {"key_index": int(dose_key), "key_name": kbs[dose_key].name, "old_value": float(old),
                 "new_value": float(dose_new), "max_displacement_m": dose_disp},
        "camera": {"angle_deg": 0, "ortho_scale": ortho, "width": W, "height": H, "px_per_m": px_per_m,
                   "position": cam_pos.tolist(), "right": cam_right.tolist(), "up": cam_up.tolist()},
        "errors": {"eval_actual_m": err_eval, "restore_m": restore_err, "projection_px": err_px, "mask_order_m": order_err},
        "pose": {"format_version": 2, "joints": 15, "constraints": [list(c) for c in constraints],
                 "joint_defs": [list(j) for j in joint_defs],
                 "joint_validation": joint_validation,
                 "convention": "PH_*_L = izquierda de la imagen; T3 .R aparece a la izquierda en vista frontal"},
        "limits": "Primera pieza: carga, shape keys, skinning y proyección en C. Sin cámara/pose estimada ni dosis desde retícula. La referencia px se recalcula con Blender sobre la malla evaluada actual; la anotación angle_000 es de un candidato anterior.",
        "uses_ai": False,
    }
    mp = Path(a.manifest); mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("MOTOR_T3_EXPORT_OK", json.dumps({"bin": str(out), "bytes": out.stat().st_size, "counts": manifest["counts"],
          "skin": manifest["skin"], "dose": manifest["dose"], "errors": manifest["errors"]}, ensure_ascii=True))


if __name__ == "__main__":
    main()
