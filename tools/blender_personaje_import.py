"""Importa al OBJ exportado por el builder Kotlin de Personaje-3d y lo renderiza.

Uso: blender --background --python tools/blender_personaje_import.py -- natural
"""
from __future__ import annotations

import os
import sys
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name = "natural"
if "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    if a:
        name = a[0]
obj_path = os.path.join(ROOT, "build", "personaje3d", f"personaje_{name}.obj")
if not os.path.isfile(obj_path):
    obj_path = os.path.join(ROOT, "build", "personaje3d", "personaje_natural.obj")
OUT = os.path.join(ROOT, "app", "src", "main", "assets", "anatomia")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj_path, forward_axis="NEGATIVE_Z", up_axis="Y")
objs = [o for o in bpy.context.selected_objects if o.type == "MESH"]
print("IMPORTED", [(o.name, len(o.data.vertices), len(o.data.polygons)) for o in objs])
if not objs:
    raise SystemExit("No OBJ geometry")

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for o in objs:
    for p in o.data.polygons:
        p.use_smooth = True
    for c in o.bound_box:
        v = o.matrix_world @ Vector(c)
        mn.x, mn.y, mn.z = min(mn.x, v.x), min(mn.y, v.y), min(mn.z, v.z)
        mx.x, mx.y, mx.z = max(mx.x, v.x), max(mx.y, v.y), max(mx.z, v.z)
print("BOUNDS", tuple(mn), tuple(mx))
center = (mn + mx) * 0.5
h = mx.z - mn.z

mat = bpy.data.materials.new("ArcillaEstudio")
mat.use_nodes = True
b = mat.node_tree.nodes.get("Principled BSDF")
b.inputs["Base Color"].default_value = (0.46, 0.39, 0.33, 1.0)
b.inputs["Roughness"].default_value = 0.66
b.inputs["Specular IOR Level"].default_value = 0.28
for o in objs:
    o.data.materials.clear()
    o.data.materials.append(mat)

bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, mn.z))
floor = bpy.context.object
fmat = bpy.data.materials.new("Papel")
fmat.use_nodes = True
fb = fmat.node_tree.nodes.get("Principled BSDF")
fb.inputs["Base Color"].default_value = (0.48, 0.44, 0.38, 1.0)
fb.inputs["Roughness"].default_value = 0.9
floor.data.materials.append(fmat)

cam_data = bpy.data.cameras.new("Camara")
cam = bpy.data.objects.new("Camara", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (center.x + 0.50, center.y - 5.0, center.z + 0.15)
cam.rotation_euler = (Vector((center.x, center.y, center.z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_data.type = "ORTHO"
cam_data.ortho_scale = h * 1.12
bpy.context.scene.camera = cam

def area(nm, loc, energy, size, color):
    ld = bpy.data.lights.new(nm, "AREA")
    ld.energy = energy
    ld.shape = "DISK"
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(nm, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

area("Key", (-2.2, -3.0, center.z + 1.2), 250, 2.4, (1.0, 0.94, 0.86))
area("Fill", (2.4, -1.8, center.z + 0.5), 90, 2.2, (0.78, 0.88, 1.0))
area("Rim", (0.8, 2.4, center.z + 1.0), 160, 1.5, (1.0, 0.95, 0.86))

world = bpy.data.worlds.new("Mundo")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.30, 0.28, 0.25, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
bpy.context.scene.world = world

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 28
scene.cycles.use_denoising = True
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.filepath = os.path.join(OUT, f"p3d_{name}.png")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "assets", "blender", f"personaje3d_{name}.blend"))
bpy.ops.render.render(write_still=True)
print("P3D_RENDER", scene.render.filepath)
