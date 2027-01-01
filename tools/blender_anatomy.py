"""Genera el maniquí anatómico 3D en Blender y lo renderiza para la app.

Uso:
    blender --background --python tools/blender_anatomy.py
"""
from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "app", "src", "main", "assets", "anatomia")
BLEND_DIR = os.path.join(ROOT, "assets", "blender")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(BLEND_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)

# Articulaciones en metros. X derecha, Z arriba, Y profundidad (cámara en -Y).
J = {
    "pelvis": (0.00, 0.00, 0.96),
    "waist": (0.00, 0.00, 1.10),
    "ribs": (0.00, 0.00, 1.28),
    "chest": (0.00, 0.00, 1.43),
    "neck": (0.00, 0.00, 1.54),
    "head": (0.00, -0.01, 1.69),
    "head_top": (0.00, -0.01, 1.78),
    "sh_l": (-0.215, 0.00, 1.47),
    "el_l": (-0.375, -0.06, 1.18),
    "wr_l": (-0.570, -0.17, 0.98),
    "hand_l": (-0.635, -0.21, 0.91),
    "sh_r": (0.215, 0.00, 1.46),
    "el_r": (0.355, 0.04, 1.17),
    "wr_r": (0.420, -0.02, 0.90),
    "hand_r": (0.445, -0.04, 0.82),
    "hip_l": (-0.105, 0.00, 0.93),
    "knee_l": (-0.175, -0.15, 0.51),
    "ank_l": (-0.305, -0.30, 0.085),
    "toe_l": (-0.385, -0.415, 0.025),
    "hip_r": (0.105, 0.00, 0.93),
    "knee_r": (0.145, 0.115, 0.50),
    "ank_r": (0.270, 0.255, 0.085),
    "toe_r": (0.335, 0.365, 0.025),
}

EDGES = [
    ("pelvis", "waist"), ("waist", "ribs"), ("ribs", "chest"),
    ("chest", "neck"), ("neck", "head"), ("head", "head_top"),
    ("chest", "sh_l"), ("sh_l", "el_l"), ("el_l", "wr_l"), ("wr_l", "hand_l"),
    ("chest", "sh_r"), ("sh_r", "el_r"), ("el_r", "wr_r"), ("wr_r", "hand_r"),
    ("pelvis", "hip_l"), ("hip_l", "knee_l"), ("knee_l", "ank_l"),
    ("ank_l", "toe_l"),
    ("pelvis", "hip_r"), ("hip_r", "knee_r"), ("knee_r", "ank_r"),
    ("ank_r", "toe_r"),
]

# Radio de la piel (rx, ry) por articulación.
RAD = {
    "pelvis": (0.155, 0.125), "waist": (0.125, 0.100),
    "ribs": (0.155, 0.115), "chest": (0.205, 0.140),
    "neck": (0.055, 0.052), "head": (0.100, 0.115),
    "head_top": (0.055, 0.060),
    "sh_l": (0.090, 0.085), "el_l": (0.068, 0.065),
    "wr_l": (0.042, 0.045), "hand_l": (0.050, 0.025),
    "sh_r": (0.090, 0.085), "el_r": (0.068, 0.065),
    "wr_r": (0.042, 0.045), "hand_r": (0.050, 0.025),
    "hip_l": (0.100, 0.095), "knee_l": (0.064, 0.062),
    "ank_l": (0.036, 0.038), "toe_l": (0.045, 0.025),
    "hip_r": (0.100, 0.095), "knee_r": (0.064, 0.062),
    "ank_r": (0.036, 0.038), "toe_r": (0.045, 0.025),
}

names = list(J.keys())
idx = {n: i for i, n in enumerate(names)}
mesh = bpy.data.meshes.new("AnatomiaMesh")
mesh.from_pydata([J[n] for n in names], [(idx[a], idx[b]) for a, b in EDGES], [])
mesh.update()
obj = bpy.data.objects.new("Maniqui_Anatomico", mesh)
bpy.context.collection.objects.link(obj)

