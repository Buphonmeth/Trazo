"""Trazo — indentación Crease-like localizada en el surco medial mamario.
Uso: blender -b checkpoint008.blend -P tools/blender_crease_groove_field.py -- out.blend reg.json depth_m sigma_x_m sigma_z_m
Parte de la malla EVALUADA, la hornea (pierde shape keys en la copia) y desplaza hacia dentro
solo los vértices frontales de la pared medial con peso gaussiano en x,z. No mueve x lateralmente.
No valida R6. Similar a Crease Brush aplicado solo al surco.
"""
import bpy, sys, json, math
import numpy as np
from pathlib import Path
argv = sys.argv[sys.argv.index('--') + 1:]
outpath, regpath = argv[0], argv[1]; depth = float(argv[2]); sx = float(argv[3]); sz = float(argv[4])
pinch = float(argv[6]) if len(argv) > 6 else 0.0
x0 = float(argv[7]) if len(argv) > 7 else 0.0
left_scale = float(argv[8]) if len(argv) > 8 else 1.0
right_scale = float(argv[9]) if len(argv) > 9 else 1.0
zc = float(argv[5]) if len(argv) > 5 else 1.17
obj = bpy.data.objects['Mujer_Base_MPFB']; dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg)
newme = bpy.data.meshes.new_from_object(oe, depsgraph=dg)
newobj = bpy.data.objects.new('TrazoCrease', newme); coll = obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection; coll.objects.link(newobj); newobj.matrix_world = obj.matrix_world.copy()
me = newobj.data; me.calc_loop_triangles(); co = np.array([list(v.co) for v in me.vertices], float); tris = np.array([tuple(t.vertices) for t in me.loop_triangles], int)
# normales de vértice ponderadas por área
tri = co[tris]; n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]); nn=np.zeros_like(co)
for k in range(3): np.add.at(nn, tris[:,k], n)
ln=np.linalg.norm(nn,axis=1); nn[ln>1e-12]/=ln[ln>1e-12,None]
# el frente de T3 está hacia -Y; asegurar orientación hacia fuera en la zona frontal
front = (co[:,1] < -0.04) & (co[:,2] > 1.02) & (co[:,2] < 1.32) & (np.abs(co[:,0]) < 0.12)
if front.any() and nn[front,1].mean() > 0: nn *= -1
w = np.exp(-0.5*((np.abs(co[:,0])-x0)/sx)**2 - 0.5*((co[:,2]-zc)/sz)**2)
w = w * np.where(co[:,0] >= 0.0, left_scale, right_scale)
w *= front
w[w < 0.05] = 0.0
co2 = co.copy(); co2 -= nn * (depth * w[:,None])
if pinch > 0:
    co2[:,0] -= np.sign(co[:,0]) * np.minimum(np.abs(co[:,0]), pinch * w)
for v,p in zip(newobj.data.vertices,co2): v.co=tuple(p)
newobj.data.update(); bpy.data.objects.remove(obj, do_unlink=True); newobj.name='Mujer_Base_MPFB'
for c in bpy.context.selected_objects: c.select_set(False)
newobj.select_set(True); bpy.context.view_layer.objects.active=newobj
if not newobj.data.shape_keys: newobj.shape_key_add(name='Basis', from_mix=False)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
d=np.linalg.norm(co2-co,axis=1); reg={'schema':'trazo.crease_groove_field/1','depth_m':depth,'pinch_m':pinch,'x0_abs_m':x0,'left_scale':left_scale,'right_scale':right_scale,'sigma_x_m':sx,'sigma_z_m':sz,'z_center_m':zc,'affected_vertices':int((w>0).sum()),'max_displacement_m':float(d.max()),'mean_affected_displacement_m':float(d[w>0].mean()) if (w>0).any() else 0.0,'note':'Indentación normal entrante gaussiana tipo Crease en surco medial; malla horneada sin 82 shape keys; no valida R6.'}; Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('CREASE_FIELD_OK',json.dumps(reg,ensure_ascii=False))
