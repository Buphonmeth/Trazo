#!/usr/bin/env python3
"""T3/F0: auditoría de observabilidad del vídeo real y contrato de entrada C.

Solo lectura sobre vídeo/pose/motion/artefactos. No produce malla ajustada ni
inventa correspondencias. Escribe AUDITORIA_F0_OBSERVABILIDAD.json.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "docs/references"
MOTOR = REF / "motor_proporciones"
OUT = MOTOR / "video_real_f0"
VIDEO = REF / "imagenes/referencia_video_giro.mp4"
POSE = REF / "pose_gait_metrics/pose_landmarks_improved_wholebody_full_0_30.npz"
POSE_INDEX = REF / "pose_gait_metrics/POSE_GAIT_INDEX.json"
MOTION = REF / "video_motion_audit/MOTION_AUDIT.json"
EXPECTED_T3 = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_APP = "48fecebff77ea31203221761ec701e94069301022b814e556858356beb4bbf42"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT)).replace("\\", "/")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # F0-1: abrir y leer realmente todos los frames.
    cap = cv2.VideoCapture(str(VIDEO))
    reported = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    nread = 0
    nonempty = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        nread += 1
        if frame is not None and frame.size > 0:
            nonempty += 1
    cap.release()
    video_info = {"path": rel(VIDEO), "sha256": sha(VIDEO), "bytes": VIDEO.stat().st_size, "reported_frames": reported, "read_frames": nread, "nonempty_frames": nonempty, "fps": fps, "width": W, "height": H, "duration_s": round(nread / fps, 6) if fps else None}
    f01 = bool(reported == nread == nonempty == 192 and fps == 24.0 and (W, H) == (1280, 720))

    # F0-3: pose real disponible.
    z = np.load(POSE, allow_pickle=True)
    xy = z["xy_px"].astype(np.float64)
    scores = z["scores"].astype(np.float64)
    frames = z["frames"].astype(int).tolist()
    pw, ph = int(z["frame_width"][0]), int(z["frame_height"][0])
    score_min = float(z["score_min"][0])
    finite = np.isfinite(xy).all(axis=2) & np.isfinite(scores)
    inimg = (xy[:, :, 0] >= 0) & (xy[:, :, 0] < pw) & (xy[:, :, 1] >= 0) & (xy[:, :, 1] < ph)
    valid = finite & inimg & (scores >= score_min)
    counts = valid.sum(axis=1)
    pose_index = json.loads(POSE_INDEX.read_text(encoding="utf-8"))
    pose_info = {"pose_npz": rel(POSE), "pose_npz_sha256": sha(POSE), "frames": len(frames), "frame_min": int(min(frames)), "frame_max": int(max(frames)), "xy_shape": list(xy.shape), "score_min_threshold": score_min, "frame_width": pw, "frame_height": ph, "valid_landmarks_per_frame": {"mean": round(float(counts.mean()), 6), "median": float(np.median(counts)), "min": int(counts.min()), "max": int(counts.max()), "n_frames": int(len(counts))}, "pose_index": rel(POSE_INDEX), "pose_index_sha256": sha(POSE_INDEX), "status": pose_index.get("status"), "phase_validated": pose_index.get("phase_validated"), "used_for_geometry_fit": pose_index.get("used_for_geometry_fit"), "improved_0_30": pose_index.get("improved_0_30", {}), "n_semantic_points_per_frame": int(scores.shape[1])}
    f03 = bool(len(frames) == 192 and counts.shape == (192,) and abs(float(counts.mean()) - 16.385) < 0.01 and pose_index.get("phase_validated") is False and pose_index.get("used_for_geometry_fit") is False and "FASE_NO_VALIDADA" in str(pose_index.get("status")))

    # F0-4: auditoría de movimiento existente.
    motion = json.loads(MOTION.read_text(encoding="utf-8"))
    sm = motion["summary"]
    pb = sm["per_view_band"]
    motion_info = {"motion_json": rel(MOTION), "motion_json_sha256": sha(MOTION), "status": motion.get("invalidation", {}).get("status"), "reason": motion.get("invalidation", {}).get("reason"), "frame_count": sm.get("frame_count"), "transitions": sm.get("transitions"), "fps": sm.get("fps"), "flow_mean_px": {"front_legs": pb["front_legs_mean_flow_px"]["mean"], "front_torso": pb["front_torso_mean_flow_px"]["mean"], "side_legs": pb["side_legs_mean_flow_px"]["mean"], "side_torso": pb["side_torso_mean_flow_px"]["mean"], "back_legs": pb["back_legs_mean_flow_px"]["mean"], "back_torso": pb["back_torso_mean_flow_px"]["mean"]}, "coherence_drop_frame0_to_frame25_mean": motion.get("invalidation", {}).get("coherence_multiframe", {}).get("coherence_drop_frame0_to_frame25_mean"), "limits": motion.get("limitations", []), "required_next": motion.get("invalidation", {}).get("required_next", [])}
    f04 = bool(motion_info["status"] == "INVALIDADO_POR_MOVIMIENTO_NO_MODELADO" and sm.get("frame_count") == 192 and motion_info["flow_mean_px"]["side_legs"] > 1.0 and any("paneles pueden no ser simult" in str(x) or "tríptico generado" in str(x) or "tr�ptico generado" in str(x) for x in motion_info["limits"]))

    # F0-2: contrato C desde resultados congelados.
    cest = json.loads((MOTOR / "estimador_v02/ESTIMACIONES.json").read_text(encoding="utf-8"))
    ccase_rows = []
    for c in cest["cases"]:
        vw = c["inputs_used"]["views_used"]
        ccase_rows.append({"state_id": c["state_id"], "fit_views": len(vw), "edges_per_view": [int(v["internal_visible_edges_used"]) for v in vw], "uses_internal_visible_edge_indices": True, "uses_2d_projection_points": True})
    contract = {"estimator": "T2v2-C", "required_per_state": {"fit_views_design": 6, "min_views_D_policy": 4, "min_internal_edges_per_view_D_policy": 1000, "observations": ["internal_visible_edge_indices con identidad de arista visible", "posición2D observada de sus extremos en cada vista fit", "pose/cámara estática multi-vista"], "solver": "inverso lineal regularizado caja-ridge; no usa silueta sola ni landmarks RTMW como término de forma"}, "original_design_cases": ccase_rows, "evidence": ["estimador_v02/ESTIMACIONES.json", "estimador_v02/DISENO_IDENTIFICACION.json", "observaciones_frescas_E01/internal_reticle/FRESH_RETICLE_MANIFEST.json"]}
    f02 = bool(len(ccase_rows) == 6 and all(r["fit_views"] == 6 and r["uses_internal_visible_edge_indices"] and r["uses_2d_projection_points"] and min(r["edges_per_view"]) >= 1000 for r in ccase_rows))

    # F0-5: inventario de retícula etiquetada real vs sintética.
    observed_real_keys = []
    scanned_real = 0
    for p in REF.rglob("*.npz"):
        try:
            relp = str(p.relative_to(MOTOR))
        except ValueError:
            relp = None
        if relp is not None:
            continue  # motor_proporciones es sintético por procedencia; se cuenta aparte
        scanned_real += 1
        try:
            with zipfile.ZipFile(p) as zf:
                names = zf.namelist()
            hits = [n for n in names if "internal_visible_edge_indices" in n or "visible_edge_indices" in n or "reticle" in n.lower()]
            if hits:
                observed_real_keys.append({"path": rel(p), "hits": hits})
        except Exception:
            pass
    synthetic_reticle_files = []
    for p in MOTOR.rglob("*.npz"):
        try:
            with zipfile.ZipFile(p) as zf:
                names = zf.namelist()
            if "internal_visible_edge_indices.npy" in names:
                synthetic_reticle_files.append(rel(p))
        except Exception:
            pass
    real_pose_camera_files = []
    for p in REF.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".json", ".npz"}:
            name = p.name.lower()
            if any(tok in name for tok in ["camera_pose", "pose_camera", "cam_pose_real", "video_camera"]):
                real_pose_camera_files.append(rel(p))
    f05 = bool(len(observed_real_keys) == 0 and len(synthetic_reticle_files) > 0 and all(("observaciones_v2/internal_reticle/data" in x or "observaciones_frescas_E01/internal_reticle/data" in x) for x in synthetic_reticle_files))
    inventory = {"real_npz_files_scanned_outside_motor_proporciones": scanned_real, "real_files_with_internal_visible_edge_indices": observed_real_keys, "synthetic_reticle_npz_with_internal_visible_edge_indices": len(synthetic_reticle_files), "synthetic_reticle_examples": synthetic_reticle_files[:3], "all_reticle_labeled_correspondences_are_synthetic": f05, "real_pose_camera_validated_files_found_by_name": real_pose_camera_files, "real_pose_note": "pose_gait_metrics: RTMW2D 23 puntos, no hay correspondencia de aristas internas; pose/cámara3D por fotograma no validada.", "real_video_has_no_rendered_model_reticle_identity": True}

    # Evaluación de brecha: ¿puede alimentarse C con observación real?
    blockers = []
    if observed_real_keys == []:
        blockers.append("No hay observaciones reales de internal_visible_edge_indices (identidad+2D por arista); los únicos datos etiquetados son retículas sintéticas generadas desde geometría verdadera.")
    blockers.append("RTMW real entrega23 landmarks semánticos por frame (media16.385 válidos con score≥umbral), no miles de correspondencias de aristas; el estimador C no los usa como término de forma y la prueba sintética mostró desplazamiento medio1.5–2.3px entre estados, principalmente articulaciones/jitter.")
    blockers.append("La auditoría de movimiento existente invalida pose estática: INVALIDADO_POR_MOVIMIENTO_NO_MODELADO; fase de marcha NO validada, paneles del tríptico no necesariamente simultáneos.")
    blockers.append("No hay pose/cámara3D por fotograma con error residual validado para normalizar vistas y proyectar el modelo; la pose disponible es2D y la normalización histórica cubre solo tronco y no está validada para geometría.")
    f06 = bool(f01 and f03 and f04 and f05 and len(blockers) >= 4)
    checks = {"F0-1_video_legible": f01, "F0-2_contrato_C": f02, "F0-3_pose_real_inspeccionada": f03, "F0-4_movimiento_real_invalida_estatico": f04, "F0-5_sin_reticula_real_etiquetada": f05, "F0-6_decision_motivada_sin_fabricar_salida": f06}
    result = {"schema": "trazo.video_real_f0.observability/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "audit_result": "PASA" if all(checks.values()) else "FALLA", "audit_checks_passed": sum(1 for v in checks.values() if v), "audit_checks_total": 6, "checks": checks, "t3_real_decision": "INSUFICIENTE_POR_OBSERVACION_REAL_NO_DISPONIBLE", "t3_estimator_applied": False, "blend_or_glb_created": False, "video": video_info, "pose": pose_info, "motion": motion_info, "contract_C": contract, "observation_inventory": inventory, "blockers": blockers, "next_options_requires_user_decision": [{"id": "A", "title": "Obtener fuente real con observación que C pueda consumir", "description": "Vídeo/registro del mismo tipo de modelo con retícula anotada/identidad de aristas y pose-cámara estática o multi-vista sincronizada; entonces C podría aplicarse con validación real retenida. Requiere una fuente/registro que no existe hoy en el workspace."}, {"id": "B", "title": "Rediseñar estimador para vídeo RGB real usando solo silueta/RTMW", "description": "Nueva arquitectura de ajuste (no C congelado) con correspondencias de silueta densa, pose/cámara estimada y regularización; el banco sintético v2 sirve para degradación correspondiente, pero esta pasada no lo autoriza ni lo implementa."}, {"id": "C", "title": "Conseguir/adquirir vídeo controlado con pose estática/movimiento mínimo y varias vistas", "description": "Reducir el confusor de movimiento y facilitar pose/cámara; sigue faltando extracción de retícula interna real, por lo que no resuelve sola el contrato C."}, {"id": "D", "title": "Cerrar por ahora el motor en sintético y no continuar a F", "description": "Conservar los activos T2 v2 confirmados y la auditoría F0; no presentar estimación real ni producto."}], "recommendation": "Si el objetivo es seguir sin falsos resultados: B (rediseñar para observaciones realmente disponibles) o A (fuente con retícula real etiquetada). No continuar con C congelado como si pudiera leer la retícula de un vídeo RGB ordinario.", "limits": ["F0 es auditoría de observabilidad; no valida ni invalida la anatomía del vídeo ni mide proporciones reales.", "La pose/motion existentes se auditaron en pasadas previas y se verifican aquí por hash/resultado; no se reejecutó IA local sobre los192 frames en esta pasada.", "T3 real no se abre a estimación; no se creó .blend/.glb; T3 activo de desarrollo NO APROBADO, measurement_fit=false."]}
    if any(not v for v in checks.values()):
        raise SystemExit("AUDITORIA_F0_FALLA " + str(checks))
    outp = OUT / "AUDITORIA_F0_OBSERVABILIDAD.json"
    outp.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("F0_AUDIT_DONE", json.dumps({"audit_result": result["audit_result"], "checks": checks, "t3_real_decision": result["t3_real_decision"], "video": {"frames": nread, "fps": fps, "WxH": [W, H]}, "pose_valid_mean": pose_info["valid_landmarks_per_frame"]["mean"], "valid_min": pose_info["valid_landmarks_per_frame"]["min"], "valid_max": pose_info["valid_landmarks_per_frame"]["max"], "synthetic_reticle_npz": len(synthetic_reticle_files), "real_reticle": len(observed_real_keys), "out": rel(outp)}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
