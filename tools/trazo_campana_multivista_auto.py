"""Campaña Pareto frente+lateral: una geometría se rasteriza una vez y alimenta ambos objetivos.

No mide de nuevo la referencia: puntúa contra las observaciones 2D ya registradas.
No aplica dosis ni elige un ganador: devuelve el frente no dominado y su holdout.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from trazo_motor_geometrico_mamas import MallaT3

V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
D = ROOT / "assets/models/candidates/t3_mama_local_v1"
NATIVE_NPZ = V / "T3_GEOMETRIA_MAMAS_NATIVE.npz"
CANDIDATE_NPZ = V / "T3_GEOMETRIA_MAMAS_CANDIDATE.npz"
ATLAS_NPZ = V / "ATLAS_REGIONES_T3.npz"
LATERAL_JSON = V / "AJUSTE_GEOMETRICO_APP_ULTIMO.json"
FRONTAL_JSON = V / "OBJETIVO_FRONTAL_MAMA_REGIONAL.json"
OUT_DEFAULT = V / "CAMPANA_PARETO_MULTIVISTA_ULTIMA.json"

NATIVE_NAMES = [
    "measure-bust-circ-incr",
    "breast-point-decr",
    "breast-volume-vert-down",
    "breast-trans-down",
    "breast-dist-decr",
]
RADIAL_NAME = "trazo_breast_scale_v1"
LOCAL_NAMES = [
    "trazo_mama_proyeccion_local_v1",
    "trazo_mama_apice_anterior_v1",
    "trazo_mama_retraer_polo_superior_v1",
    "trazo_mama_retraer_polo_inferior_v1",
]
CONTROL_NAMES = NATIVE_NAMES + [RADIAL_NAME] + LOCAL_NAMES
OBJECTIVE_NAMES = ["lateral_rmse_train", "frontal_bulge_rmse_train"]
POP_SIZE = 56
GENERATIONS = 12
SEED = 20261227
MIN_TOL = 1e-12


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _rmse(values):
    return float(np.sqrt(np.mean(np.square(values))))


def _maxabs(values):
    return float(np.max(np.abs(values)))


def dominates(a, b):
    """Dominancia estricta de minimización, sin tolerancias que oculten empates."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    return bool(np.all(a <= b) and np.any(a < b))


def nondominated_indices(points):
    points = np.asarray(points, dtype=float)
    n = len(points)
    keep = []
    for i in range(n):
        dominated = False
        for j in range(n):
            if i != j and dominates(points[j], points[i]):
                dominated = True
                break
        if not dominated:
            keep.append(i)
    return keep


def pareto_front(records):
    """Todos los registros no dominados por cualquier otro del archivo evaluado."""
    front = nondominated_indices([r["objetivos"] for r in records])
    out = [records[i] for i in front]
    out.sort(key=lambda r: (r["objetivos"][0], r["objetivos"][1], r["id"]))
    return out


def fast_nondominated_sort(points):
    points = np.asarray(points, dtype=float)
    n = len(points)
    dominated_sets = [[] for _ in range(n)]
    counts = np.zeros(n, dtype=int)
    for p in range(n):
        for q in range(n):
            if p == q:
                continue
            if dominates(points[p], points[q]):
                dominated_sets[p].append(q)
            elif dominates(points[q], points[p]):
                counts[p] += 1
    fronts = []
    current = [i for i in range(n) if counts[i] == 0]
    while current:
        fronts.append(current)
        nxt = []
        for p in current:
            for q in dominated_sets[p]:
                counts[q] -= 1
                if counts[q] == 0:
                    nxt.append(q)
        current = nxt
    return fronts


def crowding_distance(front, points):
    front = list(front)
    m = len(front)
    if m == 0:
        return np.zeros(0)
    if m <= 2:
        return np.full(m, np.inf)
    points = np.asarray(points, dtype=float)
    distance = np.zeros(m, dtype=float)
    for objective in range(points.shape[1]):
        order = np.argsort(points[front, objective], kind="stable")
        distance[order[0]] = np.inf
        distance[order[-1]] = np.inf
        span = points[front[order[-1]], objective] - points[front[order[0]], objective]
        if span <= 0:
            continue
        for pos in range(1, m - 1):
            distance[order[pos]] += (
                points[front[order[pos + 1]], objective]
                - points[front[order[pos - 1]], objective]
            ) / span
    return distance


