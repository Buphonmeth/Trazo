#!/usr/bin/env python3
"""Alta/medición del video referencia Raphael (107 frames, 640x640, 24 fps).

- Contacto denso 28 muestras y MAD entre los tres tercios en TODOS los frames.
- Revisión visual de transiciones (fases aproximadas, sin auto-clasificación engañosa).
- TrazoMeasure nativo en 12 paneles clave: frame0 (triptych real) y los 3 paneles
  de los frames 48/68/88 (frente/perfil/espalda repetidos) para dispersión.
No modifica el video original ni la malla.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "docs/references/imagenes/referencia_video_raphael_tresposiciones_bb2cdb66.mp4"
OUT = ROOT / "docs/references"
MEDIA = ROOT / "docs/media/3d/raphael_ref_video"
NATIVE = OUT / "raphael_video_native"
MEASURE = ROOT / "dist/measure/TrazoMeasure.exe"
MODEL = ROOT / "dist/measure/birefnet-general-lite.onnx"
# terceros horizontales tras revisar la imagen: 640/3, con margen para no incluir líneas divisorias
PANELS = [(3, 210), (216, 423), (429, 636)]
KEY = {0: ["front", "profile", "back"], 48: ["front", "front", "front"], 68: ["profile", "profile", "profile"], 88: ["back", "back", "back"]}
PHASES = [
    {"range": [0, 36], "label": "triptych inicial: frente/perfil/espalda etiquetados, con convergencia gradual", "boundary_uncertainty_frames": 2},
    {"range": [37, 43], "label": "transición a frente", "boundary_uncertainty_frames": 2},
    {"range": [44, 54], "label": "tres paneles orientación frente", "boundary_uncertainty_frames": 2},
    {"range": [55, 59], "label": "transición a perfil", "boundary_uncertainty_frames": 2},
    {"range": [60, 75], "label": "tres paneles orientación perfil", "boundary_uncertainty_frames": 2},
    {"range": [76, 84], "label": "transición a espalda", "boundary_uncertainty_frames": 2},
    {"range": [85, 106], "label": "tres paneles orientación espalda", "boundary_uncertainty_frames": 2},
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    MEDIA.mkdir(parents=True, exist_ok=True); NATIVE.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(VIDEO)); frames = []; stats = []; fps = cap.get(cv2.CAP_PROP_FPS); W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    thumbs = []
    while True:
        ok, im = cap.read()
        if not ok: break
        f = len(frames); frames.append(im)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        ps = [g[38:640, a:b].astype(np.float32) for a, b in PANELS]
        d01 = float(np.mean(np.abs(ps[0] - ps[1]))); d12 = float(np.mean(np.abs(ps[1] - ps[2]))); d02 = float(np.mean(np.abs(ps[0] - ps[2])))
        stats.append({"frame": f, "mad_panel_0_1": round(d01, 4), "mad_panel_1_2": round(d12, 4), "mad_panel_0_2": round(d02, 4),
                      "mad_mean": round((d01 + d12 + d02) / 3, 4)})
        if f % 4 == 0 or f == 106:
            t = cv2.resize(im, (256, 256)); cv2.putText(t, str(f), (6, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 0, 255), 2); thumbs.append(t)
    cap.release()
    n = len(frames)
    while len(thumbs) % 5: thumbs.append(np.zeros_like(thumbs[0]))
    cv2.imwrite(str(MEDIA / "contacto_denso_28muestras.png"), np.vstack([np.hstack(thumbs[i:i + 5]) for i in range(0, len(thumbs), 5)]))
    # copiar contactos de transición ya revisados
    for nm in ["raphael_transition_front.png", "raphael_transition_side.png", "raphael_transition_back.png"]:
        p = ROOT / "build" / nm
        if p.exists():
            import shutil; shutil.copy2(p, MEDIA / nm.replace("raphael_", "transicion_"))
    panels_out = []
    for f in [0, 48, 68, 88]:
        full = frames[f]; cv2.imwrite(str(MEDIA / f"frame_{f:03}.png"), full)
        for j, (a, b) in enumerate(PANELS):
            crop = full[:, a:b].copy(); cp = MEDIA / f"panel_f{f:03}_{j}.png"; cv2.imwrite(str(cp), crop)
            orientation = KEY[f][j]; stem = f"f{f:03}_{j}_{orientation}"
            mask = NATIVE / f"mask_{stem}.bmp"; mj = NATIVE / f"measure_{stem}.json"
            r = subprocess.run([str(MEASURE), str(MODEL), str(cp), str(mask), str(mj)], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
            txt = r.stdout.decode("utf-8", "replace")
            if r.returncode != 0 or not mj.exists():
                print("MEASURE_FAIL", f, j, txt[-800:], flush=True); raise SystemExit(1)
            d = json.loads(mj.read_text(encoding="utf-8")); bx = d["bbox"]
            panels_out.append({"frame": f, "panel_index": j, "orientation_reviewed": orientation, "crop_x_range": [a, b],
                               "crop_png": str(cp.relative_to(ROOT)).replace("\\", "/"), "mask_bmp": str(mask.relative_to(ROOT)).replace("\\", "/"),
                               "native_json": str(mj.relative_to(ROOT)).replace("\\", "/"), "frame_sha256": sha(MEDIA / f"frame_{f:03}.png"),
                               "crop_sha256": sha(cp), "foreground_px": d.get("foreground_px"), "bbox": bx,
                               "bbox_width_px": bx[2] - bx[0] + 1, "bbox_height_px": bx[3] - bx[1] + 1,
                               "centroid": d.get("centroid"), "max_row_width_px": d.get("max_row_width_px"),
                               "max_row_width_y": d.get("max_row_width_y"), "bands_pct_height": d.get("bands_pct_height"),
                               "measure_returncode": r.returncode, "measure_stdout_tail": txt.strip().splitlines()[-2:]})
    # repetibilidad de las tres reproducciones por orientación (frames 48/68/88)
    rep = {}
    for f in [48, 68, 88]:
        rows = [p for p in panels_out if p["frame"] == f]
        if not rows: continue
        vals = {k: [p[k] for p in rows] for k in ["foreground_px", "bbox_width_px", "bbox_height_px", "max_row_width_px"]}
        orientation = rows[0]["orientation_reviewed"]
        def st(v):
            a = np.asarray(v, dtype=float); mean = float(a.mean())
            return {"n": len(v), "mean": round(mean, 3), "sd": round(float(a.std(ddof=0)), 3),
                    "cv_percent": round(100 * float(a.std(ddof=0)) / mean, 3) if mean else None,
                    "min": float(a.min()), "max": float(a.max())}
        rep[orientation] = {"frame": f, **{k: st(v) for k, v in vals.items()}}
    summary = {
        "schema": "trazo.raphael_reference_video_measurements/1", "source": "docs/references/imagenes/referencia_video_raphael_tresposiciones_bb2cdb66.mp4",
        "source_sha256": sha(VIDEO), "bytes": VIDEO.stat().st_size, "frames": n, "fps": fps, "width": W, "height": H,
        "duration_s": round(n / fps, 3) if fps else None,
        "temporal_audit": {"contact_sheet": "docs/media/3d/raphael_ref_video/contacto_denso_28muestras.png",
                           "samples": "cada 4 frames + frame 106 (28 muestras)", "all_frames": n,
                           "panel_mad_all_frames": stats,
                           "panel_mad_summary": {"min": min(s["mad_mean"] for s in stats), "max": max(s["mad_mean"] for s in stats),
                                                 "first": stats[0]["mad_mean"], "last": stats[-1]["mad_mean"],
                                                 "interpretation": "MAD baja de ~30 a ~14: los tercios convergen de tres vistas distintas a tres orientaciones repetidas; la MAD no identifica por sí sola la orientación"},
                           "phases_reviewed_visually": PHASES,
                           "orientation_method": "revisión visual de contactos densos y de transición; la clasificación automática por plantilla se descartó por confundir perfil/espalda en algunos frames"},
        "key_frames": {"frame0_triptych": 0, "front_repeat": 48, "profile_repeat": 68, "back_repeat": 88},
        "native_measurements": panels_out,
        "repeatability": rep,
        "limitations": ["Video de figura femenina estilizada/animada; no es fotografía métrica ni escaneo.",
                        "No hay escala métrica, profundidad 3D ni rig/huesos visibles; no es una tercera cámara calibrada.",
                        "El video muta: no es un giro limpio de una misma malla; los paneles convergen a la misma orientación.",
                        "Los contornos incluyen ropa, pelo, tacones y pose; no son anatomía desnuda; pueden incluir suelos/rejilla si el medidor los capta.",
                        "Los frames repetidos 48/68/88 no son la misma malla: la dispersión entre paneles mide variación del video, no error de un modelo.",
                        "No valida R1–R6/R7 ni desbloquea measurement_fit; no sustituye referencias de la elfa."],
        "read_at": "2026-12-21",
    }
    (OUT / "raphael_video_measurements.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("RAPHAEL_MEASURED", n, "frames;", len(panels_out), "native panels;", [(k, v["foreground_px"]["mean"]) for k, v in rep.items()])


if __name__ == "__main__":
    main()
