#!/usr/bin/env python
"""Contrato de espacio de coordenadas para referencias anotadas vs malla 3D.

Uso:
  python tools/trazo_coordinate_contract.py audit
  python tools/trazo_coordinate_contract.py self-test

Reglas duras:
- vertices_xy / vertices_norm son una MESHA ANOTADA 2D de imagen. NO son una
  superficie 3D ni tienen posiciones por profundidad.
- Solo una fuente con coordenadas x,y,z verdaderas (p.ej. vertices_xyz de un
  objeto Blender) puede declararse 3D.
- Este contrato no inventa correspondencias ni deforma la malla. Deja registrado
  qué falta para adaptar T3 a las referencias existentes.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MESH_AGG = ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json"
OUTDIR = ROOT / "docs/references/reference_adaptation"
REGISTRY = OUTDIR / "REFERENCE_ADAPTATION_REGISTRY.json"
T3_PROBE = ROOT / "build/s01_t3_coords_probe.json"
PLAN_PATH = ROOT / "docs/references/WIREFRAME_MESH_PLAN.json"
GEOM_2D_KEYS = ("vertices_xy",)
GEOM_3D_KEYS = ("vertices_xyz", "positions_xyz", "vertices_3d")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_coordinate_arrays(arrays: dict) -> dict:
    """Clasifica arrays de geometría; no confunde xy con xyz."""
    has_xyz = any(k in arrays and getattr(arrays[k], "ndim", 0) == 2 and arrays[k].shape[1] == 3 for k in GEOM_3D_KEYS)
    has_xy = any(k in arrays and getattr(arrays[k], "ndim", 0) == 2 and arrays[k].shape[1] == 2 for k in GEOM_2D_KEYS)
    if has_xyz:
        kind, is3d = "MALLA_3D_POSICIONES_XYZ", True
    elif has_xy:
        kind, is3d = "MALLA_ANOTADA_2D_IMAGEN", False
    else:
        kind, is3d = "GEOMETRIA_NO_DECLARADA", False
    return {"kind": kind, "is_3d_surface": is3d, "has_true_depth_z": is3d, "has_vertices_xy": has_xy, "has_vertices_xyz": has_xyz}


def guard_requires_3d(arrays: dict) -> tuple[bool, str]:
    """Guardia que debe consultarse antes de tratar una fuente como objetivo 3D."""
    c = classify_coordinate_arrays(arrays)
    if not c["is_3d_surface"]:
        return False, f"RECHAZADO_COMO_3D: espacio={c['kind']}; solo hay vertices_xy/sin profundidad"
    return True, "ACEPTADO_COMO_3D_POSICIONES_XYZ"


def inspect_npz(path: Path) -> dict:
    with np.load(path, allow_pickle=False) as z:
        arrays = {k: z[k] for k in z.files}
    c = classify_coordinate_arrays(arrays)
    xy = arrays.get("vertices_xy")
    tris = arrays.get("triangles")
    ids_v = arrays.get("vertex_ids")
    return {
        **c,
        "vertices_xy_shape": list(xy.shape) if xy is not None else None,
        "vertices_xy_finite": bool(np.isfinite(xy).all()) if xy is not None else False,
        "triangles": int(len(tris)) if tris is not None else None,
        "vertex_ids": int(len(ids_v)) if ids_v is not None else None,
        "z_coordinate_field_present": bool(c["has_true_depth_z"]),
        "fields_present": sorted(z.files),
    }


def self_test() -> dict:
    good_xy = {"vertices_xy": np.zeros((3, 2), dtype=np.float32), "triangles": np.array([[0, 1, 2]])}
    good_xyz = {"vertices_xyz": np.zeros((3, 3), dtype=np.float32)}
    c_xy = classify_coordinate_arrays(good_xy)
    ok_xy, why_xy = guard_requires_3d(good_xy)
    ok_xyz, why_xyz = guard_requires_3d(good_xyz)
    ok_empty, why_empty = guard_requires_3d({})
    ok = (not c_xy["is_3d_surface"]) and (not ok_xy) and ok_xyz and (not ok_empty) and c_xy["kind"] == "MALLA_ANOTADA_2D_IMAGEN"
    return {"schema": "trazo.coordinate_contract_selftest/1", "date": datetime.now(timezone.utc).isoformat(timespec="seconds"), "cases": [{"name": "xy_only_rejected_as_3d", "pass": (not ok_xy), "reason": why_xy}, {"name": "xyz_accepted_as_3d", "pass": ok_xyz, "reason": why_xyz}, {"name": "empty_rejected", "pass": not ok_empty, "reason": why_empty}], "pass": bool(ok)}


def audit() -> dict:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    agg = json.loads(MESH_AGG.read_text(encoding="utf-8"))
    entries = agg.get("entries", [])
    refs = []
    for e in entries:
        npz_rel = e.get("npz")
        if not npz_rel:
            refs.append({"panel": e.get("label"), "error": "SIN_NPZ"}); continue
        npz_path = ROOT / npz_rel
        ins = inspect_npz(npz_path)
        ok3, why3 = guard_requires_3d({"vertices_xy": np.zeros((1, 2)), "vertices_xyz": np.zeros((1, 3))} if ins["has_vertices_xyz"] else {"vertices_xy": np.zeros((1, 2))})
        refs.append({
            "panel": e.get("label"), "id": npz_path.stem, "npz": npz_rel, "npz_sha256": sha256(npz_path),
            "annotations_csv": e.get("annotations_csv"),
            "coordinate_space": "IMAGE_2D_PIXEL", "geometry_kind": ins["kind"], "is_3d_surface": ins["is_3d_surface"], "z_coordinate_field_present": ins["z_coordinate_field_present"],
            "vertices": int(ins["vertices_xy_shape"][0]) if ins["vertices_xy_shape"] else None, "vertices_xy_finite": ins["vertices_xy_finite"], "triangles": ins["triangles"], "vertex_ids": ins["vertex_ids"],
            "can_be_3d_target": False, "can_be_2d_projection_constraint": True,
            "guard_as_3d": {"allowed": ok3, "reason": why3},
        })
    all_2d = bool(refs) and all(r.get("geometry_kind") == "MALLA_ANOTADA_2D_IMAGEN" and r.get("is_3d_surface") is False and r.get("vertices_xy_finite") for r in refs)
    total_v = sum(r.get("vertices") or 0 for r in refs)
    total_t = sum(r.get("triangles") or 0 for r in refs)
    probe = json.loads(T3_PROBE.read_text(encoding="utf-8"))
    t3_ok = bool(probe.get("z_present") and probe.get("all_finite") and probe.get("coordinate_system") == "OBJECT_LOCAL_3D")
    test = self_test()
    registry = {
        "schema": "trazo.reference_adaptation_registry/1", "generated_at": now,
        "authority": "docs/PROTOCOLO_COPIA_REFERENCIAS.md §65; docs/AGENTS",
        "status": "REFERENCIAS_ANOTADAS_2D_CONFIRMADAS / T3_3D_CONFIRMADA / ADAPTACION_NO_INICIADA_PENDIENTE_POSE_CAMARA_CORRESPONDENCIAS",
        "coordinate_spaces": {
            "reference_annotated_mesh": {"space": "IMAGE_2D_PIXEL", "fields": ["vertices_xy (u,v píxel)", "vertices_norm", "triangles", "edges", "vertex_ids/... CSV"], "depth_available": False, "is_3d_surface": False},
            "t3_target": {"space": "OBJECT_LOCAL_3D", "fields": ["mesh.vertices[].co x,y,z"], "depth_available": True, "is_3d_surface": True},
        },
        "protocol_rule": "Nunca llamar malla 3D a TrazoWireMesh: es malla triangulada 2D anotada de la silueta. Solo es objetivo 3D una fuente con x,y,z verdaderos. Adaptar exige espacio declarado, pose/cámara y correspondencias verificadas; no se supone que V00001 de un panel corresponda a un vértice de T3.",
        "reference_source": {"measurements": str(MESH_AGG.relative_to(ROOT)).replace("\\", "/"), "plan": str(PLAN_PATH.relative_to(ROOT)).replace("\\", "/"), "plan_version": agg.get("plan_version"), "plan_sha256": agg.get("plan_sha256"), "panel_count": agg.get("panel_count"), "valid_panels": agg.get("valid_panels")},
        "reference_summary": {"panels": len(refs), "all_annotated_2d": all_2d, "total_vertices_xy": total_v, "total_triangles": total_t, "any_3d_surface_reference": any(r.get("is_3d_surface") for r in refs), "source_truth": "NPZ original sin modificar; auditoría de sólo lectura"},
        "references": refs,
        "target_t3": {"probe_file": str(T3_PROBE.relative_to(ROOT)).replace("\\", "/"), **probe, "guard_as_3d": {"allowed": bool(t3_ok), "reason": "x,y,z finitos en OBJECT_LOCAL_3D" if t3_ok else "NO_VERIFICADO"}},
        "guard_selftest": test,
        "adaptation": {
            "status": "NO_INICIADA", "geometry_changed_this_pass": False,
            "prerequisites": {
                "pose_pairing": {"status": "PENDIENTE", "evidence": "Los 16 paneles son referencias externas en poses sedente/arrodillada/en cuclillas o de pie vestida; T3 de s01 está en pose de trabajo en reposo con brazos separados. Ningún panel proporcionado está emparejado en pose con T3."},
                "camera_and_scale": {"status": "PENDIENTE", "evidence": "vertices_xy son píxeles de imagen; no hay extrínsecos de cámara por vértice ni una transformación 3D verificada hacia el espacio de T3."},
                "correspondences_to_t3": {"status": "PENDIENTE", "evidence": "Los IDs V00001.. son por panel de la triangulación 2D; no son IDs anatómicos ni correspondencias con los vértices de T3."},
                "depth": {"status": "AUSENTE_EN_REFERENCIA", "evidence": "No existe campo z de los vértices de referencia."},
            },
            "next_concrete_action": "Emparejar pose y cámara de T3 con un panel (o registrar una pose objetivo autorizada); después generar correspondencias T3→referencia en imagen con IDs auditables y solo entonces optimizar la forma 3D contra su reproyección. Hasta entonces no se deforma T3 ni se afirma adaptación 3D lograda.",
            "not_allowed": ["Tratar vertices_xy como posiciones 3D", "Mapear V00001 de referencia a vértice T3 sin verificación", "Deformar T3 a ciegas por silueta o R6"],
        },
        "gates": {"measurement_fit": False, "r6_validated": False, "r7_applied": 0, "r7_total": 368233, "t8": "BLOQUEADO"},
    }
    OUTDIR.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")
    print("COORDINATE_CONTRACT_AUDIT", json.dumps({"panels": len(refs), "all_2d": all_2d, "total_vertices_xy": total_v, "total_triangles": total_t, "t3_3d": t3_ok, "selftest": test["pass"], "adaptation": registry["adaptation"]["status"], "registry": str(REGISTRY)}, ensure_ascii=False))
    return registry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["audit", "self-test"])
    a = ap.parse_args()
    if a.cmd == "self-test":
        r = self_test(); print(json.dumps(r, ensure_ascii=False)); return 0 if r["pass"] else 1
    r = audit(); return 0 if (r["reference_summary"]["all_annotated_2d"] and r["target_t3"]["guard_as_3d"]["allowed"] and r["guard_selftest"]["pass"]) else 1


if __name__ == "__main__":
    sys.exit(main())
