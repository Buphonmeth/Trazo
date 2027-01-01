import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(0,0,0))
ob=bpy.context.object; ob.name='BreastClothProbe'
rx,ry,rz=.095,.085,.100
for v in ob.data.vertices:
    ux,uy,uz=v.co
    low=max(0.0,-uz); up=max(0.0,uz)
    v.co.x=ux*rx*(1+.10*low-.20*up)
    v.co.y=uy*ry*(1+.06*low-.15*up)
    v.co.z=uz*rz*(1+.18*low-.035*up)
    v.co.z += .035  # interior origin time; object loc handles absolute later
ob.location=(0,0,1.12)
for p in ob.data.polygons: p.use_smooth=True
vg=ob.vertex_groups.new(name='pin')
for v in ob.data.vertices:
    # fijar la mitad trasera que se une al tórax (y local negativa)
    if v.co.y < -ry*.25 and v.co.z > rz*.10:
        vg.add([v.index],1.0,'REPLACE')
bpy.context.view_layer.objects.active=ob; ob.select_set(True)
mod=ob.modifiers.new('Cloth','CLOTH'); st=mod.settings
print('CLOTH_ATTRS', [a for a in dir(st) if 'pressure' in a or 'pin' in a or 'mass' in a or 'bending' in a or 'tension' in a or 'quality' in a or 'damping' in a])
st.quality=8; st.mass=2.2; st.air_damping=1.0
st.tension_stiffness=2.2; st.compression_stiffness=2.2; st.shear_stiffness=1.4; st.bending_stiffness=.15
st.vertex_group_mass='pin'; st.pin_stiffness=.65
st.use_pressure=True; st.use_pressure_volume=False; st.uniform_pressure_force=80.0; st.pressure_factor=1.0
mod.point_cache.frame_start=1; mod.point_cache.frame_end=110; mod.point_cache.use_disk_cache=False
bpy.context.view_layer.objects.active=ob; ob.select_set(True)
try:
    bpy.ops.ptcache.bake_all(bake=True)
    print('BAKED', mod.point_cache.info)
except Exception as ex: print('BAKE_FAIL', ex)
# light & camera
bpy.ops.object.light_add(type='AREA', location=(1.5,-2.0,2.2)); li=bpy.context.object; li.data.energy=180; li.data.size=1.5
import mathutils
li.rotation_euler=(math.radians(55),0,math.radians(35))
bpy.ops.object.camera_add(location=(0,-3.2,1.25)); cam=bpy.context.object; sc.camera=cam
cam.rotation_euler=(math.radians(90),0,0); cam.data.type='ORTHO'; cam.data.ortho_scale=.65
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=700; sc.render.resolution_y=700
sc.render.film_transparent=False
world=bpy.data.worlds.new('W'); sc.world=world; world.use_nodes=True; bg=world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.12,.13,.16,1); bg.inputs[1].default_value=.5
mat=bpy.data.materials.new('skin'); mat.use_nodes=True; bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(.78,.55,.43,1); bs.inputs['Roughness'].default_value=.6; ob.data.materials.append(mat)
for fr in (1,10,25,45,70,90,110):
    sc.frame_set(fr); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg)
    zs=[ev.matrix_world @ v.co for v in ev.data.vertices]
    print('FRAME',fr,'zmin',round(min(p.z for p in zs),4),'zmax',round(max(p.z for p in zs),4),'ymin',round(min(p.y for p in zs),4),'ymax',round(max(p.y for p in zs),4))
    if fr in (1,10,25,45,70,110):
        sc.render.filepath=f'C:/Users/Jesus/Documents/deepseek-harness/default-workspace/trazo/build/cloth_probe_{fr}.png'; bpy.ops.render.render(write_still=True)
print('DONE')








