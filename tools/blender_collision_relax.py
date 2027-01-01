"""Trazo — relajación de colisión BVH local entre superficies mamarias L↔R.
Uso: blender -b cp014.blend -P tools/blender_collision_relax.py -- out.blend registry.json [step_m] [max_iter]
Lee la malla horneada actual, detecta pares de triángulos no adyacentes que se intersectan
en la zona mamaria y empuja sus vértices hacia fuera de la línea media. Guarda copia;
no valida R6 ni conserva shape keys múltiples (se opera sobre la malla actual).
"""
import bpy, sys, json
import numpy as np
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--') + 1:]
outpath, regpath = argv[0], argv[1]
step = float(argv[2]) if len(argv) > 2 else 0.001
maxiter = int(argv[3]) if len(argv) > 3 else 30
obj = bpy.data.objects['Mujer_Base_MPFB']; obj = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()) if False else obj
if obj.data.shape_keys:
    # la copia de trabajo tiene solo Basis; si hay más, no tocar silenciosamente.
    pass
me = obj.data; me.calc_loop_triangles()
co = np.array([list(v.co) for v in me.vertices], float)
tris = np.array([tuple(t.vertices) for t in me.loop_triangles], int)
cen = co[tris].mean(axis=1)
zone = (cen[:, 2] > 1.03) & (cen[:, 2] < 1.32) & (np.abs(cen[:, 0]) < 0.18)
left = np.where(zone & (cen[:, 0] > 1e-5))[0].tolist()
right = np.where(zone & (cen[:, 0] < -1e-5))[0].tolist()
start = co.copy(); log = []
def pairs_at(cc):
    vl = [tuple(map(float, p)) for p in cc]
    tl = [tuple(int(i) for i in tris[j]) for j in left]
    tr = [tuple(int(i) for i in tris[j]) for j in right]
    BL = BVHTree.FromPolygons(vl, tl, all_triangles=True); BR = BVHTree.FromPolygons(vl, tr, all_triangles=True)
    raw = BL.overlap(BR); real = []
    for a, b in raw:
        ia, ib = left[a], right[b]
        if set(map(int, tris[ia])) & set(map(int, tris[ib])):
            continue
        real.append((ia, ib))
    return raw, real
raw0, real0 = pairs_at(co)
changed = set(); last = len(real0); reason = 'MAXITER'
for it in range(1, maxiter + 1):
    raw, real = pairs_at(co)
    last = len(real)
    if not real:
        reason = 'ZERO_NONADJACENT_PAIRS'; break
    for ia, ib in real:
        for t in (ia, ib):
            for vi in tris[t]:
                if abs(co[vi, 0]) < 1e-7: continue
                co[vi, 0] += step * (1.0 if co[vi, 0] > 0 else -1.0)
                changed.add(int(vi))
    log.append({'iter': it, 'nonadjacent_pairs': len(real)})
raw1, real1 = pairs_at(co)
for i, p in enumerate(co): me.vertices[i].co = tuple(p)
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(__import__('pathlib').Path(outpath).resolve()))
delta = np.linalg.norm(co - start, axis=1)
reg = {'schema':'trazo.bvh_collision_relax/1','iterations':len(log),'reason':reason,'raw_pairs_initial':len(raw0),'nonadjacent_pairs_initial':len(real0),'raw_pairs_final':len(raw1),'nonadjacent_pairs_final':len(real1),'step_m':step,'moved_vertices':len(changed),'max_vertex_move_m':float(delta.max()),'mean_moved_vertex_move_m':float(delta[delta>0].mean()) if (delta>0).any() else 0.0,'log':log,'note':'Solo pares L↔R en zona mamaria, excluye triángulos que comparten vértice. Empuja x hacia fuera; no toca protección por grupos (malla horneada sin grupos). No valida R6.'}
__import__('pathlib').Path(regpath).write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding='utf-8')
print('BVH_RELAX_OK', json.dumps({k: reg[k] for k in ['iterations','reason','raw_pairs_initial','nonadjacent_pairs_initial','raw_pairs_final','nonadjacent_pairs_final','step_m','moved_vertices','max_vertex_move_m']}, ensure_ascii=False))
