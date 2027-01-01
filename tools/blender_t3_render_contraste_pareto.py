"""Render RGBA real, privado y sin guardar, de inicio y propuestas del frente corregido.

Cámara ortográfica explícita derivada de las escalas de registro existentes.
Produce frente512×768 y lateral426×720 con película transparente.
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
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
CAMPAIGN = V / "CAMPANA_PARETO_MALLA_REAL_ULTIMA.json"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
OUT = ROOT / "build/render_contraste_pareto_20261227/privadas"
EXPECTED = "6246ee2c22a4e6a1115eed012bd372c03da7eeaa4f90abee2c6cb4807736d82c"
SF, YREF_F, WF, HF = 447.42254517, 305.36907145, 512, 768
SL, YREF_L, WL, HL = 611.669, 294.239, 426, 720
ZREF = 1.14


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def eval_visible(obj):
    """Vértices mundo y triángulos de la malla evaluada visible (MASK activo)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = oe.to_mesh()
    co = [tuple(oe.matrix_world @ v.co) for v in me.vertices]
    if len(me.loop_triangles) == 0:
        me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    oe.to_mesh_clear()
    return co, tri


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--campaign", default=str(CAMPAIGN))
    ap.add_argument("--ids", default="inicio,624,709,718")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--expected-blend-sha", default=EXPECTED)
    ap.add_argument("--torso-triangles", default=str(ROOT / "build/validacion_pareto_malla_real/TORSO_VISIBLE_TRIANGLES.npy"))
    a = ap.parse_args(raw)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    campaign_p = Path(a.campaign).resolve()
    campaign = json.loads(campaign_p.read_text(encoding="utf-8"))
    names = campaign["controles"]["nombres"]
    wanted = [x.strip() for x in a.ids.split(",") if x.strip()]
    by_id = {"inicio": campaign["controles"]["inicio_medido_blender"]}
    for p in campaign["frente"]["puntos"]:
        by_id[str(p["id_geometria"])] = p["dosis"]
    missing = [x for x in wanted if x not in by_id]
    if missing or "inicio" not in wanted:
        raise SystemExit("IDS_AUSENTES:" + repr(missing))
    blend = Path(bpy.data.filepath).resolve()
    blend_before = sha(blend)
    if blend_before != a.expected_blend_sha:
        raise SystemExit("BLEND_SHA_INESPERADO:" + blend_before)
    state_before = sha(STATE)
    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys is not None]
    obj = max(objs, key=lambda o: len(o.data.vertices))
    kb = obj.data.shape_keys.key_blocks
    if len(obj.data.vertices) != 19158 or len(kb) != 90 or any(n not in kb for n in names):
        raise SystemExit("ESTRUCTURA_INESPERADA")
    cam = bpy.data.objects.get("Camara")
    lights = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name in ("Key", "Fill", "Rim")]
    if cam is None or cam.type != "CAMERA" or len(lights) != 3:
        raise SystemExit("CAMARA_O_LUCES_AUSENTES")
    scene = bpy.context.scene
    orig_cam = (cam.location.copy(), cam.rotation_euler.copy(), cam.data.type, cam.data.ortho_scale)
    orig_lights = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = True
    scene.render.use_file_extension = True
    if hasattr(scene.render, "use_compositing"):
        scene.render.use_compositing = False
    if hasattr(scene.render, "use_sequencer"):
        scene.render.use_sequencer = False
    # py = H/2 - s*(z-zc); despejando z=zref+(yref-py)/s resulta
    # zc = zref + (yref-H/2)/s. El signo contrario subía la cámara y
    # desplazaba las filas de pecho hacia el cuello.
    zcf = ZREF + (YREF_F - HF / 2.0) / SF
    zcl = ZREF + (YREF_L - HL / 2.0) / SL
    # MallaT3.raw_contour devuelve u=-y (ya resta ymax); el trabajador usa
    # x_px=tx+s*u. Por tanto px=181.932-611.669*y. La cámara con derecha -Y
    # da px=W/2+s*(yc-y): igualar constantes conduce a este yc.
    ycl = (181.932 - WL / 2.0) / SL
    front = {
        "resolution": [WF, HF], "scale_px_per_m": SF,
        "camera_location_m": [0.0, -5.092, zcf], "target_m": [0.0, 0.0, zcf],
        "ortho_scale_m": HF / SF, "mapping_xy_px": "px=256+447.42254517*x; py=384-447.42254517*(z-%.12f)" % zcf,
    }
    lateral = {
        "resolution": [WL, HL], "scale_px_per_m": SL,
        "camera_location_m": [-5.092, ycl, zcl], "target_m": [0.0, ycl, zcl],
        "ortho_scale_m": HL / SL,
        "mapping_xy_px": "px=181.932-611.669*y; py=360-611.669*(z-%.12f)" % zcl,
        "y_camera_center_m": ycl,
    }

    def set_lights(kind):
        th = 0.0 if kind == "front" else -math.pi / 2.0
        c, s = math.cos(th), math.sin(th)
        for o in lights:
            lx, ly, lz = orig_lights[o.name][0]
            o.location = (lx * c - ly * s, lx * s + ly * c, lz)
            rot = orig_lights[o.name][1]
            o.rotation_euler = (rot.x, rot.y, rot.z + th)
        bpy.context.view_layer.update()

    torso_tri = np.load(a.torso_triangles, allow_pickle=False).astype(np.int32)
    if torso_tri.ndim != 2 or torso_tri.shape[1] != 3 or len(torso_tri) != 3844:
        raise SystemExit("TRIANGULOS_TORSO_INESPERADOS")
    matte_mat = bpy.data.materials.new("TrazoMatteTorsoDiagnostico")
    matte_mat.use_nodes = True
    bsdf = matte_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (0.65, 0.65, 0.65, 1.0)
    render_mesh_states = {o.name: bool(o.hide_render) for o in bpy.data.objects if o.type == "MESH"}

    def render_torso_matte(tag, kind, spec):
        co, tris = eval_visible(obj)
        if len(co) != 13380 or len(tris) != 26756:
            raise SystemExit(f"MALLA_EVAL_MATTE_INESPERADA:{tag}:{kind}:{len(co)}:{len(tris)}")
        me = bpy.data.meshes.new("TrazoTorsoMatteMesh")
        # Sólo se conservan las caras cuyo atlas es torso puro; los índices
        # corresponden a la topología visible ya validada contra Blender.
        me.from_pydata(co, [], [tuple(map(int, t)) for t in torso_tri])
        me.update()
        matte = bpy.data.objects.new("TrazoTorsoMatte", me)
        scene.collection.objects.link(matte)
        matte.data.materials.append(matte_mat)
        for o in bpy.data.objects:
            if o.type == "MESH" and o is not matte:
                o.hide_render = True
        w, h = spec["resolution"]
        scene.render.resolution_x, scene.render.resolution_y = w, h
        fp = out / f"{tag}_{kind}_torso_matte.png"
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        if not fp.exists() or fp.stat().st_size == 0:
            raise SystemExit(f"MATTE_FALTANTE:{tag}:{kind}")
        for o in bpy.data.objects:
            if o.type == "MESH" and o is not matte:
                o.hide_render = render_mesh_states[o.name]
        bpy.data.objects.remove(matte, do_unlink=True)
        bpy.data.meshes.remove(me)
        print("MATTE_TORSO_OK", tag, kind, fp.stat().st_size, flush=True)
        return {"file": str(fp.relative_to(ROOT)).replace("\\", "/"),
                "sha256": sha(fp), "bytes": fp.stat().st_size}

    cases = []
    for tag in wanted:
        doses = by_id[tag]
        for name in names:
            kb[name].value = float(doses[name])
        bpy.context.view_layer.update()
        read_err = max(abs(float(kb[name].value) - float(doses[name])) for name in names)
        files = {}
        for kind in ("front", "lateral"):
            spec = front if kind == "front" else lateral
            w, h = spec["resolution"]
            scene.render.resolution_x, scene.render.resolution_y = w, h
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = spec["ortho_scale_m"]
            cam.location = Vector(spec["camera_location_m"])
            cam.rotation_euler = (Vector(spec["target_m"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
            set_lights(kind)
            fp = out / f"{tag}_{kind}_rgba.png"
            scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            if not fp.exists() or fp.stat().st_size == 0:
                raise SystemExit(f"RENDER_FALTANTE:{tag}:{kind}")
            files[kind] = {"file": str(fp.relative_to(ROOT)).replace("\\", "/"),
                           "sha256": sha(fp), "bytes": fp.stat().st_size}
            print("RENDER_OK", tag, kind, w, h, fp.stat().st_size, flush=True)
            files[kind + "_torso_matte"] = render_torso_matte(tag, kind, spec)
        cases.append({"id": tag, "dosis": doses, "max_lectura_control": read_err, "files": files})
    # Restaurar cámara/luces en memoria: nada se guarda.
    cam.location, cam.rotation_euler, cam.data.type, cam.data.ortho_scale = orig_cam
    for o in lights:
        o.location, o.rotation_euler = orig_lights[o.name]
    bpy.context.view_layer.update()
    blend_after = sha(blend)
    state_after = sha(STATE)
    if blend_before != blend_after or state_before != state_after:
        raise SystemExit("BLEND_O_ESTADO_CAMBIARON")
    meta = {
        "schema": "trazo.render_contraste_pareto/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "RENDER_RGBA_PRIVADO_COMPLETADO_NO_APROBADO",
        "blend": str(blend.relative_to(ROOT)).replace("\\", "/"),
        "blend_sha256_antes": blend_before, "blend_sha256_despues": blend_after,
        "state_sha256_antes": state_before, "state_sha256_despues": state_after,
        "campaign": str(campaign_p.relative_to(ROOT)).replace("\\", "/"), "campaign_sha256": sha(campaign_p),
        "render": {"engine": "CYCLES", "device": "CPU", "samples": a.samples, "denoising": True,
                   "film_transparent": True, "color_mode": "RGBA", "color_depth": "8", "resolution_percentage": 100},
        "cameras": {"front": front, "lateral": lateral}, "objeto": obj.name,
        "matte_torso_diagnostico": {"triangulos": str(Path(a.torso_triangles)), "n": len(torso_tri),
                                    "nota": "Render diagnóstico derivado de la malla visible real; sólo triángulos de torso puro del atlas, sin brazos/pelo. No es el RGB completo de la propuesta ni un activo independiente."},
        "casos": cases, "no_guardado": True, "dosis_aplicadas_al_estado": False,
        "privacidad": "PNG RGB/RGBA de estudio privado; no copiar a docs público ni tratar como fotografía de persona real.",
        "limites": ["Cámara ortográfica construida desde el registro de medición, no una cámara de móvil; no valida pose/cámara real.",
                    "Alfa del render es silueta del propio activo visible; no verdad anatómica.", "Frontal incluye brazos/auxiliares, no equivale al objetivo de torso puro."],
    }
    mp = out / "RENDER_PARETO_MANIFEST.json"
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("RENDER_CONTRASTE_OK", len(cases), "casos", sha(mp), flush=True)


if __name__ == "__main__":
    main()
