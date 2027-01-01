"""Base body MPFB adulta, ajustada a la biblioteca de medidas.

Opcion A: cuerpo base anatomico con topologia real y morphs MPFB independientes.
Nivel base 6x = referencia de tres vistas (casi la mas delgada). 8x,10x,12x
crecen SOLO en busto, cadera/gluteos, muslos y pantorrillas; la cintura se
controla aparte con --waist (independiente de las curvas).

Uso:
  blender --background --python tools/blender_mpfb_base_body.py -- \
    --curve 0 --waist 0 --view front --out build/base6_front.png [--blend ...]
"""
from __future__ import annotations
import argparse, os, sys, shutil
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(os.environ["APPDATA"], "Blender Foundation", "Blender", "5.3",
                  "extensions", ".user", "user_default", "mpfb", "data")
ap = argparse.ArgumentParser()
ap.add_argument("--curve", type=int, default=0, choices=[0,1,2,3])
ap.add_argument("--waist", type=int, default=0, choices=[0,1,2,3])
ap.add_argument("--view", choices=["front","side","back","threequarter"], default="front")
ap.add_argument("--out", required=True)
ap.add_argument("--blend", default="")
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--no-hair", action="store_true")
ap.add_argument("--no-panty", action="store_true")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
MULT = [6.0, 8.0, 10.0, 12.0]; mult = MULT[args.curve]; t = (mult - 6.0) / 6.0
WAIST_EXTRA = [0.0, 0.10, 0.18, 0.28]

bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
bpy.ops.wm.read_factory_settings(use_empty=True)

# Base: mujer adulta delgada/atletica, proporcion alargada; el peso/musculo no
# cambian con las curvas. La referencia de tres vistas es el nivel minimo 6x.
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.43, "muscle": 0.25, "weight": 0.22,
              "proportions": 0.64, "height": 0.52, "cupsize": 0.70 + .23 * t,
              "firmness": max(0.12, 0.28 - .16 * t),
              "race": {"asian": .15, "caucasian": .70, "african": .15}})
base = HumanService.create_human(mask_helpers=True, detailed_helpers=False,
                                 extra_vertex_groups=False, feet_on_ground=True,
                                 scale=0.1, macro_detail_dict=macro)
base.name = "Mujer_Base_MPFB"
T = {}
def add(name, w):
    if abs(w) > 1e-4: T[name] = w

# Cintura: independiente de las curvas. Peso base constante + extra del selector.
add("measure-waist-circ-decr", .08 + .06 * t + WAIST_EXTRA[args.waist])
add("stomach-tone-incr", .28)
# Referencias sin ropa multi-pose: reducir exceso de hombros y alargar torso relativo.
add("measure-shoulder-dist-decr", .20)
add("torso-scale-vert-incr", .10)
add("measure-waist-circ-incr", .08)

# Busto: volumen y caida por gravedad propios de MPFB (no simulación de bolsa).
bw = .26 + .37 * t
add("measure-bust-circ-incr", bw)
add("breast-trans-down", .32 + .36 * t)
add("breast-point-decr", .12 + .12 * t)
add("breast-volume-vert-down", .15 + .22 * t)
add("breast-dist-incr", .08 + .10 * t)

# Cadera, glúteos y piernas: crecen con las curvas; nada en cintura.
add("measure-hips-circ-incr", .15 + .14 * t)
add("hip-scale-horiz-incr", .028 + .055 * t)
add("hip-scale-depth-incr", .025 + .08 * t)
add("buttocks-volume-incr", .15 + .44 * t)
add("measure-thigh-circ-incr", .055 + .30 * t)
add("measure-calf-circ-incr", .025 + .095 * t)
# Reduce el exceso de volumen base de piernas para acercarse a las anchuras medidas.
add("measure-thigh-circ-decr", .20 * (1 - t))
add("measure-knee-circ-decr", .28 * (1 - t))
add("measure-calf-circ-decr", .04 * (1 - t))
for side in ("l", "r"):
    add(f"{side}-upperleg-scale-horiz-incr", .018 + .13 * t)
    add(f"{side}-upperleg-scale-depth-incr", .018 + .09 * t)
    add(f"{side}-lowerleg-scale-horiz-incr", .012 + .05 * t)
    add(f"{side}-lowerleg-scale-depth-incr", .012 + .04 * t)
    add(f"{side}-upperleg-muscle-incr", .10)
    add(f"{side}-lowerleg-muscle-incr", .10)

# Tono suave de torso/brazos, constante (no depende de curva).
for n, w in {"torso-muscle-pectoral-incr": .10, "torso-muscle-dorsi-incr": .10,
             "l-upperarm-muscle-incr": .10, "r-upperarm-muscle-incr": .10,
             "l-forearm-muscle-incr": .08, "r-forearm-muscle-incr": .08}.items():
    if TargetService.target_full_path(n): add(n, w)
# Cara adulta sobria.
for n, w in {"head-scale-horiz-incr": .22, "head-scale-vert-incr": .22,
             "mouth-lowerlip-volume-incr": .25, "eyebrows-angle-up": .08}.items():
    add(n, w)

for n, w in T.items():
    p = TargetService.target_full_path(n)
    if not p:
        print("TARGET_MISSING", n); continue
    try:
        TargetService.load_target(base, p, weight=min(2.5, w * 2.0), name=n)
    except Exception as ex:
        print("TARGET_FAIL", n, ex)

def asset(rel, kind):
    path = os.path.join(UD, *rel.split("/"))
    if not os.path.isfile(path):
        print("ASSET_MISSING", kind, rel); return
    try:
        HumanService.add_mhclo_asset(path, base, asset_type=kind, subdiv_levels=1)
    except Exception as ex:
        print("ASSET_FAIL", kind, ex)

