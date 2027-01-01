"""Exporta el mejor hull candidato a GLB de PRUEBA y escribe su manifiesto.

Uso (Blender headless):
  blender --background assets/blender/video_hull_frame0_remesh_v2_candidate.blend \
      --python tools/export_test_hull.py -- --out-dir assets/models/test_hull_frame0

No modifica el blend de origen. El resultado NO es base aprobada ni producto.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out-dir", default="assets/models/test_hull_frame0")
args = ap.parse_args(argv)
outdir = Path(args.out_dir); outdir = outdir if outdir.is_absolute() else ROOT / outdir
outdir.mkdir(parents=True, exist_ok=True)


def sha(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
if not mesh_objs: raise SystemExit("no hay mesh en el blend")
obj = max(mesh_objs, key=lambda o: len(o.data.vertices)); me = obj.data
me.calc_loop_triangles()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
boundary = sum(1 for e in bm.edges if len(e.link_faces) == 1)
nonmanifold = sum(1 for e in bm.edges if len(e.link_faces) > 2)
wire = sum(1 for e in bm.edges if len(e.link_faces) == 0)
# componentes conexas por vértices a través de aristas
seen = set(); comps = []
for v in bm.verts:
    if v.index in seen: continue
    q = deque([v]); seen.add(v.index); n = 0
    while q:
        x = q.popleft(); n += 1
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); q.append(y)
    comps.append(n)
world_pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
mins = [min(p[i] for p in world_pts) for i in range(3)]; maxs = [max(p[i] for p in world_pts) for i in range(3)]
size = [round(maxs[i] - mins[i], 5) for i in range(3)]
volume = None
try:
    if boundary == 0 and nonmanifold == 0: volume = round(float(abs(bm.calc_volume(signed=True))), 6)
except Exception: pass
bm.free()
# exportar SELECTED mesh como GLB
bpy.ops.object.select_all(action="DESELECT"); obj.select_set(True); bpy.context.view_layer.objects.active = obj
out_glb = outdir / "trazo_test_hull_frame0.glb"
bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB", use_selection=True)
# silueta ya verificada (se citan los JSON de T1/TrazoCompare, no se recalcula aquí)
sil = {}
for view in ("front", "side", "back"):
    p = ROOT / "docs/references/compare_app_test/frame0_remesh_v2" / f"{view}.json"
    if p.exists():
        try:
            d = json.loads(p.read_text(encoding="utf-8")); sil[view] = {k: d.get(k) for k in ("iou", "boundary_error_px_median", "boundary_error_px_p95", "best_alignment")}
        except Exception as e: sil[view] = {"error": repr(e)}
src_blend = Path(bpy.data.filepath)
manifest = {
    "schema": "trazo.test_model_manifest/1", "id": "test_hull_frame0_v01", "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "status": "MODELO_PRUEBA_HULL_VISUAL_NO_APROBADO", "not_for_product": True, "derived_from": "docs/references/compare_app_test/frame0_remesh_v2 / video_hull_frame0_remesh_v2_candidate.blend",
    "source_blend": str(src_blend), "source_blend_sha256": sha(src_blend) if src_blend.exists() else None,
    "object": obj.name, "material_count": len(me.materials), "mesh": {"vertices": len(me.vertices), "edges": len(me.edges), "polygons": len(me.polygons), "triangles": len(me.loop_triangles),
             "bbox_min": [round(x, 5) for x in mins], "bbox_max": [round(x, 5) for x in maxs], "size_xyz": size,
             "connected_components": len(comps), "largest_component_vertices": max(comps) if comps else 0,
             "boundary_edges": boundary, "nonmanifold_edges": nonmanifold, "wire_edges": wire, "volume_if_closed": volume},
    "silhouette_evidence": sil, "source_note": "Hull visual desde frame0/000 del video original con tres vistas; silueta valida como filtro 2D, no valida anatomía ni identidad.",
    "available_from_current_data": [
        "16 paneles de referencia admitidos con máscaras crudas/elegidas, medidas y perfil de calibración",
        "TrazoWire v1: 23 landmarks RTMW y 12 segmentos con validez",
        "TrazoWireDense v2: 401 filas x 9 cols/tramo y contornos remuestreados para anchos densos",
        "TrazoWireMesh v3.1: malla triangular 2D por panel con IDs V/E/T y anotaciones por vértice (~114944 vértices, 177642 triángulos en 16 paneles)",
        "Hull 3D visual frame0 (este GLB): 54152 vertices, envoltorio de silueta sin anatomía fina, sin textura ni R7",
        "Base MPFB rigada T3 (82 morphs) NO aprobada por medidas; no se usa para este modelo prueba"
    ],
    "can_generate_today": {"3d_visual_hull_test": "SÍ — este GLB (geometría de silueta, neutral), para inspección/prueba",
                            "2d_contour_topology_meshes": "SÍ — 16 mallas trianguladas 2D anotadas",
                            "rigged_anatomical_reference_model_from_photos": "NO — requiere base anatómica validada, correspondencias/cámaras y R7 aplicado; no se puede honestamente generar de una sola imagen",
                            "textured_or_r7_model": "NO — textura no aprobada, R7 0 aplicado, prohibido afirmar que ya está"},
    "not_included": ["textura/material aprobado", "rig/huesos", "R1–R6 validados", "R7 marcas aplicadas", "anatomía fina, genitales o detalle interno", "topología 3D real del original (es hull visual)"],
    "allowed_use": "Prueba técnica e inspección visual; medición de silueta para TrazoFit/comparación. No promover a producto ni declarar personaje aprobado ni usar como verdad de R1–R6/R7.",
    "gates": {"measurement_fit": False, "base_approved": False, "r7_applied": 0, "t8": "BLOQUEADO"},
    "output_glb": str(out_glb), "output_glb_bytes": out_glb.stat().st_size, "output_glb_sha256": sha(out_glb),
}
manifest_p = outdir / "TEST_MODEL_MANIFEST.json"; manifest_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("TEST_HULL_EXPORT_OK", json.dumps({"glb": str(out_glb), "bytes": out_glb.stat().st_size, "vertices": manifest["mesh"]["vertices"], "polygons": manifest["mesh"]["polygons"], "triangles": manifest["mesh"]["triangles"], "boundary_edges": boundary, "nonmanifold_edges": nonmanifold, "components": len(comps)}, ensure_ascii=False))
