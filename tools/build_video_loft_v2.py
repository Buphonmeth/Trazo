"""Malla de volumen inicial desde el triptych del video (frame25): secciones elípticas + UV real."""
import bpy, os, math, numpy as np
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frame=os.path.join(ROOT,'build','video_ref','ref_frame_1_25.png'); mask=np.load(os.path.join(ROOT,'build','video_mask_025.npy')).astype(bool)
H,W=mask.shape; panels={'front':(67,448),'side':(521,779),'back':(877,1221)}; unit=1.0/H; SEG=64; rows=list(range(0,H,2)); good=[]
def row_runs(y,a,b):
    xs=np.where(mask[y,a:b])[0]+a; runs=[]
    if len(xs)==0:return runs
    st=int(xs[0]); pr=int(xs[0])
    for x in xs[1:]:
        x=int(x)
        if x>pr+1: runs.append((st,pr)); st=x
        pr=x
    runs.append((st,pr)); return runs
for y in rows:
    rr={}
    for k,(a,b) in panels.items():
        runs=row_runs(y,a,b)
        if not runs: break
        c=(a+b)/2.0; containing=[r for r in runs if r[0]<=c<=r[1]]
        if containing: pick=containing[0]
        else:
            near=[r for r in runs if min(abs(r[0]-c),abs(r[1]-c))<0.28*(b-a)]
            if near: pick=(min(r[0] for r in near),max(r[1] for r in near))
            else: pick=max(runs,key=lambda r:r[1]-r[0])
        rr[k]=pick
    if len(rr)==3: good.append((y,rr))
print('ROWS',len(good),flush=True)
verts=[]; uvf=[]; faces=[]
for ri,(y,r) in enumerate(good):
    fx0,fx1=r['front']; sx0,sx1=r['side']; bx0,bx1=r['back']; wf=fx1-fx0+1; ws=sx1-sx0+1; wb=bx1-bx0+1; cf=(fx0+fx1)/2; cb=(bx0+bx1)/2; z=(H/2-y)*unit
    for s in range(SEG):
        th=2*math.pi*s/SEG; x=(wf/2)*math.cos(th)*unit; y_world=(ws/2)*math.sin(th)*unit; verts.append((x,y_world,z))
for ri in range(len(good)-1):
    for s in range(SEG):
        a0=ri*SEG+s; a1=ri*SEG+(s+1)%SEG; b0=(ri+1)*SEG+s; b1=(ri+1)*SEG+(s+1)%SEG; faces.append((a0,a1,b1,b0))
# UV por loop: cara frontal en mitad delantera (sin θ<=0); mitad trasera usa panel back
uvs_per=[]
for ri in range(len(good)-1):
    y0,r0=good[ri]; y1,r1=good[ri+1]
    def uv_at(ri,s,y):
        y,rr=good[ri]; th=2*math.pi*s/SEG; fx0,fx1=rr['front']; bx0,bx1=rr['back']; wf=fx1-fx0+1; wb=bx1-bx0+1
        if math.sin(th)<=1e-9: u=( (fx0+fx1)/2 + (wf/2)*math.cos(th) )/(W-1)
        else: u=( (bx0+bx1)/2 + (wb/2)*math.cos(th) )/(W-1)
        return (u,1.0-y/(H-1))
    for s in range(SEG):
        uvs_per.append(uv_at(ri,s,y0)); uvs_per.append(uv_at(ri,(s+1)%SEG,y0)); uvs_per.append(uv_at(ri+1,(s+1)%SEG,y1)); uvs_per.append(uv_at(ri+1,s,y1))
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('Video_Loft_Mesh'); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new('Video_Loft_Frame25',me); bpy.context.collection.objects.link(ob); uvl=me.uv_layers.new(name='UVMap'); 
for i,uv in enumerate(uvs_per): uvl.data[i].uv=uv
for p in me.polygons:p.use_smooth=True
mat=bpy.data.materials.new('Video_Pixeles_Originales'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); tex=nt.nodes.new('ShaderNodeTexImage'); img=bpy.data.images.load(frame); img.colorspace_settings.name='sRGB'; tex.image=img; tex.extension='EXTEND'; tex.interpolation='Linear'; nt.links.new(tex.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs[0],out.inputs['Surface']); me.materials.append(mat)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='PNG'; sc.render.resolution_x=512; sc.render.resolution_y=720; sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Mundo'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.07,.07,.07,1); sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.3
cd=bpy.data.cameras.new('Camara'); cam=bpy.data.objects.new('Camara',cd); bpy.context.collection.objects.link(cam); cd.type='ORTHO'; cd.ortho_scale=1.0; sc.camera=cam
def render(az,name):
    cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('LOFT_RENDER',name,flush=True)
render(0,'video_loft_v2_front.png'); render(90,'video_loft_v2_side.png'); render(180,'video_loft_v2_back.png'); render(0,'video_loft_v2_front.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','video_loft_v2_candidate.blend')); print('LOFT_SAVED',flush=True)
