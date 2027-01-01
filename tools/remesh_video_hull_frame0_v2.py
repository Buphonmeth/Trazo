import bpy,bmesh,os,math
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_clean_candidate.blend'))
ob=next(o for o in bpy.data.objects if o.type=='MESH'); me=ob.data
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active=ob; ob.select_set(True)
try: me.remesh_voxel_size=0.006
except Exception as e: print('REMESH_ATTR_ERR',e,flush=True)
try: bpy.ops.object.voxel_remesh()
except Exception as e: print('REMESH_OP_ERR',e,flush=True)
me=ob.data; print('REMESH_COUNTS',len(me.vertices),len(me.polygons),flush=True)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=0.12,use_axis_x=True,use_axis_y=True,use_axis_z=True); bm.to_mesh(me); bm.free(); me.update(); print('REMESH_SMOOTHED',len(me.vertices),len(me.polygons),flush=True)
# asegurar material de arcilla de emisión
for p in me.polygons: p.use_smooth=True
sc=bpy.context.scene; cam=sc.camera; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_x=720; sc.render.resolution_y=720; sc.render.resolution_percentage=100
def render(az,name):
 cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('REMESH_RENDER',name,flush=True)
render(0,'video_hull_frame0_remesh_v2_front.png'); render(90,'video_hull_frame0_remesh_v2_side.png'); render(180,'video_hull_frame0_remesh_v2_back.png'); render(35,'video_hull_frame0_remesh_v2_threequarter.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_remesh_v2_candidate.blend')); print('REMESH_SAVED',flush=True)
