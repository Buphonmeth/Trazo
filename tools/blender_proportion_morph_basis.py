"""Exporta la base de efectos de los 12 morphs permitidos de T3 (Parte 3/T2).

Uso:
  blender -b assets/models/base_t3/trazo_base_t3_v01_rigged.blend \
    -P tools/blender_proportion_morph_basis.py -- \
    --out-dir docs/references/motor_proporciones/estimador_v01 --samples 3

NO usa los parametros verdaderos del objetivo. Solo el modelo T3 base: valores
originales de sus shape keys y efectos de cambiar cada control permitido dentro
de [0,1]. Escribe morph_basis.npz y BASIS_MANIFEST.json. No guarda el .blend.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SOURCE_SHA = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
OBJ_NAME = "Mujer_Base_MPFB"
ALLOWED_KEYS = [
    "measure-waist-circ-incr",
    "measure-waist-circ-decr",
    "measure-hips-circ-incr",
    "hip-scale-horiz-incr",
    "hip-scale-depth-incr",
    "buttocks-volume-incr",
    "measure-thigh-circ-incr",
    "measure-thigh-circ-decr",
    "measure-calf-circ-incr",
    "measure-calf-circ-decr",
    "measure-bust-circ-incr",
    "measure-shoulder-dist-decr",
]
FIT_AZ = [0, 60, 120, 180, 240, 300]
W, H = 512, 768
TARGET_Z = 0.8535
RADIUS = 5.0
ORTHO_SCALE = 1.9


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
    ap.add_argument("--out-dir", default="docs/references/motor_proporciones/estimador_v01")
    ap.add_argument("--samples", type=int, default=3)
    args = ap.parse_args(argv)
    t0 = time.time()
    outdir = Path(args.out_dir)
    outdir = outdir if outdir.is_absolute() else ROOT / outdir
    outdir.mkdir(parents=True, exist_ok=True)
    source = Path(bpy.data.filepath).resolve()
    source_sha_before = sha(source)
    if source_sha_before != SOURCE_SHA:
        raise SystemExit("FUENTE_INESPERADA " + source_sha_before)
    obj = bpy.data.objects[OBJ_NAME]
    kb = obj.data.shape_keys.key_blocks
    baseline = {k.name: float(k.value) for k in kb}
    for k in ALLOWED_KEYS:
        if k not in kb:
            raise SystemExit("MORPH_AUSENTE " + k)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    cd = bpy.data.cameras.new("BasisCam")
    cam = bpy.data.objects.new("BasisCam", cd)
    scene.collection.objects.link(cam)
    cd.type = "ORTHO"
    cd.ortho_scale = ORTHO_SCALE
    scene.camera = cam
    target = Vector((0.0, 0.0, TARGET_Z))
    cam.rotation_mode = "XYZ"

    def set_all(values):
        for name in ALLOWED_KEYS:
            kb[name].value = float(values[name])

    def eval_world():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        oe = obj.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(oe, depsgraph=dg)
        co = np.asarray([list(obj.matrix_world @ v.co) for v in me.vertices], dtype=np.float32)
        n = len(me.vertices)
        bpy.data.meshes.remove(me)
        return co, n

    def position_camera(az):
        import math
        th = math.radians(float(az))
        cam.location = Vector((RADIUS * math.sin(th), -RADIUS * math.cos(th), TARGET_Z))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()

    def project(co):
        q = [world_to_camera_view(scene, cam, Vector(map(float, p))) for p in co]
        return np.asarray([[a.x * W, (1.0 - a.y) * H] for a in q], dtype=np.float32)

    # Baseline: valores originales del archivo para TODAS las claves.
    set_all(baseline)
    world0, n = eval_world()
    effects_world = np.zeros((len(ALLOWED_KEYS), n, 3), dtype=np.float32)
    for i, name in enumerate(ALLOWED_KEYS):
        set_all(baseline)
        kb[name].value = 1.0
        c1, n1 = eval_world()
        kb[name].value = 0.0
        c0, n0 = eval_world()
        if n1 != n or n0 != n:
            raise SystemExit("CAMBIO_NUMERO_VERTICES " + name)
        effects_world[i] = c1 - c0
    set_all(baseline)

    # Proyección lineal por vista fit: xy_base y efecto_xy de cada control.
    fit_xy_base = np.zeros((len(FIT_AZ), n, 2), dtype=np.float32)
    fit_xy_effect = np.zeros((len(FIT_AZ), len(ALLOWED_KEYS), n, 2), dtype=np.float32)
    for vi, az in enumerate(FIT_AZ):
        position_camera(az)
        xy0 = project(world0)
        fit_xy_base[vi] = xy0
        for ki in range(len(ALLOWED_KEYS)):
            fit_xy_effect[vi, ki] = project(world0 + effects_world[ki]) - xy0
        print("BASIS_PROJECTED", vi, az, flush=True)

    # Comprobación determinista de linealidad en varios puntos del cubo permitido.
    rng = np.random.default_rng(20261223)
    base_vec = np.asarray([baseline[k] for k in ALLOWED_KEYS], dtype=np.float64)
    checks = []
    for si in range(int(args.samples)):
        delta = rng.uniform(-0.28, 0.28, size=len(ALLOWED_KEYS))
        vals = np.clip(base_vec + delta, 0.0, 1.0)
        delta_eff = vals - base_vec
        set_all(baseline)
        for i, name in enumerate(ALLOWED_KEYS):
            kb[name].value = float(vals[i])
        actual, na = eval_world()
        pred = world0.astype(np.float64) + np.tensordot(delta_eff, effects_world.astype(np.float64), axes=(0, 0))
        err = np.linalg.norm(actual.astype(np.float64) - pred, axis=1) * 1000.0
        max_px = 0.0
        for vi, az in enumerate(FIT_AZ):
            position_camera(az)
            act_xy = project(actual)
            pred_xy = fit_xy_base[vi].astype(np.float64) + np.tensordot(delta_eff, fit_xy_effect[vi].astype(np.float64), axes=(0, 0))
            max_px = max(max_px, float(np.abs(act_xy.astype(np.float64) - pred_xy).max()))
        checks.append({"sample": si, "max_world_linearity_error_mm": float(err.max()), "mean_world_linearity_error_mm": float(err.mean()), "max_px_error_fit_views": max_px})
        print("BASIS_LINEAR_CHECK", si, round(float(err.max()), 6), round(max_px, 6), flush=True)
    set_all(baseline)
    if sha(source) != source_sha_before:
        raise SystemExit("FUENTE_CAMBIO")

    basis_path = outdir / "morph_basis.npz"
    np.savez_compressed(
        basis_path,
        baseline_world_xyz=world0,
        effects_world_xyz=effects_world,
        fit_azimuths_deg=np.asarray(FIT_AZ, np.int32),
        fit_xy_base=fit_xy_base,
        fit_xy_effect=fit_xy_effect,
    )
    manifest = {
        "schema": "trazo.proportion_morph_basis/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_blend": rel(source),
        "source_sha256": source_sha_before,
        "source_saved": False,
        "object": OBJ_NAME,
        "evaluated_vertices": int(n),
        "allowed_keys": ALLOWED_KEYS,
        "baseline_original_values": {k: baseline[k] for k in ALLOWED_KEYS},
        "bounds": [[0.0, 1.0] for _ in ALLOWED_KEYS],
        "fit_azimuths_deg": FIT_AZ,
        "camera": {"ortho_scale": ORTHO_SCALE, "radius": RADIUS, "target_z": TARGET_Z, "resolution": [W, H]},
        "linearity_test_random_samples": checks,
        "linearity_max_world_error_mm": max(c["max_world_linearity_error_mm"] for c in checks),
        "linearity_max_px_error": max(c["max_px_error_fit_views"] for c in checks),
        "linearity_threshold_mm": 0.05,
        "linearity_threshold_px": 0.01,
        "linearity_pass": max(c["max_world_linearity_error_mm"] for c in checks) <= 0.05 and max(c["max_px_error_fit_views"] for c in checks) <= 0.01,
        "basis_file": rel(outdir / "morph_basis.npz"),
        "basis_sha256": sha(outdir / "morph_basis.npz"),
        "note": "Solo modelo base y morphs permitidos; no contiene parametros verdaderos de los estados objetivo.",
        "elapsed_s": round(time.time() - t0, 2),
    }
    (outdir / "BASIS_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BASIS_DONE", json.dumps({"linearity_pass": manifest["linearity_pass"], "max_world_mm": manifest["linearity_max_world_error_mm"], "max_px": manifest["linearity_max_px_error"], "elapsed": manifest["elapsed_s"]}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
