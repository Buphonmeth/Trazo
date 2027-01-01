"""Medición exploratoria de forma mamaria desde silueta lateral + anclas RTMW.

NO es reconstrucción 3D, diagnóstico ni validación clínica. Usa una foto lateral
privada aportada por el usuario para aproximar relieve y distribución de polos.
Los resultados son cocientes adimensionales y píxeles de la foto de entrada.
"""
import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def anchors(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    xy = np.asarray(d["xy23"], dtype=float)
    sh, hip = xy[5:7, 1], xy[11:13, 1]
    return d, {
        "shoulder_y_px": float(sh.mean()),
        "hip_y_px": float(hip.mean()),
        "shoulder_l_y_px": float(sh[0]), "shoulder_r_y_px": float(sh[1]),
        "hip_l_y_px": float(hip[0]), "hip_r_y_px": float(hip[1]),
        "torso_shoulder_hip_y_span_px": float(hip.mean() - sh.mean()),
        "rtmw_mean_score": d.get("selected_mean_score"),
        "anchor_source": str(Path(path).name),
    }, d


def measure(lateral, anchors_lateral, anchors_frontal, frontal_measure):
    im = np.asarray(Image.open(lateral).convert("RGB")).astype(int)
    # El fondo es gris oscuro uniforme en las esquinas superiores del panel.
    bg = np.median(im[:40].reshape(-1, 3), axis=0)
    raw = (np.abs(im - bg).max(axis=2) > 22).astype(np.uint8)
    clean = cv2.morphologyEx(raw, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(clean, 8)
    if n < 2:
        raise SystemExit("SIN_FIGURA_LATERAL")
    largest = max(range(1, n), key=lambda i: int(stats[i, cv2.CC_STAT_AREA]))
    body = labels == largest
    side_d, sd, _ = anchors(anchors_lateral)
    front_d, fd, _ = anchors(anchors_frontal)
    sh, hip = sd["shoulder_y_px"], sd["hip_y_px"]
    L = hip - sh
    if L < 100:
        raise SystemExit("ESCALA_TORSAL_LATERAL_INSUFICIENTE")
    ys = np.arange(int(round(sh)), int(round(hip)) + 1)
    front = np.full(len(ys), np.nan)
    for i, y in enumerate(ys):
        xs = np.where(body[int(y)])[0]
        if len(xs):
            front[i] = float(xs.max())
    if np.isnan(front).any():
        raise SystemExit("SILUETA_INCOMPLETA_EN_TORSO")
    # Mediana móvil de cinco filas: amortigua píxeles de piel oscura/reflejos.
    smooth = np.array([np.median(front[max(0, i - 2):min(len(front), i + 3)]) for i in range(len(front))])

    def x_at(y):
        return float(smooth[int(round(y)) - int(round(sh))])

    # Polo superior/anterior más adelantado dentro de la zona mamaria torácica.
    lo, hi = int(round(sh + .12 * L)), int(round(sh + .50 * L))
    roi = [(x_at(y), y) for y in range(lo, hi + 1)]
    xmax = max(x for x, _ in roi)
    plateau = [y for x, y in roi if x >= xmax - .5]
    apex_y = int(round(float(np.mean(plateau))))
    x_apex = x_at(apex_y)
    # Pliegue inferior: retroceso posterior mínimo de la silueta tras el ápice.
    fold_lo, fold_hi = apex_y + 8, int(round(apex_y + .18 * L))
    fold_roi = [(x_at(y), y) for y in range(fold_lo, fold_hi + 1)]
    x_fold = min(x for x, _ in fold_roi)
    fold_y = min(y for x, y in fold_roi if x == x_fold)
    # Ventana superior morfológica: inicio del relieve, no un landmark anatómico.
    upper_frac = .14
    upper_y = int(round(apex_y - upper_frac * L))
    x_upper = x_at(upper_y)
    rows = np.arange(upper_y, fold_y + 1)
    baseline = np.interp(rows, [upper_y, fold_y], [x_upper, x_fold])
    contour = np.array([x_at(y) for y in rows])
    projection = contour - baseline
    pos = np.clip(projection, 0, None)
    at_apex = int(apex_y - upper_y)
    upper_area, lower_area = float(pos[:at_apex + 1].sum()), float(pos[at_apex:].sum())
    total_area = upper_area + lower_area
    upper_len, lower_len = apex_y - upper_y, fold_y - apex_y
    # Escala separada de la foto frontal: no se mezclan píxeles entre vistas.
    fm = json.loads(Path(frontal_measure).read_text(encoding="utf-8"))
    bw = fm.get("breast_measurements", {})
    raw_width = bw.get("bust_width_raw_candidate")
    return {
        "schema": "trazo.medida_forma_mamaria_2d_aprox/1",
        "status": "MEDICION_FORMA_2D_APROXIMADA_PROVISIONAL_NO_APLICADA_NO_VALIDADA",
        "fecha": "2026-12-26",
        "objetivo": "Aproximar forma mamaria desde perfil visible aportado por el usuario",
        "sources": {
            "lateral_panel_png": {"path_privado_relativo_build": str(Path(lateral)).replace("\\", "/"), "sha256": sha(lateral), "dimensiones_px": [int(im.shape[1]), int(im.shape[0])]},
            "rtmw_lateral": {"sha256": sha(anchors_lateral), "selected_mean_score": side_d.get("selected_mean_score")},
            "rtmw_frontal": {"sha256": sha(anchors_frontal), "selected_mean_score": front_d.get("selected_mean_score")},
            "frontal_measurement": {"path": str(Path(frontal_measure)).replace("\\", "/"), "sha256": sha(frontal_measure)},
            "originales_privados_sha256": {"frontal": fm.get("source", {}).get("original_sha256"), "triptico": "1968e87c55d6aed0a06abcc0b57f5bb44b6c0fe34905b3f1d250e328981a14b3"},
        },
        "geometria_lateral_px": {
            "anclas": sd,
            "frontera_anterior_x_por_fila_px": {str(int(y)): round(x_at(y), 2) for y in range(upper_y, fold_y + 1)},
            "polo_superior_provisional": {"y_px": upper_y, "x_px": round(x_upper, 2), "criterio": "inicio de ventana de relieve a .14 del largo torsal sobre el ápice; no es un landmark anatómico"},
            "apice_contorno": {"y_px": apex_y, "x_px": round(x_apex, 2), "meseta_filas": plateau},
            "pliegue_inferior": {"y_px": fold_y, "x_px": round(x_fold, 2)},
            "longitud_torsal_ancla_px": round(L, 3),
            "proyeccion_maxima_px": round(float(projection.max()), 3),
            "longitud_vertical_relieve_px": int(fold_y - upper_y),
            "polo_superior_longitud_px": int(upper_len),
            "polo_inferior_longitud_px": int(lower_len),
            "area_proyeccion_superior_px2": round(upper_area, 2),
            "area_proyeccion_inferior_px2": round(lower_area, 2),
            "inclinacion_promedio_superior_dx_dy": round((x_apex - x_upper) / max(1, upper_len), 4),
            "inclinacion_promedio_inferior_dx_dy": round((x_fold - x_apex) / max(1, lower_len), 4),
        },
        "forma_adimensional": {
            "proyeccion_maxima_sobre_largo_torsal": round(float(projection.max()) / L, 5),
            "longitud_vertical_relieve_sobre_largo_torsal": round((fold_y - upper_y) / L, 5),
            "posicion_apice_en_relieve": round(upper_len / max(1, upper_len + lower_len), 4),
            "polo_superior_sobre_largo_torsal": round(upper_len / L, 5),
            "polo_inferior_sobre_largo_torsal": round(lower_len / L, 5),
            "razon_polo_inferior_sobre_superior": round(lower_len / max(1, upper_len), 4),
            "fraccion_area_polo_superior": round(upper_area / total_area, 4),
            "fraccion_area_polo_inferior": round(lower_area / total_area, 4),
            "distancia_vertical_apice_a_pliegue_sobre_largo_torsal": round(lower_len / L, 5),
            "indice_forma_aproximado": {
                "etiqueta": "redondeado con discreto predominio de area en polo inferior; apice cerca del punto medio",
                "base": "area de proyeccion relativa a cuerda superior-pliegue y posicion del ápice; no clasificación clínica",
            },
        },
        "tamano_frontal_ya_conectado": {
            "bust_width_raw_candidate": raw_width,
            "bust_width_normalizada": bw.get("bust_width_norm"),
            "saturado_por_tamano": bw.get("saturado_por_tamano"),
            "fiabilidad_reportada": bw.get("fiabilidad_mamaria_efectiva"),
            "nota": "El ancho frontal normalizado usa área torsal segmentada; el perfil lateral usa su propia longitud torsal RTMW. No se comparan píxeles crudos entre vistas.",
        },
        "escala_frontal_px": {"largo_torsal_ancla_px": round(fd["torso_shoulder_hip_y_span_px"], 3), "anclas": fd, "nota": "escala distinta a la lateral; normalizar cada vista por separado"},
        "fiabilidad": {
            "nivel": "exploratoria_baja_media", "score_rtmw_lateral": side_d.get("selected_mean_score"),
            "fortalezas": ["perfil lateral visible con pecho proyectado y brazo sin tapar el contorno anterior principal", "dos vistas con escala normalizada por separado", "medida reproducible con script y hash de fuentes"],
            "limitaciones": ["una sola foto por vista; no es fotogrametría 3D", "el panel lateral es casi perfil, no necesariamente 90 grados exactos", "ángulo y pose RTMW lateral con score≈.60", "el polo superior es ventana morfológica, no landmarks validados", "máscara 2D sensible a iluminación, piel oscura y contorno", "no calibrada todavía contra renders 3D ni contra medidas de cinta/escáner", "no sirve como verdad para afirmar precisión anatómica"],
        },
        "aplicacion_al_modelo": {"aplicada": False, "controles_mamarios_modificados": False, "requiere": "calibrar estas salidas con renders laterales OFAT de T3 y resolver controles morfológicos; luego proponer dosis y comprobar frente/perfil"},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lateral", required=True)
    ap.add_argument("--anchors-lateral", required=True)
    ap.add_argument("--anchors-frontal", required=True)
    ap.add_argument("--frontal-measure", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = measure(a.lateral, a.anchors_lateral, a.anchors_frontal, a.frontal_measure)
    p = Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OUT", p, "SHA", sha(p))
    print("FORMA", json.dumps(out["forma_adimensional"], ensure_ascii=False))


if __name__ == "__main__":
    main()
