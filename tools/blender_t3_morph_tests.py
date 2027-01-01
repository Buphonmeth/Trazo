#!/usr/bin/env python3
"""Pruebas controladas de morphs T3 usando la malla como guía espacial.

Ejecutar:
  blender --background <T3 blend> --python tools/blender_t3_morph_tests.py -- --out docs/references/morph_tests/T3_MORPH_TESTS.json

No guarda el blend ni un candidato: modifica shape keys en memoria, mide la
malla evaluada antes/después y restaura. Las cotas z de bandas se derivan de la
T3 base y quedan fijas para todos los tests. Geometría 3D de malla, no render
ni verdad anatómica validada.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def args_parse():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); return ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def main():
    args = args_parse(); out = Path(args.out); out = out if out.is_absolute() else ROOT / out; out.parent.mkdir(parents=True, exist_ok=True)
    obj = bpy.data.objects.get(OBJ)
    if obj is None or obj.type != "MESH" or obj.data.shape_keys is None: raise SystemExit("T3 mesh/shape keys no encontrados")
    sk = obj.data.shape_keys; kb = sk.key_blocks; names_before = [k.name for k in kb]; values0 = {k.name: float(k.value) for k in kb}
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh()
        V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=np.float64); n = len(me.vertices); oe.to_mesh_clear(); return V, n
    V0, nverts = verts(); zmin, zmax = float(V0[:, 2].min()), float(V0[:, 2].max()); H = zmax - zmin
    def slab(V, z, half): return V[np.abs(V[:, 2] - z) <= half]
    def central(W, gap=0.015):
        # cluster de x que contiene el centro; separa brazos del torso usando huecos de la malla
        if not len(W): return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]; starts = np.r_[0, cuts + 1]; ends = np.r_[cuts, len(xs) - 1]
        for a, b in zip(starts, ends):
            if xs[a] <= 0.0 <= xs[b]: return W[order[a:b + 1]]
        return W[order[int(np.argmin(np.abs(xs)))]:int(np.argmin(np.abs(xs))) + 1]
    def span(a, ax): return float(a[:, ax].max() - a[:, ax].min()) if len(a) else float("nan")
    def width_profile(V, half): return np.array([span(central(slab(V, zmin + u * H, half), gap=0.015), 0) for u in guide_us])
    # Candidatos de cotas por geometría base (perfil central x). Luego se refinan con búsqueda discreta.
    guide_us = np.linspace(0.08, 0.98, 181); half = 0.016 * H
    prof = width_profile(V0, half)
    def best(zrange, mode):
        idx = [i for i, u in enumerate(guide_us) if zrange[0] <= u <= zrange[1]]; j = int(idx[int(np.argmax(prof[idx]))] if mode == "max" else idx[int(np.argmin(prof[idx]))]); return float(guide_us[j])
    def plateau(range_u, vals, mode="max", rel=0.005):
        idx = [i for i, u in enumerate(guide_us) if range_u[0] <= u <= range_u[1]]; sub = vals[idx]; bestv = float(np.max(sub) if mode == "max" else np.min(sub)); chosen = [guide_us[i] for i in idx if abs(float(vals[i]) - bestv) <= rel * max(abs(bestv), 1e-9)]; return float(np.median(chosen)), [round(float(chosen[0]), 3), round(float(chosen[-1]), 3)]
    u_bust, bust_plateau = plateau((0.68, 0.72), prof, "max")  # por encima de u~.73 los brazos se fusionan con el torso en la malla
    u_waist, waist_plateau = plateau((0.55, 0.66), prof, "min")
    # proyección posterior en la zona de cadera/glúteo; meseta interior
    def hip_cluster(V, z): return central(slab(V, z, half), gap=0.030)
    backprof = np.array([float(hip_cluster(V0, zmin + u * H)[:, 1].max()) if len(hip_cluster(V0, zmin + u * H)) else 0.0 for u in guide_us])
    u_hip, hip_plateau = plateau((0.44, 0.58), backprof, "max", rel=0.002)
    # Pierna derecha (x>0): ancho unilateral en muslo y pantorrilla.
    def side_width(z):
        W = slab(V0, z, half); return span(W[W[:, 0] > 0], 0)
    prof_side = np.array([side_width(zmin + u * H) for u in guide_us])
    u_thigh, thigh_plateau = plateau((0.39, 0.48), prof_side, "max", rel=0.005); u_calf, calf_plateau = plateau((0.20, 0.29), prof_side, "max", rel=0.005)  # dentro de la zona que deforma measure-calf-circ-incr
    z_of = lambda u: zmin + float(u) * H
    guides = {"zmin": zmin, "zmax": zmax, "height": H, "band_half_m": half, "bust_u": u_bust, "waist_u": u_waist, "hip_u": u_hip, "thigh_u": u_thigh, "calf_u": u_calf, "z": {k: z_of(v) for k, v in {"bust": u_bust, "waist": u_waist, "hip": u_hip, "thigh": u_thigh, "calf": u_calf}.items()}, "rule": "cotas derivadas de la malla T3 base: torso=cluster x central que contiene 0 (umbral .015m torso/.030m cadera); busto/cintura por extremos de ancho central; cadera/glúteo por proyección posterior máxima; muslo/pantorrilla por ancho unilateral derecho; u elegida como mediana de meseta interior, no borde", "plateaus_u": {"bust": bust_plateau, "waist": waist_plateau, "hip_glute": hip_plateau, "thigh": thigh_plateau, "calf": calf_plateau}}
    def metrics(V):
        def m_band(z, central_only=True, halfband=half, side=None, gap=0.015):
            W = slab(V, z, halfband); W = central(W, gap=gap) if central_only else W
            if side == "right": W = W[W[:, 0] > 0]
            return {"x_width_m": span(W, 0), "y_depth_m": span(W, 1), "y_min_m": float(W[:, 1].min()) if len(W) else float("nan"), "y_max_m": float(W[:, 1].max()) if len(W) else float("nan"), "n": int(len(W))}
        b = m_band(z_of(u_bust), gap=0.015); w = m_band(z_of(u_waist), gap=0.015); h = m_band(z_of(u_hip), gap=0.030); t = m_band(z_of(u_thigh), central_only=False, side="right"); c = m_band(z_of(u_calf), central_only=False, side="right")
        return {"bust": b, "waist": w, "hip": h, "thigh": t, "calf": c, "bust_projection_front_m": -b["y_min_m"], "bust_width_m": b["x_width_m"], "waist_width_m": w["x_width_m"], "waist_depth_m": w["y_depth_m"], "hip_width_m": h["x_width_m"], "glute_projection_back_m": h["y_max_m"], "thigh_width_m": t["x_width_m"], "calf_width_m": c["x_width_m"]}
    base = metrics(V0)
    # repetibilidad y sensibilidad de banda
    reps = [metrics(verts()[0]) for _ in range(3)]; repkeys = ["waist_width_m", "waist_depth_m", "bust_projection_front_m", "glute_projection_back_m"]; repeat = {k: round(max(abs(r[k] - base[k]) for r in reps), 9) for k in repkeys}
    band_sens = []
    for dz in (-0.01 * H, -0.005 * H, 0.005 * H, 0.01 * H):
        ww = metrics(V0)["waist_width_m"]; W = slab(V0, z_of(u_waist) + dz, half); W = central(W, gap=0.015); band_sens.append({"dz_m": dz, "dz_pct_H": round(dz / H * 100, 3), "waist_width_m": span(W, 0), "delta_vs_baseline_m": span(W, 0) - ww})
    sens_max = max(abs(x["delta_vs_baseline_m"]) for x in band_sens)
    tests_def = [
        {"id": "positive_control_waist_circ_incr", "key": "measure-waist-circ-incr", "delta": 0.05, "purpose": "control positivo de cintura"},
        {"id": "bust_circ_decr", "key": "measure-bust-circ-incr", "delta": -0.05, "purpose": "R1/R4: busto no debería mover cintura (key ya está en 1.0; se prueba descenso controlado)"},
        {"id": "breast_trans_down_incr", "key": "breast-trans-down", "delta": 0.05, "purpose": "R1/R4: caída/volumen de busto no debería mover cintura"},
        {"id": "hips_circ_incr", "key": "measure-hips-circ-incr", "delta": 0.05, "purpose": "R5/R4: cadera no debería mover cintura"},
        {"id": "hip_scale_horiz_incr", "key": "hip-scale-horiz-incr", "delta": 0.02, "purpose": "R5/R4: ancho pelvis no debería mover cintura"},
        {"id": "hip_scale_depth_incr", "key": "hip-scale-depth-incr", "delta": 0.02, "purpose": "R2/R4: profundidad cadera/glúteo no debería mover cintura"},
        {"id": "buttocks_volume_incr", "key": "buttocks-volume-incr", "delta": 0.05, "purpose": "R2/R4: glúteos no deberían mover cintura"},
        {"id": "thigh_circ_incr", "key": "measure-thigh-circ-incr", "delta": 0.04, "purpose": "R3/R4: muslo no debería mover cintura"},
        {"id": "calf_circ_incr", "key": "measure-calf-circ-incr", "delta": 0.02, "purpose": "R3/R4: pantorrilla no debería mover cintura"},
    ]
    tests = []
    for td in tests_def:
        name = td["key"]
        if name not in kb: tests.append({**td, "error": "shape_key_missing"}); continue
        before = float(kb[name].value); kb[name].value = before + float(td["delta"]); V1, _ = verts(); m = metrics(V1)
        # cambio relativo y absoluto de todas las métricas relevantes vs baseline
        d = {}
        for k in ("waist_width_m", "waist_depth_m", "bust_width_m", "bust_projection_front_m", "hip_width_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m"):
            d[k] = {"before": base[k], "after": m[k], "delta_m": m[k] - base[k], "delta_mm": round((m[k] - base[k]) * 1000.0, 3), "delta_pct": round((m[k] - base[k]) / base[k] * 100.0, 4) if base[k] else None}
        tests.append({**td, "key_value_before": before, "key_value_after": float(kb[name].value), "delta": d, "waist_width_delta_mm": d["waist_width_m"]["delta_mm"], "waist_depth_delta_mm": d["waist_depth_m"]["delta_mm"], "waist_delta_over_band_sensitivity": round(abs(d["waist_width_m"]["delta_m"]) / sens_max, 3) if sens_max > 0 else None, "primary_target_delta": d.get({"bust_circ_decr": "bust_width_m", "breast_trans_down_incr": "bust_projection_front_m", "hips_circ_incr": "hip_width_m", "hip_scale_horiz_incr": "hip_width_m", "hip_scale_depth_incr": "glute_projection_back_m", "buttocks_volume_incr": "glute_projection_back_m", "thigh_circ_incr": "thigh_width_m", "calf_circ_incr": "calf_width_m", "positive_control_waist_circ_incr": "waist_width_m"}.get(td["id"], "waist_width_m"))})
        kb[name].value = before
    # verificación de restauración
    restored = all(abs(float(kb[k].value) - values0[k]) < 1e-9 for k in values0); V2, _ = verts(); restore_diff = float(np.abs(V2 - V0).max())
    positive = next((t for t in tests if t["id"] == "positive_control_waist_circ_incr" and "delta_mm" not in t), None)
    reg = {"schema": "trazo.t3_morph_tests/1", "generated_at": now(), "status": "TESTS_GUIADOS_POR_MALLA_EJECUTADOS / NO_APRUEBA_MORPHS", "source": {"blend": bpy.data.filepath.replace("\\", "/"), "sha256": sha(bpy.data.filepath), "not_saved": True, "note": "shape keys perturbadas en memoria sobre el blend cargado; no se guardó blend modificado"}, "mesh": {"object": OBJ, "evaluated_vertices": nverts, "shape_keys": len(kb), "basis_vertices": len(V0), "z_min": zmin, "z_max": zmax, "height": H}, "mesh_as_spatial_guide": guides, "baseline_metrics": base, "repeatability": {"repetitions": 3, "max_abs_diff": repeat, "note": "misma malla y mismo algoritmo; el ruido numérico es el piso de repetición"}, "waist_band_sensitivity": {"tests": band_sens, "max_abs_width_change_m": sens_max, "note": "sensibilidad geométrica al desplazar la banda ±0.5/1 % de H; no es una tolerancia aprobada"}, "tests": tests, "restoration": {"all_key_values_restored": restored, "max_abs_vertex_diff_after_restore_m": restore_diff}, "decision": {"tolerance_R4_approved": False, "morph_applied_to_canonical": False, "R1_R6_validated": False, "note": "Resultados para fijar tolerancias con el usuario; ningún morph se guardó como candidato. R1–R3 proxies no sustituyen revisión de forma/volumen; R6 no se prueba con este script."}, "measurement_fit": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    out.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    csvp = out.with_suffix(".csv")
    with open(csvp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["test_id", "shape_key", "delta", "waist_width_delta_mm", "waist_depth_delta_mm", "bust_width_delta_mm", "bust_projection_delta_mm", "hip_width_delta_mm", "glute_projection_delta_mm", "thigh_width_delta_mm", "calf_width_delta_mm"]); 
        for t in tests:
            if "delta_mm" in t: continue
            d = t["delta"]; w.writerow([t["id"], t["key"], t["delta"], t["waist_width_delta_mm"], t["waist_depth_delta_mm"], d["bust_width_m"]["delta_mm"], d["bust_projection_front_m"]["delta_mm"], d["hip_width_m"]["delta_mm"], d["glute_projection_back_m"]["delta_mm"], d["thigh_width_m"]["delta_mm"], d["calf_width_m"]["delta_mm"]])
    print("T3_MORPH_TESTS_OK", json.dumps({"source": reg["source"]["blend"], "guide_z": guides["z"], "guide_u": {k: guides[k] for k in ("bust_u", "waist_u", "hip_u", "thigh_u", "calf_u")}, "baseline": {k: base[k] for k in ("waist_width_m", "waist_depth_m", "bust_width_m", "bust_projection_front_m", "hip_width_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m")}, "repeatability": repeat, "band_sensitivity_m": sens_max, "tests": [{"id": t["id"], "waist_width_delta_mm": t.get("waist_width_delta_mm"), "waist_depth_delta_mm": t.get("waist_depth_delta_mm"), "delta_over_sens": t.get("waist_delta_over_band_sensitivity")} for t in tests], "restored": restored, "restore_diff": restore_diff}, ensure_ascii=False))


if __name__ == "__main__":
    main()
