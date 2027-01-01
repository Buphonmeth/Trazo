#!/usr/bin/env python3
"""Valida y empaqueta el banco sintetico 3D<->2D de la Parte 1 (T1).

Requiere numpy, opencv y Pillow. Ejecutar con el Python del runtime que los tenga:
  python tools/trazo_proportion_benchmark_validate.py \
    --bench-dir docs/references/motor_proporciones/benchmark_v01

Lee RAW_INDEX.json generado por blender_proportion_benchmark.py. NO modifica
renders, proyecciones ni el .blend fuente. Escribe mascaras, overlays de
reticula, contact sheet, BENCHMARK_VALIDATION.json y BENCHMARK_MANIFEST.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SOURCE_SHA256 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_STATE_IDS = [
    "S00_base",
    "S01_cintura_ancha",
    "S02_caderas_llenas",
    "S03_piernas_llenas",
    "S04_torso_superior_reducido",
    "S05_global_compacto",
]
EXPECTED_AZIMUTHS = list(range(0, 360, 30))
EXPECTED_FIT = [0, 60, 120, 180, 240, 300]
EXPECTED_HOLDOUT = [30, 90, 150, 210, 270, 330]
EXPECTED_W, EXPECTED_H = 512, 768
EXPECTED_KEYS = 82
EXPECTED_VIEWS = 72
RASTER_SCALE = 8
IOU_THRESHOLD = 0.995


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path) -> str:
    p = path.resolve()
    try:
        return str(p.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(p).replace("\\", "/")


def resolve(value: str) -> Path:
    p = Path(value)
    return p if p.is_absolute() else (ROOT / p)


def make_mask_from_projection(xy: np.ndarray, triangles: np.ndarray, W: int, H: int):
    """Cobertura geometrica por triangulos a 8x; downsample area y umbral 0.5."""
    k = RASTER_SCALE
    tri = np.rint(xy.astype(np.float32) * k).astype(np.int32)[triangles]
    big = np.zeros((H * k, W * k), dtype=np.uint8)
    for t in tri:
        cv2.fillPoly(big, [t], 255)
    cov = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    return cov > 0.5, cov


def iou(pred: np.ndarray, gt: np.ndarray):
    inter = int(np.logical_and(pred, gt).sum())
    union = int(np.logical_or(pred, gt).sum())
    return (float(inter / union) if union else None), inter


def bbox(mask: np.ndarray):
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench-dir", default="docs/references/motor_proporciones/benchmark_v01")
    return ap.parse_args()


def main():
    args = parse_args()
    bench = resolve(args.bench_dir).resolve()
    raw_path = bench / "RAW_INDEX.json"
    if not raw_path.exists():
        raise SystemExit(f"Falta {raw_path}; ejecute primero el generador Blender")
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    states = raw["states"]
    views = raw["views"]
    state_ids = [s["id"] for s in states]
    errors = []
    checks = {}

    render_dir = bench / "renders"
    projection_dir = bench / "projections"
    overlay_dir = bench / "overlays"
    gt_mask_dir = bench / "masks_gt"
    pred_mask_dir = bench / "masks_projection"
    for d in (overlay_dir, gt_mask_dir, pred_mask_dir):
        d.mkdir(parents=True, exist_ok=True)

    # C1. Integridad de fuente: misma huella antes, despues y ahora; sin guardar.
    source_path = resolve(raw["source"]["blend"]).resolve()
    sha_now = sha256_file(source_path)
    c1 = (
        raw["source"]["sha256_before"] == EXPECTED_SOURCE_SHA256
        and raw["source"]["sha256_after"] == EXPECTED_SOURCE_SHA256
        and sha_now == EXPECTED_SOURCE_SHA256
        and raw["source"].get("source_saved") is False
        and raw["settings"].get("source_saved") is False
    )
    checks["C1_fuente_intacta"] = {
        "pass": bool(c1),
        "expected_sha256": EXPECTED_SOURCE_SHA256,
        "sha256_raw_before": raw["source"]["sha256_before"],
        "sha256_raw_after": raw["source"]["sha256_after"],
        "sha256_recomputed": sha_now,
        "source_saved": raw["settings"].get("source_saved"),
    }
    if not c1:
        errors.append("C1 fuente alterada o no coincide")

    # C2. Diseno completo: 6 estados x 12 vistas = 72 pares unicos.
    counts_per_state = {sid: sum(1 for v in views if v["state_id"] == sid) for sid in state_ids}
    case_ids = [v["case_id"] for v in views]
    c2 = (
        len(states) == 6
        and len(state_ids) == len(set(state_ids))
        and len(views) == EXPECTED_VIEWS
        and len(set(case_ids)) == EXPECTED_VIEWS
        and all(counts_per_state.get(sid) == 12 for sid in EXPECTED_STATE_IDS)
        and all(raw["shape_key_names"].count(n) == 1 for n in raw["shape_key_names"])
    )
    checks["C2_completitud"] = {
        "pass": bool(c2),
        "n_states": len(states),
        "n_views": len(views),
        "unique_case_ids": len(set(case_ids)),
        "counts_per_state": counts_per_state,
        "expected_pairs": 72,
    }
    if not c2:
        errors.append("C2 faltan estados/vistas o hay duplicados")

    # C3/C6/C7. Revision por vista.
    topo_path = resolve(raw["topology"]["path"])
    topo = np.load(topo_path)
    topo_by_state = {}
    topology_ok = True
    for sid in state_ids:
        ek, tk = f"edges__{sid}", f"triangles__{sid}"
        if ek not in topo.files or tk not in topo.files:
            topology_ok = False
            continue
        topo_by_state[sid] = (topo[ek].astype(np.int32), topo[tk].astype(np.int32))
    view_metrics = []
    images_ok = True
    projections_ok = True
    iou_values = []
    worst = None
    for v in views:
        cid = v["case_id"]
        rpath = resolve(v["render_rgba"])
        ppath = resolve(v["projection_npz"])
        if not rpath.exists() or not ppath.exists():
            images_ok = False
            projections_ok = False
            errors.append(f"Falta archivo de {cid}")
            continue
        rgba = np.asarray(Image.open(rpath).convert("RGBA"))
        W, H = int(rgba.shape[1]), int(rgba.shape[0])
        if v["state_id"] not in topo_by_state:
            images_ok = False
            projections_ok = False
            errors.append(f"Sin topologia para estado {v['state_id']}")
            continue
        edges, triangles = topo_by_state[v["state_id"]]
        alpha = rgba[:, :, 3]
        gt = alpha > 127
        if (W, H) != (EXPECTED_W, EXPECTED_H) or int(gt.sum()) == 0 or int(alpha.max()) < 128:
            images_ok = False
            errors.append(f"Render invalido {cid}: {W}x{H}, alpha_max={int(alpha.max())}, gt={int(gt.sum())}")
        p = np.load(ppath)
        xy = p["vertices_xy"].astype(np.float32)
        depth = p["vertices_depth"].astype(np.float32)
        in_frame = p["vertices_in_frame"].astype(bool)
        finite = bool(np.isfinite(xy).all() and np.isfinite(depth).all())
        expected_n = int(raw["topology"]["evaluated_vertices"])
        shape_ok = xy.shape == (expected_n, 2) and depth.shape == (expected_n,) and in_frame.shape == (expected_n,)
        all_in = bool(in_frame.all()) and bool((xy[:, 0] >= 0).all() and (xy[:, 0] <= W).all() and (xy[:, 1] >= 0).all() and (xy[:, 1] <= H).all())
        if not (finite and shape_ok and all_in and depth.min() > 0):
            projections_ok = False
            errors.append(f"Proyeccion no valida {cid}: finite={finite} shape={shape_ok} in_frame={int(in_frame.sum())}/{expected_n}")
        pred, coverage = make_mask_from_projection(xy, triangles, W, H)
        val_iou, inter = iou(pred, gt)
        iou_values.append(val_iou)
        if worst is None or val_iou < worst["iou"]:
            worst = {"case_id": cid, "iou": val_iou}
        # Guardar mascaras y overlay de reticula.
        gt_path = gt_mask_dir / f"{cid}_mask.png"
        pred_path = pred_mask_dir / f"{cid}_mask.png"
        Image.fromarray((gt.astype(np.uint8) * 255), mode="L").save(gt_path)
        Image.fromarray((pred.astype(np.uint8) * 255), mode="L").save(pred_path)
        # Composicion neutra para previsualizacion; no altera el RGBA fuente.
        af = (alpha.astype(np.float32) / 255.0)[:, :, None]
        bg = np.array([32.0, 38.0, 48.0], dtype=np.float32)[None, None, :]
        comp = np.clip(rgba[:, :, :3].astype(np.float32) * af + bg * (1.0 - af), 0, 255).astype(np.uint8)
        comp_bgr = cv2.cvtColor(comp, cv2.COLOR_RGB2BGR)
        line_img = np.zeros_like(comp_bgr)
        ep = np.rint(xy[edges].reshape(-1, 2, 2)).astype(np.int32)
        # cv2.polylines acepta una lista de contornos; cada arista es un contorno de 2 puntos.
        try:
            cv2.polylines(line_img, list(ep), False, (235, 210, 0), 1, cv2.LINE_AA)
        except Exception:
            line_img = np.zeros_like(comp_bgr)
            for a, b in ep:
                cv2.line(line_img, tuple(map(int, a)), tuple(map(int, b)), (235, 210, 0), 1, cv2.LINE_AA)
        line_mask = line_img.max(axis=2) > 0
        wire = comp_bgr.copy()
        wire[line_mask] = (0.48 * comp_bgr[line_mask] + 0.52 * line_img[line_mask]).astype(np.uint8)
        overlay_path = overlay_dir / f"{cid}_wireframe.png"
        cv2.imwrite(str(overlay_path), wire)
        view_metrics.append(
            {
                "case_id": cid,
                "state_id": v["state_id"],
                "azimuth_deg": int(v["azimuth_deg"]),
                "split": v["split"],
                "size": [W, H],
                "alpha_nonzero_px": int((alpha > 0).sum()),
                "alpha_gt127_px": int(gt.sum()),
                "projected_mask_px": int(pred.sum()),
                "intersection_px": inter,
                "xor_px": int(np.logical_xor(pred, gt).sum()),
                "iou_render_alpha_vs_projected_mesh": round(float(val_iou), 8),
                "bbox_alpha": bbox(gt),
                "bbox_projection": bbox(pred),
                "all_vertices_in_frame": all_in,
                "in_frame_vertices": int(in_frame.sum()),
                "coverage_in_frame": float(in_frame.mean()),
                "finite_projection": finite,
                "gt_mask": rel(gt_path),
                "projection_mask": rel(pred_path),
                "wireframe_overlay": rel(overlay_path),
            }
        )
        print(f"VALIDATE_VIEW {cid} IoU={val_iou:.6f} alphapx={int(gt.sum())} predpx={int(pred.sum())}", flush=True)

    c3 = images_ok and all(x["alpha_gt127_px"] > 0 and x["all_vertices_in_frame"] for x in view_metrics)
    checks["C3_renders_y_encuadre"] = {
        "pass": bool(c3),
        "renders_checked": len(view_metrics),
        "resolution": [EXPECTED_W, EXPECTED_H],
        "all_nonempty_rgba": bool(images_ok),
        "all_vertices_in_frame": bool(all(x["all_vertices_in_frame"] for x in view_metrics)) if view_metrics else False,
        "min_coverage_in_frame": min((x["coverage_in_frame"] for x in view_metrics), default=None),
        "min_alpha_gt127_px": min((x["alpha_gt127_px"] for x in view_metrics), default=None),
    }
    if not c3:
        errors.append("C3 hay renders vacios/fuera de formato o vertices fuera de cuadro")

    tri_counts = {sid: len(topo_by_state[sid][1]) for sid in topo_by_state}
    edge_counts = {sid: len(topo_by_state[sid][0]) for sid in topo_by_state}
    c6 = projections_ok and topology_ok and bool(view_metrics) and all(x["finite_projection"] for x in view_metrics)
    checks["C6_proyecciones_finitas"] = {
        "pass": bool(c6),
        "projections_checked": len(view_metrics),
        "all_finite": bool(all(x["finite_projection"] for x in view_metrics)) if view_metrics else False,
        "evaluated_vertices_expected": int(raw["topology"]["evaluated_vertices"]),
        "evaluated_triangles_per_state": tri_counts,
        "evaluated_edges_per_state": edge_counts,
        "per_state_topologies_present": topology_ok,
    }
    if not c6:
        errors.append("C6 proyecciones no finitas o incompletas")

    c7 = len(iou_values) == EXPECTED_VIEWS and all(i >= IOU_THRESHOLD for i in iou_values)
    checks["C7_silueta_proyectada_vs_alfa"] = {
        "pass": bool(c7),
        "threshold_iou": IOU_THRESHOLD,
        "rasterization": f"triangulos proyectados x{RASTER_SCALE}, downsample INTER_AREA, cobertura>0.5; alpha render>127",
        "views_checked": len(iou_values),
        "mean_iou": round(float(np.mean(iou_values)), 8) if iou_values else None,
        "min_iou": round(float(np.min(iou_values)), 8) if iou_values else None,
        "max_iou": round(float(np.max(iou_values)), 8) if iou_values else None,
        "worst_view": worst,
        "failing_views": [x["case_id"] for x in view_metrics if x["iou_render_alpha_vs_projected_mesh"] < IOU_THRESHOLD],
    }
    if not c7:
        errors.append("C7 alguna silueta proyectada no coincide con alfa (IoU<0.995)")

    # C4. Parametros verdaderos completos y efecto real de cada variante.
    base_vals = raw["baseline_shape_key_values"]
    geometry = np.load(resolve(raw["truth_geometry"]["path"]))
    base_xyz = geometry["S00_base__world_xyz"].astype(np.float64)
    state_effect = []
    c4 = len(base_vals) == EXPECTED_KEYS and "Basis" in base_vals
    for st in states:
        sid = st["id"]
        applied = st["applied_shape_key_values"]
        ok = len(applied) == EXPECTED_KEYS and st["applied_shape_key_count"] == EXPECTED_KEYS
        for k, val in base_vals.items():
            if k in st["overrides_from_baseline"]:
                if abs(float(applied.get(k, -999)) - float(st["overrides_from_baseline"][k])) > 1e-9:
                    ok = False
            else:
                if abs(float(applied.get(k, -999)) - float(val)) > 1e-9:
                    ok = False
        if sid not in st["overrides_from_baseline"] and False:
            pass
        if sid not in raw["truth_geometry"]["arrays"] and (sid + "__world_xyz") not in raw["truth_geometry"]["arrays"]:
            ok = False
        xyz = geometry[sid + "__world_xyz"].astype(np.float64)
        d = np.linalg.norm(xyz - base_xyz, axis=1) if xyz.shape == base_xyz.shape else np.array([0.0])
        if d.max() > 0.001 and sid != "S00_base":
            pass
        elif sid != "S00_base":
            ok = False
        if sid == "S00_base" and d.max() != 0.0:
            ok = False
        state_effect.append(
            {
                "state_id": sid,
                "shape_key_count": len(applied),
                "max_displacement_vs_base_m": float(d.max()),
                "changed_vertices_gt_0p1mm": int((d > 1e-4).sum()),
                "declared_overrides_match": bool(ok),
                "elements_outside_base_m": 0,
            }
        )
        c4 = c4 and ok
    checks["C4_parametros_y_efecto"] = {
        "pass": bool(c4),
        "shape_key_count_per_state": EXPECTED_KEYS,
        "rule": "base identica al vector original del archivo; cada variante cambia solo las claves declaradas y mueve la malla >1 mm; base 0",
        "states": state_effect,
    }
    if not c4:
        errors.append("C4 vector de parametros falso/incompleto o variante sin efecto")

    # C5. Split fit/holdout explicito y disjunto por estado.
    split_ok = True
    split_table = {}
    for sid in state_ids:
        fit = sorted(int(v["azimuth_deg"]) for v in views if v["state_id"] == sid and v["split"] == "fit")
        hold = sorted(int(v["azimuth_deg"]) for v in views if v["state_id"] == sid and v["split"] == "holdout")
        ok = fit == EXPECTED_FIT and hold == EXPECTED_HOLDOUT and not (set(fit) & set(hold)) and len(fit) + len(hold) == 12
        split_table[sid] = {"fit": fit, "holdout": hold, "pass": ok}
        split_ok = split_ok and ok
    checks["C5_fit_holdout"] = {
        "pass": bool(split_ok),
        "expected_fit_az": EXPECTED_FIT,
        "expected_holdout_az": EXPECTED_HOLDOUT,
        "per_state": split_table,
    }
    if not split_ok:
        errors.append("C5 split fit/holdout incorrecto")

    # Contact sheet de vista frontal (az=0) con reticula para inspeccion visual.
    tiles = []
    for sid in EXPECTED_STATE_IDS:
        op = overlay_dir / f"{sid}__az000_wireframe.png"
        if op.exists():
            tiles.append(cv2.imread(str(op), cv2.IMREAD_COLOR))
    contact_sheet_path = None
    if len(tiles) == 6:
        rows = [cv2.hconcat(tiles[0:3]), cv2.hconcat(tiles[3:6])]
        sheet = cv2.vconcat(rows)
        contact_sheet_path = bench / "contact_sheet_estados_az000_wireframe.png"
        cv2.imwrite(str(contact_sheet_path), sheet)
    # Hoja adicional: tres vistas del estado base y dos holdout representativos.
    extra = []
    for sid, az in [("S00_base", 0), ("S00_base", 90), ("S00_base", 180),
                    ("S02_caderas_llenas", 0), ("S04_torso_superior_reducido", 0), ("S05_global_compacto", 0)]:
        op = overlay_dir / f"{sid}__az{az:03d}_wireframe.png"
        if op.exists():
            extra.append(cv2.imread(str(op), cv2.IMREAD_COLOR))
    if len(extra) == 6:
        sheet2 = cv2.vconcat([cv2.hconcat(extra[0:3]), cv2.hconcat(extra[3:6])])
        cv2.imwrite(str(bench / "contact_sheet_reticula_3vistas.png"), sheet2)

    # Evidencia de validacion antes del manifiesto.
    result_code = "PASA" if all(c["pass"] for c in checks.values()) and len(checks) == 7 else "FALLA"
    validation = {
        "schema": "trazo.proportion_benchmark.validation/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "result": result_code,
        "checks_passed": sum(1 for c in checks.values() if c["pass"]),
        "checks_total": len(checks),
        "checks": checks,
        "errors": errors,
        "view_metrics": view_metrics,
        "contact_sheet_estados_az000_wireframe": rel(contact_sheet_path) if contact_sheet_path else None,
    }
    validation_path = bench / "BENCHMARK_VALIDATION.json"
    validation_path.write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")

    # C8. Inventario/hash de todos los artefactos del banco (salvo el propio manifiesto).
    artifact_paths = []
    for v in views:
        for key in ("render_rgba", "projection_npz"):
            artifact_paths.append(resolve(v[key]))
    artifact_paths += sorted(overlay_dir.glob("*.png"))
    artifact_paths += sorted(gt_mask_dir.glob("*.png"))
    artifact_paths += sorted(pred_mask_dir.glob("*.png"))
    for p in (raw_path, topo_path, resolve(raw["truth_geometry"]["path"])):
        artifact_paths.append(p.resolve())
    for name in ("contact_sheet_estados_az000_wireframe.png", "contact_sheet_reticula_3vistas.png"):
        q = bench / name
        if q.exists():
            artifact_paths.append(q.resolve())
    seen = set()
    artifacts = []
    for p in artifact_paths:
        if p in seen or not p.exists() or not p.is_file():
            continue
        seen.add(p)
        artifacts.append({"path": rel(p), "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    hashes_ok = all((resolve(a["path"]).exists() and resolve(a["path"]).stat().st_size == a["bytes"] and sha256_file(resolve(a["path"])) == a["sha256"]) for a in artifacts)
    expected_render_count = sum(1 for a in artifacts if "/renders/" in "/" + a["path"] and a["path"].endswith(".png"))
    c8 = bool(hashes_ok and len(artifacts) >= 72 * 5 and expected_render_count == 72)
    checks["C8_manifiesto_y_artefactos"] = {
        "pass": bool(c8),
        "artifact_count": len(artifacts),
        "renders_count": expected_render_count,
        "all_hashes_recomputed_match": bool(hashes_ok),
        "manifest_note": "El manifiesto no se incluye a si mismo; sus entradas se verifican al releer.",
    }
    validation["checks"] = checks
    validation["checks_passed"] = sum(1 for c in checks.values() if c["pass"])
    validation["checks_total"] = len(checks)
    validation["errors"] = errors
    validation["result"] = "PASA" if all(c["pass"] for c in checks.values()) and len(checks) == 8 else "FALLA"
    validation_path.write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    # La validacion ya es final: ahora si puede entrar con su hash definitivo.
    artifacts.append({"path": rel(validation_path), "bytes": validation_path.stat().st_size, "sha256": sha256_file(validation_path)})

    manifest = {
        "schema": "trazo.proportion_benchmark.manifest/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "part": "Parte 1 — T1 banco sintetico de verdad conocida 3D<->2D",
        "status": "BANCO_SINTETICO_PARTE1_VALIDADO" if validation["result"] == "PASA" else "BANCO_SINTETICO_PARTE1_FALLIDO",
        "source": raw["source"],
        "settings": raw["settings"],
        "baseline_shape_key_values": raw["baseline_shape_key_values"],
        "shape_key_names": raw["shape_key_names"],
        "states": raw["states"],
        "truth_geometry": raw["truth_geometry"],
        "topology": raw["topology"],
        "views": raw["views"],
        "validation": {
            "path": rel(validation_path),
            "result": validation["result"],
            "checks_passed": validation["checks_passed"],
            "checks_total": validation["checks_total"],
            "iou_threshold": IOU_THRESHOLD,
            "iou_mean": checks["C7_silueta_proyectada_vs_alfa"]["mean_iou"],
            "iou_min": checks["C7_silueta_proyectada_vs_alfa"]["min_iou"],
            "iou_worst_view": checks["C7_silueta_proyectada_vs_alfa"]["worst_view"],
            "contact_sheet": rel(contact_sheet_path) if contact_sheet_path else None,
        },
        "artifacts": artifacts,
        "limits": [
            "T3 rigado es activo de desarrollo NO APROBADO; measurement_fit=false, R1-R6 no validados, R7 0/368233.",
            "Las seis variantes son estados sinteticos controlados de morphs existentes; no son personas reales ni una validacion anatomica.",
            "La imagen 2D es un render del mismo T3 con iluminacion/pose fijas y camara ortografica; no es un video real.",
            "La verdad de silueta es el alfa del render de la malla principal; el blanco y negro tiene umbral 127 y las comparaciones usan cobertura subpixel x8.",
            "El banco no estima proporciones ni implementa todavia el cotejador de la Parte 2 ni la app.",
        ],
    }
    manifest_path = bench / "BENCHMARK_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # Releer y comprobar el manifiesto escrito.
    reread = json.loads(manifest_path.read_text(encoding="utf-8"))
    c8b = reread["schema"].endswith("/1") and len(reread["artifacts"]) == len(artifacts) and all(
        resolve(a["path"]).exists() and sha256_file(resolve(a["path"])) == a["sha256"] for a in reread["artifacts"]
    )
    if not c8b:
        print("MANIFEST_REVERIFY_FAILED", flush=True)
        return 2
    checks["C8_manifiesto_y_artefactos"]["pass"] = bool(c8)
    print(
        "BENCH_VALIDATE_DONE",
        json.dumps(
            {
                "result": validation["result"],
                "checks_passed": validation["checks_passed"],
                "checks_total": validation["checks_total"],
                "iou_mean": checks["C7_silueta_proyectada_vs_alfa"]["mean_iou"],
                "iou_min": checks["C7_silueta_proyectada_vs_alfa"]["min_iou"],
                "manifest": rel(manifest_path),
                "artifacts": len(artifacts),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    return 0 if validation["result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
