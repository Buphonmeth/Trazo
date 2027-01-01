"""Crea y ensaya una clave local suave de plenitud lateral mamaria en copia build.

Lee la base experimental v1.0 sin guardarla. Empuja en ±X sólo la región torso
( atlas T3 ) en la banda vertical del pecho, con peso C1 y difusión sobre aristas
torso-torso. No toca otras claves, pose, cámara, estado ni app.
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
SRC = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend"
SRC_SHA = "d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198"
OUT = ROOT / "build/mama_plenitud_lateral_v01"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
ATLAS = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos/ATLAS_REGIONES_T3.npz"
TRIS = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos/T3_GEOMETRIA_MAMAS_NATIVE.npz"
KEY = "trazo_mama_plenitud_lateral_v1"
VALUES = [0.0, 0.25, 0.5, 0.75, 1.0]
AMP = 0.0225        # 22.5 mm en la cresta nominal; se contrasta con el déficit medido
CENTER = 1.222      # m, centro vertical de la campana del pecho
SIGMA = 0.039       # m
Z_LO, Z_HI, Z_W = 1.150, 1.295, 0.035
X_LO, X_RANGE = 0.055, 0.055
Y_ZERO, Y_RANGE = 0.060, 0.100
DIFFUSION = 10


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--expected-src-sha", default=SRC_SHA)
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    out = Path(a.out_dir); priv = out / "privadas"; priv.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != a.expected_src_sha or src.resolve() != SRC.resolve():
        raise SystemExit("SRC_INESPERADO:" + src0)
    obj = bpy.data.objects["Mujer_Base_MPFB"]; arm = obj.modifiers["Armature"].object
    kb = obj.data.shape_keys.key_blocks; scene = bpy.context.scene
    if arm.name != "TrazoRigLimpio_v03" or len(kb) != 91 or KEY in kb:
        raise SystemExit("ESTADO_BASE_INESPERADO")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    mask_state = {m.name: bool(m.show_viewport) for m in masks}
    pose_state = arm.data.pose_position

    def coords(purpose="pose"):
        arm.data.pose_position = "REST" if purpose == "rest" else "POSE"
        for m in masks:
            m.show_viewport = False
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        eo = obj.evaluated_get(dg); me = eo.to_mesh()
        arr = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", arr); eo.to_mesh_clear()
        for m in masks:
            m.show_viewport = mask_state[m.name]
        bpy.context.view_layer.update()
        return arr.reshape(-1, 3).astype(float)

    rest = coords("rest")
    arm.data.pose_position = "POSE"; bpy.context.view_layer.update()
    if len(rest) != 19158 or rest.shape != (19158, 3):
        raise SystemExit("VERTICES_INESPERADOS")
    x, y, z = rest[:, 0], rest[:, 1], rest[:, 2]
    atlas = np.load(ATLAS, allow_pickle=False)
    region = atlas["vertex_region"]
    torso = region == 1
    if len(region) != len(rest) or int(torso.sum()) != 3844:
        raise SystemExit("ATLAS_INESPERADO")
    tri = np.load(TRIS, allow_pickle=False)["triangles_vertex_indices"].astype(np.int32)
    if tri.max() >= len(rest) or len(tri) < 1000:
        raise SystemExit("TRIANGULOS_INESPERADOS")
    edges = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    # Difusión sólo dentro de la región torso: no propaga a brazos.
    e_torso = torso[edges[:, 0]] & torso[edges[:, 1]]
    edges_t = edges[e_torso]
    degree = np.bincount(edges_t.ravel(), minlength=len(rest)).astype(float)
    gauss = np.exp(-0.5 * ((z - CENTER) / SIGMA) ** 2)
    z_window = smoothstep((z - Z_LO) / Z_W) * smoothstep((Z_HI - z) / Z_W)
    x_env = smoothstep((np.abs(x) - X_LO) / X_RANGE)
    y_env = smoothstep((Y_ZERO - y) / Y_RANGE)
    weight = torso.astype(float) * gauss * z_window * x_env * y_env
    delta = np.zeros_like(rest)
    delta[:, 0] = np.sign(x) * AMP * weight
    for _ in range(DIFFUSION):
        acc = np.zeros_like(delta)
        np.add.at(acc, edges_t[:, 0], delta[edges_t[:, 1]])
        np.add.at(acc, edges_t[:, 1], delta[edges_t[:, 0]])
        avg = acc / np.maximum(degree[:, None], 1.0)
        delta = 0.5 * delta + 0.5 * avg
    delta *= x_env[:, None]
    # Seguridad de no-cruce y simetría física.
    bad = (x > 0) & (x + delta[:, 0] <= 0) | (x < 0) & (x + delta[:, 0] >= 0)
    if bad.any():
        raise SystemExit("CRUCE_PLANO_MEDIO")
    dn = np.linalg.norm(delta, axis=1) * 1000.0
    nz = np.where(dn > 0.001)[0]
    if not len(nz):
        raise SystemExit("CAMPO_VACIO")
    basis = np.array([list(d.co) for d in kb["Basis"].data], dtype=float)
    key = obj.shape_key_add(name=KEY, from_mix=False)
    key.relative_key = kb["Basis"]; key.slider_min = 0.0; key.slider_max = 1.0; key.value = 0.0
    allidx = np.arange(len(rest))
    for i in allidx:
        key.data[i].co = Vector(basis[i] + delta[i])
    obj.data.update(); bpy.context.view_layer.update()
    # Comprobar que a valor1 la geometría de reposo es la base + delta.
    key.value = 1.0; bpy.context.view_layer.update()
    rest2 = coords("rest")
    err = np.linalg.norm((rest2 - (rest + delta)), axis=1) * 1000.0
    if float(err.max()) > 0.01:
        raise SystemExit("NO_SUMA_LINEAL:" + str(float(err.max())))
    xmin_after = float(rest2[torso & (x > 0), 0].min()); xmax_after = float(rest2[torso & (x < 0), 0].max())
    key.value = 0.0; arm.data.pose_position = "POSE"; bpy.context.view_layer.update()
    meta = {"key": KEY, "shape_keys_total": len(kb), "relative_key": key.relative_key.name,
            "slider_range": [float(key.slider_min), float(key.slider_max)], "valor_inicial": 0.0,
            "affected_vertices_gt_0p001mm": int(len(nz)),
            "affected_left": int((x[nz] > 0).sum()), "affected_right": int((x[nz] < 0).sum()),
            "delta_unit_max_mm": round(float(dn.max()), 4), "delta_unit_mean_mm": round(float(dn[nz].mean()), 4),
            "sum_delta_x_mm": round(float(delta[:, 0].sum() * 1000.0), 5),
            "solo_direccion_x": True, "region": "torso (atlas T3, region1)",
            "amplitud_nominal_m": AMP, "centro_z_m": CENTER, "sigma_z_m": SIGMA,
            "ventana_z_m": [Z_LO, Z_HI, Z_W], "x_env_inicio_y_ancho_m": [X_LO, X_RANGE],
            "y_env_cero_y_ancho_m": [Y_ZERO, Y_RANGE], "difusion_iteraciones": DIFFUSION,
            "difusion_lambda": 0.5, "aristas_torso": int(len(edges_t)),
            "error_suma_lineal_max_mm": round(float(err.max()), 5),
            "min_x_positivo_tras_valor1_m": round(xmin_after, 6), "max_x_negativo_tras_valor1_m": round(xmax_after, 6),
            "no_cruce_plano_medio": bool(xmin_after > 0 and xmax_after < 0),
            "weight_max": round(float(weight.max()), 5)}
    key.value = 0.0; bpy.context.view_layer.update()
    cand = out / "t3_pose_v1_mama_plenitud_lateral_v01.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(cand), copy=True); cand_sha = sha(cand)
    # Render de la escalera acotada.
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8")); cam = bpy.data.objects["Camara"]
    lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_l = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True; scene.render.use_compositing = False
    trials = []
    for val in VALUES:
        key.value = val; bpy.context.view_layer.update()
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
            fp = priv / f"plenitud_v{val:.2f}_{kind}.png"; scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp), "bytes": fp.stat().st_size}
        trials.append({"valor": val, "desplazamiento_max_teorico_mm": round(float(dn.max()) * val, 4), "renders": files})
        print("PLENITUD_TRIAL", val, files["front"]["sha256"], files["lateral"]["sha256"], flush=True)
    key.value = 0.0; bpy.context.view_layer.update()
    if sha(src) != src0 or sha(STATE) != state0 or arm.name != "TrazoRigLimpio_v03":
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    manifest = {"schema": "trazo.t3.mama_plenitud_lateral_v01/1",
                "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "status": "CLAVE_LOCAL_MAMA_EXPERIMENTAL_EN_BUILD_ENSAYO_NO_APROBADO",
                "source_blend": str(SRC.relative_to(ROOT)).replace("\\", "/"), "source_sha256": src0,
                "source_unchanged": sha(src) == src0, "state_unchanged": sha(STATE) == state0,
                "campo": meta, "pruebas": trials,
                "candidate_template": {"file": str(cand.relative_to(ROOT)).replace("\\", "/"), "sha256": cand_sha, "valor": 0.0},
                "limites": ["Clave nueva sólo en copia build; no añadida al editor/app, no aplicada al candidato.",
                            "Campo geométrico experimental de plenitud lateral mamaria; no es anatomía validada ni R1–R6/R7.",
                            "Sólo mueve X en la región torso; el perfil lateral puro (Y,Z) no cambia por construcción. Revisión visual pendiente."],
                "script_sha256": sha(__file__)}
    mp = out / "MAMA_PLENITUD_LATERAL_V01.json"; mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("MAMA_PLENITUD_LATERAL_OK", sha(mp), "candidate", cand_sha, "nz", len(nz), "maxunit", dn.max(), flush=True)


if __name__ == "__main__":
    main()
