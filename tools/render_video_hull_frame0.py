import bpy,os,math,numpy as np,bmesh
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=np.load(os.path.join(ROOT,'build','video_hull_frame0_mesh.npz')); verts=d['verts']; faces=[tuple(int(x) for x in f) for f in d['faces']]
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('Video_Hull_Mesh'); me.from_pydata(verts.tolist(),[],faces); me.update(); ob=bpy.data.objects.new('Video_Hull_Frame000',me); bpy.context.collection.objects.link(ob)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
mat=bpy.data.materials.new('Hull_Clay'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(.72,.72,.72,1); nt.links.new(em.outputs[0],out.inputs['Surface']); me.materials.append(mat)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_x=720; sc.render.resolution_y=720; sc.render.resolution_percentage=100; sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.04,.04,.04,1); sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.2
cd=bpy.data.cameras.new('Cam'); cam=bpy.data.objects.new('Cam',cd); bpy.context.collection.objects.link(cam); cd.type='ORTHO'; cd.ortho_scale=1.0; sc.camera=cam
def render(az,name):
 cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('HULL_RENDER',name,flush=True)
render(0,'video_hull_frame0_front.png'); render(90,'video_hull_frame0_side.png'); render(180,'video_hull_frame0_back.png'); render(35,'video_hull_frame0_threequarter.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_candidate.blend')); print('HULL_SAVED',flush=True)