def rank_and_crowding(ids, records):
    objectives = np.array([records[i]["objetivos"] for i in ids], dtype=float)
    fronts = fast_nondominated_sort(objectives)
    ranks, crow = {}, {}
    for rank, front in enumerate(fronts):
        cd = crowding_distance(front, objectives)
        for local, idx in enumerate(front):
            pid = ids[idx]
            ranks[pid] = rank
            crow[pid] = float(cd[local])
    return ranks, crow


def environmental_selection(ids, records, size):
    ids = list(dict.fromkeys(ids))
    objectives = np.array([records[i]["objetivos"] for i in ids], dtype=float)
    fronts = fast_nondominated_sort(objectives)
    survivors = []
    for front in fronts:
        room = size - len(survivors)
        if room <= 0:
            break
        if len(front) <= room:
            survivors.extend(ids[i] for i in front)
            continue
        cd = crowding_distance(front, objectives)
        order = sorted(range(len(front)), key=lambda k: (-cd[k], ids[front[k]]))
        survivors.extend(ids[front[k]] for k in order[:room])
        break
    return survivors


def cruzar_mutar(rng, p1, p2, eta_c=15.0, eta_m=20.0, prob_cruce=0.9, prob_mut=0.15):
    """SBX + mutación polinómica con caja [0,1]; devuelve dos hijos."""
    p1 = np.asarray(p1, dtype=float)
    p2 = np.asarray(p2, dtype=float)
    c1 = p1.copy()
    c2 = p2.copy()
    for j in range(len(p1)):
        if rng.random() <= prob_cruce and abs(p1[j] - p2[j]) > MIN_TOL:
            y1, y2 = sorted((p1[j], p2[j]))
            delta = y2 - y1
            beta = 1.0 + 2.0 * min(y1, 1.0 - y2) / delta
            alpha = 2.0 - beta ** (-(eta_c + 1.0))
            u = rng.random()
            if u <= 1.0 / alpha:
                betaq = (u * alpha) ** (1.0 / (eta_c + 1.0))
            else:
                betaq = (1.0 / (2.0 - u * alpha)) ** (1.0 / (eta_c + 1.0))
            left = 0.5 * ((y1 + y2) - betaq * delta)
            right = 0.5 * ((y1 + y2) + betaq * delta)
            if rng.random() < 0.5:
                left, right = right, left
            c1[j], c2[j] = left, right
    for child in (c1, c2):
        for j in range(len(child)):
            if rng.random() < prob_mut:
                u = rng.random()
                if u < 0.5:
                    delta = (2.0 * u) ** (1.0 / (eta_m + 1.0)) - 1.0
                else:
                    delta = 1.0 - (2.0 * (1.0 - u)) ** (1.0 / (eta_m + 1.0))
                child[j] += delta
        np.clip(child, 0.0, 1.0, out=child)
    return c1, c2


