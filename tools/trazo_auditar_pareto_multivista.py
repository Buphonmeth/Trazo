"""Audita el frente Pareto contra los vértices Blender reales, sin volver a medir la foto.

Lee la exportación de blender_t3_validar_pareto.py y recalcula ambas vistas de forma
independiente. Separa la geometría completa de las shape keys de la malla visible
que deja el modificador Hide helpers/MASK usada por el render.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import trazo_campana_multivista_auto as campana

V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
STATE = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
AUDIT_DIR = ROOT / "build/validacion_pareto_malla_real"
CAMPAIGN = V / "CAMPANA_PARETO_MULTIVISTA_ULTIMA.json"
NPZ = AUDIT_DIR / "VERTICES_REALES_BLENDER.npz"
MANIFEST = AUDIT_DIR / "VALIDACION_VERTICES_REALES.json"
OUT = AUDIT_DIR / "AUDITORIA_PARETO_MALLA_REAL.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lateral_residual(vertices, triangles, lateral):
    """Raster propio sobre triángulos dados; replica la definición de la campaña."""
    scale, ymax, zmax = 4000.0, 0.15, 1.42
    z = np.round(np.arange(1.04, 1.3801, 0.002), 4)
    rows = np.rint((zmax - z) * scale).astype(int)
    p = np.asarray(vertices, dtype=float)[triangles][:, :, [1, 2]]
    pts = np.empty((len(p), 3, 2), dtype=np.int32)
    pts[:, :, 0] = np.rint((ymax - p[:, :, 0]) * scale)
    pts[:, :, 1] = np.rint((zmax - p[:, :, 1]) * scale)
    img = np.zeros((1880, 2000), dtype=np.uint8)
    cv2.fillPoly(img, pts, 255)
    contour = []
    for row in rows:
        xs = np.flatnonzero(img[row])
        if len(xs) == 0:
            raise ValueError("LATERAL_SIN_ANILLO")
        contour.append(xs[-1] / scale - ymax)
    contour = np.array(contour, dtype=float)
    smooth = np.array([
        np.median(contour[max(0, i - 2):min(len(contour), i + 3)])
        for i in range(len(contour))
    ])
    lrows = np.array(lateral["rows_y"], dtype=float)
    lobs = np.array(lateral["observed_x_px"], dtype=float)
    reg = lateral["registration"]
    zi = 1.14 + (reg["y_reference_px"] - lrows) / reg["scale_px_per_m"]
    pred = reg["x_translation_px"] + reg["scale_px_per_m"] * np.interp(zi, z, smooth)
    return pred - lobs


def frontal_residual(vertices, triangles, frontal):
    scale, zmin, zmax, width, height = 1000.0, 0.95, 1.45, 600, 500
    z = np.arange(1.04, 1.3801, 0.002)
    rows = np.rint((zmax - z) * scale).astype(int)
    p = np.asarray(vertices, dtype=float)[triangles]
    pts = np.empty((len(p), 3, 2), dtype=np.int32)
    pts[:, :, 0] = np.rint((p[:, :, 0] + 0.28) * scale)
    pts[:, :, 1] = np.rint((zmax - p[:, :, 2]) * scale)
    img = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(img, pts, 255)
    widths = []
    for row in rows:
        xs = np.flatnonzero(img[row])
        widths.append((xs.max() - xs.min()) / scale if len(xs) else np.nan)
    widths = np.array(widths, dtype=float)
    if not np.all(np.isfinite(widths)):
        raise ValueError("FRONTAL_SIN_ANILLO")
    sf, yref = 447.42254517, 305.36907145
    frows = np.array(frontal["rows_y"], dtype=float)
    fobs = np.array(frontal["observed_bulge_px"], dtype=float)
    zi = 1.14 + (yref - frows) / sf
    fwid = sf * np.interp(zi, z, widths)
    chord = fwid[0] + (fwid[-1] - fwid[0]) * ((frows - frows[0]) / (frows[-1] - frows[0]))
    return fwid - chord - fobs


def metrics(lres, fres):
    out = {}
    for group, lm, fm in [
        ("train", np.arange(len(lres)) % 2 == 0, np.arange(len(fres)) % 2 == 0),
        ("test", np.arange(len(lres)) % 2 == 1, np.arange(len(fres)) % 2 == 1),
        ("all", np.ones(len(lres), bool), np.ones(len(fres), bool)),
    ]:
        out[group] = {
            "lateral_rmse": float(np.sqrt(np.mean(lres[lm] ** 2))),
            "lateral_max": float(np.max(np.abs(lres[lm]))),
            "frontal_bulge_rmse": float(np.sqrt(np.mean(fres[fm] ** 2))),
            "frontal_bulge_max": float(np.max(np.abs(fres[fm]))),
        }
    return out


def rounded_metrics(m):
    return {
        g: {k: round(float(v), 4) for k, v in sub.items()}
        for g, sub in m.items()
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign", default=str(CAMPAIGN))
    ap.add_argument("--npz", default=str(NPZ))
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        r = np.array([1.0, -2.0, 3.0])
        assert abs(np.sqrt(np.mean(r ** 2)) - np.sqrt(14.0 / 3.0)) < 1e-12
        assert campana.dominates([1, 2], [2, 2]) and not campana.dominates([1, 2], [1, 2])
        print("SELF_TEST_AUDITORIA OK")
        return 0

    t0 = datetime.now(timezone.utc)
    campaign = json.loads(Path(a.campaign).read_text(encoding="utf-8"))
    lateral = json.loads((V / "AJUSTE_GEOMETRICO_APP_ULTIMO.json").read_text(encoding="utf-8"))
    frontal = json.loads((V / "OBJETIVO_FRONTAL_MAMA_REGIONAL.json").read_text(encoding="utf-8"))
    raw = np.load(V / "T3_GEOMETRIA_MAMAS_NATIVE.npz", allow_pickle=False)
    atlas = np.load(V / "ATLAS_REGIONES_T3.npz", allow_pickle=False)
    z = np.load(a.npz, allow_pickle=False)
    manifest = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8"))
    state_sha_before = sha(STATE)
    campaign_sha_before = sha(a.campaign)
    npz_sha_before = sha(a.npz)
    names = campaign["controles"]["nombres"]
    cases = [("inicio", campaign["inicio"])] + [
        (str(p["id_geometria"]), p) for p in campaign["frente"]["puntos"]
    ]
    evaluator = campana.EvaluadorMultivista(state, lateral, frontal)
    x0 = np.array([campaign["controles"]["inicio"][n] for n in names], dtype=float)
    p0 = evaluator._vertices(x0)
    triangles = raw["triangles_vertex_indices"].astype(np.int32)
    basis = raw["basis_xyz_m"].astype(float)
    tri_central = triangles[np.abs(basis[triangles].mean(axis=1)[:, 0]) < 0.24]
    tri_front = triangles[atlas["triangle_region_pure"] == 1]

    # Comprobación del evaluador independiente: la geometría analítica inicial
    # debe reproducir los objetivos publicados por la campaña.
    c0 = campaign["inicio"]["metricas"]
    indep_predicted = metrics(lateral_residual(p0, tri_central, lateral),
                              frontal_residual(p0, tri_front, frontal))
    reproduction = max(abs(indep_predicted[g][k] - c0[g][k])
                       for g in ("train", "test", "all") for k in c0[g])
    if reproduction > 5.1e-4:
        raise RuntimeError(f"EVALUADOR_NO_REPRODUCE_CAMPANA:{reproduction}")

    full_tri = z["triangles_full__inicio"].astype(int)
    central_full = np.abs(basis[full_tri].mean(axis=1)[:, 0]) < 0.24
    torso_full = (atlas["vertex_region"][full_tri] == 1).all(axis=1)
    triangle_counts = {
        "analitico_central": int(len(tri_central)), "analitico_frontal_puro": int(len(tri_front)),
        "completo_shapekeys": int(len(full_tri)), "completo_central": int(central_full.sum()),
        "completo_torso_puro": int(torso_full.sum()),
    }

    # La malla visible del render tiene menos vértices que los datos. El mapa
    # por coordenadas es exacto (distancia0): no se inventan correspondencias.
    full_base = z["vertices_full__inicio"].astype(float)
    visible_base = z["vertices_render__inicio"].astype(float)
    dist, original_index = cKDTree(full_base).query(visible_base)
    if dist.max() > 1e-6 or len(np.unique(original_index)) != len(visible_base):
        raise RuntimeError("MAPA_RENDER_A_ORIGINAL_AMBIGUO")
    local_tri = z["triangles_render__inicio"].astype(int)
    central_vis = np.abs(visible_base[local_tri][:, :, 0].mean(axis=1)) < 0.24
    torso_vis = (atlas["vertex_region"][original_index[local_tri]] == 1).all(axis=1)
    visible_counts = {
        "vertices_render": int(len(visible_base)), "vertices_ocultos_por_MASK": int(len(full_base) - len(visible_base)),
        "mapa_distancia_max_m": float(dist.max()), "triangulos_render": int(len(local_tri)),
        "render_central": int(central_vis.sum()), "render_torso_puro": int(torso_vis.sum()),
    }

    all_analysis, front_metrics_cases = [], []
    actual_pts = []
    other_active = [k for k, v in state["morphs"].items() if k not in names and abs(float(v)) > 1e-12]
    for idx, (tag, pub) in enumerate(cases):
        x = np.array([pub["dosis"][n] for n in names], dtype=float)
        pred = evaluator._vertices(x)
        pred_lres = lateral_residual(pred, tri_central, lateral)
        pred_fres = frontal_residual(pred, tri_front, frontal)
        pred_m = metrics(pred_lres, pred_fres)
        full_v = z["vertices_full__" + tag].astype(float)
        vis_v = z["vertices_render__" + tag].astype(float)
        # Puntuación propia sobre ambas variantes geométricas reales.
        full_lres = lateral_residual(full_v, full_tri[central_full], lateral)
        full_fres = frontal_residual(full_v, full_tri[torso_full], frontal)
        full_m = metrics(full_lres, full_fres)
        vis_lres = lateral_residual(vis_v, local_tri[central_vis], lateral)
        vis_fres = frontal_residual(vis_v, local_tri[torso_vis], frontal)
        vis_m = metrics(vis_lres, vis_fres)
        delta_actual = (full_v - full_base) * 1000.0
        delta_pred = (pred - p0) * 1000.0
        delta_mismatch = delta_actual - delta_pred
        absolute = (full_v - pred) * 1000.0
        ref_metrics = campaign["inicio"]["metricas"] if tag == "inicio" else {
            "train": pub["metricas_train"],
            "test": pub["metricas_holdout_filas_alternas"],
            "all": pub["metricas_todas_las_filas"],
        }
        actual_pts.append([
            vis_m["train"]["lateral_rmse"],
            vis_m["train"]["frontal_bulge_rmse"],
        ])
        front_metrics_cases.append({
            "id": tag, "ronda_consulta": idx == 0,
            "prediccion_campana": {
                "objetivos_train_px": [float(v) for v in (pred_m["train"]["lateral_rmse"], pred_m["train"]["frontal_bulge_rmse"])],
                "metricas": rounded_metrics(pred_m),
            },
            "metricas_campana_publicadas": rounded_metrics(ref_metrics),
            "blender_completo_con_shape_keys_sin_MASK": {
                "metricas": rounded_metrics(full_m),
                "objetivos_train_px": [float(full_m["train"]["lateral_rmse"]), float(full_m["train"]["frontal_bulge_rmse"])],
            },
            "blender_visible_render_con_MASK": {
                "metricas": rounded_metrics(vis_m),
                "objetivos_train_px": [float(vis_m["train"]["lateral_rmse"]), float(vis_m["train"]["frontal_bulge_rmse"])],
            },
            "diferencia_publicada_menos_real_visible_train_px": {
                "lateral": round(float(ref_metrics["train"]["lateral_rmse"]) - vis_m["train"]["lateral_rmse"], 4),
                "frontal": round(float(ref_metrics["train"]["frontal_bulge_rmse"]) - vis_m["train"]["frontal_bulge_rmse"], 4),
            },
            "coordenadas_mm": {
                "shapekeys_completo_menos_prediccion_absoluta_rms_xyz": np.sqrt(np.mean(absolute ** 2, axis=0)).round(4).tolist(),
                "shapekeys_completo_menos_prediccion_absoluta_max_norma": round(float(np.linalg.norm(absolute, axis=1).max()), 4),
                "cambio_propuesta_actual_menos_prediccion_rms_xyz": np.sqrt(np.mean(delta_mismatch ** 2, axis=0)).round(4).tolist(),
                "cambio_propuesta_actual_menos_prediccion_max_norma": round(float(np.linalg.norm(delta_mismatch, axis=1).max()), 4),
                "vertices_con_discrepancia_cambio_mayor_0_1mm": int((np.linalg.norm(delta_mismatch, axis=1) > 0.1).sum()),
            },
        })

    # Frente empírico sólo entre las diez geometrías realmente exportadas.
    actual_front = campana.nondominated_indices(actual_pts)
    actual_front_ids = [cases[i][0] for i in actual_front]
    visible_base_m = front_metrics_cases[0]["blender_visible_render_con_MASK"]["metricas"]
    jointly_better_visible = []
    for item in front_metrics_cases[1:]:
        m = item["blender_visible_render_con_MASK"]["metricas"]
        if (m["train"]["lateral_rmse"] < visible_base_m["train"]["lateral_rmse"]
                and m["train"]["frontal_bulge_rmse"] < visible_base_m["train"]["frontal_bulge_rmse"]
                and m["test"]["lateral_rmse"] < visible_base_m["test"]["lateral_rmse"]
                and m["test"]["frontal_bulge_rmse"] < visible_base_m["test"]["frontal_bulge_rmse"]):
            jointly_better_visible.append(item["id"])
    state_after = sha(STATE)
    blend_after = sha(ROOT / manifest["blend_leido"])
    if state_after != state_sha_before or campaign_sha_before != sha(a.campaign) or npz_sha_before != sha(a.npz):
        raise RuntimeError("ENTRADAS_CAMBIARON_DURANTE_AUDITORIA")
    out = {
        "schema": "trazo.auditoria_pareto_malla_real/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "AUDITORIA_TECNICA_COMPLETADA_NO_APROBADA",
        "pedido": "continua",
        "principal": "La campana analitica de diez claves no representa la silueta completa del blend aplicado: otros morphs activos y el modificador MASK cambian las metricas. Las propuestas no se autoaplican ni se elige nueva ganadora.",
        "entradas_sha256": {
            "campaign": campaign_sha_before, "npz_real_vertices": npz_sha_before,
            "manifest_blender": sha(a.manifest), "state_antes": state_sha_before,
            "script_auditoria": sha(__file__), "script_blender": sha(ROOT / "tools/blender_t3_validar_pareto.py"),
        },
        "integridad": {
            "state_sha256_despues": state_after, "state_sin_cambios": state_after == state_sha_before,
            "blend_sha256_manifest": manifest["blend_sha256_antes"], "blend_sha256_releido_despues": blend_after,
            "blend_sin_cambios": blend_after == manifest["blend_sha256_antes"] == manifest["blend_sha256_despues"],
            "campaign_sin_cambios": campaign_sha_before == sha(a.campaign),
            "npz_sin_cambios": npz_sha_before == sha(a.npz),
            "morphs_ajenos_activos_no_incluidos_en_campana": len(other_active),
            "morphs_ajenos_activos": other_active,
        },
        "evaluacion_blender": {
            "blend": manifest["blend_leido"], "evaluated_vertices_completo": 19158,
            "evaluated_vertices_render": 13380, "dos_evaluaciones_distintas": True,
            "conteo_triangulos": triangle_counts, "conteo_visible": visible_counts,
            "modificadores": manifest["evaluacion"]["modificadores_objeto"],
            "nota": "Completo=shape keys con Hide helpers/MASK desactivado en memoria para comparar las19158 filas; visible=lo que renderiza Blender con MASK. La malla visible es la referencia de silueta de render; el completo puede incluir geometria auxiliar oculta.",
        },
        "evaluador_independiente": {
            "reproduce_publicado_analitico_si": True,
            "diferencia_maxima_metricas_publicadas_px": float(reproduction),
            "nota": "El raster independiente sobre los vertices analiticos reproduce el JSON; el desacuerdo posterior es de geometria evaluada, no del formato de error.",
        },
        "inicio_visible_real": {
            "metricas": visible_base_m,
            "metricas_shapekeys_completo": front_metrics_cases[0]["blender_completo_con_shape_keys_sin_MASK"]["metricas"],
            "metricas_analiticas_publicadas": rounded_metrics(campaign["inicio"]["metricas"]),
        },
        "casos": front_metrics_cases,
        "frente_real_visible_solo_entre_10_evaluados": actual_front_ids,
        "propuestas_que_mejoran_ambos_train_y_ambos_holdout_en_malla_visible": jointly_better_visible,
        "lectura": {
            "no_es_frente_global": True, "id_seleccionado_para_aplicar": None,
            "criterio_unico": None,
            "nota": "El frente visible es solo entre inicio+9 propuestas exportadas. La mejora simultanea en filas alternas es diagnostico; no valida anatomia, no elige unico extremo ni desbloquea gates.",
        },
        "limites": [
            "La comparacion se limita a lo que la campana midio: lateral anterior y relieve frontal regional, sin verdad anatomica independiente.",
            "Las propuestas se evaluaron modificando solo sliders de la copia en memoria; ningun cambio se guardo ni se aplico al estado.",
            "El escalar de mejora no es aprobacion y los dos extremos visible no coinciden necesariamente con los del modelo analitico.",
            "La malla render visible es la que produce el modificador MASK del candidato actual; no se generaliza a otro activo.",
        ],
        "segundos": round((datetime.now(timezone.utc) - t0).total_seconds(), 2),
    }
    p = Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("AUDITORIA_PARETO_MALLA_REAL OK", out["entradas_sha256"]["script_auditoria"],
          "out_sha", sha(p), flush=True)
    print("PUBLICADO_ANALITICO", rounded_metrics(c0), flush=True)
    print("INICIO_REAL_VISIBLE", visible_base_m, flush=True)
    print("FRENTE_REAL_ENTRE_10", actual_front_ids, "AMBOS_TRAIN_Y_HOLDOUT", jointly_better_visible, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
