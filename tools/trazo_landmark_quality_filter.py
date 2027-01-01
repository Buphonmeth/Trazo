#!/usr/bin/env python
"""Trazo — política de exclusión de landmarks interiores con error alto.

No borra correspondencias: añade uso en medición y separa el conjunto utilizable.
Regla: AUTO_INTERIOR válido para medición solo si error inverso<=5px y error de
ida y vuelta<=5px; si no, EXCLUIDO_MEDICION. Tier A si ambos<=2px, B si <=5px.
"""
from __future__ import annotations
import csv, json
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "docs/references/reference_adaptation/giro_front_t3_v01/interior_dense"


def tier(p, r):
    if p <= 2 and r <= 2: return "A_ALTA"
    if p <= 5 and r <= 5: return "B_MEDIA"
    return "EXCLUIDA"


def main():
    rows = list(csv.DictReader((OUT / "all_dense_landmark_correspondences.csv").open(encoding="utf-8")))
    fields = list(rows[0]) + ["measurement_use", "quality_tier", "measurement_exclusion_reason"]
    valid, excluded = [], []
    fixed_t3 = set(q["t3_vertex_id"] for q in rows if q["kind"] != "AUTO_INTERIOR")
    fixed_ref = set(q["ref_vertex_id"] for q in rows if q["kind"] != "AUTO_INTERIOR")
    for q in rows:
        if q["kind"] != "AUTO_INTERIOR":
            q["measurement_use"] = "SI"
            q["quality_tier"] = q["kind"]
            q["measurement_exclusion_reason"] = ""
            valid.append(q); continue
        p = float(q["inverse_prediction_error_px"]); r = float(q["roundtrip_error_px"]); t = tier(p, r)
        q["quality_tier"] = t
        if q["t3_vertex_id"] in fixed_t3 or q["ref_vertex_id"] in fixed_ref:
            q["measurement_use"] = "NO"; q["measurement_exclusion_reason"] = "colision_id_con_264_previos_no_uno_a_uno"; excluded.append(q)
        elif p <= 5 and r <= 5:
            q["measurement_use"] = "SI"; q["measurement_exclusion_reason"] = ""; valid.append(q)
        else:
            q["measurement_use"] = "NO"; q["measurement_exclusion_reason"] = "error_inverso_o_ida_vuelta_gt_5px"; excluded.append(q)
    for name, data in [("landmarks_measurement_set.csv", valid), ("landmarks_excluded_from_measurement.csv", excluded)]:
        with (OUT / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(data)
    reg = json.loads((OUT / "interior_dense_registry.json").read_text(encoding="utf-8"))
    reg["measurement_policy"] = {"rule": "AUTO_INTERIOR se usa en mediciones solo si inverse_prediction_error_px<=5 y roundtrip_error_px<=5; los que fallan se conservan pero no se usan para medir.", "interior_total": sum(q["kind"] == "AUTO_INTERIOR" for q in rows), "interior_measurement_valid": sum(q["kind"] == "AUTO_INTERIOR" and q["measurement_use"] == "SI" for q in rows), "interior_excluded": sum(q["kind"] == "AUTO_INTERIOR" and q["measurement_use"] == "NO" for q in rows), "interior_tier_A_both_le2px": sum(q["kind"] == "AUTO_INTERIOR" and q["quality_tier"] == "A_ALTA" for q in rows), "interior_tier_B_le5px": sum(q["kind"] == "AUTO_INTERIOR" and q["quality_tier"] == "B_MEDIA" for q in rows), "total_measurement_landmarks": len(valid), "total_excluded": len(excluded), "collisions_excluded": sum(q["measurement_exclusion_reason"] == "colision_id_con_264_previos_no_uno_a_uno" for q in rows), "note": "Los 264 RTMW/contorno previos no se excluyen por esta regla; esto no valida su precisión anatómica. La exclusión protege las mediciones de correspondencias interiores con error alto."}
    (OUT / "interior_dense_registry.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    with (OUT / "landmarks_measurement_set.csv").open(encoding="utf-8") as f:
        print("LANDMARK_QUALITY_FILTER_OK", json.dumps(reg["measurement_policy"], ensure_ascii=False))


if __name__ == "__main__":
    main()
