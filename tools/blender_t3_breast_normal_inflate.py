#!/usr/bin/env python3
"""Control experimental de plenitud/origen mamario: nueva shape key sobre T3 (no canónica).
Desplaza tejido mamario interno hacia medial/anterior, excluyendo zona de areola.
Ejecutar: blender --background T3.blend --python tools/blender_t3_breast_origin_control.py
"""
from __future__ import annotations
import hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"; NEWKEY = "breast_inner_volume_inflate_v1"
SOURCE_SHA = "48455da3c43a2c88f3ed1c0cf4fd068518d7efcd3e67bbba8c05dddc7a625eaf"
GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
MEDIA = ROOT / "docs/media/3d/breast_normal_inflate_v1"; OUT = ROOT / "docs/references/breast_normal_inflate_v1/BREAST_NORMAL_INFLATE_SAMPLES_BLEND.json"
AMP = 0.018  # metros de inflado normal a key=1.0
DOSES = [0.0, 0.25, 0.50, 0.75, 1.0]
AREOLA_X, AREOLA_Z = 0.1324, 1.0648


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    MEDIA.mkdir(parents=True, exist_ok=True); OUT.parent.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath); ssha = sha(src); gd = json.loads(GUIDE.read_text(encoding="utf-8")); guide = gd["mesh_as_spatial_guide"]; gd_base = gd["baseline_metrics"]; obj = bpy.data.objects[OBJ]; sk = obj.data.shape_keys; kb = sk.key_blocks; assert all(abs(obj.matrix_world[i][j] - (1 if i == j else 0)) < 1e-6 for i in range(4) for j in range(4)), "objeto no identidad: no usar coords world como locales"
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); oe.to_mesh_clear(); return V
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
            return {"x": span(W, 0), "y": span(W, 1), "y_min": float(W[:, 1].min()) if len(W) else float("nan"), "y_max": float(W[:, 1].max()) if len(W) else float("nan"), "n": len(W)}
        b = band(z["bust"]); w = band(z["waist"]); h = band(z["hip"], gap=.030); t = band(z["thigh"], cent=False, right=True); c = band(z["calf"], cent=False, right=True)
        return {"bust_width_m": b["x"], "bust_projection_front_m": -b["y_min"], "waist_width_m": w["x"], "waist_depth_m": w["y"], "hip_width_m": h["x"], "glute_projection_back_m": h["y_max"], "thigh_width_m": t["x"], "calf_width_m": c["x"]}
    V0 = verts(); bm = metrics(V0); basis = kb["Basis"]; VB = np.asarray([tuple(basis.data[i].co) for i in range(len(basis.data))], dtype=float)
    # La malla evaluada (13.380) difiere de la Basis completa (19.158) por Hide helpers.
    # El campo y la nueva shape key deben cubrir TODOS los vértices de la Basis:
    # reconstruimos la mezcla actual Basis + sum(value*(key-Basis)) en el dominio completo.
    Vfull = VB.copy()
    for k in kb:
        if k.name == "Basis":
            continue
        kv = float(k.value)
        if abs(kv) > 1e-9:
            kd = np.asarray([tuple(k.data[i].co) for i in range(len(k.data))], dtype=float)
            Vfull += kv * (kd - VB)
    # Field transparente: solo superficie frontal de ambos senos; areola excluida radialmente (x,z).
    x, y, z = Vfull[:, 0], Vfull[:, 1], Vfull[:, 2]; ax = np.abs(x)
    # Normales por área desde la topología sobre la mezcla completa (Vfull).
    N = np.zeros_like(Vfull); polys = obj.data.polygons
    for poly in polys:
        ids = list(poly.vertices); a = Vfull[ids[0]]; n = np.zeros(3)
        for j in range(1, len(ids) - 1):
            n += np.cross(Vfull[ids[j]] - a, Vfull[ids[j + 1]] - a)
        ln = np.linalg.norm(n)
        if ln > 1e-12:
            n = n / ln
            for ii in ids: N[ii] += n
    nrm = np.linalg.norm(N, axis=1, keepdims=True); N = np.divide(N, nrm, out=np.zeros_like(N), where=nrm > 1e-12)
    ctr = np.array([0.0, 0.0, 0.78]); radial = Vfull - ctr; outward_dot = np.sum(N * radial, axis=1); 
    # corregir orientación: si la normal tiene componente radial hacia dentro, invertirla
    flipmask = outward_dot < 0; N[flipmask] *= -1.0; outward_dot = np.abs(outward_dot); outward_frac = float(np.mean(outward_dot > 0))
    gx = np.exp(-0.5 * ((ax - 0.060) / 0.035) ** 2); gz = np.exp(-0.5 * ((z - 1.065) / 0.033) ** 2); fy = np.clip((-y - 0.035) / 0.055, 0.0, 1.0); r = np.sqrt((ax - AREOLA_X) ** 2 + (z - AREOLA_Z) ** 2); areola_mask = np.clip((r - 0.055) / 0.025, 0.0, 1.0); w = gx * gz * fy * areola_mask
    disp = N * (AMP * w)[:, None]; active = w > 1e-4
    outward_active = float(np.mean((outward_dot * w)[active] > 0)) if int(active.sum()) else None
    new = obj.shape_key_add(name=NEWKEY, from_mix=False); new.data.foreach_set("co", (VB + disp).astype(np.float32).ravel()); new.value = 0.0
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, .779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 12; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False; loc = Vector((0, -5.092, .779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
    samples = []
    for dose in DOSES:
        new.value = dose; bpy.context.view_layer.update(); V = verts(); m = metrics(V); d = {k: {"before": bm[k], "after": m[k], "delta_mm": round((m[k] - bm[k]) * 1000, 3)} for k in bm}; tag = str(dose).replace('.', '_'); fp = MEDIA / f"origin_dose_{tag}_front.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); samples.append({"dose": dose, "render": str(fp.relative_to(ROOT)).replace("\\", "/"), "mesh_metrics": m, "mesh_deltas": d}); print("ORIGIN_SAMPLE_RENDERED", dose, fp.name, flush=True)
    new.value = 0.0; Vrest = verts(); restore_diff = float(np.abs(Vrest - V0).max()); seed = ROOT / "build/t3_breast_normal_inflate_v1_seed.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(seed)); print("ORIGIN_SEED_SAVED", seed, flush=True)
    reg = {"schema": "trazo.breast_normal_inflate_blend/1", "generated_at": now(), "status": "CONTROL_EXPERIMENTAL_GENERADO / NO_APLICADO_A_CANONICA", "source": {"blend": "assets/blender/mpfb_R5v4_R6_candidate_curve10.blend", "sha256": ssha, "expected_sha256": SOURCE_SHA, "hash_match": ssha == SOURCE_SHA}, "custom_shape_key": NEWKEY, "field": {"type": "inflado normal hacia fuera del cuadrante interno mamario bilateral; campo gaussiano estrecho en borde medial; máscara radial excluye areola", "AMP_m_at_value1": AMP, "MX_m_at_value1": 0.0, "MY_m_at_value1": 0.0, "gx_center_abs_x": .060, "gx_sigma": .035, "gz_center_z": 1.065, "gz_sigma": .033, "fy_front_ramp": [-.035, -.09], "areola_center_abs_x": AREOLA_X, "areola_center_z": AREOLA_Z, "areola_preserve_radius_m": .055, "areola_ramp_end_m": .080, "dose_values": DOSES, "controls": {"normal_inflate_dose": "0..1"}, "active_vertices_weight_gt_1e-4": int(active.sum()), "max_weight": round(float(w.max()), 4), "mean_weight_active": round(float(w[active].mean()), 4), "normal_outward_fraction_all": round(outward_frac, 5), "normal_outward_fraction_active": round(outward_active, 5), "normal_method": "área-ponderada por caras sobre Vfull; normalizada"},"baseline_mesh_metrics": bm,"samples": samples,"restoration": {"max_abs_vertex_diff_m": restore_diff,"restored": restore_diff < 1e-7},"seed_blend": str(seed.relative_to(ROOT)).replace("\\", "/"),"limits": ["Control geométrico experimental generado por campo de desplazamiento; no es un morph MPFB validado ni verdad anatómica.", "Sin grupos mamarios en la malla: región por coordenadas + máscara de areola; revisar artefactos/autointerpenetración en renders.", "No aprobado; no aplicado a T3 canónica; R1–R6/R7 no validados."],"approval": {"measurement_fit": False, "r1_r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO"}}
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("ORIGIN_CONTROL_OK", json.dumps({"hash_match": ssha == SOURCE_SHA, "active_vertices": int(active.sum()), "max_weight": round(float(w.max()), 4), "restore_diff": restore_diff, "samples": [{"dose": r["dose"], "deltas_mm": {k: r["mesh_deltas"][k]["delta_mm"] for k in ("waist_width_m", "waist_depth_m", "hip_width_m", "bust_width_m", "bust_projection_front_m", "glute_projection_back_m")}} for r in samples]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
