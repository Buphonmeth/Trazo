"""Trazo — muestreo multivista propio del modelo3D. Uso: blender -b file.blend -P script -- outdir"""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
outdir=Path(sys.argv[sys.argv.index('--')+1]); outdir.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene; obj=bpy.data.objects['Mujer_Base_MPFB']
for o in bpy.context.selected_objects: o.select_set(False)
obj.select_set(True); bpy.context.view_layer.objects.active=obj
bb=[obj.matrix_world@Vector(c) for c in obj.bound_box]; mn=Vector((min(v.x for v in bb),min(v.y for v in bb),min(v.z for v in bb))); mx=Vector((max(v.x for v in bb),max(v.y for v in bb),max(v.z for v in bb))); ctr=(mn+mx)/2; height=max(mx.z-mn.z,mx.y-mn.y,mx.x-mn.x)
mat=bpy.data.materials.new('TrazoReviewClay'); mat.use_nodes=True; bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(0.48,0.42,0.37,1); bs.inputs['Roughness'].default_value=.7; obj.data.materials.clear(); obj.data.materials.append(mat)
for p in obj.data.polygons: p.use_smooth=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=512; sc.render.resolution_y=640; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='None'
if sc.world is None: sc.world=bpy.data.worlds.new('World'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value=(0.09,0.10,0.12,1); bg.inputs['Strength'].default_value=.25
ld=bpy.data.lights.new('ReviewKey','AREA'); ld.energy=180; ld.size=3.5; lo=bpy.data.objects.new('ReviewKey',ld); sc.collection.objects.link(lo); lo.location=ctr+Vector((1.3,-2.0,1.4)); lo.rotation_euler=(ctr-lo.location).to_track_quat('-Z','Y').to_euler()
lf=bpy.data.lights.new('ReviewFill','AREA'); lf.energy=60; lf.size=4; lfo=bpy.data.objects.new('ReviewFill',lf); sc.collection.objects.link(lfo); lfo.location=ctr+Vector((-1.8,-1.0,0.0)); lfo.rotation_euler=(ctr-lfo.location).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('ReviewCam'); cam=bpy.data.objects.new('ReviewCam',cd); sc.collection.objects.link(cam); cd.type='ORTHO'; cd.ortho_scale=height*1.20; sc.camera=cam
azimuths=list(range(-180,180,15))
views=[(az,el) for el in [-25,0,25] for az in azimuths]+[(az,el) for el in [-40,40] for az in [-60,-30,0,30,60]]
for az,el in views:
 th=math.radians(az); e=math.radians(el); cam.location=ctr+Vector((math.sin(th)*3*math.cos(e),-math.cos(th)*3*math.cos(e),3*math.sin(e))); cam.rotation_euler=(ctr-cam.location).to_track_quat('-Z','Y').to_euler(); name=f'az{az:+04d}_el{el:+03d}'; sc.render.filepath=str(outdir/(name+'.png')); bpy.ops.render.render(write_still=True); print('MULTIVIEW',name)
