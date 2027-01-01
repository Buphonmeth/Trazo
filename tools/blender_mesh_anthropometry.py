"""Trazo — antropometría 3D real sobre malla Blender evaluada.
Uso: blender -b file.blend -P tools/blender_mesh_anthropometry.py -- outdir [tag]
Mide área de superficie,volumen,bbox y contornos por intersección con planos Z.
No modifica el blend; JSON+CSV en outdir.
"""
import bpy, sys, json, math, csv
from pathlib import Path
import numpy as np

OUT = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else Path("mesh_anthropometry")
tag = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else "checkpoint"
OUT.mkdir(parents=True, exist_ok=True)
# Alturas T3 usadas en mediciones previas (metros, mundo Z).
HEIGHTS = {"bust": 1.09513, "waist": 0.97042, "hip": 0.79894, "thigh": 0.71320, "calf": 0.40921}
obj = bpy.data.objects.get("Mujer_Base_MPFB") or next(o for o in bpy.context.scene.objects if o.type == 'MESH')
dg = bpy.context.evaluated_depsgraph_get()
oe = obj.evaluated_get(dg)
me = oe.to_mesh()
me.calc_loop_triangles()
me.calc_loop_triangles()
nv = len(me.vertices)
m = oe.matrix_world
co = np.array([tuple(m @ v.co) for v in me.vertices], dtype=np.float64)
tris = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int32)
tri_co = co[tris]
cross = np.cross(tri_co[:, 1] - tri_co[:, 0], tri_co[:, 2] - tri_co[:, 0])
tri_area = 0.5 * np.linalg.norm(cross, axis=1)
surface_area = float(tri_area.sum())
# Volume por suma de tetraedros orientados al origen (se toma abs al final).
vol = float(abs(np.einsum('ij,ij->i', tri_co[:, 0], np.cross(tri_co[:, 1], tri_co[:, 2])).sum() / 6.0))
bbox_min = co.min(axis=0); bbox_max = co.max(axis=0)

def section(z):
    segs = []
    for t in tri_co:
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            p, q = t[a], t[b]
            da, db = p[2] - z, q[2] - z
            if (da == 0 and db == 0):
                pts += [p[:2], q[:2]]; continue
            if da * db < 0:
                u = da / (da - db); pts.append((p[:2] + u * (q[:2] - p[:2])))
            elif da == 0: pts.append(p[:2])
            elif db == 0: pts.append(q[:2])
        # Emparejar puntos únicos del corte del triángulo (usualmente2)
        if len(pts) >= 2:
            uniq = []
            for p in pts:
                if not any(np.linalg.norm(p - q) < 1e-9 for q in uniq): uniq.append(p)
            if len(uniq) >= 2:
                segs.append((uniq[0], uniq[-1]))
    if not segs:
        return {"z": z, "segments": 0, "loops_or_paths": 0, "total_perimeter_m": 0.0, "lengths_m": []}
    # DSU sobre puntos cuantizados; suma longitudes por componente.
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[rb] = ra
    lens = {}
    for a, b in segs:
        ka = tuple(np.round(a, 5)); kb = tuple(np.round(b, 5)); union(ka, kb)
        L = float(np.linalg.norm(a - b)); lens[ka] = lens.get(ka, 0.0) + L
    comp = {}
    for k, L in lens.items(): comp[find(k)] = comp.get(find(k), 0.0) + L
    lengths = sorted([round(v, 6) for v in comp.values()])
    return {"z": z, "segments": len(segs), "loops_or_paths": len(lengths), "total_perimeter_m": round(sum(lengths), 6), "lengths_m": lengths}

sections = {name: section(z) for name, z in HEIGHTS.items()}
res = {"schema": "trazo.mesh_anthropometry/1", "tag": tag, "source_blend": bpy.data.filepath, "object": obj.name, "active_shape_keys": {kb.name: round(float(kb.value), 6) for kb in obj.data.shape_keys.key_blocks if abs(kb.value) > 1e-9} if obj.data.shape_keys else {}, "mesh_evaluated": {"vertices": int(nv), "triangles": int(len(tris)), "surface_area_m2": round(surface_area, 8), "volume_m3": round(vol, 9), "bbox_min_xyz_m": [round(float(x), 6) for x in bbox_min], "bbox_max_xyz_m": [round(float(x), 6) for x in bbox_max], "height_m": round(float(bbox_max[2] - bbox_min[2]), 6)}, "sections": sections, "method": "malla evaluada world-space; area suma de triangulos; volumen tetraedros orientados desde origen; secciones por interseccion exacta arista-plano Z y componentes conexas", "limits": ["Los perímetros incluyen todos los bucles intersectados (pueden incluir brazos si cruzan el plano).", "No es R1–R6/R7 ni validación anatómica; no modifica mallas.", "Alturas Z de referencia T3; consistentes entre checkpoints comparados."] }
(base := OUT / f"{tag}_mesh_anthropometry.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
with (OUT / f"{tag}_mesh_anthropometry_sections.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["section", "z_m", "segments", "loops_or_paths", "total_perimeter_m", "lengths_m"]); 
    for name, s in sections.items(): w.writerow([name, s["z"], s["segments"], s["loops_or_paths"], s["total_perimeter_m"], ";".join(map(str, s["lengths_m"]))])
print("MESH_ANTHROPOMETRY_OK", json.dumps({"tag": tag, **res["mesh_evaluated"], "sections": {k: {"z": v["z"], "loops": v["loops_or_paths"], "perimeter_m": v["total_perimeter_m"], "lengths_m": v["lengths_m"]} for k, v in sections.items()}}, ensure_ascii=False))
oe.to_mesh_clear()
