"""Pruebas de regresión de orientación y de vigencia de resultados geométricos."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from trazo_motor_geometrico_mamas import MallaT3
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    checks = {}
    # Convención física de la foto lateral: fila y crece hacia abajo; Z malla crece arriba.
    zref, yref, s = 1.14, 280.0, 600.0
    zc = lambda y: zref + (yref - y) / s
    checks["vertical_map"] = {"top_row238_z": round(zc(238), 6), "mid_row280_z": zc(280), "bottom_row318_z": round(zc(318), 6), "pass": zc(238) > zref > zc(318)}
    zw = lambda y: zref + (y - yref) / s
    checks["old_wrong_map_rejected"] = {"old_top_z": round(zw(238), 6), "old_bottom_z": round(zw(318), 6), "pass": zw(238) < zref < zw(318)}
    m = MallaT3(V / "T3_GEOMETRIA_MAMAS_NATIVE.npz", 0.0); delta = np.load(ROOT / "assets/models/candidates/t3_mama_local_v1/trazo_mama_proyeccion_local_v1_delta.npy").astype(float); orig = m.vertices
    d0 = m.smoothed([1., 0., .435, .8, 0.])
    m.vertices = lambda x: orig(x[:4]) + delta * x[4]
    d1 = m.smoothed([1., 0., .435, .8, 1.0])
    checks["anterior_key_increases_projection"] = {"dose0_max_m": float(d0.max()), "dose1_max_m": float(d1.max()), "delta_mm": round(float((d1.max() - d0.max()) * 1000), 4), "pass": bool(d1.max() > d0.max())}
    checks["anterior_delta_direction"] = {"y_max": float(delta[:, 1].max()), "y_min": float(delta[:, 1].min()), "dxz_max": float(np.abs(delta[:, [0, 2]]).max()), "pass": bool(delta[:, 1].max() <= 1e-8 and np.abs(delta[:, [0, 2]]).max() == 0)}
    for name in ["COTEJO_REAL_T3_MALLA2D_LATERAL.json", "COTEJO_REAL_GEOMETRIA_AMPLIADA.json", "COTEJO_REAL_CLAVE_MAMA_LOCAL_V1.json"]:
        d = json.loads((V / name).read_text(encoding="utf-8")); checks["invalid_flagged_" + name] = {"sha256": sha(V / name), "pass": "INVALIDADO_2026-12-26" in d.get("status_invalidado_por_error_de_signo_en_registro_vertical", "")}
    corr = json.loads((V / "COTEJO_REAL_CLAVE_LOCAL_CORREGIDO.json").read_text(encoding="utf-8")); checks["corrected_result_available"] = {"sha256": sha(V / "COTEJO_REAL_CLAVE_LOCAL_CORREGIDO.json"), "mapping": corr["mapping_correct"], "rmse": corr["fit_with_existing_first_local_key_only"]["final_RMSE_px"], "pass": "yref−y" in corr["mapping_correct"]}
    st = (ROOT / "docs/ESTADO_ACTUAL.md").read_text(encoding="utf-8"); bad = []
    for l in st.splitlines():
        if any(k in l for k in ["RMSE4.70px", "residuo6.89px", "residuo7.80px"]):
            if not any(x in l for x in ["INVÁLIDO", "SUPERSEDIDA", "NO USAR"]): bad.append(l[:100])
    checks["historical_state_invalid_marked"] = {"unmarked": bad, "pass": not bad}
    man = json.loads((ROOT / "assets/models/candidates/t3_mama_local_v1/MODOS_MAMA_LOCALES_ADICIONALES_V1.json").read_text(encoding="utf-8")); checks["four_modes_persisted_manifest"] = {"total_shapekeys": man["shape_keys_total"], "pass": man["shape_keys_total"] == 90 and len(man["new_modes"]) == 3 and all(v["value_saved"] == 0 for v in man["new_modes"].values())}
    out = {"schema": "trazo.auditoria_signos_geometricos/1", "status": "REGRESION_GUARD_PASS" if all(x["pass"] for x in checks.values()) else "REGRESION_GUARD_FAIL", "checks": checks, "n": len(checks), "note": "Estas pruebas comprueban orientación y vigencia documental; no validan precisión anatómica ni ajuste aceptable."}; p = ROOT / "build/AUDITORIA_SIGNOS_GEOMETRIA.json"; p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print(out["status"], sum(bool(x["pass"]) for x in checks.values()), "/", len(checks));
    for k, v in checks.items():
        if not v["pass"]: print("FAILED", k, v)
    return 0 if all(x["pass"] for x in checks.values()) else 1
if __name__ == "__main__": raise SystemExit(main())
