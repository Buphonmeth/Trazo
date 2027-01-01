"""Valida la campaña mamaria poseada contra los vértices reales exportados de Blender."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_pareto_mama_poseada as camp
import trazo_auditar_pareto_multivista as raster

B = ROOT / "build/campana_mama_poseada"
CAMPAIGN = B / "CAMPANA_PARETO_MAMA_POSEADA.json"
REAL_DIR = B / "validacion_real"
NPZ = REAL_DIR / "VERTICES_REALES_BLENDER.npz"
MANIFEST = REAL_DIR / "VALIDACION_VERTICES_REALES.json"
OUT = REAL_DIR / "VERIFICACION_FRENTE_REAL.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    campaign = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    lateral = json.loads(camp.LATERAL.read_text(encoding="utf-8"))
    frontal = json.loads(camp.FRONTAL.read_text(encoding="utf-8"))
    z = np.load(camp.DATA, allow_pickle=False)
    ev = camp.EvaluadorPoseado(lateral, frontal)
    if campaign["entradas_sha256"]["base_poseada"] != sha(camp.DATA):
        raise SystemExit("BASE_POSEADA_CAMBIO_DESDE_CAMPANA")
    if campaign["entradas_sha256"]["lateral"] != sha(camp.LATERAL) or campaign["entradas_sha256"]["frontal"] != sha(camp.FRONTAL):
        raise SystemExit("OBSERVACIONES_CAMBIARON")
    real = np.load(NPZ, allow_pickle=False)
    records = {r["id"]: r for r in campaign["archivo_evaluado"]}
    cases = []
    max_err_mm = 0.0
    max_obj_err = 0.0
    max_metric_err = 0.0
    for m in manifest["casos"]:
        tag = m["tag"]
        x = np.array([m["dosis_lectura"][n] for n in camp.NAMES], dtype=float)
        pred = ev.vertices(x)
        vreal = real["vertices_render__" + tag].astype(np.float64)
        if vreal.shape != pred.shape:
            raise SystemExit(f"FORMA_VERTICES_INESPERADA:{tag}")
        err_mm = np.linalg.norm((pred - vreal) * 1000.0, axis=1)
        lres = raster.lateral_residual(vreal, ev.tri_lateral, lateral)
        fres = raster.frontal_residual(vreal, ev.tri_front, frontal)
        mt = raster.metrics(lres, fres)
        rec_id = 0 if m["kind"] == "inicio" else int(m["id"])
        rec = records[rec_id]
        if m["kind"] == "inicio":
            obj_ref = campaign["inicio"]["objetivos_train_px"]
            met_ref = campaign["inicio"]["metricas"]
        else:
            obj_ref = [rec["objetivos"][0], rec["objetivos"][1]]
            met_ref = rec["metricas"]
        obj_now = [mt["train"]["lateral_rmse"], mt["train"]["frontal_bulge_rmse"]]
        obj_err = max(abs(obj_now[0] - obj_ref[0]), abs(obj_now[1] - obj_ref[1]))
        met_err = 0.0
        for g in ("train", "test", "all"):
            for k in ("lateral_rmse", "lateral_max", "frontal_bulge_rmse", "frontal_bulge_max"):
                met_err = max(met_err, abs(round(float(mt[g][k]), 4) - float(met_ref[g][k])))
        # Diferencia de triangulación real vs lista fija de la campaña (sólo informativa).
        tri_real = real["triangles_render__" + tag].astype(np.int32)
        seta = set(map(tuple, np.sort(ev.tri, axis=1).tolist()))
        setb = set(map(tuple, np.sort(tri_real, axis=1).tolist()))
        tri_diff = int(len(seta ^ setb) // 2)
        max_err_mm = max(max_err_mm, float(err_mm.max()))
        max_obj_err = max(max_obj_err, obj_err)
        max_metric_err = max(max_metric_err, met_err)
        cases.append({
            "kind": m["kind"], "id": m["id"], "tag": tag,
            "error_vertices_max_mm": round(float(err_mm.max()), 6),
            "error_vertices_rms_mm": round(float(np.sqrt(np.mean(err_mm ** 2))), 6),
            "objetivos_reales_train_px": [round(float(v), 6) for v in obj_now],
            "objetivos_campana_train_px": [round(float(v), 6) for v in obj_ref],
            "error_objetivos_max_px": round(float(obj_err), 6),
            "error_metricas_redondeadas_max_px": round(float(met_err), 6),
            "metricas_reales": {g: {k: round(float(v), 4) for k, v in sub.items()} for g, sub in mt.items()},
            "triangulos_reales_distintos_vs_lista_fija": tri_diff,
        })
    ok = max_err_mm <= 0.01 and max_obj_err <= 5e-4 and max_metric_err <= 1e-4
    out = {
        "schema": "trazo.verificacion_frente_mama_poseada_real/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "MODELO_PENDIENTES_REPRODUCE_VERTICES_REALES_POSEADOS" if ok else "MODELO_NO_REPRODUCE_REALES",
        "pasa": bool(ok),
        "campaign": str(CAMPAIGN.relative_to(ROOT)).replace("\\", "/"), "campaign_sha256": sha(CAMPAIGN),
        "npz": str(NPZ.relative_to(ROOT)).replace("\\", "/"), "npz_sha256": sha(NPZ),
        "manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/"), "manifest_sha256": sha(MANIFEST),
        "criterio": {"max_error_vertices_mm": 0.01, "max_error_objetivos_px": 5e-4, "max_error_metricas_redondeadas_px": 1e-4},
        "resumen": {"casos": len(cases), "max_error_vertices_mm": round(max_err_mm, 6),
                    "max_error_objetivos_px": round(max_obj_err, 6),
                    "max_error_metricas_redondeadas_px": round(max_metric_err, 6)},
        "casos": cases,
        "notas": [
            "La verificación confirma la geometría evaluada y las métricas del sistema de shape keys con la pose v03; no valida anatomía ni estética.",
            "Los vértices reales incluyen la triangulación dinámica de Blender; la métrica usa la lista de triángulos fija de la base. La diferencia de triángulos (diagonales de algunos quads) se publica por caso.",
            "No se guardó el blend ni se tocó el estado, candidato aplicado, app o GLB.",
        ],
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("VERIFICACION_FRENTE_REAL_MAMA_POSEADA", "OK" if ok else "FALLA", "casos", len(cases),
          "maxmm", out["resumen"]["max_error_vertices_mm"], "max_obj", out["resumen"]["max_error_objetivos_px"],
          "sha", sha(OUT), flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
