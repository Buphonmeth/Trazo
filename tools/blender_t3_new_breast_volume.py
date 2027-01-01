#!/usr/bin/env python3
"""Opción 1: prototipo de volumen mamario REAL nuevo sobre base v03 (boolean union).

Cada dosis crea una malla nueva derivada de la malla evaluada v03 (piernas aplicadas)
y une dos lóbulos elipsoidales internos bilaterales. No modifica v03/T3 originales.
El resultado pierde shape keys/armature del original (malla derivada) y se registra.
"""
from __future__ import annotations
import hashlib, json, math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy, bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/models/candidates/t3_morph_v03_legs/trazo_t3_morph_v03_legs_candidate.blend"
OBJ = "Mujer_Base_MPFB"; GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
MEDIA = ROOT / "docs/media/3d/breast_volume_new"; OUT = ROOT / "docs/references/breast_volume_new/BREAST_VOLUME_NEW_BLEND.json"
DOSES = {
 "suave": {"rx": .040, "ry": .050, "rz": .050, "cx": .082, "cy": -.135, "cz": 1.055},
 "media": {"rx": .048, "ry": .058, "rz": .058, "cx": .075, "cy": -.140, "cz": 1.060},
 "amplia": {"rx": .058, "ry": .066, "rz": .066, "cx": .065, "cy": -.140, "cz": 1.060},
}


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    MEDIA.mkdir(parents=True, exist_ok=True); OUT.parent.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath); src_sha = sha(src); src_exists = SRC.is_file(); src_rep_sha = sha(SRC)
    gd = json.loads(GUIDE.read_text(encoding="utf-8")); guide = gd["mesh_as_spatial_guide"]; obj = bpy.data.objects[OBJ]; dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); base_mesh = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=True, depsgraph=dg); base_mesh.name = "Trazo_v03_evaluated_base"
    V0 = np.asarray([tuple(oe.matrix_world @ v.co) for v in oe.data.vertices]); base_material = obj.data.materials[0] if obj.data.materials else None
    # Hide original; keep it intact in memory but not rendered
    obj.hide_render = True
    def span(a, ax): return float(a[:, ax].max() - a[:, ax].min()) if len(a) else float("nan")
    def central(W, gap):
        if not len(W): return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]; st = np.r_[0, cuts + 1]; en = np.r_[cuts, len(xs) - 1]
        for s, e in zip(st, en):
            if xs[s] <= 0 <= xs[e]: return W[order[s:e + 1]]
        i = int(np.argmin(np.abs(xs))); return W[order[i:i + 1]]
    def metrics(V):
        half = guide["band_half_m"]; z = guide["z"]
        def band(zz, gap=.015, cent=True, right=False):
            W = V[np.abs(V[:, 2] - zz) <= half]; W = central(W, gap) if cent else W
            if right: W = W[W[:, 0] > 0]
            return span(W, 0), span(W, 1), (float(W[:, 1].min()) if len(W) else float("nan")), (float(W[:, 1].max()) if len(W) else float("nan"))
        b = band(z["bust"]); w = band(z["waist"]); h = band(z["hip"], gap=.030); t = band(z["thigh"], cent=False, right=True); c = band(z["calf"], cent=False, right=True)
        return {"bust_width_m": b[0], "bust_projection_front_m": -b[2], "waist_width_m": w[0], "waist_depth_m": w[1], "hip_width_m": h[0], "glute_projection_back_m": h[3], "thigh_width_m": t[0], "calf_width_m": c[0]}
    bm = metrics(V0)
    def verts_of(o):
        d = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(d); me = ev.to_mesh(); V = np.asarray([tuple(ev.matrix_world @ v.co) for v in me.vertices], float); ev.to_mesh_clear(); return V
    def topo_stats(o):
        me = o.data; bmh = bmesh.new(); bmh.from_mesh(me); boundary = sum(1 for e in bmh.edges if e.is_boundary); nonman = sum(1 for e in bmh.edges if not e.is_manifold); bmh.free(); return {"verts": len(me.vertices), "polys": len(me.polygons), "boundary_edges": int(boundary), "nonmanifold_edges": int(nonman), "spherical_polys": sum(1 for p in me.polygons if len(p.vertices) > 4), "uv_layers": len(me.uv_layers)}
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False; loc = Vector((0, -5.092, .779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler()
    samples = []
    for name, p in DOSES.items():
        try:
            o = bpy.data.objects.new("Trazo_Volumen_Proto_" + name, base_mesh.copy()); scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            union_ok = True
            for side in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(side * p["cx"], p["cy"], p["cz"])); sp = bpy.context.active_object; sp.scale = (p["rx"], p["ry"], p["rz"]); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); sp.data.materials.clear(); sp.data.materials.append(base_material); 
                mod = o.modifiers.new("union_lobe_" + str(side), "BOOLEAN"); mod.operation = "UNION"; mod.solver = "EXACT"; mod.object = sp; bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(sp, do_unlink=True)
            V = verts_of(o); m = metrics(V); deltas = {k: round((m[k] - bm[k]) * 1000, 3) for k in bm}; stats = topo_stats(o); fp = MEDIA / f"proto_{name}_front.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); proto_blend = ROOT / "build" / f"trazo_breast_volume_proto_{name}.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(proto_blend)); samples.append({"name": name, "params": p, "boolean": {"operation": "UNION", "solver": "EXACT", "applied": True, "sides": 2}, "topology": stats, "render": str(fp.relative_to(ROOT)).replace("\\", "/"), "prototype_blend": str(proto_blend.relative_to(ROOT)).replace("\\", "/"), "mesh_metrics": m, "mesh_deltas_mm": deltas}); print("VOLUME_PROTO_RENDERED", name, stats, flush=True)
        except Exception as e:
            samples.append({"name": name, "params": p, "boolean": {"applied": False}, "error": repr(e)}); print("VOLUME_PROTO_ERROR", name, repr(e), flush=True)
    reg = {"schema": "trazo.breast_volume_new_blend/1", "generated_at": now(), "status": "PROTOTIPO_VOLUMEN_REAL_GENERADO / NO_APROBADO", "source_v03": {"path": str(SRC.relative_to(ROOT)).replace("\\", "/"), "exists": src_exists, "sha256_registry_file": src_rep_sha, "loaded_blend": str(src), "loaded_sha256": src_sha}, "dose_definitions_m": DOSES, "operation": "boolean UNION EXACT de base v03 evaluada (piernas aplicadas) + dos lóbulos elipsoidales internos bilaterales; malla derivada nueva", "prototype_shape_keys": 0, "inherits": {"v03_legs_baked": True, "shape_keys_preserved": False, "original_v03_untouched": True}, "baseline_metrics_v03_evaluated": bm, "samples": samples, "limits": ["Prototipo derivado: pierde shape keys/armature/posible UV uvlayers del original; no integrado al generador.", "Lóbulos elipsoidales gruesos; puede haber costuras/artefactos de boolean y topología no riggeable.", "No validado/publicado; R6 no validado; R7 0/368233; no aprobado por usuario."], "approval": {"measurement_fit": False, "R6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO"}}
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("VOLUME_PROTO_OK", json.dumps({"samples": [{"name": s["name"], "ok": "error" not in s, "topology": s.get("topology"), "deltas_mm": {k: s.get("mesh_deltas_mm", {}).get(k) for k in ("waist_width_m", "waist_depth_m", "hip_width_m", "bust_width_m", "bust_projection_front_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m")}} for s in samples]}, ensure_ascii=False))


if __name__ == "__main__": main()
