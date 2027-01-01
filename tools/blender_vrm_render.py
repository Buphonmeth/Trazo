"""Renders 3D reales de personajes VRM: estilo anime (PBR) y cómic (toon + tinta).

Usa una malla anime real VRoid con ojos, pelo, ropa y armature propios.
Sin superposiciones 2D: el estilo cómic se hace con materiales emisivos planos,
líneas Freestyle y luz/color de escena.
"""
from __future__ import annotations
import argparse, os, sys, math, json
import bpy, bmesh
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def ss01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)
ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--style", choices=["anime", "comic"], default="anime")
ap.add_argument("--out", required=True)
ap.add_argument("--blend", default="")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--undressed", action="store_true")
ap.add_argument("--shape", type=int, default=0, choices=[0,1,2,3])
ap.add_argument("--level", type=int, default=-1, choices=[0,1,2,3,4,5])
ap.add_argument("--curve-mult", type=float, default=0.0)
ap.add_argument("--waist", type=int, default=0, choices=[0,1,2,3])
ap.add_argument("--view", choices=["front", "back", "side"], default="front")
ap.add_argument("--no-hair", action="store_true")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
out = os.path.abspath(args.out)
MODEL = args.model
STYLE = args.style
if args.shape > 0 or args.waist > 0 or args.level >= 0 or args.curve_mult > 0:
    args.undressed = True

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=MODEL)
# El helper Icosphere de VRM no forma parte del personaje.
for o in list(bpy.data.objects):
    if o.name == "Icosphere":
        bpy.data.objects.remove(o, do_unlink=True)

if args.undressed:
    # Quita las caras de ropa del VRM (slots _CLOTH) y deja el cuerpo base.
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        if not ob.data.materials: continue
        cloth = {i for i, m in enumerate(ob.data.materials) if m and (
            "CLOTH" in m.name.upper() or "TOPS" in m.name.upper() or
            "BOTTOMS" in m.name.upper() or "SHOES" in m.name.upper())}
        if not cloth: continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        faces = [f for f in bm.faces if f.material_index in cloth]
        bmesh.ops.delete(bm, geom=faces, context="FACES")
        bm.to_mesh(ob.data); bm.free(); ob.data.update()
        print("CLOTHES_STRIPPED", ob.name, len(faces), sorted(cloth))
    # Textura base de piel sin la ropa cocida en el atlas VRM.
    base_tex_path = os.path.join(ROOT, "assets", "textures", "vroid", "body_base_skin.png")
    if os.path.isfile(base_tex_path):
        try:
            base_img = bpy.data.images.load(base_tex_path)
            for mat in bpy.data.materials:
                if not mat.use_nodes or not mat.node_tree: continue
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image and "Body_00" in node.image.name:
                        node.image = base_img
                        print("BASE_SKIN_TEX", mat.name)
        except Exception as ex:
            print("BASE_SKIN_TEX_FAIL", ex)
        if args.undressed and STYLE == "anime":
            # Piel base con un shader difuso normal para que reciba luz 3D real.
            try:
                for mat in bpy.data.materials:
                    if mat.name.endswith("Body_00_SKIN"):
                        mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
                        outn = nt.nodes.new("ShaderNodeOutputMaterial")
                        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
                        texn = nt.nodes.new("ShaderNodeTexImage"); texn.image = base_img
                        nt.links.new(texn.outputs["Color"], bsdf.inputs["Base Color"])
                        bsdf.inputs["Roughness"].default_value = .62
                        nt.links.new(bsdf.outputs[0], outn.inputs["Surface"])
                        print("BASE_SKIN_SHADED", mat.name)
            except Exception as ex:
                print("BASE_SKIN_SHADE_FAIL", ex)

# Curvas: 1x (actual), 2x, 4x y 6x. El desplazamiento extra es (mult-1) unidades.
SHAPE_MULT = [1.0, 2.0, 4.0, 6.0] if args.level < 0 else [6.0, 12.0, 18.0, 24.0, 30.0, 36.0]
SHAPE_INDEX = args.shape if args.level < 0 else args.level
if args.curve_mult > 0:
    SHAPE_MULT = [args.curve_mult]; SHAPE_INDEX = 0
