"""Bake Cloth+Pressure breast meshes for the VRM curve levels.

Run: blender --background --python tools/blender_breast_cloth_bake.py
Output: assets/cloth/breast_<mult>.json with local vertices and faces.
Reference target: intermediate 9x. 6,8 are below; 10,12 above.
"""
import bpy, math, json, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "cloth"); os.makedirs(OUT, exist_ok=True)
LEVELS = [6, 8, 9, 10, 12]
for key in LEVELS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    f = (key / 9.0) ** 0.75
    rx, ry, rz = .066 * f, .080 * f, .072 * f
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(0, 0, 0))
    ob = bpy.context.object; ob.name = f"BreastCloth_{key}"
    for v in ob.data.vertices:
        ux, uy, uz = v.co
        low = max(0.0, -uz); up = max(0.0, uz)
        v.co.x = ux * rx * (1 + .10 * low - .20 * up)
        v.co.y = uy * ry * (1 + .06 * low - .15 * up)
        v.co.z = uz * rz * (1 + .18 * low - .035 * up)
    for p in ob.data.polygons: p.use_smooth = True
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    vg = ob.vertex_groups.new(name="pin")
    for v in ob.data.vertices:
        if v.co.y < -ry * .25 and v.co.z > rz * .10:
            vg.add([v.index], 1.0, "REPLACE")
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    mod = ob.modifiers.new("Cloth", "CLOTH"); st = mod.settings
    st.quality = 8; st.mass = .9 * (f ** 3); st.air_damping = 1.0
    st.tension_stiffness = 2.2; st.compression_stiffness = 2.2
    st.shear_stiffness = 1.4; st.bending_stiffness = .15
    st.vertex_group_mass = "pin"; st.pin_stiffness = .65
    st.use_pressure = True; st.use_pressure_volume = False
    st.uniform_pressure_force = 150.0; st.pressure_factor = 1.0
    mod.point_cache.frame_start = 1; mod.point_cache.frame_end = 110
    bpy.context.view_layer.update()
    bpy.ops.ptcache.bake_all(bake=True)
    sc.frame_set(110); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    verts = [[round(float(c), 7) for c in v.co] for v in me.vertices]
    faces = [list(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    # Post-proceso de la malla horneada: suavizar arrugas de tela y hacerla
    # simÃƒÂ©trica izquierda-derecha (la simulaciÃƒÂ³n numÃƒÂ©rica rompe levemente la simetrÃƒÂ­a).
    nv = len(verts); adj = [set() for _ in range(nv)]
    for face in faces:
        for ii in range(len(face)):
            a_, b_ = face[ii], face[(ii + 1) % len(face)]
            adj[a_].add(b_); adj[b_].add(a_)
    for _ in range(90):
        nxt = [v[:] for v in verts]
        for ii in range(nv):
            if not adj[ii]: continue
            for cc in range(3):
                avg = sum(verts[jj][cc] for jj in adj[ii]) / len(adj[ii])
                nxt[ii][cc] = verts[ii][cc] * .60 + avg * .40
        verts = nxt
    from mathutils import kdtree
    kd = kdtree.KDTree(nv)
    for ii, vv in enumerate(verts): kd.insert(Vector((-vv[0], vv[1], vv[2])), ii)
    kd.balance(); sym = [v[:] for v in verts]
    for ii, vv in enumerate(verts):
        _co, jj, _dist = kd.find(Vector((vv[0], vv[1], vv[2])))
        ww = verts[jj]
        sym[ii] = [(vv[0] - ww[0]) / 2, (vv[1] + ww[1]) / 2, (vv[2] + ww[2]) / 2]
    grow = 1.23
    verts = [[c * grow for c in v] for v in sym]
    zs = [v[2] for v in verts]; ys = [v[1] for v in verts]; xs = [v[0] for v in verts]
    cx = .074 + .004 * (f - 1.0)
    data = {"mult": key, "verts": verts, "faces": faces,
            "rx": rx, "ry": ry, "rz": rz, "cx": cx, "cy": .100, "cz": 1.185,
            "zmin": min(zs), "zmax": max(zs), "ymin": min(ys), "ymax": max(ys), "xmin": min(xs), "xmax": max(xs),
            "settings": {"mass": round(.9 * f ** 3, 4), "tension": 2.2, "compression": 2.2, "shear": 1.4, "bending": .15, "pressure": 150.0, "frames": 110}}
    with open(os.path.join(OUT, f"breast_{key}.json"), "w", encoding="utf-8") as fp:
        json.dump(data, fp)
    print("CLOTH_BAKED", key, "verts", len(verts), "zminmax", round(min(zs),4), round(max(zs),4), "yminmax", round(min(ys),4), round(max(ys),4))







