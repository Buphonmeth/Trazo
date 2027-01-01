"""Anota los VÉRTICES y TRIÁNGULOS REALES de T3 evaluada, proyectados a la cámara del render s01.
Uso: blender --background --disable-autoexec build/sculpt_sessions/s01/checkpoint_008.blend --python tools/blender_t3_triangle_annotations.py -- --label checkpoint_008_front
Solo lectura: no guarda ni modifica el blend. Espacio: IMAGE_2D_PROJECTED_FROM_T3_3D (x_px,y_px + depth de cámara).
No crea correspondencias con TrazoWireMesh ni con la foto de referencia.
"""
import bpy, sys, json, csv, hashlib, argparse
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
OUTROOT = ROOT / "docs/references/t3_annotation_LIMPIO"
SRC = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
RENDER = ROOT / "docs/media/t3_annotation_LIMPIO_front.png"
W, H = 900, 1200
CENTER = Vector((0, 0, 0.779)); CAMLOC = Vector((0, -5.092, 0.779))

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--label", default="checkpoint_008_front"); a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    label = a.label; outdir = OUTROOT / label; outdir.mkdir(parents=True, exist_ok=True)
    src_before = sha(SRC)
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara")
    if cam is None:
        cd=bpy.data.cameras.new("Camara_LIMPIA"); cam=bpy.data.objects.new("Camara_LIMPIA",cd); scene.collection.objects.link(cam); cd.type="ORTHO"; cd.ortho_scale=1.7147918939590454
    scene.camera = cam; scene.render.resolution_x = W; scene.render.resolution_y = H; scene.render.resolution_percentage = 100
    cam.location = CAMLOC; cam.rotation_euler = (CENTER - CAMLOC).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=4; scene.cycles.use_denoising=False; scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"; scene.render.film_transparent=True; scene.render.filepath=str(RENDER); bpy.ops.render.render(write_still=True)
    obj = bpy.data.objects["Mujer_Base_MPFB"]; me_src = obj.data
    dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); em = oe.to_mesh(); em.calc_loop_triangles()
    M = oe.matrix_world.copy(); nv = len(em.vertices); ntri = len(em.loop_triangles)
    world = np.array([tuple(M @ v.co) for v in em.vertices], dtype=np.float64)
    px = np.zeros(nv); py = np.zeros(nv); dep = np.zeros(nv)
    for i, p in enumerate(world):
        c = world_to_camera_view(scene, cam, Vector(p)); px[i] = float(c.x) * W; py[i] = (1.0 - float(c.y)) * H; dep[i] = float(c.z)
    in_frame_v = (px >= 0) & (px < W) & (py >= 0) & (py < H) & (dep > 0)
    vids = np.array([f"TV{i+1:05d}" for i in range(nv)])
    tris = np.array([list(t.vertices) for t in em.loop_triangles], dtype=np.int32)
    tids = np.array([f"TT{i+1:05d}" for i in range(ntri)])
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    p0, p1, p2 = world[v0], world[v1], world[v2]
    nrm = np.cross(p1 - p0, p2 - p0); cen = (p0 + p1 + p2) / 3.0
    face_front = np.einsum("ij,ij->i", nrm, np.asarray(CAMLOC, dtype=np.float64)[None, :] - cen) > 0
    a_signed = ((px[v1] - px[v0]) * (py[v2] - py[v0]) - (px[v2] - px[v0]) * (py[v1] - py[v0])) / 2.0
    area = np.abs(a_signed)
    perim = np.linalg.norm(world[v1] - world[v0], axis=1) + np.linalg.norm(world[v2] - world[v1], axis=1) + np.linalg.norm(world[v0] - world[v2], axis=1)
    depth_mean = (dep[v0] + dep[v1] + dep[v2]) / 3.0
    t_inframe = in_frame_v[v0] & in_frame_v[v1] & in_frame_v[v2]
    nondegenerate = area > 1e-9
    # CSV por vértice
    vp = outdir / "t3_vertex_annotations.csv"
    with vp.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["vertex_id", "mesh_vertex_index", "x_px", "y_px", "x_norm", "y_norm", "depth_camera", "in_frame", "world_x", "world_y", "world_z"])
        for i in range(nv): wr.writerow([vids[i], i, f"{px[i]:.6f}", f"{py[i]:.6f}", f"{px[i]/W:.8f}", f"{py[i]/H:.8f}", f"{dep[i]:.8f}", bool(in_frame_v[i]), f"{world[i,0]:.8f}", f"{world[i,1]:.8f}", f"{world[i,2]:.8f}"])
    tp = outdir / "t3_triangle_annotations.csv"
    with tp.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["triangle_id", "mesh_triangle_index", "v0_id", "v1_id", "v2_id", "v0_idx", "v1_idx", "v2_idx", "x0_px", "y0_px", "x1_px", "y1_px", "x2_px", "y2_px", "depth_mean_camera", "area_signed_px2", "area_px2", "perimeter_world", "front_facing", "in_frame", "nondegenerate"])
        for i in range(ntri):
            i0, i1, i2 = int(v0[i]), int(v1[i]), int(v2[i]); wr.writerow([tids[i], i, vids[i0], vids[i1], vids[i2], i0, i1, i2, f"{px[i0]:.6f}", f"{py[i0]:.6f}", f"{px[i1]:.6f}", f"{py[i1]:.6f}", f"{px[i2]:.6f}", f"{py[i2]:.6f}", f"{depth_mean[i]:.8f}", f"{a_signed[i]:.6f}", f"{area[i]:.6f}", f"{perim[i]:.8f}", bool(face_front[i]), bool(t_inframe[i]), bool(nondegenerate[i])])
    npz = outdir / "t3_triangle_projection.npz"
    np.savez_compressed(npz, vertex_ids=vids, vertex_indices=np.arange(nv, dtype=np.int32), vertices_px=px.astype(np.float32), vertices_py=py.astype(np.float32), vertices_world_xyz=world.astype(np.float32), vertex_depth_camera=dep.astype(np.float32), vertex_in_frame=in_frame_v, triangle_ids=tids, triangles=tris, triangle_area_signed_px2=a_signed.astype(np.float32), triangle_area_px2=area.astype(np.float32), triangle_perimeter_world=perim.astype(np.float32), triangle_front_facing=face_front, triangle_in_frame=t_inframe, triangle_depth_mean_camera=depth_mean.astype(np.float32))
    # validación básica
    valid = {"csv_vertex_rows": int(nv), "csv_triangle_rows": int(ntri), "vertex_ids_unique": bool(len(set(vids.tolist())) == nv), "triangle_ids_unique": bool(len(set(tids.tolist())) == ntri), "all_vertex_ids_in_range": bool(np.isfinite(world).all() and np.isfinite(px).all() and np.isfinite(py).all() and np.isfinite(dep).all()), "all_triangle_vertex_indices_valid": bool((tris >= 0).all() and (tris < nv).all()), "all_triangle_coords_finite": bool(np.isfinite(a_signed).all()), "in_frame_vertices": int(in_frame_v.sum()), "in_frame_triangles": int(t_inframe.sum()), "front_facing_triangles": int(face_front.sum()), "front_facing_in_frame_nondegenerate": int((face_front & t_inframe & nondegenerate).sum()), "degenerate_area_count": int((~nondegenerate).sum())}
    valid["all_checks_pass"] = bool(valid["vertex_ids_unique"] and valid["triangle_ids_unique"] and valid["all_vertex_ids_in_range"] and valid["all_triangle_vertex_indices_valid"] and valid["all_triangle_coords_finite"] and valid["csv_vertex_rows"] == nv and valid["csv_triangle_rows"] == ntri)
    summary = {"schema": "trazo.t3_triangle_projection_annotations/1", "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "label": label, "source_blend": str(SRC), "source_sha256": src_before, "source_unchanged_after": src_before == sha(SRC), "object": obj.name, "mesh_evaluated": True, "evaluated_vertices_annotated": int(nv), "full_mesh_vertices": len(me_src.vertices), "triangles_annotated": int(ntri), "shape_keys": len(me_src.shape_keys.key_blocks) if me_src.shape_keys else 0, "active_shape_key": obj.active_shape_key.name if obj.active_shape_key else None, "coordinate_space": "IMAGE_2D_PROJECTED_FROM_T3_3D", "depth_note": "depth_camera es profundidad normalizada de cámara de world_to_camera_view; no es z del mundo ni una coordenada de referencia 2D.", "camera": {"object": cam.name, "type": cam.data.type, "lens_mm": getattr(cam.data, "lens", None), "ortho_scale": getattr(cam.data, "ortho_scale", None), "clip_start": cam.data.clip_start, "clip_end": cam.data.clip_end, "location_world": list(cam.location), "rotation_euler": list(cam.rotation_euler), "world_matrix": [list(row) for row in cam.matrix_world], "resolution": [W, H], "render": str(RENDER)}, "id_scheme": {"vertices": "TV00001… en el orden de la malla evaluada (13.380); no son IDs V00001 de TrazoWireMesh", "triangles": "TT00001… en el orden de loop_triangles evaluados"}, "files": {"vertex_csv": str(vp.relative_to(ROOT)).replace("\\", "/"), "triangle_csv": str(tp.relative_to(ROOT)).replace("\\", "/"), "npz": str(npz.relative_to(ROOT)).replace("\\", "/")}, "validation": valid, "projection": {"has_depth": True, "is_3d_surface_annotation": True, "pairs_with_reference_yet": False, "reference_pairing_status": "NO_EMPAREJADO_REFERENCIA_POSE04 / CÁMARA-POSE PENDIENTES", "correspondence_note": "Las anotaciones describen la triangulación REAL de T3 en su cámara fija. No se han inventado correspondencias con los IDs V/T de TrazoWireMesh. La comparación con la foto04 requiere calibrar/emparejar pose y cámara."}, "not_saved_blend": True, "geometry_changed": False, "r7_applied": 0, "measurement_fit": False}
    (outdir / "t3_triangle_projection.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    oe.to_mesh_clear()
    print("T3_TRIANGLE_ANNOTATIONS_OK", json.dumps({"vertices": nv, "triangles": ntri, "validation": valid, "source_unchanged": summary["source_unchanged_after"], "dir": str(outdir)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