if args.curve_mult > 0: args.undressed = True
if args.undressed and bpy.data.objects.get("Body"):
    body = bpy.data.objects["Body"]
    delta = SHAPE_MULT[SHAPE_INDEX] - 1.0
    if delta >= 0.0:
        for v in body.data.vertices:
            co = v.co
            x, y, z = co.x, co.y, co.z
            # Senos: tejido mamario aislado con soporte compacto suave.
            xw = ss01((abs(x) - .004) / .030)
            q2 = ((abs(x) - .055) / .098) ** 2 + ((z - 1.118) / .118) ** 2
            if q2 < 1.0 and y > .012:
                wb = (1.0 - q2) ** 3 * xw * max(0.0, min(1.0, (y - .012) / .045))
                amp = -0.12  # el monte VRM original se aplana bajo la mama Cloth
                sxsign = 1 if x > 0 else -1
                ax, ay, az = sxsign * .035, .045, 1.148
                co.x = ax + (co.x - ax) * (1 + amp * wb * 5.0)
                co.y = ay + (co.y - ay) * (1 + amp * wb * 2.4)
                co.z = az + (co.z - az) * (1 + amp * wb * 2.25)
                co.z -= amp * wb * .055
            # La cintura NO cambia con las curvas: solo responde a su control
            # independiente --waist (más abajo).
            # Cadera y glúteos: forma redonda de la foto de referencia
            # (gaussiana de cadera + campo glúteo posterior), con multiplicadores
            # escalados para el tamaño actual.
            dlow = 8.0 * math.tanh(delta / 8.0)
            if abs(x) < .20:
                wh = math.exp(-((z - .855) / .106) ** 2)
                co.x *= 1 + dlow * .046 * wh
                co.y *= 1 + dlow * .022 * wh
                if y < 0:
                    wbg = (math.exp(-((z - .843) / .074) ** 2) *
                           math.exp(-((abs(x) - .060) / .052) ** 2) *
                           max(0.0, min(1.0, (-y) / .030)))
                    gamp = .040 + dlow * .052
                    gcx = .060 if x > 0 else -.060
                    co.x = gcx + (co.x - gcx) * (1 + gamp * .80 * wbg)
                    co.z = .843 + (co.z - .843) * (1 + gamp * 1.7 * wbg)
                    co.y = -.040 + (co.y + .040) * (1 + gamp * 2.2 * wbg)
            # Muslos: grosor GENERAL a lo largo de toda la longitud (ventana
            # ancha con meseta, no un bulto local), simétrico respecto al eje
            # de cada pierna.
            if abs(x) < .23 and .085 < z < .90:
                tw = ss01((z - .480) / .070) * (1 - ss01((z - .76) / .100))
                cx = (.050 if x > 0 else -.050)
                sxleg = 1 if x > 0 else -1
                co.x = cx + (co.x - cx) * (1 + dlow * .050 * tw)
                co.y = .01 + (co.y - .01) * (1 + dlow * .021 * tw)
                # Pantorrilla: gaussiana suave centrada en la masa real z=0.34.
                cw = math.exp(-((z - .340) / .070) ** 2)
                co.x = cx + (co.x - cx) * (1 + dlow * .048 * cw)
                if sxleg * co.x < .008: co.x = sxleg * .008
                co.y = .01 + (co.y - .01) * (1 + dlow * .060 * cw)
        # Suavizado local de cadera/cintura para quitar quiebres entre escalones.
        try:
            vs = body.data.vertices
            adj = [[] for _ in vs]
            for e in body.data.edges:
                a, b = e.vertices; adj[a].append(b); adj[b].append(a)
            sel = [i for i, v in enumerate(vs) if .74 < v.co.z < 1.085 and abs(v.co.x) < .24]
            for _ in range(0):
                nxt = {}
                for i in sel:
                    if not adj[i]: continue
                    acc = Vector((0, 0, 0))
                    for j in adj[i]: acc += vs[j].co
                    nxt[i] = vs[i].co.lerp(acc / len(adj[i]), .22)
                for i, co in nxt.items(): vs[i].co = co
            body.data.update()
            print("SHAPE_SMOOTHED", len(sel))
        except Exception as ex:
            print("SHAPE_SMOOTH_FAIL", ex)
        body.data.update()
        print("SHAPE_APPLIED", SHAPE_INDEX, SHAPE_MULT[SHAPE_INDEX], delta)
    # Cintura independiente de las curvas: Normal, Fina, Muy fina, Extrema.
    WAIST_EXTRA = [0.0, .14, .26, .40]
    if args.waist > 0:
        wv = WAIST_EXTRA[args.waist]
        for v in body.data.vertices:
            co = v.co
            if abs(co.x) < .19:
                ww = math.exp(-((co.z - 1.02) / .085) ** 2)
                sc = wv * ww
                co.x *= (1 - sc)
                co.y = .035 + (co.y - .035) * (1 - sc * .60)
        body.data.update()
        print("WAIST_APPLIED", args.waist, WAIST_EXTRA[args.waist])

