#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Calibra una COPIA de la base T3 y añade morfos de reducción de pecho/brazos.

Uso:
  blender -b assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend \
    --python tools/trazo_calibrar_base_t3.py -- \
    --out assets/models/candidates/t3_calibracion_humana_v1/trazo_t3_calibracion_humana_v1.blend \
    --head-x 0.58 --head-y 0.75 --shoulder-drop 0.025 --body-scale 0.76

No sobrescribe el .blend de origen. Crea las shape keys:
  trazo_base_humano_real_v1 (valor 1.0)
  measure-chest-circ-decr (0.0)
  measure-upperarm-circ-decr (0.0)
  measure-forearm-circ-decr (0.0)
y exporta el .blend de salida. El .bin se re-exporta después con
tools/blender_motor_t3_export.py usando --blend <salida>.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
BODY_BONES = [
    "spine01", "spine02", "spine03", "spine04", "spine05",
    "upperarm01.L", "upperarm01.R", "lowerarm01.L", "lowerarm01.R",
    "upperleg01.L", "upperleg01.R", "lowerleg01.L", "lowerleg01.R",
]
CHEST_BONES = ["spine01", "spine02", "spine03"]
UPPERARM_BONES = ["upperarm01.L", "upperarm01.R", "upperarm02.L", "upperarm02.R"]
FOREARM_BONES = ["lowerarm01.L", "lowerarm01.R", "lowerarm02.L", "lowerarm02.R"]


def parse_args():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    ap.add_argument("--obj", default="Mujer_Base_MPFB")
    ap.add_argument("--arm", default="")
    ap.add_argument("--head-x", type=float, default=0.58)
    ap.add_argument("--head-y", type=float, default=0.75)
    ap.add_argument("--shoulder-drop", type=float, default=0.025)
    ap.add_argument("--body-scale", type=float, default=0.76)
    ap.add_argument("--no-body-thin", action="store_true")
    ap.add_argument("--torso-vert", type=float, default=None,
                    help="valor de la clave existente torso-scale-vert-incr; si se omite, no se toca")
    ap.add_argument("--shrink", type=float, default=0.25)
    ap.add_argument("--chest-full", type=float, default=0.28)
    ap.add_argument("--chest-max", type=float, default=0.36)
    ap.add_argument("--arm-full", type=float, default=0.09)
    ap.add_argument("--arm-max", type=float, default=0.14)
    ap.add_argument("--forearm-full", type=float, default=0.08)
    ap.add_argument("--forearm-max", type=float, default=0.13)
    a = ap.parse_args(raw)
    a.out = str(Path(a.out).resolve())
    a.source = str(Path(a.source).resolve())
    return a


def smoothstep(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def find_armature(obj):
    for m in obj.modifiers:
        if m.type == "ARMATURE" and m.object is not None:
            return m.object
    return next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)


def bone_segments(arm, names):
    out = []
    if arm is None:
        return out
    mw = arm.matrix_world
    for name in names:
        b = arm.data.bones.get(name)
        if b is None:
            continue
        p0 = mw @ b.head_local
        p1 = mw @ b.tail_local
        out.append((name, p0, p1))
    return out


def closest_point_on_segment(p, a, b):
    ab = b - a
    l2 = ab.length_squared
    if l2 < 1e-14:
        return a, 0.0
    t = max(0.0, min(1.0, (p - a).dot(ab) / l2))
    return a + t * ab, t


def nearest_segment(p, segs):
    best = None
    for name, a, b in segs:
        c, _ = closest_point_on_segment(p, a, b)
        d = (p - c).length
        if best is None or d < best[0]:
            best = (d, c, name)
    return best


def eval_shape(obj, key_values):
    """Malla actual sin modificadores: Basis + suma(valor_k*(key_k - Basis))."""
    me = obj.data
    n = len(me.vertices)
    basis = np.empty(n * 3, dtype=np.float64)
    me.vertices.foreach_get("co", basis)
    basis = basis.reshape(n, 3)
    shape = basis.copy()
    kbs = me.shape_keys.key_blocks if me.shape_keys else []
    for k in range(1, len(kbs)):
        v = float(key_values.get(kbs[k].name, kbs[k].value))
        if abs(v) < 1e-12:
            continue
        arr = np.empty(n * 3, dtype=np.float64)
        kbs[k].data.foreach_get("co", arr)
        arr = arr.reshape(n, 3)
        shape += v * (arr - basis)
    mw = np.array(obj.matrix_world, dtype=np.float64)
    world = shape @ mw[:3, :3].T + mw[:3, 3]
    return basis, shape, world


def world_to_local(obj, world):
    mw_inv = np.array(obj.matrix_world.inverted(), dtype=np.float64)
    local = world @ mw_inv[:3, :3].T + mw_inv[:3, 3]
    return local