class EvaluadorMultivista:
    """Una dosis -> una geometría -> ambas proyecciones -> residuos, con caché exacta por dosis."""

    def __init__(self, state, lateral, frontal):
        self.state = state
        self.lateral = lateral
        self.frontal = frontal
        self.initial = np.array(
            [state["morphs"][n] for n in NATIVE_NAMES + [RADIAL_NAME] + LOCAL_NAMES],
            dtype=float,
        )
        raw = np.load(NATIVE_NPZ, allow_pickle=False)
        candidate = np.load(CANDIDATE_NPZ, allow_pickle=False)
        self.basis = raw["basis_xyz_m"].astype(np.float64)
        self.native_delta = np.stack(
            [raw["delta__" + n].astype(np.float64) for n in NATIVE_NAMES], axis=0
        )
        self.radial_delta = candidate["delta__" + RADIAL_NAME].astype(np.float64)
        self.local_delta = np.stack(
            [
                np.load(D / "trazo_mama_proyeccion_local_v1_delta.npy", allow_pickle=False).astype(float),
                *[
                    np.load(D / "MODOS_MAMA_LOCALES_ADICIONALES_V1.npz", allow_pickle=False)[n].astype(float)
                    for n in LOCAL_NAMES[1:]
                ],
            ],
            axis=0,
        )
        self.triangles = raw["triangles_vertex_indices"].astype(np.int32)
        atlas = np.load(ATLAS_NPZ, allow_pickle=False)
        self.front_triangles = self.triangles[atlas["triangle_region_pure"] == 1]
        self.mesh = MallaT3(NATIVE_NPZ, 0.0)
        self.mesh.vertices = self._vertices
        self.lrows = np.array(lateral["rows_y"], dtype=float)
        self.lobs = np.array(lateral["observed_x_px"], dtype=float)
        self.lreg = lateral["registration"]
        self.frows = np.array(frontal["rows_y"], dtype=float)
        self.fobs = np.array(frontal["observed_bulge_px"], dtype=float)
        self.sf = 447.42254517
        self.yref = 305.36907145
        self.zs = np.arange(1.04, 1.3801, 0.002)
        self.zraster = 1000.0
        self.zmin_front = 0.95
        self.zmax_front = 1.45
        self.wfront, self.hfront = 600, 500
        self.ltrain = np.arange(len(self.lrows)) % 2 == 0
        self.ftrain = np.arange(len(self.frows)) % 2 == 0
        self.cache = {}
        self.records = []
        self.requests = 0
        self.cache_hits = 0

    def _vertices(self, x):
        x = np.asarray(x, dtype=float)
        return (
            self.basis
            + np.tensordot(x[:5], self.native_delta, axes=(0, 0))
            + x[5] * self.radial_delta
            + np.tensordot(x[6:], self.local_delta, axes=(0, 0))
        )

    def _frontal_widths(self, vertices):
        p = vertices[self.front_triangles]
        pts = np.empty((len(p), 3, 2), dtype=np.int32)
        pts[:, :, 0] = np.rint((p[:, :, 0] + 0.28) * self.zraster)
        pts[:, :, 1] = np.rint((self.zmax_front - p[:, :, 2]) * self.zraster)
        img = np.zeros((self.hfront, self.wfront), dtype=np.uint8)
        cv2.fillPoly(img, pts, 255)
        widths = []
        for zv in self.zs:
            row = int(round((self.zmax_front - zv) * self.zraster))
            xs = np.flatnonzero(img[row])
            widths.append((xs.max() - xs.min()) / self.zraster if len(xs) else np.nan)
        return np.array(widths, dtype=float)

    def evaluar(self, x):
        """Pide una dosis. Si ya existe, devuelve el mismo registro sin rasterizar de nuevo."""
        x = np.asarray(x, dtype=float)
        if x.shape != (len(CONTROL_NAMES),) or not np.all(np.isfinite(x)):
            raise ValueError("DOSIS_INVALIDA")
        if np.any(x < -1e-12) or np.any(x > 1.0 + 1e-12):
            raise ValueError("DOSIS_FUERA_DE_0_1")
        x = np.clip(x, 0.0, 1.0)
        key = tuple(np.round(x, 12).tolist())
        self.requests += 1
        if key in self.cache:
            self.cache_hits += 1
            return self.records[self.cache[key]]

        # Una sola construcción de la geometría y una rasterización por vista.
        lat_world = self.mesh.smoothed(x)
        z_lateral = 1.14 + (self.lreg["y_reference_px"] - self.lrows) / self.lreg["scale_px_per_m"]
        lpred = self.lreg["x_translation_px"] + self.lreg["scale_px_per_m"] * np.interp(
            z_lateral, self.mesh.z, lat_world
        )
        lres = lpred - self.lobs

        widths = self._frontal_widths(self._vertices(x))
        if not np.all(np.isfinite(widths)):
            raise ValueError("FRONTAL_SIN_ANILLO")
        zi = 1.14 + (self.yref - self.frows) / self.sf
        fwid = self.sf * np.interp(zi, self.zs, widths)
        chord = fwid[0] + (fwid[-1] - fwid[0]) * (
            (self.frows - self.frows[0]) / (self.frows[-1] - self.frows[0])
        )
        fpred = fwid - chord
        fres = fpred - self.fobs

        def both(mask):
            return {
                "lateral_rmse": _rmse(lres[mask]),
                "lateral_max": _maxabs(lres[mask]),
                "frontal_bulge_rmse": _rmse(fres[mask]),
                "frontal_bulge_max": _maxabs(fres[mask]),
            }

        # Lateral y frontal tienen masks propias; se agrupan por filas pares/impares.
        mt = {"all": {}, "train": {}, "test": {}}
        for group, lm, fm in [
            ("all", np.ones(len(self.lrows), dtype=bool), np.ones(len(self.frows), dtype=bool)),
            ("train", self.ltrain, self.ftrain),
            ("test", ~self.ltrain, ~self.ftrain),
        ]:
            mt[group] = {
                "lateral_rmse": _rmse(lres[lm]),
                "lateral_max": _maxabs(lres[lm]),
                "frontal_bulge_rmse": _rmse(fres[fm]),
                "frontal_bulge_max": _maxabs(fres[fm]),
            }
        objectives = [mt["train"]["lateral_rmse"], mt["train"]["frontal_bulge_rmse"]]
        rec = {
            "id": len(self.records),
            "x": x.tolist(),
            "objetivos": objectives,
            "metricas": mt,
            "evaluada_en_cache": False,
        }
        self.cache[key] = rec["id"]
        self.records.append(rec)
        return rec


