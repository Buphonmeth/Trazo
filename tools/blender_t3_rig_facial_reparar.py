#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repara los anclajes faciales T3 copiados del rig MPFB por defecto.

El rig de T3 conserva huesos faciales con las coordenadas del MPFB base
(z~0.70) aunque la malla ya está en la escala de T3 (z~1.5). Este script
resuelve los anclajes oficiales MPFB (cubos por rango de vértices, vértices y
medias) sobre la malla actual y recoloca los huesos de las ramas:
  - jaw -> special04 / tongue00 -> cadena de lengua
  - special05 (solo cola) -> eye.L/R + orbicularis03/04
No cambia malla, shape keys, UV, pesos, padres, roll ni número de huesos.

Uso:
  blender -b <entrada.blend> --python tools/blender_t3_rig_facial_reparar.py -- \
      --out <salida.blend> --manifest <manifiesto.json>

Requisitos: Blender 5.x; el snapshot tools/mpfb_face_rig_anchors.json contiene
los anclajes oficiales y los SHA de los ficheros MPFB de origen.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ANCHORS = Path(__file__).resolve().parent / "mpfb_face_rig_anchors.json"
OBJ = "Mujer_Base_MPFB"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _weights_digest(obj) -> str:
    h = hashlib.sha256()
    for v in obj.data.vertices:
        h.update(v.index.to_bytes(4, "little", signed=False))
        for g in v.groups:
            h.update(g.group.to_bytes(4, "little", signed=False))
            h.update(repr(float(g.weight)).encode("ascii"))
    return h.hexdigest()


def _eval_all(obj, masks):
    """Evalúa todos los vértices con el modificador Armature activo y sin MASK."""
    states = [bool(m.show_viewport) for m in masks]
    for m in masks:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    eo = obj.evaluated_get(dg)
    me = eo.to_mesh()
    n = len(me.vertices)
    import numpy as np
    arr = np.empty(n * 3, dtype=np.float64)
    me.vertices.foreach_get("co", arr)
    arr = arr.reshape(n, 3).copy()
    eo.to_mesh_clear()
    for m, state in zip(masks, states):
        m.show_viewport = state
    bpy.context.view_layer.update()
    return arr


def _anchor(spec, obj, arm, cubes):
    import numpy as np
    mw = arm.matrix_world.inverted() @ obj.matrix_world
    strategy = spec["strategy"]
    if strategy == "CUBE":
        name = spec["cube_name"]
        if name not in cubes:
            raise ValueError("CUBO_MPFB_DESCONOCIDO:" + name)
        idx = []
        for pair in cubes[name]:
            idx.extend(range(int(pair[0]), int(pair[1]) + 1))
        if not idx:
            raise ValueError("CUBO_VACIO:" + name)
        pts = [mw @ obj.data.vertices[i].co for i in idx]
        return sum(pts, Vector((0.0, 0.0, 0.0))) / float(len(pts))
    if strategy == "VERTEX":
        return mw @ obj.data.vertices[int(spec["vertex_index"])].co
    if strategy == "MEAN":
        ids = [int(i) for i in spec["vertex_indices"]]
        pts = [mw @ obj.data.vertices[i].co for i in ids]
        return sum(pts, Vector((0.0, 0.0, 0.0))) / float(len(pts))
    raise ValueError("ESTRATEGIA_MPFB_DESCONOCIDA:" + str(strategy))


