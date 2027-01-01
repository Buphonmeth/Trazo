"""Evalúa las hipótesis de pose de brazos y calibra una similitud ortográfica general
contra las máscaras privadas ya existentes. No modifica el modelo ni aplica pose.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.optimize import differential_evolution

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
PRIV_REF = BUILD / "pruebas_multivista/privadas"
PRIV_REST = BUILD / "render_contraste_pareto_20261227/privadas"
POSE_DIR = BUILD / "pose_camara_general_R1"
POSE2_DIR = BUILD / "pose_camara_general_R1_prueba65"
OUT = POSE_DIR.parent / "pose_afinada_v03/EVALUACION_POSE_CAMARA_V03.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_mask(p):
    return (np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127).astype(np.uint8)


def mask_bbox(m):
    y, x = np.where(m > 0)
    return [int(x.min()), int(x.max()), int(y.min()), int(y.max())]


def overlap(model, ref):
    inter = int(np.count_nonzero((model > 0) & (ref > 0)))
    union = int(np.count_nonzero((model > 0) | (ref > 0)))
    a, b = int(np.count_nonzero(model > 0)), int(np.count_nonzero(ref > 0))
    return {"iou": inter / union if union else 0.0, "dice": 2 * inter / (a + b) if a + b else 0.0,
            "precision_respecto_render": inter / a if a else 0.0, "recall_respecto_referencia": inter / b if b else 0.0,
            "interseccion_px": inter, "union_px": union, "area_render_px": a, "area_referencia_px": b,
            "bbox_render_xyxy": mask_bbox(model), "bbox_referencia_xyxy": mask_bbox(ref)}


def warp_metrics(mask, ref, pars):
    q, tx, ty, ang = pars
    h, w = ref.shape
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), ang, q)
    M[0, 2] += tx
    M[1, 2] += ty
    warped = cv2.warpAffine(mask, M, (w, h), flags=cv2.INTER_NEAREST, borderValue=0)
    out = overlap(warped, ref)
    out.update({"rotacion_grados": float(ang), "escala_relativa_a_camara_registrada": float(q),
                "tx_px": float(tx), "ty_px": float(ty)})
    return out


def fit_camera(mask, ref):
    # Maximización directa de IoU en el encuadre de referencia. Es una similitud
    # 2D global; no se interpreta como cámara3D validada.
    def loss(pars):
        return -warp_metrics(mask, ref, pars)["iou"]
    res = differential_evolution(loss, bounds=[(0.55, 1.65), (-160, 160), (-100, 100), (-15, 15)],
                                 seed=123, popsize=14, maxiter=100, polish=True, tol=1e-5)
    out = warp_metrics(mask, ref, res.x)
    out.update({"optimizador": "differential_evolution", "seed": 123, "popsize": 14,
                "maxiter": 100, "polish": True, "tolerancia": 1e-5,
                "limites": {"escala_relativa": [0.55, 1.65], "tx_px": [-160, 160], "ty_px": [-100, 100], "grados": [-15, 15]}})
    return out


def principal(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    refs = {
        "front": np.asarray(Image.open(PRIV_REF / "frontal_mask_fg.png").convert("L")) > 127,
        "lateral": np.asarray(Image.open(PRIV_REF / "lateral_izquierdo_mask_fg.png").convert("L")) > 127,
    }
    refs = {k: v.astype(np.uint8) for k, v in refs.items()}
    hypotheses = [
        {"id": "reposo", "descripcion": "T3 en reposo, sin posar; render RGBA completo previo",
         "renders": {"front": PRIV_REST / "inicio_front_rgba.png", "lateral": PRIV_REST / "inicio_lateral_rgba.png"}, "manifest": None},
        {"id": "hipotesis_v01_brazos", "descripcion": "upperarm02 giro Y15° y Xatrás35°; lowerarm02 total Y55°; simétrico L/R",
         "renders": {"front": POSE_DIR / "pose_brazos_v01_front.png", "lateral": POSE_DIR / "pose_brazos_v01_lateral.png"},
         "manifest": POSE_DIR / "POSE_RIG_TRABAJO_V01.json"},
        {"id": "hipotesis_v02_brazos_fuerte", "descripcion": "upperarm02 giro Y65° y Xatrás35°; lowerarm02 total Y65°; simétrico L/R",
         "renders": {"front": POSE2_DIR / "pose_brazos_v01_front.png", "lateral": POSE2_DIR / "pose_brazos_v01_lateral.png"},
         "manifest": POSE2_DIR / "POSE_RIG_TRABAJO_V01.json"},
        {"id": "rig_limpio_v01_hombros", "descripcion": "TrazoRigLimpio_v01: pivotes de hombro/codo reconstruidos por pesos; upperarm01 giro Y±35° y Xatrás25°; sin deformación de codo añadida",
         "renders": {"front": BUILD / "rig_limpio_v01/rig_limpio_v01_pose_front.png", "lateral": BUILD / "rig_limpio_v01/rig_limpio_v01_pose_lateral.png"},
         "manifest": BUILD / "rig_limpio_v01/RIG_LIMPIO_V01.json"},
        {"id": "pose_afinada_v03_hip12_arm40b20", "descripcion": "V03 limpio: upperarm01 Y±40° Xatrás20°; upperleg01 Y±12°; resto neutro",
         "renders": {"front": BUILD / "pose_afinada_v03/pose_afinada_front.png", "lateral": BUILD / "pose_afinada_v03/pose_afinada_lateral.png"},
         "manifest": BUILD / "pose_afinada_v03/POSE_AFINADA_MANIFEST.json"},
    ]
    results = []
    for h in hypotheses:
        views = {}
        for kind in ("front", "lateral"):
            p = h["renders"][kind]
            if not p.exists():
                raise RuntimeError("RENDER_AUSENTE:" + str(p))
            mask = load_mask(p)
            reg_scale = 447.42254517 if kind == "front" else 611.669
            raw = overlap(mask, refs[kind])
            fitted = fit_camera(mask, refs[kind])
            fitted["escala_absoluta_px_por_m"] = reg_scale * fitted["escala_relativa_a_camara_registrada"]
            fitted["escala_camara_registrada_px_por_m"] = reg_scale
            views[kind] = {"render_png": str(p.relative_to(ROOT)).replace("\\", "/"), "render_sha256": sha(p),
                           "medida_en_camara_registrada": raw, "mejor_similitud_ortografica": fitted}
        results.append({"id": h["id"], "descripcion": h["descripcion"],
                        "manifest": (str(h["manifest"].relative_to(ROOT)).replace("\\", "/") if h["manifest"] else None),
                        "manifest_sha256": sha(h["manifest"]) if h["manifest"] else None, "vistas": views})
    # Error de proxies de superficie para las muñecas en la vista frontal. No se
    # llaman articulación exacta: la cabeza del hueso wrist de este rig está mal.
    rtmw = json.loads((PRIV_REF / "rtmw_frontal.json").read_text(encoding="utf-8"))
    sf = 447.42254517
    # zc de la cámara frontal registrada, deducida de la fórmula publicada.
    zref, yref, hfront = 1.14, 305.36907145, 768
    zc = zref + (yref - hfront / 2.0) / sf
    wrist_targets = {"wrist.L": np.array(rtmw["xy23"][9], float), "wrist.R": np.array(rtmw["xy23"][10], float)}
    proxies = []
    for h in results[1:]:
        man = json.loads((ROOT / h["manifest"]).read_text(encoding="utf-8"))
        centroids = man.get("posed_mesh_group_centroids_world_m", {})
        if h["id"] == "rig_limpio_v01_hombros":
            # El rig limpio conserva los grupos con los mismos nombres; para
            # contrastar el proxy se midieron sus vértices en la pose canónica
            # del manifiesto. Este bloque se completa sólo si el render lo pide
            # un análisis específico; no se inventan coordenadas.
            centroids = {}
        for name, cen in centroids.items():
            if name not in wrist_targets:
                continue
            pred_px = np.array([256 + sf * cen[0], 384 - sf * (cen[2] - zc)])
            target = wrist_targets[name]
            proxies.append({"hipotesis": h["id"], "grupo_superficie": name,
                            "centroide_posed_m": cen, "proyeccion_px_camara_registrada": pred_px.round(3).tolist(),
                            "rtmw_frontal_px": target.round(3).tolist(),
                            "diferencia_px": (pred_px - target).round(3).tolist(),
                            "distancia_px": round(float(np.linalg.norm(pred_px - target)), 3),
                            "nota": "Proxy de centro de vértices del grupo; no es el centro articular anatómico. Mide discrepancia de pose/volumen de miembro, no precisión anatómica."})
    out = {
        "schema": "trazo.evaluacion_pose_camara_general/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "EVALUACION_POSE_Y_CAMARA_2D_COMPLETADA_HIPOTESIS_NO_APROBADA",
        "referencias": {
            "frontal_mask_fg": {"sha256": sha(PRIV_REF / "frontal_mask_fg.png"), "bbox": mask_bbox(refs["front"].astype(bool))},
            "lateral_mask_fg": {"sha256": sha(PRIV_REF / "lateral_izquierdo_mask_fg.png"), "bbox": mask_bbox(refs["lateral"].astype(bool))},
            "rtmw_frontal": {"sha256": sha(PRIV_REF / "rtmw_frontal.json"),
                             "scores_nota": "El score se guarda como tal; no se usa como verdad anatómica."},
        },
        "hipotesis": results,
        "proxies_muneca_vs_rtmw_frontal": proxies,
        "camara_general": {
            "definicion": "similitud ortográfica global 2D (escala, traslación, rotación) optimizando IoU de la silueta completa RGBA contra la máscara foreground privada",
            "no_es": "no es calibración de cámara3D, perspectiva, distorsión ni pose validada",
            "lectura": "Las escalas óptimas de silueta completa difieren de la escala de registro mamario local; indican discrepancia de proporciones/pose y no se aplican como corrección automática.",
        },
        "limites": [
            "Pose probada sólo en brazos; piernas, torso, cabeza y manos siguen en reposo. No se ha validado rig completo.",
            "Los huesos01 del rig tienen cabezas de reposo incoherentes con sus vértices; no se usaron. La cabeza del wrist tras posar queda claramente errónea.",
            "IoU contra máscara Sapiens incluye pelo/pose/forma no idéntica; valores bajos no prueban por sí solos causa anatómica.",
            "Ninguna cámara o pose se aplica al candidato del editor; T3 NO APROBADO; measurement_fit=false; R1–R6/R7 pendientes.",
            "La hipótesis rig_limpio_v01_hombros se evalúa por silueta; sus proxies de muñeca requieren medición aparte del blend poseado y no se mezclan con los del rig anterior.",
            "La hipótesis pose_afinada_v03 se mide sólo por silueta; no tiene aún proxies de muñeca calculados.",
        ],
        "script_sha256": sha(__file__),
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("EVAL_POSE_CAMARA_OK", sha(a.out), flush=True)
    for h in results:
        print("HYP", h["id"],
              "front raw/fit", round(h["vistas"]["front"]["medida_en_camara_registrada"]["iou"], 4),
              round(h["vistas"]["front"]["mejor_similitud_ortografica"]["iou"], 4),
              "lateral raw/fit", round(h["vistas"]["lateral"]["medida_en_camara_registrada"]["iou"], 4),
              round(h["vistas"]["lateral"]["mejor_similitud_ortografica"]["iou"], 4), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
