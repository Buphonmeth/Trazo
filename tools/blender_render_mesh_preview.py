"""Render sencillo de tres vistas de una malla Blender. Uso: blender -b file.blend -P script -- outdir"""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
outdir = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else Path("preview")
outdir.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
obj = next(o for o in sc.objects if o.type == 'MESH')
# bounds world
bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
ctr = (mn + mx) / 2; height = max(mx.z - mn.z, mx.y - mn.y, mx.x - mn.x)
# material gris arcilla
mat = bpy.data.materials.new("TrazoClay"); mat.use_nodes = True
bs = mat.node_tree.nodes.get("Principled BSDF")
if bs:
    bs.inputs["Base Color"].default_value = (0.62, 0.56, 0.50, 1)
    bs.inputs["Roughness"].default_value = 0.8
obj.data.materials.clear(); obj.data.materials.append(mat)
for p in obj.data.polygons: p.use_smooth = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.render.resolution_x = 640; sc.render.resolution_y = 800; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
if sc.world is None: sc.world = bpy.data.worlds.new("World")
sc.world.use_nodes = True; bg = sc.world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.08,0.09,0.11,1); bg.inputs['Strength'].default_value = 0.8
# luz de área cerca de cámara
ld = bpy.data.lights.new("Key", 'AREA'); ld.energy = 450; ld.size = 3.0
lo = bpy.data.objects.new("Key", ld); sc.collection.objects.link(lo); lo.location = ctr + Vector((1.2, -1.8, 1.2)); lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z','Y').to_euler()
cd = bpy.data.cameras.new("PreviewCam"); cam = bpy.data.objects.new("PreviewCam", cd); sc.collection.objects.link(cam); cd.type = 'ORTHO'; cd.ortho_scale = height * 1.18; sc.camera = cam
for az, name in [(0, "front"), (90, "side"), (180, "back")]:
    th = math.radians(az); cam.location = ctr + Vector((math.sin(th)*3, -math.cos(th)*3, 0)); cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath = str(outdir / f"wip_preview_{name}.png"); bpy.ops.render.render(write_still=True); print("PREVIEW_RENDER", name)