def _self_test():
    points = [[1.0, 1.0], [0.5, 1.2], [1.2, 0.5], [0.8, 0.8], [1.0, 1.3]]
    assert dominates([0.5, 1.2], [1.0, 1.3]) and not dominates([1.0, 1.0], [0.8, 0.8])
    assert sorted(nondominated_indices(points)) == [1, 2, 3]
    fronts = fast_nondominated_sort(points)
    assert sorted(fronts[0]) == [1, 2, 3]
    cd = crowding_distance([0, 1], points)
    assert np.all(np.isinf(cd))
    cd = crowding_distance([1, 2, 3], points)
    assert cd[0] == np.inf and cd[1] == np.inf and abs(cd[2] - 2.0) < 1e-12
    selected = environmental_selection(list(range(len(points))), [{"objetivos": p} for p in points], 2)
    assert len(selected) == 2
    rng1 = np.random.default_rng(7)
    rng2 = np.random.default_rng(7)
    for _ in range(50):
        a, b = cruzar_mutar(rng1, np.array([0.1, 0.9]), np.array([0.8, 0.2]))
        c, d = cruzar_mutar(rng2, np.array([0.1, 0.9]), np.array([0.8, 0.2]))
        assert np.all((a >= 0) & (a <= 1)) and np.all((b >= 0) & (b <= 1))
        assert np.array_equal(a, c) and np.array_equal(b, d)
    # Registro sintético con objetivos idénticos: ninguno domina a otro.
    rec = [{"id": i, "objetivos": [1.0, 1.0]} for i in range(3)]
    assert len(pareto_front(rec)) == 3
    return True


