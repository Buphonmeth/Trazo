"""Trabajador de app: malla2D observada -> ajuste geometría3D -> estado -> apply.
No usa IA en el ajuste. Alcance actual: última malla lateral ingresada.
"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from trazo_motor_geometrico_mamas import MallaT3
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
WIRE = ROOT / "build/pruebas_multivista/privadas/wire_mesh/lateral_izquierdo.npz"
GEOM = ROOT / "assets/models/candidates/t3_mama_local_v1/T3_GEOMETRIA_MAMAS_NATIVE_EXPORT.npz"
NATIVE = V / "forward_senos/T3_GEOMETRIA_MAMAS_NATIVE.npz"
TARGET = V / "forward_senos/AJUSTE_GEOMETRICO_APP_ULTIMO.json"
STATUS = V / "laboratorio_R1/GEOMETRICO_UI_ESTADO.json"
DELTA = ROOT / "assets/models/candidates/t3_mama_local_v1/trazo_mama_proyeccion_local_v1_delta.npy"
PLENITUD_CAL = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1/CALIBRACION_PLENITUD_LATERAL_AUTO_V1.json"
PLENITUD_KEY = "trazo_mama_plenitud_lateral_v1"
NAMES = ["measure-bust-circ-incr", "breast-point-decr", "breast-volume-vert-down", "breast-trans-down", "trazo_mama_proyeccion_local_v1"]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def status(stage, **kw):
    STATUS.parent.mkdir(parents=True, exist_ok=True); STATUS.write_text(json.dumps({"action": "ajuste_geometrico", "status": stage, "updated_unix": time.time(), **kw}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    global WIRE, TARGET
    ap = argparse.ArgumentParser(); ap.add_argument("--wire", default=str(WIRE)); ap.add_argument("--proposal", default=str(TARGET)); ap.add_argument("--solo-propuesta", action="store_true", help="calcula y escribe la propuesta sin tocar el estado ni aplicar"); aa = ap.parse_args(); WIRE = Path(aa.wire).resolve(); TARGET = Path(aa.proposal).resolve()
    t0 = time.time()
    if not WIRE.exists() or not NATIVE.exists() or not DELTA.exists():
        status("SIN_OBSERVACION"); print("Falta malla2D observada o geometría T3. No se aplicó nada."); return 2
    if not PLENITUD_CAL.is_file():
        status("SIN_CALIBRACION_PLENITUD", archivo=str(PLENITUD_CAL.relative_to(ROOT)).replace("\\", "/")); print("Falta el artefacto de calibracion de plenitud lateral; no se aplico nada."); return 4
    cal = json.loads(PLENITUD_CAL.read_text(encoding="utf-8"))
    if cal.get("clave") != PLENITUD_KEY or cal.get("status") != "CALIBRACION_FRONTAL_PRIOR_PARA_WORKER_AUTOMATICO":
        status("CALIBRACION_PLENITUD_INVALIDA"); print("CALIBRACION_PLENITUD_INVALIDA"); return 4
    cal_dose = float(cal.get("dosis", -1.0))
    if not (0.0 <= cal_dose <= 1.0):
        status("CALIBRACION_PLENITUD_FUERA_DE_RANGO"); print("CALIBRACION_PLENITUD_FUERA_DE_RANGO"); return 4
    cal_meta = {"clave": PLENITUD_KEY, "dosis": cal_dose, "dosis_redondeada_6": round(cal_dose, 6), "punto_calibrado_id": cal.get("punto_calibrado_id"), "regla_seleccion": cal.get("regla_seleccion"), "archivo": str(PLENITUD_CAL.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(PLENITUD_CAL), "observable_en_malla_lateral": False, "origen": cal.get("uso")}
    status("LEYENDO_MALLA2D")
    z = np.load(WIRE); xy = z["vertices_xy"].astype(float); edges = z["edges"].astype(int); a, b = xy[edges[:, 0]], xy[edges[:, 1]]; rows = np.arange(238, 320, 2, dtype=float); obs = []
    for y in rows:
        yy = y + .5; hit = ((a[:, 1] <= yy) & (b[:, 1] > yy)) | ((b[:, 1] <= yy) & (a[:, 1] > yy)); x = a[hit, 0] + (yy - a[hit, 1]) * (b[hit, 0] - a[hit, 0]) / (b[hit, 1] - a[hit, 1]); obs.append(float(x.max()))
    obs = np.array(obs); st_now = json.loads(STATE.read_text(encoding="utf-8")); fixed_dist = float(st_now["morphs"].get("breast-dist-decr", 0.0)); radial_dose = float(st_now["morphs"].get("trazo_breast_scale_v1", 0.0)); radial_npz = np.load(V / "forward_senos/T3_GEOMETRIA_MAMAS_CANDIDATE.npz"); radial_delta = radial_npz["delta__trazo_breast_scale_v1"].astype(float); m = MallaT3(NATIVE, fixed_dist); delta = np.load(DELTA).astype(float); orig = m.vertices; m.vertices = lambda x: orig(x[:4]) + radial_delta * radial_dose + delta * x[4]
    def predict(par):
        # Convención verificada: y imagen crece hacia abajo, z malla crece hacia arriba.
        d = m.smoothed(par[:5]); z_image = 1.14 + (par[7] - rows) / par[5]; return par[6] + par[5] * np.interp(z_image, m.z, d)
    p0 = np.array([1., 0., .435, .8, 0., 600., 182., 280.]); initial = float(np.sqrt(np.mean((predict(p0) - obs) ** 2))); status("OPTIMIZANDO_MALLA", initial_RMSE_px=initial)
    bounds = [(0, 1)] * 5 + [(350, 850), (80, 350), (240, 340)]
    res = minimize(lambda p: float(np.mean((predict(p) - obs) ** 2)), p0, method="Powell", bounds=bounds, options={"maxiter": 15, "maxfev": 1800, "xtol": 1e-3, "ftol": 1e-4})
    pr = predict(res.x); rmse = float(np.sqrt(res.fun)); mx = float(np.max(np.abs(pr - obs))); status("REFINANDO_CUATRO_MODOS_LOCALES", rmse_px=rmse, max_px=mx, evaluations=m.count_eval)
    # Segunda etapa conjunta: dosis de los cuatro modos locales, manteniendo
    # fijas las nativas y el registro ya inferidos. No son efectos ortogonales.
    local_names = ["trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1", "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1"]
    ld = ROOT / "assets/models/candidates/t3_mama_local_v1"; local_deltas = [np.load(DELTA).astype(float)]; local_npz = np.load(ld / "MODOS_MAMA_LOCALES_ADICIONALES_V1.npz"); local_deltas += [local_npz[n].astype(float) for n in local_names[1:]]
    native_fixed = res.x[:4]; m.vertices = lambda xx: orig(native_fixed) + radial_delta * radial_dose + sum(dd * vv for dd, vv in zip(local_deltas, xx))
    def local_predict(xx):
        r = m.smoothed(xx); zi = 1.14 + (res.x[7] - rows) / res.x[5]; return res.x[6] + res.x[5] * np.interp(zi, m.z, r)
    local0 = np.array([res.x[4], 0.0, 0.0, 0.0]); rbase = local_predict(local0) - obs; rmse_global = float(np.sqrt(np.mean(rbase ** 2)))
    # El raster cuantiza a .25mm y la min() puede cambiar de vértice por
    # redondeo al recomponer la misma geometría; tolerancia menor que un píxel.
    if rmse_global > rmse + 1.0:
        vv = m.vertices(local0)
        raise RuntimeError(f"INCONSISTENCIA_ETAPA_LOCAL:{rmse_global}>{rmse};native_fixed={native_fixed.tolist()};local0={local0.tolist()};reg={res.x[5:8].tolist()};vmin={vv.min(axis=0).tolist()};vmax={vv.max(axis=0).tolist()};predrange={[float(rbase.min()),float(rbase.max())]}")
    rloc = minimize(lambda xx: float(np.mean((local_predict(xx) - obs) ** 2)), local0, method="Powell", bounds=[(0, 1)] * 4, options={"maxiter": 18, "maxfev": 1800, "xtol": 1e-3, "ftol": 1e-4})
    pr = local_predict(rloc.x); rmse_local = float(np.sqrt(rloc.fun)); mx_local = float(np.max(np.abs(pr - obs)))
    local_doses = rloc.x if rmse_local < rmse_global else local0; rmse = min(rmse_local, rmse_global); mx = mx_local if rmse_local <= rmse_global else float(np.max(np.abs(rbase)))
    status("PROPUESTA_CALCULADA", rmse_px=rmse, max_px=mx, evaluations=m.count_eval, rmse_global_single_local_px=round(rmse_global, 4))
    all_doses = dict(zip(NAMES[:4], [round(float(x), 6) for x in native_fixed])); all_doses.update(dict(zip(local_names, [round(float(x), 6) for x in local_doses])))
    all_doses[PLENITUD_KEY] = round(cal_dose, 6)
    proposal = {"schema": "trazo.ajuste_geometrico_app/4", "fecha_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "status": "PROPUESTA_GEOMETRICA_EXPLORATORIA_NO_VALIDADA", "observed_mesh_npz_sha256": sha(WIRE), "geometry_npz_sha256": sha(NATIVE), "initial_rmse_px": round(initial, 4), "rmse_px": round(rmse, 4), "max_abs_px": round(mx, 4), "doses": all_doses, "registration": {"scale_px_per_m": round(float(res.x[5]), 3), "x_translation_px": round(float(res.x[6]), 3), "y_reference_px": round(float(res.x[7]), 3), "z_reference_m": 1.14, "mapping": "y=yref+s*(1.14-z); inverse z=1.14+(yref-y)/s"}, "rows_y": rows.tolist(), "observed_x_px": [round(float(x), 4) for x in obs], "predicted_x_px": [round(float(x), 4) for x in pr], "mesh_evaluations": int(m.count_eval), "seconds_optimization": round(time.time() - t0, 2), "uses_AI_in_fit": False, "acceptance": "Mejora geométrica medida; residuo alto NO es ajuste anatómico validado", "calibracion_plenitud_lateral": cal_meta, "fixed_geometry_included": {"breast-dist-decr": fixed_dist, "trazo_breast_scale_v1": radial_dose, "radial_delta_sha256": sha(V / "forward_senos/T3_GEOMETRIA_MAMAS_CANDIDATE.npz")}, "optimization_stages": {"global_native_plus_first_local_plus_registration": {"rmse_px": round(rmse_global, 4), "nfev": int(res.nfev)}, "joint_four_local_modes_fixed_native_registration": {"rmse_px": round(rmse_local, 4), "max_abs_px": round(mx_local, 4), "doses": dict(zip(local_names, [round(float(x), 6) for x in rloc.x])), "nfev": int(rloc.nfev), "mesh_evaluations": int(m.count_eval)}}}
    TARGET.write_text(json.dumps(proposal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if aa.solo_propuesta:
        ok = bool(rmse < initial and np.isfinite(rmse))
        status("PROPUESTA_SIN_APLICAR" if ok else "NO_MEJORA", rmse_px=rmse, initial_RMSE_px=initial, plenitud_lateral_dose=round(cal_dose, 6), proposal_sha256=sha(TARGET))
        print("TRABAJADOR_GEOMETRICO_PROPUESTA", "OK" if ok else "NO_MEJORA", "RMSE", rmse, "KEY", round(cal_dose, 6), "STATE_SIN_TOCAR", flush=True)
        return 0 if ok else 3
    if not (rmse < initial and np.isfinite(rmse)):
        status("NO_MEJORA", rmse_px=rmse, initial_RMSE_px=initial); return 3
    # Escritura atómica con respaldo de la copia lógica anterior.
    old = json.loads(STATE.read_text(encoding="utf-8")); backup = ROOT / "build/backups_ajuste_geometrico_app" / (time.strftime("%Y%m%d_%H%M%S", time.gmtime()) + ".json"); backup.parent.mkdir(parents=True, exist_ok=True); backup.write_bytes(STATE.read_bytes()); oldsha = sha(STATE)
    before = {k: old["morphs"].get(k) for k in all_doses}; old["morphs"].update(proposal["doses"]); old["ajuste_geometrico_app"] = {"aplicado": True, "propuesta": str(TARGET.relative_to(ROOT)).replace("\\", "/"), "propuesta_sha256": sha(TARGET), "before": before, "after": proposal["doses"], "backup_state_sha256": oldsha, "residuo_px": round(rmse, 4), "aceptable": False, "nota": "aplicación experimental de geometría para evaluar dirección, no precisión validada; cuatro modos locales optimizados conjuntamente"}; tmp = STATE.with_name(STATE.name + ".tmp.geomapp"); tmp.write_text(json.dumps(old, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); tmp.replace(STATE)
    status("APLICANDO_EN_MODELO", rmse_px=rmse, state_sha256=sha(STATE), proposal_sha256=sha(TARGET)); log = ROOT / "build/aplicar_ajuste_geometrico_app.log"
    with log.open("w", encoding="utf-8") as f:
        rc = subprocess.run([sys.executable, str(ROOT / "tools/trazo_laboratorio_acciones.py"), "aplicar"], cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT).returncode
    status("TERMINADO" if rc == 0 else "ERROR_APLICACION", returncode=rc, rmse_px=rmse, state_sha256=sha(STATE), proposal_sha256=sha(TARGET), backup=oldsha, seconds_total=round(time.time() - t0, 2)); print("TRABAJADOR_GEOMETRICO", "OK" if rc == 0 else "ERROR", "RMSE", rmse, "STATE", sha(STATE)); return rc
if __name__ == "__main__":
    try: raise SystemExit(main())
    except SystemExit: raise
    except Exception as e:
        status("ERROR", message=repr(e)); print("ERROR", repr(e)); raise SystemExit(1)
