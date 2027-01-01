"""Banco sintetico del motor de proporciones 3D<->2D (Parte 1, T1).

Uso:
  blender -b assets/models/base_t3/trazo_base_t3_v01_rigged.blend \
    -P tools/blender_proportion_benchmark.py -- \
    --out-dir docs/references/motor_proporciones/benchmark_v01 --samples 12

Genera el mismo modelo 3D en seis estados de proporciones conocidos, con una
orbita de 12 azimuts por estado. Para cada vista guarda:
  - render RGBA transparente (alfa = verdad de silueta del propio modelo)
  - proyeccion exacta de la malla evaluada: vertices xy/depth, aristas y caras
  - parametros de camara, estado de morphs y split fit/holdout

NO guarda ni sobrescribe el .blend fuente. Todos los cambios de shape keys y
material son en memoria. La geometria de verdad se mide en la malla EVALUADA.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SOURCE_SHA256 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
OBJECT_NAME = "Mujer_Base_MPFB"
ARMATURE_NAME = "Mujer_Base_MPFB.rig"
CAMERA_TARGET_Z = 0.8535
CAMERA_RADIUS = 5.0
ORTHO_SCALE = 1.9
EXPECTED_KEYS = 82
EXPECTED_EVALUATED_VERTICES = 13380
EXPECTED_EVALUATED_POLYGONS = 13378

STATES = [
    {
        "id": "S00_base",
        "label": "Base original",
        "overrides": {},
    },
    {
        "id": "S01_cintura_ancha",
        "label": "Cintura mas ancha",
        "overrides": {
            "measure-waist-circ-incr": 0.80,
            "measure-waist-circ-decr": 0.0,
        },
    },
    {
        "id": "S02_caderas_llenas",
        "label": "Caderas y gluteos mas llenos",
        "overrides": {
            "measure-hips-circ-incr": 0.92,
            "hip-scale-horiz-incr": 0.55,
            "hip-scale-depth-incr": 0.45,
            "buttocks-volume-incr": 1.0,
        },
    },
    {
        "id": "S03_piernas_llenas",
        "label": "Muslos y pantorrillas mas llenos",
        "overrides": {
            "measure-thigh-circ-incr": 0.95,
            "measure-calf-circ-incr": 0.75,
            "measure-thigh-circ-decr": 0.0,
            "measure-calf-circ-decr": 0.0,
        },
    },
    {
        "id": "S04_torso_superior_reducido",
        "label": "Torso superior reducido",
        "overrides": {
            "measure-bust-circ-incr": 0.40,
            "measure-shoulder-dist-decr": 0.75,
        },
    },
    {
        "id": "S05_global_compacto",
        "label": "Cambio combinado de proporciones",
        "overrides": {
            "measure-waist-circ-incr": 0.55,
            "measure-waist-circ-decr": 0.0,
            "measure-hips-circ-incr": 0.75,
            "measure-thigh-circ-incr": 0.70,
            "measure-calf-circ-incr": 0.45,
            "measure-bust-circ-incr": 0.70,
        },
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT)).replace("\\", "/")


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="docs/references/motor_proporciones/benchmark_v01")
    ap.add_argument("--width", type=int, default=512)
    ap.add_argument("--height", type=int, default=768)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--az-step", type=int, default=30)
    ap.add_argument("--only-state", default=None)
    ap.add_argument("--only-az", type=int, default=None)
    return ap.parse_args(argv)


def main():
    args = parse_args()
    source = Path(bpy.data.filepath).resolve()
    source_sha_before = sha256_file(source)
    if source_sha_before != EXPECTED_SOURCE_SHA256:
        raise SystemExit(f"FUENTE_INESPERADA {source_sha_before}")

    outdir = Path(args.out_dir)
    outdir = outdir if outdir.is_absolute() else ROOT / outdir
    renders_dir = outdir / "renders"
    projections_dir = outdir / "projections"
    for d in (outdir, renders_dir, projections_dir):
        d.mkdir(parents=True, exist_ok=True)

    obj = bpy.data.objects.get(OBJECT_NAME)
    arm = bpy.data.objects.get(ARMATURE_NAME)
    if obj is None or obj.type != "MESH" or arm is None or arm.type != "ARMATURE":
        raise SystemExit("No se encontro el objeto/armature T3 esperado")
    if obj.data.shape_keys is None:
        raise SystemExit("T3 no tiene shape keys")
    kb = obj.data.shape_keys.key_blocks
    if len(kb) != EXPECTED_KEYS:
        raise SystemExit(f"Numero de shape keys inesperado: {len(kb)}")
    baseline = {k.name: float(k.value) for k in kb}
    for n in baseline:
        if n == "Basis":
            continue
    for st in STATES:
        for name, value in st["overrides"].items():
            if name not in kb:
                raise SystemExit(f"Morph inexistente: {name}")
            if not (0.0 <= float(value) <= 1.0):
                raise SystemExit(f"Morph fuera de rango: {name}={value}")

    scene = bpy.context.scene
    W, H = int(args.width), int(args.height)
    if (W, H) != (512, 768):
        print("BENCH_NOTE resolucion no canonica", W, H, flush=True)
    scene.render.resolution_x = W
    scene.render.resolution_y = H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = True
    scene.render.use_file_extension = True
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = int(args.samples)
    scene.cycles.use_denoising = False
    scene.cycles.seed = 0
    scene.cycles.use_animated_seed = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.frame_set(scene.frame_current)

    # Un solo cuerpo visible: la malla principal evaluada. Otros meshes auxiliares
    # (pestanas, cejas, high-poly) no forman parte de la retícula proyectada.
    hidden = []
    for o in scene.objects:
        if o is obj:
            continue
        if o.type in {"MESH", "CURVE", "SURFACE", "FONT"}:
            o.hide_render = True
            hidden.append(o.name)
        elif o.type == "LIGHT":
            o.hide_render = True

    # Material de arcilla solo en memoria: el .blend fuente no se guarda.
    clay = bpy.data.materials.new("BenchmarkClay")
    clay.use_nodes = True
    bsdf = clay.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.48, 0.42, 0.37, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72
    obj.data.materials.clear()
    obj.data.materials.append(clay)
    for p in obj.data.polygons:
        p.use_smooth = True

    if scene.world is None:
        scene.world = bpy.data.worlds.new("BenchmarkWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.09, 0.10, 0.12, 1.0)
    bg.inputs["Strength"].default_value = 0.25

    # Luces fijas respecto al mundo, independientes de la camara orbital.
    target = Vector((0.0, 0.0, CAMERA_TARGET_Z))
    for name, energy, size, offset in [
        ("BenchmarkKey", 180.0, 3.5, Vector((1.3, -2.0, 1.4))),
        ("BenchmarkFill", 60.0, 4.0, Vector((-1.8, -1.0, 0.2))),
        ("BenchmarkBack", 90.0, 3.5, Vector((0.4, 2.0, 1.0))),
    ]:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = target + offset
        lo.rotation_euler = (target - lo.location).to_track_quat("-Z", "Y").to_euler()

    cd = bpy.data.cameras.new("BenchmarkCam")
    cam = bpy.data.objects.new("BenchmarkCam", cd)
    scene.collection.objects.link(cam)
    cd.type = "ORTHO"
    cd.ortho_scale = ORTHO_SCALE
    cd.lens = 50.0
    scene.camera = cam
    cam.rotation_mode = "XYZ"

    azimuths = [int(a) for a in range(0, 360, int(args.az_step))]
    if args.only_az is not None:
        azimuths = [int(args.only_az)]
    states_to_run = STATES if args.only_state is None else [s for s in STATES if s["id"] == args.only_state]
    if not states_to_run:
        raise SystemExit("--only-state no coincide con ningun estado")

    def set_all(values):
        for name, value in values.items():
            kb[name].value = float(value)

    def evaluated_mesh():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        oe = obj.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(oe, depsgraph=dg)
        me.calc_loop_triangles()
        return me

    views_meta = []
    states_meta = []
    geometry_arrays = {}
    baseline_coords = None
    topology_arrays = {}
    topo_edges_base = None
    topo_triangles_base = None
    t_start = time.time()

    for st in states_to_run:
        set_all(baseline)
        set_all(st["overrides"])
        me = evaluated_mesh()
        world_xyz = np.asarray(
            [list(obj.matrix_world @ v.co) for v in me.vertices], dtype=np.float32
        )
        edges = np.asarray([list(e.vertices) for e in me.edges], dtype=np.int32)
        tris = np.asarray([list(t.vertices) for t in me.loop_triangles], dtype=np.int32)
        if len(world_xyz) != EXPECTED_EVALUATED_VERTICES or len(me.polygons) != EXPECTED_EVALUATED_POLYGONS:
            raise SystemExit(
                f"Geometria evaluada inesperada en {st['id']}: {len(world_xyz)}v/{len(me.polygons)}p"
            )
        # La triangulacion de caras no planares puede elegir otra diagonal al
        # cambiar la forma; se guarda la topologia evaluada REAL de cada estado.
        if topo_edges_base is None:
            topo_edges_base, topo_triangles_base = edges.copy(), tris.copy()
        topology_arrays[f"edges__{st['id']}"] = edges
        topology_arrays[f"triangles__{st['id']}"] = tris
        geometry_arrays[st["id"] + "__world_xyz"] = world_xyz
        if baseline_coords is None:
            baseline_coords = world_xyz.copy()
        d = np.linalg.norm(world_xyz.astype(np.float64) - baseline_coords.astype(np.float64), axis=1)
        applied = dict(baseline)
        applied.update({k: float(v) for k, v in st["overrides"].items()})
        states_meta.append(
            {
                "id": st["id"],
                "label": st["label"],
                "overrides_from_baseline": st["overrides"],
                "applied_shape_key_values": applied,
                "applied_shape_key_count": len(applied),
                "evaluated_vertices": int(len(world_xyz)),
                "evaluated_polygons": int(len(me.polygons)),
                "evaluated_edges": int(len(edges)),
                "evaluated_triangles": int(len(tris)),
                "max_displacement_vs_base_m": float(d.max()),
                "mean_displacement_vs_base_m": float(d.mean()),
                "changed_vertices_gt_0p1mm": int((d > 1e-4).sum()),
                "bbox_world_min": [float(x) for x in world_xyz.min(axis=0)],
                "bbox_world_max": [float(x) for x in world_xyz.max(axis=0)],
            }
        )
        print(
            "BENCH_STATE",
            st["id"],
            "max_delta_m",
            round(float(d.max()), 6),
            "changed",
            int((d > 1e-4).sum()),
            flush=True,
        )

        for az in azimuths:
            split = "fit" if az % 60 == 0 else "holdout"
            case_id = f"{st['id']}__az{az:03d}"
            theta = math.radians(float(az))
            cam.location = Vector(
                (
                    CAMERA_RADIUS * math.sin(theta),
                    -CAMERA_RADIUS * math.cos(theta),
                    CAMERA_TARGET_Z,
                )
            )
            cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
            bpy.context.view_layer.update()
            # El render usa la malla evaluada en ese estado.
            render_path = renders_dir / f"{case_id}.png"
            scene.render.filepath = str(render_path)
            bpy.ops.render.render(write_still=True)
            if not render_path.exists() or render_path.stat().st_size == 0:
                raise SystemExit(f"Render ausente: {render_path}")

            # Proyeccion exacta con la camara ya posicionada.
            q = [world_to_camera_view(scene, cam, Vector(map(float, co))) for co in world_xyz]
            xy = np.asarray([[a.x * W, (1.0 - a.y) * H] for a in q], dtype=np.float32)
            depth = np.asarray([a.z for a in q], dtype=np.float32)
            in_frame = (
                (xy[:, 0] >= 0.0)
                & (xy[:, 0] <= float(W))
                & (xy[:, 1] >= 0.0)
                & (xy[:, 1] <= float(H))
                & (depth > 0.0)
            )
            proj_path = projections_dir / f"{case_id}.npz"
            np.savez_compressed(
                proj_path,
                vertices_xy=xy,
                vertices_depth=depth,
                vertices_in_frame=in_frame,
            )
            views_meta.append(
                {
                    "case_id": case_id,
                    "state_id": st["id"],
                    "azimuth_deg": az,
                    "split": split,
                    "render_rgba": rel(render_path),
                    "projection_npz": rel(proj_path),
                    "camera": {
                        "name": cam.name,
                        "type": "ORTHO",
                        "ortho_scale": float(cd.ortho_scale),
                        "resolution": [W, H],
                        "location_world": [float(x) for x in cam.location],
                        "rotation_euler_xyz_rad": [float(x) for x in cam.rotation_euler],
                        "target_world": [float(x) for x in target],
                        "radius": CAMERA_RADIUS,
                    },
                    "in_frame_vertices": int(in_frame.sum()),
                    "coverage_in_frame": float(in_frame.mean()),
                }
            )
            print(
                "BENCH_VIEW",
                case_id,
                "frame",
                f"{int(in_frame.sum())}/{len(in_frame)}",
                "elapsed",
                round(time.time() - t_start, 1),
                flush=True,
            )
        bpy.data.meshes.remove(me)

    # La fuente permanece intacta: no hay bpy.ops.wm.save_mainfile.
    set_all(baseline)
    source_sha_after = sha256_file(source)
    if source_sha_after != source_sha_before:
        raise SystemExit("La fuente cambio durante la generacion")

    topology_path = outdir / "topology.npz"
    np.savez_compressed(topology_path, **topology_arrays)
    geometry_path = outdir / "truth_geometry.npz"
    np.savez_compressed(geometry_path, **geometry_arrays)

    raw_index = {
        "schema": "trazo.proportion_benchmark.raw_index/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {
            "blend": rel(source),
            "sha256_before": source_sha_before,
            "sha256_after": source_sha_after,
            "source_saved": False,
            "object": OBJECT_NAME,
            "armature": ARMATURE_NAME,
            "note": "T3 rigado usado como activo de desarrollo NO APROBADO; no valida R1-R6/R7.",
        },
        "settings": {
            "render_engine": "CYCLES",
            "device": "CPU",
            "samples": int(args.samples),
            "seed": 0,
            "use_denoising": False,
            "view_transform": "Standard",
            "film_transparent": True,
            "resolution": [W, H],
            "material": "BenchmarkClay solo en memoria",
            "visible_meshes": [OBJECT_NAME],
            "hidden_meshes": hidden,
            "pose_changed": False,
            "source_saved": False,
            "camera_orbit": "orthographic around Z, radius 5, target (0,0,0.8535)",
            "ortho_scale": ORTHO_SCALE,
            "azimuths_deg": azimuths,
            "split_rule": "fit si az%60==0; holdout en los demas azimuts",
            "morphs": "valores originales del archivo como base; solo se sobrescriben los declarados por estado",
        },
        "baseline_shape_key_values": baseline,
        "shape_key_names": [k.name for k in kb],
        "states": states_meta,
        "topology": {
            "path": rel(topology_path),
            "evaluated_vertices": int(len(baseline_coords)),
            "evaluated_edges": int(len(topo_edges_base)),
            "evaluated_triangles": int(len(topo_triangles_base)),
            "edge_keys": [f"edges__{sid}" for sid in [s['id'] for s in states_to_run]],
            "triangle_keys": [f"triangles__{sid}" for sid in [s['id'] for s in states_to_run]],
            "note": "Solo la malla principal evaluada Mujer_Base_MPFB; vertices/aristas se indexan por estado. La triangulacion de caras no planares puede variar su diagonal al deformar; se usa la triangulacion real del estado.",
        },
        "truth_geometry": {
            "path": rel(geometry_path),
            "arrays": list(geometry_arrays.keys()),
            "note": "Coordenadas mundiales de la malla evaluada por estado, antes de proyectar.",
        },
        "views": views_meta,
        "complete_design": {
            "n_states": len(STATES),
            "n_views": len(azimuths),
            "expected_pairs": len(STATES) * len(azimuths),
            "only_state": args.only_state,
            "only_az": args.only_az,
        },
        "elapsed_s": round(time.time() - t_start, 2),
    }
    raw_path = outdir / "RAW_INDEX.json"
    raw_path.write_text(json.dumps(raw_index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        "BENCH_DONE",
        json.dumps(
            {
                "raw_index": rel(raw_path),
                "views": len(views_meta),
                "states": len(states_meta),
                "source_unchanged": source_sha_before == source_sha_after,
                "elapsed_s": round(time.time() - t_start, 2),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
