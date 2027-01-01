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
MEDIA = ROOT / "docs/media/3d/breast_sculpt_fusion_v1"; OUT = ROOT / "docs/references/breast_sculpt_fusion_v1/BREAST_SCULPT_FUSION_BLEND.json"
DOSES = {
 "fusion_suave": {"voxel_size": .006, "smooth_factor": .5, "smooth_iterations": 6, "lobes_per_side": [
   {"rx": .038, "ry": .046, "rz": .050, "cx": .058, "cy": -.132, "cz": 1.052},
   {"rx": .043, "ry": .050, "rz": .053, "cx": .088, "cy": -.144, "cz": 1.058},
   {"rx": .042, "ry": .048, "rz": .050, "cx": .122, "cy": -.142, "cz": 1.066}]},
 "fusion_media": {"voxel_size": .006, "smooth_factor": .5, "smooth_iterations": 8, "lobes_per_side": [
   {"rx": .045, "ry": .055, "rz": .058, "cx": .060, "cy": -.136, "cz": 1.055},
   {"rx": .050, "ry": .060, "rz": .062, "cx": .090, "cy": -.146, "cz": 1.060},
   {"rx": .046, "ry": .055, "rz": .056, "cx": .122, "cy": -.142, "cz": 1.066}]},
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
            o = bpy.data.objects.new("Trazo_Fusion_Proto_" + name, base_mesh.copy()); scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o
            parts = [o]
            for side in (-1, 1):
                for lobe in p["lobes_per_side"]:
                    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(side * lobe["cx"], lobe["cy"], lobe["cz"])); sp = bpy.context.active_object; sp.scale = (lobe["rx"], lobe["ry"], lobe["rz"]); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); sp.data.materials.clear(); sp.data.materials.append(base_material); parts.append(sp)
            bpy.ops.object.select_all(action="DESELECT")
            for part in parts: part.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.join()
            rm = o.modifiers.new("voxel_fusion", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = p["voxel_size"]; rm.use_smooth_shade = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=rm.name)
            # Smooth restringido a zona mamaria frontal por vertex group
            me = o.data; vg = o.vertex_groups.new(name="fusion_zone"); ids = []
            for v in me.vertices:
                w = o.matrix_world @ v.co
                if 0.975 <= w.z <= 1.165 and 0.020 <= abs(w.x) <= 0.235 and w.y < 0.015: ids.append(v.index)
            vg.add(ids, 1.0, "REPLACE"); smod = o.modifiers.new("smooth_fusion", "SMOOTH"); smod.factor = p["smooth_factor"]; smod.iterations = p["smooth_iterations"]; smod.vertex_group = "fusion_zone"; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=smod.name)
            V = verts_of(o); m = metrics(V); deltas = {k: round((m[k] - bm[k]) * 1000, 3) for k in bm}; stats = topo_stats(o); fp = MEDIA / f"fusion_{name}_front.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); proto_blend = ROOT / "build" / f"trazo_breast_sculpt_fusion_{name}.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(proto_blend)); samples.append({"name": name, "params": p, "method": {"join_overlapping_meshes": True, "remesh_mode": "VOXEL", "voxel_size_m": p["voxel_size"], "smooth_factor": p["smooth_factor"], "smooth_iterations": p["smooth_iterations"], "smooth_zone": "x 0.020–0.235 abs, z 0.975–1.165, y<0.015", "smooth_zone_vertices": len(ids)}, "topology": stats, "render": str(fp.relative_to(ROOT)).replace("\\", "/"), "prototype_blend": str(proto_blend.relative_to(ROOT)).replace("\\", "/"), "mesh_metrics": m, "mesh_deltas_mm": deltas}); print("SCULPT_FUSION_RENDERED", name, stats, flush=True)
        except Exception as e:
            samples.append({"name": name, "params": p, "method": {"applied": False}, "error": repr(e)}); print("SCULPT_FUSION_ERROR", name, repr(e), flush=True)
    reg = {"schema": "trazo.breast_sculpt_fusion_blend/1", "generated_at": now(), "status": "PROTOTIPO_ESCULPIR_FUSION_GENERADO / NO_APROBADO", "source_v03": {"path": str(SRC.relative_to(ROOT)).replace("\\", "/"), "exists": src_exists, "sha256_registry_file": src_rep_sha, "loaded_blend": str(src), "loaded_sha256": src_sha}, "dose_definitions_m": DOSES, "operation": "JOIN de base v03 evaluada (piernas aplicadas) + cadenas de 3 elipsoides internos por lado; Voxel Remesh + Smooth limitado zona mamaria; malla derivada nueva", "prototype_shape_keys": 0, "inherits": {"v03_legs_baked": True, "shape_keys_preserved": False, "original_v03_untouched": True}, "baseline_metrics_v03_evaluated": bm, "samples": samples, "limits": ["Prototipo derivado: pierde shape keys/armature/posible UV uvlayers del original; no integrado al generador.", "Lóbulos elipsoidales gruesos; puede haber costuras/artefactos de boolean y topología no riggeable.", "No validado/publicado; R6 no validado; R7 0/368233; no aprobado por usuario."], "approval": {"measurement_fit": False, "R6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO"}}
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("SCULPT_FUSION_OK", json.dumps({"samples": [{"name": s["name"], "ok": "error" not in s, "topology": s.get("topology"), "deltas_mm": {k: s.get("mesh_deltas_mm", {}).get(k) for k in ("waist_width_m", "waist_depth_m", "hip_width_m", "bust_width_m", "bust_projection_front_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m")}} for s in samples]}, ensure_ascii=False))


if __name__ == "__main__": main()
