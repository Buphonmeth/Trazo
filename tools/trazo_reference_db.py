#!/usr/bin/env python3
"""Genera la base de datos local de TODAS las imágenes de referencia.

- Escanea docs/references/imagenes (recursivo) y procesa cada imagen con TrazoIntake
  adaptativo local (BiRefNet ONNX CPU + candidatos GrabCut + perfil local).
- No usa Internet, no descarga modelos, no entrena pesos.
- Escribe estado/progreso para el botón único de Inicio y genera:
  docs/references/reference_database/REFERENCE_DB.json
  docs/references/reference_database/REFERENCE_DB.sqlite
  docs/references/reference_database/DB_BUILD_STATUS.json/.txt
- Reejecutar reutiliza las entradas existentes (idempotente) y completar las que falten.

Uso: python tools/trazo_reference_db.py
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG_ROOT = ROOT / "docs/references/imagenes"
INTAKE_ROOT = ROOT / "docs/references/local_intake"
REG = INTAKE_ROOT / "INTAKE_REGISTRY.json"
PROFILE = INTAKE_ROOT / "CALIBRATION_PROFILE.json"
OUT = ROOT / "docs/references/reference_database"
STATUS_J = OUT / "DB_BUILD_STATUS.json"
STATUS_T = OUT / "DB_BUILD_STATUS.txt"
DB_JSON = OUT / "REFERENCE_DB.json"
DB_SQLITE = OUT / "REFERENCE_DB.sqlite"
LOCK = OUT / "BUILD.lock"
EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_status(state, completed, total, current, message, started, errors=None):
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {"schema": "trazo.reference_db_status/1", "state": state, "completed": completed, "total": total,
               "current": current, "message": message, "started_at": started, "updated_at": now(),
               "errors": errors or [], "database": "docs/references/reference_database/REFERENCE_DB.json"}
    STATUS_J.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    text = (f"state={state}\ncompleted={completed}\ntotal={total}\ncurrent={current}\nmessage={message}\n"
            f"updated_at={payload['updated_at']}\n")
    STATUS_T.write_text(text, encoding="utf-8")


def build_db(images, records, errors, started):
    """Base única: una fila por referencia y una por panel, más candidatos evaluados."""
    by_hash = {r.get("source_sha256"): r for r in records}
    rows = []
    panel_rows = []
    candidate_rows = []
    for img in images:
        h = sha(img); rec = by_hash.get(h)
        if not rec:
            rows.append({"id": None, "source_name": img.name, "source_relative": str(img.relative_to(ROOT)).replace("\\", "/"),
                         "source_sha256": h, "status": "NO_ADMITIDA", "panel_count": 0}); continue
        rows.append({"id": rec.get("id"), "source_name": rec.get("source_name"), "source_relative": str(img.relative_to(ROOT)).replace("\\", "/"),
                     "source_sha256": h, "status": rec.get("status"), "panel_count": rec.get("panel_count"),
                     "layout_used": rec.get("layout_used"), "created_at": rec.get("created_at"),
                     "measurements_path": rec.get("measurements_path"),
                     "chosen": [p.get("adaptive", {}).get("chosen_candidate") for p in rec.get("panels", [])]})
        for p in rec.get("panels", []):
            ad = p.get("adaptive", {}); m = p.get("measure", {})
            panel_rows.append({"reference_id": rec["id"], "panel_index": p.get("panel_index"), "label": p.get("label"),
                               "chosen_candidate": ad.get("chosen_candidate"), "selection_mode": ad.get("selection_mode"),
                               "foreground_px": m.get("foreground_px"), "bbox": json.dumps(m.get("bbox")),
                               "chosen_mask": p.get("mask"), "raw_mask": p.get("raw_mask"),
                               "measure_json": p.get("measure_json")})
            for c in ad.get("candidates", []):
                candidate_rows.append({"reference_id": rec["id"], "panel_index": p.get("panel_index"),
                                       "candidate": c.get("candidate"), "heuristic_score": c.get("heuristic_score"),
                                       "boundary_edge_score": c.get("boundary_edge_score"), "area_delta_pct": c.get("area_delta_pct"),
                                       "chosen": int(c.get("candidate") == ad.get("chosen_candidate")),
                                       "dice_vs_user_correction": c.get("dice_vs_user_correction")})
    prof = json.loads(PROFILE.read_text(encoding="utf-8")) if PROFILE.exists() else {}
    db = {"schema": "trazo.reference_database/1", "generated_at": now(), "generated_by": "TrazoIntake local via app/trazo_reference_db.py",
          "source_root": "docs/references/imagenes", "image_files_total": len(images), "admitted": sum(1 for r in rows if r.get("id")),
          "non_admitted": len(images) - sum(1 for r in rows if r.get("id")), "failed": errors,
          "ai_local": True, "network_used": False, "model": "BiRefNet-general-lite ONNX local en CPU (pesos congelados)",
          "calibration": {"profile": "docs/references/local_intake/CALIBRATION_PROFILE.json",
                          "processed_images": prof.get("processed_images"), "preferred_candidate": prof.get("preferred_candidate"),
                          "candidates": prof.get("candidates", {})},
          "note": "Base de referencias locales generada por la app; no valida R1–R6/R7 ni sustituye la aprobación de la base.",
          "records": rows, "panels": panel_rows, "candidate_scores": candidate_rows}
    OUT.mkdir(parents=True, exist_ok=True)
    DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    # SQLite: misma base en tablas consultables localmente
    tmp = DB_SQLITE.with_suffix(".sqlite.tmp")
    if tmp.exists(): tmp.unlink()
    con = sqlite3.connect(str(tmp))
    cur = con.cursor()
    cur.executescript("""CREATE TABLE ref_items(id TEXT PRIMARY KEY, source_name TEXT, source_relative TEXT, source_sha256 TEXT,
        status TEXT, panel_count INTEGER, layout_used TEXT, measurements_path TEXT, created_at TEXT, chosen TEXT);
        CREATE TABLE panels(reference_id TEXT, panel_index INTEGER, label TEXT, chosen_candidate TEXT, selection_mode TEXT,
        foreground_px INTEGER, bbox TEXT, chosen_mask TEXT, raw_mask TEXT, measure_json TEXT);
        CREATE TABLE candidate_scores(reference_id TEXT, panel_index INTEGER, candidate TEXT, heuristic_score REAL,
        boundary_edge_score REAL, area_delta_pct REAL, chosen INTEGER, dice_vs_user_correction REAL);
        CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT);""")
    for r in rows:
        if r.get("id"):
            cur.execute("INSERT OR REPLACE INTO ref_items VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (r["id"], r.get("source_name"), r.get("source_relative"), r.get("source_sha256"), r.get("status"),
                         r.get("panel_count"), r.get("layout_used"), r.get("measurements_path"), r.get("created_at"), json.dumps(r.get("chosen"))))
    for p in panel_rows:
        cur.execute("INSERT INTO panels VALUES(?,?,?,?,?,?,?,?,?,?)", (p["reference_id"], p["panel_index"], p["label"], p["chosen_candidate"], p["selection_mode"], p["foreground_px"], p["bbox"], p["chosen_mask"], p["raw_mask"], p["measure_json"]))
    for c in candidate_rows:
        cur.execute("INSERT INTO candidate_scores VALUES(?,?,?,?,?,?,?,?)", (c["reference_id"], c["panel_index"], c["candidate"], c["heuristic_score"], c["boundary_edge_score"], c["area_delta_pct"], c["chosen"], c["dice_vs_user_correction"]))
    for k, v in {"generated_at": db["generated_at"], "source_root": db["source_root"], "image_files_total": len(images),
                 "admitted": db["admitted"], "network_used": 0, "ai_local": 1, "note": db["note"]}.items():
        cur.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", (k, str(v)))
    con.commit(); con.close(); os.replace(str(tmp), str(DB_SQLITE))
    return db


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    started = now()
    # lock de dueño único; si hay otro proceso, no duplicar
    try:
        fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode()); os.close(fd)
    except FileExistsError:
        print("REFERENCE_DB_ALREADY_RUNNING"); return 3
    errors = []
    try:
        images = sorted(p for p in IMG_ROOT.rglob("*") if p.is_file() and p.suffix.lower() in EXTS)
        if not images: raise RuntimeError("No hay imágenes en docs/references/imagenes")
        write_status("running", 0, len(images), "", "Preparando base de referencias (IA local, sin Internet)", started, errors)
        for i, img in enumerate(images, 1):
            write_status("running", i - 1, len(images), img.name, f"Procesando {i-1}/{len(images)} completados", started, errors)
            try:
                r = subprocess.run([sys.executable, str(ROOT / "tools/trazo_intake.py"), "--image", str(img),
                                    "--note", "Base de referencias generada por la app; admisión local IA local sin Internet"],
                                   cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
                txt = r.stdout.decode("utf-8", "replace")
                if r.returncode != 0:
                    errors.append({"image": str(img.relative_to(ROOT)).replace("\\", "/"), "returncode": r.returncode, "tail": txt[-600:]})
                print(f"DB_IMAGE {i}/{len(images)} {img.name} rc={r.returncode} {txt.strip().splitlines()[-1] if txt.strip() else ''}", flush=True)
            except Exception as e:
                errors.append({"image": str(img.relative_to(ROOT)).replace("\\", "/"), "error": repr(e)})
                print("DB_IMAGE_ERROR", img.name, repr(e), flush=True)
            write_status("running", i, len(images), img.name, f"Procesadas {i}/{len(images)}", started, errors)
        try: records = json.loads(REG.read_text(encoding="utf-8")).get("records", [])
        except Exception: records = []
        db = build_db(images, records, errors, started)
        try:
            calp = ROOT / "docs/references/synthetic_calibration/SYNTHETIC_CALIBRATION_REGISTRY.json"
            if calp.exists():
                cs = json.loads(calp.read_text(encoding="utf-8"))
                db["synthetic_calibration"] = {"registry": "docs/references/synthetic_calibration/SYNTHETIC_CALIBRATION_REGISTRY.json", "view_count": cs.get("view_count"), "truth": cs.get("truth"), "measurement": cs.get("measurement"), "iou_mean": (cs.get("aggregate") or {}).get("iou", {}).get("mean"), "width_mae_px_mean": (cs.get("aggregate") or {}).get("width_mae_px", {}).get("mean"), "width_bias_px_range": [(cs.get("aggregate") or {}).get("width_bias_px", {}).get("min"), (cs.get("aggregate") or {}).get("width_bias_px", {}).get("max")], "ellipse_front_error_median_px": (cs.get("ellipse_inference") or {}).get("front_error", {}).get("median_abs_px"), "ellipse_sagittal_error_median_px": (cs.get("ellipse_inference") or {}).get("sagittal_error", {}).get("median_abs_px"), "note": "Calibración sintética local de silueta/anchura; no valida R1–R6/R7 ni es base aprobada."}
        except Exception as e:
            errors.append({"stage": "synthetic_calibration_link", "error": repr(e)})
        # Wireframe 2D de medición estandarizada: automático tras la DB (mismo botón único)
        try:
            write_status("running", len(images), len(images), "wireframe", "Generando wireframes y medidas estandarizadas", started, errors)
            wr = subprocess.run([sys.executable, str(ROOT / "tools/trazo_wireframe.py"), "--all"], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
            wtxt = wr.stdout.decode("utf-8", "replace")
            if wr.returncode != 0: errors.append({"stage": "trazo_wireframe", "returncode": wr.returncode, "tail": wtxt[-800:]})
            wpath = ROOT / "docs/references/wireframe/WIREFRAME_MEASUREMENTS.json"
            if wpath.exists():
                wsum = json.loads(wpath.read_text(encoding="utf-8"))
                db["wireframe"] = {"measurements_path": "docs/references/wireframe/WIREFRAME_MEASUREMENTS.json", "plan_path": "docs/references/WIREFRAME_MEASUREMENT_PLAN.json",
                                   "panel_count": wsum.get("panel_count"), "valid_panels": wsum.get("valid_panels"), "error_panels": wsum.get("error_panels")}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
                try:
                    con = sqlite3.connect(str(DB_SQLITE)); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("wireframe_measurements", db["wireframe"]["measurements_path"])); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("wireframe_valid_panels", str(db["wireframe"].get("valid_panels")))); con.commit(); con.close()
                except Exception as e:
                    errors.append({"stage": "sqlite_wireframe_metadata", "error": repr(e)})
        except Exception as e:
            errors.append({"stage": "trazo_wireframe", "error": repr(e)})
        # Malla densa v2 contorno-conforme: automática tras el wireframe ralo
        try:
            write_status("running", len(images), len(images), "wireframe_dense", "Generando malla densa de contornos", started, errors)
            wd = subprocess.run([sys.executable, str(ROOT / "tools/trazo_wireframe_dense.py"), "--all"], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
            dtext = wd.stdout.decode("utf-8", "replace")
            if wd.returncode != 0: errors.append({"stage": "trazo_wireframe_dense", "returncode": wd.returncode, "tail": dtext[-800:]})
            dp = ROOT / "docs/references/wireframe_dense/WIREFRAME_DENSE_MEASUREMENTS.json"
            if dp.exists():
                ds = json.loads(dp.read_text(encoding="utf-8")); db["wireframe_dense"] = {"measurements_path": "docs/references/wireframe_dense/WIREFRAME_DENSE_MEASUREMENTS.json", "plan_path": "docs/references/WIREFRAME_DENSE_PLAN.json", "plan_version": ds.get("plan_version"), "panel_count": ds.get("panel_count"), "valid_panels": ds.get("valid_panels"), "error_panels": ds.get("error_panels"), "total_grid_points": ds.get("total_grid_points"), "total_contour_points": ds.get("total_contour_points"), "total_longitudinal_edges": ds.get("total_longitudinal_edges")}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
                try:
                    con = sqlite3.connect(str(DB_SQLITE)); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("wireframe_dense_measurements", db["wireframe_dense"]["measurements_path"])); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("wireframe_dense_grid_points", str(db["wireframe_dense"].get("total_grid_points")))); con.commit(); con.close()
                except Exception as e: errors.append({"stage": "sqlite_dense_metadata", "error": repr(e)})
        except Exception as e:
            errors.append({"stage": "trazo_wireframe_dense", "error": repr(e)})
        # Malla topológica triangulada v3: automática tras la malla densa
        try:
            write_status("running", len(images), len(images), "wireframe_mesh", "Generando malla topológica triangulada", started, errors)
            wm = subprocess.run([sys.executable, str(ROOT / "tools/trazo_wireframe_mesh.py"), "--all"], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
            mtxt = wm.stdout.decode("utf-8", "replace")
            if wm.returncode != 0: errors.append({"stage": "trazo_wireframe_mesh", "returncode": wm.returncode, "tail": mtxt[-800:]})
            mp = ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json"
            if mp.exists():
                ms = json.loads(mp.read_text(encoding="utf-8")); db["wireframe_mesh"] = {"measurements_path": "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json", "plan_path": "docs/references/WIREFRAME_MESH_PLAN.json", "plan_version": ms.get("plan_version"), "panel_count": ms.get("panel_count"), "valid_panels": ms.get("valid_panels"), "error_panels": ms.get("error_panels"), "total_vertices": ms.get("total_vertices"), "total_triangles": ms.get("total_triangles"), "total_edges": ms.get("total_edges"), "topology_checks_all_pass": ms.get("topology_checks_all_pass"), "total_annotation_rows": ms.get("total_annotation_rows"), "annotation_validation_all_pass": ms.get("annotation_validation_all_pass"), "vertex_id_format": "V%05d por panel", "annotation_files": 16}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
                try:
                    con = sqlite3.connect(str(DB_SQLITE)); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("wireframe_mesh_measurements", db["wireframe_mesh"]["measurements_path"])); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("wireframe_mesh_triangles", str(db["wireframe_mesh"].get("total_triangles")))); con.commit(); con.close()
                except Exception as e: errors.append({"stage": "sqlite_mesh_metadata", "error": repr(e)})
        except Exception as e:
            errors.append({"stage": "trazo_wireframe_mesh", "error": repr(e)})
        # Consenso cruzado §24: experimentos con verdad sintética + resultado por panel
        try:
            write_status("running", len(images), len(images), "consensus", "Calculando consenso cruzado y experimentos", started, errors)
            cc = subprocess.run([sys.executable, str(ROOT / "tools/trazo_consensus.py")], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
            ctext = cc.stdout.decode("utf-8", "replace")
            if cc.returncode != 0: errors.append({"stage": "trazo_consensus", "returncode": cc.returncode, "tail": ctext[-800:]})
            cp = ROOT / "docs/references/consensus/CONSENSUS_MEASUREMENTS.json"
            if cp.exists():
                cs = json.loads(cp.read_text(encoding="utf-8")); accs = cs.get("accuracy", {}); base = accs.get("baseline_synthetic", {}); sel = accs.get("selected_improvement_LOO", {})
                db["consensus"] = {"measurements_path": "docs/references/consensus/CONSENSUS_MEASUREMENTS.json", "experiments_path": "docs/references/consensus/EXPERIMENTS.json", "panel_count": cs.get("panel_count"), "valid_panels": cs.get("valid_panels"), "accepted_method": accs.get("selected_improvement_LOO", {}).get("id"), "synthetic_baseline_accuracy_pct": base.get("accuracy_pct"), "synthetic_improved_accuracy_pct": sel.get("accuracy_pct"), "synthetic_baseline_mae_px": base.get("mae_px"), "synthetic_improved_mae_px": sel.get("mae_px"), "mean_spread_after_cal_px": (cs.get("summary") or {}).get("mean_spread_after_cal_px"), "rows_flagged": (cs.get("summary") or {}).get("rows_flagged_spread_gt_threshold"), "dense_vs_chosen_max_abs_px": (cs.get("summary") or {}).get("dense_vs_chosen_max_abs_px"), "topology_checks_all_pass": (cs.get("summary") or {}).get("topology_checks_all_pass")}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
                try:
                    con = sqlite3.connect(str(DB_SQLITE)); con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("consensus_measurements", db["consensus"]["measurements_path"])); con.commit(); con.close()
                except Exception as e: errors.append({"stage": "sqlite_consensus_metadata", "error": repr(e)})
        except Exception as e:
            errors.append({"stage": "trazo_consensus", "error": repr(e)})
        try:
            gp = ROOT / "docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json"
            if gp.exists():
                gs = json.loads(gp.read_text(encoding="utf-8")); db["geometry_fit"] = {"registry": "docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json", "status": gs.get("status"), "accepted_as_approximation": (gs.get("decision") or {}).get("accepted_as_approximation"), "relative_width_reduction_pct": (gs.get("final") or {}).get("relative_reduction_pct"), "front_iou_before": ((gs.get("baseline") or {}).get("compare") or {}).get("front", {}).get("iou"), "front_iou_after": ((gs.get("final") or {}).get("compare") or {}).get("front", {}).get("iou"), "side_iou_before": ((gs.get("baseline") or {}).get("compare") or {}).get("side", {}).get("iou"), "side_iou_after": ((gs.get("final") or {}).get("compare") or {}).get("side", {}).get("iou"), "back_iou_before": ((gs.get("baseline") or {}).get("compare") or {}).get("back", {}).get("iou"), "back_iou_after": ((gs.get("final") or {}).get("compare") or {}).get("back", {}).get("iou"), "note": "Aproximación geométrica comprobada y rechazada; no se promueve ni se usa como base aprobada."}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            errors.append({"stage": "geometry_fit_link", "error": repr(e)})
        try:
            pgp = ROOT / "docs/references/pose_gait_metrics/POSE_GAIT_INDEX.json"
            if pgp.exists():
                pg = json.loads(pgp.read_text(encoding="utf-8")); db["pose_gait"] = {"index": "docs/references/pose_gait_metrics/POSE_GAIT_INDEX.json", "status": pg.get("status"), "validated_gait_phase": False, "used_for_geometry_fit": False, "note": "Captura Wholebody full-frame mejorada (16.385 landmarks/frame; pares hombros/cadera/rodilla192/192). Proxy de marcha NO validado; no se usa para geometría."}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            errors.append({"stage": "pose_gait_link", "error": repr(e)})
        try:
            atp = ROOT / "docs/references/anatomy_targets/R1_R6_TARGETS.json"; bp = ROOT / "docs/references/anatomy_targets/T3_BASELINE_AUDIT.json"
            if atp.exists():
                ad = json.loads(atp.read_text(encoding="utf-8")); bd = json.loads(bp.read_text(encoding="utf-8")) if bp.exists() else {}
                db["anatomy_targets"] = {"targets": "docs/references/anatomy_targets/R1_R6_TARGETS.json", "baseline": "docs/references/anatomy_targets/T3_BASELINE_AUDIT.json", "status": ad.get("status"), "validated_rules": [], "morph_calibration_started": False, "measurement_fit": False, "t3_curve10": {k: (bd.get("candidate_curve10") or {}).get(k) for k in ("hip_over_shoulder", "sep_over_torso", "sep_over_shoulder_derived")}}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            errors.append({"stage": "anatomy_targets_link", "error": repr(e)})
        try:
            mtp = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
            if mtp.exists():
                mt = json.loads(mtp.read_text(encoding="utf-8")); iv = mt.get("interpretation", {})
                db["morph_tests"] = {"results": "docs/references/morph_tests/T3_MORPH_TESTS.json", "status": iv.get("status"), "mesh_guidance": {"z_m": (mt.get("mesh_as_spatial_guide") or {}).get("z"), "u": iv.get("mesh_guides_u")}, "repeatability_mm": iv.get("noise_floor_repeatability_mm"), "R4": {"control_width_mm": (((iv.get("R4") or {}).get("positive_control") or {}).get("waist_width_delta_mm")), "tolerance_approved": False, "suggested_tolerance_review_mm": .1}, "candidate_approved": False, "morph_applied_to_canonical": False, "measurement_fit": False}
                DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            errors.append({"stage": "morph_tests_link", "error": repr(e)})
        # Persistencia sin pérdida: bloques que este worker no reconstruye
        # (candidatos, R6, paleta, Perchance, selector, controles v01–v03).
        try:
            import trazo_preserve_db_blocks as preserve
            ov = preserve.load_overlay()
            preserve.merge_overlay(db, ov)
            db["state_blocks"] = copy.deepcopy(ov["blocks"])
            DB_JSON.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
            con = sqlite3.connect(str(DB_SQLITE))
            preserve.write_marker_sqlite(con, db)
            con.commit(); con.close()
        except Exception as e:
            errors.append({"stage": "preserve_state_blocks", "error": repr(e)})
        try:
            rv = subprocess.run([sys.executable, str(ROOT / "tools/trazo_review.py"), "--out", str(ROOT / "docs/review/index.html")],
                                cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
            if rv.returncode != 0: errors.append({"stage": "trazo_review", "tail": rv.stdout.decode("utf-8", "replace")[-500:]})
        except Exception as e:
            errors.append({"stage": "trazo_review", "error": repr(e)})
        state = "completed" if not errors else "completed_with_errors"
        msg = f"Base lista: {db['admitted']}/{db['image_files_total']} referencias admitidas; wireframes: {db.get('wireframe',{}).get('valid_panels','—')}/{db.get('wireframe',{}).get('panel_count','—')}; malla densa: {db.get('wireframe_dense',{}).get('valid_panels','—')}/{db.get('wireframe_dense',{}).get('panel_count','—')}; malla topológica: {db.get('wireframe_mesh',{}).get('valid_panels','—')}/{db.get('wireframe_mesh',{}).get('panel_count','—')}; calibración sintética: {db.get('synthetic_calibration',{}).get('view_count','—')} vistas; consenso: {db.get('consensus',{}).get('valid_panels','—')}/{db.get('consensus',{}).get('panel_count','—')}"
        write_status(state, len(images), len(images), "", msg, started, errors)
        try:
            us = subprocess.run([sys.executable, str(ROOT / "tools/trazo_ui_status.py")], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
            if us.returncode != 0: errors.append({"stage": "trazo_ui_status", "tail": us.stdout.decode("utf-8", "replace")[-500:]})
        except Exception as e:
            errors.append({"stage": "trazo_ui_status", "error": repr(e)})
        print("REFERENCE_DB_OK", json.dumps({"admitted": db["admitted"], "total": db["image_files_total"], "errors": len(errors),
                                              "json": str(DB_JSON), "sqlite": str(DB_SQLITE)}, ensure_ascii=False))
        return 0
    except Exception as e:
        errors.append({"fatal": repr(e), "trace": traceback.format_exc()[-1200:]})
        write_status("error", 0, 0, "", "Error generando la base: " + repr(e), started, errors)
        print("REFERENCE_DB_FATAL", repr(e), file=sys.stderr); return 1
    finally:
        try: LOCK.unlink()
        except Exception: pass


if __name__ == "__main__":
    raise SystemExit(main())
