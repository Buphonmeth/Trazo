"""Evalúa en Blender REAL los parámetros estimados por C en el corpus fresco E01.

Uso:
  blender -b assets/models/base_t3/trazo_base_t3_v01_rigged.blend \
    -P tools/blender_proportion_validate_estimate.py -- \
    --estimates docs/references/motor_proporciones/estimador_v02_fresco_E01/ESTIMACIONES.json \
    --out-dir docs/references/motor_proporciones/estimador_v02_fresco_E01

Lee la salida del estimador y evalua la malla T3 real con esos valores. Calcula
error geometrico frente a la verdad sintetica y proyecta las seis vistas
HOLDOUT (30,90,150,210,270,330) que el estimador nunca vio. No guarda el blend.
La comparacion IoU de esas proyecciones contra las mascaras GT la hace el script
host trazo_proportion_grade_estimate.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SOURCE_SHA = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
OBJ_NAME = "Mujer_Base_MPFB"
HOLDOUT_AZ = [30, 90, 150, 210, 270, 330]
W, H = 512, 768
TARGET_Z = 0.8535
RADIUS, ORTHO_SCALE = 5.0, 1.9


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p.resolve()).replace("\\", "/")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--estimates", default="docs/references/motor_proporciones/estimador_v02_fresco_E01/ESTIMACIONES.json")
    ap.add_argument("--out-dir", default="docs/references/motor_proporciones/estimador_v02_fresco_E01")
    args = ap.parse_args(argv)
    outdir = Path(args.out_dir)
    outdir = outdir if outdir.is_absolute() else ROOT / outdir
    est_path = Path(args.estimates)
    est_path = est_path if est_path.is_absolute() else ROOT / est_path
    estimates = json.loads(est_path.read_text(encoding="utf-8"))
    raw = json.loads((ROOT / "docs/references/motor_proporciones/benchmark_fresco_E01/RAW_INDEX.json").read_text(encoding="utf-8"))
    truth_geom_path = ROOT / "docs/references/motor_proporciones/benchmark_fresco_E01/truth_geometry.npz"
    truth_geom = np.load(truth_geom_path)
    # El corpus fresco no contiene S00_base: la línea base original se lee del banco v01.
    baseline_truth = np.load(ROOT / "docs/references/motor_proporciones/benchmark_v01/truth_geometry.npz")["S00_base__world_xyz"].astype(np.float64)
    source = Path(bpy.data.filepath).resolve()
    sha_before = sha(source)
    if sha_before != SOURCE_SHA:
        raise SystemExit("FUENTE_INESPERADA")
    obj = bpy.data.objects[OBJ_NAME]
    kb = obj.data.shape_keys.key_blocks
    all_baseline = {k.name: float(k.value) for k in kb}
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    cd = bpy.data.cameras.new("ValidateEstCam")
    cam = bpy.data.objects.new("ValidateEstCam", cd)
    scene.collection.objects.link(cam)
    cd.type = "ORTHO"
    cd.ortho_scale = ORTHO_SCALE
    cam.rotation_mode = "XYZ"
    scene.camera = cam
    target = Vector((0.0, 0.0, TARGET_Z))

    def set_all(values):
        for name, value in values.items():
            kb[name].value = float(value)

    def eval_world():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        oe = obj.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(oe, depsgraph=dg)
        co = np.asarray([list(obj.matrix_world @ v.co) for v in me.vertices], dtype=np.float32)
        bpy.data.meshes.remove(me)
        return co

    def place_cam(az):
        th = math.radians(float(az))
        cam.location = Vector((RADIUS * math.sin(th), -RADIUS * math.cos(th), TARGET_Z))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()

    def project(co):
        q = [world_to_camera_view(scene, cam, Vector(map(float, p))) for p in co]
        return np.asarray([[a.x * W, (1.0 - a.y) * H] for a in q], dtype=np.float32)

    proj_store = {}
    geom_cases = []
    for case in estimates["cases"]:
        sid = case["state_id"]
        keys = case["keys"]
        vals = [float(v) for v in case["estimated_values"]]
        if len(vals) != len(keys):
            raise SystemExit("LONGITUD_PARAMETROS " + sid)
        if any(not (0.0 <= v <= 1.0) for v in vals):
            raise SystemExit("PARAMETRO_FUERA_DE_RANGO " + sid)
        # Base original intacta y SOLO los controles declarados a los valores estimados.
        set_all(all_baseline)
        for k, v in zip(keys, vals):
            kb[k].value = float(v)
        pred = eval_world()
        truth = truth_geom[sid + "__world_xyz"].astype(np.float64)
        if truth.shape != pred.shape:
            raise SystemExit("FORMA_GEOMETRIA_INESPERADA " + sid)
        err_mm = np.linalg.norm(pred.astype(np.float64) - truth, axis=1) * 1000.0
        truth_disp = np.linalg.norm(truth - baseline_truth, axis=1) * 1000.0
        changed = truth_disp > 0.1  # verdad cambia >0.1 mm respecto a la base
        np.save(outdir / f"pred_world_{sid}.npy", pred)
        g = {
            "state_id": sid,
            "estimated_values_within_0_1": True,
            "geometry_error_all_vertices_mm": {
                "max": round(float(err_mm.max()), 8),
                "mean": round(float(err_mm.mean()), 8),
                "rms": round(float(np.sqrt(np.mean(err_mm ** 2))), 8),
                "p95": round(float(np.percentile(err_mm, 95)), 8),
                "p99": round(float(np.percentile(err_mm, 99)), 8),
            },
            "changed_vertices_truth_gt_0p1mm": int(changed.sum()),
            "geometry_error_on_truth_changed_vertices_mm": {
                "max": round(float(err_mm[changed].max()), 8) if changed.any() else 0.0,
                "mean": round(float(err_mm[changed].mean()), 8) if changed.any() else 0.0,
                "p95": round(float(np.percentile(err_mm[changed], 95)), 8) if changed.any() else 0.0,
            },
            "truth_max_displacement_from_base_mm": round(float(truth_disp.max()), 6),
            "pass_max_error_le_3mm": bool(float(err_mm.max()) <= 3.0),
        }
        geom_cases.append(g)
        print("VALIDATE_GEOM", sid, "max_mm", round(float(err_mm.max()), 5), "mean_mm", round(float(err_mm.mean()), 5), flush=True)
        for az in HOLDOUT_AZ:
            place_cam(az)
            xy = project(pred)
            # guardar tambien profundidad, como en el banco
            q = [world_to_camera_view(scene, cam, Vector(map(float, p))) for p in pred]
            proj_store[f"{sid}__az{az:03d}__xy"] = xy
            proj_store[f"{sid}__az{az:03d}__depth"] = np.asarray([a.z for a in q], dtype=np.float32)
        print("VALIDATE_PROJECTED_HOLDOUT", sid, flush=True)
    set_all(all_baseline)
    sha_after = sha(source)
    if sha_after != sha_before:
        raise SystemExit("FUENTE_CAMBIO")
    pred_path = outdir / "PREDICCIONES_HOLDOUT.npz"
    np.savez_compressed(pred_path, **proj_store)
    result = {
        "schema": "trazo.proportion_estimate.geometry_validation/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_blend": rel(source),
        "source_sha256_before": sha_before,
        "source_sha256_after": sha_after,
        "source_saved": False,
        "estimates_path": rel(est_path),
        "estimates_sha256": sha(est_path),
        "truth_geometry_path": "docs/references/motor_proporciones/benchmark_fresco_E01/truth_geometry.npz",
        "holdout_azimuths_deg": HOLDOUT_AZ,
        "predicted_projections_path": rel(pred_path),
        "predicted_projections_sha256": sha(pred_path),
        "cases": geom_cases,
        "note": "Evaluacion real en Blender de los parametros estimados; esta parte solo mide geometria 3D. La comparacion holdout de silueta se agrega en RESULTADO_ESTIMADOR.json por el script host.",
    }
    (outdir / "VALIDACION_GEOMETRICA.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("VALIDATE_ESTIMATE_GEOM_DONE", json.dumps({"cases": len(geom_cases), "source_unchanged": sha_before == sha_after}), flush=True)


if __name__ == "__main__":
    main()