# Suavizado local del pliegue inferior del seno para eliminar el labio/escalón.
if args.undressed and bpy.data.objects.get("Body"):
    body = bpy.data.objects["Body"]
    vs = body.data.vertices
    adj = [[] for _ in vs]
    for e in body.data.edges:
        a_, b_ = e.vertices; adj[a_].append(b_); adj[b_].append(a_)
    sel = [i for i, v in enumerate(vs) if 1.005 < v.co.z < 1.105 and .010 < abs(v.co.x) < .155 and v.co.y > .020]
    for _ in range(0):
        nxt = {}
        for i in sel:
            if not adj[i]: continue
            acc = Vector((0, 0, 0))
            for j in adj[i]: acc += vs[j].co
            nxt[i] = vs[i].co.lerp(acc / len(adj[i]), .38)
        for i, co_ in nxt.items(): vs[i].co = co_
    body.data.update()
    print("BREAST_FOLD_SMOOTHED", len(sel))

# Marcas musculares sutiles por desplazamiento suave de la malla (no textura).
if args.undressed and bpy.data.objects.get("Body"):
    body = bpy.data.objects["Body"]
    for v in body.data.vertices:
        co = v.co; x, y, z = co.x, co.y, co.z; ax = abs(x); sx = 1 if x >= 0 else -1
        dx = dy = dz = 0.0
        # Abdomen: rectus abdominis, línea alba y oblicuos muy suaves.
        if y > .03 and ax < .115 and .90 < z < 1.10:
            fm = max(0.0, min(1.0, (y - .03) / .04))
            for zc in (.968, 1.012, 1.055):
                for side in (-1, 1):
                    w = math.exp(-((x - side * .026) / .016) ** 2 - ((z - zc) / .017) ** 2)
                    dy += .0020 * w * fm
            dy -= .0017 * math.exp(-(x / .008) ** 2 - ((z - 1.018) / .05) ** 2) * fm
            dy += .0010 * math.exp(-((ax - .068) / .012) ** 2 - ((z - 1.018) / .045) ** 2) * fm
        # Piernas: cuádriceps delante, gemelos atrás, tibia delante.
        if y > .01 and .45 < z < .87 and ax < .19:
            dy += .0030 * math.exp(-((ax - .062) / .035) ** 2 - ((z - .75) / .075) ** 2)
            dy += .0023 * math.exp(-((ax - .055) / .032) ** 2 - ((z - .60) / .060) ** 2)
            dx += sx * .0014 * math.exp(-((ax - .098) / .022) ** 2 - ((z - .69) / .08) ** 2)
        if y < -.005 and .30 < z < .55 and ax < .18:
            dy -= .0026 * math.exp(-((ax - .060) / .032) ** 2 - ((z - .44) / .065) ** 2)
        if y > .01 and .30 < z < .55 and ax < .18:
            dy += .0015 * math.exp(-((ax - .048) / .022) ** 2 - ((z - .48) / .08) ** 2)
        # Brazos en T (se deforman antes de bajar los brazos con el rig).
        if .10 < ax < .60 and 1.10 < z < 1.33 and abs(y) < .12:
            wbicep = math.exp(-((ax - .30) / .075) ** 2 - ((z - 1.195) / .032) ** 2)
            if y > 0: dy += .0032 * wbicep
            if y < 0: dy -= .0028 * math.exp(-((ax - .30) / .075) ** 2 - ((z - 1.205) / .03) ** 2)
            wdelt = math.exp(-((ax - .115) / .055) ** 2 - ((z - 1.245) / .05) ** 2)
            dz += .0022 * wdelt
            if y > 0:
                dy += .0024 * math.exp(-((ax - .48) / .065) ** 2 - ((z - 1.198) / .03) ** 2)
        # Líneas de las ingles: surco inguinal en V, con relieve real.
        if y > .02 and .75 < z < .95 and .010 < ax < .115:
            zline = .800 + .93 * (ax - .012)
            imask = max(0.0, min(1.0, (ax - .010) / .016)) * max(0.0, min(1.0, (.115 - ax) / .020))
            igm = math.exp(-((z - zline) / .024) ** 2) * imask
            dy -= .0075 * igm
            dy += .0022 * math.exp(-((z - (zline + .028)) / .024) ** 2) * imask
        ms = 0.0
        co.x += dx * ms; co.y += dy * ms; co.z += dz * ms
    body.data.update()
    print("SOFT_MUSCLES_APPLIED")

