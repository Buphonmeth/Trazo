#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convierte métricas CP2 en un nivel de confianza graduado, no en un veto."""
from __future__ import annotations

REFERENCIAS = {
    "error_inferior_max_pct": 6.0,
    "error_resto_max_pct": 8.0,
    "iou_min": 0.80,
}


def calificar_pose(metrics):
    """Devuelve ALTA/MEDIA/BAJA/SIN_EVALUAR con brechas y recomendación.

    Los umbrales CP0 son referencias deseables, no requisitos de perfección:
    ningún nivel prohíbe continuar en modo aproximado.
    """
    m = metrics or {}
    lower = m.get("lower_all6_mean_pct")
    upper = m.get("upper_rest6_mean_pct")
    iou = m.get("iou")
    if lower is None or upper is None or iou is None:
        return {
            "schema": "trazo.calidad_pose/1",
            "nivel": "SIN_EVALUAR",
            "aspectos_en_referencia": 0,
            "aspectos_totales": 3,
            "metricas": {"error_inferior_pct": lower, "error_resto_pct": upper, "iou": iou},
            "referencias": REFERENCIAS,
            "brechas": ["faltan métricas CP2 para graduar"],
            "recomendacion": "Completar la observación y el intento CP2; no usar este estado para bloquear.",
            "modo_aproximado_permitido": True,
            "uso": "orienta confianza y revisión; no bloquea ni aprueba",
        }
    lower = float(lower)
    upper = float(upper)
    iou = float(iou)
    aspects = {
        "error_inferior_en_referencia": lower <= REFERENCIAS["error_inferior_max_pct"],
        "error_resto_en_referencia": upper <= REFERENCIAS["error_resto_max_pct"],
        "iou_en_referencia": iou >= REFERENCIAS["iou_min"],
    }
    n_ok = sum(bool(v) for v in aspects.values())
    if n_ok == 3:
        nivel = "ALTA"
        rec = "Resultado dentro de las referencias CP2; conservar las métricas y seguir validando."
    elif n_ok >= 2:
        nivel = "MEDIA"
        rec = "Resultado aproximadamente utilizable; revisar sólo el aspecto fuera de referencia antes de mediciones finas."
    else:
        nivel = "BAJA"
        rec = "Resultado aproximado de baja confianza; sirve como hipótesis/visualización. Revisar la pose y no usarlo como medición directa precisa."
    gaps = []
    if not aspects["error_inferior_en_referencia"]:
        gaps.append(f"error inferior {lower:.3f}% vs referencia ≤{REFERENCIAS['error_inferior_max_pct']}%")
    if not aspects["error_resto_en_referencia"]:
        gaps.append(f"error resto {upper:.3f}% vs referencia ≤{REFERENCIAS['error_resto_max_pct']}%")
    if not aspects["iou_en_referencia"]:
        gaps.append(f"IoU {iou:.4f} vs referencia ≥{REFERENCIAS['iou_min']}")
    return {
        "schema": "trazo.calidad_pose/1",
        "nivel": nivel,
        "aspectos_en_referencia": n_ok,
        "aspectos_totales": 3,
        "aspectos": aspects,
        "metricas": {"error_inferior_pct": lower, "error_resto_pct": upper, "iou": iou},
        "referencias": REFERENCIAS,
        "brechas": gaps,
        "recomendacion": rec,
        "modo_aproximado_permitido": True,
        "uso": "orienta confianza y revisión; no bloquea ni aprueba",
    }
