#!/usr/bin/env python3
"""Prepara el dataset Npz de 11 controles: campaña poseada de 10 + plenitud lateral v1.

No ejecuta Blender ni modifica el estado. Reutiliza:
- las pendientes reales de los 10 controles de la campaña poseada;
- los vértices visibles reales del ensayo v1 (dosis 0..1) de la clave nueva,
  medidos por Blender sobre la misma base experimental v1.0 en pose.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN = ROOT / "build/campana_mama_poseada"
BASE_NPZ = CAMPAIGN / "T3_BASE_POSEADA_VISIBLE_CONTROLES.npz"
BASE_META = CAMPAIGN / "T3_BASE_POSEADA_VISIBLE_CONTROLES.json"
V01 = ROOT / "build/mama_plenitud_lateral_v01"
V01_NPZ = V01 / "VALORES_REALES.npz"
V01_JSON = V01 / "VALORES_REALES.json"
OUTDIR = ROOT / "build/calibracion_plenitud_lateral_11"
OUT_NPZ = OUTDIR / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.npz"
OUT_META = OUTDIR / "T3_BASE_POSEADA_VISIBLE_CONTROLES_11.json"
KEY = "trazo_mama_plenitud_lateral_v1"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_json(path, obj):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    z = np.load(BASE_NPZ, allow_pickle=False)
    v = np.load(V01_NPZ, allow_pickle=False)
    vmeta = json.loads(V01_JSON.read_text(encoding="utf-8"))
    names = [str(x) for x in z["control_names"]]
    if len(names) != 10 or KEY in names:
        raise SystemExit(f"BASE_10_CONTROLES_INESPERADA: {names}")
    if vmeta.get("key") != KEY or int(vmeta.get("shape_keys", 0)) != 92:
        raise SystemExit("META_V01_INESPERADA")
    base = z["base_vertices_m"].astype(np.float64)
    v0 = v["visible__0.00"].astype(np.float64)
    v1 = v["visible__1.00"].astype(np.float64)
    base_diff_mm = float(np.linalg.norm(base - v0, axis=1).max() * 1000.0)
    if base_diff_mm > 0.001:
        raise SystemExit(f"BASE_NO_COINCIDE_CON_V01: {base_diff_mm} mm")
    delta = v1 - v0
    delta_mm = float(np.linalg.norm(delta, axis=1).max() * 1000.0)
    moved = int((np.linalg.norm(delta, axis=1) > 1e-7).sum())
    if abs(delta_mm - 10.818518698215485) > 0.001:
        raise SystemExit(f"DELTA_CLAVE_INESPERADO: {delta_mm} mm")
    linearity = {}
    for dose in (0.25, 0.5, 0.75):
        vd = v[f"visible__{dose:.2f}"].astype(np.float64)
        linearity[str(dose)] = float(np.abs(vd - (v0 + delta * dose)).max() * 1000.0)
    if max(linearity.values()) > 0.001:
        raise SystemExit(f"CLAVE_NO_LINEAL: {linearity} mm")
    low = np.concatenate([z["low_slopes_m_per_dose"].astype(np.float32), delta[None].astype(np.float32)], axis=0)
    high = np.concatenate([z["high_slopes_m_per_dose"].astype(np.float32), delta[None].astype(np.float32)], axis=0)
    base_doses = np.concatenate([z["base_doses"].astype(np.float64), np.array([0.0], dtype=np.float64)])
    names11 = names + [KEY]
    np.savez_compressed(
        OUT_NPZ,
        base_vertices_m=z["base_vertices_m"],
        rest_visible_m=z["rest_visible_m"],
        triangles_vertex_indices=z["triangles_vertex_indices"],
        low_slopes_m_per_dose=low,
        high_slopes_m_per_dose=high,
        base_doses=base_doses,
        control_names=np.array(names11),
    )
    r = np.load(OUT_NPZ, allow_pickle=False)
    checks = {
        "11_controles": len([str(x) for x in r["control_names"]]) == 11 and [str(x) for x in r["control_names"]] == names11,
        "base_vertices_identicos": np.array_equal(r["base_vertices_m"], z["base_vertices_m"]),
        "triangulos_identicos": np.array_equal(r["triangles_vertex_indices"], z["triangles_vertex_indices"]),
        "pendientes_10_controles_identicas": np.array_equal(r["low_slopes_m_per_dose"][:10], z["low_slopes_m_per_dose"]) and np.array_equal(r["high_slopes_m_per_dose"][:10], z["high_slopes_m_per_dose"]),
        "clave_nueva_alta_vs_delta_visible": float(np.abs(r["high_slopes_m_per_dose"][10].astype(np.float64) - delta).max()) < 1e-9,
        "clave_nueva_baja_igual_alta": np.array_equal(r["low_slopes_m_per_dose"][10], r["high_slopes_m_per_dose"][10]),
        "base_dosis_clave_0": abs(float(r["base_doses"][10])) < 1e-12,
        "base_coincide_v01_0mm": base_diff_mm <= 0.001,
        "delta_visible_max_mm_10_8185": abs(delta_mm - 10.818518698215485) <= 0.001,
        "linealidad_clave_menor_0_001mm": max(linearity.values()) <= 0.001,
        "meta_v01_template_sha": vmeta.get("template_sha256") == "a1f69fd96472f00dbff1c8fe1a8cfc0afa30fe934a03171c93ac15f01cb931b7",
    }
    if not all(checks.values()):
        raise SystemExit("PREPARACION_CON_FALLOS: " + json.dumps(checks, ensure_ascii=True))
    meta = {
        "schema": "trazo.calibracion_plenitud_lateral_11.base/1",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "BASE_11_CONTROLES_PREPARADA",
        "control_names": names11,
        "dimension": 11,
        "base_doses": {n: float(x) for n, x in zip(names11, base_doses)},
        "clave_nueva": {"nombre": KEY, "dosis_base": 0.0, "rango": [0.0, 1.0], "delta_visible_max_mm": round(delta_mm, 6), "moved_vertices": moved, "linealidad_max_error_mm": {k: round(v, 8) for k, v in linearity.items()}, "low_slope_igual_high_slope_porque_base_0_y_rango_0_1": True},
        "base_visible_vs_v01_dosis0_max_diff_mm": base_diff_mm,
        "sources": {
            "base_campaign_npz": {"path": str(BASE_NPZ.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(BASE_NPZ)},
            "base_campaign_meta": {"path": str(BASE_META.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(BASE_META)},
            "v01_valores_npz": {"path": str(V01_NPZ.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(V01_NPZ)},
            "v01_valores_json": {"path": str(V01_JSON.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(V01_JSON)},
        },
        "checks": checks,
        "npz": str(OUT_NPZ.relative_to(ROOT)).replace("\\", "/"),
        "npz_sha256": sha(OUT_NPZ),
        "nota": "Los 10 controles copian las pendientes reales de la campaña poseada; la clave nueva añade su delta visible real medido en Blender en el ensayo v1 sobre la misma base experimental. Base v1.0 + clave a dosis 0 coincide con la base de la campaña (0.0 mm). No se guardó ni modificó ningún blend; estado y app intactos.",
    }
    write_json(OUT_META, meta)
    print("PREPARACION_11_OK", "sha", sha(OUT_NPZ), "delta_mm", round(delta_mm, 4), "base_diff_mm", base_diff_mm, "checks", len(checks), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
