"""Campaña Pareto corregida: base visible real y pendientes medidas por Blender.

No vuelve a medir la foto. Cada vector de dosis recibe una sola rasterización por
vista con la malla que realmente evalúa el candidato aplicado (MASK incluido).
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
DATA = V / "T3_BASE_ACTIVA_VISIBLE_CONTROLES.npz"
DATA_META = V / "T3_BASE_ACTIVA_VISIBLE_CONTROLES.json"
AUDIT_NPZ = ROOT / "build/validacion_pareto_malla_real/VERTICES_REALES_BLENDER.npz"
OLD_CAMPAIGN = V / "CAMPANA_PARETO_MULTIVISTA_ULTIMA.json"
LATERAL = V / "AJUSTE_GEOMETRICO_APP_ULTIMO.json"
FRONTAL = V / "OBJETIVO_FRONTAL_MAMA_REGIONAL.json"
ATLAS = V / "ATLAS_REGIONES_T3.npz"
OUT = V / "CAMPANA_PARETO_MALLA_REAL_ULTIMA.json"
NAMES = list(motor.CONTROL_NAMES)
OBJECTIVES = ["lateral_rmse_train", "frontal_bulge_rmse_train"]


class EvaluadorMallaVisible:
    def __init__(self, state, lateral, frontal):
        self.state = state
        z = np.load(DATA, allow_pickle=False)
        self.names = [str(x) for x in z["control_names"]]
        if self.names != NAMES:
            raise RuntimeError("NOMBRES_DE_CONTROL_INESPERADOS")
        self.initial = z["base_doses"].astype(np.float64)
        self.base = z["base_vertices_m"].astype(np.float64)
        self.low = z["low_slopes_m_per_dose"].astype(np.float64)
        self.high = z["high_slopes_m_per_dose"].astype(np.float64)
        tri = z["triangles_vertex_indices"].astype(np.int32)
        # La correspondencia visible→datos es exacta; se usa sólo para etiquetar
        # con el atlas existente los triángulos puros de torso de la malla visible.
        audit = np.load(AUDIT_NPZ, allow_pickle=False)
        full = audit["vertices_full__inicio"].astype(float)
        visible = audit["vertices_render__inicio"].astype(float)
        if np.max(np.abs(visible - self.base)) > 1e-6:
            raise RuntimeError("BASE_VISIBLE_NO_COINCIDE_CON_AUDITORIA")
        dist, ix = cKDTree(full).query(visible)
        if dist.max() > 1e-6 or len(np.unique(ix)) != len(visible):
            raise RuntimeError("MAPA_ATLAS_VISIBLE_AMBIGUO")
        atlas = np.load(ATLAS, allow_pickle=False)
        torso = (atlas["vertex_region"][ix[tri]] == 1).all(axis=1)
        central = np.abs(self.base[tri][:, :, 0].mean(axis=1)) < 0.24
        if len(self.base) != 13380 or len(tri) != 26756 or torso.sum() != 3844 or central.sum() != 17362:
            raise RuntimeError("MASCARAS_DE_TRIANGULOS_INESPERADAS")
        self.tri_lateral = tri[central]
        self.tri_front = tri[torso]
        self.lateral = lateral
        self.frontal = frontal
        self.map_distance_max = float(dist.max())
        self.cache, self.records = {}, []
        self.requests = self.cache_hits = 0

    def vertices(self, x):
        x = np.asarray(x, dtype=float)
        dx = x - self.initial
        if dx.shape != (10,):
            raise ValueError("DOSIS_INVALIDA")
        # Cuerda inferior hasta el estado actual y superior hasta dosis1. Para
        # cada clave las pendientes se midieron en Blender con las demás fijas.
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--population", type=int, default=56)
    ap.add_argument("--generations", type=int, default=12)
    a = ap.parse_args(argv)
    if a.self_test:
        assert _selftest()
        print("SELF_TEST_CAMPANA_MALLA_ACTIVA OK")
        return 0
    t0 = time.perf_counter()
    state = json.loads(STATE.read_text(encoding="utf-8"))
    lateral = json.loads(LATERAL.read_text(encoding="utf-8"))
    frontal = json.loads(FRONTAL.read_text(encoding="utf-8"))
    ev = EvaluadorMallaVisible(state, lateral, frontal)
    inputs = {
        "state": STATE, "lateral": LATERAL, "frontal": FRONTAL, "atlas": ATLAS,
        "base_visible_controles": DATA, "base_visible_meta": DATA_META,
        "vertices_reales_auditoria": AUDIT_NPZ,
    }
    hashes = {k: motor.sha256(p) for p, k in ((v, k) for k, v in inputs.items())}
    state_before = hashes["state"]
    x0 = ev.initial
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
        history.append({
            "generacion": generation + 1, "poblacion": len(pop),
            "geometrias_archivo": len(ev.records), "frente_archivo": len(front),
            "mejor_lateral_train": min(r["objetivos"][0] for r in front),
            "mejor_frontal_train": min(r["objetivos"][1] for r in front),
        })
        if (generation + 1) % 3 == 0 or generation + 1 == a.generations:
            print(f"GEN {generation+1}/{a.generations} archivo={len(ev.records)} frente={len(front)} "
                  f"lat_min={history[-1]['mejor_lateral_train']:.4f} front_min={history[-1]['mejor_frontal_train']:.4f}",
                  flush=True)
    # Validación del modelo de pendientes contra las9 propuestas cuyo resultado
    # real se exportó antes de esta campaña. No es holdout nuevo de optimización.
    old = json.loads(OLD_CAMPAIGN.read_text(encoding="utf-8"))
    audit = np.load(AUDIT_NPZ, allow_pickle=False)
    checks = []
    for p in old["frente"]["puntos"]:
        tag = str(p["id_geometria"])
        x = np.array([p["dosis"][n] for n in NAMES], dtype=float)
        predicted = ev.vertices(x)
        real = audit["vertices_render__" + tag].astype(float)
        err_mm = np.linalg.norm((predicted - real) * 1000.0, axis=1)
        pred_rec = ev.evaluar(x)
        actual = raster.metrics(
            raster.lateral_residual(real, ev.tri_lateral, lateral),
            raster.frontal_residual(real, ev.tri_front, frontal),
        )
        checks.append({
            "id": tag, "error_vertices_max_mm": round(float(err_mm.max()), 6),
            "error_vertices_rms_mm": round(float(np.sqrt(np.mean(err_mm ** 2))), 6),
            "objetivos_modelo_train_px": pred_rec["objetivos"],
            "objetivos_reales_train_px": [actual["train"]["lateral_rmse"], actual["train"]["frontal_bulge_rmse"]],
            "error_objetivos_max_px": round(float(max(
                abs(pred_rec["objetivos"][0] - actual["train"]["lateral_rmse"]),
                abs(pred_rec["objetivos"][1] - actual["train"]["frontal_bulge_rmse"]))), 6),
        })
    surrogate_max_mm = max(c["error_vertices_max_mm"] for c in checks)
    surrogate_max_px = max(c["error_objetivos_max_px"] for c in checks)
    if surrogate_max_mm > 0.01 or surrogate_max_px > 5e-4:
        raise RuntimeError(f"MODELO_PENDIENTES_NO_REPRODUCE_REALES:{surrogate_max_mm}:{surrogate_max_px}")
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
        front_out.append({
            "rango_ordenado_por_lateral": rank, "id_geometria": rec["id"],
            "dosis": dict(zip(NAMES, rec["x"])),
            "objetivos_train_px": {"lateral_rmse": rec["objetivos"][0], "frontal_bulge_rmse": rec["objetivos"][1]},
            "metricas_train": {k: round(float(v), 4) for k, v in rec["metricas"]["train"].items()},
            "metricas_holdout_filas_alternas": {k: round(float(v), 4) for k, v in rec["metricas"]["test"].items()},
            "metricas_todas_las_filas": {k: round(float(v), 4) for k, v in rec["metricas"]["all"].items()},
        })
    out = {
        "schema": "trazo.campana_pareto_malla_activa/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CAMPANA_CORREGIDA_EJECUTADA_PERFIL_NO_DOMINADO_NO_APLICADA",
        "pedido": "continua — corregir el evaluador después de la auditoría de malla real",
        "metodo": {
            "base": "malla visible real del blend aplicado actual (MASK activo), con los36 morphs activos ajenos a la campaña incorporados en la base exportada",
            "pendientes": "por cada uno de10 controles se evaluó Blender en dosis0 y1 manteniendo las otras9 en su valor actual; interpolación lineal por tramos anclada en la base. Validada contra las9 mallas reales de la auditoría.",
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
        "validaciones_tecnicas": {
            "cache_reutilizada": cache_ok, "frente_sin_dominadas": front_ok,
            "state_sin_cambios": state_after == state_before,
            "mapeo_visible_original_distancia_max_m": ev.map_distance_max,
        },
        "verificacion_pendientes_contra_9_reales_auditadas": {
            "max_error_vertices_mm": surrogate_max_mm, "max_error_objetivos_px": surrogate_max_px,
            "casos": checks,
            "nota": "Las9 propuestas vienen de la campaña anterior ya vista; no son holdout independiente. Sirve para comprobar representación de la geometría, no para validar anatomía.",
        },
        "cache": {
            "llave": "vector de dosis redondeado a12 decimales", "geometrias_unicas": len(ev.records),
            "peticiones": ev.requests, "cache_hits": ev.cache_hits,
            "una_geometria_alimenta_ambos_objetivos": True,
        },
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
            "Las pendientes por control provienen de geometría Blender real y pasan el contraste con9 casos conocidos; extrapolación a combinaciones nuevas se apoya en la aditividad observada del sistema de shape keys, no en verdad anatómica.",
            "Holdout de filas alternas débil; falta referencia/cámara/pose independiente y render RGB/alfa real de las propuestas antes de aplicar.",
            "No se aplica ninguna dosis ni se elige automáticamente un único ganador.",
        ],
    }
    _write_json(a.out, out)
    print("CAMPANA_PARETO_MALLA_REAL OK frente=", len(front_out), "geometrias=", len(ev.records),
          "cache_hits=", ev.cache_hits, "segundos=", round(time.perf_counter() - t0, 2),
          "state=", state_after, "out_sha=", motor.sha256(a.out), flush=True)
    print("SURROGATE_REAL max_vertices_mm=", surrogate_max_mm, "max_objetivos_px=", surrogate_max_px, flush=True)
    print("INICIO_ACTUAL", {k: round(v, 4) for k, v in base_rec["metricas"]["train"].items()}, flush=True)
    for item in front_out[:3] + front_out[-2:]:
        print("FRENTE", item["id_geometria"], round(item["objetivos_train_px"]["lateral_rmse"], 4),
              round(item["objetivos_train_px"]["frontal_bulge_rmse"], 4), flush=True)
    return 0


def _selftest():
    ev = EvaluadorMallaVisible(json.loads(STATE.read_text(encoding="utf-8")),
                               json.loads(LATERAL.read_text(encoding="utf-8")),
                               json.loads(FRONTAL.read_text(encoding="utf-8")))
    v0 = ev.vertices(ev.initial)
    assert np.array_equal(v0, ev.base)
    # Coste bajo: la caché no recalcula objetivos, sólo devuelve el registro.
    r = ev.evaluar(ev.initial)
    r2 = ev.evaluar(ev.initial.copy())
    assert r is r2 and len(ev.records) == 1 and ev.cache_hits == 1
    assert 19.0 < r["objetivos"][0] < 20.5 and 14.0 < r["objetivos"][1] < 16.0
    pts = [[1.0, 1.0], [0.8, 1.1], [1.1, 0.8], [0.9, 0.9]]
    assert sorted(motor.nondominated_indices(pts)) == [1, 2, 3]
    return True


if __name__ == "__main__":
    raise SystemExit(main())
