"""Trazo — adición de volumen y fusión orgánica por voxel remesh desde checkpoint_006.
Uso: blender -b cp006.blend -P tools/blender_additive_volume_voxel.py -- out.blend reg.json rx ry rz x0 y0 z0 voxel_m smooth_iter
Añade dos elipsoides nuevos (sin mover vértices originales), fusiona todo en una superficie
manifold por Voxel Remesh y aplica suavizado Laplaciano ligero. No usa Grab/radial scaling.
Puede perder shape keys/UV/face sets; es prototipo a evaluar, no candidato ni R6/R7.
"""
import bpy,sys,json,bmesh,time
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]; outpath,regpath=argv[0],argv[1]; rx,ry,rz=map(float,argv[2:5]); x0=float(argv[5]); y0=float(argv[6]); z0=float(argv[7]); voxel=float(argv[8]); smooth_iter=int(argv[9])
obj=bpy.data.objects['Mujer_Base_MPFB']; dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); me=bpy.data.meshes.new_from_object(oe,depsgraph=dg)
newobj=bpy.data.objects.new('TrazoAdditiveVoxelGrowth',me); coll=obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection; coll.objects.link(newobj); newobj.matrix_world=obj.matrix_world.copy()
bm=bmesh.new(); bm.from_mesh(me); before=(len(bm.verts),len(bm.faces))
for sign in (1.0,-1.0):
 ret=bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.0)
 for v in ret['verts']: v.co=Vector((x0*sign+v.co.x*rx,y0+v.co.y*ry,z0+v.co.z*rz))
bm.to_mesh(me); bm.free(); me.update()
for o in bpy.context.selected_objects: o.select_set(False)
newobj.select_set(True); bpy.context.view_layer.objects.active=newobj
me.remesh_voxel_size=voxel; me.use_remesh_preserve_volume=True
try: bpy.ops.object.voxel_remesh()
except Exception as exc: raise SystemExit('VOXEL_REMESH_FAILED '+repr(exc))
# suavizado ligero para integrar la unión
bm=bmesh.new(); bm.from_mesh(newobj.data)
for _ in range(smooth_iter): bmesh.ops.smooth_vert(bm,verts=list(bm.verts),use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(newobj.data); bm.free(); newobj.data.update()
for p in newobj.data.polygons: p.use_smooth=True
name=obj.name; bpy.data.objects.remove(obj,do_unlink=True); newobj.name=name
if not newobj.data.shape_keys: newobj.shape_key_add(name='Basis',from_mix=False)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
reg={'schema':'trazo.additive_volume_voxel/1','source':'checkpoint_006','method':'dos elipsoides nuevos fusionados por Voxel Remesh + suavizado Laplaciano ligero; no desplazamiento de vértices originales','ellipsoid_radii_m':[rx,ry,rz],'centers_m':[[x0,y0,z0],[-x0,y0,z0]],'ellipsoids_vol_each_L':4/3*3.141592653589793*rx*ry*rz*1000,'counts_before_union':list(before),'voxel_m':voxel,'smooth_iter':smooth_iter,'counts_after':[len(newobj.data.vertices),len(newobj.data.polygons)],'shapekeys':len(newobj.data.shape_keys.key_blocks) if newobj.data.shape_keys else 0,'uvlayers':len(newobj.data.uv_layers),'note':'Adición de volumen fusionada; prototipo sin validar. No R6/R7.'}; Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('ADDITIVE_VOXEL_OK',json.dumps(reg,ensure_ascii=False))
