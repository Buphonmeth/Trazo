"""Hornea detalles de piel (areolas/pezones, ombligo) de la referencia 04 en la textura UV de la malla MPFB 10x."""
import bpy, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_base_curve10.blend'))
body=bpy.data.objects['Mujer_Base_MPFB']; me=body.data; scene=bpy.context.scene; cam=scene.camera
# ProjUV = coordenadas de pantalla actuales de cada loop, para muestrear el decal desde la cámara.
if 'ProjUV' in me.uv_layers: me.uv_layers.remove(me.uv_layers['ProjUV'])
proj=me.uv_layers.new(name='ProjUV'); 
for l in me.loops:
    co=body.matrix_world @ me.vertices[l.vertex_index].co; p=world_to_camera_view(scene,cam,co); proj.data[l.index].uv=(p.x,p.y)
me.uv_layers['UVMap'].active=True; me.uv_layers['UVMap'].active_render=True
orig_path=os.path.join(os.environ['APPDATA'],'Blender Foundation','Blender','5.3','extensions','.user','user_default','mpfb','data','skins','young_caucasian_female','young_lightskinned_female_diffuse.png')
mat=bpy.data.materials.new('Horner_Detalles_Pixel'); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=1.0; nt.links.new(em.outputs[0],out.inputs['Surface'])
uv1=nt.nodes.new('ShaderNodeUVMap'); uv1.uv_map='UVMap'; oi=nt.nodes.new('ShaderNodeTexImage'); oi.image=bpy.data.images.load(orig_path); oi.interpolation='Linear'; oi.extension='EXTEND'; nt.links.new(uv1.outputs['UV'],oi.inputs['Vector'])
uv2=nt.nodes.new('ShaderNodeUVMap'); uv2.uv_map='ProjUV'; di=nt.nodes.new('ShaderNodeTexImage'); di.image=bpy.data.images.load(os.path.join(ROOT,'assets','textures','detalles_piel_ref04_torso_rgba.png')); di.interpolation='Cubic'; di.extension='CLIP'; di.image.alpha_mode='STRAIGHT'; nt.links.new(uv2.outputs['UV'],di.inputs['Vector'])
mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MIX'; nt.links.new(di.outputs['Alpha'],mix.inputs[0]); nt.links.new(oi.outputs['Color'],mix.inputs[1]); nt.links.new(di.outputs['Color'],mix.inputs[2]); nt.links.new(mix.outputs[0],em.inputs['Color'])
# Objetivo de bake 2048²: empieza con la textura difusa original para conservar el resto de la piel.
baked=bpy.data.images.new('MPFB_Detalles_Baked_2048',width=2048,height=2048,alpha=False); baked.filepath_raw=os.path.join(ROOT,'assets','textures','mpfb_base10_detalles_baked.png'); baked.file_format='PNG'
ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=baked; nt.nodes.active=ti; ti.select=True
me.materials.clear(); me.materials.append(mat)
for o in bpy.context.selected_objects: o.select_set(False)
body.select_set(True); bpy.context.view_layer.objects.active=body
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=1; scene.cycles.use_denoising=False
scene.render.bake.margin=8; scene.render.bake.use_clear=True
print('BAKE_START',flush=True); bpy.ops.object.bake(type='EMIT'); print('BAKE_DONE',flush=True); baked.save()
# Material final: imagen horneada sobre UVMap original (rota con la malla, no depende de cámara).
# Conservar el shader MPFB original (SSS, rugosidad, etc.) y sustituir SOLO su textura difusa por la horneada.
orig_mat=bpy.data.materials.get('Mujer_Base_MPFB.body')
group_node=orig_mat.node_tree.nodes.get('Mujer_Base_MPFB.body')
inner=group_node.node_tree if group_node else None
if inner is not None and inner.nodes.get('DiffuseTexture') is not None:
    inner.nodes['DiffuseTexture'].image=baked; print('DIFFUSE_PATCHED')
else:
    print('DIFFUSE_GROUP_NOT_FOUND')
me.materials.clear(); me.materials.append(orig_mat)
# renders: frontal y tres cuartos para comprobar que la textura está en la malla.
center=Vector((0,0,.78)); s=scene; s.render.image_settings.file_format='PNG'; s.cycles.samples=24; s.cycles.use_denoising=True
s.render.resolution_x=900; s.render.resolution_y=1200; s.render.resolution_percentage=100
def setcam(az):
    import math
    r=5.0; cam.location=center+Vector((math.sin(math.radians(az))*r,-math.cos(math.radians(az))*r,0)); cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
setcam(0); s.render.filepath=os.path.join(ROOT,'docs','media','3d','mpfb_detalles_baked_front.png'); bpy.ops.render.render(write_still=True)
setcam(32); s.render.filepath=os.path.join(ROOT,'docs','media','3d','mpfb_detalles_baked_threequarter.png'); bpy.ops.render.render(write_still=True)
setcam(0); s.render.filepath=os.path.join(ROOT,'build','mpfb_detalles_baked_front.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_base10_detalles_uv.blend')); print('BAKED_BLEND_SAVED')
