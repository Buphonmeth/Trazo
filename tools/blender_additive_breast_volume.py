"""Trazo — adición real de volumen mamario (sin jalar vértices existentes).
Uso: blender -b cp008.blend -P tools/blender_additive_breast_volume.py -- out.blend reg.json rx ry rz [x0 y0 z0]
Crea dos elipsoides nuevos espejo (uno por mama) y los une con Boolean UNION EXACT a una copia
evaluada de la malla del cuerpo. No desplaza los vértices originales: la mama existente permanece
y se añade material volumétrico nuevo. Precaución: puede alterar topología/UV/shape keys y requerir
retopología; es prototipo, no validación R6/R7.
"""
import bpy,sys,json,bmesh
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]; outpath,regpath=argv[0],argv[1]; rx,ry,rz=map(float,argv[2:5]); x0=float(argv[5]) if len(argv)>5 else .065; y0=float(argv[6]) if len(argv)>6 else -.115; z0=float(argv[7]) if len(argv)>7 else 1.105
obj=bpy.data.objects['Mujer_Base_MPFB']; bpy.context.view_layer.objects.active=obj; obj.select_set(True); dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); body=bpy.data.meshes.new_from_object(oe,depsgraph=dg); body.name='TrazoAdditiveVolume_Body'
body_obj=bpy.data.objects.new('TrazoAdditiveVolume',body); coll=obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection; coll.objects.link(body_obj); body_obj.matrix_world=obj.matrix_world.copy(); 
for o in bpy.context.view_layer.objects: o.select_set(False)
body_obj.select_set(True); bpy.context.view_layer.objects.active=body_obj
counts=[]
for sign in (1.0,-1.0):
 bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.0)
 for v in bm.verts: v.co=Vector((x0*sign+v.co.x*rx,y0+v.co.y*ry,z0+v.co.z*rz))
 me=bpy.data.meshes.new('TrazoAdditiveEllipsoid'); bm.to_mesh(me); bm.free(); eo=bpy.data.objects.new('TrazoAdditiveEllipsoid',me); coll.objects.link(eo)
 mod=body_obj.modifiers.new('AddVolumeUnion','BOOLEAN'); mod.operation='UNION'; mod.solver='EXACT'; mod.object=eo
 try:
  bpy.context.view_layer.objects.active=body_obj; bpy.ops.object.modifier_apply(modifier=mod.name)
 except Exception as exc:
  raise SystemExit('BOOLEAN_ADD_FAILED '+repr(exc))
 counts.append([len(body_obj.data.vertices),len(body_obj.data.polygons)]); bpy.data.objects.remove(eo,do_unlink=True)
# reemplazar el objeto original solo en la copia de salida
name=obj.name; bpy.data.objects.remove(obj,do_unlink=True); body_obj.name=name
if not body_obj.data.shape_keys: body_obj.shape_key_add(name='Basis',from_mix=False)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
reg={'schema':'trazo.additive_breast_volume/1','method':'adición de dos elipsoides nuevos + Boolean UNION EXACT; no se desplazan vértices originales','ellipsoid_radii_m':[rx,ry,rz],'centers_m':[[x0,y0,z0],[-x0,y0,z0]],'volumes_added_per_ellipsoid_L':4/3*3.141592653589793*rx*ry*rz*1000,'union_counts_after_each':counts,'note':'Volumen añadido como geometría nueva; puede perder shape keys/UV y requerir retopología. No validado, no R6/R7.'}; Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('ADDITIVE_BREAST_OK',json.dumps(reg,ensure_ascii=False))