# Ingles: línea V sutil esculpida directamente en la malla (sin pintura).
# Sigue el trayecto ASIS→pubis de la referencia: x 0,070→0,012, z 0,860→0,805.
if args.undressed and bpy.data.objects.get("Body"):
    body = bpy.data.objects["Body"]
    for v in body.data.vertices:
        co = v.co; x, y, z = co.x, co.y, co.z; ax = abs(x)
        if y > .02 and .78 < z < .895 and .008 < ax < .078:
            zline = .805 + .948 * (ax - .012)
            imask = ss01((ax - .010) / .012) * (1 - ss01((ax - .070) / .008))
            igm = math.exp(-((z - zline) / .014) ** 2) * imask
            co.y -= .030 * igm
            co.y += .0055 * math.exp(-((z - (zline + .020)) / .015) ** 2) * imask
    body.data.update()

# Relieve de músculos de las piernas: geometría real sobre la malla.
if args.undressed and bpy.data.objects.get("Body"):
    body = bpy.data.objects["Body"]
    for v in body.data.vertices:
        co = v.co; x, y, z = co.x, co.y, co.z; ax = abs(x); sx = 1 if x >= 0 else -1
        dy = 0.0
        if y > .005 and ax < .19:
            # recto femoral (centro), vasto externo e interno
            dy += .0160 * math.exp(-((ax - .058) / .032) ** 2 - ((z - .700) / .065) ** 2)
            dy += .0120 * math.exp(-((ax - .086) / .022) ** 2 - ((z - .645) / .060) ** 2)
            co.x += sx * .0120 * math.exp(-((ax - .086) / .024) ** 2 - ((z - .645) / .060) ** 2)
            dy += .0120 * math.exp(-((ax - .042) / .018) ** 2 - ((z - .585) / .038) ** 2)
            co.x -= sx * .0080 * math.exp(-((ax - .042) / .018) ** 2 - ((z - .585) / .038) ** 2)
            # tibial anterior
            dy += .0080 * math.exp(-((ax - .042) / .020) ** 2 - ((z - .350) / .070) ** 2)
        if y < -.005 and ax < .19:
            # isquiotibiales
            dy -= .0120 * math.exp(-((ax - .065) / .037) ** 2 - ((z - .680) / .060) ** 2)
            # dos cabezas del gemelo
            dy -= .0160 * math.exp(-((ax - .055) / .028) ** 2 - ((z - .365) / .055) ** 2)
            co.x -= sx * .0080 * math.exp(-((ax - .055) / .028) ** 2 - ((z - .365) / .055) ** 2)
            dy -= .0120 * math.exp(-((ax - .082) / .026) ** 2 - ((z - .375) / .055) ** 2)
            co.x += sx * .0100 * math.exp(-((ax - .082) / .026) ** 2 - ((z - .375) / .055) ** 2)
        # surcos suaves entre grupos musculares
        if y > .005 and ax < .19:
            dy -= .0080 * math.exp(-((ax - .074) / .010) ** 2 - ((z - .670) / .060) ** 2)
        if y < -.005 and ax < .19:
            dy += .0070 * math.exp(-((ax - .069) / .010) ** 2 - ((z - .365) / .050) ** 2)
        co.y += dy
    body.data.update()
    print("LEG_MUSCLE_RELIEF_APPLIED")

_extra_meshes = []
def _mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    if STYLE == "comic":
        for n in list(nt.nodes): nt.nodes.remove(n)
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*rgb, 1)
        outn = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], outn.inputs["Surface"])
    else:
        bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*rgb, 1); bs.inputs["Roughness"].default_value = .62
    return m