def audit_shape(name, world):
    zs = world[:, 2]
    z0, z1 = float(zs.min()), float(zs.max())
    h = z1 - z0
    print(f"=== AUDITORIA {name}: altura={h:.4f} m (z={z0:.4f}..{z1:.4f}) ===")
    for frac, label in [(0.94, "Cabeza"), (0.82, "Hombros"), (0.72, "Pecho"),
                        (0.60, "Cintura"), (0.50, "Cadera"), (0.35, "Muslo"), (0.18, "Pantorrilla")]:
        zt = z0 + frac * h
        band = world[np.abs(world[:, 2] - zt) < 0.015]
        if len(band):
            wx = float(band[:, 0].max() - band[:, 0].min())
            wy = float(band[:, 1].max() - band[:, 1].min())
            print(f"  {label:12s} z={zt:.3f}  ancho_X={wx:.4f}  prof_Y={wy:.4f}")


def calibrate_world(world, body_segs, args):
    """Aplica reducción corporal radial, caída de hombros y estrechamiento de cabeza."""
    out = world.copy()
    zs = world[:, 2]
    z0, z1 = float(zs.min()), float(zs.max())
    h = z1 - z0
    if h < 1e-6:
        return out, {"z0": z0, "h": h}
    rel = (zs - z0) / h
    # Centro de la cabeza (para no desplazar la cara al escalar Y).
    head_mask = rel > 0.90
    if np.any(head_mask):
        hx = float(world[head_mask, 0].mean())
        hy = float(world[head_mask, 1].mean())
    else:
        hx, hy = 0.0, float(world[:, 1].mean())

    for i in range(len(out)):
        p = Vector((float(world[i, 0]), float(world[i, 1]), float(world[i, 2])))
        rz = float(rel[i])
        np_ = p.copy()
        # 1) Adelgazamiento radial del cuerpo respecto al hueso más cercano.
        if not args.no_body_thin and body_segs:
            wb = smoothstep(0.04, 0.07, rz) * (1.0 - smoothstep(0.83, 0.86, rz))
            if wb > 0.0:
                nd = nearest_segment(p, body_segs)
                if nd is not None:
                    c = nd[1]
                    f = 1.0 - (1.0 - args.body_scale) * wb
                    np_ = c + (p - c) * f
        # 2) Caída de hombros/trapecio.
        if rz > 0.77 and rz < 0.85 and abs(float(world[i, 0])) > 0.07:
            tx = min(1.0, (abs(float(world[i, 0])) - 0.07) / 0.14)
            tz = 1.0 - abs(rz - 0.81) / 0.04
            if tz > 0.0:
                np_.z -= args.shoulder_drop * tx * tz
        # 3) Cabeza: ancho X y profundidad Y; altura Z intacta.
        if rz > 0.86:
            t = smoothstep(0.86, 0.92, rz)
            x, y = float(np_.x), float(np_.y)
            np_.x = hx + (x - hx) * (1.0 - (1.0 - args.head_x) * t)
            np_.y = hy + (y - hy) * (1.0 - (1.0 - args.head_y) * t)
        out[i, 0], out[i, 1], out[i, 2] = np_.x, np_.y, np_.z
    return out, {"z0": z0, "h": h, "head_x": hx, "head_y": hy}


def radial_shrink(world, segs, full_r, max_r, shrink, region_w=None):
    out = world.copy()
    if not segs:
        return out
    for i in range(len(out)):
        if region_w is not None and region_w[i] <= 0.0:
            continue
        p = Vector((float(world[i, 0]), float(world[i, 1]), float(world[i, 2])))
        nd = nearest_segment(p, segs)
        if nd is None:
            continue
        d, c, _ = nd
        if d >= max_r:
            continue
        if d <= full_r:
            w = 1.0
        else:
            w = (max_r - d) / max(1e-9, max_r - full_r)
        if region_w is not None:
            w *= float(region_w[i])
        if w <= 0.0:
            continue
        out[i] = np.array(list(p - (shrink * w) * (p - c)))
    return out


def remove_key(obj, name):
    sk = obj.data.shape_keys
    if sk and sk.key_blocks.get(name):
        sk.key_blocks.remove(sk.key_blocks[name])


