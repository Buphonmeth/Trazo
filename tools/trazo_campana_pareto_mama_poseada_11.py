#!/usr/bin/env python3
"""Campaña Pareto mamaria de 11 controles sobre la malla visible poseada.

Reutiliza el raster y el motor NSGA-II de la campaña poseada de 10 controles.
Añade `trazo_mama_plenitud_lateral_v1` (dosis 0..1) como 11.º control. La
población inicial siembra el frente de 13 puntos de la campaña de 10 con la
clave nueva a 0, y se completa con candidatos iniciales de 11 dimensiones.

No aplica dosis, no modifica estado/candidato, no usa IA ni vuelve a medir la foto.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_multivista_auto as motor
import trazo_auditar_pareto_multivista as raster
import trazo_campana_pareto_mama_poseada as legacy

V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
B = ROOT / "build/calibracion_plenitud_lateral_11"
DATA = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz"
DATA_META = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.json"
PRIOR_JSON = ROOT / "build/campana_mama_poseada/CAMPANA_PARETO_MAMA_POSEADA.json"
ATLAS = V / "ATLAS_REGIONES_T3.npz"
LATERAL = V / "AJUSTE_GEOMETRICO_APP_ULTIMO.json"
FRONTAL = V / "OBJETIVO_FRONTAL_MAMA_REGIONAL.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
OUT = B / "CAMPANA_PARETO_MAMA_POSEADA_11.json"
KEY = "trazo_mama_plenitud_lateral_v1"
NAMES = list(motor.CONTROL_NAMES) + [KEY]
DIM = len(NAMES)
OBJECTIVES = ["lateral_rmse_train", "frontal_bulge_rmse_train"]
KEY_INDEX = NAMES.index(KEY)
KEY_DOSES = (0.0, 0.25, 0.5, 0.75, 1.0)
# Valores de referencia ya calculados con el raster de la campaña sobre los
# vértices visibles reales exportados del ensayo v1 (ver preparar script).
EXPECTED_KEY = {
    0.0: (19.975972, 13.826249, 19.687645, 14.049626),
    0.25: (19.975972, 13.285413, 19.687645, 13.482038),
    0.5: (19.975972, 12.611795, 19.687645, 12.849972),
    0.75: (19.975972, 11.921940, 19.687645, 12.124244),
    1.0: (19.975972, 10.986325, 19.687645, 11.211442),
}


class Evaluador11:
    def __init__(self, lateral, frontal, data=DATA):
        z = np.load(data, allow_pickle=False)
        self.names = [str(x) for x in z["control_names"]]
        if self.names != NAMES:
            raise RuntimeError("NOMBRES_DE_11_CONTROLES_INESPERADOS")
        self.initial = z["base_doses"].astype(np.float64)
        self.base = z["base_vertices_m"].astype(np.float64)
        self.rest = z["rest_visible_m"].astype(np.float64)
        self.low = z["low_slopes_m_per_dose"].astype(np.float64)
        self.high = z["high_slopes_m_per_dose"].astype(np.float64)
        tri = z["triangles_vertex_indices"].astype(np.int32)
        if self.initial.shape != (DIM,) or self.low.shape[0] != DIM or self.high.shape[0] != DIM:
            raise RuntimeError("DIMENSION_11_INESPERADA")
        old = np.load(legacy.OLD_DATA, allow_pickle=False)
        old_base = old["base_vertices_m"].astype(np.float64)
        old_tri = old["triangles_vertex_indices"].astype(np.int32)
        atlas = np.load(ATLAS, allow_pickle=False)
        audit = np.load(legacy.AUDIT_NPZ, allow_pickle=False)
        self.tri_lateral, self.tri_front, self.map_distance_max = legacy.seleccion_triangulos(tri, old_base, old_tri, atlas, audit)
        self.tri = tri
        self.lateral = lateral
        self.frontal = frontal
        self.cache, self.records = {}, []
        self.requests = self.cache_hits = 0
        self.tri_distintos_vs_rest = int(len(set(map(tuple, np.sort(tri, axis=1).tolist())) ^ set(map(tuple, np.sort(old_tri, axis=1).tolist()))) // 2)

    def vertices(self, x):
        x = np.asarray(x, dtype=float)
        dx = x - self.initial
        if dx.shape != (DIM,):
            raise ValueError("DOSIS_INVALIDA")
        slopes = np.where(dx[:, None, None] >= 0.0, self.high, self.low)
        return self.base + np.sum(slopes * dx[:, None, None], axis=0)

    def evaluar(self, x):
        x = np.asarray(x, dtype=float)
        if x.shape != (DIM,) or not np.all(np.isfinite(x)):
            raise ValueError("DOSIS_INVALIDA")
        if np.any(x < -1e-12) or np.any(x > 1 + 1e-12):
            raise ValueError("DOSIS_FUERA_DE_0_1")
        x = np.clip(x, 0.0, 1.0)
        key = tuple(np.round(x, 12).tolist())
        self.requests += 1
        if key in self.cache:
            self.cache_hits += 1
            return self.records[self.cache[key]]
        vertices = self.vertices(x)
        lres = raster.lateral_residual(vertices, self.tri_lateral, self.lateral)
        fres = raster.frontal_residual(vertices, self.tri_front, self.frontal)
        mt = raster.metrics(lres, fres)
        rec = {"id": len(self.records), "x": x.tolist(),
               "objetivos": [mt["train"]["lateral_rmse"], mt["train"]["frontal_bulge_rmse"]],
               "metricas": mt}
        self.cache[key] = rec["id"]
        self.records.append(rec)
        return rec


def _initial_candidates(evaluator, rng, size):
    """Mismos operadores de muestreo que el motor, con dimensión 11."""
    d = DIM
    keys, values = set(), []

    def add(x):
        x = np.clip(np.asarray(x, dtype=float), 0.0, 1.0)
        key = tuple(np.round(x, 12).tolist())
        if key not in keys and len(values) < size:
            keys.add(key)
            values.append(x)

    x0 = evaluator.initial
    add(x0)
    for j in range(d):
        for sign in (-1.0, 1.0):
            x = x0.copy()
            x[j] = np.clip(x[j] + sign * 0.20, 0.0, 1.0)
            add(x)
    for _ in range(32):
        add(x0 + rng.normal(0.0, 0.09, d))
    sobol = qmc.Sobol(d=d, scramble=True, seed=motor.SEED).random(16)
    for x in sobol:
        add(x)
    while len(values) < size:
        add(rng.uniform(0.0, 1.0, d))
    return values


def _write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _selftest():
    lateral = json.loads(LATERAL.read_text(encoding="utf-8"))
    frontal = json.loads(FRONTAL.read_text(encoding="utf-8"))
    ev = Evaluador11(lateral, frontal)
    if not np.array_equal(ev.vertices(ev.initial), ev.base):
        raise AssertionError("BASE_NO_REPRODUCIDA")
    r = ev.evaluar(ev.initial)
    if r["objetivos"][0] > 31.0 or r["objetivos"][1] > 31.0:
        raise AssertionError("OBJETIVOS_BASE_INESPERADOS")
    if abs(r["objetivos"][0] - 19.975972) > 2e-4 or abs(r["objetivos"][1] - 13.826249) > 2e-4:
        raise AssertionError(f"BASE_NO_COINCIDE_CAMPANA_10: {r['objetivos']}")
    for dose, exp in EXPECTED_KEY.items():
        x = ev.initial.copy()
        x[KEY_INDEX] = dose
        rec = ev.evaluar(x)
        train = rec["metricas"]["train"]
        test = rec["metricas"]["test"]
        got = (train["lateral_rmse"], train["frontal_bulge_rmse"], test["lateral_rmse"], test["frontal_bulge_rmse"])
        if any(abs(a - b) > 2e-4 for a, b in zip(got, exp)):
            raise AssertionError(f"CLAVE_DOSIS_{dose}_NO_REPRODUCE_V1: {got} vs {exp}")
    r2 = ev.evaluar(ev.initial.copy())
    if r2 is not r or ev.cache_hits < 1 or len(ev.records) != 5:
        raise AssertionError("CACHE_NO_REUTILIZADA")
    pts = [[1.0, 1.0], [0.8, 1.1], [1.1, 0.8], [0.9, 0.9]]
    if sorted(motor.nondominated_indices(pts)) != [1, 2, 3]:
        raise AssertionError("FRENTE_SELFTEST_FALLA")
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--population", type=int, default=56)
    ap.add_argument("--generations", type=int, default=12)
    a = ap.parse_args(argv)
    if a.self_test:
        assert _selftest()
        print("SELF_TEST_CAMPANA_MAMA_POSEADA_11 OK", flush=True)
        return 0
    if a.population < 8 or a.generations < 0:
        raise SystemExit("PRESUPUESTO_INVALIDO")
    t0 = time.perf_counter()
    state = json.loads(STATE.read_text(encoding="utf-8"))
    lateral = json.loads(LATERAL.read_text(encoding="utf-8"))
    frontal = json.loads(FRONTAL.read_text(encoding="utf-8"))
    prior = json.loads(PRIOR_JSON.read_text(encoding="utf-8"))
    ev = Evaluador11(lateral, frontal)
    inputs = {"state": STATE, "lateral": LATERAL, "frontal": FRONTAL, "atlas": ATLAS, "base_poseada": DATA, "base_poseada_meta": DATA_META,
              "prior_campaign_10": PRIOR_JSON, "render_manifest": RENDER_MANIFEST}
    hashes = {k: motor.sha256(p) for k, p in inputs.items()}
    state_before = hashes["state"]
    x0 = ev.initial.copy()
    if abs(float(state["morphs"].get(KEY, -1.0)) - float(x0[KEY_INDEX])) > 1e-9:
        raise RuntimeError("ESTADO_NO_TIENE_LA_CLAVE_A_0")
    # Línea base en reposo (misma topología) y línea base poseada.
    old = np.load(legacy.OLD_DATA, allow_pickle=False)
    old_base = old["base_vertices_m"].astype(np.float64)
    old_tri = old["triangles_vertex_indices"].astype(np.int32)
    atlas = np.load(ATLAS, allow_pickle=False)
    audit = np.load(legacy.AUDIT_NPZ, allow_pickle=False)
    lres_rest = raster.lateral_residual(old_base, old_tri[np.abs(old_base[old_tri][:, :, 0].mean(axis=1)) < 0.24], lateral)
    full = audit["vertices_full__inicio"].astype(float)
    visible = audit["vertices_render__inicio"].astype(float)
    _, ix = cKDTree(full).query(visible)
    region = atlas["vertex_region"][ix]
    torso_old = (region[old_tri] == 1).all(axis=1)
    fres_rest = raster.frontal_residual(old_base, old_tri[torso_old], frontal)
    rest_m = raster.metrics(lres_rest, fres_rest)
    lres_pose = raster.lateral_residual(ev.base, ev.tri_lateral, lateral)
    fres_pose = raster.frontal_residual(ev.base, ev.tri_front, frontal)
    pose_m = raster.metrics(lres_pose, fres_pose)
    base_rec = ev.evaluar(x0)
    if abs(base_rec["objetivos"][0] - pose_m["train"]["lateral_rmse"]) > 1e-6 or abs(base_rec["objetivos"][1] - pose_m["train"]["frontal_bulge_rmse"]) > 1e-6:
        raise RuntimeError("BASE_EVALUADOR_NO_COINCIDE_POSEADA")
    # Respuesta OFAT de la clave nueva (demás controles en su dosis base).
    ofat = []
    for dose in KEY_DOSES:
        x = x0.copy()
        x[KEY_INDEX] = dose
        rec = ev.evaluar(x)
        mt = rec["metricas"]
        ofat.append({"dosis_clave": dose, "id_geometria": rec["id"],
                     "lateral_rmse_train_px": round(mt["train"]["lateral_rmse"], 6),
                     "frontal_rmse_train_px": round(mt["train"]["frontal_bulge_rmse"], 6),
                     "lateral_rmse_holdout_px": round(mt["test"]["lateral_rmse"], 6),
                     "frontal_rmse_holdout_px": round(mt["test"]["frontal_bulge_rmse"], 6),
                     "frontal_max_train_px": round(mt["train"]["frontal_bulge_max"], 6),
                     "frontal_max_holdout_px": round(mt["test"]["frontal_bulge_max"], 6)})
    # Frente previo de 10 controles con la clave nueva a 0 como semilla.
    prior_pts = prior.get("frente", {}).get("puntos", [])
    prior_vectors = []
    for item in prior_pts:
        d = item.get("dosis", {})
        try:
            vec = [float(d[n]) for n in motor.CONTROL_NAMES]
        except KeyError:
            continue
        if any(not np.isfinite(v) or v < -1e-9 or v > 1 + 1e-9 for v in vec):
            continue
        prior_vectors.append(np.clip(np.asarray(vec + [0.0], dtype=float), 0.0, 1.0))
    if not prior_vectors:
        raise RuntimeError("FRENTE_PREVIO_10_NO_DISPONIBLE")
    rng = np.random.default_rng(motor.SEED)
    pop, seen = [], set()

    def add_pop(x):
        x = np.clip(np.asarray(x, dtype=float), 0.0, 1.0)
        k = tuple(np.round(x, 12).tolist())
        if k in seen:
            return False
        seen.add(k)
        pop.append(ev.evaluar(x)["id"])
        return True

    n_prior = 0
    for x in prior_vectors:
        if len(pop) >= a.population:
            break
        if add_pop(x):
            n_prior += 1
    generic = _initial_candidates(ev, rng, a.population)
    n_generic = 0
    for x in generic:
        if len(pop) >= a.population:
            break
        if add_pop(x):
            n_generic += 1
    while len(pop) < a.population:
        add_pop(rng.uniform(0.0, 1.0, DIM))
    if base_rec["id"] not in pop:
        raise RuntimeError("BASE_FUERA_DE_POBLACION_INICIAL")
    history = []
    for generation in range(a.generations):
        ranks, crowd = motor.rank_and_crowding(pop, ev.records)

        def tournament():
            aa, bb = rng.choice(pop, size=2, replace=False)
            if ranks[aa] < ranks[bb]:
                return aa
            if ranks[bb] < ranks[aa]:
                return bb
            return aa if rng.random() <= 0.5 else bb

        children = []
        while len(children) < a.population:
            pa = ev.records[tournament()]["x"]
            pb = ev.records[tournament()]["x"]
            for child in motor.cruzar_mutar(rng, pa, pb):
                children.append(ev.evaluar(child)["id"])
                if len(children) >= a.population:
                    break
        pop = motor.environmental_selection(pop + children, ev.records, a.population)
        front = motor.pareto_front(ev.records)
        history.append({"generacion": generation + 1, "poblacion": len(pop), "geometrias_archivo": len(ev.records), "frente_archivo": len(front),
                        "mejor_lateral_train": min(r["objetivos"][0] for r in front), "mejor_frontal_train": min(r["objetivos"][1] for r in front)})
        if (generation + 1) % 3 == 0 or generation + 1 == a.generations:
            print(f"GEN {generation+1}/{a.generations} archivo={len(ev.records)} frente={len(front)} lat_min={history[-1]['mejor_lateral_train']:.4f} front_min={history[-1]['mejor_frontal_train']:.4f}", flush=True)
    before_reread = len(ev.records)
    reread = ev.evaluar(x0)
    cache_ok = reread["id"] == base_rec["id"] and len(ev.records) == before_reread
    if not cache_ok:
        raise RuntimeError("CACHE_NO_RETUVO_LA_MISMA_GEOMETRIA")
    state_after = motor.sha256(STATE)
    if state_after != state_before:
        raise RuntimeError("ESTADO_CAMBIO_DURANTE_CAMPANA")
    front = motor.pareto_front(ev.records)
    pts = np.array([r["objetivos"] for r in front], dtype=float)
    front_ok = all(not motor.dominates(pts[i], pts[j]) for i in range(len(pts)) for j in range(len(pts)) if i != j)
    if not front_ok:
        raise RuntimeError("FRENTE_CON_DOMINADAS")
    front_out = []
    for rank, rec in enumerate(front, 1):
        frente = dict(zip(NAMES, rec["x"]))
        it = rec["objetivos"][0] < base_rec["objetivos"][0] and rec["objetivos"][1] < base_rec["objetivos"][1]
        itest = rec["metricas"]["test"]["lateral_rmse"] < base_rec["metricas"]["test"]["lateral_rmse"] and rec["metricas"]["test"]["frontal_bulge_rmse"] < base_rec["metricas"]["test"]["frontal_bulge_rmse"]
        front_out.append({"rango_ordenado_por_lateral": rank, "id_geometria": rec["id"], "dosis": frente, "dosis_clave_nueva": round(float(rec["x"][KEY_INDEX]), 6),
                          "objetivos_train_px": {"lateral_rmse": rec["objetivos"][0], "frontal_bulge_rmse": rec["objetivos"][1]},
                          "metricas_train": {k: round(float(v), 4) for k, v in rec["metricas"]["train"].items()},
                          "metricas_holdout_filas_alternas": {k: round(float(v), 4) for k, v in rec["metricas"]["test"].items()},
                          "metricas_todas_las_filas": {k: round(float(v), 4) for k, v in rec["metricas"]["all"].items()},
                          "mejora_ambos_train_vs_poseada": it, "mejora_ambos_holdout_vs_poseada": itest})
    key_doses = np.array([r["x"][KEY_INDEX] for r in front], dtype=float)
    best_lat = min(front, key=lambda r: r["objetivos"][0])
    best_front = min(front, key=lambda r: r["objetivos"][1])
    both_train = [r for r in front if r["objetivos"][0] < base_rec["objetivos"][0] and r["objetivos"][1] < base_rec["objetivos"][1]]
    both_test = [r for r in front if r["metricas"]["test"]["lateral_rmse"] < base_rec["metricas"]["test"]["lateral_rmse"] and r["metricas"]["test"]["frontal_bulge_rmse"] < base_rec["metricas"]["test"]["frontal_bulge_rmse"]]
    key_used = [r for r in front if r["x"][KEY_INDEX] > 0.05]
    prior_lat = [float(p["objetivos_train_px"]["lateral_rmse"]) for p in prior_pts]
    prior_front = [float(p["objetivos_train_px"]["frontal_bulge_rmse"]) for p in prior_pts]
    prior_both_test = [p for p in prior_pts if p.get("mejora_ambos_holdout_vs_poseada")]
    prior_keys = {tuple(np.round(v, 12).tolist()) for v in prior_vectors}
    front_keys = {tuple(np.round(r["x"], 12).tolist()) for r in front}
    summary = {
        "frente_n": len(front_out),
        "frente_mejor_lateral_train": {"id": best_lat["id"], "lateral_rmse": best_lat["objetivos"][0], "frontal_rmse": best_lat["objetivos"][1], "dosis_clave_nueva": float(best_lat["x"][KEY_INDEX])},
        "frente_mejor_frontal_train": {"id": best_front["id"], "lateral_rmse": best_front["objetivos"][0], "frontal_rmse": best_front["objetivos"][1], "dosis_clave_nueva": float(best_front["x"][KEY_INDEX])},
        "frente_rango_lateral_train": [min(r["objetivos"][0] for r in front), max(r["objetivos"][0] for r in front)],
        "frente_rango_frontal_train": [min(r["objetivos"][1] for r in front), max(r["objetivos"][1] for r in front)],
        "mejoran_ambos_train_n": len(both_train), "mejoran_ambos_holdout_n": len(both_test),
        "clave_nueva_en_frente": {"n_con_dosis_mayor_0_05": len(key_used), "dosis_min": float(key_doses.min()), "dosis_max": float(key_doses.max()), "dosis_mediana": float(np.median(key_doses)), "dosis_en_mejor_lateral": float(best_lat["x"][KEY_INDEX]), "dosis_en_mejor_frontal": float(best_front["x"][KEY_INDEX])},
        "base_objetivos_train_px": base_rec["objetivos"], "base_metricas_holdout": {k: round(float(v), 4) for k, v in base_rec["metricas"]["test"].items()},
    }
    out = {
        "schema": "trazo.campana_pareto_mama_poseada_11/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CAMPANA_MAMA_POSEADA_11_CONTROLES_EJECUTADA_FRENTE_NO_DOMINADO_NO_APLICADA",
        "pedido": "calibracion de trazo_mama_plenitud_lateral_v1 como 11.º control del ajuste frontal/lateral; campana en segundo plano",
        "base_poseada": json.loads(DATA_META.read_text(encoding="utf-8")),
        "metodo": {
            "base": "malla visible real poseada exportada en la campana de 10 controles (13380 vertices, MASK activo, rig v03); la clave nueva a dosis 0 coincide con esa base con diferencia 0,0 mm",
            "pendientes": "los 10 controles existentes reutilizan sus pendientes reales (dosis 0/1 con pose activa); la clave nueva usa el delta visible real exportado de Blender en el ensayo v1 y se verifica linealidad en dosis 0,25/0,5/0,75 (<0,00012 mm)",
            "busqueda": "NSGA-II con los operadores de trazo_campana_multivista_auto (SBX/mutacion, dominancia + crowding); misma semilla 20261227, poblacion 56, 12 generaciones",
            "objetivos": {"sentido": "minimizar ambos", "nombres": OBJECTIVES, "unidades": "px", "sin_agregar_objetivos": True},
            "continuidad": "la poblacion inicial siembra el frente de 13 puntos de la campana de 10 con la clave a 0 y se completa con candidatos iniciales de 11 dimensiones",
            "train_holdout": "filas pares train, impares holdout; holdout de filas es debil y no independiente de pose/camara/referencia",
            "no_vuelve_a_medir_la_foto": True, "no_apply": True, "no_ia": True,
            "aleatoriedad": {"seed": motor.SEED, "population": a.population, "generations": a.generations},
        },
        "controles": {"nombres": NAMES, "limites": [[0.0, 1.0]] * DIM, "inicio_medido": dict(zip(NAMES, x0.tolist())),
                      "inicio_estado_solicitado": {n: state["morphs"].get(n) for n in NAMES}},
        "entradas_sha256": hashes, "state_sha256_antes": state_before, "state_sha256_despues": state_after, "aplicado": False,
        "registro_camara": legacy._registro_camara(),
        "re_registro_pose": {"linea_base_reposo_visible_aplicada_px": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in rest_m.items()},
                            "linea_base_poseada_px": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in pose_m.items()},
                            "delta_residuos_pose_vs_reposo": {"lateral_rmse_train_px": round(float(pose_m["train"]["lateral_rmse"] - rest_m["train"]["lateral_rmse"]), 4), "frontal_rmse_train_px": round(float(pose_m["train"]["frontal_bulge_rmse"] - rest_m["train"]["frontal_bulge_rmse"]), 4), "lateral_rmse_holdout_px": round(float(pose_m["test"]["lateral_rmse"] - rest_m["test"]["lateral_rmse"]), 4), "frontal_rmse_holdout_px": round(float(pose_m["test"]["frontal_bulge_rmse"] - rest_m["test"]["frontal_bulge_rmse"]), 4)},
                            "nota": "Compara base en reposo del candidato aplicado frente a base visible poseada experimental; cuantifica la pose, no es mejora ni validacion."},
        "triangulos": {"visibles_pose": int(len(ev.tri)), "lateral": int(len(ev.tri_lateral)), "frontal_torso_puro": int(len(ev.tri_front)), "distintos_vs_reposo_visible": ev.tri_distintos_vs_rest, "mapeo_visible_original_distancia_max_m": ev.map_distance_max},
        "validaciones_tecnicas": {"cache_reutilizada": cache_ok, "frente_sin_dominadas": front_ok, "state_sin_cambios": state_after == state_before, "mapeo_visible_original_distancia_max_m": ev.map_distance_max},
        "cache": {"llave": "vector de dosis redondeado a 12 decimales", "geometrias_unicas": len(ev.records), "peticiones": ev.requests, "cache_hits": ev.cache_hits, "una_geometria_alimenta_ambos_objetivos": True},
        "historial_generaciones": history,
        "inicio": {"id": base_rec["id"], "dosis": dict(zip(NAMES, x0.tolist())), "objetivos_train_px": base_rec["objetivos"], "metricas": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in base_rec["metricas"].items()}},
        "calibracion_clave_nueva": {"nombre": KEY, "indice": KEY_INDEX, "dosis_base": float(x0[KEY_INDEX]), "rango": [0.0, 1.0], "delta_visible_max_mm": 10.818519, "linealidad_verificada": True, "respuesta_ofat": ofat,
                                     "resumen_ofat": {"frontal_train_delta_px_0_a_1": round(ofat[0]["frontal_rmse_train_px"] - ofat[-1]["frontal_rmse_train_px"], 6), "frontal_holdout_delta_px_0_a_1": round(ofat[0]["frontal_rmse_holdout_px"] - ofat[-1]["frontal_rmse_holdout_px"], 6), "lateral_train_delta_px_0_a_1": round(ofat[0]["lateral_rmse_train_px"] - ofat[-1]["lateral_rmse_train_px"], 6), "lateral_holdout_delta_px_0_a_1": round(ofat[0]["lateral_rmse_holdout_px"] - ofat[-1]["lateral_rmse_holdout_px"], 6)},
                                     "nota": "OFAT con los otros 10 controles en su dosis base. La clave solo cambia el objetivo frontal; lateral constante."},
        "continuidad_frente_10": {"frente_previo_n": len(prior_pts), "frente_previo_mejor_lateral_train_px": min(prior_lat) if prior_lat else None, "frente_previo_mejor_frontal_train_px": min(prior_front) if prior_front else None, "frente_previo_mejoran_ambos_holdout_n": len(prior_both_test), "sembrados_en_poblacion_inicial": n_prior, "genericos_en_poblacion_inicial": n_generic, "puntos_previos_que_siguen_en_frente_11": len(prior_keys & front_keys)},
        "resumen_calibracion": summary,
        "frente": {"criterio": "no dominado estricto en dos perdidas train respecto de todas las geometrias evaluadas", "n": len(front_out), "puntos": front_out},
        "archivo_evaluado": [{"id": r["id"], "x": r["x"], "objetivos": r["objetivos"], "metricas": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in r["metricas"].items()}} for r in ev.records],
        "presupuesto": {"geometrias_unicas": len(ev.records), "peticiones_totales": ev.requests, "reutilizadas_cache": ev.cache_hits, "segundos": round(time.perf_counter() - t0, 2)},
        "limites": [
            "El frente es finito (solo las geometrias evaluadas) y no prueba optimalidad global ni identificabilidad de dosis.",
            "Es ajuste de dos perfiles 2D contra observaciones ya registradas; no validacion anatomica, R1-R6, R7 ni measurement_fit.",
            "La pose y la camara son hipotesis de trabajo no validadas; el holdout de filas alternas es debil y no independiente de pose/camara/referencia.",
            "Las pendientes de los 10 controles son de la campana poseada; la de la clave nueva es el delta visible real exportado del ensayo v1 sobre la misma base. La respuesta 0-1 de la clave es lineal (shape key).",
            "No se aplica dosis ni se elige automaticamente un unico ganador; la integracion en el worker de foto y la prueba nativa quedan para una pasada posterior y no se reclaman aqui.",
        ],
    }
    _write_json(a.out, out)
    print("CAMPANA_MAMA_POSEADA_11 OK frente=", len(front_out), "geometrias=", len(ev.records), "cache_hits=", ev.cache_hits, "segundos=", round(time.perf_counter() - t0, 2), "state=", state_after, "out_sha=", motor.sha256(a.out), flush=True)
    print("RESUMEN", json.dumps(summary, ensure_ascii=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
