"""Materializa copias experimentales de puntos del frente mamario poseado y las renderiza.

Cada copia fija los 10 controles mamarios del punto elegido sobre la base poseada
experimental v1.0. Sólo escribe en build; no toca el estado ni el candidato aplicado.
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
CAMPAIGN = ROOT / "build/campana_mama_poseada/CAMPANA_PARETO_MAMA_POSEADA.json"
OUTDIR = ROOT / "build/campana_mama_poseada/candidatos"
PRIV = OUTDIR / "privadas"
GEOM_OUT = OUTDIR / "GEOMETRIA_CANDIDATOS_MAMA.json"
RENDER_MANIFEST = ROOT / "build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json"
ORIG_GEOM = ROOT / "build/campana_forma_tren_inferior/CAMPANA_FORMA_GEOMETRIA.json"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
NAMES = [
    "measure-bust-circ-incr", "breast-point-decr", "breast-volume-vert-down",
    "breast-trans-down", "breast-dist-decr", "trazo_breast_scale_v1",
    "trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1",
    "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1",
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="697,696,587")
    ap.add_argument("--out-dir", default=str(OUTDIR))
    ap.add_argument("--expected-blend-sha", default=SRC_SHA)
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(raw)
    out = Path(a.out_dir); priv = out / "privadas"; priv.mkdir(parents=True, exist_ok=True)
    src = Path(bpy.data.filepath).resolve(); src0 = sha(src); state0 = sha(STATE)
    if src0 != a.expected_blend_sha:
        raise SystemExit("BLEND_SHA_INESPERADO:" + src0)
    scene = bpy.context.scene; obj = bpy.data.objects["Mujer_Base_MPFB"]
    arm = obj.modifiers["Armature"].object; kb = obj.data.shape_keys.key_blocks
    if arm.name != "TrazoRigLimpio_v03" or len(kb) != 91:
        raise SystemExit("ESTRUCTURA_INESPERADA")
    masks = [m for m in obj.modifiers if m.type == "MASK"]
    mask_state = {m.name: bool(m.show_viewport) for m in masks}
    campaign = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
    base_doses = {n: float(campaign["controles"]["inicio_medido_blender"][n]) for n in NAMES}
    current = {n: float(kb[n].value) for n in NAMES}
    # La base del blend y la campaña deben coincidir.
    for n in NAMES:
        if abs(current[n] - base_doses[n]) > 1e-6:
            raise SystemExit(f"DOSIS_BASE_NO_COINCIDE:{n}:{current[n]}:{base_doses[n]}")
    points = {str(p["id_geometria"]): p for p in campaign["frente"]["puntos"]}
    ids = [x.strip() for x in a.ids.split(",") if x.strip()]
    for i in ids:
        if i not in points:
            raise SystemExit("ID_FUERA_DEL_FRENTE:" + i)
    pose_before = {pb.name: [float(x) for row in pb.matrix_basis for x in row] for pb in arm.pose.bones}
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
    g0_all = json.loads(ORIG_GEOM.read_text(encoding="utf-8"))
    g0 = next(c["geometria"] for c in g0_all["candidatos"] if c["id"] == "base")

    def set_doses(d):
        for n in NAMES:
            kb[n].value = float(d[n])
        bpy.context.view_layer.update()
        for n in NAMES:
            if abs(float(kb[n].value) - float(d[n])) > 1e-6:
                raise SystemExit("DOSIS_NO_FIJADA:" + n)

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

    # 1) Guardar copias experimentales de los candidatos (antes de tocar cámara/luces).
    candidate_files = {}
    for cid in ids:
        set_doses(points[cid]["dosis"])
        p = out / f"t3_pose_v1_mama_pareto_id{cid}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(p), copy=True)
        candidate_files[cid] = {"file": str(p.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(p)}
        print("CANDIDATO_GUARDADO", cid, candidate_files[cid]["sha256"], flush=True)
        set_doses(base_doses)

    # 2) Configurar render con las cámaras registradas y luces co-rotadas.
    rm = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8")); cam = bpy.data.objects["Camara"]
    lights = [bpy.data.objects[n] for n in ("Key", "Fill", "Rim")]
    orig_l = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in lights}
    scene.camera = cam; scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True; scene.render.use_compositing = False

    records = []
    base_coords = None
    for tag in ["base"] + ids:
        d = base_doses if tag == "base" else points[tag]["dosis"]
        set_doses(d)
        # Geometría completa sin MASK (incluye helpers) con la pose activa, igual que las guardas previas.
        c = coords(full=True)
        if base_coords is None:
            base_coords = c.copy()
        gm = {}
        for zn, idx in zones.items():
            pts = c[idx]
            gm[zn] = {"n": int(idx.sum()),
                      "ancho_x_mm": float((pts[:, 0].max() - pts[:, 0].min()) * 1000.0),
                      "profundidad_y_mm": float((pts[:, 1].max() - pts[:, 1].min()) * 1000.0),
                      "mean_y_m": float(pts[:, 1].mean()),
                      "desplazamiento_max_mm": float(np.linalg.norm(pts - base_coords[idx], axis=1).max() * 1000.0)}
        dmm = np.linalg.norm((c - base_coords) * 1000.0, axis=1)
        acum = {
            "waist_width_delta_mm": gm["cintura_R4"]["ancho_x_mm"] - g0["cintura_R4"]["ancho_x_mm"],
            "waist_depth_delta_mm": gm["cintura_R4"]["profundidad_y_mm"] - g0["cintura_R4"]["profundidad_y_mm"],
            "hip_width_delta_mm": gm["cadera_R5"]["ancho_x_mm"] - g0["cadera_R5"]["ancho_x_mm"],
            "glute_mean_y_growth_mm": (gm["gluteo_post"]["mean_y_m"] - g0["gluteo_post"]["mean_y_m"]) * 1000.0,
            "thigh_max_growth_mm": max(gm["muslo_L"]["ancho_x_mm"] - g0["muslo_L"]["ancho_x_mm"],
                                        gm["muslo_L"]["profundidad_y_mm"] - g0["muslo_L"]["profundidad_y_mm"]),
            "calf_max_growth_mm": max(gm["pantorrilla_L"]["ancho_x_mm"] - g0["pantorrilla_L"]["ancho_x_mm"],
                                       gm["pantorrilla_L"]["profundidad_y_mm"] - g0["pantorrilla_L"]["profundidad_y_mm"]),
        }
        if tag == "base":
            acum["nota"] = "Base v1.0; los deltas acumulados vs pose original deben coincidir con la verificación medial."
        r4 = max(abs(acum["waist_width_delta_mm"]), abs(acum["waist_depth_delta_mm"])) <= 0.25
        hip = acum["hip_width_delta_mm"]
        r5 = hip <= 0.50 and (hip <= 0.0 or hip <= 0.25 * max(acum["glute_mean_y_growth_mm"], acum["thigh_max_growth_mm"]))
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
            print("MAMA_RENDER", tag, kind, fp.stat().st_size, flush=True)
        records.append({
            "id": tag, "dosis": {n: float(d[n]) for n in NAMES}, "geometria": gm,
            "acumulados_vs_pose_original": acum,
            "R4_pasa": bool(r4), "R5_pasa": bool(r5),
            "delta_vs_base_v1": {"max_mm": round(float(dmm.max()), 4), "rms_mm": round(float(np.sqrt(np.mean(dmm ** 2))), 4),
                                  "vertices_gt_0p001mm": int((dmm > 0.001).sum()), "vertices_gt_1mm": int((dmm > 1.0).sum())},
            "renders": files,
            "archivo_candidato": candidate_files.get(tag),
        })
    set_doses(base_doses)
    pose_after = {pb.name: [float(x) for row in pb.matrix_basis for x in row] for pb in arm.pose.bones}
    if pose_before != pose_after:
        raise SystemExit("POSE_CAMBIO")
    if sha(src) != src0 or sha(STATE) != state0:
        raise SystemExit("FUENTE_O_ESTADO_CAMBIARON")
    manifest = {
        "schema": "trazo.t3.candidatos_mama_pareto/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "CANDIDATOS_EXPERIMENTALES_BUILD_NO_APLICADOS",
        "blend_base": {"file": str(SRC.relative_to(ROOT)).replace("\\", "/"), "sha256": SRC_SHA},
        "campaign": str(CAMPAIGN.relative_to(ROOT)).replace("\\", "/"), "campaign_sha256": sha(CAMPAIGN),
        "state_sha256": state0, "state_unchanged": sha(STATE) == state0,
        "pose_sin_cambios": pose_before == pose_after,
        "ids": ids, "base_doses": base_doses, "registros": records,
        "limites": ["Copias experimentales en build; no aplicadas al candidato principal ni al editor.",
                    "Proxies geométricos por bandas de reposo, no medidas antropométricas ni R1–R6 validados.",
                    "Renders privados con cámara registrada de la pose v03; no validación estética.",
                    "T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233."],
    }
    mp = out / "GEOMETRIA_CANDIDATOS_MAMA.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("CANDIDATOS_MAMA__OK", "ids", ids, "manifest", sha(mp), flush=True)


if __name__ == "__main__":
    main()