def main():
    a = parse_args()
    src = Path(a.source)
    if bpy.data.filepath and Path(bpy.data.filepath).resolve() != src:
        bpy.ops.wm.open_mainfile(filepath=str(src))
    obj = bpy.data.objects.get(a.obj)
    if obj is None or obj.type != "MESH":
        raise RuntimeError(f"no se encontró la malla {a.obj}")
    arm = bpy.data.objects.get(a.arm) if a.arm else find_armature(obj)
    if arm is None:
        raise RuntimeError("no se encontró la armadura (modificador ARMATURE)")
    print(f"OBJETO={obj.name} ARMATURE={arm.name} VERTICES={len(obj.data.vertices)}")
    skeleton = [b.name for b in arm.data.bones]
    for need in ("spine01", "spine02", "spine03", "upperarm01.L", "upperarm01.R",
                 "lowerarm01.L", "lowerarm01.R"):
        if need not in skeleton:
            raise RuntimeError(f"falta el hueso esperado {need}")

    # Eliminar claves propias previas si se re-ejecuta sobre una copia.
    for nm in ("trazo_base_humano_real_v1", "measure-chest-circ-decr",
               "measure-upperarm-circ-decr", "measure-forearm-circ-decr"):
        remove_key(obj, nm)
    sk = obj.data.shape_keys
    if not sk:
        obj.shape_key_add(name="Basis", from_mix=False)
        sk = obj.data.shape_keys
    kbs = sk.key_blocks
    if kbs[0].name != "Basis":
        raise RuntimeError("la primera shape key no es Basis")

    # Valor opcional de la clave existente de proporción vertical del torso.
    if a.torso_vert is not None:
        if kbs.get("torso-scale-vert-incr") is None:
            print("AVISO: no existe torso-scale-vert-incr; no se cambia")
        else:
            kbs["torso-scale-vert-incr"].value = float(a.torso_vert)
            print("TORSO_VERT", a.torso_vert)

    values = {kbs[k].name: kbs[k].value for k in range(1, len(kbs))}
    basis_local, current_local, current_world = eval_shape(obj, values)
    audit_shape("T3_actual", current_world)

    body_segs = bone_segments(arm, BODY_BONES)
    chest_segs = bone_segments(arm, CHEST_BONES)
    arm_segs = bone_segments(arm, UPPERARM_BONES)
    fore_segs = bone_segments(arm, FOREARM_BONES)
    print(f"SEGMENTOS body={len(body_segs)} chest={len(chest_segs)} upperarm={len(arm_segs)} forearm={len(fore_segs)}")

    calibrated_world, meta = calibrate_world(current_world, body_segs, a)
    audit_shape("T3_calibrada", calibrated_world)

    # Base: delta = calibrada - actual.  La key se guarda como malla absoluta.
    local_cal = world_to_local(obj, calibrated_world)
    delta_base = local_cal - current_local
    base_data = basis_local + delta_base
    sk_base = obj.shape_key_add(name="trazo_base_humano_real_v1", from_mix=False)
    sk_base.data.foreach_set("co", base_data.reshape(-1).astype(np.float32))
    sk_base.value = 1.0

    # Nuevas claves de reducción: se calculan sobre la malla calibrada (base=1).
    zs = calibrated_world[:, 2]
    z0 = float(zs.min())
    h = max(1e-9, float(zs.max()) - z0)
    rz = (zs - z0) / h
    ax = np.abs(calibrated_world[:, 0])
    # Máscaras de región: evitan que las claves de torso/brazo afecten cabeza,
    # cuello, piernas o el tronco central desde los brazos.
    chest_region = (np.vectorize(smoothstep)(0.62, 0.66, rz)
                    * (1.0 - np.vectorize(smoothstep)(0.80, 0.84, rz))
                    * (1.0 - np.vectorize(smoothstep)(0.20, 0.28, ax)))
    upperarm_region = (np.vectorize(smoothstep)(0.58, 0.62, rz)
                       * (1.0 - np.vectorize(smoothstep)(0.80, 0.84, rz))
                       * np.vectorize(smoothstep)(0.14, 0.20, ax))
    forearm_region = (np.vectorize(smoothstep)(0.50, 0.54, rz)
                      * (1.0 - np.vectorize(smoothstep)(0.72, 0.76, rz))
                      * np.vectorize(smoothstep)(0.20, 0.26, ax))
    specs = [
        ("measure-chest-circ-decr", chest_segs, a.chest_full, a.chest_max, chest_region),
        ("measure-upperarm-circ-decr", arm_segs, a.arm_full, a.arm_max, upperarm_region),
        ("measure-forearm-circ-decr", fore_segs, a.forearm_full, a.forearm_max, forearm_region),
    ]
    for name, segs, full_r, max_r, region_w in specs:
        if not segs:
            print(f"AVISO: sin huesos para {name}; no se crea")
            continue
        shr_world = radial_shrink(calibrated_world, segs, full_r, max_r, a.shrink, region_w)
        local_shr = world_to_local(obj, shr_world)
        delta = local_shr - local_cal
        data = basis_local + delta
        key = obj.shape_key_add(name=name, from_mix=False)
        key.data.foreach_set("co", data.reshape(-1).astype(np.float32))
        key.value = 0.0
        # Diagnóstico de eficacia a valor 1.0.
        audit_shape(name + "_v1", shr_world)
        print(f"CLAVE {name} valor=0.0 segmentos={len(segs)} full={full_r} max={max_r}")

    # Auditoría final del conjunto con las claves nuevas en sus valores base.
    final_values = {k.name: k.value for k in obj.data.shape_keys.key_blocks if k.name != "Basis"}
    _, _, final_world = eval_shape(obj, final_values)
    audit_shape("T3_base_1.0_y_nuevas_0.0", final_world)

    out = Path(a.out)
    if out.resolve() == src:
        raise RuntimeError("--out no puede ser el mismo archivo que el .blend de origen")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=True)
    print("CALIBRACION_OK",
          {"out": str(out), "keys": len(obj.data.shape_keys.key_blocks),
           "body_scale": a.body_scale, "head_x": a.head_x, "head_y": a.head_y,
           "shoulder_drop": a.shoulder_drop, "torso_vert": a.torso_vert,
           "head_center_x": meta.get("head_x"), "head_center_y": meta.get("head_y")})


if __name__ == "__main__":
    main()
