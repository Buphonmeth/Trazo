#!/usr/bin/env python3
"""Muestra experimental T3 v02: variantes de dosis alta de morphs existentes.

Ejecutar:
  blender --background assets/blender/mpfb_R5v4_R6_candidate_curve10.blend --python tools/blender_t3_showcase_v02.py -- --out docs/references/morph_candidates/T3_SHOWCASE_V02.json

Mide con las cotas de la malla T3 (§30), renderiza 7 variantes ×3 vistas y guarda
solo un BLEND/GLB de la muestra global. NO es candidato aprobado ni valida R1–R6.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
SOURCE_SHA_EXPECTED = "48455da3c43a2c88f3ed1c0cf4fd068518d7efcd3e67bbba8c05dddc7a625eaf"
GUIDE_DOC = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
V01 = ROOT / "docs/references/morph_candidates/T3_MORPH_V01_CANDIDATE.json"
MEDIA = ROOT / "docs/media/3d/candidates/t3_morph_v02_showcase"
OUTDIR = ROOT / "assets/models/candidates/t3_morph_v02_showcase"
VARIANTS = {
 "bust_sag": {"purpose": "R1/R6: más caída y volumen inferior de busto", "mods": {"breast-trans-down": 1.0, "breast-volume-vert-down": .55, "breast-point-decr": .55}},
 "glutes": {"purpose": "R2: glúteos más llenos/proyectados", "mods": {"buttocks-volume-incr": 1.0, "hip-scale-depth-incr": .22}},
 "hips": {"purpose": "R5: más cadera horizontal/circunferencia (a vigilar)", "mods": {"measure-hips-circ-incr": .70, "hip-scale-horiz-incr": .20}},
 "thighs": {"purpose": "R3: muslos con más masa", "mods": {"measure-thigh-circ-incr": .70}},
 "calves": {"purpose": "R3: pantorrillas con más masa", "mods": {"measure-calf-circ-incr": .35}},
 "waist_decr": {"purpose": "R4: cintura más estrecha como control de dirección", "mods": {"measure-waist-circ-decr": .40}},
}
GLOBAL_KEYS = ["bust_sag", "glutes", "hips", "thighs", "calves", "waist_decr"]


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(args)
    outjson = Path(a.out); outjson = outjson if outjson.is_absolute() else ROOT / outjson; outjson.parent.mkdir(parents=True, exist_ok=True); MEDIA.mkdir(parents=True, exist_ok=True); OUTDIR.mkdir(parents=True, exist_ok=True)
    source = Path(bpy.data.filepath); ssha = sha(source); guide_doc = json.loads(GUIDE_DOC.read_text(encoding="utf-8")); guide = guide_doc["mesh_as_spatial_guide"]; v01_doc = json.loads(V01.read_text(encoding="utf-8")); baseline_renders = v01_doc["baseline_renders"]
    obj = bpy.data.objects.get(OBJ); kb = obj.data.shape_keys.key_blocks; values0 = {k.name: float(k.value) for k in kb}
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh(); V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); oe.to_mesh_clear(); return V
    def span(a, ax): return float(a[:, ax].max() - a[:, ax].min()) if len(a) else float("nan")
    def central(W, gap):
        if len(W) == 0: return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]; starts = np.r_[0, cuts + 1]; ends = np.r_[cuts, len(xs) - 1]
        for s, e in zip(starts, ends):
            if xs[s] <= 0 <= xs[e]: return W[order[s:e + 1]]
        i = int(np.argmin(np.abs(xs))); return W[order[i:i + 1]]
    def metrics(V):
        half = guide["band_half_m"]; z = guide["z"]
        def band(zz, gap=.015, central_only=True, right=False):
            W = V[np.abs(V[:, 2] - zz) <= half]; W = central(W, gap) if central_only else W
            if right: W = W[W[:, 0] > 0]
            return {"x_width_m": span(W, 0), "y_depth_m": span(W, 1), "y_min_m": float(W[:, 1].min()) if len(W) else float("nan"), "y_max_m": float(W[:, 1].max()) if len(W) else float("nan"), "n": int(len(W))}
        b = band(z["bust"]); w = band(z["waist"]); h = band(z["hip"], gap=.030); t = band(z["thigh"], central_only=False, right=True); c = band(z["calf"], central_only=False, right=True)
        return {"bust_width_m": b["x_width_m"], "bust_projection_front_m": -b["y_min_m"], "waist_width_m": w["x_width_m"], "waist_depth_m": w["y_depth_m"], "hip_width_m": h["x_width_m"], "glute_projection_back_m": h["y_max_m"], "thigh_width_m": t["x_width_m"], "calf_width_m": c["x_width_m"]}
    def reset(): [setattr(kb[n], "value", values0[n]) for n in values0]
    def apply(mods):
        for n, val in mods.items():
            if n not in kb: raise KeyError(n)
            kb[n].value = float(val)
        bpy.context.view_layer.update()
        return {n: round(float(kb[n].value), 5) for n in mods}
    baseline = metrics(verts())
    variants = {}
    # individuales + global
    defs = dict(VARIANTS); gmods = {}
    for k in GLOBAL_KEYS: gmods.update(VARIANTS[k]["mods"])
    defs["global_showcase"] = {"purpose": "muestra global combinada de todas las regiones; NO candidata a aprobación", "mods": gmods}
    for tag, dd in defs.items():
        reset(); setv = apply(dd["mods"]); V = verts(); m = metrics(V)
        deltas = {k: {"before": baseline[k], "after": m[k], "delta_mm": round((m[k] - baseline[k]) * 1000, 3), "delta_pct": round((m[k] - baseline[k]) / baseline[k] * 100, 4) if baseline[k] else None} for k in baseline}
        waist_ok = abs(deltas["waist_width_m"]["delta_mm"]) <= .1 and abs(deltas["waist_depth_m"]["delta_mm"]) <= .1
        # R5 no es un guard automático: se reporta si el ancho de cadera crece más que glúteo/proyección, muslo, pantorrilla o busto.
        growth = {k: deltas[k]["delta_mm"] for k in ("hip_width_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m", "bust_width_m")}
        hip_largest = growth["hip_width_m"] > max(growth["glute_projection_back_m"], growth["thigh_width_m"], growth["calf_width_m"], growth["bust_width_m"])
        variants[tag] = {"purpose": dd["purpose"], "modifications": dd["mods"], "applied_key_values": setv, "metrics": m, "deltas": deltas, "guards": {"R4_waist_le_0_1mm": bool(waist_ok), "R5_hip_width_is_largest_growth": bool(hip_largest), "R5_note": "si True, R5 requiere revisión/rechazo de la dosis; no es aprobación", "R6_measured": False}, "render_tag": tag}
    reset(); V0 = verts(); restore_diff = float(np.abs(V0 - (verts())).max()); keys_restored = all(abs(float(kb[n].value) - values0[n]) < 1e-9 for n in values0)
    # Render baseline reuse: candidatos v02 en 8 muestras para velocidad; baseline v01 en 12; se documenta.
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara"); center = Vector((0, 0, 0.779)); scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 8; scene.cycles.use_denoising = True; scene.render.resolution_x = 900; scene.render.resolution_y = 1200; scene.render.resolution_percentage = 100; scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False
    def render(tag, view):
        loc = Vector((0, -5.092, .779)) if view == "front" else (Vector((5.092, 0, .779)) if view == "side" else Vector((0, 5.092, .779)))
        cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update(); fp = MEDIA / f"{tag}_{view}.png"; scene.render.filepath = str(fp); bpy.ops.render.render(write_still=True); return str(fp.relative_to(ROOT)).replace("\\", "/")
    for tag, dd in defs.items():
        reset(); apply(dd["mods"]); renders = {}
        for view in ("front", "side", "back"): renders[view] = render(tag, view)
        variants[tag]["renders"] = renders
        print("SHOWCASE_VARIANT", tag, json.dumps({"deltas_mm": {k: variants[tag]["deltas"][k]["delta_mm"] for k in ("bust_width_m", "bust_projection_front_m", "waist_width_m", "waist_depth_m", "hip_width_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m")}, "R4_ok": variants[tag]["guards"]["R4_waist_le_0_1mm"], "R5_hip_largest": variants[tag]["guards"]["R5_hip_width_is_largest_growth"]}, ensure_ascii=False), flush=True)
    # guardar global
    reset(); apply(gmods); bpy.context.view_layer.update(); gblend = OUTDIR / "trazo_t3_showcase_v02_global.blend"; gglb = OUTDIR / "trazo_t3_showcase_v02_global.glb"
    bpy.ops.wm.save_as_mainfile(filepath=str(gblend));
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in bpy.data.objects:
        if o.type == "MESH": o.select_set(True)
    bpy.context.view_layer.objects.active = obj
    glb_info = {}
    try:
        bpy.ops.export_scene.gltf(filepath=str(gglb), export_format="GLB", use_selection=True, export_apply=False, export_morph=True, export_morph_normal=True, export_animations=False, export_skins=True, export_cameras=False, export_lights=False); glb_info = {"path": str(gglb.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(gglb), "size": gglb.stat().st_size}
    except Exception as e: glb_info = {"error": repr(e)}
    reg = {"schema": "trazo.t3_showcase/1", "generated_at": now(), "status": "MUESTRA_EXPERIMENTAL_PARA_DECISION / NO APROBADA", "source": {"blend": "assets/blender/mpfb_R5v4_R6_candidate_curve10.blend", "sha256": ssha, "expected_sha256": SOURCE_SHA_EXPECTED, "hash_match": ssha == SOURCE_SHA_EXPECTED, "not_saved": True}, "mesh_as_spatial_guide": guide, "baseline_metrics": baseline, "baseline_renders": baseline_renders, "variants": variants, "global_showcase": {"blend": str(gblend.relative_to(ROOT)).replace("\\", "/"), "blend_sha256": sha(gblend), "glb": glb_info, "status": "MUESTRA_GLOBAL_EXPERIMENTAL_NO_CANDIDATA"}, "restoration": {"all_key_values_restored": keys_restored, "max_abs_vertex_diff_m": restore_diff}, "method": {"render_samples": 8, "baseline_render_samples": 12, "note": "baseline reutilizado de v01; variantes v02 renderizadas 8 muestras; cámara y luces de la escena fuente"}, "decision": {"approved": False, "measurement_fit": False, "r1_r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO", "note": "Muestra para decidir dirección/dosis; no base aprobada. R4/R5 se reportan como guards informativos; R6 no medido aquí."}}
    reset(); outjson.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("T3_SHOWCASE_V02_OK", json.dumps({"status": reg["status"], "hash_match": ssha == SOURCE_SHA_EXPECTED, "variants": {k: {"R4_ok": v["guards"]["R4_waist_le_0_1mm"], "R5_hip_largest": v["guards"]["R5_hip_width_is_largest_growth"], "deltas_mm": {kk: v["deltas"][kk]["delta_mm"] for kk in ("waist_width_m", "waist_depth_m", "hip_width_m", "thigh_width_m", "calf_width_m", "glute_projection_back_m", "bust_width_m", "bust_projection_front_m")}} for k, v in variants.items()}, "global_blend": reg["global_showcase"]["blend"], "glb": glb_info, "restore": restore_diff}, ensure_ascii=False))


if __name__ == "__main__":
    main()
