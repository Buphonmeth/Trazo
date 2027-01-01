#!/usr/bin/env python3
"""Deriva máscaras GT y manifiesto verificable del corpus fresco E01.

Lee benchmark_fresco_E01/RAW_INDEX.json (Blender real), crea masks_gt a partir
del alfa render y escribe FRESH_CORPUS_MANIFEST.json con hashes/inventario.
No modifica renders, proyecciones, geometría ni los bancos originales.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MOTOR = ROOT / "docs/references/motor_proporciones"
FRESH = MOTOR / "benchmark_fresco_E01"
OLD = MOTOR / "benchmark_v01"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_STATES = ["F01_cintura_estrecha", "F02_cadera_intermedia", "F03_piernas_esbeltas", "F04_torso_superior_medio", "F05_global_ancho", "F06_global_estrecho", "F07_cadera_ancha_cintura_media", "F08_hombros_anchos_busto_medio", "F09_piernas_mixtas", "F10_cadera_redonda_gluteos", "F11_combinado_alternativo", "F12_desafio_controlado_extremos"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT)).replace("\\", "/")


def main():
    raw_path = FRESH / "RAW_INDEX.json"
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    states = raw["states"]
    views = raw["views"]
    ids = [s["id"] for s in states]
    if ids != EXPECTED_STATES or len(views) != 144 or len({v["case_id"] for v in views}) != 144:
        raise SystemExit("CORPUS_FRESCO_INCOMPLETO")
    if raw["source"]["sha256_before"] != EXPECTED_T3 or raw["source"]["sha256_after"] != EXPECTED_T3 or raw["source"]["source_saved"] is not False:
        raise SystemExit("FUENTE_FRESCA_INVALIDA")
    old_raw_path = OLD / "RAW_INDEX.json"
    old_raw = json.loads(old_raw_path.read_text(encoding="utf-8"))
    old_ids = [s["id"] for s in old_raw["states"]]
    old_geom = np.load(OLD / "truth_geometry.npz")
    base = old_geom["S00_base__world_xyz"].astype(np.float64)
    geom = np.load(FRESH / "truth_geometry.npz")
    states_out = []
    for s in states:
        sid = s["id"]
        w = geom[sid + "__world_xyz"].astype(np.float64)
        dmm = np.linalg.norm(w - base, axis=1) * 1000.0
        duplicates = []
        for oid in old_ids:
            ow = old_geom[oid + "__world_xyz"].astype(np.float64)
            if np.array_equal(w, ow) or float(np.abs(w - ow).max()) == 0.0:
                duplicates.append(oid)
        states_out.append({
            "id": sid,
            "label": s["label"],
            "overrides_from_baseline": s["overrides_from_baseline"],
            "applied_shape_key_values": s["applied_shape_key_values"],
            "evaluated_vertices": s["evaluated_vertices"],
            "evaluated_polygons": s["evaluated_polygons"],
            "evaluated_edges": s["evaluated_edges"],
            "evaluated_triangles": s["evaluated_triangles"],
            "max_displacement_vs_original_base_mm": round(float(dmm.max()), 8),
            "mean_displacement_vs_original_base_mm": round(float(dmm.mean()), 8),
            "changed_vertices_vs_original_base_gt_0p1mm": int((dmm > 0.1).sum()),
            "exact_duplicate_of_design_state": duplicates,
            "raw_index_max_displacement_field_compares_to_first_fresh_state_not_original_base": s.get("max_displacement_vs_base_m"),
        })
    gt_dir = FRESH / "masks_gt"
    gt_dir.mkdir(parents=True, exist_ok=True)
    views_out = []
    for v in views:
        cid = v["case_id"]
        rp = ROOT / v["render_rgba"]
        rgba = np.asarray(Image.open(rp).convert("RGBA"))
        if rgba.shape != (768, 512, 4):
            raise SystemExit(f"RENDER_FORMA_INVALIDA {cid}: {rgba.shape}")
        alpha = rgba[:, :, 3]
        mask = (alpha > 127).astype(np.uint8) * 255
        if int((mask > 0).sum()) == 0 or int(alpha.max()) < 128:
            raise SystemExit(f"MASCARA_VACIA {cid}")
        mp = gt_dir / f"{cid}_mask.png"
        Image.fromarray(mask, mode="L").save(mp)
        pp = ROOT / v["projection_npz"]
        pj = np.load(pp)
        if pj["vertices_xy"].shape != (13380, 2) or pj["vertices_depth"].shape != (13380,) or not np.isfinite(pj["vertices_xy"]).all() or not np.isfinite(pj["vertices_depth"]).all():
            raise SystemExit(f"PROYECCION_INVALIDA {cid}")
        views_out.append({
            "case_id": cid,
            "state_id": v["state_id"],
            "azimuth_deg": int(v["azimuth_deg"]),
            "split": v["split"],
            "render_rgba": v["render_rgba"],
            "render_sha256": sha(rp),
            "projection_npz": v["projection_npz"],
            "projection_sha256": sha(pp),
            "mask_gt": rel(mp),
            "mask_gt_sha256": sha(mp),
            "mask_pixels": int((mask > 0).sum()),
            "camera": v["camera"],
            "in_frame_vertices": int(v["in_frame_vertices"]),
            "coverage_in_frame": float(v["coverage_in_frame"]),
        })
    manifest = {
        "schema": "trazo.benchmark_fresh_E01/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "purpose": "T2 v2 E confirmación en estados nuevos no usados en diseño; no reentrenar.",
        "source_t3": raw["source"],
        "source_raw_index": rel(raw_path),
        "source_raw_index_sha256": sha(raw_path),
        "truth_geometry_path": rel(FRESH / "truth_geometry.npz"),
        "truth_geometry_sha256": sha(FRESH / "truth_geometry.npz"),
        "topology_path": rel(FRESH / "topology.npz"),
        "topology_sha256": sha(FRESH / "topology.npz"),
        "settings": raw["settings"],
        "design": {"states": 12, "views_per_state": 12, "total_views": 144, "fit_azimuths_deg": [0, 60, 120, 180, 240, 300], "holdout_azimuths_deg": [30, 90, 150, 210, 270, 330], "original_design_states_reserved": old_ids, "fresh_state_ids": ids},
        "states": states_out,
        "views": views_out,
        "checks": {"n_states": len(states_out), "n_views": len(views_out), "unique_states": len(set(ids)), "unique_views": len({v["case_id"] for v in views_out}), "all_states_differ_from_design": all(not s["exact_duplicate_of_design_state"] for s in states_out), "all_masks_nonempty": all(v["mask_pixels"] > 0 for v in views_out), "all_projections_finite": True},
        "notes": ["Los estados F01–F12 fueron fijados en el reporte E antes de renderizar; no se usaron parámetros verdaderos para ajustar C/D.", "RAW_INDEX.max_displacement_vs_base del generador reutilizado compara con el primer estado fresco F01; este manifiesto recalcula la diferencia contra S00_base original en states_out y conserva el campo crudo aparte.", "T3 es activo de desarrollo NO APROBADO; no valida R1–R6/R7 ni measurement_fit."],
    }
    if not all(manifest["checks"][k] for k in ["all_states_differ_from_design", "all_masks_nonempty", "all_projections_finite"]) or len(states_out) != 12 or len(views_out) != 144:
        raise SystemExit("CHECKS_CORPUS_FALLAN")
    out = FRESH / "FRESH_CORPUS_MANIFEST.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FRESH_CORPUS_DONE", json.dumps({"states": len(states_out), "views": len(views_out), "manifest": rel(out), "manifest_sha": sha(out), "states_diff_from_design": all(not s["exact_duplicate_of_design_state"] for s in states_out), "min_maxdisp_mm": min(s["max_displacement_vs_original_base_mm"] for s in states_out), "max_maxdisp_mm": max(s["max_displacement_vs_original_base_mm"] for s in states_out)}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
