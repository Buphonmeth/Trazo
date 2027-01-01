#!/usr/bin/env python3
"""TrazoMarks v0.2 — auditoría R7 por componentes, bandas y atlas opcional.

Mejora v0.1 (porcentaje global) sin confundir inventario con aplicación:
- valida inventory/hash/capa RGBA;
- compara un render alineado y separa presentes/faltantes por componentes conectados
  y por 21 bandas horizontales;
- lista los mayores cúmulos de píxeles faltantes;
- acepta --group-masks NPZ (arrays bool 2D por grupo visual) para cobertura por grupo;
- acepta --uv-atlas PNG si es una capa de marcas ya transferida a UV/malla con el
  mismo layout; de lo contrario declara UV/malla PENDIENTE (no inventa cobertura);
- NO aplica marcas ni modifica la malla.

Uso:
  python tools/trazo_marks_v2.py --render docs/media/3d/ref04_relief_v3_front.png \
    --out docs/references/t2_mark_audit_v2.json \
    --overlay docs/references/t2_mark_audit_v2_overlay.png
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LAYER = ROOT / "docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_rgba.png"
INV = ROOT / "docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_inventory.json"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p)


def main():
    ap = argparse.ArgumentParser(description="TrazoMarks v0.2 — auditoría R7 local por componente/banda/UV")
    ap.add_argument("--layer", default=str(LAYER)); ap.add_argument("--inventory", default=str(INV))
    ap.add_argument("--render", required=True); ap.add_argument("--y0", type=int, default=850)
    ap.add_argument("--tol", type=float, default=2.0)
    ap.add_argument("--out", required=True); ap.add_argument("--overlay", required=True)
    ap.add_argument("--group-masks", help="NPZ opcional: arrays bool 2D alineados a la capa/recorte, un grupo visual por clave")
    ap.add_argument("--uv-atlas", help="PNG opcional de capa de marcas ya transferida a UV/malla, mismo layout")
    ap.add_argument("--base3d-coverage", type=float, default=None)
    args = ap.parse_args()
    layer_p = Path(args.layer); inv_p = Path(args.inventory); out_p = Path(args.out); ov_p = Path(args.overlay)
    for p in (layer_p, inv_p, out_p, ov_p):
        if not p.is_absolute(): p = ROOT / p
    layer_p = layer_p if layer_p.is_absolute() else ROOT / layer_p
    inv_p = inv_p if inv_p.is_absolute() else ROOT / inv_p
    out_p = out_p if out_p.is_absolute() else ROOT / out_p
    ov_p = ov_p if ov_p.is_absolute() else ROOT / ov_p
    render_p = Path(args.render); render_p = render_p if render_p.is_absolute() else ROOT / render_p
    layer = cv2.imread(str(layer_p), cv2.IMREAD_UNCHANGED)
    if layer is None or layer.ndim != 3 or layer.shape[2] != 4: raise SystemExit("layer RGBA invalida")
    inv = json.loads(inv_p.read_text(encoding="utf-8")); fg = layer[:, :, 3] > 127
    h, w = fg.shape; total = int(fg.sum())
    render = cv2.imread(str(render_p), cv2.IMREAD_COLOR)
    cases = {"C1_layer_inventory_loaded": True,
             "C2_layer_sha_matches_inventory": sha(layer_p) == inv.get("rgba_sha256"),
             "C3_foreground_matches_inventory": total == inv.get("foreground_px"),
             "C4_render_aligned_shape": False,
             "C5_per_component_report": False, "C6_per_band_report": False,
             "C7_missing_clusters_overlay": False,
             "C8_semantic_group_map_available": False,
             "C9_uv_atlas_verified": False,
             "C10_real_base3d_coverage_ge_98": bool(args.base3d_coverage is not None and args.base3d_coverage >= 98)}
    data = {"schema": "trazo.marks_r7_audit/2", "tool": "TrazoMarks v0.2", "layer": rel(layer_p), "inventory": rel(inv_p),
            "render": rel(render_p), "zone_y0": args.y0, "zone_width": w, "zone_height": h,
            "layer_sha256": sha(layer_p), "inventory_sha256": sha(inv_p), "render_sha256": sha(render_p) if render_p.exists() else None,
            "tolerance_mean_rgb": args.tol, "foreground_px": total, "all_marks_included": inv.get("all_marks_included"),
            "filters_applied": inv.get("filters_applied"), "visual_groups_declared": inv.get("visual_groups", []),
            "application_status_inventory": inv.get("application_status")}
    if render is None or render.shape[0] < args.y0 + h or render.shape[1] < w:
        data.update({"status": "RENDER_NO_ALINEADO", "cases": cases}); out_p.parent.mkdir(parents=True, exist_ok=True); out_p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"); raise SystemExit(2)
    cases["C4_render_aligned_shape"] = True
    crop = render[args.y0:args.y0 + h, :w, :3]; original = layer[:, :, :3]
    diff = np.abs(crop.astype(np.int16) - original.astype(np.int16)).mean(axis=2)
    present = fg & (diff <= args.tol); missing = fg & ~present
    n_present = int(present.sum()); n_missing = int(missing.sum()); coverage = n_present / total if total else 0.0
    # componentes conectados del foreground (marcas/zonas reales de la capa)
    ncomp, lab, stats, cents = cv2.connectedComponentsWithStats(fg.astype(np.uint8), 8)
    comps = []
    for ci in range(1, ncomp):
        m = lab == ci; area = int(m.sum()); ok = int((m & present).sum()); miss = area - ok
        x, y, bw, bh, _ = [int(v) for v in stats[ci]]
        comps.append({"id": ci, "foreground_px": area, "present_px": ok, "missing_px": miss,
                      "coverage_percent": round(100 * ok / area, 3) if area else None,
                      "bbox_xywh_layer": [x, y, bw, bh], "centroid_xy": [round(float(cents[ci][0]), 2), round(float(cents[ci][1]), 2)]})
    comps.sort(key=lambda c: -c["foreground_px"]); data["components"] = comps
    cases["C5_per_component_report"] = len(comps) > 0
    # 21 bandas horizontales (cada 5% de la altura de la capa; la última incluye borde)
    bands = []
    for k in range(21):
        y0 = int(round(k * (h - 1) / 20)); y1 = int(round((k + 1) * (h - 1) / 20)) + (1 if k == 20 else 0)
        y1 = min(h, y1); b = np.zeros_like(fg); b[y0:y1] = fg[y0:y1]
        tot = int(b.sum()); ok = int((b & present).sum())
        bands.append({"index": k, "y0": y0, "y1": y1, "foreground_px": tot, "present_px": ok, "missing_px": tot - ok,
                      "coverage_percent": round(100 * ok / tot, 3) if tot else None})
    data["bands"] = bands; cases["C6_per_band_report"] = len(bands) == 21
    # cúmulos de faltantes: componentes conectados de missing (puede haber muchos pequeños)
    nmiss, mlab, mstats, mcent = cv2.connectedComponentsWithStats(missing.astype(np.uint8), 8)
    missclusters = []
    for ci in range(1, nmiss):
        x, y, bw, bh, area = [int(v) for v in mstats[ci]]
        missclusters.append({"area_px": area, "bbox_xywh_layer": [x, y, bw, bh],
                             "centroid_xy": [round(float(mcent[ci][0]), 2), round(float(mcent[ci][1]), 2)]})
    missclusters.sort(key=lambda c: -c["area_px"]); data["missing_clusters"] = missclusters[:20]
    # grupos visuales: solo si el usuario suministra mapas espaciales reales; nunca se inventan
    group_masks_p = Path(args.group_masks) if args.group_masks else None
    if group_masks_p and not group_masks_p.is_absolute(): group_masks_p = ROOT / group_masks_p
    if group_masks_p and group_masks_p.exists():
        try:
            z = np.load(group_masks_p, allow_pickle=True); groups = {}
            for k in z.files:
                gm = np.asarray(z[k], dtype=bool)
                if gm.shape != fg.shape: gm = cv2.resize(gm.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST).astype(bool)
                b = gm & fg; tot = int(b.sum()); ok = int((b & present).sum())
                groups[k] = {"foreground_px": tot, "present_px": ok, "missing_px": tot - ok,
                             "coverage_percent": round(100 * ok / tot, 3) if tot else None}
            data["semantic_groups"] = {"file": rel(group_masks_p), "source": "suministrado por usuario", "groups": groups}
            cases["C8_semantic_group_map_available"] = bool(groups) and all(v["foreground_px"] > 0 for v in groups.values())
        except Exception as e:
            data["semantic_groups"] = {"status": "ERROR", "error": repr(e)}
    else:
        data["semantic_groups"] = {"status": "PENDIENTE_SIN_MAPEO", "declared": inv.get("visual_groups", []),
                                    "note": "La capa solo trae una máscara global; v0.2 no asigna nombres visuales a regiones sin mapa espacial real. Se reportan componentes y bandas; el mapa semántico queda pendiente."}
    # atlas UV opcional: mismo contrato de layout que la capa de marcas; no se asume que un render sea un atlas UV
    uv_p = Path(args.uv_atlas) if args.uv_atlas else None
    if uv_p and not uv_p.is_absolute(): uv_p = ROOT / uv_p
    if uv_p and uv_p.exists():
        atlas = cv2.imread(str(uv_p), cv2.IMREAD_UNCHANGED)
        if atlas is None or atlas.shape[:2] != (h, w): data["uv_atlas"] = {"status": "INVALIDO_SHAPE", "file": rel(uv_p)}
        else:
            if atlas.ndim == 2: at = atlas[:, :, None]
            elif atlas.shape[2] == 4:
                afg = atlas[:, :, 3] > 127; at = atlas[:, :, :3]
                uvdiff = np.abs(at.astype(np.int16) - original.astype(np.int16)).mean(axis=2)
                ok = int((fg & afg & (uvdiff <= args.tol)).sum()); cov = 100 * ok / total
                data["uv_atlas"] = {"status": "EVALUADO_MISMO_LAYOUT", "file": rel(uv_p), "present_px": ok,
                                     "foreground_px": total, "coverage_percent": round(cov, 3),
                                     "note": "atlas marcado como misma geometría/layout que la capa de marcas; no sustituye la verificación en la malla real"}
                cases["C9_uv_atlas_verified"] = cov >= 98.0
            else: data["uv_atlas"] = {"status": "SIN_ALPHA_NO_VERIFICABLE", "file": rel(uv_p)}
    else:
        data["uv_atlas"] = {"status": "PENDIENTE_SIN_ATLAS_UV", "note": "No hay atlas UV/malla suministrado que corresponda a la capa; no se afirma aplicación a UV"}
    # overlay diagnóstico con cajas de faltantes
    ov = np.zeros((h, w, 3), np.uint8); ov[fg] = (0, 0, 90); ov[missing] = (0, 0, 245); ov[present] = (0, 210, 0)
    for c in missclusters[:8]:
        x, y, bw, bh = c["bbox_xywh_layer"]; cv2.rectangle(ov, (x, y), (x + bw - 1, y + bh - 1), (0, 165, 255), 1)
    if ov_p.parent.exists(): cv2.imwrite(str(ov_p), ov)
    cases["C7_missing_clusters_overlay"] = ov_p.exists()
    data["overlay"] = rel(ov_p)
    data["coverage_percent"] = round(100 * coverage, 3); data["present_px"] = n_present; data["missing_px"] = n_missing
    data["base3d_coverage_percent"] = None if args.base3d_coverage is None else round(float(args.base3d_coverage), 3)
    data["thresholds"] = {"diagnostic_coverage_percent": 98.0, "final_r7_requires_all_marks": True,
                          "note": "98% es umbral diagnóstico v0.1/v0.2; R7 exige todas las marcas y verificación en la malla, no 98% como aprobación"}
    data["cases"] = cases; data["success_percent"] = round(100 * sum(cases.values()) / len(cases), 1)
    hard = ["C1_layer_inventory_loaded", "C2_layer_sha_matches_inventory", "C3_foreground_matches_inventory", "C4_render_aligned_shape"]
    if not all(cases[k] for k in hard): status = "ERROR_BASE_INVALIDA"
    elif not cases["C8_semantic_group_map_available"] or not cases["C9_uv_atlas_verified"] or not cases["C10_real_base3d_coverage_ge_98"]:
        status = "DIAGNOSTICO_POR_COMPONENTES_Y_BANDAS / R7 APLICACION Y UV PENDIENTES"
    else: status = "R7_EVALUADO_EN_ATLAS_Y_BASE"
    data["status"] = status; data["decision"] = "NO_DECLARAR_R7_APLICADO_HASTA_MALLA_UV_REAL" if not (cases["C9_uv_atlas_verified"] and cases["C10_real_base3d_coverage_ge_98"]) else "R7_EVALUADO"
    out_p.parent.mkdir(parents=True, exist_ok=True); out_p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("TRAZOMARKS_V2_OK", json.dumps({"coverage_percent": data["coverage_percent"], "components": len(comps),
                                              "bands": len(bands), "missing_clusters": len(missclusters),
                                              "success_percent": data["success_percent"], "status": status}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
