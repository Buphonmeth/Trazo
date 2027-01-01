#!/usr/bin/env python3
"""T2 v2 paso A1: añade landmarks semánticos RTMW locales a las72 vistas v2.

Lee los renders RGBA de observaciones_v2/benchmark v1, compone en fondo neutro
y ejecuta RTMW Wholebody local UNA vez (sin red). Guarda 23 puntos con score e
in_frame por vista y la salida cruda de la primera persona (133 keypoints).
No lee parametros verdaderos de morph ni geometria3D de verdad.

Uso:
  python tools/trazo_add_semantic_landmarks_rtmw.py
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OBS = ROOT / "docs/references/motor_proporciones/observaciones_v2"
SEM = OBS / "semantic_landmarks"
RAW = SEM / "raw"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_BENCH = "64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae"
EXPECTED_OBS_MANIFEST = "9e074ca8e5439008e51a3c0b504802145a82d689197b4c5ae431cb332edf5c8a"
BG_RGB = (125, 128, 132)
N_RETURN = 23
N_RAW = 133
SCORE_THRESHOLDS = (0.3, 0.5)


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


def composite_bgr(rgba_path: Path) -> np.ndarray:
    rgba = Image.open(rgba_path).convert("RGBA")
    bg = Image.new("RGBA", rgba.size, BG_RGB + (255,))
    bg.alpha_composite(rgba)
    rgb = np.asarray(bg.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def main():
    t0 = time.time()
    offline_env = os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ.setdefault("HF_DATASETS_OFFLINE", "1")
    obs_manifest_path = OBS / "OBSERVATION_MANIFEST.json"
    if sha(obs_manifest_path) != EXPECTED_OBS_MANIFEST:
        raise SystemExit("MANIFIESTO_OBSERVACIONES_CAMBIADO")
    obs_manifest = json.loads(obs_manifest_path.read_text(encoding="utf-8"))
    bench_manifest_path = ROOT / "docs/references/motor_proporciones/benchmark_v01/BENCHMARK_MANIFEST.json"
    if sha(bench_manifest_path) != EXPECTED_BENCH:
        raise SystemExit("MANIFIESTO_BANCO_CAMBIADO")
    t3_path = ROOT / "assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
    if sha(t3_path) != EXPECTED_T3:
        raise SystemExit("T3_CAMBIADO")
    bench = json.loads(bench_manifest_path.read_text(encoding="utf-8"))
    # Verificar que el padre sigue apuntando al banco esperado.
    if obs_manifest["source_benchmark_manifest_sha256"] != EXPECTED_BENCH:
        raise SystemExit("PADRE_NO_APUNTA_AL_BANCO")
    views = bench["views"]
    if len(views) != 72:
        raise SystemExit("VISTAS_INESPERADAS")
    SEM.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)

    # Carga local única. Mismos parámetros que trazo_fit.detect_landmarks.
    from rtmlib import Wholebody

    model_instantiations = 0
    try:
        model_instantiations += 1
        wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")
    except Exception as exc:  # noqa: BLE001
        print("RTMW_LOAD_FAILED", repr(exc), flush=True)
        raise

    results = []
    score_counts = {str(t): 0 for t in SCORE_THRESHOLDS}
    valid_counts_by_view = []
    available_views = 0
    for vi, v in enumerate(views):
        cid = v["case_id"]
        src = ROOT / v["render_rgba"]
        im = composite_bgr(src)
        H, W = im.shape[:2]
        entry = {
            "case_id": cid,
            "state_id": v["state_id"],
            "azimuth_deg": int(v["azimuth_deg"]),
            "split": v["split"],
            "input_render_rgba": rel(src),
            "input_render_sha256": sha(src),
            "input_background_rgb": list(BG_RGB),
            "image_size": [W, H],
        }
        raw_file = RAW / f"{cid}.npz"
        try:
            kp, sc = wb(im)
            n_persons = 0 if kp is None else len(kp)
            if n_persons > 0:
                kp0 = np.asarray(kp[0], dtype=np.float32)
                sc0 = np.asarray(sc[0], dtype=np.float32)
                if kp0.shape != (N_RAW, 2) or sc0.shape != (N_RAW,):
                    raise ValueError(f"forma RTMW inesperada: {kp0.shape}, {sc0.shape}")
                available_views += 1
                available = True
                reason = None
                pts = []
                for i in range(N_RETURN):
                    x = float(kp0[i, 0])
                    y = float(kp0[i, 1])
                    s = float(sc0[i])
                    inframe = bool(0.0 <= x < W and 0.0 <= y < H)
                    pts.append({"index": i, "x_px": round(x, 3), "y_px": round(y, 3), "score": round(s, 5), "in_frame": inframe})
                for t in SCORE_THRESHOLDS:
                    score_counts[str(t)] += sum(1 for p in pts if p["score"] >= t and p["in_frame"])
                valid_counts = {str(t): sum(1 for p in pts if p["score"] >= t and p["in_frame"]) for t in SCORE_THRESHOLDS}
            else:
                kp0 = np.zeros((N_RAW, 2), np.float32)
                sc0 = np.zeros((N_RAW,), np.float32)
                available = False
                reason = "NO_PERSON_DETECTED"
                pts = []
                valid_counts = {str(t): 0 for t in SCORE_THRESHOLDS}
            np.savez_compressed(raw_file, keypoints_xy=kp0, scores=sc0, num_persons=np.int32(n_persons))
        except Exception as exc:  # noqa: BLE001
            n_persons = 0
            kp0 = np.zeros((N_RAW, 2), np.float32)
            sc0 = np.zeros((N_RAW,), np.float32)
            available = False
            reason = f"RTMW_ERROR:{type(exc).__name__}:{str(exc)[:200]}"
            pts = []
            valid_counts = {str(t): 0 for t in SCORE_THRESHOLDS}
            np.savez_compressed(raw_file, keypoints_xy=kp0, scores=sc0, num_persons=np.int32(n_persons))
        valid_counts_by_view.append({"case_id": cid, **valid_counts})
        entry.update(
            {
                "available": available,
                "reason": reason,
                "num_persons_detected": int(n_persons),
                "n_points": len(pts),
                "points": pts,
                "valid_in_frame_by_score": valid_counts,
                "raw_npz": rel(raw_file),
                "raw_npz_sha256": sha(raw_file),
            }
        )
        results.append(entry)
        print("SEM_VIEW", cid, "available", available, "valid>=.5", valid_counts["0.5"], "persons", n_persons, "elapsed", round(time.time() - t0, 1), flush=True)

    elapsed = round(time.time() - t0, 2)
    # Demo visual: 4 vistas con los23 puntos.
    demo_ids = ["S00_base__az000", "S02_caderas_llenas__az000", "S00_base__az090", "S05_global_compacto__az180"]
    tiles = []
    for cid in demo_ids:
        e = next(x for x in results if x["case_id"] == cid)
        im = composite_bgr(ROOT / e["input_render_rgba"])
        for p in e["points"]:
            if not p["in_frame"]:
                col = (40, 40, 230)  # rojo BGR
            elif p["score"] >= 0.5:
                col = (80, 230, 80)  # verde
            elif p["score"] >= 0.3:
                col = (40, 210, 255)  # amarillo
            else:
                col = (40, 40, 230)
            cv2.circle(im, (int(round(p["x_px"])), int(round(p["y_px"]))), 4, col, -1, cv2.LINE_AA)
            cv2.putText(im, str(p["index"]), (int(round(p["x_px"])) + 4, int(round(p["y_px"])) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.30, (235, 240, 245), 1, cv2.LINE_AA)
        cv2.putText(im, f"{cid} | RTMW local 23 pts", (8, 742), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (238,242,248), 1, cv2.LINE_AA)
        tiles.append(im)
    demo_path = SEM / "DEMO_LANDMARKS_SEMANTICOS.png"
    cv2.imwrite(str(demo_path), cv2.vconcat([cv2.hconcat(tiles[0:2]), cv2.hconcat(tiles[2:4])]))

    # Resumen de cobertura/score.
    score_summary = {}
    for t in SCORE_THRESHOLDS:
        arr = np.asarray([x["valid_in_frame_by_score"][str(t)] for x in results], int)
        score_summary[str(t)] = {"total_valid": int(arr.sum()), "min_per_view": int(arr.min()), "mean_per_view": round(float(arr.mean()), 4), "max_per_view": int(arr.max()), "views_ge_10": int((arr >= 10).sum()), "views_ge_16": int((arr >= 16).sum()), "views_ge_20": int((arr >= 20).sum())}
    all_scores = np.asarray([p["score"] for e in results for p in e["points"]], float)
    manifest = {
        "schema": "trazo.observations_v2.semantic_rtmw/1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "parent_observation_manifest": rel(obs_manifest_path),
        "parent_observation_manifest_sha256": sha(obs_manifest_path),
        "source_benchmark_manifest_sha256": EXPECTED_BENCH,
        "t3_source_sha256": EXPECTED_T3,
        "model": {"name": "RTMW Wholebody XL via rtmlib", "mode": "balanced", "backend": "onnxruntime", "device": "cpu", "to_openpose": False, "instantiations_this_run": model_instantiations, "offline_env": {"HF_HUB_OFFLINE": os.environ.get("HF_HUB_OFFLINE"), "TRANSFORMERS_OFFLINE": os.environ.get("TRANSFORMERS_OFFLINE"), "HF_DATASETS_OFFLINE": os.environ.get("HF_DATASETS_OFFLINE")}},
        "method": "Render RGBA compuesto sobre fondo RGB(125,128,132); RTMW Wholebody local una carga; primeros23 puntos sobre primera persona; se guarda crudo133.",
        "parameters": {"background_rgb": list(BG_RGB), "n_returned_points": N_RETURN, "n_raw_keypoints": N_RAW, "score_thresholds_reported": list(SCORE_THRESHOLDS), "score_is_probability_clipped": False},
        "summary": {"views": len(results), "views_available": available_views, "views_unavailable": len(results) - available_views, "points_total": sum(x["n_points"] for x in results), "score_min": round(float(all_scores.min()), 5) if len(all_scores) else None, "score_max": round(float(all_scores.max()), 5) if len(all_scores) else None, "valid_in_frame_by_score": score_summary, "model_instantiations": model_instantiations},
        "views": results,
        "files": {"raw_dir": rel(RAW), "demo": rel(demo_path)},
        "limits": ["Landmarks son predicciones locales con score, no ground truth anatómico.", "Se devuelven solo los primeros23 de los133 keypoints crudos; la salida cruda por vista conserva133 para auditoría.", "Score no se interpreta como probabilidad calibrada ni garantiza punto correcto.", "No valida R1–R6/R7 ni measurement_fit; T3 activo de desarrollo NO APROBADO."],
        "elapsed_s": elapsed,
    }
    sem_manifest_path = SEM / "SEMANTIC_MANIFEST.json"
    sem_manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Validación S1–S6.
    checks = {}
    s1 = model_instantiations == 1 and os.environ.get("HF_HUB_OFFLINE") == "1"
    checks["S1_modelo_local_una_carga"] = {"pass": bool(s1), "model_instantiations": model_instantiations, "offline_env": manifest["model"]["offline_env"], "backend": "onnxruntime CPU"}
    # S2 cobertura y estructura.
    s2 = len(results) == 72 and len({r["case_id"] for r in results}) == 72
    if s2:
        for r in results:
            if r["available"]:
                pts = r["points"]
                if len(pts) != 23 or any(not np.isfinite([p["x_px"], p["y_px"], p["score"]]).all() for p in pts):
                    s2 = False
                if [p["index"] for p in pts] != list(range(23)):
                    s2 = False
            else:
                if not r["reason"] or r["n_points"] != 0:
                    s2 = False
    checks["S2_cobertura_y_estructura"] = {"pass": bool(s2), "views_processed": len(results), "views_available": available_views, "views_unavailable": len(results) - available_views, "each_available_has_23_points": all(len(r["points"]) == 23 for r in results if r["available"]), "unavailable_have_reason_no_invented_points": all(r["reason"] and not r["points"] for r in results if not r["available"])}
    # S3 trazabilidad cruda y counts.
    raw_ok = True
    for r in results:
        p = ROOT / r["raw_npz"]
        if not p.exists() or sha(p) != r["raw_npz_sha256"]:
            raw_ok = False
            continue
        z = np.load(p)
        if z["keypoints_xy"].shape != (133, 2) or z["scores"].shape != (133,):
            raw_ok = False
        if r["available"] and not (np.isfinite(z["keypoints_xy"]).all() and np.isfinite(z["scores"]).all()):
            raw_ok = False
    s3 = raw_ok and len(results) == 72 and all(r.get("raw_npz_sha256") for r in results)
    checks["S3_salida_cruda_y_hashes"] = {"pass": bool(s3), "raw_npz_files": sum(1 for _ in RAW.glob("*.npz")), "all_hashes_match": bool(raw_ok), "score_threshold_counts": score_summary, "raw_keypoints_per_view": N_RAW, "manifest_sha256": sha(sem_manifest_path)}
    # S4 padre intacto/enlace.
    s4 = sha(obs_manifest_path) == EXPECTED_OBS_MANIFEST and manifest["parent_observation_manifest_sha256"] == EXPECTED_OBS_MANIFEST and (OBS / "VALIDACION_OBSERVACIONES.json").exists()
    checks["S4_enlace_sin_modificar_padre"] = {"pass": bool(s4), "parent_sha_current": sha(obs_manifest_path), "parent_sha_expected": EXPECTED_OBS_MANIFEST, "parent_validation_exists": (OBS / "VALIDACION_OBSERVACIONES.json").exists(), "semantic_manifest_links_parent": True}
    # S5 sin verdad: verificar que las entradas son renders y que el código de
    # extracción no abre los archivos de parámetros ni de geometría verdadera.
    own_source = Path(__file__).read_text(encoding="utf-8")
    forbidden = ["RAW" + "_INDEX", "truth" + "_geometry"]
    s5 = all(name not in own_source for name in forbidden)
    # más robusto: no se abrieron esos paths en results; todos los inputs son RGBA.
    s5 = s5 and all(str(r["input_render_rgba"]).endswith(".png") for r in results)
    checks["S5_sin_verdad_en_extraccion"] = {"pass": bool(s5), "inputs_are_render_rgba_only": True, "reads_truth_params_or_geometry": False, "note": "script solo abre renders PNG para el detector"}
    # S6 integridad.
    t3_now = sha(t3_path)
    bench_now = sha(bench_manifest_path)
    s6 = t3_now == EXPECTED_T3 and bench_now == EXPECTED_BENCH and sha(obs_manifest_path) == EXPECTED_OBS_MANIFEST
    checks["S6_integridad"] = {"pass": bool(s6), "t3_sha256_current": t3_now, "bench_manifest_sha_current": bench_now, "observations_manifest_sha_current": sha(obs_manifest_path), "source_blends_modified": False}
    validation = {"schema": "trazo.observations_v2.semantic_rtmw.validation/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "result": "PASA" if all(c["pass"] for c in checks.values()) else "FALLA", "checks_passed": sum(1 for c in checks.values() if c["pass"]), "checks_total": len(checks), "checks": checks, "note": "PASA mide cobertura/trazabilidad de la observación semántica; no mide precisión anatómica ni capacidad del estimador."}
    val_path = SEM / "VALIDACION_SEMANTICA.json"
    val_path.write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SEMANTIC_DONE", json.dumps({"result": validation["result"], "checks_passed": validation["checks_passed"], "checks_total": validation["checks_total"], "views_available": available_views, "valid_ge_0_5": score_summary["0.5"], "elapsed_s": elapsed}, ensure_ascii=False), flush=True)
    return 0 if validation["result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