HumanService.set_character_skin(os.path.join(UD, "skins", "young_caucasian_female", "young_caucasian_female.mhmat"), base)
for rel, kind in [("eyes/high-poly/high-poly.mhclo", "Eyes"), ("eyelashes/eyelashes01/eyelashes01.mhclo", "Eyelashes"), ("eyebrows/eyebrow001/eyebrow001.mhclo", "Eyebrows")]:
    asset(rel, kind)
if not args.no_hair:
    asset("hair/long01/long01.mhclo", "Hair")

def panty_material():
    mat = bpy.data.materials.new("CalzonPatron"); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = .76
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 1); nt.links.new(tc.outputs["UV"], mp.inputs[0])
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ROOT, "assets", "textures", "patron_encaje.jpg"))
    nt.links.new(mp.outputs[0], tex.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0; mix.inputs[2].default_value = (.94, .91, .86, 1)
    nt.links.new(tex.outputs["Color"], mix.inputs[1]); nt.links.new(mix.outputs[0], bs.inputs["Base Color"])
    return mat

def build_panty():
    rows, cols = 30, 28; z0, z1 = .730, .885; verts, uvs, faces = [], [], []
    for ri in range(rows + 1):
        tq = ri / rows; z = z0 + (z1 - z0) * tq; half = .020 + tq * .090
        for ci in range(cols + 1):
            u = ci / cols; x = -half + 2 * half * u
            hit, loc, normal, _ = base.ray_cast((x, -1.25, z), (0, 1, 0))
            if hit:
                nn = normal.normalized()
                if nn.y > 0: nn = -nn
                q = loc + nn * .0022
            else: q = Vector((x, -.12, z))
            verts.append((q.x, q.y, q.z)); uvs.append((u * .78 + .12, tq * .62 + .12))
    for ri in range(rows):
        for ci in range(cols):
            a = ri * (cols + 1) + ci; faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    me = bpy.data.meshes.new("CalzonPatron"); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices: uv.data[li].uv = uvs[me.loops[li].vertex_index]
    ob = bpy.data.objects.new("CalzonPatron", me); bpy.context.collection.objects.link(ob); ob.data.materials.append(panty_material())

if not args.no_panty: build_panty()
bpy.context.view_layer.update()

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != "MESH" or o.name in ("CalzonPatron",): continue
    for c in o.bound_box:
        v = o.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], v[i]); mx[i] = max(mx[i], v[i])
center = (mn + mx) * .5; h = mx.z - mn.z
print("BASE_BOUNDS", tuple(round(v,4) for v in mn), tuple(round(v,4) for v in mx), "height", round(h,4))
# Guardar cotas para analisis de proporcion
with open(args.out + ".metrics.txt", "w", encoding="utf-8") as fp:
    fp.write(f"mult={mult} curve={args.curve} waist={args.waist} t={t:.4f} min={tuple(round(v,4) for v in mn)} max={tuple(round(v,4) for v in mx)} height={h:.4f}\n")

if not args.no_hair:
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, mn.z))
    floor = bpy.context.object; floor.name = "Papel"
    fm = bpy.data.materials.new("Papel"); fm.use_nodes = True
    fb = fm.node_tree.nodes.get("Principled BSDF"); fb.inputs["Base Color"].default_value = (.50, .46, .39, 1); fb.inputs["Roughness"].default_value = .9
    floor.data.materials.append(fm)
cd = bpy.data.cameras.new("Camara"); cam = bpy.data.objects.new("Camara", cd); bpy.context.collection.objects.link(cam)
if args.view == "front": cam.location = (center.x, center.y - 5.0, center.z)
elif args.view == "side": cam.location = (center.x + 5.0, center.y, center.z)
elif args.view == "back": cam.location = (center.x, center.y + 5.0, center.z)
else: cam.location = (center.x + 2.1, center.y - 4.6, center.z + .15)
cam.rotation_euler = (Vector((center.x, center.y, center.z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.type = "ORTHO"; cd.ortho_scale = h * 1.10; bpy.context.scene.camera = cam
for nm, loc, en, sz, col in [("Key", (-2.2, -3, center.z + 1.2), 280, 2.4, (1, .94, .86)), ("Fill", (2.4, -1.8, center.z + .5), 95, 2.2, (.8, .88, 1)), ("Rim", (.8, 2.4, center.z + 1), 160, 1.5, (1, .95, .86))]:
    if args.view == "side": loc = (loc[2] - center.z, loc[1] + center.x, loc[0] + center.z)  # rotacion simple de luces para perfil
    elif args.view == "back": loc = (-loc[0], -loc[1], loc[2])
    ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.shape = "DISK"; ld.size = sz; ld.color = col
    ob = bpy.data.objects.new(nm, ld); bpy.context.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("Mundo"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.34, .32, .29, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = .5; bpy.context.scene.world = w
s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = args.samples; s.cycles.use_denoising = True
s.render.resolution_x = 900; s.render.resolution_y = 1200; s.render.resolution_percentage = 100; s.render.image_settings.file_format = "PNG"
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = args.out
bpy.ops.render.render(write_still=True)
print("BASE_RENDER", args.out, "curve", mult, "waist", args.waist, "view", args.view)
if args.blend:
    try:
        bpy.ops.file.pack_all()
    except Exception as ex: print("PACK_WARN", ex)
    bpy.ops.wm.save_as_mainfile(filepath=args.blend)
    print("BASE_BLEND", args.blend)
