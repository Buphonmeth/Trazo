"""Crea un humano femenino adulto real con MPFB (MakeHuman para Blender)."""
from __future__ import annotations

import os
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "src", "main", "assets", "anatomia")
os.makedirs(OUT, exist_ok=True)

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

bpy.ops.wm.read_factory_settings(use_empty=True)
macro = TargetService.get_default_macro_info_dict()
macro.update({
    "gender": 0.0,       # mujer
    "age": 0.43,         # adulta joven
    "muscle": 0.42,
    "weight": 0.44,
    "proportions": 0.62,
    "height": 0.52,
    "cupsize": 0.42,
    "firmness": 0.50,
    "race": {"asian": 0.15, "caucasian": 0.70, "african": 0.15},
})
base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                 extra_vertex_groups=False, feet_on_ground=True,
                                 scale=0.1, macro_detail_dict=macro)
base.name = "Humano_Femenino_MPFB"
for p in base.data.polygons:
    p.use_smooth = True

# Materiales de estudio: cabeza en arcilla piel y cuerpo cubierto por un traje
# técnico gris. Nunca se renderiza el cuerpo desnudo.
def clay(name, rgb, rough=0.58):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.28
    return m

skin_mat = clay("PielEstudio", (0.42, 0.31, 0.26))
suit_mat = clay("TrajeTecnico", (0.12, 0.18, 0.24), 0.72)
base.data.materials.clear()
base.data.materials.append(skin_mat)
base.data.materials.append(suit_mat)
mw = base.matrix_world
for p in base.data.polygons:
    z = (mw @ p.center).z
    p.material_index = 0 if z >= 1.39 else 1

# Ojos y cabello muy simples para que el rostro se lea como persona.
def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0,
                                         location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(material)
    return ob

eye_white = clay("OjoBlanco", (0.80, 0.78, 0.73), 0.30)
eye_iris = clay("Iris", (0.10, 0.17, 0.19), 0.32)
hair_mat = clay("Cabello", (0.075, 0.050, 0.038), 0.62)
for sx in (-1, 1):
    sphere("Ojo", (sx * 0.034, -0.118, 1.436), (0.016, 0.011, 0.012), eye_white)
    sphere("Iris", (sx * 0.034, -0.128, 1.436), (0.007, 0.004, 0.007), eye_iris)
# Cabeza de maniquí de estudio: sin peluca improvisada que parezca un bulto.

# Suavizado de malla.
sub = base.modifiers.new("Subdivision", "SUBSURF")
sub.levels = 1
sub.render_levels = 1

# Altura y encuadre.
bpy.context.view_layer.update()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for corner in base.bound_box:
    c = base.matrix_world @ Vector(corner)
    mn.x, mn.y, mn.z = min(mn.x, c.x), min(mn.y, c.y), min(mn.z, c.z)
    mx.x, mx.y, mx.z = max(mx.x, c.x), max(mx.y, c.y), max(mx.z, c.z)
center = (mn + mx) * 0.5
height = mx.z - mn.z
print("MPFB_BOUNDS", tuple(mn), tuple(mx), "height", height)

# Suelo.
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, mn.z))
floor = bpy.context.object
fmat = bpy.data.materials.new("Papel")
fmat.use_nodes = True
fb = fmat.node_tree.nodes.get("Principled BSDF")
fb.inputs["Base Color"].default_value = (0.55, 0.50, 0.42, 1.0)
fb.inputs["Roughness"].default_value = 0.9
floor.data.materials.append(fmat)

# Cámara ortográfica.
cam_data = bpy.data.cameras.new("Camara")
cam = bpy.data.objects.new("Camara", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (center.x + 0.45, center.y - 5.0, center.z + 0.15)
cam.rotation_euler = (Vector((center.x, center.y, center.z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_data.type = "ORTHO"
cam_data.ortho_scale = height * 1.10
bpy.context.scene.camera = cam

def area(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.shape = "DISK"
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector((0, 0, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob

area("Key", (-2.2, -3.0, center.z + 1.2), 250, 2.4, (1.0, 0.94, 0.86))
area("Fill", (2.4, -1.8, center.z + 0.5), 90, 2.2, (0.78, 0.88, 1.0))
area("Rim", (0.8, 2.4, center.z + 1.0), 160, 1.5, (1.0, 0.95, 0.86))

world = bpy.data.worlds.new("Mundo")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.33, 0.31, 0.28, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
bpy.context.scene.world = world

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.filepath = os.path.join(OUT, "humano_femenino.png")

blend = os.path.join(ROOT, "assets", "blender", "humano_femenino_mpfb.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.render.render(write_still=True)
print("HUMAN_RENDER", scene.render.filepath)
