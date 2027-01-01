"""Trazo — dilatación del campo SDF de la malla existente (sin elipsoides, sin desplazar vértices).
Uso: blender -b cp008.blend -P tools/blender_sdf_dilate_existing.py -- out.blend reg.json voxel_m offset_m smooth_iter
Geometry Nodes: Group Input Mesh -> Mesh to SDF Grid -> SDF Grid Offset(Distance=offset_m) -> Grid to Mesh -> suavizado ligero.
Prueba técnica GLOBAL sobre toda la malla; no está localizada a mama. Puede cambiar topología/UV/keys. No R6/R7.
"""
import bpy,sys,json,bmesh
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]; outpath,regpath=argv[0],argv[1]; voxel=float(argv[2]); offset=float(argv[3]); smooth_iter=int(argv[4]) if len(argv)>4 else 2
src=bpy.data.objects['Mujer_Base_MPFB']
source_name=Path(bpy.data.filepath).stem
ng=bpy.data.node_groups.new('TrazoSDFDilateExisting','GeometryNodeTree'); ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
gi=ng.nodes.new('NodeGroupInput'); go=ng.nodes.new('NodeGroupOutput'); m2s=ng.nodes.new('GeometryNodeMeshToSDFGrid'); off=ng.nodes.new('GeometryNodeSDFGridOffset'); g2m=ng.nodes.new('GeometryNodeGridToMesh')
m2s.inputs['Voxel Size'].default_value=voxel; m2s.inputs['Band Width'].default_value=4; off.inputs['Distance'].default_value=offset; g2m.inputs['Threshold'].default_value=0.0; g2m.inputs['Adaptivity'].default_value=0.0
print('SOCKETS',[(l.from_node.bl_idname,l.from_socket.name,l.to_node.bl_idname,l.to_socket.name) for l,a in [(n,None) for n in []]])
ng.links.new(gi.outputs['Geometry'],m2s.inputs['Mesh']); ng.links.new(m2s.outputs[0],off.inputs['Grid']); ng.links.new(off.outputs[0],g2m.inputs['Grid']); ng.links.new(g2m.outputs[0],go.inputs['Geometry'])
dg=bpy.context.evaluated_depsgraph_get(); oe=src.evaluated_get(dg); me=bpy.data.meshes.new_from_object(oe,depsgraph=dg)
newobj=bpy.data.objects.new('TrazoSDFDilate',me); coll=src.users_collection[0] if src.users_collection else bpy.context.scene.collection; coll.objects.link(newobj); newobj.matrix_world=src.matrix_world.copy()
mod=newobj.modifiers.new('TrazoSDFDilate','NODES'); mod.node_group=ng
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); oe2=newobj.evaluated_get(dg)
try: me2=bpy.data.meshes.new_from_object(oe2,depsgraph=dg)
except Exception as exc: raise SystemExit('SDF_EVAL_FAILED '+repr(exc))
new2=bpy.data.objects.new('TrazoSDFDilateOut',me2); coll.objects.link(new2); new2.matrix_world=src.matrix_world.copy()
if smooth_iter>0:
 bm=bmesh.new(); bm.from_mesh(me2)
 for _ in range(smooth_iter): bmesh.ops.smooth_vert(bm,verts=list(bm.verts),use_axis_x=True,use_axis_y=True,use_axis_z=True)
 bm.to_mesh(me2); bm.free(); me2.update()
for p in me2.polygons: p.use_smooth=True
new2.shape_key_add(name='Basis',from_mix=False)
name0=src.name
try: bpy.data.objects.remove(src,do_unlink=True)
except Exception: pass
new2.name=name0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(outpath).resolve()))
reg={'schema':'trazo.sdf_dilate_existing/1','source':source_name,'graph':['Group Input Mesh','Mesh to SDF Grid','SDF Grid Offset','Grid to Mesh','light Laplacian smooth'],'voxel_size_m':voxel,'offset_m':offset,'smooth_iter':smooth_iter,'vertices':len(me2.vertices),'polygons':len(me2.polygons),'uvlayers':len(me2.uv_layers),'note':'Dilatación SDF global de la superficie existente; sin elipsoides; prueba técnica no localizada a mama; topología reconstruida; no R6/R7.'}; Path(regpath).write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); print('SDF_DILATE_OK',json.dumps(reg,ensure_ascii=False))
