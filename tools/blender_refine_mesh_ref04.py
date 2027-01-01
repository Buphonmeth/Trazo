"""Deforma la malla posada para acercarla a la silueta 04 (TPS 2D sobre hombros, cadera y nariz)."""
import bpy, os, numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_posed_ref04.blend'))
body=bpy.data.objects['Mujer_Base_MPFB']; rig=bpy.data.objects['Mujer_Base_MPFB.rig']; scene=bpy.context.scene; cam=scene.camera; W,H=920,1371
# Aplicar armature: la deformación se hace ya sobre la superficie posada.
for o in bpy.context.selected_objects:o.select_set(False)
body.select_set(True); bpy.context.view_layer.objects.active=body
bpy.ops.object.convert(target='MESH'); body=bpy.context.view_layer.objects.active; print('MESH',body.name,len(body.data.vertices),'mods',[(m.type) for m in body.modifiers])
# correspondencias en px (actual -> referencia objetivo)
cur=np.array([[494.6,281.0],[703.3,545.3],[279.2,552.1],[647.7,1240.5],[336.1,1240.5]],float) # nariz, hombros L/R, caderas L/R
tgt=np.array([[494.6,281.0],[696.7,509.5],[272.7,486.3],[640.3,1205.0],[355.5,1238.1]],float)
def tps_eval(x,y):
    N=len(cur); K=np.zeros((N,N)); 
    for i in range(N):
        for j in range(N):
            r2=((cur[i]-cur[j])**2).sum(); K[i,j]=r2*np.log(r2+1e-9) if r2>0 else 0
    K+=np.eye(N)*5.0
    P=np.c_[np.ones(N),cur]; A=np.zeros((N+3,N+3)); A[:N,:N]=K; A[:N,N:]=P; A[N:,:N]=P.T
    rhs=np.zeros((N+3,2)); rhs[:N]=tgt
    sol=np.linalg.solve(A,rhs); w=sol[:N]; a=sol[N:]
    r2=((cur-np.array([x,y]))**2).sum(axis=1); U=np.where(r2>0,r2*np.log(r2+1e-9),0); return np.array([1,x,y])@a + U@w
ppw=cam.data.ortho_scale/H; n=0
for v in body.data.vertices:
    world=body.matrix_world @ v.co; p=world_to_camera_view(scene,cam,world); px,py=p.x*W,(1-p.y)*H; q=tps_eval(px,py); dx,dy=q[0]-px,q[1]-py
    if abs(dx)+abs(dy)>1e-4:
        world.x+=dx*ppw; world.z-=dy*ppw; v.co=body.matrix_world.inverted() @ world; n+=1
body.data.update(); print('DEFORMED',n,'verts')
scene.cycles.samples=24; scene.render.filepath=os.path.join(ROOT,'docs','media','3d','mpfb_refine_ref04_v1.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_refined_ref04.blend')); print('REFINED_SAVED')
