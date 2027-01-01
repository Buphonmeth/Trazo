"""Trazo — transfiere el delta de una malla candidata horneada a la topología original como nueva shape key.
Uso: blender -b checkpoint008.blend -P tools/blender_transfer_delta_to_shapekey.py -- candidate.blend out.blend registry.json key_name
No modifica checkpoint008 ni candidate; guarda una copia con la clave nueva. Conserva las shape keys originales y UV.
El delta se calcula entre la malla EVALUADA visible de008 (modifiers on) y los vértices de candidate (misma topología visible).
"""
import bpy, sys, json, math
import numpy as np
from mathutils.kdtree import KDTree
argv = sys.argv[sys.argv.index('--') + 1:]
candidate_path, outpath, regpath, keyname = argv[0], argv[1], argv[2], argv[3]
obj = bpy.data.objects['Mujer_Base_MPFB']; dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me_vis = oe.to_mesh()
co_vis_old = np.array([list(obj.matrix_world @ v.co) for v in me_vis.vertices], float); oe.to_mesh_clear()
with bpy.data.libraries.load(candidate_path, link=False) as (df, dt): dt.objects = ['Mujer_Base_MPFB']
tgt = dt.objects[0]
# el candidato está horneado (solo Basis); usar sus coords de malla en espacio local/identidad
cand = np.array([list(v.co) for v in tgt.data.vertices], float)
if len(cand) != len(co_vis_old): raise SystemExit(f'len mismatch candidate {len(cand)} vs visible008 {len(co_vis_old)}')
delta_vis = cand - co_vis_old; moved = np.where(np.linalg.norm(delta_vis, axis=1) > 1e-7)[0]
# coords evaluadas de TODOS los vértices originales: desactivar modifiers temporalmente (las shape keys siguen activas)
mods = list(obj.modifiers); states = [m.show_viewport for m in mods]
for m in mods: m.show_viewport = False
bpy.context.view_layer.update(); dg2 = bpy.context.evaluated_depsgraph_get(); oe2 = obj.evaluated_get(dg2); me_full = oe2.to_mesh()
co_full = np.array([list(obj.matrix_world @ v.co) for v in me_full.vertices], float); oe2.to_mesh_clear()
for m, s in zip(mods, states): m.show_viewport = s
bpy.context.view_layer.update()
if len(co_full) != len(obj.data.vertices): raise SystemExit(f'unexpected full eval count {len(co_full)} vs {len(obj.data.vertices)}')
# KDTree de coords evaluadas de todos los vértices originales para mapear los visibles cambiados.
kd = KDTree(len(co_full))
for i, p in enumerate(co_full): kd.insert((float(p[0]), float(p[1]), float(p[2])), i)
kd.balance()
mapped = {}; maxdist = 0.0; collisions = 0
for vi in moved:
    co, idx, dist = kd.find((float(co_vis_old[vi, 0]), float(co_vis_old[vi, 1]), float(co_vis_old[vi, 2])))
    if dist > 1e-5: continue
    if idx in mapped: collisions += 1
    mapped[int(idx)] = delta_vis[vi].tolist(); maxdist = max(maxdist, float(dist))
# nueva shape key relativa a Basis: Knew = Basis + delta
if obj.data.shape_keys is None: raise SystemExit('008 no tiene shape keys')
basis = obj.data.shape_keys.key_blocks[0]
kb = obj.shape_key_add(name=keyname, from_mix=False)
for i in range(len(obj.data.vertices)):
    baseco = np.array(list(basis.data[i].co), float)
    d = np.array(mapped.get(i, [0.0, 0.0, 0.0]), float)
    kb.data[i].co = tuple(baseco + d)
kb.value = 1.0; kb.slider_min = 0.0; kb.slider_max = 1.5
obj.active_shape_key_index = 0
bpy.ops.wm.save_as_mainfile(filepath=str(__import__('pathlib').Path(outpath).resolve()))
reg = {'schema':'trazo.transfer_delta_shapekey/1','source_base':'checkpoint008','candidate':candidate_path,'output':outpath,'new_shape_key':keyname,'visible_vertices':int(len(co_vis_old)),'moved_visible_vertices':int(len(moved)),'mapped_original_vertices':int(len(mapped)),'max_map_distance_m':maxdist,'mapped_collisions':collisions,'shape_keys_before':len(obj.data.shape_keys.key_blocks)-1,'shape_keys_after':len(obj.data.shape_keys.key_blocks),'uv_layers':len(obj.data.uv_layers),'note':'Delta transferido a la topología original como shape key relativa a Basis; originales intactos; no valida R6.'}
__import__('pathlib').Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('TRANSFER_SHAPEKEY_OK',json.dumps(reg,ensure_ascii=False))
