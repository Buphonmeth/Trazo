#!/usr/bin/env python3
"""T2 v2 Paso 1: observaciones 2D enriquecidas derivadas del render GT.

Para cada una de las 72 vistas del banco v1 (solo lectura) guarda:
  - cobertura suave alpha del render, sin binarizar;
  - todos los contornos ordenados externos/internos (findContours);
  - 256 landmarks anonimos de frontera equiespaciados por longitud de arco
    sobre el contorno externo principal;
  - barrido a 101 alturas del bbox con todos los intervalos de foreground.

No usa parametros verdaderos como feature de entrada: deriva observaciones 2D
del render/mascara. No modifica banco, estimador v1, T3 ni app.

Uso:
  python tools/trazo_build_observations_v2.py \
    --out-dir docs/references/motor_proporciones/observaciones_v2
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "docs/references/motor_proporciones/benchmark_v01"
EXPECTED_T3_SHA = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH_MANIFEST_SHA = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
N_LANDMARKS = 256
N_SCAN_HEIGHTS = 101
CONTOUR_SCALE = 4
LANDS_THRESH = 0.999
LANDMARK_DIST_THRESH_PX = 1.5


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(p.resolve()).replace("\\", "/")


def runs_of_row(row: np.ndarray):
    # intervalos inclusivos [x0,x1] de True
    a = np.r_[False, row.astype(bool), False].astype(np.int8)
    d = np.diff(a)
    starts = np.where(d == 1)[0]
    ends = np.where(d == -1)[0] - 1
    return starts.astype(np.int32), ends.astype(np.int32)


def closed_arc_sample(pts: np.ndarray, n: int):
    """Remuestrea un poligono cerrado a n puntos equiespaciados por arco."""
    p = pts.reshape(-1, 2).astype(np.float64)
    closed = np.vstack([p, p[0]])
    seg = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    cum = np.r_[0.0, np.cumsum(seg)]
    total = float(cum[-1])
    if total <= 0:
        raise ValueError("contorno de longitud nula")
    targets = np.arange(n, dtype=np.float64) * (total / n)
    idx = np.searchsorted(cum, targets, side="right") - 1
    idx = np.clip(idx, 0, len(seg) - 1)
    t = (targets - cum[idx]) / np.maximum(seg[idx], 1e-12)
    out = closed[idx] + t[:, None] * (closed[idx + 1] - closed[idx])
    return out.astype(np.float32), total, float(total / n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="docs/references/motor_proporciones/observaciones_v2")
    args = ap.parse_args()
    outdir = Path(args.out_dir)
    outdir = outdir if outdir.is_absolute() else ROOT / outdir
    data_dir = outdir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    bench_manifest_path = BENCH / "BENCHMARK_MANIFEST.json"
    if sha(bench_manifest_path) != EXPECTED_BENCH_MANIFEST_SHA:
        raise SystemExit("BENCH_MANIFEST_CAMBIADO")
    manifest = json.loads(bench_manifest_path.read_text(encoding="utf-8"))
    t3_path = ROOT / manifest["source"]["blend"]
    if sha(t3_path) != EXPECTED_T3_SHA:
        raise SystemExit("T3_CAMBIADO")

    rows = []
    validation = []
    t0 = datetime.now(timezone.utc)
    for v in manifest["views"]:
        cid = v["case_id"]
        src = ROOT / v["render_rgba"]
        rgba = np.asarray(Image.open(src).convert("RGBA"))
        if rgba.shape != (768, 512, 4):
            raise SystemExit(f"FORMA_INESPERADA {cid} {rgba.shape}")
        H, W = rgba.shape[:2]
        alpha = rgba[:, :, 3].copy()
        soft = alpha
        mask = alpha > 127
        if int(mask.sum()) == 0:
            raise SystemExit("MASCARA_VACIA " + cid)
        mu = (mask.astype(np.uint8)) * 255

        # Contornos a escala 4x sobre la máscara nearest: permite reconstruir el
        # borde subpíxel sin perder la fina capa de píxeles de frontera que
        # drawContours a 1x no reproduce. Se guardan en coordenadas de imagen
        # original (divididas por CONTOUR_SCALE), con densidad de contorno ×4.
        K = CONTOUR_SCALE
        mu_big = cv2.resize(mu, (W * K, H * K), interpolation=cv2.INTER_NEAREST)
        contours, hierarchy = cv2.findContours(mu_big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if hierarchy is None:
            raise SystemExit("SIN_JERARQUIA " + cid)
        h = hierarchy[0]
        # Clasificar antes de reordenar.
        records = []
        for i, cnt in enumerate(contours):
            cnt_xy = cnt.reshape(-1, 2).astype(np.float32)
            records.append(
                {
                    "i": i,
                    "cnt": cnt_xy / float(K),
                    "cnt_big": np.rint(cnt_xy).astype(np.int32),
                    "hole": bool(h[i][3] != -1),
                    "area": float(cv2.contourArea(cnt)) / float(K * K),
                    "perimeter": float(cv2.arcLength(cnt, True)) / float(K),
                }
            )
        # Externos por area descendente; luego huecos.
        records.sort(key=lambda r: (1 if r["hole"] else 0, -r["area"]))
        outer = [r for r in records if not r["hole"]]
        if not outer:
            raise SystemExit("SIN_CONTORNO_EXTERNO " + cid)
        main = outer[0]
        landmarks, total_len, spacing = closed_arc_sample(main["cnt"], N_LANDMARKS)

        # Distancia de cada landmark a la frontera de la mascara.
        er = cv2.erode(mu, np.ones((3, 3), np.uint8), iterations=1)
        boundary = (mu > 0) & (er == 0)
        dist = cv2.distanceTransform((~boundary).astype(np.uint8), cv2.DIST_L2, 5)
        xi = np.clip(np.rint(landmarks[:, 0]).astype(int), 0, W - 1)
        yi = np.clip(np.rint(landmarks[:, 1]).astype(int), 0, H - 1)
        landmark_boundary_dist = dist[yi, xi].astype(float)
        landmark_boundary_max = float(landmark_boundary_dist.max())
        # Reconstruccion con contornos en rejilla ×K; downsample por área.
        recon_big = np.zeros((H * K, W * K), np.uint8)
        for r in outer:
            cv2.drawContours(recon_big, [r["cnt_big"].reshape(-1, 1, 2)], -1, 255, thickness=cv2.FILLED)
        for r in records:
            if r["hole"]:
                cv2.drawContours(recon_big, [r["cnt_big"].reshape(-1, 1, 2)], -1, 0, thickness=cv2.FILLED)
        recon = cv2.resize(recon_big, (W, H), interpolation=cv2.INTER_AREA)
        inter = int(np.logical_and(recon > 127, mask).sum())
        union = int(np.logical_or(recon > 127, mask).sum())
        contour_iou = float(inter / union)

        # Barrido a 101 alturas del bbox visible; se guardan TODOS los intervalos.
        ys, xs = np.where(mask)
        y0, y1 = int(ys.min()), int(ys.max())
        x0, x1 = int(xs.min()), int(xs.max())
        scan_y = np.rint(np.linspace(y0, y1, N_SCAN_HEIGHTS)).astype(np.int32)
        run_x0 = []
        run_x1 = []
        run_offsets = [0]
        recon_scan = np.zeros((H, W), dtype=bool)
        for y in scan_y:
            a, b = runs_of_row(mask[int(y)])
            run_x0.append(a)
            run_x1.append(b)
            run_offsets.append(run_offsets[-1] + len(a))
            for s, e in zip(a, b):
                recon_scan[int(y), int(s) : int(e) + 1] = True
        # Verificar que las filas no muestreadas no tengan foreground no cubierto
        # (solo se exige reconstruccion en las filas de barrido).
        scan_match = np.array_equal(recon_scan[scan_y], mask[scan_y])
        scan_covered_rows = int(mask[~np.isin(np.arange(H), scan_y)].sum())
        # Si hay foreground en filas intermedias, el barrido de 101 alturas no
        # reconstruye toda la imagen; se reporta y no se afirma reconstruccion total.
        run_x0 = np.concatenate(run_x0) if run_x0 else np.zeros(0, np.int32)
        run_x1 = np.concatenate(run_x1) if run_x1 else np.zeros(0, np.int32)
        run_offsets = np.asarray(run_offsets, np.int32)
        # Reconstruccion total con barrido: usar todos los intervalos en cada
        # fila muestreada solo cubre esas filas. Para la reconstruccion exacta de
        # toda la mascara se guardan tambien los intervalos de TODAS las filas.
        full_offsets = [0]
        full_x0 = []
        full_x1 = []
        for y in range(H):
            a, b = runs_of_row(mask[y])
            full_x0.append(a)
            full_x1.append(b)
            full_offsets.append(full_offsets[-1] + len(a))
        full_x0 = np.concatenate(full_x0).astype(np.int32)
        full_x1 = np.concatenate(full_x1).astype(np.int32)
        full_offsets = np.asarray(full_offsets, np.int32)
        recon_full = np.zeros((H, W), dtype=bool)
        for y in range(H):
            for s, e in zip(full_x0[full_offsets[y] : full_offsets[y + 1]], full_x1[full_offsets[y] : full_offsets[y + 1]]):
                recon_full[y, int(s) : int(e) + 1] = True
        runs_exact = bool(np.array_equal(recon_full, mask))

        # Contornos empaquetados ragged.
        contour_points = np.concatenate([r["cnt"].reshape(-1, 2) for r in records], axis=0).astype(np.float32) if records else np.zeros((0, 2), np.float32)
        contour_offsets = [0]
        contour_hole = []
        contour_area = []
        contour_perimeter = []
        for r in records:
            contour_offsets.append(contour_offsets[-1] + len(r["cnt"]))
            contour_hole.append(r["hole"])
            contour_area.append(r["area"])
            contour_perimeter.append(r["perimeter"])
        out_npz = data_dir / f"{cid}.npz"
        np.savez_compressed(
            out_npz,
            soft_coverage=alpha,
            silhouette_mask=mask.astype(np.uint8),
            contour_points=contour_points,
            contour_offsets=np.asarray(contour_offsets, np.int32),
            contour_is_hole=np.asarray(contour_hole, bool),
            contour_area=np.asarray(contour_area, np.float32),
            contour_perimeter=np.asarray(contour_perimeter, np.float32),
            contour_scale=np.int32(K),
            main_contour_index=np.int32(0),
            boundary_landmarks_xy=landmarks,
            boundary_landmark_arc_spacing_px=np.float32(spacing),
            boundary_landmark_total_arc_px=np.float32(total_len),
            boundary_landmark_boundary_dist_px=landmark_boundary_dist.astype(np.float32),
            scan_y=scan_y,
            scan_run_offsets=run_offsets,
            scan_run_x0=run_x0,
            scan_run_x1=run_x1,
            full_row_offsets=full_offsets,
            full_run_x0=full_x0,
            full_run_x1=full_x1,
        )
        partial_px = int(((alpha > 0) & (alpha < 255)).sum())
        row = {
            "case_id": cid,
            "state_id": v["state_id"],
            "azimuth_deg": int(v["azimuth_deg"]),
            "split": v["split"],
            "source_rgba": rel(src),
            "source_rgba_sha256": sha(src),
            "observation_npz": rel(out_npz),
            "observation_sha256": sha(out_npz),
            "resolution": [W, H],
            "foreground_px": int(mask.sum()),
            "soft_partial_px_1_to_254": partial_px,
            "n_contours": len(records),
            "n_outer_contours": len(outer),
            "n_holes": len(records) - len(outer),
            "contour_scale": K,
            "main_contour_area_px": round(main["area"], 3),
            "main_contour_length_px": round(total_len, 3),
            "landmark_count": N_LANDMARKS,
            "landmark_arc_spacing_px": round(spacing, 6),
            "landmark_boundary_dist_max_px": round(landmark_boundary_max, 6),
            "contour_reconstruction_iou": round(contour_iou, 8),
            "scan_rows": N_SCAN_HEIGHTS,
            "scan_intervals_total": int(len(run_x0)),
            "scan_only_exact_on_sampled_rows": bool(scan_match),
            "full_rows": H,
            "full_intervals_total": int(len(full_x0)),
            "full_runs_reconstruct_mask_exact": runs_exact,
        }
        rows.append(row)
        print("OBS_BUILT", cid, "contours", len(records), "landmarks", N_LANDMARKS, "iou_contour", round(contour_iou, 6), "landmax", round(landmark_boundary_max, 4), flush=True)

    elapsed = round((datetime.now(timezone.utc) - t0).total_seconds(), 2)

    # Visual: contorno principal + landmarks anonimos sobre el render compuesto.
    demo_ids = ["S00_base__az000", "S01_cintura_ancha__az060", "S02_caderas_llenas__az090", "S03_piernas_llenas__az180"]
    tiles = []
    for cid in demo_ids:
        r = next(x for x in rows if x["case_id"] == cid)
        rgba = np.asarray(Image.open(ROOT / r["source_rgba"]).convert("RGBA"))
        a = rgba[:, :, 3:4].astype(np.float32) / 255.0
        bg = np.array([28, 34, 44], np.float32)[None, None, :]
        rgb = np.clip(rgba[:, :, :3].astype(np.float32) * a + bg * (1 - a), 0, 255).astype(np.uint8)
        # OpenCV BGR
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        p = np.load(ROOT / r["observation_npz"])
        pts = p["contour_points"][p["contour_offsets"][0] : p["contour_offsets"][1]]
        # contorno principal en verde/amarillo, landmarks en rojo
        pts_i = np.rint(pts).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(bgr, [pts_i], True, (40, 230, 255), 1, cv2.LINE_AA)
        for x, y in p["boundary_landmarks_xy"]:
            cv2.circle(bgr, (int(round(float(x))), int(round(float(y)))), 2, (40, 60, 255), -1, cv2.LINE_AA)
        cv2.putText(bgr, cid, (10, 742), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (238, 242, 248), 1, cv2.LINE_AA)
        tiles.append(bgr)
    if len(tiles) == 4:
        sheet = cv2.vconcat([cv2.hconcat(tiles[0:2]), cv2.hconcat(tiles[2:4])])
        cv2.imwrite(str(outdir / "DEMO_CONTORNO_LANDMARKS.png"), sheet)

    manifest_out = {
        "schema": "trazo.observations_v2/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_benchmark_manifest": rel(bench_manifest_path),
        "source_benchmark_manifest_sha256": sha(bench_manifest_path),
        "t3_source_sha256": EXPECTED_T3_SHA,
        "method": "Observacion 2D derivada del render GT: cobertura alpha sin binarizar, contornos findContours ordenados a escala 4x para reconstruccion subpixel, 256 landmarks anonimos equidistantes por arco, barrido de intervalos por fila.",
        "parameters": {"n_landmarks": N_LANDMARKS, "n_scan_heights": N_SCAN_HEIGHTS, "contour_scale": CONTOUR_SCALE, "binarization_threshold_for_binary_mask": 127, "soft_coverage": "alpha original 8-bit sin modificar", "semantic_landmark_labels": "NO_ASIGNADOS; los landmarks son anonimos de frontera"},
        "summary": {"views": len(rows), "total_landmarks": len(rows) * N_LANDMARKS, "contours_total": sum(r["n_contours"] for r in rows), "holes_total": sum(r["n_holes"] for r in rows), "min_soft_partial_px": min(r["soft_partial_px_1_to_254"] for r in rows), "mean_contour_reconstruction_iou": float(np.mean([r["contour_reconstruction_iou"] for r in rows])), "max_landmark_boundary_dist_px": max(r["landmark_boundary_dist_max_px"] for r in rows), "all_full_runs_exact": bool(all(r["full_runs_reconstruct_mask_exact"] for r in rows)), "demo": rel(outdir / "DEMO_CONTORNO_LANDMARKS.png")},
        "views": rows,
        "limits": ["Sigue siendo observacion de silueta derivada de la imagen 2D; todavia no contiene landmarks semanticos con nombre ni retícula interna visible; C1 sigue parcial hasta completar esas señales.", "No usa el parametro verdadero de morph como feature: la observacion se deriva del render/mascara.", "No valida R1-R6/R7 ni measurement_fit; T3 es activo de desarrollo no aprobado.", "El barrido a 101 alturas es una firma de contorno en esas filas; la reconstruccion exacta completa usa todos los intervalos de las 768 filas."],
        "elapsed_s": elapsed,
    }
    manifest_path = outdir / "OBSERVATION_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest_out, ensure_ascii=False, indent=2), encoding="utf-8")

    # Validacion independiente de las propiedades O1-O6 a partir de lo escrito.
    checks = {}
    o1 = (
        len(rows) == 72
        and len({r["case_id"] for r in rows}) == 72
        and all(r["resolution"] == [512, 768] and r["foreground_px"] > 0 for r in rows)
        and all((ROOT / r["source_rgba"]).exists() and sha(ROOT / r["source_rgba"]) == r["source_rgba_sha256"] for r in rows)
        and sha(t3_path) == EXPECTED_T3_SHA
        and sha(bench_manifest_path) == EXPECTED_BENCH_MANIFEST_SHA
    )
    checks["O1_fuentes_y_tamano"] = {"pass": bool(o1), "views": len(rows), "target_resolution": [512, 768], "foreground_nonempty": all(r["foreground_px"] > 0 for r in rows), "t3_sha_ok": sha(t3_path) == EXPECTED_T3_SHA, "bench_manifest_sha_ok": sha(bench_manifest_path) == EXPECTED_BENCH_MANIFEST_SHA}
    o2 = all(r["contour_reconstruction_iou"] >= LANDS_THRESH for r in rows)
    checks["O2_contorno_reconstruye_mascara"] = {"pass": bool(o2), "iou_threshold": LANDS_THRESH, "min_iou": min(r["contour_reconstruction_iou"] for r in rows), "mean_iou": float(np.mean([r["contour_reconstruction_iou"] for r in rows])), "max_iou": max(r["contour_reconstruction_iou"] for r in rows)}

    # O3 requiere abrir cada npz y verificar cantidad, cierre/orden y distancias.
    land_counts_ok = True
    land_dist_max = 0.0
    spacing_err_max = 0.0
    cyclic_ok = True
    for r in rows:
        q = np.load(ROOT / r["observation_npz"])
        lm = q["boundary_landmarks_xy"]
        if lm.shape != (N_LANDMARKS, 2) or not np.isfinite(lm).all():
            land_counts_ok = False
            continue
        # Distancia euclidea entre muestras consecutivas: comparar con spacing
        # como diagnostico de uniformidad; el muestreo por arco se verifica por
        # construccion y el maximo error de distancia a frontera por O3.
        seg = np.linalg.norm(np.roll(lm, -1, axis=0) - lm, axis=1)
        spacing_err_max = max(spacing_err_max, float(np.max(np.abs(seg - r["landmark_arc_spacing_px"]))))
        land_dist_max = max(land_dist_max, float(q["boundary_landmark_boundary_dist_px"].max()))
        # recorre el poligono sin saltos > 2*spacing+2
        cyclic_ok = cyclic_ok and bool((seg < 2.0 * r["landmark_arc_spacing_px"] + 2.0).all() and (seg > 0).all())
    o3 = land_counts_ok and cyclic_ok and land_dist_max <= LANDMARK_DIST_THRESH_PX
    checks["O3_landmarks_anonimos_frontera"] = {"pass": bool(o3), "count_per_view": N_LANDMARKS, "count_ok": land_counts_ok, "cyclic_order_ok": cyclic_ok, "max_point_distance_to_boundary_px": round(land_dist_max, 6), "threshold_px": LANDMARK_DIST_THRESH_PX, "max_chord_vs_arc_spacing_diff_px": round(spacing_err_max, 6), "note": "equiespaciamiento por arco se usa al generar; el diagnostico de cuerdas puede ser menor en zonas curvas."}
    o4 = all(r["soft_partial_px_1_to_254"] > 0 for r in rows)
    checks["O4_cobertura_suave"] = {"pass": bool(o4), "views_with_intermediate_alpha": sum(1 for r in rows if r["soft_partial_px_1_to_254"] > 0), "min_partial_px": min(r["soft_partial_px_1_to_254"] for r in rows), "max_partial_px": max(r["soft_partial_px_1_to_254"] for r in rows)}
    o5 = all(r["full_runs_reconstruct_mask_exact"] for r in rows)
    checks["O5_barrido_intervalos"] = {"pass": bool(o5), "views_exact": sum(1 for r in rows if r["full_runs_reconstruct_mask_exact"]), "full_rows": 768, "scan_heights": N_SCAN_HEIGHTS, "scan_only_exact_on_sampled_rows": all(r["scan_only_exact_on_sampled_rows"] for r in rows), "note": "la reconstruccion exacta usa TODAS las filas; el barrido de 101 alturas es una firma adicional."}
    # O6 hashes y dimensiones.
    all_hash = True
    all_shapes = True
    for r in rows:
        p = ROOT / r["observation_npz"]
        if not p.exists() or sha(p) != r["observation_sha256"]:
            all_hash = False
        q = np.load(p)
        if q["soft_coverage"].shape != (768, 512) or q["silhouette_mask"].shape != (768, 512) or q["boundary_landmarks_xy"].shape != (256, 2) or q["scan_y"].shape != (101,):
            all_shapes = False
    o6 = bool(all_hash and all_shapes and len(rows) == 72 and sha(manifest_path) != "")
    checks["O6_manifiesto_y_hashes"] = {"pass": bool(o6), "observations": len(rows), "all_npz_hashes_match": all_hash, "shapes_ok": all_shapes, "manifest_sha256": sha(manifest_path)}
    result = "PASA" if all(c["pass"] for c in checks.values()) else "FALLA"
    val = {"schema": "trazo.observations_v2.validation/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": result, "checks_passed": sum(1 for c in checks.values() if c["pass"]), "checks_total": len(checks), "checks": checks}
    (outdir / "VALIDACION_OBSERVACIONES.json").write_text(json.dumps(val, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OBSERVATIONS_DONE", json.dumps({"result": result, "checks_passed": val["checks_passed"], "checks_total": val["checks_total"], "views": len(rows), "landmarks": len(rows) * N_LANDMARKS, "elapsed_s": elapsed}, ensure_ascii=False), flush=True)
    return 0 if result == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