if args.undressed and bpy.data.objects.get("Body"):
    body = bpy.data.objects["Body"]
    mult_now = SHAPE_MULT[SHAPE_INDEX]
    cloth_key = min([6, 8, 9, 10, 12], key=lambda k: abs(k - mult_now))
    with open(os.path.join(ROOT, "assets", "cloth", f"breast_{cloth_key}.json"), encoding="utf-8") as fp:
        cb = json.load(fp)
    skin_mat = body.data.materials[0] if len(body.data.materials) else None
    areola = _mat("AreolaCloth", (.34, .155, .135))
    nipple = _mat("PezonCloth", (.25, .105, .095))
    bpy.context.view_layer.update()
    for sx in (-1, 1):
        me = bpy.data.meshes.new("BreastClothMesh")
        me.from_pydata([tuple(v) for v in cb["verts"]], [], [tuple(f) for f in cb["faces"]])
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free(); me.update()
        for poly in me.polygons: poly.use_smooth = True
        if skin_mat is not None: me.materials.append(skin_mat)
        ob = bpy.data.objects.new("BreastClothL" if sx < 0 else "BreastClothR", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (sx * cb["cx"], cb["cy"], cb["cz"])
        bpy.context.view_layer.update()
        # El pezón sigue la dirección infero-externa sobre la malla Cloth ya horneada.
        direction = Vector((sx * .30, .80, -.38)).normalized()
        vbest = max(me.vertices, key=lambda v: v.co.normalized().dot(direction))
        best = ob.matrix_world @ vbest.co
        best_n = (ob.matrix_world.to_3x3() @ vbest.normal).normalized()
        if best_n.y < 0: best_n = -best_n
        q = best_n.to_track_quat("Z", "Y")
        for nm, off, sc, mt in (("AreolaCloth", .0012, (.0105, .0105, .0014), areola),
                                 ("PezonCloth", .0022, (.0038, .0038, .0028), nipple)):
            pos = best + best_n * off
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=pos)
            ao = bpy.context.object; ao.name = nm + ("_L" if sx < 0 else "_R")
            ao.scale = sc; ao.rotation_mode = "QUATERNION"; ao.rotation_quaternion = q
            bpy.ops.object.shade_smooth(); ao.data.materials.append(mt); _extra_meshes.append(ao)
        print("CLOTH_BREAST", cloth_key, sx, "verts", len(me.vertices), "nipple", tuple(round(a, 3) for a in best))

if args.no_hair and bpy.data.objects.get("Hair001"):
    bpy.data.objects.remove(bpy.data.objects["Hair001"], do_unlink=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
# Postura natural: brazos relajados a los lados.
_arm_mult = SHAPE_MULT[SHAPE_INDEX] if args.undressed else 1.0
_arm_deg = 68.0 - max(0.0, min(12.0, _arm_mult - 6.0)) * 2.6
print("ARM_DEG", round(_arm_deg, 1))
for bn, deg in [("J_Bip_L_UpperArm", _arm_deg), ("J_Bip_R_UpperArm", -_arm_deg),
                ("J_Bip_L_LowerArm", 8), ("J_Bip_R_LowerArm", -8)]:
    pb = rig.pose.bones.get(bn)
    if pb:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler[2] = math.radians(deg)
bpy.context.view_layer.update()

# Límites del personaje (sin helpers).
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render:
        continue
    for c in o.bound_box:
        v = o.matrix_world @ Vector(c)
        mn.x = min(mn.x, v.x); mn.y = min(mn.y, v.y); mn.z = min(mn.z, v.z)
        mx.x = max(mx.x, v.x); mx.y = max(mx.y, v.y); mx.z = max(mx.z, v.z)
center = (mn + mx) * 0.5; h = mx.z - mn.z

# Fondo / suelo.
if STYLE == "comic":
    bg = (.86, .82, .72, 1)
    world_col = (.72, .68, .60, 1); world_str = 1.0
else:
    bg = (.20, .19, .25, 1)
    world_col = (.16, .16, .21, 1); world_str = .9
bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, mn.z))
floor = bpy.context.object; floor.name = "FondoEstudio"
fm = bpy.data.materials.new("FondoEstudio"); fm.use_nodes = True
fb = fm.node_tree.nodes.get("Principled BSDF")
fb.inputs["Base Color"].default_value = bg
fb.inputs["Roughness"].default_value = .92
if STYLE == "comic":
    fb.inputs["Emission Color"].default_value = bg
    fb.inputs["Emission Strength"].default_value = 1.0
floor.data.materials.append(fm)
if STYLE == "comic":
    bpy.data.objects.remove(floor, do_unlink=True)  # papel plano sin línea de suelo
