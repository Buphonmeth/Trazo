"""Añade UV real y textura del video frame0 al hull validado (sin cambiar geometría)."""
import bpy,os,math,numpy as np,bmesh
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=np.load(os.path.join(ROOT,'build','video_hull_frame0_mesh.npz')); verts=d['verts']; faces=[tuple(int(x) for x in f) for f in d['faces']]
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('Hull_Textured_Mesh'); me.from_pydata(verts.tolist(),[],faces); me.update(); ob=bpy.data.objects.new('Video_Hull_Frame000_Textured',me); bpy.context.collection.objects.link(ob)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
W,H=1280,720; cf,cs,cb=229.0,637.5,1061.0; uvl=me.uv_layers.new(name='UVMap')
from mathutils.bvhtree import BVHTree
bvh=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons],all_triangles=False)
W,H=1280,720; cf,cs,cb=229.0,637.5,1061.0
views=[('front',Vector((0,-1,0))),('side',Vector((1,0,0))),('back',Vector((0,1,0)))]
nvis=0; nun=0
for poly in me.polygons:
 n=poly.normal.copy(); c=poly.center.copy(); best=None
 for mode,d in views:
  score=n.dot(d)
  if score<=0.02: continue
  origin=c+n*0.0008
  hit=bvh.ray_cast(origin,d,2.0)
  visible=(hit[0] is None) or (hit[3] is None) or (hit[3]>1.0)
  if visible and (best is None or score>best[2]): best=(mode,d,score)
 if best is None:
  poly.material_index=1; nun+=1
  for li in poly.loop_indices: uvl.data[li].uv=(0.0,0.0)
  continue
 nvis+=1; mode=best[0]
 for li in poly.loop_indices:
  co=me.vertices[me.loops[li].vertex_index].co; px_y=H/2.0-co.z*H
  if mode=='side': px_x=cs+co.y*H
  elif mode=='back': px_x=cb-co.x*H
  else: px_x=cf+co.x*H
  uvl.data[li].uv=(px_x/(W-1),1.0-px_y/(H-1))
print('VISIBLE_FACES',nvis,'UNTEXTURED',nun,flush=True)
mat=bpy.data.materials.new('Video_Frame000_Pixeles'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); tex=nt.nodes.new('ShaderNodeTexImage'); img=bpy.data.images.load(os.path.join(ROOT,'build','video_frame_000.png')); img.colorspace_settings.name='sRGB'; tex.image=img; tex.extension='EXTEND'; tex.interpolation='Linear'; nt.links.new(tex.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs[0],out.inputs['Surface']); me.materials.append(mat)
neutral=bpy.data.materials.new('Neutral_sin_vista'); neutral.use_nodes=True; nt2=neutral.node_tree; nt2.nodes.clear(); o2=nt2.nodes.new('ShaderNodeOutputMaterial'); e2=nt2.nodes.new('ShaderNodeEmission'); e2.inputs['Color'].default_value=(.18,.18,.20,1); nt2.links.new(e2.outputs[0],o2.inputs['Surface']); me.materials.append(neutral)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_x=720; sc.render.resolution_y=720; sc.render.resolution_percentage=100; sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.04,.04,.04,1); sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.2
cd=bpy.data.cameras.new('Cam'); cam=bpy.data.objects.new('Cam',cd); bpy.context.collection.objects.link(cam); cd.type='ORTHO'; cd.ortho_scale=1.0; sc.camera=cam
def render(az,name):
 cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('UV_RENDER',name,flush=True)
render(0,'video_hull_frame0_uvmv_front.png'); render(90,'video_hull_frame0_uvmv_side.png'); render(180,'video_hull_frame0_uvmv_back.png'); render(35,'video_hull_frame0_uvmv_threequarter.png'); render(0,'video_hull_frame0_uvmv_front.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_uvmultiview_candidate.blend')); print('UV_SAVED',flush=True)
