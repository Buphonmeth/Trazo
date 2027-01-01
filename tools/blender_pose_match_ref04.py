"""Paso 2 del protocolo: posar MPFB 10x para coincidir con la referencia 04 y encuadrarla igual.
No toca textura. Guarda escena posada y render de control.
"""
import bpy, math, os
from mathutils import Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'build','rig_default_probe.blend'))
rig=bpy.data.objects['Mujer_Base_MPFB.rig']; scene=bpy.context.scene
for o in bpy.context.selected_objects:o.select_set(False)
rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='POSE')
def rot(name,axis,deg):
    pb=rig.pose.bones[name]; ang=math.radians(deg); M=pb.matrix.copy(); h=pb.head.copy(); R=Matrix.Rotation(ang,4,axis); pb.matrix=Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
# brazos junto al torso, como en la referencia 04
rot('upperarm02.L','Y',30); rot('upperarm02.R','Y',-30)
# sentada: muslos hacia delante/afuera, pantorrillas flexionadas
for s,sgn in (('L',1),('R',-1)):
    rot('upperleg02.'+s,'Y',-22*sgn); rot('upperleg02.'+s,'X',-68); rot('lowerleg02.'+s,'X',72)
bpy.ops.object.mode_set(mode='OBJECT')
# encuadre: referencia 920x1371; escala por ancho de hombros RTMW 424/177.8 y traslaciÃ³n por nariz
cam=scene.camera; old_ppw=cam.data.ortho_scale/1200.0
nose_world_x=cam.location.x + (450.0-450.0)*old_ppw
nose_world_z=cam.location.z + (600.0-163.1)*old_ppw
new_ppw=old_ppw*177.8/424.0
scene.render.resolution_x=920; scene.render.resolution_y=1371; scene.render.resolution_percentage=100
cam.data.ortho_scale=1371.0*new_ppw
cam.location.x=nose_world_x - (494.6-920.0/2)*new_ppw
cam.location.z=nose_world_z - (1371.0/2-281.0)*new_ppw
print('CAM',cam.location[:],cam.data.ortho_scale,'ppw',new_ppw)
scene.cycles.samples=24; scene.cycles.use_denoising=True; scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.join(ROOT,'docs','media','3d','mpfb_pose_ref04_front.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'assets','blender','mpfb_posed_ref04.blend'))
print('POSE_REF04_SAVED')


