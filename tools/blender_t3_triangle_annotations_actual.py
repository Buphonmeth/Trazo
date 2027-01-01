#!/usr/bin/env python3
"""Anota la retícula real (vértices TV…, triángulos TT…, nodos y aristas) del
candidato T3 actual: cuerpo evaluado de 13.380 vértices / 26.756 triángulos.

Uso:
  blender --background <candidate.blend> --python tools/blender_t3_triangle_annotations_actual.py -- \
      [--out-dir docs/references/t3_triangle_annotations/actual_candidate] \
      [--render-dir docs/media/3d/candidates/t3_editor_state/orbit] \
      [--angles 0,45,90,135,180]

Solo lectura: no guarda ni modifica el blend. Produce NPZ, CSV de vértices y
triángulos, JSON con SHA del candidato, joints y overlays opcionales.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
W, H = 900, 1200
PX_PER_M = 612.0836161781306
CX, CY = 450.0, 600.0
CAM_Z = 0.779
CAM_R = 5.092
DEFAULT_ANGLES = "0,45,90,135,180"

JOINTS = {
    "head": ("head", "tail"),
    "chin": ("jaw", "tail"),
    "neck": ("neck01", "head"),
    "sh_l": ("upperarm01.R", "head"),
    "sh_r": ("upperarm01.L", "head"),
    "el_l": ("lowerarm01.R", "head"),
    "el_r": ("lowerarm01.L", "head"),
    "wr_l": ("wrist.R", "head"),
    "wr_r": ("wrist.L", "head"),
    "hip_l": ("upperleg01.R", "head"),
    "hip_r": ("upperleg01.L", "head"),
    "kn_l": ("lowerleg01.R", "head"),
    "kn_r": ("lowerleg01.L", "head"),
    "ank_l": ("foot.R", "head"),
    "ank_r": ("foot.L", "head"),
}
JOINT_ORDER = list(JOINTS.keys())


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def project(world: np.ndarray, ang: int):
    th = math.radians(ang)
    c, s = math.cos(th), math.sin(th)
    x, y, z = world[:, 0], world[:, 1], world[:, 2]
    px = CX + (x * c + y * s) * PX_PER_M
    py = CY - (z - CAM_Z) * PX_PER_M
    dep = CAM_R - (x * s - y * c)
    return px, py, dep, th


def cam_loc(ang: int):
    th = math.radians(ang)
    return np.array([CAM_R * math.sin(th), -CAM_R * math.cos(th), CAM_Z], dtype=np.float64)


def write_overlay(render: Path, out: Path, px, py, tris, front, inframe, nondeg):
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return None
    if not render.exists():
        return None
    im = Image.open(render).convert("RGB")
    dr = ImageDraw.Draw(im)
    sel = np.where(front & inframe & nondeg)[0]
    for ti in sel:
        a, b, c = (int(tris[ti, 0]), int(tris[ti, 1]), int(tris[ti, 2]))
        dr.line([(float(px[a]), float(py[a])), (float(px[b]), float(py[b])), (float(px[c]), float(py[c]))],
                fill=(0, 235, 255), width=1)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(ROOT / "docs/references/t3_triangle_annotations/actual_candidate"))
    ap.add_argument("--render-dir", default=str(ROOT / "docs/media/3d/candidates/t3_editor_state/orbit"))
    ap.add_argument("--angles", default=DEFAULT_ANGLES)
    ap.add_argument("--no-overlays", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    out = Path(a.out_dir)
    if not out.is_absolute():
        out = ROOT / out
    render_dir = Path(a.render_dir)
    if not render_dir.is_absolute():
        render_dir = ROOT / render_dir
    out.mkdir(parents=True, exist_ok=True)
    blend = Path(bpy.data.filepath).resolve()
    sh_before = sha(blend)
    obj = bpy.data.objects.get("Mujer_Base_MPFB")
    if obj is None or obj.type != "MESH":
        raise SystemExit("T3_MESH_NO_ENCONTRADO")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = oe.to_mesh()
    me.calc_loop_triangles()
    M = oe.matrix_world.copy()
    world = np.array([tuple(M @ v.co) for v in me.vertices], dtype=np.float64)
    tris = np.array([list(t.vertices) for t in me.loop_triangles], dtype=np.int32)
    nv, ntri = len(world), len(tris)
    me_eval_counts = {"verts": nv, "tris": ntri}
    vids = np.array([f"TV{i + 1:05d}" for i in range(nv)])
    tids = np.array([f"TT{i + 1:05d}" for i in range(ntri)])
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]

    angles_arg = [int(x) for x in a.angles.split(",") if x.strip() != ""]
    angle_docs = {}
    for ang in angles_arg:
        px, py, dep, th = project(world, ang)
        inframe_v = (px >= 0) & (px < W) & (py >= 0) & (py < H) & (dep > 0)
        p0, p1, p2 = world[v0], world[v1], world[v2]
        nrm = np.cross(p1 - p0, p2 - p0)
        cen = (p0 + p1 + p2) / 3.0
        cl = cam_loc(ang)
        front = np.einsum("ij,ij->i", nrm, cl[None, :] - cen) > 0
        a_signed = ((px[v1] - px[v0]) * (py[v2] - py[v0]) - (px[v2] - px[v0]) * (py[v1] - py[v0])) / 2.0
        area = np.abs(a_signed)
        perim = np.linalg.norm(world[v1] - world[v0], axis=1) + np.linalg.norm(world[v2] - world[v1], axis=1) + np.linalg.norm(world[v0] - world[v2], axis=1)
        depth_mean = (dep[v0] + dep[v1] + dep[v2]) / 3.0
        t_inframe = inframe_v[v0] & inframe_v[v1] & inframe_v[v2]
        nondeg = area > 1e-9
        ad = out / f"angle_{ang:03d}"
        ad.mkdir(parents=True, exist_ok=True)
        vp = ad / "t3_vertex_annotations.csv"
        with vp.open("w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            wr.writerow(["vertex_id", "mesh_vertex_index", "x_px", "y_px", "x_norm", "y_norm", "depth_camera", "in_frame", "world_x", "world_y", "world_z"])
            for i in range(nv):
                wr.writerow([vids[i], i, f"{px[i]:.6f}", f"{py[i]:.6f}", f"{px[i] / W:.8f}", f"{py[i] / H:.8f}", f"{dep[i]:.8f}", bool(inframe_v[i]), f"{world[i, 0]:.8f}", f"{world[i, 1]:.8f}", f"{world[i, 2]:.8f}"])
        tp = ad / "t3_triangle_annotations.csv"
        with tp.open("w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            wr.writerow(["triangle_id", "mesh_triangle_index", "v0_id", "v1_id", "v2_id", "v0_idx", "v1_idx", "v2_idx", "x0_px", "y0_px", "x1_px", "y1_px", "x2_px", "y2_px", "depth_mean_camera", "area_signed_px2", "area_px2", "perimeter_world", "front_facing", "in_frame", "nondegenerate"])
            for i in range(ntri):
                i0, i1, i2 = int(v0[i]), int(v1[i]), int(v2[i])
                wr.writerow([tids[i], i, vids[i0], vids[i1], vids[i2], i0, i1, i2, f"{px[i0]:.6f}", f"{py[i0]:.6f}", f"{px[i1]:.6f}", f"{py[i1]:.6f}", f"{px[i2]:.6f}", f"{py[i2]:.6f}", f"{depth_mean[i]:.8f}", f"{a_signed[i]:.6f}", f"{area[i]:.6f}", f"{perim[i]:.8f}", bool(front[i]), bool(t_inframe[i]), bool(nondeg[i])])
        npz = ad / "t3_triangle_projection.npz"
        np.savez_compressed(
            npz, vertex_ids=vids, vertex_indices=np.arange(nv, dtype=np.int32),
            vertices_px=px.astype(np.float32), vertices_py=py.astype(np.float32),
            vertices_world_xyz=world.astype(np.float32), vertex_depth_camera=dep.astype(np.float32),
            vertex_in_frame=inframe_v, triangle_ids=tids, triangles=tris,
            triangle_area_signed_px2=a_signed.astype(np.float32), triangle_area_px2=area.astype(np.float32),
            triangle_perimeter_world=perim.astype(np.float32), triangle_front_facing=front,
            triangle_in_frame=t_inframe, triangle_depth_mean_camera=depth_mean.astype(np.float32),
        )
        overlay_rel = None
        if not a.no_overlays:
            render = render_dir / f"turn_{ang:03d}.png"
            op = out / f"t3_triangles_overlay_{ang:03d}.png"
            if write_overlay(render, op, px, py, tris, front, t_inframe, nondeg) is not None:
                overlay_rel = str(op.relative_to(ROOT)).replace("\\", "/")
        angle_docs[str(ang)] = {
            "angle_deg": ang,
            "render": str((render_dir / f"turn_{ang:03d}.png")),
            "evaluated_vertices_annotated": int(nv),
            "triangles_annotated": int(ntri),
            "front_facing": int(front.sum()),
            "in_frame": int(t_inframe.sum()),
            "in_frame_vertices": int(inframe_v.sum()),
            "front_facing_in_frame": int((front & t_inframe & nondeg).sum()),
            "files": {
                "vertex_csv": str(vp.relative_to(ROOT)).replace("\\", "/"),
                "triangle_csv": str(tp.relative_to(ROOT)).replace("\\", "/"),
                "npz": str(npz.relative_to(ROOT)).replace("\\", "/"),
                "overlay": overlay_rel,
            },
        }
        print("ANGLE_OK", ang, "verts", nv, "tris", ntri, "front", int(front.sum()), "front_in_frame", int((front & t_inframe & nondeg).sum()))

    # joints actuales desde la armadura (pose bones en mundo)
    arm = None
    for o in bpy.data.objects:
        if o.type == "ARMATURE" and all(o.pose.bones.get(b) is not None for b, _ in JOINTS.values()):
            arm = o
            break
    if arm is None:
        raise SystemExit("ARMATURE_JOINTS_NO_ENCONTRADA")
    mw = arm.matrix_world
    joints_px, joints_world, bones_doc = [], [], {}
    for name in JOINT_ORDER:
        bn, part = JOINTS[name]
        pb = arm.pose.bones[bn]
        v = mw @ (pb.tail if part == "tail" else pb.head)
        w = [float(v.x), float(v.y), float(v.z)]
        pxj = CX + w[0] * PX_PER_M
        pyj = CY - (w[2] - CAM_Z) * PX_PER_M
        joints_px.append([pxj, pyj])
        joints_world.append(w)
        bones_doc[name] = {"bone": bn, "px": [pxj, pyj], "world_xyz": w}
    joints = {
        "schema": "trazo.t3_manual_joints/1",
        "angle_deg": 0,
        "frame": [W, H],
        "source_blend": str(blend),
        "source_sha256": sh_before,
        "camera": {"type": "ORTHO", "ortho_scale": 1.9605164527893066},
        "order": JOINT_ORDER,
        "convention": "PH_*_L = izquierda de la imagen (igual que la app)",
        "joints_px": joints_px,
        "joints_norm": [[p[0] / W, p[1] / H] for p in joints_px],
        "joints_world_xyz": joints_world,
        "bones": bones_doc,
        "note": "Articulaciones proyectadas de la malla/rig del candidato evaluado; solo lectura.",
    }
    (out / "t3_manual_joints_000.json").write_text(json.dumps(joints, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sh_after = sha(blend)
    summary = {
        "schema": "trazo.t3_triangle_annotations_actual/1",
        "generated_at_utc": now(),
        "source_blend": {"path": str(blend), "sha256": sh_before, "unchanged_after": sh_before == sh_after},
        "object": obj.name,
        "mesh_evaluated": True,
        "evaluated_vertices_annotated": int(nv),
        "full_mesh_vertices": int(len(obj.data.vertices)),
        "triangles_annotated": int(ntri),
        "shape_keys": int(len(obj.data.shape_keys.key_blocks)) if obj.data.shape_keys else 0,
        "camera": {"type": "ORTHO", "ortho_scale": 1.9605164527893066, "px_per_m": PX_PER_M, "center_px": [CX, CY], "camera_z_m": CAM_Z, "orbit_radius_m": CAM_R},
        "resolution": [W, H],
        "angles": angle_docs,
        "coordinate_space": "IMAGE_2D_PROJECTED_FROM_T3_3D",
        "coordinate_formula": "px=450+(x*cos(a)+y*sin(a))*612.0836161781306; py=600-(z-0.779)*612.0836161781306; depth=5.092-(x*sin(a)-y*cos(a)); a en grados; camara en (5.092*sin(a),-5.092*cos(a),0.779)",
        "geometry_changed": False,
        "limits": [
            "Anotación de la malla evaluada real del candidato actual; el blend no se modifica.",
            "Los IDs TV/TT son de esta anotación; no son correspondencias con TrazoWireMesh ni con la foto.",
            "Los nodos de intersección son los vértices evaluados (donde se encuentran triángulos), no cruces de aristas.",
        ],
    }
    (out / "T3_TRIANGLES_ACTUAL.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("T3_TRIANGLE_ANNOTATIONS_ACTUAL_OK", json.dumps({"verts": nv, "tris": ntri, "angles": angles_arg, "source_unchanged": sh_before == sh_after, "joints": len(JOINT_ORDER), "dir": str(out.relative_to(ROOT)).replace("\\", "/")}, ensure_ascii=False))
    oe.to_mesh_clear()


if __name__ == "__main__":
    main()