def _initial_candidates(evaluator, rng, size):
    d = len(CONTROL_NAMES)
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
    sobol = qmc.Sobol(d=d, scramble=True, seed=SEED).random(16)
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    ap.add_argument("--population", type=int, default=POP_SIZE)
    ap.add_argument("--generations", type=int, default=GENERATIONS)
    args = ap.parse_args(argv)
    if args.self_test:
        assert _self_test()
        print("SELF_TEST_PARETO OK")
        return 0
    if args.population < 8 or args.generations < 0:
        raise SystemExit("PRESUPUESTO_INVALIDO")

    t0 = time.perf_counter()
    state_before = sha256(STATE)
    state = json.loads(STATE.read_text(encoding="utf-8"))
    lateral = json.loads(LATERAL_JSON.read_text(encoding="utf-8"))
    frontal = json.loads(FRONTAL_JSON.read_text(encoding="utf-8"))
    inputs = {
        "state": STATE, "lateral": LATERAL_JSON, "frontal": FRONTAL_JSON,
        "native_geometry": NATIVE_NPZ, "radial_geometry": CANDIDATE_NPZ,
        "atlas": ATLAS_NPZ,
        "local_proyeccion": D / "trazo_mama_proyeccion_local_v1_delta.npy",
        "local_aditional": D / "MODOS_MAMA_LOCALES_ADICIONALES_V1.npz",
    }
    hashes = {k: sha256(p) for k, p in inputs.items()}
    evaluator = EvaluadorMultivista(state, lateral, frontal)
    x0 = evaluator.initial
    rng = np.random.default_rng(SEED)

    pop_ids = []
    for x in _initial_candidates(evaluator, rng, args.population):
        rec = evaluator.evaluar(x)
        pop_ids.append(rec["id"])
    baseline_rec = evaluator.records[0]
    baseline = {
        "id": baseline_rec["id"],
        "dosis": dict(zip(CONTROL_NAMES, [float(v) for v in x0])),
        "objetivos": baseline_rec["objetivos"],
        "metricas": baseline_rec["metricas"],
    }
    history = []
    for generation in range(args.generations):
        ranks, crowd = rank_and_crowding(pop_ids, evaluator.records)

        def tournament():
            a, b = rng.choice(pop_ids, size=2, replace=False)
            if ranks[a] < ranks[b]:
                return a
            if ranks[b] < ranks[a]:
                return b
            return a if rng.random() <= 0.5 else b

        offspring = []
        while len(offspring) < args.population:
            a = evaluator.records[tournament()]["x"]
            b = evaluator.records[tournament()]["x"]
            for child in cruzar_mutar(rng, a, b):
                rec = evaluator.evaluar(child)
                offspring.append(rec["id"])
                if len(offspring) >= args.population:
                    break
        pop_ids = environmental_selection(pop_ids + offspring, evaluator.records, args.population)
        archive_front = pareto_front(evaluator.records)
        history.append({
            "generacion": generation + 1,
            "poblacion": len(pop_ids),
            "geometrias_archivo": len(evaluator.records),
            "frente_archivo": len(archive_front),
            "mejor_lateral_train": min(r["objetivos"][0] for r in archive_front),
            "mejor_frontal_train": min(r["objetivos"][1] for r in archive_front),
        })
        if (generation + 1) % 3 == 0 or generation + 1 == args.generations:
            print(
                f"GEN {generation + 1}/{args.generations} archivo={len(evaluator.records)} "
                f"frente={len(archive_front)} front_min={history[-1]['mejor_frontal_train']:.4f} "
                f"lat_min={history[-1]['mejor_lateral_train']:.4f}",
                flush=True,
            )

    front = pareto_front(evaluator.records)
    # Comprobación de caché: releer el inicio no debe añadir geometrías ni rasterizados.
    before_reread = len(evaluator.records)
    reread = evaluator.evaluar(x0)
    cache_ok = (reread["id"] == baseline_rec["id"] and len(evaluator.records) == before_reread)
    if not cache_ok:
        raise RuntimeError("CACHE_NO_RETUVO_LA_MISMA_GEOMETRIA")
    state_after = sha256(STATE)
    if state_after != state_before:
        raise RuntimeError("EL_ESTADO_CAMBIÓ_DURANTE_LA_CAMPAÑA")

    objective_points = np.array([r["objetivos"] for r in front], dtype=float)
    front_valid = all(
        not dominates(objective_points[i], objective_points[j])
        for i in range(len(front)) for j in range(len(front)) if i != j
    )
    if not front_valid:
        raise RuntimeError("FRENTE_CON_DOMINANCIAS")

    front_out = []
    for rank, rec in enumerate(front, 1):
        m = rec["metricas"]
        front_out.append({
            "rango_ordenado_por_lateral": rank,
            "id_geometria": rec["id"],
            "dosis": dict(zip(CONTROL_NAMES, [float(v) for v in rec["x"]])),
            "objetivos_train_px": {
                "lateral_rmse": rec["objetivos"][0],
                "frontal_bulge_rmse": rec["objetivos"][1],
            },
            "metricas_train": m["train"],
            "metricas_holdout_filas_alternas": m["test"],
            "metricas_todas_las_filas": m["all"],
        })
    archive_out = [{
        "id": r["id"],
        "x": [float(v) for v in r["x"]],
        "objetivos": [float(v) for v in r["objetivos"]],
        "metricas": r["metricas"],
    } for r in evaluator.records]

    out = {
        "schema": "trazo.campana_pareto_multivista/2",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CAMPANA_EJECUTADA_PERFIL_NO_DOMINADO_PROPUESTAS_NO_APLICADAS",
        "pedido": "amplia la campaña pareto para que no estes midiendo muchas veces",
        "metodo": {
            "busqueda": "NSGA-II: dominancia por rangos + distancia de crowding + SBX/mutación polinómica; archivo elitista de todas las geometrías evaluadas",
            "objetivos": {
                "sentido": "minimizar ambos",
                "nombres": OBJECTIVE_NAMES,
                "unidades": "px",
                "lateral": "RMSE de x del borde anterior en filas pares de las 41 filas laterales observadas",
                "frontal": "RMSE del relieve anterior (anchura menos cuerda entre extremos) en filas pares de las 61 filas frontales observadas",
            },
            "sin_agregar_objetivos": True,
            "no_usa_IA": True,
            "no_mide_nuevamente_la_foto": True,
            "no_aplica_dosis": True,
            "no_elige_un_unico_ganador": True,
            "train_holdout": "filas alternas pares train, impares holdout; el holdout no participa en dominancia ni selección. No es holdout de identidad, pose o referencia.",
            "alcance_malla": "geometría actual del motor T3: 5 claves nativas mamarias, radial y 4 modos locales; demás morphs del editor no están en esta NPZ y no se simulan.",
            "observacion_2D": "las observaciones y registros son los de la campaña anterior; no son verdad anatómica independiente.",
        },
        "controles": {
            "nombres": CONTROL_NAMES,
            "limites": [[0.0, 1.0]] * len(CONTROL_NAMES),
            "cantidad": len(CONTROL_NAMES),
            "inicio": dict(zip(CONTROL_NAMES, [float(v) for v in x0])),
        },
        "entradas_sha256": hashes,
        "state_sha256_antes": state_before,
        "state_sha256_despues": state_after,
        "aplicado": False,
        "cache": {
            "llave": "vector de dosis redondeado a 12 decimales",
            "geometrias_unicas_evaluadas": len(evaluator.records),
            "peticiones_de_medicion": evaluator.requests,
            "cache_hits": evaluator.cache_hits,
            "repeticiones_evitadas": evaluator.cache_hits,
            "una_geometria_alimenta_ambos_objetivos": True,
            "la_relectura_del_inicio_no_rasterizo_de_nuevo": cache_ok,
        },
        "busqueda": {
            "algoritmo": "NSGA-II", "population": args.population, "generations": args.generations,
            "seed": SEED, "iniciales": args.population,
            "historial_generaciones": history,
        },
        "validaciones_tecnicas": {
            "cache_comprobada": bool(cache_ok),
            "frente_sin_dominadas_entre_si": bool(front_valid),
            "modelo_y_estado_sin_cambios": state_after == state_before,
        },
        "inicio": baseline,
        "frente": {
            "criterio": "no dominado por consenso estricto en las dos pérdidas de train respecto de todas las geometrías evaluadas",
            "n": len(front_out),
            "puntos": front_out,
        },
        "archivo_evaluado": archive_out,
        "presupuesto": {
            "geometrias_unicas": len(evaluator.records),
            "peticiones_totales": evaluator.requests,
            "reutilizadas_de_cache": evaluator.cache_hits,
            "segundos": round(time.perf_counter() - t0, 2),
        },
        "limites": [
            "El frente es sólo el conjunto finito evaluado; no demuestra el frente global ni que las dosis sean identificables.",
            "Las métricas son errores de silueta/relieve 2D contra observaciones ya registradas; no validan anatomía, R1–R6, R7 ni measurement_fit.",
            "El holdout por filas alternas es diagnóstico y débil; falta holdout de vista/pose/referencia independiente.",
            "No se aplica ninguna propuesta y no se elige ganador único entre lateral y frontal.",
            "La búsqueda amplía los controles que existen realmente en la geometría NPZ; no incluye morphs ajenos a esta campaña.",
        ],
    }
    _write_json(args.out, out)
    print(
        "CAMPAÑA_PARETO OK frente=", len(front_out), "geometrias=", len(evaluator.records),
        "cache_hits=", evaluator.cache_hits, "segundos=", round(time.perf_counter() - t0, 2),
        "estado_sha256=", state_after, "out_sha256=", sha256(args.out), flush=True,
    )
    print("INICIO", {k: round(v, 4) for k, v in {
        "lateral_rmse_train": baseline_rec["objetivos"][0],
        "frontal_bulge_rmse_train": baseline_rec["objetivos"][1],
        "lateral_rmse_all": baseline_rec["metricas"]["all"]["lateral_rmse"],
        "frontal_bulge_rmse_all": baseline_rec["metricas"]["all"]["frontal_bulge_rmse"],
        "lateral_rmse_test": baseline_rec["metricas"]["test"]["lateral_rmse"],
        "frontal_bulge_rmse_test": baseline_rec["metricas"]["test"]["frontal_bulge_rmse"],
    }.items()}, flush=True)
    for item in (front_out[:3] + front_out[-2:]):
        o = item["objetivos_train_px"]
        print("FRENTE", item["id_geometria"], round(o["lateral_rmse"], 4), round(o["frontal_bulge_rmse"], 4), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