w = bpy.data.worlds.new("Mundo"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = world_col
w.node_tree.nodes["Background"].inputs["Strength"].default_value = world_str
bpy.context.scene.world = w

# Cámara frontal: los VRM 0.x de VRoid miran hacia +Y tras importar.
cd = bpy.data.cameras.new("Camara"); cam = bpy.data.objects.new("Camara", cd)
bpy.context.collection.objects.link(cam)
cam.location = ((center.x + 3.0 if args.view == "side" else center.x), center.y + (0.0 if args.view == "side" else (3.0 if args.view == "front" else -3.0)), center.z + .09)
cam.rotation_euler = (Vector((center.x, center.y, center.z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.type = "ORTHO"; cd.ortho_scale = h * 1.11; bpy.context.scene.camera = cam

for nm, loc, en, sz, col in [
    ("Key", (-1.5, 2.5, center.z + 1.0), 250, 1.5, (1, .94, .88)),
    ("Fill", (1.7, 1.2, center.z + .4), 78, 2.0, (.82, .88, 1)),
    ("Rim", (.6, -1.6, center.z + .8), 160, 1.3, (1, .95, .86))]:
    if args.view == "back":
        loc = (loc[0], -loc[1], loc[2])
    ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.shape = "DISK"; ld.size = sz; ld.color = col
    ob = bpy.data.objects.new(nm, ld); bpy.context.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((center.x, center.y, center.z)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

# Cómic: colores planos emisivos en los mismos materiales (sin perder alfa de
# pestañas/pelo) + líneas de tinta Freestyle en la malla 3D.
if STYLE == "comic":
    for mat in bpy.data.materials:
        if not mat.use_nodes or mat.name == "FondoEstudio" or not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type != "BSDF_PRINCIPLED":
                continue
            try:
                bc = node.inputs["Base Color"]
                ec = node.inputs["Emission Color"]
                if bc.is_linked:
                    for lnk in list(ec.links):
                        mat.node_tree.links.remove(lnk)
                    mat.node_tree.links.new(bc.links[0].from_socket, ec)
                else:
                    ec.default_value = tuple(bc.default_value)
                node.inputs["Emission Strength"].default_value = 1.0
                node.inputs["Roughness"].default_value = 1.0
                if "Specular IOR Level" in node.inputs:
                    node.inputs["Specular IOR Level"].default_value = 0.0
            except Exception as ex:
                print("COMIC_MAT_WARN", mat.name, ex)
    # Tinta por geometría: carcasa invertida negra (inverted hull 3D).
    # No depende de Freestyle y funciona con los materiales VRM originales.
    ink = bpy.data.materials.new("TintaHull")
    ink.use_nodes = True
    nt = ink.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (.012, .010, .016, 1)
    em.inputs["Strength"].default_value = 1.0
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], outn.inputs["Surface"])
    ink.use_backface_culling = True
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.name in ("Face",)]:
        try:
            n_before = len(ob.data.materials)
            ob.data.materials.append(ink)
            mod = ob.modifiers.new("TintaHull", "SOLIDIFY")
            mod.thickness = .0062 if ob.name == "Body" else (.0038 if ob.name == "Face" else .0048)
            mod.offset = 1.0
            mod.use_flip_normals = True
            mod.use_rim = False
            mod.material_offset = n_before
            print("HULL_OK", ob.name)
        except Exception as ex:
            print("HULL_FAIL", ob.name, ex)
    scene = bpy.context.scene
    scene.render.use_freestyle = False
    scene.render.line_thickness = 1.0
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    try:
        fs.as_render_pass = False
        if len(fs.linesets) == 0:
            ls = fs.linesets.new("Tinta")
        else:
            ls = fs.linesets[0]
        ls.name = "Tinta"
        ls.select_silhouette = True
        ls.select_border = False
        ls.select_crease = False
        ls.select_edge_mark = False
        for attr in ("select_contour", "select_external_contour"):
            if hasattr(ls, attr):
                setattr(ls, attr, True)
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("TintaLinea")
        ls.linestyle.color = (.015, .013, .018)
        ls.linestyle.thickness = 2.0
        print("FREESTYLE_OK")
    except Exception as ex:
        print("FREESTYLE_FAIL", ex)

s = bpy.context.scene
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = args.samples
s.cycles.use_denoising = True
if STYLE == "comic" or os.environ.get("USE_EEVEE") == "1":
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            s.render.engine = eng; break
        except Exception:
            pass
    print("COMIC_ENGINE", s.render.engine)
s.render.resolution_x = 900; s.render.resolution_y = 1200; s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
if STYLE == "comic":
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"
else:
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = out
bpy.ops.render.render(write_still=True)
print("VRM_RENDER", STYLE, out)
if args.blend:
    try:
        bpy.ops.file.pack_all()
    except Exception as ex:
        print("PACK_WARN", ex)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
    print("VRM_BLEND", os.path.abspath(args.blend))
