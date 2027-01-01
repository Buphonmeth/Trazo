"""Candidato reconstructivo: malla de relieve desde la referencia maestra 04 y su depth map.
Silueta BiRefNet + profundidad Depth Anything V2 Small; UV real a los pÃ­xeles originales.
"""
import bpy, os, math, numpy as np
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
imgpath=os.path.join(ROOT,'docs','references','imagenes','elfa_poses','04_sentada_frontal_brazos_abajo.jpg')
mask=np.load(os.path.join(ROOT,'build','native_mask_ref04.npy')); dep=np.load(os.path.join(ROOT,'build','ref04_depth_smoothed.npy'))
H,W=mask.shape; step=2
# normalizar profundidad solo dentro de la silueta; mayor = mÃ¡s cerca
vals=dep[mask]; lo,hi=np.percentile(vals,[2,98]); dn=np.clip((dep-lo)/(hi-lo+1e-9),0,1)
wx=1.0; wy=0.0; wz=H/W; amp=0.30
rows=range(0,H,step); cols=range(0,W,step); R=len(list(rows)); C=len(list(cols)); print('GRID',R,C,R*C,flush=True)
verts=[]; uvs=[]; vmap=np.full((R,C),-1,np.int32)
for ri,y in enumerate(rows):
    for ci,x in enumerate(cols):
        vmap[ri,ci]=len(verts); verts.append(((x/(W-1)-0.5)*wx, -(dn[y,x]-0.5)*amp, (0.5-y/(H-1))*wz)); uvs.append((x/(W-1),1-y/(H-1)))
faces=[]; uvf=[]
for ri in range(R-1):
    for ci in range(C-1):
        if mask[rows[ri],cols[ci]] or mask[rows[ri],cols[ci+1]] or mask[rows[ri+1],cols[ci]] or mask[rows[ri+1],cols[ci+1]]:
            ids=(vmap[ri,ci],vmap[ri,ci+1],vmap[ri+1,ci+1],vmap[ri+1,ci]); faces.append(ids); uvf.extend(uvs[i] for i in ids)
print('FACES',len(faces),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('Ref04_Relieve_Malla'); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new('Ref04_Relieve',me); bpy.context.collection.objects.link(ob)
uvl=me.uv_layers.new(name='UVMap'); flat=np.array(uvf,dtype=np.float32).reshape(-1); uvl.data.foreach_set('uv',flat)
for p in me.polygons:p.use_smooth=True
mat=bpy.data.materials.new('Ref04_Pixeles_Originales'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); tex=nt.nodes.new('ShaderNodeTexImage'); img=bpy.data.images.load(os.path.join(ROOT,'assets','textures','ref04_relief_rgba_texture.png')); img.colorspace_settings.name='sRGB'; tex.image=img; tex.interpolation='Linear'; tex.extension='EXTEND'; nt.links.new(tex.outputs['Color'],em.inputs['Color']); mix=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(tex.outputs['Alpha'],mix.inputs[0]); nt.links.new(tr.outputs[0],mix.inputs[1]); nt.links.new(em.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs['Surface']); me.materials.append(mat)
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=8; scene.cycles.use_denoising=False; scene.render.resolution_x=W; scene.render.resolution_y=H; scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Mundo'); scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.07,.07,.07,1); scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.3
camd=bpy.data.cameras.new('Camara_Relieve'); cam=bpy.data.objects.new('Camara_Relieve',camd); bpy.context.collection.objects.link(cam); camd.type='ORTHO'; camd.ortho_scale=wz; cam.location=(0,-3,0); cam.rotation_euler=(math.radians(90),0,0); scene.camera=cam
scene.view_settings.view_transform='Standard'; scene.view_settings.look='None'; scene.render.image_settings.file_format='PNG'
def render(az,name):
    cam.location=(math.sin(math.radians(az))*3,-math.cos(math.radians(az))*3,0); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); scene.render.filepath=os.path.join(ROOT,'docs','media','3d',name); bpy.ops.render.render(write_still=True); print('RELIEF_RENDER',name,flush=True)
render(0,'ref04_relief_v3_front.png'); render(32,'ref04_relief_v3_threequarter.png'); render(0,'ref04_relief_v3_front.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','ref04_relief_v3_candidate.blend')); print('RELIEF_SAVED',flush=True)



