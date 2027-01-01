#!/usr/bin/env python3
"""R6 corregido: plenitud/pliegue interno (hueco) en la fila de areolas.

Proxy de luminancia: cleft_depth_ratio = 1 - min(perfil central ±30% halfsep) /
mediana(flancos ±25–40% halfsep). NO es distancia física ni verdad universal.
"""
from __future__ import annotations
import cv2, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "docs/references/breast_separation_reference_metrics.json"
OUT = ROOT / "docs/references/r6_cleft"
MEDIA = ROOT / "docs/media/3d/r6_cleft"
T3_IMAGES = {"T3_baseline": "docs/media/3d/candidates/t3_morph_v01/baseline_front.png", "T3_v03_legs": "docs/media/3d/candidates/t3_morph_v03_legs/candidate_front.png"}


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def measure(im, xL, xR, y):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); prof = g[max(0, y - 6):y + 7].mean(axis=0); mid = int(round((xL + xR) / 2)); hs = (xR - xL) / 2.0; sm = cv2.GaussianBlur(prof.reshape(1, -1), (0, 0), 2).ravel()
    lo, hi = int(mid - .3 * hs), int(mid + .3 * hs); s = float(sm[lo:hi + 1].min()); flank = np.r_[sm[int(mid - .4 * hs):int(mid - .25 * hs)], sm[int(mid + .25 * hs):int(mid + .4 * hs)]]; med = float(np.median(flank)); center = float(sm[mid])
    return {"areola_mid_y": y, "areola_x_left": xL, "areola_x_right": xR, "areola_center_sep_px": xR - xL, "half_separation_px": hs, "center_luminance_gray": round(center, 3), "flank_median_luminance_gray": round(med, 3), "central_min_luminance_gray": round(s, 3), "cleft_depth_ratio": round(1.0 - s / med, 4), "center_dark_ratio": round(1.0 - center / med, 4), "method": "gris8; perfil promedio y±6 px; mediana flancos ±25–40% half-separation; mínimo ventana central ±30% half-separation; ratio adimensional; mayor=pliegue interno más profundo"}


