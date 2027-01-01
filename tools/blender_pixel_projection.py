"""Prueba de transferencia píxel-a-píxel: proyecta textura de referencia 04 sobre torso MPFB 10x.
No es una textura UV multicámara; es un calco frontal en espacio de pantalla, limitado al torso.
"""
import bpy, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_base_curve10.blend'))
body=bpy.data.objects.get('Mujer_Base_MPFB')
assert body
tex=os.path.join(ROOT,'assets','textures','proyeccion_ref04_900x1200.png')
mat=bpy.data.materials.new('Proyeccion_Pixel_Ref04'); mat.use_nodes=True
nt=mat.node_tree; nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial'); out.location=(420,0)
bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.location=(100,0)
im=nt.nodes.new('ShaderNodeTexImage'); im.location=(-250,0); img=bpy.data.images.load(tex); im.image=img; im.interpolation='Cubic'; im.extension='EXTEND'; img.colorspace_settings.name='sRGB'
tc=nt.nodes.new('ShaderNodeTexCoord'); tc.location=(-500,0)
nt.links.new(tc.outputs['Window'], im.inputs['Vector']); nt.links.new(im.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
bs.inputs['Roughness'].default_value=.55
if 'Specular IOR Level' in bs.inputs: bs.inputs['Specular IOR Level'].default_value=.32
# solo polígonos del torso: ventana Z y ancho X, brazos fuera.
body.data.materials.append(mat); midx=len(body.data.materials)-1; n=0
mw=body.matrix_world
for p in body.data.polygons:
    c=mw @ p.center
    if .78 < c.z < 1.29 and abs(c.x) < .235:
        p.material_index=midx; n+=1
print('PROJECTED_POLYGONS',n,'of',len(body.data.polygons))
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=24; s.cycles.use_denoising=True
s.render.resolution_x=900; s.render.resolution_y=1200; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.join(ROOT,'docs','media','3d','mpfb_pixel_projection_front.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_texture_projection_front.blend'))
print('PROJECTION_RENDER',s.render.filepath)
