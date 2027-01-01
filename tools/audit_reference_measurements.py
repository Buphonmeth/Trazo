#!/usr/bin/env python3
"""Auditoría reproducible de TODAS las medidas de referencias de Trazo.

Verifica existencia, parseo, SHA-256 y conteos mínimos por grupo, y escribe el
registro maestro que debe consumir la siguiente corrección de la base.
No modifica referencias, medidas, mallas ni el gate measurement_fit.
Uso: python tools/audit_reference_measurements.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "docs/references"
MEDIA = ROOT / "docs/media/3d"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def info(rel: str) -> dict:
    p = ROOT / rel
    return {"path": rel, "exists": p.exists(), "bytes": p.stat().st_size if p.exists() else 0,
            "sha256": sha(p) if p.exists() else None}


def j(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def parse_measurement(rel: str) -> dict:
    """Devuelve el recuento de datos reales y un esquema por archivo."""
    p = ROOT / rel
    if not p.exists():
        return {"parsed": False, "error": "missing"}
    try:
        if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".bmp", ".mp4"):
            return {"parsed": True, "format": p.suffix.lower()[1:], "counts": {"binary_asset": True}}
        if p.suffix == ".npz":
            z = np.load(p, allow_pickle=True)
            return {"parsed": True, "format": "npz", "arrays": {k: list(z[k].shape) for k in z.files},
                    "counts": {"frames": int(len(z["frames"])) if "frames" in z.files else 0,
                               "bands": int(z["bands"].shape[1]) if "bands" in z.files and z["bands"].ndim > 1 else 0},
                    "channels": [str(x) for x in z["channel_names"]] if "channel_names" in z.files else []}
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return {"parsed": False, "error": repr(e)}
    counts = {}
    name = p.name
    if name == "reference_measurements.json":
        lm = d.get("landmarks", {})
        counts = {"key_measurements": len(d.get("key_measurements", [])),
                  "landmarks_total": sum(len(v) for v in lm.values()) if isinstance(lm, dict) else 0,
                  "landmarks_by_view": {k: len(v) for k, v in lm.items()} if isinstance(lm, dict) else {},
                  "curves": len(d.get("curves", {}))}
    elif name == "reference_library.json":
        counts = {"records": len(d.get("records", {}))}
    elif name == "reference_library_derived.json":
        counts = {"records": len(d)}
    elif name in ("auto_azul.json", "auto_rosa.json"):
        counts = {k: len(v) for k, v in d.items() if isinstance(v, (list, dict)) and k not in ("models", "mask_stats", "depth_regions_mean")}
        counts["metrics_containers"] = sum(1 for v in d.values() if isinstance(v, (list, dict)))
    elif name == "elfa_poses_auto.json":
        ps = list(d.values())
        counts = {"poses": len(ps), "pose_points_each": sorted({len(x.get("pose_points_0_22", [])) for x in ps}),
                  "bones_each": sorted({len(x.get("bones", [])) for x in ps}),
                  "curves_person_total": sum(len(x.get("curves_person", [])) for x in ps),
                  "poses_with_quality_flags": sum(1 for x in ps if x.get("quality_flags"))}
    elif name == "video_measurements.json":
        fr = d.get("frames", {})
        counts = {"frames_measured": len(fr), "frame_keys": list(fr)[:20], "observations": len(d.get("observations", [])),
                  "derived_keys": list(d.get("derived", {}))}
    elif name == "breast_separation_reference_metrics.json":
        counts = {"poses": len(d.get("poses", [])), "summary_keys": list(d.get("summary", {}))}
    elif name == "rig_video_wireframe_measurements.json":
        counts = {"video_frames": d.get("frames"), "wireframe_frames": d.get("wireframe_frames"),
                  "keyframes": len(d.get("keyframes", [])), "frames_data": len(d.get("frames_data", [])),
                  "section_transition_frame": d.get("section_transition_frame")}
    elif name == "raphael_video_measurements.json":
        counts = {"frames": d.get("frames"), "native_panels": len(d.get("native_measurements", [])),
                  "repeat_orientations": list(d.get("repeatability", {}).keys()),
                  "key_frames": d.get("key_frames"), "phases": len(d.get("temporal_audit", {}).get("phases_reviewed_visually", []))}
    elif name == "reticula_tresvistas_gemini_measurements.json":
        counts = {"panels": len(d.get("panels", [])),
                  "panel_names": [x.get("name") for x in d.get("panels", [])],
                  "native_panel_bboxes": {x.get("name"): x.get("bbox_local_including_panel_x") for x in d.get("panels", [])}}
    elif name == "appmeasure_ref04.json":
        counts = {"width": d.get("width"), "height": d.get("height"), "foreground_px": d.get("foreground_px"),
                  "rows": len(d.get("rows", [])), "bands_pct_height": len(d.get("bands_pct_height", []))}
    elif name == "ref04_lower_marks_r7_inventory.json":
        counts = {"foreground_px": d.get("foreground_px"), "rows": d.get("rows"),
                  "all_marks_included": d.get("all_marks_included"),
                  "applied_to_current_3d_base": d.get("application_status", {}).get("applied_to_current_3d_base")}
    elif name.startswith("measure_") and ("rig_video_native" in rel or "reticula_gemini_native" in rel or "raphael_video_native" in rel):
        counts = {"foreground_px": d.get("foreground_px"), "rows": len(d.get("rows", [])),
                  "bbox": d.get("bbox")}
    return {"parsed": True, "format": "json", "counts": counts}


def group_summary(name, title, originals, files, expected, gaps):
    entries = []
    for rel in files:
        e = info(rel)
        e["measurement"] = parse_measurement(rel) if e["exists"] else {"parsed": False, "error": "missing"}
        entries.append(e)
    orig = []
    for rel in originals:
        p = ROOT / rel
        if p.is_dir():
            orig.append({"path": rel, "kind": "directory", "exists": True, "sha256": None})
        else:
            orig.append({"path": rel, "exists": p.exists(), "sha256": sha(p) if p.exists() else None})
    return {"id": name, "title": title, "originals": orig, "measurement_files": entries,
            "expected_min_counts": expected, "known_gaps": gaps}


groups = []
groups.append(group_summary(
    "three_view", "Giro de tres vistas vestido (frontal/perfil/espalda)",
    ["docs/references/imagenes/referencia_giro_3vistas.png"],
    ["docs/references/reference_measurements.json"],
    {"key_measurements": 51, "landmarks_total": 155, "curves": 7},
    ["landmarks de zonas tapadas por vestido son estimados; ver meta.uncertainty_px y caveats",
     "la ruta meta.sources.video se corrigió al video canónico tras comprobar SHA-256 idéntico; no se alteró ninguna medida"]))
groups.append(group_summary(
    "blue", "Referencia azul vestida",
    ["docs/references/imagenes/referencia_azul_vestido.jpg"],
    ["docs/references/auto_azul.json", "docs/references/reference_library.json", "docs/references/reference_library_derived.json"],
    {"key_rows": 19, "pose_points_0_22": 23, "metrics_containers": 10},
    ["medidas de silueta/depth incluyen ropa y zonas tapadas; no sustituyen medición anatómica directa"]))
groups.append(group_summary(
    "rose", "Referencia rosa de combate",
    ["docs/references/imagenes/referencia_rosa_combate.jpg"],
    ["docs/references/auto_rosa.json", "docs/references/reference_library.json", "docs/references/reference_library_derived.json"],
    {"key_rows": 23, "pose_points_0_22": 23, "metrics_containers": 10},
    ["medidas de silueta/depth incluyen ropa y pose dinámica; no sustituyen medición anatómica directa"]))
groups.append(group_summary(
    "eight_nude_poses", "Ocho poses sin ropa: detalles anatómicos faltantes (R1–R6/R7)",
    ["docs/references/imagenes/elfa_poses"],
    ["docs/references/elfa_poses_auto.json", "docs/references/breast_separation_reference_metrics.json",
     "docs/references/appmeasure_ref04.json"],
    {"poses": 8, "pose_points_each": [23], "bones_each": [12], "breast_poses": 8, "app_rows": 1371, "app_bands": 21},
    ["pose 07 (arrodillada_lago) tiene quality_flags y se excluye de la mediana R6; no se borra",
     "R7 se midió como capa/inventario en ref04; 0 marcas aplicadas a la malla MPFB/hull actual"]))
groups.append(group_summary(
    "original_video", "Video de giro original (192 frames, 1280×720, 24 fps)",
    ["docs/references/imagenes/referencia_video_giro.mp4"],
    ["docs/references/video_measurements.json"],
    {"frames_measured": 6, "observations": 5},
    ["video_measurements.json contiene 6 frames clave y 12 paneles, no un barrido por frame; el contacto denso de 25 frames se revisó y las zonas tapadas se marcan",
     "no se declara barrido exhaustivo por frame del video original"]))
groups.append(group_summary(
    "rig_wireframe_gemini", "Video rig/wireframe femenino aportado por Gemini (frames 61–191 wireframe)",
    ["docs/references/imagenes/referencia_rig_mujer_gemini_396648.mp4"],
    ["docs/references/rig_video_wireframe_measurements.json", "docs/references/rig_video_wireframe_profiles.npz",
     "docs/references/rig_video_native/measure_096.json", "docs/references/rig_video_native/measure_128.json",
     "docs/references/rig_video_native/measure_152.json", "docs/references/rig_video_native/measure_184.json"],
    {"video_frames": 192, "wireframe_frames": 131, "bands": 101, "rig_native_files": 4},
    ["El encuadre corta a media pierna: no hay pies/pantorrillas completas ni huesos de rig visibles; no se miden como observados",
     "es una malla femenina similar, no la elfa; solo insumo estructural/proporcional",
     "el primer canal longest/central-run del barrido cian se descartó por huecos de líneas; se guarda ancho total y número de intervalos"]))
groups.append(group_summary(
    "r7_marks_asset", "Capa R7 de marcas 2D bajo los senos (ref04)",
    ["docs/references/imagenes/elfa_poses/04_sentada_frontal_brazos_abajo.jpg"],
    ["docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_inventory.json",
     "docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_rgba.png",
     "docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_mask.png"],
    {"foreground_px": 368233, "all_marks_included": True},
    ["es una capa/inventario 2D verificable, no una aplicación a la malla: applied_to_current_3d_base=0",
     "no se filtran marcas; RGB original idéntico y alpha=máscara comprobados en pasada previa"]))

groups.append(group_summary(
    "grid_three_panels", "Retícula ilustrativa femenina en tres vistas (Gemini, 585025 Dm7)",
    ["docs/references/imagenes/referencia_reticula_tresvistas_gemini_585025.png"],
    ["docs/references/reticula_tresvistas_gemini_measurements.json",
     "docs/references/reticula_gemini_native/measure_0.json",
     "docs/references/reticula_gemini_native/measure_1.json",
     "docs/references/reticula_gemini_native/measure_2.json"],
    {"panels": 3, "panel_names": ["frontal", "perfil", "espalda"]},
    ["Imagen generada por IA ('Made with Google AI'); no es fotografía ni escaneo 3D",
     "La retícula está dibujada sobre ropa/pelo, no es malla 3D ni tiene escala/spacing/calibración; no permite coordenadas 3D exactas",
     "Contornos con vestido, pelo, tacones y pose; perfil ilustrativo no garantiza proyección ortográfica; no mide anatomía desnuda ni volumen real",
     "Solo insumo estructural/proporcional; no valida identidad de la elfa, R1–R6 ni R7"]))

groups.append(group_summary(
    "raphael_video_reference", "Video Raphael: figura femenina estilizada en tres posiciones (107 frames, 640×640, 24 fps)",
    ["docs/references/imagenes/referencia_video_raphael_tresposiciones_bb2cdb66.mp4"],
    ["docs/references/raphael_video_measurements.json",
     "docs/references/raphael_video_native/measure_f000_0_front.json", "docs/references/raphael_video_native/measure_f000_1_profile.json", "docs/references/raphael_video_native/measure_f000_2_back.json",
     "docs/references/raphael_video_native/measure_f048_0_front.json", "docs/references/raphael_video_native/measure_f048_1_front.json", "docs/references/raphael_video_native/measure_f048_2_front.json",
     "docs/references/raphael_video_native/measure_f068_0_profile.json", "docs/references/raphael_video_native/measure_f068_1_profile.json", "docs/references/raphael_video_native/measure_f068_2_profile.json",
     "docs/references/raphael_video_native/measure_f088_0_back.json", "docs/references/raphael_video_native/measure_f088_1_back.json", "docs/references/raphael_video_native/measure_f088_2_back.json"],
    {"frames": 107, "native_panels": 12, "repeat_orientations": ["front", "profile", "back"]},
    ["Figura femenina estilizada/animada; no es fotografía métrica ni escaneo 3D; sin metadata de calibración ni escala.",
     "El video muta: triptych inicial (0–36) y luego los tercios convergen a orientación repetida (frente 44–54, perfil 60–75, espalda 85–106); transiciones aproximadas ±2 frames.",
     "No es un giro limpio de una única malla; los tres paneles de 48/68/88 son variaciones del video, no tres cámaras ni repeticiones exactas.",
     "Contornos con vestido plateado, pelo azul, tacones y pose; no anatomía desnuda ni volumen real. No hay huesos de rig visibles.",
     "Solo insumo adicional de forma/proporción; no valida R1–R6/R7 ni sustituye referencias de la elfa."]))

# Verificaciones concretas del registro
checks = {}
checks["all_groups_have_files_parsed"] = all(
    all(e["exists"] and e["measurement"].get("parsed") for e in g["measurement_files"]) for g in groups)
def all_file_hashes_ok():
    for g in groups:
        for e in g["measurement_files"]:
            if not e["exists"] or e["sha256"] != sha(ROOT / e["path"]):
                return False
        for o in g["originals"]:
            if o.get("kind") == "directory":
                continue
            if not o["exists"] or o["sha256"] != sha(ROOT / o["path"]):
                return False
    return True
checks["all_hashes_recomputed_ok"] = all_file_hashes_ok()

# Expectativas explícitas (si alguna falla, el script devuelve 2)
g = {x["id"]: x for x in groups}
c = lambda gid, fn: next((f for f in g[gid]["measurement_files"] if fn(f["path"])), None)
def counts(gid, part): return c(gid, lambda n: n.endswith(part))["measurement"]["counts"]
checks["three_view_min_51_155_7"] = (counts("three_view", "reference_measurements.json")["key_measurements"] >= 51 and
    counts("three_view", "reference_measurements.json")["landmarks_total"] >= 155 and counts("three_view", "reference_measurements.json")["curves"] >= 7)
checks["blue_keyrows19"] = counts("blue", "auto_azul.json").get("key_rows", 0) >= 19
checks["rose_keyrows23"] = counts("rose", "auto_rosa.json").get("key_rows", 0) >= 23
checks["eight_poses_23pts_12bones"] = (counts("eight_nude_poses", "elfa_poses_auto.json")["poses"] == 8 and
    counts("eight_nude_poses", "elfa_poses_auto.json")["pose_points_each"] == [23] and counts("eight_nude_poses", "elfa_poses_auto.json")["bones_each"] == [12])
checks["breast_eight_poses"] = counts("eight_nude_poses", "breast_separation_reference_metrics.json")["poses"] == 8
checks["video_6_frames"] = counts("original_video", "video_measurements.json")["frames_measured"] == 6
rig = counts("rig_wireframe_gemini", "rig_video_wireframe_measurements.json")
checks["rig_131wire_192total"] = rig["video_frames"] == 192 and rig["wireframe_frames"] == 131
checks["r7_368233"] = counts("r7_marks_asset", "ref04_lower_marks_r7_inventory.json")["foreground_px"] == 368233
checks["npz_101bands"] = next(e for e in g["rig_wireframe_gemini"]["measurement_files"] if e["path"].endswith(".npz"))["measurement"]["counts"]["bands"] == 101
checks["native_app_ref04_rows1371_bands21"] = counts("eight_nude_poses", "appmeasure_ref04.json").get("rows") == 1371 and counts("eight_nude_poses", "appmeasure_ref04.json").get("bands_pct_height") == 21
checks["grid_three_panels_native"] = counts("grid_three_panels", "reticula_tresvistas_gemini_measurements.json").get("panels") == 3 and all((x["measurement"].get("counts", {}).get("foreground_px") or 0) > 0 for x in g["grid_three_panels"]["measurement_files"] if x["path"].endswith(".json") and "reticula_gemini_native" in x["path"])

checks["raphael_107frames_12panels"] = counts("raphael_video_reference", "raphael_video_measurements.json").get("frames") == 107 and counts("raphael_video_reference", "raphael_video_measurements.json").get("native_panels") == 12
gaps = [
    "El video original tiene medidas por frame solo en 6 frames clave; el contacto denso de 25 muestras está revisado, no hay barrido de medidas por los 192 frames.",
    "El video wireframe Gemini corta a media pierna: faltan pies, pantorrillas completas y no se ven huesos de rig; es una malla femenina similar, no la elfa.",
    "R7 está inventariada en capa 2D (368 233 px) pero 0 marcas aplicadas a la malla; no es una validación de aplicación.",
    "La base MPFB R5v4 usada en la app no tiene validación completa R1–R6 sobre la geometría final; measurement_fit sigue false.",
    "reference_measurements.meta.sources.video se apuntó al video canónico (hash idéntico al de Downloads); no se cambiaron medidas.",
    "La retícula tres vistas de Gemini (585025 Dm7) es una imagen generada por IA, con líneas dibujadas sobre ropa/pelo: no tiene escala/spacing ni calibración, no es malla 3D y no permite calcular coordenadas 3D exactas. Solo es insumo estructural/proporcional.",
    "El video Raphael es una figura femenina estilizada/animada: triptych inicial 0–36, luego los tercios convergen a una misma orientación (frente/perfil/espalda repetidos); no es un giro limpio de una sola malla, no tiene escala calibrada/profundidad/rig y sus contornos incluyen ropa/pelo/tacones. Medido en 107 frames (MAD paneles) y 12 paneles nativos clave; no valida R1–R6/R7.",
]
master = {
    "schema": "trazo.measurement_registry/1", "version": 1,
    "generated_at": "2026-12-21",
    "purpose": "Registro maestro de TODAS las medidas por grupo de referencia; entrada obligatoria de la próxima corrección de la base. La presencia de datos NO valida la base ni implica measurement_fit=true.",
    "roots": {"references": "docs/references", "media": "docs/media/3d", "source_originals": "docs/references/imagenes"},
    "groups": groups, "checks": checks, "gaps": gaps,
    "next_model_fix": {
        "read_order": ["docs/references/REFERENCE_MEASUREMENTS_MASTER.json", "docs/references/reference_measurements.json",
                       "docs/references/elfa_poses_auto.json", "docs/references/breast_separation_reference_metrics.json",
                       "docs/references/video_measurements.json", "docs/references/rig_video_wireframe_measurements.json",
                       "docs/references/rig_video_wireframe_profiles.npz", "docs/references/reticula_tresvistas_gemini_measurements.json", "docs/references/raphael_video_measurements.json", "docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_inventory.json"],
        "base_must": ["validar R1–R6 sobre la geometría final (no solo parámetros/anchuras parciales)",
                      "aplicar R7 y verificar inventario entrada=atendidas",
                      "alinear con referencias/video; no inventar zonas ocultas",
                      "mantener measurement_fit false hasta completar y obtener aprobación del usuario"],
        "not_validated": True,
    },
    "checks_all_true": bool(all(checks.values())),
    "validated_for_measurement_fit": False,
}
out = D / "REFERENCE_MEASUREMENTS_MASTER.json"
out.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
print("MEASUREMENT_AUDIT", json.dumps({"groups": len(groups), "checks": checks, "all_true": all(checks.values()),
                                         "files": sum(len(g["measurement_files"]) for g in groups),
                                         "registry": str(out)}, ensure_ascii=False))
if not all(checks.values()):
    sys.exit(2)