def main():
    OUT.mkdir(parents=True, exist_ok=True); MEDIA.mkdir(parents=True, exist_ok=True)
    poses = json.loads(REF.read_text(encoding="utf-8"))["poses"]; rows = []; crops = []
    for tag, v in poses.items():
        imgp = ROOT / "docs/references/imagenes/elfa_poses" / f"{tag}.jpg"; im = cv2.imread(str(imgp)); c = v["areola_centers_px"]; xL, xR = sorted([int(c[0][0]), int(c[1][0])]); y = int(round((c[0][1] + c[1][1]) / 2)); mm = measure(im, xL, xR, y); mm.update({"id": tag, "kind": "reference_pose", "valid_reference": tag != "07_arrodillada_lago", "quality_flag": "POSE07_EXCLUDED_FROM_R6_MEDIAN" if tag == "07_arrodillada_lago" else None, "image": str(imgp.relative_to(ROOT)).replace("\\", "/")}); rows.append(mm)
    for tag, rel in T3_IMAGES.items():
        im = cv2.imread(str(ROOT / rel)); mm = measure(im, 381, 520, 400); mm.update({"id": tag, "kind": "T3_candidate", "valid_reference": False, "image": rel}); rows.append(mm)
    valid = [r for r in rows if r["kind"] == "reference_pose" and r["valid_reference"]]; t3 = rows[-1]; vals = [r["cleft_depth_ratio"] for r in valid]; stats = {"n": len(valid), "median": round(float(np.median(vals)), 4), "min": round(float(min(vals)), 4), "max": round(float(max(vals)), 4), "excluded": "07_arrodillada_lago"}; inside = stats["min"] <= t3["cleft_depth_ratio"] <= stats["max"]
    status = "R6_NO_VALIDADO / T3_POCO_PLIEGUE_INTERNO" if not inside or t3["cleft_depth_ratio"] < stats["median"] else "R6_PROXY_DENTRO_RANGO / NO_VALIDADO"
    reg = {"schema": "trazo.r6_cleft_profile/1", "generated_at": now(), "status": status, "definition": "R6 se evalúa por plenitud interna/pliegue/hueco entre bordes mediales a la altura de areola; no por mover centros de areola", "proxy_metric": "cleft_depth_ratio (1 - min central/mediana flancos; mayor=pliegue más profundo/plenitud interna)", "reference_stats": stats, "rows": rows, "t3_baseline": {"cleft_depth_ratio": rows[-2]["cleft_depth_ratio"], "center_dark_ratio": rows[-2]["center_dark_ratio"], "image": rows[-2]["image"]}, "t3_v03": {"cleft_depth_ratio": t3["cleft_depth_ratio"], "center_dark_ratio": t3["center_dark_ratio"], "image": t3["image"]}, "interpretation": {"t3_in_reference_range": bool(inside), "t3_vs_reference_median": round(t3["cleft_depth_ratio"] - stats["median"], 4), "reference_observation": "referencias válidas tienen pliegue interno oscuro/profundo; T3 muestra puente de piel central más plano/claro", "limitations": ["Proxy de luminancia dependiente de iluminación/render, no distancia anatómica universal.", "La sombra no mide por sí sola el origen mamario 3D; es indicador de plenitud/pliegue visible.", "No validar R6 solo con este proxy; requiere revisión visual/3D y aprobación."], "no_areola_center_verdict": True}, "measurement_fit": False, "r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    (OUT / "R6_CLEFT_PROFILE.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    corr = {"schema": "trazo.r6_correction/1", "generated_at": now(), "status": "R6_DEFINICION_CORREGIDA / ENFOQUE_ANTERIOR_INVALIDADO / SIN_CANDIDATO_R6", "previous_approach_invalidated": {"files": ["docs/references/r6_samples/R6_SAMPLES.json", "docs/references/r6_samples/R6_COMPENSATION_PROBE.json", "docs/references/r6_homogeneous/R6_HOMOGENEO_T3.json"], "reason": "La escalera breast-dist-decr movió areola/pezón y centros; R6 se refiere a mamas que nacen juntas/plenitud interna/escote continuo, no a juntar pezones.", "previous_status": "R6_MUESTRA_RECHAZADA_POR_MALLA; sus cifras quedan como evidencia de intento, no como solución R6"}, "available_breast_controls": ["breast-trans-down", "breast-point-decr", "breast-volume-vert-down", "breast-dist-decr"], "root_origin_control_present": False, "new_definition": {"primary_visual": "plenitud interna/pliegue entre bordes mediales y continuidad del escote", "proxy": reg["proxy_metric"], "reference_stats": stats, "t3_cleft_depth_ratio": t3["cleft_depth_ratio"], "t3_in_reference_range": bool(inside), "conclusion": "T3 tiene .149 vs referencias .592–.780 de profundidad relativa de pliegue: poco pliegue interno/puente central plano. R6 NO validado; no se encontró control T3 de origen/raíz."}, "decision": "NO usar breast-dist-decr como arreglo R6; no hay morph raíz/origen en T3. Para mejorar R6 hace falta nueva geometría/control de origen de mama o anclaje medial, con medidas repetidas de pliegue y R4/R5; no inventar candidato. R7 sigue bloqueado por gate.", "next_required": ["definir/implementar control geométrico de asiento/origen mamario (no simple dist-decr)", "medir cleft_depth_ratio y R6 en referencias/T3 con iluminación homogénea", "verificar R4/R5/R1–R3 y congelar geometría antes de R7"], "measurement_fit": False, "r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    (OUT / "R6_CORRECTION_REGISTRY.json").write_text(json.dumps(corr, ensure_ascii=False, indent=2), encoding="utf-8")
    # marcar intentos previos como invalidados, conservándolos
    sp = ROOT / "docs/references/r6_samples/R6_SAMPLES.json"; old = json.loads(sp.read_text(encoding="utf-8")); old["status_before_correction"] = old.get("status"); old["status"] = "R6_ENFOQUE_INVALIDADO / MOVER_AREOLA_NO_ES_ORIGEN_MAMA"; old["superseded_by"] = "docs/references/r6_cleft/R6_CORRECTION_REGISTRY.json"; sp.write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
    cp = ROOT / "docs/references/r6_samples/R6_COMPENSATION_PROBE.json"; co = json.loads(cp.read_text(encoding="utf-8")); co["status"] = "PROBE_OBSOLETA_POR_DEFINICION_R6"; co["superseded_by"] = "docs/references/r6_cleft/R6_CORRECTION_REGISTRY.json"; cp.write_text(json.dumps(co, ensure_ascii=False, indent=2), encoding="utf-8")
    # hoja de perfiles/recortes
    tile, cols = 260, 3; n = len(rows); rows_n = (n + cols - 1) // cols; sh = Image.new("RGB", (cols * (tile + 10) + 10, rows_n * (tile + 50) + 60), (24, 27, 34)); dr = ImageDraw.Draw(sh)
    try: f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16); fs = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
    except Exception: f = fs = ImageFont.load_default()
    dr.text((10, 10), "Trazo · R6 corregido: pliegue/hueco interno (mayor ratio = más pliegue) · NO VALIDADO", fill=(255, 195, 90), font=f)
    for i, r in enumerate(rows):
        im = Image.open(ROOT / r["image"]).convert("RGB"); cx = (r["areola_x_left"] + r["areola_x_right"]) // 2; cy = r["areola_mid_y"]; hs = r["half_separation_px"]; box = (max(0, int(cx - .85 * hs)), max(0, cy - int(.7 * hs)), min(im.width, int(cx + .85 * hs)), min(im.height, cy + int(.8 * hs))); crop = im.crop(box).resize((tile, tile), Image.LANCZOS); x = 10 + (i % cols) * (tile + 10); y = 60 + (i // cols) * (tile + 50); sh.paste(crop, (x, y)); dr.text((x, y + tile + 2), f"{r['id']} · ratio {r['cleft_depth_ratio']:.3f}", fill=(110, 230, 150) if r["valid_reference"] else ((255, 180, 80) if r["kind"] == "T3_candidate" else (160, 170, 185)), font=fs)
    spath = MEDIA / "r6_cleft_crops.png"; sh.save(spath); print("R6_CLEFT_OK", json.dumps({"status": status, "reference_stats": stats, "t3_cleft_depth_ratio": t3["cleft_depth_ratio"], "t3_in_range": inside, "sheet": str(spath.relative_to(ROOT)).replace("\\", "/")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
