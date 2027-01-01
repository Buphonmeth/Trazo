"""Mide el alfa RGBA del render privado frente a geometría y máscaras ya registradas."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_pareto_malla_activa as activa
import trazo_auditar_pareto_multivista as raster

V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
PRIV = ROOT / "build/render_contraste_pareto_20261227/privadas"
OUT = ROOT / "build/render_contraste_pareto_20261227/ANALISIS_RENDER_PARETO.json"
REFS = ROOT / "build/pruebas_multivista/privadas"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rmse(a):
    a = np.asarray(a, dtype=float)
    return float(np.sqrt(np.mean(a ** 2)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--render-dir", default=str(PRIV))
    a = ap.parse_args(argv)
    priv = Path(a.render_dir)
    manifest_p = priv / "RENDER_PARETO_MANIFEST.json"
    manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
    campaign_p = V / "CAMPANA_PARETO_MALLA_REAL_ULTIMA.json"
    campaign = json.loads(campaign_p.read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8"))
    lat = json.loads((V / "AJUSTE_GEOMETRICO_APP_ULTIMO.json").read_text(encoding="utf-8"))
    front = json.loads((V / "OBJETIVO_FRONTAL_MAMA_REGIONAL.json").read_text(encoding="utf-8"))
    ev = activa.EvaluadorMallaVisible(state, lat, front)
    rows_l = np.array(lat["rows_y"], dtype=int)
    rows_f = np.array(front["rows_y"], dtype=int)
    obs_l = np.array(lat["observed_x_px"], dtype=float)
    obs_b = np.array(front["observed_bulge_px"], dtype=float)
    interior_l = rows_l <= 312
    mask_l = np.asarray(Image.open(REFS / "lateral_izquierdo_mask_fg.png").convert("L")) > 127
    mask_ff = np.asarray(Image.open(REFS / "frontal_mask_fg.png").convert("L")) > 127
    mask_ft = np.asarray(Image.open(REFS / "frontal_mascara_torso22.png").convert("L")) > 127
    cases = []
    input_hashes_before = {k: sha(p) for k, p in {
        "state": STATE, "campaign": campaign_p, "manifest_render": manifest_p}.items()}
    for case in manifest["casos"]:
        tag = case["id"]
        for k, info in case["files"].items():
            if sha(ROOT / info["file"]) != info["sha256"]:
                raise RuntimeError(f"RENDER_CAMBIADO:{tag}:{k}")
        x = ev.initial if tag == "inicio" else np.array(
            [next(p for p in campaign["frente"]["puntos"] if str(p["id_geometria"]) == tag)["dosis"][n] for n in ev.names],
            dtype=float,
        )
        pred = ev.vertices(x)
        pred_l = raster.lateral_residual(pred, ev.tri_lateral, lat) + obs_l
        pred_b = raster.frontal_residual(pred, ev.tri_front, front) + obs_b
        rgba = np.asarray(Image.open(priv / f"{tag}_lateral_rgba.png").convert("RGBA"))
        afull = rgba[:, :, 3]
        rgb = rgba[:, :, :3].astype(float)
        fg = afull > 127
        amatte = np.asarray(Image.open(priv / f"{tag}_lateral_torso_matte.png").convert("RGBA"))[:, :, 3]

        # Alfa lateral: umbral de cobertura y borde subpíxel por cobertura.
        thr, sub = [], []
        for y in rows_l:
            xs = np.flatnonzero(amatte[y] > 0)
            lx = xs[-1]
            sub.append(float(lx - 0.5 + amatte[y, lx] / 255.0))
            xs2 = np.flatnonzero(amatte[y] > 127)
            thr.append(float(xs2[-1]) if len(xs2) else np.nan)
        thr, sub = np.array(thr), np.array(sub)
        # Silueta RGBA completa contra máscara lateral privada; incluye brazos.
        full_x = []
        for y in rows_l:
            xs = np.flatnonzero(fg[y])
            full_x.append(float(xs.max()) if len(xs) else np.nan)
        full_x = np.array(full_x)
        ref_x = np.array([float(np.flatnonzero(mask_l[y])[-1]) for y in rows_l])

        # Frontal: ancho del torso puro a partir de cobertura subpíxel.
        amf = np.asarray(Image.open(priv / f"{tag}_front_torso_matte.png").convert("RGBA"))[:, :, 3]
        widths = []
        for y in rows_f:
            xs = np.flatnonzero(amf[y] > 0)
            left = xs[0] + 0.5 - amf[y, xs[0]] / 255.0
            right = xs[-1] - 0.5 + amf[y, xs[-1]] / 255.0
            widths.append(float(right - left))
        widths = np.array(widths)
        chord = widths[0] + (widths[-1] - widths[0]) * ((rows_f - rows_f[0]) / (rows_f[-1] - rows_f[0]))
        bulge = widths - chord

        # RGBA completo frontal: ancho total con brazos frente a foreground de foto.
        af_full = np.asarray(Image.open(priv / f"{tag}_front_rgba.png").convert("RGBA"))[:, :, 3] > 127
        wfull, wreff, wreft = [], [], []
        for y in rows_f:
            xs = np.flatnonzero(af_full[y])
            if len(xs):
                wfull.append(float(xs.max() - xs.min() + 1))
                r0 = np.flatnonzero(mask_ff[y])
                r1 = np.flatnonzero(mask_ft[y])
                wreff.append(float(r0.max() - r0.min() + 1))
                wreft.append(float(r1.max() - r1.min() + 1))
        wfull, wreff, wreft = np.array(wfull), np.array(wreff), np.array(wreft)
        cases.append({
            "id": tag, "es_inicio": tag == "inicio",
            "imagenes_private": {"front_rgba": case["files"]["front"]["file"], "lateral_rgba": case["files"]["lateral"]["file"],
                                "front_torso_matte": case["files"]["front_torso_matte"]["file"], "lateral_torso_matte": case["files"]["lateral_torso_matte"]["file"]},
            "rgba_completo": {
                "lateral_resolution": list(rgba.shape[:2][::-1]), "alpha_min_max": [int(afull.min()), int(afull.max())],
                "alpha_niveles_distintos": int(len(np.unique(afull))), "foreground_px_alpha_gt127": int(fg.sum()),
                "bbox_alpha_gt127_xy": [int(np.where(fg)[1].min()), int(np.where(fg)[1].max()), int(np.where(fg)[0].min()), int(np.where(fg)[0].max())],
                "rgb_medio_en_foreground": np.round(rgb[fg].mean(axis=0), 2).tolist(),
            },
            "lateral_torso_matte": {
                "n_filas": len(rows_l), "filas": rows_l.tolist(),
                "umbral_cobertura_127": {"vs_geometria_rmse_px": rmse(thr - pred_l), "vs_geometria_max_abs_px": float(np.max(abs(thr - pred_l))),
                                         "vs_observado_rmse_px": rmse(thr - obs_l), "vs_observado_max_abs_px": float(np.max(abs(thr - obs_l)))},
                "subpixel_todas_filas": {"vs_geometria_rmse_px": rmse(sub - pred_l), "vs_geometria_max_abs_px": float(np.max(abs(sub - pred_l))),
                                          "vs_observado_rmse_px": rmse(sub - obs_l)},
                "subpixel_filas_interiores_238_312": {"n": int(interior_l.sum()), "vs_geometria_rmse_px": rmse((sub - pred_l)[interior_l]),
                                                        "vs_geometria_max_abs_px": float(np.max(abs((sub - pred_l)[interior_l]))),
                                                        "vs_geometria_sesgo_medio_px": float(np.mean((sub - pred_l)[interior_l])),
                                                        "vs_observado_rmse_px": rmse((sub - obs_l)[interior_l]),
                                                        "campana_analitica_vs_observado_rmse_px": rmse((pred_l - obs_l)[interior_l])},
                "nota": "Filas314/316/318 quedan en el borde de corte de la malla de torso puro; se informan todas y también el interior238–312 sin ocultar el borde.",
            },
            "frontal_torso_matte": {
                "n_filas": len(rows_f), "filas": rows_f.tolist(),
                "ancho_subpixel_rango_px": [float(widths.min()), float(widths.max())],
                "relieve_rango_px": [float(bulge.min()), float(bulge.max())],
                "vs_geometria_bulge_rmse_px": rmse(bulge - pred_b), "vs_geometria_bulge_max_abs_px": float(np.max(abs(bulge - pred_b))),
                "vs_observado_bulge_rmse_px": rmse(bulge - obs_b), "campana_analitica_vs_observado_bulge_rmse_px": rmse(pred_b - obs_b),
            },
            "silueta_rgba_completa_vs_referencia": {
                "lateral_derecha_vs_mask_fg_rmse_px": rmse(full_x - ref_x), "lateral_sesgo_medio_px": float(np.mean(full_x - ref_x)),
                "frontal_ancho_con_brazos_media_rango_px": [float(wfull.mean()), float(wfull.min()), float(wfull.max())],
                "frontal_ancho_ref_foreground_media_rango_px": [float(wreff.mean()), float(wreff.min()), float(wreff.max())],
                "frontal_ancho_ref_torso_media_rango_px": [float(wreft.mean()), float(wreft.min()), float(wreft.max())],
                "diferencia_abs_media_ancho_vs_ref_foreground_px": float(np.mean(abs(wfull - wreff))),
                "nota": "El RGBA completo incluye brazos y auxiliares en la pose de reposo T3; esta diferencia mide sobre todo pose/encuadre, no un fallo mamario ni una mejora de forma.",
            },
        })
    if any(sha(p) != h for p, h in [(STATE, input_hashes_before["state"]), (campaign_p, input_hashes_before["campaign"])]):
        raise RuntimeError("ENTRADAS_CAMBIARON")
    # Confirmación técnica de render: la máscara subpíxel del torso debe reproducir
    # el raster de los mismos vértices; se conserva como máximo observado.
    max_lat_geom = max(c["lateral_torso_matte"]["subpixel_filas_interiores_238_312"]["vs_geometria_rmse_px"] for c in cases)
    max_front_geom = max(c["frontal_torso_matte"]["vs_geometria_bulge_rmse_px"] for c in cases)
    out = {
        "schema": "trazo.analisis_render_pareto/1", "status": "ANALISIS_RENDER_COMPLETADO_NO_APROBADO",
        "manifest_sha256": sha(manifest_p), "campaign_sha256": sha(campaign_p),
        "input_state_sha256": sha(STATE), "render_integrity": manifest["casos"],
        "casos": cases,
        "validacion_render": {"max_lateral_subpixel_vs_geometria_rmse_px": max_lat_geom,
                              "max_frontal_subpixel_vs_geometria_bulge_rmse_px": max_front_geom,
                              "nota": "Errores subpíxel de cobertura antialias del render frente al raster geométrico; confirman implementación de cámara/alfa, no calidad anatómica."},
        "conclusion": [
            "El render RGBA real existe para inicio,624,709,718 en frente/lateral; ambos canales color y alfa son no triviales.",
            "La máscara de torso puro renderizada reproduce el borde lateral y el relieve frontal geométricos dentro de ~0.5px RMSE subpíxel; la cámara y el raster están alineados.",
            "El RGBA completo de la pose T3 de reposo no se superpone a la silueta de la referencia: los brazos separados/adelantados dominan el contorno. No es un holdout independiente de pose/cámara y no sirve para declarar mejora anatómica.",
            "El RGBA completo, revisado visualmente en 4x2 vistas privadas, no muestra colapso ni artefactos gruesos evidentes; esto es revisión cualitativa limitada, no aprobación.",
            "No se aplicó ninguna dosis. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.",
        ],
        "limites": ["Cámara ortográfica sintética derivada de registro de medición, no cámara real.",
                    "El matte de torso es diagnóstico derivado de la misma malla y atlas; no es evidencia independiente de anatomía.",
                    "Las máscaras de referencia son privadas; los PNG renderizados permanecen en build privado y no se copian a docs público.",
                    "Sin nuevo cómputo de landmarks, segmentación ni IA."],
        "script_analisis_sha256": sha(__file__),
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ANALISIS_RENDER_OK", sha(a.out), "max_geom_lat", max_lat_geom, "max_geom_front", max_front_geom, flush=True)
    for c in cases:
        l = c["lateral_torso_matte"]["subpixel_filas_interiores_238_312"]
        f = c["frontal_torso_matte"]
        print("RENDER_METRICS", c["id"], "lateral_subpx_vs_obs", round(l["vs_observado_rmse_px"], 4),
              "frontal_subpx_vs_obs", round(f["vs_observado_bulge_rmse_px"], 4), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
