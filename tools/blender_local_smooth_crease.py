"""Trazo — Smooth localizado en el anillo de transición de la deformación de073.
Uso: blender -b cp073.blend -P tools/blender_local_smooth_crease.py -- out.blend reg.json iterations lambda mode(boundary|changed|all)
Hornea la geometría EVALUADA y aplica Laplaciano ligero solo alrededor de los vértices cambiados
respecto a la base008. No modifica los archivos de entrada; no valida R6.
"""
import bpy, sys, json, numpy as np
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]; outpath,regpath=argv[0],argv[1]; iters=int(argv[2]); lam=float(argv[3]); mode=argv[4] if len(argv)>4 else 'boundary'
obj=bpy.data.objects['Mujer_Base_MPFB']; dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); me=newme=bpy.data.meshes.new_from_object(oe, depsgraph=dg)
newobj=bpy.data.objects.new('TrazoSmooth',me); coll=obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection; coll.objects.link(newobj); newobj.matrix_world=obj.matrix_world.copy()
me.calc_loop_triangles(); co=np.array([list(v.co) for v in me.vertices],float); tris=np.array([tuple(t.vertices) for t in me.loop_triangles],int)
# vecinos por aristas de triángulos
adj=[set() for _ in range(len(co))]
for a,b,c in tris:
 adj[a].update((b,c)); adj[b].update((a,c)); adj[c].update((a,b))
base=np.load(Path(__file__).resolve().parents[1]/'build/sculpt_sessions/s01/cp008_eval_coords.npy').astype(float)
if len(base)!=len(co): raise SystemExit(f'base/eval mismatch {len(base)} {len(co)}')
changed=set(np.where(np.linalg.norm(co-base,axis=1)>1e-6)[0].tolist()); ring=set();
for i in changed: ring.update(adj[i])
if mode=='boundary': mask=ring-changed
elif mode=='changed': mask=changed
else: mask=changed|ring
orig=co.copy()
for _ in range(iters):
 newco=co.copy()
 for i in mask:
  ns=list(adj[i]); avg=co[ns].mean(axis=0); newco[i]=co[i]+lam*(avg-co[i])
 co=newco
for v,p in zip(newobj.data.vertices,co): v.co=tuple(p)
newobj.data.update()
name=obj.name; bpy.data.objects.remove(obj,do_unlink=True); newobj.name=name
for c in bpy.context.selected_objects: c.select_set(False)
newobj.select_set(True); bpy.context.view_layer.objects.active=newobj
if not newobj.data.shape_keys: newobj.shape_key_add(name='Basis',from_mix=False)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
d=np.linalg.norm(co-orig,axis=1); reg={'schema':'trazo.local_smooth_crease/1','iterations':iters,'lambda':lam,'mode':mode,'changed_from_base008':len(changed),'smoothed_vertices':len(mask),'max_move_m':float(d.max()),'mean_smoothed_move_m':float(d[list(mask)].mean()) if mask else 0.0,'note':'Laplaciano local sobre anillo de transición; malla horneada sin shape keys; no valida R6.'}; Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('LOCAL_SMOOTH_OK',json.dumps(reg,ensure_ascii=False))
