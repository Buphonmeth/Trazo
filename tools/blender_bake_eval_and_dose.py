"""Trazo — hornea malla evaluada y aplica dosis interpolada entre dos checkpoints.
Uso:
  blender -b cp009.blend -P tools/blender_bake_eval_and_dose.py -- coords coords009.npy
  blender -b cp008.blend -P tools/blender_bake_eval_and_dose.py -- bake coords009.npy 0.70 out.blend registry.json
No modifica los .blend de entrada. El blend de salida no conserva shape keys (es una copia experimental horneada).
"""
import bpy, sys, json
import numpy as np
from pathlib import Path
argv = sys.argv[sys.argv.index('--') + 1:]

def eval_coords():
    obj = bpy.data.objects['Mujer_Base_MPFB']; dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg)
    me = oe.to_mesh(); a = np.array([list(v.co) for v in me.vertices], float); oe.to_mesh_clear(); return obj, a, dg

if argv[0] == 'coords':
    _, a, _ = eval_coords(); np.save(argv[1], a); print('BAKE_COORDS_OK', len(a)); raise SystemExit(0)
target_arr = np.load(argv[1]); dose = float(argv[2]); outpath = argv[3]; regpath = argv[4]; margin = float(argv[5]) if len(argv) > 5 else 0.0
obj, base, dg = eval_coords(); oe = obj.evaluated_get(dg)
# Malla horneada independiente con la mezcla evaluada actual.
newme = bpy.data.meshes.new_from_object(oe, depsgraph=dg)
newobj = bpy.data.objects.new('TrazoBakedDose', newme); coll = obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection; coll.objects.link(newobj)
newobj.matrix_world = obj.matrix_world.copy()
if len(base) != len(target_arr):
    raise SystemExit(f'vertex mismatch {len(base)} vs {len(target_arr)}')
delta = target_arr - base
co = base + dose * delta
moved = np.linalg.norm(co - base, axis=1) > 1e-8
side = np.where(base[:, 0] >= 0, 1.0, -1.0)
crossed_pre = int(((side * co[:, 0]) < 0).sum())
clamped = 0
if margin > 0:
    # Control de no-cruce: solo los vértices que el delta mueve y con lado definido.
    mm = moved & (base[:, 0] != 0)
    before = co[mm, 0].copy()
    co[mm, 0] = side[mm] * np.maximum(np.abs(co[mm, 0]), margin)
    clamped = int((np.abs(co[mm, 0] - before) > 1e-9).sum())
for v, p in zip(newobj.data.vertices, co): v.co = tuple(p)
newobj.data.update()
bpy.data.objects.remove(obj, do_unlink=True)
newobj.name = 'Mujer_Base_MPFB'
if not newobj.data.shape_keys:
    newobj.shape_key_add(name='Basis', from_mix=False)
for c in bpy.context.selected_objects: c.select_set(False)
newobj.select_set(True); bpy.context.view_layer.objects.active = newobj
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
lim = np.linalg.norm(delta, axis=1); reg = {'schema':'trazo.blender_baked_dose/1','base_vertices':int(len(base)),'max_delta_target_m':float(lim.max()),'changed_gt_1um':int((lim>1e-6).sum()),'dose':dose,'max_applied_m':float(lim.max()*dose),'medial_no_cross_margin_m':margin,'crossed_zero_before_clamp':crossed_pre,'clamped_vertices':clamped,'note':'Malla horneada evaluada; pierde shape keys en la copia, no en originales. Control opcional de no-cruce medial si margin>0. No valida R6.'}
Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('BAKE_DOSE_OK',json.dumps(reg,ensure_ascii=False))
