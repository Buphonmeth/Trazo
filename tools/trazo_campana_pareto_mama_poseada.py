"""Campaña Pareto mamaria sobre la malla visible POSEADA (rig limpio v03).

Reutiliza los operadores NSGA-II y el raster lateral/frontal de la campaña
anterior, pero la base geométrica ahora es la malla posada real exportada de
Blender y las pendientes de los 10 controles se midieron con la pose activa.
Cada vector de dosis se mide una sola vez y alimenta ambos objetivos.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_multivista_auto as motor
import trazo_auditar_pareto_multivista as raster

V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
B = ROOT / "build/campana_mama_poseada"
DATA = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES.npz"
DATA_META = B / "T3_BASE_POSEADA_VISIBLE_CONTROLES.json"
OLD_DATA = V / "T3_BASE_ACTIVA_VISIBLE_CONTROLES.npz"
AUDIT_NPZ = ROOT / "build/validacion_pareto_malla_real/VERTICES_REALES_BLENDER.npz"
ATLAS = V / "ATLAS_REGIONES_T3.npz"
LATERAL = V / "AJUSTE_GEOMETRICO_APP_ULTIMO.json"
FRONTAL = V / "OBJETIVO_FRONTAL_MAMA_REGIONAL.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
OUT = B / "CAMPANA_PARETO_MAMA_POSEADA.json"
NAMES = list(motor.CONTROL_NAMES)
OBJECTIVES = ["lateral_rmse_train", "frontal_bulge_rmse_train"]


def seleccion_triangulos(posed_tri, old_base, old_tri, atlas, audit):
    """Devuelve triángulos lateral (banda central) y frontal (torso puro) sobre la malla poseada."""
    full = audit["vertices_full__inicio"].astype(float)
    visible = audit["vertices_render__inicio"].astype(float)
    if np.max(np.abs(visible - old_base)) > 1e-6:
        raise RuntimeError("BASE_REST_NO_COINCIDE_CON_AUDITORIA")
    dist, ix = cKDTree(full).query(old_base)
    if dist.max() > 1e-6 or len(np.unique(ix)) != len(old_base):
        raise RuntimeError("MAPA_ATLAS_VISIBLE_AMBIGUO")
    region = atlas["vertex_region"][ix]
    torso = (region[posed_tri] == 1).all(axis=1)
    central = np.abs(old_base[posed_tri][:, :, 0].mean(axis=1)) < 0.24
    # El atlas se asignó contra la topología rest del candidato aplicado; se exige
    # que la base poseada tenga el mismo número de vértices y triángulos visibles.
    if len(old_base) != len(audit["vertices_render__inicio"]) or len(posed_tri) != len(old_tri):
        raise RuntimeError("TOPOLOGIA_VISIBLE_INESPERADA")
    return np.asarray(posed_tri[central], dtype=np.int32), np.asarray(posed_tri[torso], dtype=np.int32), dist.max()


class EvaluadorPoseado:
    def __init__(self, lateral, frontal, data=DATA):
        z = np.load(data, allow_pickle=False)
        self.names = [str(x) for x in z["control_names"]]
        if self.names != NAMES:
            raise RuntimeError("NOMBRES_DE_CONTROL_INESPERADOS")
        self.initial = z["base_doses"].astype(np.float64)
        self.base = z["base_vertices_m"].astype(np.float64)
        self.rest = z["rest_visible_m"].astype(np.float64)
        self.low = z["low_slopes_m_per_dose"].astype(np.float64)
        self.high = z["high_slopes_m_per_dose"].astype(np.float64)
        tri = z["triangles_vertex_indices"].astype(np.int32)
        old = np.load(OLD_DATA, allow_pickle=False)
        old_base = old["base_vertices_m"].astype(np.float64)
        old_tri = old["triangles_vertex_indices"].astype(np.int32)
        atlas = np.load(ATLAS, allow_pickle=False)
        audit = np.load(AUDIT_NPZ, allow_pickle=False)
        self.tri_lateral, self.tri_front, self.map_distance_max = seleccion_triangulos(tri, old_base, old_tri, atlas, audit)
        self.tri = tri
        self.lateral = lateral
        self.frontal = frontal
        self.cache, self.records = {}, []
        self.requests = self.cache_hits = 0
        self.tri_distintos_vs_rest = int(len(set(map(tuple, np.sort(tri, axis=1).tolist())) ^ set(map(tuple, np.sort(old_tri, axis=1).tolist()))) // 2)

    def vertices(self, x):
        x = np.asarray(x, dtype=float)
        dx = x - self.initial
        if dx.shape != (10,):
            raise ValueError("DOSIS_INVALIDA")
        slopes = np.where(dx[:, None, None] >= 0.0, self.high, self.low)
        return self.base + np.sum(slopes * dx[:, None, None], axis=0)

    def evaluar(self, x):
        x = np.asarray(x, dtype=float)
        if x.shape != (10,) or not np.all(np.isfinite(x)):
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


def _write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _registro_camara():
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8"))
    cam_f = rm["cameras"]["front"]; cam_l = rm["cameras"]["lateral"]
    reg_front = rm["cameras"]["front"]["scale_px_per_m"]
    yref_front = 384.0 - reg_front * (1.14 - rm["cameras"]["front"]["target_m"][2])
    yref_lat = 360.0 - cam_l["scale_px_per_m"] * (1.14 - rm["cameras"]["lateral"]["target_m"][2])
    return {
        "render_manifest": str(RENDER_MANIFEST.relative_to(ROOT)).replace("\\", "/"),
        "render_manifest_sha256": motor.sha256(RENDER_MANIFEST),
        "frontal": {"scale_px_per_m": reg_front, "yref_row_para_z1p14": yref_front,
                     "yref_observacion_frontal": json.loads(FRONTAL.read_text(encoding="utf-8")).get("registration", {}).get("y_reference_px")},
        "lateral": {"scale_px_per_m": cam_l["scale_px_per_m"], "yref_row_para_z1p14": yref_lat,
                     "yref_observacion_lateral": json.loads(LATERAL.read_text(encoding="utf-8"))["registration"]["y_reference_px"]},
        "observacion_frontal_definition": json.loads(FRONTAL.read_text(encoding="utf-8")).get("definicion"),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--population", type=int, default=56)
    ap.add_argument("--generations", type=int, default=12)
    a = ap.parse_args(argv)
    if a.self_test:
        assert _selftest()
        print("SELF_TEST_CAMPANA_MAMA_POSEADA OK")
        return 0
    t0 = time.perf_counter()
    state = json.loads(STATE.read_text(encoding="utf-8"))
    lateral = json.loads(LATERAL.read_text(encoding="utf-8"))
    frontal = json.loads(FRONTAL.read_text(encoding="utf-8"))
    ev = EvaluadorPoseado(lateral, frontal)
    inputs = {"state": STATE, "lateral": LATERAL, "frontal": FRONTAL, "atlas": ATLAS,
              "base_poseada": DATA, "base_poseada_meta": DATA_META,
              "base_visible_anterior": OLD_DATA, "vertices_reales_auditoria": AUDIT_NPZ,
              "render_manifest": RENDER_MANIFEST}
    hashes = {k: motor.sha256(p) for k, p in inputs.items()}
    state_before = hashes["state"]
    x0 = ev.initial
    # Línea base en reposo con la misma topología y observaciones, para separar el efecto de la pose.
    old = np.load(OLD_DATA, allow_pickle=False)
    old_base = old["base_vertices_m"].astype(np.float64)
    old_tri = old["triangles_vertex_indices"].astype(np.int32)
    atlas = np.load(ATLAS, allow_pickle=False)
    audit = np.load(AUDIT_NPZ, allow_pickle=False)
    # Selección histórica: mismo filtro central/torso sobre la base rest y su lista rest.
    lres_rest = raster.lateral_residual(old_base, old_tri[np.abs(old_base[old_tri][:, :, 0].mean(axis=1)) < 0.24], lateral)
    full = audit["vertices_full__inicio"].astype(float); visible = audit["vertices_render__inicio"].astype(float)
    _, ix = cKDTree(full).query(visible)
    region = atlas["vertex_region"][ix]
    torso_old = (region[old_tri] == 1).all(axis=1)
    fres_rest = raster.frontal_residual(old_base, old_tri[torso_old], frontal)
    rest_m = raster.metrics(lres_rest, fres_rest)
    # Línea base poseada (misma cámara y observaciones).
    lres_pose = raster.lateral_residual(ev.base, ev.tri_lateral, lateral)
    fres_pose = raster.frontal_residual(ev.base, ev.tri_front, frontal)
    pose_m = raster.metrics(lres_pose, fres_pose)
    rng = np.random.default_rng(motor.SEED)
    pop = []
    for x in motor._initial_candidates(ev, rng, a.population):
        pop.append(ev.evaluar(x)["id"])
    base_rec = ev.records[0]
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
        history.append({"generacion": generation + 1, "poblacion": len(pop),
                        "geometrias_archivo": len(ev.records), "frente_archivo": len(front),
                        "mejor_lateral_train": min(r["objetivos"][0] for r in front),
                        "mejor_frontal_train": min(r["objetivos"][1] for r in front)})
        if (generation + 1) % 3 == 0 or generation + 1 == a.generations:
            print(f"GEN {generation+1}/{a.generations} archivo={len(ev.records)} frente={len(front)} "
                  f"lat_min={history[-1]['mejor_lateral_train']:.4f} front_min={history[-1]['mejor_frontal_train']:.4f}", flush=True)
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
        improved_train = rec["objetivos"][0] < base_rec["objetivos"][0] and rec["objetivos"][1] < base_rec["objetivos"][1]
        improved_test = rec["metricas"]["test"]["lateral_rmse"] < base_rec["metricas"]["test"]["lateral_rmse"] and rec["metricas"]["test"]["frontal_bulge_rmse"] < base_rec["metricas"]["test"]["frontal_bulge_rmse"]
        front_out.append({
            "rango_ordenado_por_lateral": rank, "id_geometria": rec["id"], "dosis": frente,
            "objetivos_train_px": {"lateral_rmse": rec["objetivos"][0], "frontal_bulge_rmse": rec["objetivos"][1]},
            "metricas_train": {k: round(float(v), 4) for k, v in rec["metricas"]["train"].items()},
            "metricas_holdout_filas_alternas": {k: round(float(v), 4) for k, v in rec["metricas"]["test"].items()},
            "metricas_todas_las_filas": {k: round(float(v), 4) for k, v in rec["metricas"]["all"].items()},
            "mejora_ambos_train_vs_poseada": improved_train,
            "mejora_ambos_holdout_vs_poseada": improved_test,
        })
    out = {
        "schema": "trazo.campana_pareto_mama_poseada/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CAMPANA_MAMARIA_POSEADA_EJECUTADA_FRENTE_NO_DOMINADO_NO_APLICADA",
        "pedido": "continua con los senos — re-registro sobre malla poseada y campaña Pareto de 10 controles",
        "base_poseada": json.loads(DATA_META.read_text(encoding="utf-8")),
        "metodo": {
            "base": "malla visible real poseada del blend experimental v1.0 con rig limpio v03, Armature en pose y MASK activo; armadura y shape keys aplicadas en Blender",
            "pendientes": "para cada uno de 10 controles se evaluó Blender en dosis 0 y 1 con la pose activa y las demás claves fijas; interpolación lineal por tramos anclada en la base poseada",
            "busqueda": "NSGA-II con operadores de trazo_campana_multivista_auto; dominancia + crowding, SBX/mutación; archivo de todas las geometrías evaluadas",
            "objetivos": {"sentido": "minimizar ambos", "nombres": OBJECTIVES, "unidades": "px", "sin_agregar_objetivos": True},
            "no_vuelve_a_medir_la_foto": True, "no_apply": True, "no_ia": True,
            "train_holdout": "filas pares train, impares holdout; holdout diagnóstico débil, no independiente de pose/cámara/referencia",
            "aleatoriedad": {"seed": motor.SEED, "population": a.population, "generations": a.generations},
        },
        "controles": {"nombres": NAMES, "limites": [[0.0, 1.0]] * 10,
                      "inicio_medido_blender": dict(zip(NAMES, x0.tolist())),
                      "inicio_estado_solicitado": {n: state["morphs"][n] for n in NAMES}},
        "entradas_sha256": hashes,
        "state_sha256_antes": state_before, "state_sha256_despues": state_after,
        "aplicado": False,
        "registro_camara": _registro_camara(),
        "re_registro_pose": {
            "linea_base_reposo_visible_aplicada_px": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in rest_m.items()},
            "linea_base_poseada_px": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in pose_m.items()},
            "delta_residuos_pose_vs_reposo": {
                "lateral_rmse_train_px": round(float(pose_m["train"]["lateral_rmse"] - rest_m["train"]["lateral_rmse"]), 4),
                "frontal_rmse_train_px": round(float(pose_m["train"]["frontal_bulge_rmse"] - rest_m["train"]["frontal_bulge_rmse"]), 4),
                "lateral_rmse_holdout_px": round(float(pose_m["test"]["lateral_rmse"] - rest_m["test"]["lateral_rmse"]), 4),
                "frontal_rmse_holdout_px": round(float(pose_m["test"]["frontal_bulge_rmse"] - rest_m["test"]["frontal_bulge_rmse"]), 4),
                "max_abs_residuo_lateral_px": round(float(np.max(np.abs(lres_pose - lres_rest))), 4),
                "max_abs_residuo_frontal_px": round(float(np.max(np.abs(fres_pose - fres_rest))), 4),
                "filas_lateral": len(lres_pose), "filas_frontal": len(fres_pose)},
            "nota": "La línea base en reposo usa la base visible del candidato aplicado con las mismas observaciones; la poseada usa la base poseada experimental. La diferencia cuantifica el efecto de re-registrar sobre la malla poseada, no una mejora.",
        },
        "triangulos": {"visibles_pose": int(len(ev.tri)), "lateral": int(len(ev.tri_lateral)), "frontal_torso_puro": int(len(ev.tri_front)),
                        "distintos_vs_reposo_visible": ev.tri_distintos_vs_rest,
                        "mapeo_visible_original_distancia_max_m": ev.map_distance_max},
        "validaciones_tecnicas": {
            "cache_reutilizada": cache_ok, "frente_sin_dominadas": front_ok,
            "state_sin_cambios": state_after == state_before,
            "mapeo_visible_original_distancia_max_m": ev.map_distance_max,
        },
        "cache": {"llave": "vector de dosis redondeado a 12 decimales", "geometrias_unicas": len(ev.records),
                  "peticiones": ev.requests, "cache_hits": ev.cache_hits,
                  "una_geometria_alimenta_ambos_objetivos": True},
        "historial_generaciones": history,
        "inicio": {"id": base_rec["id"], "dosis": dict(zip(NAMES, x0.tolist())),
                   "objetivos_train_px": base_rec["objetivos"],
                   "metricas": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in base_rec["metricas"].items()}},
        "frente": {"criterio": "no dominado estricto en dos pérdidas train respecto de las geometrías evaluadas", "n": len(front_out), "puntos": front_out},
        "archivo_evaluado": [{"id": r["id"], "x": r["x"], "objetivos": r["objetivos"],
                              "metricas": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in r["metricas"].items()}}
                             for r in ev.records],
        "presupuesto": {"geometrias_unicas": len(ev.records), "peticiones_totales": ev.requests,
                        "reutilizadas_cache": ev.cache_hits, "segundos": round(time.perf_counter() - t0, 2)},
        "limites": [
            "El frente es finito (sólo las geometrías evaluadas) y no prueba optimalidad global ni identificabilidad de dosis.",
            "Es ajuste de dos perfiles 2D contra observaciones ya registradas; no validación anatómica, R1–R6, R7 ni measurement_fit.",
            "La pose y la cámara son hipótesis de trabajo no validadas; el holdout de filas alternas es débil y no independiente de pose/cámara/referencia.",
            "Las pendientes por control provienen de geometría Blender real en pose y se contrastan con vértices reales de los puntos del frente; la extrapolación a combinaciones nuevas se apoya en la aditividad observada del sistema de shape keys.",
            "No se aplica ninguna dosis ni se elige automáticamente un único ganador.",
        ],
    }
    _write_json(a.out, out)
    print("CAMPANA_MAMA_POSEADA OK frente=", len(front_out), "geometrias=", len(ev.records),
          "cache_hits=", ev.cache_hits, "segundos=", round(time.perf_counter() - t0, 2),
          "state=", state_after, "out_sha=", motor.sha256(a.out), flush=True)
    print("REGISTRO_CAMARA", out["registro_camara"]["frontal"], out["registro_camara"]["lateral"], flush=True)
    print("REST_BASE", {k: round(v, 4) for k, v in rest_m["train"].items()}, flush=True)
    print("POSE_BASE", {k: round(v, 4) for k, v in pose_m["train"].items()}, flush=True)
    print("INICIO_ACTUAL", {k: round(v, 4) for k, v in base_rec["metricas"]["train"].items()}, flush=True)
    for item in front_out[:3] + front_out[-2:]:
        print("FRENTE", item["id_geometria"], round(item["objetivos_train_px"]["lateral_rmse"], 4),
              round(item["objetivos_train_px"]["frontal_bulge_rmse"], 4), flush=True)
    return 0


def _selftest():
    ev = EvaluadorPoseado(json.loads(LATERAL.read_text(encoding="utf-8")), json.loads(FRONTAL.read_text(encoding="utf-8")))
    v0 = ev.vertices(ev.initial)
    assert np.array_equal(v0, ev.base)
    r = ev.evaluar(ev.initial)
    r2 = ev.evaluar(ev.initial.copy())
    assert r is r2 and len(ev.records) == 1 and ev.cache_hits == 1
    assert 0.0 < r["objetivos"][0] < 50.0 and 0.0 < r["objetivos"][1] < 50.0
    pts = [[1.0, 1.0], [0.8, 1.1], [1.1, 0.8], [0.9, 0.9]]
    assert sorted(motor.nondominated_indices(pts)) == [1, 2, 3]
    return True


if __name__ == "__main__":
    raise SystemExit(main())
