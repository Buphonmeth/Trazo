"""Segunda ronda acotada de profundidad de muslo y pantorrilla sobre candidato experimental v01.

Lee el blend poseado sellado; cambia sólo shape keys autorizados en memoria,
obtiene proxies geométricos R4/R5 y renderiza RGBA frontal/lateral privados.
No guarda estado, no aplica al editor ni escribe sobre el blend de entrada.
"""
import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
POSE = ROOT / "build/campana_forma_tren_inferior/t3_pose_afinada_forma_tren_v01.blend"
POSE_SHA = "29f74833cb3e517666b01bba4c728c787af35fd7de174657bf302ac0e1399afe"
OUT = ROOT / "build/campana_forma_tren_inferior_v02"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"

# Los valores base se leen del blend; sólo se suman deltas pequeños. Nunca
# se tocan waist, hips-scale, pecho, pose, cámara ni armadura.
BASE = {
    "trazo_thigh_depth_sin_cadera_lateral_v1": 1.0,
    "l-upperleg-scale-depth-incr": 0.289333,
    "r-upperleg-scale-depth-incr": 0.289333,
    "measure-calf-circ-incr": 0.226675,
}
CANDIDATES = [
    ("base_v01", {}, "candidato experimental v01: muslo+.16 y pantorrilla+.07 sobre pose afinada"),
    ("upperleg_depth_p008", {"l-upperleg-scale-depth-incr": +0.08, "r-upperleg-scale-depth-incr": +0.08}, "profundidad muslo bilateral +0.08 adicional"),
    ("upperleg_depth_p016", {"l-upperleg-scale-depth-incr": +0.16, "r-upperleg-scale-depth-incr": +0.16}, "profundidad muslo bilateral +0.16 adicional"),
    ("upperleg_depth_p024", {"l-upperleg-scale-depth-incr": +0.24, "r-upperleg-scale-depth-incr": +0.24}, "profundidad muslo bilateral +0.24 adicional"),
    ("calf_circ_p007", {"measure-calf-circ-incr": +0.07}, "pantorrilla +0.07 adicional"),
    ("calf_circ_p014", {"measure-calf-circ-incr": +0.14}, "pantorrilla +0.14 adicional"),
    ("calf_circ_p021", {"measure-calf-circ-incr": +0.21}, "pantorrilla +0.21 adicional"),
    ("thigh_masked_depth_p020", {"trazo_thigh_depth_sin_cadera_lateral_v1": +0.20}, "profundidad muslo enmascarada +0.20 adicional"),
    ("thigh_masked_depth_p040", {"trazo_thigh_depth_sin_cadera_lateral_v1": +0.40}, "profundidad muslo enmascarada +0.40 adicional"),
    ("combo_muscle016_calf014", {"l-upperleg-scale-depth-incr": +0.16, "r-upperleg-scale-depth-incr": +0.16, "measure-calf-circ-incr": +0.14},
     "combinación: muslo bilateral +0.16 y pantorrilla +0.14 adicionales"),
    ("combo_muscle016_masked020", {"l-upperleg-scale-depth-incr": +0.16, "r-upperleg-scale-depth-incr": +0.16, "trazo_thigh_depth_sin_cadera_lateral_v1": +0.20},
     "combinación: muslo bilateral +0.16 y muslo enmascarado +0.20 adicionales"),
    ("combo_muscle024_calf014", {"l-upperleg-scale-depth-incr": +0.24, "r-upperleg-scale-depth-incr": +0.24, "measure-calf-circ-incr": +0.14},
     "combinación: muslo bilateral +0.24 y pantorrilla +0.14 adicionales"),
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--expected-pose-sha", default=POSE_SHA)
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    out = Path(a.out_dir); priv = out / "privadas"; priv.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != a.expected_pose_sha or src.resolve() != POSE.resolve():
        raise SystemExit("POSE_SHA_INESPERADO:" + src0)
    scene = bpy.context.scene; obj = bpy.data.objects["Mujer_Base_MPFB"]
    arm = obj.modifiers["Armature"].object; kb = obj.data.shape_keys.key_blocks
    if arm.name != "TrazoRigLimpio_v03":
        raise SystemExit("RIG_INESPERADO")
    for n in list(BASE):
        if n not in kb:
            raise SystemExit("CLAVE_AUSENTE:" + n)
    current = {n: float(kb[n].value) for n in BASE}
    # La pose base esperada es la v03 afinada: no se varía desde aquí.
    if abs(current["l-upperleg-scale-depth-incr"] - 0.289333) > 0.001 or abs(current["measure-calf-circ-incr"] - 0.226675) > 0.001:
        raise SystemExit("VALORES_BASE_INESPERADOS")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    mask_state = {m.name: bool(m.show_viewport) for m in masks}

    def coords(full=True):
        if full:
            for m in masks:
                m.show_viewport = False
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        eo = obj.evaluated_get(dg); me = eo.to_mesh()
        arr = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", arr)
        eo.to_mesh_clear()
        if full:
            for m in masks:
                m.show_viewport = mask_state[m.name]
            bpy.context.view_layer.update()
        return arr.reshape(-1, 3).astype(float)

    # Zonas de control geométrico definidas sobre la malla de datos neutra;
    # son proxies de desarrollo, no landmarks anatómicos.
    rest = np.array([list(v.co) for v in obj.data.vertices], dtype=float)
    x, y, z = rest[:, 0], rest[:, 1], rest[:, 2]
    zones = {
        "cintura_R4": (z > 0.94) & (z < 1.00) & (np.abs(x) < 0.24),
        "cadera_R5": (z > 0.76) & (z < 0.86) & (np.abs(x) < 0.25),
        "gluteo_post": (z > 0.65) & (z < 0.95) & (y > 0.02) & (np.abs(x) < 0.24),
        "muslo_L": (z > 0.48) & (z < 0.73) & (x > 0.015) & (x < 0.30),
        "muslo_R": (z > 0.48) & (z < 0.73) & (x < -0.015) & (x > -0.30),
        "pantorrilla_L": (z > 0.15) & (z < 0.38) & (x > 0.015) & (x < 0.30),
        "pantorrilla_R": (z > 0.15) & (z < 0.38) & (x < -0.015) & (x > -0.30),
    }
    def metrics(c, base=None):
        m = {}
        for name, idx in zones.items():
            pts = c[idx]
            name_es = name
            m[name_es] = {"n": int(idx.sum()), "xmin": float(pts[:, 0].min()), "xmax": float(pts[:, 0].max()),
                          "ymin": float(pts[:, 1].min()), "ymax": float(pts[:, 1].max()),
                          "mean_x_m": float(pts[:, 0].mean()), "mean_y_m": float(pts[:, 1].mean()), "mean_z_m": float(pts[:, 2].mean()),
                          "ancho_x_mm": float((pts[:, 0].max() - pts[:, 0].min()) * 1000.0),
                          "profundidad_y_mm": float((pts[:, 1].max() - pts[:, 1].min()) * 1000.0),
                          "desplazamiento_rms_mm": float(np.sqrt(np.mean(np.sum((pts - base[idx]) ** 2, axis=1))) * 1000.0) if base is not None else 0.0,
                          "desplazamiento_max_mm": float(np.linalg.norm(pts - base[idx], axis=1).max() * 1000.0) if base is not None else 0.0}
        return m

    # Render: mismas cámaras/luz/registro que la pose afinada, sin recalibrar por candidato.
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8")); cam = bpy.data.objects["Camara"]
    lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_l = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True; scene.render.use_compositing = False
    records = []
    base_geom = None
    base_coords = None
    for tag, delta, description in CANDIDATES:
        for n, basev in current.items():
            kb[n].value = float(basev + delta.get(n, 0.0))
        bpy.context.view_layer.update()
        c = coords(full=True)
        gm = metrics(c, base_coords)
        if tag == "base_v01":
            base_geom = gm; base_coords = c.copy()
        # Deltas en mm respecto a la pose base, separados por regla.
        d = {}
        for zname in zones:
            d[zname] = {"ancho_x_mm": gm[zname]["ancho_x_mm"] - base_geom[zname]["ancho_x_mm"],
                        "profundidad_y_mm": gm[zname]["profundidad_y_mm"] - base_geom[zname]["profundidad_y_mm"],
                        "ymax_mm": (gm[zname]["ymax"] - base_geom[zname]["ymax"]) * 1000.0,
                        "ymin_mm": (gm[zname]["ymin"] - base_geom[zname]["ymin"]) * 1000.0,
                        "mean_x_mm": (gm[zname]["mean_x_m"] - base_geom[zname]["mean_x_m"]) * 1000.0,
                        "mean_y_mm": (gm[zname]["mean_y_m"] - base_geom[zname]["mean_y_m"]) * 1000.0,
                        "mean_z_mm": (gm[zname]["mean_z_m"] - base_geom[zname]["mean_z_m"]) * 1000.0}
        files = {}
        for kind in ("front", "lateral"):
            spec = rm["cameras"][kind]; w, h = spec["resolution"]
            scene.render.resolution_x, scene.render.resolution_y = w, h
            cam.data.type = "ORTHO"; cam.data.ortho_scale = spec["ortho_scale_m"]; cam.location = Vector(spec["camera_location_m"])
            cam.rotation_euler = (Vector(spec["target_m"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
            th = 0.0 if kind == "front" else -math.pi / 2.0; cc, ss = math.cos(th), math.sin(th)
            for o in lights:
                lx, ly, lz = orig_l[o.name][0]; o.location = (lx * cc - ly * ss, lx * ss + ly * cc, lz)
                rr = orig_l[o.name][1]; o.rotation_euler = (rr.x, rr.y, rr.z + th)
            fp = priv / f"{tag}_{kind}.png"; scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp), "bytes": fp.stat().st_size}
            print("FORMA_RENDER", tag, kind, fp.stat().st_size, flush=True)
        records.append({"id": tag, "descripcion": description, "deltas_solicitados": delta,
                        "valores_finales": {n: float(kb[n].value) for n in BASE}, "geometria": gm,
                        "deltas_mm_vs_base": d, "renders": files})
    for n, v in current.items():
        kb[n].value = v
    bpy.context.view_layer.update()
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("POSE_O_ESTADO_CAMBIARON")
    outm = {"schema": "trazo.t3.campana_forma_tren_inferior/1",
            "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "CAMPANA_FORMA_EJECUTADA_EVALUACION_PENDIENTE_NO_APLICADA",
            "pose_input": str(POSE.relative_to(ROOT)).replace("\\", "/"), "pose_input_sha256": src0,
            "pose_input_unchanged": sha(src) == src0, "state_sha256": sha(STATE), "state_unchanged": sha(STATE) == state0,
            "controles_delta": BASE, "valores_base_leidos": current, "zonas_proxy": {k: int(v.sum()) for k, v in zones.items()},
            "candidatos": records,
            "masks_restauradas": all(bool(m.show_viewport) == mask_state[m.name] for m in masks),
            "limites": ["Proxies geométricos por bandas de reposo, no medidas antropométricas ni R1–R6 validados.",
                        "Sólo se cambian shape keys de glúteo/muslo/pantorrilla; cintura, cadera, pecho, pose y cámara fijos.",
                        "Renderiza sobre pose afinada v03; no aplica, no guarda blend modificado, no exporta."],
            "script_sha256": sha(__file__)}
    gp = out / "CAMPANA_FORMA_GEOMETRIA.json"; gp.write_text(json.dumps(outm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FORMA_GEOMETRIA_OK", sha(gp), "candidates", len(records), flush=True)


if __name__ == "__main__":
    main()