def repair_facial_rig(obj=None, arm=None, anchors_path=None):
    """Recoloca los anclajes faciales MPFB en la malla actual.

    Devuelve un resumen JSON-serializable. Falla con SystemExit si la malla en
    reposo cambia, si los pesos cambian o si el resultado vuelve a invertir
    barbilla/cuello.
    """
    import numpy as np

    if obj is None:
        obj = bpy.data.objects[OBJ]
    if arm is None:
        arm = next((m.object for m in obj.modifiers
                    if m.type == "ARMATURE" and m.object is not None), None)
        if arm is None:
            arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    if obj is None or arm is None or obj.type != "MESH" or arm.type != "ARMATURE":
        raise SystemExit("RIG_FACIAL_OBJETOS_MISSING")

    data = json.loads(Path(anchors_path or ANCHORS).read_text(encoding="utf-8"))
    targets = data["targets"]
    cubes = data["joint_cubes"]
    names = set(b.name for b in arm.data.bones)
    missing = [bn for bn in targets if bn not in names]
    if missing:
        raise SystemExit("RIG_FACIAL_HUESOS_FALTAN:" + ",".join(missing))

    mask_states = {m.name: bool(m.show_viewport) for m in obj.modifiers if m.type == "MASK"}
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    verts_before = _eval_all(obj, masks)
    weights_before = _weights_digest(obj)
    raw_before = np.array([tuple(v.co) for v in obj.data.vertices], dtype=np.float64)
    counts_before = {
        "verts": len(obj.data.vertices),
        "polys": len(obj.data.polygons),
        "shape_keys": len(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else 0,
        "bones": len(arm.data.bones),
        "vertex_groups": len(obj.vertex_groups),
    }
    parents_before = {bn: (arm.data.bones[bn].parent.name if arm.data.bones[bn].parent else None)
                      for bn in targets}
    coords_before = {bn: {"head": list(arm.data.bones[bn].head_local),
                          "tail": list(arm.data.bones[bn].tail_local)} for bn in targets}

    # Resolver los destinos antes de entrar en modo edición.
    desired = {}
    for bn, spec in targets.items():
        fields = spec.get("fields", "both")
        entry = {}
        if fields != "tail_only":
            entry["head"] = _anchor(spec["head"], obj, arm, cubes)
        if fields != "head_only":
            entry["tail"] = _anchor(spec["tail"], obj, arm, cubes)
        desired[bn] = entry

    # Chequeos semánticos de los anclajes antes de editar.
    jaw_tail = desired["jaw"]["tail"]
    neck_z = float(arm.data.bones["neck01"].head_local.z)
    if not (jaw_tail.z > neck_z + 0.005):
        raise SystemExit("RIG_FACIAL_BARBILLA_NO_ENCIMA_CUELLO:%.6f:%.6f" % (jaw_tail.z, neck_z))
    for bn, entry in desired.items():
        for field, v in entry.items():
            if not (1.30 <= v.z <= 1.70 and -0.23 <= v.y <= 0.10 and -0.23 <= v.x <= 0.23):
                raise SystemExit("RIG_FACIAL_ANCLAJE_FUERA_CARA:%s.%s:%.6f:%.6f:%.6f" % (bn, field, v.x, v.y, v.z))
        if "head" in entry and "tail" in entry and (entry["head"] - entry["tail"]).length < 0.005:
            raise SystemExit("RIG_FACIAL_HUESO_DEGENERADO:" + bn)

    # Verificar relaciones oficiales que deben cumplirse tras reparar.
    rel = {
        "special04.head==jaw.tail": (desired["special04"]["head"] - jaw_tail).length,
        "tongue00.head==jaw.tail": (desired["tongue00"]["head"] - jaw_tail).length,
        "eye.L.head==special05.L.tail": (desired["eye.L"]["head"] - desired["special05.L"]["tail"]).length,
        "eye.R.head==special05.R.tail": (desired["eye.R"]["head"] - desired["special05.R"]["tail"]).length,
    }
    for k, d in rel.items():
        if d > 1e-6:
            raise SystemExit("RIG_FACIAL_RELACION_NO_CUMPLE:%s:%.9f" % (k, d))

    changed = []
    skipped = []
    prior_active = bpy.context.view_layer.objects.active
    prior_mode = bpy.context.mode
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    # Bone no expone roll en Blender 5.3; EditBone sí. Leerlo aquí y
    # reaplicarlo tras cambiar head/tail conserva los ejes locales.
    roll_before = {bn: float(eb[bn].roll) for bn in targets}
    for bn, entry in desired.items():
        b = eb[bn]
        for field, target in entry.items():
            cur = getattr(b, field)
            if (cur - target).length <= 1e-7:
                continue
            old = list(cur)
            setattr(b, field, target)
            changed.append({"bone": bn, "field": field,
                            "old": [round(float(x), 9) for x in old],
                            "new": [round(float(x), 9) for x in target]})
        # Conservar el roll explícitamente: cambiar head/tail no debe alterar
        # los ejes locales de los controles faciales.
        b.roll = roll_before[bn]
    bpy.ops.object.mode_set(mode="OBJECT")
    # Verificar el roll reabriendo el modo edición, antes de restaurar el
    # objeto activo del llamador.
    bpy.ops.object.mode_set(mode="EDIT")
    roll_after = {bn: float(arm.data.edit_bones[bn].roll) for bn in targets}
    bpy.ops.object.mode_set(mode="OBJECT")
    # Devolver la selección/objeto activo, sin cambiar el estado del rig.
    try:
        arm.select_set(False)
        if prior_active is not None and prior_active.name in bpy.context.view_layer.objects:
            prior_active.select_set(True)
            bpy.context.view_layer.objects.active = prior_active
        if prior_mode != "OBJECT":
            bpy.ops.object.mode_set(mode=prior_mode)
    except Exception:
        pass

    # Recalcular la evaluación con el rig ya reparado.
    verts_after = _eval_all(obj, masks)
    max_delta_mm = float(np.linalg.norm(verts_after - verts_before, axis=1).max() * 1000.0)
    raw_after = np.array([tuple(v.co) for v in obj.data.vertices], dtype=np.float64)
    raw_delta_mm = float(np.linalg.norm(raw_after - raw_before, axis=1).max() * 1000.0)
    weights_after = _weights_digest(obj)
    counts_after = {
        "verts": len(obj.data.vertices),
        "polys": len(obj.data.polygons),
        "shape_keys": len(obj.data.shape_keys.key_blocks) if obj.data.shape_keys else 0,
        "bones": len(arm.data.bones),
        "vertex_groups": len(obj.vertex_groups),
    }
    parents_after = {bn: (arm.data.bones[bn].parent.name if arm.data.bones[bn].parent else None) for bn in targets}
    coords_after = {bn: {"head": list(arm.data.bones[bn].head_local),
                         "tail": list(arm.data.bones[bn].tail_local)} for bn in targets}

    if max_delta_mm > 0.001:
        raise SystemExit("RIG_FACIAL_CAMBIA_REPOSO_EVALUADO:%.9f" % max_delta_mm)
    if counts_after != counts_before:
        raise SystemExit("RIG_FACIAL_CAMBIA_ESTRUCTURA")
    if parents_after != parents_before or roll_after != roll_before:
        raise SystemExit("RIG_FACIAL_CAMBIA_PADRES_O_ROLL")
    if weights_after != weights_before:
        raise SystemExit("RIG_FACIAL_CAMBIA_PESOS")
    if not (float(arm.data.bones["jaw"].tail_local.z) > float(arm.data.bones["neck01"].head_local.z) + 0.005):
        raise SystemExit("RIG_FACIAL_BARBILLA_FINAL_INVERTIDA")

    return {
        "schema": "trazo.t3_rig_facial_reparar/1",
        "status": "RIG_FACIAL_REPARADO" if changed else "RIG_FACIAL_YA_CORRECTO",
        "source_snapshot": {"path": str(Path(anchors_path or ANCHORS).relative_to(ROOT)).replace("\\", "/") if Path(anchors_path or ANCHORS).is_relative_to(ROOT) else str(anchors_path or ANCHORS),
                            "sha256": sha(Path(anchors_path or ANCHORS))},
        "source_rig": {
            "rig_default_json_sha256": data["source"]["rig_default_json_sha256"],
            "basemesh_vertex_groups_json_sha256": data["source"]["basemesh_vertex_groups_json_sha256"],
        },
        "obj": obj.name, "armature": arm.name,
        "targets": sorted(targets),
        "changed_fields": changed, "changed_count": len(changed),
        "already_ok": len(changed) == 0,
        "rest_evaluated_max_delta_mm": max_delta_mm,
        "raw_mesh_max_delta_mm": raw_delta_mm,
        "weights_unchanged": weights_after == weights_before,
        "weights_sha256_before": weights_before, "weights_sha256_after": weights_after,
        "structure_before": counts_before, "structure_after": counts_after,
        "parents_unchanged": parents_after == parents_before,
        "roll_unchanged": roll_after == roll_before,
        "coords_before": {bn: {k: [round(float(x), 9) for x in v] for k, v in fields.items()}
                          for bn, fields in coords_before.items()},
        "coords_after": {bn: {k: [round(float(x), 9) for x in v] for k, v in fields.items()}
                         for bn, fields in coords_after.items()},
        "anchor_relations_max_error_m": max(rel.values()),
        "jaw_tail_minus_neck_head_z_m": float(arm.data.bones["jaw"].tail_local.z) - float(arm.data.bones["neck01"].head_local.z),
        "mask_states_restored": {m.name: bool(m.show_viewport) for m in masks} == mask_states,
    }


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--anchors", default=str(ANCHORS))
    a = ap.parse_args(raw)
    src = Path(bpy.data.filepath).resolve()
    src_sha0 = sha(src)
    obj = bpy.data.objects.get(OBJ)
    arm = None
    if obj is not None:
        arm = next((m.object for m in obj.modifiers if m.type == "ARMATURE" and m.object is not None), None)
    if arm is None:
        arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    result = repair_facial_rig(obj, arm, a.anchors)
    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    # Evitar sobrescribir la fuente por accidente.
    if out == src:
        raise SystemExit("RIG_FACIAL_OUT_IGUAL_A_FUENTE")
    bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=True)
    src_sha1 = sha(src)
    manifest = {
        "schema": "trazo.t3_rig_facial_reparar_manifest/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_blend": str(src), "source_sha256": src_sha0, "source_unchanged": src_sha0 == src_sha1,
        "out_blend": str(out), "out_sha256": sha(out), "out_bytes": out.stat().st_size,
        "result": result,
    }
    mp = Path(a.manifest)
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("T3_RIG_FACIAL_OK", json.dumps({"out": str(out), "changed": result["changed_count"],
          "already_ok": result["already_ok"], "rest_mm": result["rest_evaluated_max_delta_mm"],
          "jaw_tail_minus_neck_z_m": result["jaw_tail_minus_neck_head_z_m"],
          "manifest_sha256": sha(mp)}, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    main()
