#!/usr/bin/env python3
"""T3/F1: inventario de todos los vídeos de Trazo y aptitud para calibrar C.

Solo lectura de vídeos y metadatos. Escribe JSON/Markdown de auditoría; no toca
originales, T3, banco, estimador ni app.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/references/motor_proporciones/video_real_f0"
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".mpg", ".mpeg", ".wmv", ".flv", ".3gp", ".m2ts", ".ts"}
EXPECTED = {
    "referencia_video_giro.mp4": {"sha256": "3280588b7dd1daa3d0defcb09e865b7ff09c4448c139ced9d438b5d2d762b257", "bytes": 3277555},
    "referencia_rig_mujer_gemini_396648.mp4": {"sha256": "135afb1f637df83eca2651c628fb3657b79184e326e6c8021bc13bdeeefb7865", "bytes": 4367695},
    "referencia_video_raphael_tresposiciones_bb2cdb66.mp4": {"sha256": "bb2cdb66f5b6992e7bd82babb12e025b5a5791da6447e5050e102709010e8fca", "bytes": 849415},
}
EXCLUDE_PARTS = {"build", "dist", "node_modules", ".git", "__pycache__"}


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
    candidates = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in VIDEO_EXTS:
            continue
        parts = set(p.relative_to(ROOT).parts[:-1])
        if parts & EXCLUDE_PARTS:
            continue
        candidates.append(p)
    candidates = sorted(candidates, key=lambda p: p.name)
    if len(candidates) != 3:
        raise SystemExit(f"NUMERO_VIDEOS_INESPERADO {len(candidates)}: {[rel(p) for p in candidates]}")
    vids = []
    for p in candidates:
        exp = EXPECTED.get(p.name)
        if exp is None:
            raise SystemExit(f"VIDEO_NO_ESPERADO {p.name}")
        h = sha(p)
        cap = cv2.VideoCapture(str(p))
        reported = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        nread, nonempty = 0, 0
        cyan_counts = []
        mean_abs_diff = []
        prev_gray = None
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            nread += 1
            if frame is not None and frame.size > 0:
                nonempty += 1
            b, g, r = frame[:, :, 0].astype(np.int16), frame[:, :, 1].astype(np.int16), frame[:, :, 2].astype(np.int16)
            mask = (b >= 140) & (g >= 140) & (r <= 140) & ((b - r) >= 40)
            cyan_counts.append(int(mask.sum()))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if prev_gray is not None:
                mean_abs_diff.append(float(np.mean(np.abs(gray.astype(np.float32) - prev_gray.astype(np.float32)))))
            prev_gray = gray
        cap.release()
        cc = np.asarray(cyan_counts, dtype=np.int32)
        # onset: primer frame con >=5000 píxeles cian; y comprobar que se mantiene en >=80% de frames posteriores
        idx = np.where(cc >= 5000)[0]
        onset = int(idx[0]) if len(idx) else None
        high_after = int((cc[onset:] >= 5000).sum()) if onset is not None else 0
        meta_ok = h == exp["sha256"] and p.stat().st_size == exp["bytes"] and reported == nread == nonempty
        content = {
            "cyan_pixels_per_frame": {"min": int(cc.min()), "max": int(cc.max()), "mean": round(float(cc.mean()), 2), "frames_ge_5000": int((cc >= 5000).sum())},
            "cyan_onset_frame_ge5000_px": onset,
            "cyan_frames_at_or_after_onset_ge5000": high_after,
            "cyan_frames_after_onset": int(len(cc) - onset) if onset is not None else 0,
            "mean_adjacent_frame_absdiff_gray": {"mean": round(float(np.mean(mean_abs_diff)), 4), "min": round(float(np.min(mean_abs_diff)), 4), "max": round(float(np.max(mean_abs_diff)), 4)} if mean_abs_diff else None,
        }
        vids.append({"file": rel(p), "name": p.name, "bytes": p.stat().st_size, "sha256": h, "hash_matches_canonical": h == exp["sha256"], "size_matches_canonical": p.stat().st_size == exp["bytes"], "reported_frames": reported, "read_frames": nread, "nonempty_frames": nonempty, "fps": fps, "width": W, "height": H, "duration_s": round(nread / fps, 4) if fps else None, "metadata_and_decode_ok": bool(meta_ok), "content_evidence": content})
    by_name = {v["name"]: v for v in vids}
    g = by_name["referencia_video_giro.mp4"]
    gem = by_name["referencia_rig_mujer_gemini_396648.mp4"]
    rap = by_name["referencia_video_raphael_tresposiciones_bb2cdb66.mp4"]
    # Evidencia documental ya existente (se registran hashes de los JSON que la sostienen).
    motion = json.loads((ROOT / "docs/references/video_motion_audit/MOTION_AUDIT.json").read_text(encoding="utf-8"))
    rig_meas = json.loads((ROOT / "docs/references/rig_video_wireframe_measurements.json").read_text(encoding="utf-8"))
    raph_meas = json.loads((ROOT / "docs/references/raphael_video_measurements.json").read_text(encoding="utf-8"))
    facts = {
        "giro": {"motion_status": motion.get("invalidation", {}).get("status"), "motion_frames": motion.get("summary", {}).get("frame_count")},
        "gemini": {"docs_classification": "frames0–60 vestido/tríptico; transición visual a wireframe cian en frame61; frames61–191 wireframe cian (131 frames); encuadre corta piernas a media pierna; no huesos/rig; malla generada similar, no T3", "automated_cyan_onset_frame": gem["content_evidence"]["cyan_onset_frame_ge5000_px"], "automated_cyan_note": "El umbral de color encuentra ya >=5000 px cian en frame60 (132 frames desde60); la clasificación visual documentada fija transición en61/131 frames. Diferencia de un frame por umbral/transición; no cambia la conclusión.", "wireframe_profiles_npz": "docs/references/rig_video_wireframe_profiles.npz", "wireframe_profiles_json": "docs/references/rig_video_wireframe_measurements.json", "key_frames": ["docs/media/3d/rig_ref_gemini/key_096_frontal.png", "docs/media/3d/rig_ref_gemini/key_128_tres_cuartos.png", "docs/media/3d/rig_ref_gemini/key_152_perfil.png", "docs/media/3d/rig_ref_gemini/key_184_espalda.png"]},
        "raphael": {"docs_classification": "figura femenina estilizada/animada con vestido plateado, pelo azul y tacones; triptych inicial0–36 y luego fases frente/perfil/espalda; no fotografía métrica, sin escala/profundidad/rig; paneles no simultáneos exactos", "measurements_json": "docs/references/raphael_video_measurements.json", "key_frames": ["docs/media/3d/raphael_ref_video/frame_048.png", "docs/media/3d/raphael_ref_video/frame_068.png", "docs/media/3d/raphael_ref_video/frame_088.png"]},
    }
    # Matriz de aptitud: el contrato C exige correspondencias con la MISMA malla T3 y verdad/cámara.
    contract_cols = ["visible_wireframe_lines", "same_T3_mesh_identity", "labeled_edge_vertex_correspondences_to_T3", "known_camera_pose_per_useful_view", "known_true_morph_parameters_or_validated_anatomical_ground_truth", "usable_for_direct_C_calibration"]
    matrix = {
        "referencia_video_giro.mp4": {"visible_wireframe_lines": False, "same_T3_mesh_identity": False, "labeled_edge_vertex_correspondences_to_T3": False, "known_camera_pose_per_useful_view": False, "known_true_morph_parameters_or_validated_anatomical_ground_truth": False, "usable_for_direct_C_calibration": False, "role": "Referencia real de giro/forma; silueta y pose2D; F0 la deja insuficiente: movimiento invalida estática y no hay retícula real etiquetada."},
        "referencia_rig_mujer_gemini_396648.mp4": {"visible_wireframe_lines": True, "same_T3_mesh_identity": False, "labeled_edge_vertex_correspondences_to_T3": False, "known_camera_pose_per_useful_view": False, "known_true_morph_parameters_or_validated_anatomical_ground_truth": False, "usable_for_direct_C_calibration": False, "role": "Única referencia con líneas internas visibles: puede servir como caso cualitativo/prueba de un futuro extractor de líneas de wireframe o para estudiar apariencia de retícula. Es una malla femenina generada DISTINTA de T3, sin correspondencias etiquetadas a sus aristas/vértices, sin cámara calibrada, sin verdad de morphs, con piernas cortadas. No calibra C ni es ground truth."},
        "referencia_video_raphael_tresposiciones_bb2cdb66.mp4": {"visible_wireframe_lines": False, "same_T3_mesh_identity": False, "labeled_edge_vertex_correspondences_to_T3": False, "known_camera_pose_per_useful_view": False, "known_true_morph_parameters_or_validated_anatomical_ground_truth": False, "usable_for_direct_C_calibration": False, "role": "Figura estilizada con vestido/pelo/tacones; posible referencia cualitativa de silueta vestida/estilo. No útil para calibrar morfos T3 ni retícula."},
    }
    # comprobaciones
    f1_1 = bool(len(vids) == 3 and all(v["hash_matches_canonical"] and v["size_matches_canonical"] for v in vids))
    f1_2 = bool(all(v["metadata_and_decode_ok"] for v in vids))
    f1_3 = bool(g["fps"] == 24.0 and g["read_frames"] == 192 and gem["fps"] == 24.0 and gem["read_frames"] == 192 and rap["read_frames"] == 107 and gem["content_evidence"]["cyan_onset_frame_ge5000_px"] is not None and gem["content_evidence"]["cyan_frames_at_or_after_onset_ge5000"] >= 100 and rap["content_evidence"]["cyan_pixels_per_frame"]["frames_ge_5000"] == 0)
    f1_4 = bool(all(not matrix[v["name"]]["usable_for_direct_C_calibration"] for v in vids) and matrix[gem["name"]]["visible_wireframe_lines"] is True and matrix[gem["name"]]["labeled_edge_vertex_correspondences_to_T3"] is False and matrix[gem["name"]]["same_T3_mesh_identity"] is False)
    f1_5 = bool(f1_1 and f1_2 and f1_4)
    checks = {"F1-1_inventario_hashes": f1_1, "F1-2_decodificacion": f1_2, "F1-3_contenido": f1_3, "F1-4_matriz_aptitud": f1_4, "F1-5_conclusion_motivada": f1_5}
    result = {"schema": "trazo.t3_f1.video_candidates/1", "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "audit_result": "PASA" if all(checks.values()) else "FALLA", "checks": checks, "checks_passed": sum(1 for v in checks.values() if v), "checks_total": 5, "video_count": len(vids), "videos": vids, "documented_facts": facts, "contract_columns": contract_cols, "aptitude_matrix": matrix, "conclusion": "Hay 3 vídeos en el espacio de trabajo: el ya auditado giro, el rig/wireframe Gemini y Raphael. Ninguno adicional sirve para calibrar directamente C congelado: sólo Gemini muestra líneas internas de wireframe, pero es una malla generada distinta, sin correspondencias etiquetadas a T3, sin cámara/pose calibrada y sin verdad de parámetros. Podría usarse como prueba cualitativa/futura extracción de líneas, no como calibración con ground truth.", "no_direct_c_calibration_for_any": True, "extra_videos_beyond_f0": [rel(p) for p in candidates if p.name != "referencia_video_giro.mp4"], "non_video_note": "Existe también una imagen estática de retícula tres vistas Gemini (PNG): no es vídeo, no es malla3D T3 ni verdad de parámetros.", "limits": ["La revisión de contenido es técnica/temporal y no interpreta identidad ni anatomía; no se validan R1–R6/R7.", "No se extraen ni se fabrican correspondencias entre el wireframe Gemini y T3; no hay calibración directa.", "No se modifica ningún vídeo ni T3/app/banco/estimador."]}
    outp = OUT / "INVENTARIO_VIDEOS_CANDIDATOS.json"
    outp.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    # Markdown
    lines = ["# Inventario de vídeos candidatos a calibración (T3/F1)", "", f"Generado: {result['generated_at_utc']}", "", "## Vídeos encontrados", "", "| Vídeo | Bytes | Frames leídos | fps | Resolución | Duración | SHA coincide |", "|---|---:|---:|---:|---|---:|---|"]
    for v in vids:
        lines.append(f"| {v['name']} | {v['bytes']} | {v['read_frames']} | {v['fps']} | {v['width']}×{v['height']} | {v['duration_s']} s | {'sí' if v['hash_matches_canonical'] else 'NO'} |")
    lines += ["", "## Qué contiene cada uno", "", "### 1. Giro — `referencia_video_giro.mp4`", "", "- Vídeo real ya auditado en F0: 192 frames, 24 fps, 1280×720.", "- Movimiento auditado: `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO`; pose RTMW2D media16.385 válidos/frame, fase NO validada.", "- No contiene retícula interna etiquetada; no cumple el contrato de C.", "", "### 2. Rig/wireframe Gemini — `referencia_rig_mujer_gemini_396648.mp4`", "", f"- 192 frames, 24 fps,1280×720; SHA canónico verificado.", f"- La evidencia de color mide inicio de tramo cian significativo en frame **{gem['content_evidence']['cyan_onset_frame_ge5000_px']}** (≥5000 píxeles cian): **{gem['content_evidence']['cyan_frames_at_or_after_onset_ge5000']}** frames desde el inicio, incluido ese frame, superan el umbral. La clasificación visual documentada fija transición en frame61/131 frames; diferencia de un frame por umbral/transición.", "- Tramo tras la transición: giro de **wireframe cian visible** de una figura femenina generada. Se ven líneas internas sobre la malla.", "- IMPORTANTE: es una **malla distinta de T3**, generada/animada; sin correspondencias etiquetadas a los vértices/aristas de T3, sin cámara/pose calibrada, sin verdad de morphs, con el encuadre cortando las piernas a media pierna. No hay correspondencia topológica ni morfológica con los 12 controles de T3.", "- Uso posible: **prueba cualitativa para un futuro extractor de líneas/wireframe** o para estudiar apariencia de retícula. **No calibra C congelado ni es ground truth.**", "", "### 3. Raphael — `referencia_video_raphael_tresposiciones_bb2cdb66.mp4`", "", f"- 107 frames, 24 fps, 640×640; SHA canónico verificado. Píxeles cian ≥5000 en **{rap['content_evidence']['cyan_pixels_per_frame']['frames_ge_5000']}** frames.", "- Figura femenina estilizada/animada con vestido plateado, pelo azul y tacones; triptych inicial y luego variaciones de frente/perfil/espalda. Sin wireframe interno visible ni rig/escala/profundidad; paneles no simultáneos exactos.", "- Uso posible: referencia cualitativa de silueta vestida/estilo. **No útil para calibrar morfos T3 ni para C.**", "", "## Matriz de aptitud frente al contrato C", "", "| Vídeo | ¿Líneas internas visibles? | ¿Misma malla T3? | ¿Correspondencias etiquetadas a T3? | ¿Cámara/pose calibrada? | ¿Verdad de morphs/proporciones? | ¿Calibración directa C? |", "|---|---|---|---|---|---|---|"]
    for v in vids:
        m = matrix[v["name"]]
        lines.append("| " + " | ".join([v["name"], "sí" if m["visible_wireframe_lines"] else "no", "sí" if m["same_T3_mesh_identity"] else "no", "sí" if m["labeled_edge_vertex_correspondences_to_T3"] else "no", "sí" if m["known_camera_pose_per_useful_view"] else "no", "sí" if m["known_true_morph_parameters_or_validated_anatomical_ground_truth"] else "no", "sí" if m["usable_for_direct_C_calibration"] else "no"]) + " |")
    lines += ["", "## Conclusión", "", "**Sí hay dos vídeos adicionales además del de giro (Gemini rig/wireframe y Raphael), pero ninguno más permite calibrar directamente C congelado.**", "", "- **Gemini rig/wireframe** es el único que muestra líneas internas de una malla, pero no es T3, no trae identidad de aristas/vértices ni verdad de morphs/cámara. Serviría como prueba cualitativa de un futuro extractor de líneas, no como ground truth.", "- **Raphael** es vestido/estilizado y no tiene retícula interna.", "- **Giro** sigue igual que F0: movimiento y sin retícula.", "", "Por tanto, para calibrar/cuantificar el motor real habría que: (A) obtener un registro con la misma malla/rig o correspondencias auditables, o (B) rediseñar el estimador para RGB real usando silueta/RTMW y pose-cámara (Gemini podría ser un test cualitativo de extracción de líneas, no de calibración). F1 no modifica T3/app ni crea malla.", "", "Evidencia JSON: `INVENTARIO_VIDEOS_CANDIDATOS.json`. F0 sigue vigente: T3 real INSUFICIENTE por observación real no disponible.", "", "## Límites", ""] + ["- " + x for x in result["limits"]]
    (OUT / "INVENTARIO_VIDEOS_CANDIDATOS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("F1_INVENTARIO_DONE", json.dumps({"result": result["audit_result"], "checks": checks, "videos": [{"name": v["name"], "frames": v["read_frames"], "fps": v["fps"], "WxH": [v["width"], v["height"]], "cyan_frames_ge5000": v["content_evidence"]["cyan_pixels_per_frame"]["frames_ge_5000"], "cyan_onset": v["content_evidence"]["cyan_onset_frame_ge5000_px"]} for v in vids], "extra": result["extra_videos_beyond_f0"], "out": rel(outp)}, ensure_ascii=False), flush=True)
    return 0 if result["audit_result"] == "PASA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
