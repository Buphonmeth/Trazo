"""Añade UV real y textura del video frame0 al hull validado (sin cambiar geometría)."""
import bpy,os,math,numpy as np,bmesh
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=np.load(os.path.join(ROOT,'build','video_hull_frame0_mesh.npz')); verts=d['verts']; faces=[tuple(int(x) for x in f) for f in d['faces']]
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('Hull_Textured_Mesh'); me.from_pydata(verts.tolist(),[],faces); me.update(); ob=bpy.data.objects.new('Video_Hull_Frame000_Textured',me); bpy.context.collection.objects.link(ob)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
W,H=1280,720; cf,cs,cb=229.0,637.5,1061.0; uvl=me.uv_layers.new(name='UVMap')
for poly in me.polygons:
 n=poly.normal
 if abs(n.x)>abs(n.y)*1.15 and abs(n.x)>abs(n.z): mode='side'
 elif n.y>0: mode='back'
 else: mode='front'
 for li in poly.loop_indices:
  co=me.vertices[me.loops[li].vertex_index].co; px_y=H/2.0-co.z*H
  if mode=='side': px_x=cs+co.y*H
  elif mode=='back': px_x=cb-co.x*H
  else: px_x=cf+co.x*H
  uvl.data[li].uv=(px_x/(W-1),1.0-px_y/(H-1))
mat=bpy.data.materials.new('Video_Frame000_Pixeles'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); tex=nt.nodes.new('ShaderNodeTexImage'); img=bpy.data.images.load(os.path.join(ROOT,'build','video_frame_000.png')); img.colorspace_settings.name='sRGB'; tex.image=img; tex.extension='EXTEND'; tex.interpolation='Linear'; nt.links.new(tex.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs[0],out.inputs['Surface']); me.materials.append(mat)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_x=720; sc.render.resolution_y=720; sc.render.resolution_percentage=100; sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.04,.04,.04,1); sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.2
cd=bpy.data.cameras.new('Cam'); cam=bpy.data.objects.new('Cam',cd); bpy.context.collection.objects.link(cam); cd.type='ORTHO'; cd.ortho_scale=1.0; sc.camera=cam
def render(az,name):
 cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('UV_RENDER',name,flush=True)
render(0,'video_hull_frame0_uv_front.png'); render(90,'video_hull_frame0_uv_side.png'); render(180,'video_hull_frame0_uv_back.png'); render(35,'video_hull_frame0_uv_threequarter.png'); render(0,'video_hull_frame0_uv_front.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_textured_candidate.blend')); print('UV_SAVED',flush=True)
