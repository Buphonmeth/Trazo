"""Crea en copia nueva una clave local de relleno medial de muslo/pierna y la ensaya.

Lee v02 sellado sin modificarlo. La nueva clave sólo mueve hacia la línea media
vértices de la cara interior de las piernas; no altera topología, otras claves,
pose, cámara, ni el estado/aplicación.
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
SRC = ROOT / "build/campana_forma_tren_inferior_v02/t3_pose_afinada_forma_tren_v02.blend"
SRC_SHA = "39f8c9355e11cf7c5e6e4e3e66146c6d343c08398439fe48e246936b71c8a218"
OUT = ROOT / "build/relleno_medial_muslo_v01"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
KEY = "trazo_muslo_medial_relleno_v1"
VALUES = [0.0, 0.5, 1.0, 1.5, 2.0]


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
    if src.resolve() != SRC.resolve() or src0 != SRC_SHA:
        raise SystemExit("SRC_INESPERADO:" + src0)
    obj = bpy.data.objects["Mujer_Base_MPFB"]; arm = obj.modifiers["Armature"].object
    kb = obj.data.shape_keys.key_blocks; scene = bpy.context.scene
    if arm.name != "TrazoRigLimpio_v03" or len(kb) != 90 or KEY in kb:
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

    # Geometría actual de reposo (todos los morphs actuales, sin armadura).
    rest = coords("rest")
    arm.data.pose_position = "POSE"; bpy.context.view_layer.update()
    if len(rest) != 19158 or rest.shape != (19158, 3):
        raise SystemExit("VERTICES_INESPERADOS")
    gnames = [vg.name for vg in obj.vertex_groups]
    leg_group_set = {n for n in gnames if "upperleg" in n.lower() or "lowerleg" in n.lower()}
    leg_w = np.zeros(len(rest), dtype=float)
    for v in obj.data.vertices:
        leg_w[v.index] = sum(g.weight for g in v.groups if gnames[g.group] in leg_group_set)
    x, y, z = rest[:, 0], rest[:, 1], rest[:, 2]
    selected = (leg_w > 0.05) & (np.abs(x) > 0.0005) & (z > 0.08) & (z < 0.88)
    # Borde medial de cada pierna en bandas de 20mm de altura.
    dz = 0.02
    zbin = np.floor(z / dz).astype(int)
    x_inner_L, x_inner_R = {}, {}
    for b in np.unique(zbin[selected]):
        m = selected & (zbin == b)
        ls = m & (x > 0); rs = m & (x < 0)
        if ls.any(): x_inner_L[int(b)] = float(x[ls].min())
        if rs.any(): x_inner_R[int(b)] = float(x[rs].max())
    # Interpolación a bins faltantes usando centros vecinos.
    def interp_map(d):
        ks = np.array(sorted(d), dtype=float); vs = np.array([d[int(k)] for k in ks], dtype=float)
        return ks, vs
    kL, vL = interp_map(x_inner_L); kR, vR = interp_map(x_inner_R)
    delta = np.zeros((len(rest), 3), dtype=float)
    width = 0.070
    amp_unit = 0.012  # 12mm en la cresta para valor1; el recorte evita cruzar el plano medio
    z_env = smoothstep((z - 0.08) / 0.04) * smoothstep((0.88 - z) / 0.04)
    for i in np.flatnonzero(selected):
        if x[i] > 0:
            xi = float(np.interp(zbin[i], kL, vL))
            d = max(0.0, x[i] - xi)
            fall = 1.0 - float(smoothstep(d / width))
            desired = amp_unit * fall * z_env[i]
            allow = max(0.0, x[i] - 0.001)
            step = min(desired, allow * 0.5)
            delta[i, 0] = -step
        else:
            xi = float(np.interp(zbin[i], kR, vR))
            d = max(0.0, xi - x[i])
            fall = 1.0 - float(smoothstep(d / width))
            desired = amp_unit * fall * z_env[i]
            allow = max(0.0, (-x[i]) - 0.001)
            step = min(desired, allow * 0.5)
            delta[i, 0] = step
    nz = np.where(np.linalg.norm(delta, axis=1) > 1e-8)[0]
    basis = np.array([list(d.co) for d in kb["Basis"].data], dtype=float)
    key = obj.shape_key_add(name=KEY, from_mix=False)
    key.relative_key = kb["Basis"]; key.slider_min = 0.0; key.slider_max = 2.0; key.value = 0.0
    for i in nz:
        key.data[i].co = Vector(basis[i] + delta[i])
    for i in np.setdiff1d(np.arange(len(rest)), nz):
        key.data[i].co = Vector(basis[i])
    obj.data.update(); bpy.context.view_layer.update()
    dn = np.linalg.norm(delta, axis=1) * 1000.0
    # No cruce en reposo al máximo valor probado.
    key.value = 2.0; bpy.context.view_layer.update()
    rest2 = coords("rest")
    selL = selected & (x > 0); selR = selected & (x < 0)
    rest_min_L = float(rest2[selL, 0].min()); rest_max_R = float(rest2[selR, 0].max())
    arm.data.pose_position = "POSE"; key.value = 0.0; bpy.context.view_layer.update()
    meta = {"key": KEY, "shape_keys_total": len(kb), "relative_key": key.relative_key.name,
            "slider_range": [float(key.slider_min), float(key.slider_max)], "valor_inicial": 0.0,
            "affected_vertices": int(len(nz)), "affected_left_x_positive": int((nz[rest[nz, 0] > 0]).size),
            "affected_right_x_negative": int((nz[rest[nz, 0] < 0]).size),
            "delta_unit_max_mm": round(float(dn.max()), 4), "delta_unit_mean_mm": round(float(dn[nz].mean()), 4),
            "sum_delta_x_mm": round(float(delta[:, 0].sum() * 1000.0), 5),
            "rest_after_value2_min_x_positive": round(rest_min_L, 5), "rest_after_value2_max_x_negative": round(rest_max_R, 5),
            "no_cruce_plano_medio_en_reposo_valor2": bool(rest_min_L > 0.0 and rest_max_R < 0.0),
            "amplitude_design_m": amp_unit, "falloff_width_m": width}
    if not meta["no_cruce_plano_medio_en_reposo_valor2"] or len(nz) <= 0:
        raise SystemExit("CAMPO_MEDIAL_INVALIDO:" + repr(meta))
    # Copia con clave nueva a valor0; es plantilla experimental en build.
    key.value = 0.0; bpy.context.view_layer.update()
    cand = out / "t3_pose_v02_relleno_medial_v01.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(cand), copy=True)
    cand_sha = sha(cand)
    # Render de pocos valores acotados.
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
            fp = priv / f"medial_v{val:.1f}_{kind}.png"; scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(fp), "bytes": fp.stat().st_size}
        trials.append({"valor": val, "desplazamiento_max_teorico_mm": round(float(dn.max()) * val if val <= 2.0 else float(dn.max()) * val, 4),
                       "renders": files})
        print("MEDIAL_TRIAL", val, files["front"]["sha256"], files["lateral"]["sha256"], flush=True)
    key.value = 0.0; bpy.context.view_layer.update()
    if sha(src) != src0 or sha(STATE) != state0 or arm.name != "TrazoRigLimpio_v03":
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    manifest = {"schema": "trazo.t3.relleno_medial_muslo_v01/1",
                "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "status": "CLAVE_MEDIAL_EXPERIMENTAL_EN_BUILD_ENSAYO_NO_APROBADO",
                "source_blend": str(SRC.relative_to(ROOT)).replace("\\", "/"), "source_sha256": src0,
                "source_unchanged": sha(src) == src0, "state_unchanged": sha(STATE) == state0,
                "campo": meta, "pruebas": trials, "candidate_template": {"file": str(cand.relative_to(ROOT)).replace("\\", "/"), "sha256": cand_sha, "valor": 0.0},
                "limites": ["Clave nueva sólo en copia build; no añadida al editor/app, no aplicada al candidato.",
                            "Es un relleno artificial local para revisar el hueco interior; no es anatomía validada ni R1–R6/R7.",
                            "Se probarán visualmente los valores; no se elige por IoU solo."],
                "script_sha256": sha(__file__)}
    mp = out / "RELLENO_MEDIAL_V01.json"; mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RELLENO_MEDIAL_OK", sha(mp), "candidate", cand_sha, "nz", len(nz), "maxunit", dn.max(), flush=True)


if __name__ == "__main__":
    main()
