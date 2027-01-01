import bpy,bmesh,os,math
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_candidate.blend'))
ob=next(o for o in bpy.data.objects if o.type=='MESH'); me=ob.data
bm=bmesh.new(); bm.from_mesh(me); seen=set(); comps=[]
for v in bm.verts:
 if v.index in seen: continue
 stack=[v]; seen.add(v.index); vv=[]; ff=set()
 while stack:
  q=stack.pop(); vv.append(q); ff.update(f.index for f in q.link_faces)
  for e in q.link_edges:
   w=e.other_vert(q)
   if w.index not in seen: seen.add(w.index); stack.append(w)
 xs=[v.co.x for v in vv]; ys=[v.co.y for v in vv]; zs=[v.co.z for v in vv]
 comps.append({'verts':vv,'faces':list(ff),'bbox':(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs))})
print('COMPONENTS',len(comps),sorted([(len(c['verts']),len(c['faces'])) for c in comps],reverse=True)[:12],flush=True)
keep=max(comps,key=lambda c:len(c['verts'])); kill=[f for vv in bm.verts if False]
if len(comps)>1:
  killverts=[v for c in comps if c is not keep for v in c['verts']]; killfaces=[f for c in comps if c is not keep for f in c['faces']]; print('REMOVING',len(killverts),'verts',len(killfaces),'faces',flush=True); bmesh.ops.delete(bm,geom=killverts+killfaces,context='VERTS')
bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True); bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=0.35,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(me); bm.free(); me.update(); print('CLEAN_VERTS',len(me.vertices),'FACES',len(me.polygons),flush=True)
sc=bpy.context.scene; cam=sc.camera; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_x=720; sc.render.resolution_y=720; sc.render.resolution_percentage=100
def render(az,name):
 cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('CLEAN_RENDER',name,flush=True)
render(0,'video_hull_frame0_clean_front.png'); render(90,'video_hull_frame0_clean_side.png'); render(180,'video_hull_frame0_clean_back.png'); render(35,'video_hull_frame0_clean_threequarter.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_hull_frame0_clean_candidate.blend')); print('CLEAN_SAVED',flush=True)
