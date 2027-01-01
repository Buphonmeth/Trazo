"""Trazo — limpieza de malla de frontera de vóxeles con Blender (herramienta 3).

Uso: blender -b -P tools/blender_clean_voxel_mesh.py -- <input.obj> <out_dir>
No es una base aprobada: produce un activo WIP con remesh voxel y decimación.
"""
import bpy, bmesh, sys, os, json
from pathlib import Path

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
inp, outdir = argv[0], Path(argv[1])
outdir.mkdir(parents=True, exist_ok=True)

def stats(obj):
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    # islas
    seen = set(); islands = 0
    for v in bm.verts:
        if v.index in seen: continue
        islands += 1; stack = [v]; seen.add(v.index)
        while stack:
            q = stack.pop()
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen:
                    seen.add(w.index); stack.append(w)
    res = {"vertices": len(me.vertices), "edges": len(me.edges), "polygons": len(me.polygons), "triangles": sum(max(1, len(p.vertices) - 2) for p in me.polygons), "boundary_edges": boundary, "nonmanifold_edges": nonman, "islands": islands}
    bm.free(); return res

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=inp)
obj = bpy.context.selected_objects[0] if bpy.context.selected_objects else bpy.context.scene.objects[0]
bpy.context.view_layer.objects.active = obj; obj.select_set(True)
before = stats(obj)
# Normalizar escala a 1.6 unidades de alto aproximado por dimensión mayor.
mx = max(float(d) for d in obj.dimensions)
if mx > 0:
    obj.scale = [s * (1.6 / mx) for s in obj.scale]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# Soldar vértices y normales
bm = bmesh.new(); bm.from_mesh(obj.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(obj.data); bm.free(); obj.data.update()
welded = stats(obj)
# Voxel remesh moderado y decimación.
try:
    obj.data.remesh_voxel_size = 0.012
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.voxel_remesh()
    remeshed = stats(obj)
except Exception as e:
    remeshed = {"error": str(e)}
try:
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new(name="TrazoDecimate", type='DECIMATE')
    mod.ratio = 0.35
    bpy.ops.object.modifier_apply(modifier=mod.name)
    final_stats = stats(obj)
except Exception as e:
    final_stats = {"error": str(e)}
for p in obj.data.polygons:
    p.use_smooth = True
blend = outdir / "calibrated_voxel_clean_wip.blend"
glb = outdir / "calibrated_voxel_clean_wip.glb"
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
try:
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', use_selection=False)
except Exception as e:
    glb = None
registry = {"schema": "trazo.voxel_mesh_cleanup/1", "status": "MALLA_WIP_REMESHEADA_NO_APROBADA", "input": str(inp), "outputs": {"blend": str(blend), "glb": str(glb) if glb else None}, "stats": {"imported": before, "welded": welded, "voxel_remesh": remeshed, "decimated": final_stats}, "voxel_size": 0.012, "decimate_ratio": 0.35, "limitations": ["La malla procede de una silueta consenso normalizada solo en tronco y un carving con IoU exploratorio; no es base anatómica validada.", "Voxel remesh/decimate no recupera anatomía ni marcas; puede alterar topología.", "No toca T3 ni R1–R7; measurement_fit=false."], "geometry_changed": False, "measurement_fit": False}
(outdir / "cleanup_registry.json").write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")
print("BLENDER_CLEANUP_OK", json.dumps({"imported": before, "welded": welded, "remeshed": remeshed, "final": final_stats}, ensure_ascii=False))