# Skin modifier.
skin = obj.modifiers.new("Skin", "SKIN")
skin.use_smooth_shade = True
if not mesh.skin_vertices:
    bm = bpy.context.evaluated_depsgraph_get()  # asegura datos
layer = mesh.skin_vertices[0].data
for i, n in enumerate(names):
    rx, ry = RAD[n]
    layer[i].radius = (rx, ry)
    layer[i].use_root = n == "pelvis"
    layer[i].use_loose = False

subd = obj.modifiers.new("Subdivision", "SUBSURF")
subd.levels = 3
subd.render_levels = 3
subd.subdivision_type = "CATMULL_CLARK"

# Aplicar modificadores para que el render y el .blend queden limpios.
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.modifier_apply(modifier=skin.name)
bpy.ops.object.modifier_apply(modifier=subd.name)
bpy.ops.object.shade_smooth()

# Material: arcilla técnica gris-azulada mate (maniquí de estudio).
mat = bpy.data.materials.new("ArcillaTecnica")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.20, 0.27, 0.32, 1.0)
bsdf.inputs["Roughness"].default_value = 0.58
bsdf.inputs["Specular IOR Level"].default_value = 0.34
obj.data.materials.append(mat)

# Volúmenes articulares y extremidades: el maniquí deja de ser un tubo liso.
def sphere(name, loc, scale, rot=None, mat_use=mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0,
                                         location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    if rot is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rot
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(mat_use)
    return ob

# Sin esferas en las articulaciones: en 3D se leían como bultos ajenos al cuerpo.
# El maniquí mantiene la silueta lisa de arcilla.

# Palmas y pies en volumen, orientados por el eje de la extremidad.
for wr, hand in (("wr_l", "hand_l"), ("wr_r", "hand_r")):
    a, b = Vector(J[wr]), Vector(J[hand])
    d = (b - a)
    q = d.to_track_quat("Z", "Y")
    sphere("Manos_" + hand, a + d * 0.62, (0.047, 0.030, 0.088), q)
    # Pulgar y dedos muy simplificados.
    perp = d.cross(Vector((0, 1, 0))).normalized()
    sphere("Dedo_" + hand, a + d * 1.12 + perp * 0.018,
           (0.025, 0.020, 0.058), q)

for ank, toe in (("ank_l", "toe_l"), ("ank_r", "toe_r")):
    a, b = Vector(J[ank]), Vector(J[toe])
    d = b - a
    q = d.to_track_quat("Z", "Y")
    sphere("Pie_" + toe, a + d * 0.56, (0.045, 0.034, 0.092), q)

# Suelo de papel cálido.
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
floor = bpy.context.object
floor.name = "Papel"
fmat = bpy.data.materials.new("Papel")
fmat.use_nodes = True
fb = fmat.node_tree.nodes.get("Principled BSDF")
fb.inputs["Base Color"].default_value = (0.72, 0.68, 0.58, 1.0)
fb.inputs["Roughness"].default_value = 0.90
floor.data.materials.append(fmat)

# Cámara ortográfica frontal ligeramente 3/4.
cam_data = bpy.data.cameras.new("Camara")
cam = bpy.data.objects.new("Camara", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0.55, -5.2, 1.25)
target = Vector((0.0, 0.0, 0.91))
direction = target - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam_data.type = "ORTHO"
cam_data.ortho_scale = 2.02
bpy.context.scene.camera = cam

# Luces suaves de estudio.
def area(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.shape = "DISK"
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob

area("Key", (-2.4, -3.0, 3.0), 210, 2.4, (1.0, 0.94, 0.86))
area("Fill", (2.6, -1.7, 1.8), 85, 2.2, (0.78, 0.88, 1.0))
area("Rim", (0.7, 2.4, 2.6), 160, 1.5, (1.0, 0.95, 0.86))

# Fondo de papel (world).
world = bpy.data.worlds.new("Mundo")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.51, 0.43, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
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
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.filepath = os.path.join(OUT_DIR, "maniqui.png")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "anatomia_maniqui.blend"))
bpy.ops.render.render(write_still=True)
print("ANATOMY_RENDER", scene.render.filepath)
