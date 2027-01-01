#!/usr/bin/env python3
"""TrazoGeometryFit — aproximación geométrica iterativa guiada por medidas del video.

Base: hull visual frame0 (assets/blender/video_hull_frame0_remesh_v2_candidate.blend).
Objetivo: anchuras exteriores de las máscaras del tríptico del video (frente y perfil).
Holdout: espalda (no se usa para ajustar).
Método: campo suave de escala X/Y por altura relativa; render real en cada iteración
(Blender), medición de anchuras del render y corrección multiplicativa regularizada;
verificación final con TrazoCompare.exe local (la app).
Aproximación comprobada y corregida; NO verdad anatómica ni base aprobada.
"""
from __future__ import annotations
import hashlib, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/references/geometry_fit"
TMP = ROOT / "build/geometry_fit_iter"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
BASE_BLEND = ROOT / "assets/blender/video_hull_frame0_remesh_v2_candidate.blend"
BL_HELPER = ROOT / "tools/blender_geometry_fit.py"
COMPARE = ROOT / "dist/compare/TrazoCompare.exe"
TARGET = {"front": ROOT / "build/ref000_front_mask.png", "side": ROOT / "build/ref000_side_mask.png", "back": ROOT / "build/ref000_back_flip_mask.png"}
REF_IMG = TARGET
BASE_RENDER = {"front": ROOT / "docs/media/3d/video_hull_frame0_remesh_v2_front.png", "side": ROOT / "docs/media/3d/video_hull_frame0_remesh_v2_side.png", "back": ROOT / "build/remesh_v2_back_flip.png"}
BASE_COMPARE = {"front": ROOT / "docs/references/compare_app_test/frame0_remesh_v2/front.json", "side": ROOT / "docs/references/compare_app_test/frame0_remesh_v2/side.json", "back": ROOT / "docs/references/compare_app_test/frame0_remesh_v2/back.json"}
N = 101


def sha(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rel(p: Path):
    try: return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception: return str(p)


def profile_mask(p: Path, flip=False):
    im = Image.open(p).convert("L")
    if flip: im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    a = np.asarray(im) > 127; H, W = a.shape; ys, xs = np.where(a); y0, y1 = int(ys.min()), int(ys.max()); out = np.zeros(N, np.float32)
    for i, u in enumerate(np.linspace(0, 1, N)):
        y = int(round(y0 + u * (y1 - y0))); idx = np.where(a[y])[0]
        if len(idx): out[i] = float(idx.max() - idx.min() + 1)
    return out


def profile_render(p: Path, flip=False):
    im = Image.open(p).convert("RGB")
    if flip: im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    a = np.asarray(im); m = a.max(axis=2) > 40; H, W = m.shape; ys, xs = np.where(m)
    if len(xs) == 0: raise SystemExit(f"render sin foreground: {p}")
    y0, y1 = int(ys.min()), int(ys.max()); out = np.zeros(N, np.float32)
    for i, u in enumerate(np.linspace(0, 1, N)):
        y = int(round(y0 + u * (y1 - y0))); idx = np.where(m[y])[0]
        if len(idx): out[i] = float(idx.max() - idx.min() + 1)
    return out


def center_profile(mask_path, render=False, flip=False):
    """Desplazamiento del centro de cada fila respecto al centro del bbox de la silueta (px)."""
    im = Image.open(mask_path).convert("RGB" if render else "L")
    if flip: im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    a = np.asarray(im); m = (a.max(axis=2) > 40) if render else (a > 127); ys, xs = np.where(m)
    xc = (float(xs.min()) + float(xs.max())) / 2.0; y0, y1 = int(ys.min()), int(ys.max()); out = np.zeros(N, np.float32)
    for i, u in enumerate(np.linspace(0, 1, N)):
        idx = np.where(m[int(round(y0 + u * (y1 - y0)))])[0]
        out[i] = ((float(idx.min()) + float(idx.max())) / 2.0 - xc) if len(idx) else 0.0
    return out


def width_metrics(pred, target):
    d = pred.astype(float) - target.astype(float); valid = target > 0
    return {"mae_px": round(float(np.abs(d[valid]).mean()), 4), "accuracy_pct": round(float(100.0 * (1.0 - np.abs(d[valid]).sum() / float(target[valid].sum()))), 4), "bias_px": round(float(d[valid].mean()), 4), "max_abs_px": round(float(np.abs(d[valid]).max()), 3)}


def smooth_clip(v, window=9, lo=0.82, hi=1.22):
    pad = window // 2; vv = np.pad(np.asarray(v, float), (pad, pad), mode="edge"); k = np.ones(window) / window; s = np.convolve(vv, k, mode="valid"); return np.clip(s, lo, hi).astype(np.float32)


def run_blender(profile: Path, outblend: Path, outglb: Path, prefix: Path):
    outblend.parent.mkdir(parents=True, exist_ok=True); outglb.parent.mkdir(parents=True, exist_ok=True); prefix.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(BLENDER), "--background", str(BASE_BLEND), "--python", str(BL_HELPER), "--", "--mode", "apply", "--profile", str(profile), "--out-blend", str(outblend), "--out-glb", str(outglb), "--render-prefix", str(prefix)]
    r = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    tail = r.stdout.decode("utf-8", "replace")[-500:]
    if r.returncode != 0: raise SystemExit(f"Blender apply falló rc={r.returncode}: {tail}")
    if not (prefix.with_name(prefix.name + "_front.png")).exists(): raise SystemExit("Blender no produjo render front: " + tail)
    return tail


def compare(view: str, model_render: Path, report: Path):
    report.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([str(COMPARE), str(REF_IMG[view]), str(model_render), str(report)], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
    if r.returncode != 0 or not report.exists(): raise SystemExit(f"TrazoCompare falló {view}: {r.returncode} {r.stdout.decode('utf-8','replace')[-400:]}")
    return json.loads(report.read_text(encoding="utf-8"))


def write_profile(profile: dict, p: Path):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(parents=True, exist_ok=True)
    targets = {v: profile_mask(TARGET[v]) for v in TARGET}
    # baseline: renders y reportes ya existentes del hull v2 no modificado
    base_w = {v: profile_render(BASE_RENDER[v]) for v in BASE_RENDER}
    base_metrics = {v: width_metrics(base_w[v], targets[v]) for v in ("front", "side", "back")}
    base_compare = {v: compare(v, BASE_RENDER[v], OUT / f"compare_baseline_{v}.json") for v in ("front", "side", "back")}
    sx = np.ones(N, np.float32); sy = np.ones(N, np.float32); shift_x = np.zeros(N, np.float32); u = np.linspace(0, 100, N)
    iterations = [{"iteration": 0, "updated_from": "baseline_hull_v2", "front_mae_px": base_metrics["front"]["mae_px"], "side_mae_px": base_metrics["side"]["mae_px"], "back_holdout_mae_px": base_metrics["back"]["mae_px"], "mean_train_mae_px": round((base_metrics["front"]["mae_px"] + base_metrics["side"]["mae_px"]) / 2, 4), "scale_x_range": [1.0, 1.0], "scale_y_range": [1.0, 1.0]}]
    cur_w = base_w; cur_metrics = base_metrics
    cur_center = center_profile(TARGET["front"], render=False); base_render_center = center_profile(BASE_RENDER["front"], render=True); cur_render_center = base_render_center
    # iteraciones: medir render real, corregir multiplicativamente, suavizar y volver a renderizar
    for it in range(1, 5):
        rx = targets["front"] / np.maximum(cur_w["front"], 1.0); ry = targets["side"] / np.maximum(cur_w["side"], 1.0)
        # Corrección robusta: descarta saltos locales (brazos/extremos) fuera de ±5 % y limita el campo suave.
        rx = np.where((rx >= 0.95) & (rx <= 1.05), rx, 1.0); ry = np.where((ry >= 0.95) & (ry <= 1.05), ry, 1.0)
        sx = smooth_clip(sx * rx, 11, 0.94, 1.06); sy = smooth_clip(sy * ry, 11, 0.94, 1.06)
        # v0.2: un campo adicional, desplazamiento horizontal suave por altura en X (frente), robusto a saltos.
        dshift = cur_center - cur_render_center; dshift = np.where(np.abs(dshift) <= 4.0, dshift, 0.0)
        pad = 5; dshift = np.convolve(np.pad(dshift, (pad, pad), mode="edge"), np.ones(11) / 11.0, mode="valid")
        shift_x = np.clip(shift_x + dshift, -4.0, 4.0).astype(np.float32)
        prof = {"schema": "trazo.geometry_height_scale_profile/1", "created_at": now(), "iterations": it, "height_pct": u.tolist(), "scale_x": sx.tolist(), "scale_y": sy.tolist(), "shift_x_px": shift_x.tolist(),
                "method": "v0.2: escala suave por altura X/Y robusta (razón objetivo/render, ignora saltos fuera de ±5 %, ventana 11, límites 0.94..1.06) + desplazamiento horizontal suave por altura en X (centro medido frente; ignora saltos >4 px, ventana 11, límite ±4 px); sin cambio de topología/Z",
                "limits": "Campo de aproximación puramente de silueta, incluye vestido/pose; no anatomía interna ni validación R1–R6/R7."}
        write_profile(prof, OUT / "HEIGHT_SCALE_PROFILE.json")
        run_blender(OUT / "HEIGHT_SCALE_PROFILE.json", TMP / f"iter{it}.blend", TMP / f"iter{it}.glb", TMP / f"iter{it}")
        cur_w = {"front": profile_render(TMP / f"iter{it}_front.png"), "side": profile_render(TMP / f"iter{it}_side.png"), "back": profile_render(TMP / f"iter{it}_back.png", True)}
        cur_metrics = {v: width_metrics(cur_w[v], targets[v]) for v in cur_w}
        cur_render_center = center_profile(TMP / f"iter{it}_front.png", render=True)
        mean_train = round((cur_metrics["front"]["mae_px"] + cur_metrics["side"]["mae_px"]) / 2, 4)
        iterations.append({"iteration": it, "front_mae_px": cur_metrics["front"]["mae_px"], "side_mae_px": cur_metrics["side"]["mae_px"], "back_holdout_mae_px": cur_metrics["back"]["mae_px"], "mean_train_mae_px": mean_train, "scale_x_min": round(float(sx.min()), 4), "scale_x_max": round(float(sx.max()), 4), "scale_y_min": round(float(sy.min()), 4), "scale_y_max": round(float(sy.max()), 4), "shift_x_px_min": round(float(shift_x.min()), 3), "shift_x_px_max": round(float(shift_x.max()), 3)})
        print("GEOMETRY_ITER", json.dumps(iterations[-1]), flush=True)
        if it >= 2 and mean_train < 0.25: break
    # final candidate
    cand_blend = ROOT / "assets/blender/video_hull_frame0_measured_fit_v01_candidate.blend"; cand_glb = ROOT / "assets/models/geometry_fit/trazo_hull_frame0_measured_fit_v01.glb"
    final_prefix = ROOT / "docs/media/3d/video_hull_frame0_measured_fit_v01"
    run_blender(OUT / "HEIGHT_SCALE_PROFILE.json", cand_blend, cand_glb, final_prefix)
    final_w = {"front": profile_render(final_prefix.with_name(final_prefix.name + "_front.png")), "side": profile_render(final_prefix.with_name(final_prefix.name + "_side.png")), "back": profile_render(final_prefix.with_name(final_prefix.name + "_back.png"), True)}
    final_width = {v: width_metrics(final_w[v], targets[v]) for v in final_w}
    # back flipped for native compare (reference is flipped)
    back_flip_path = OUT / "video_hull_frame0_measured_fit_v01_back_flip.png"; Image.open(final_prefix.with_name(final_prefix.name + "_back.png")).transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(back_flip_path)
    final_render = {"front": final_prefix.with_name(final_prefix.name + "_front.png"), "side": final_prefix.with_name(final_prefix.name + "_side.png"), "back": back_flip_path}
    final_compare = {v: compare(v, final_render[v], OUT / f"compare_final_{v}.json") for v in ("front", "side", "back")}
    base_cmp = {v: {"iou": base_compare[v].get("iou"), "boundary_error_px_median": base_compare[v].get("boundary_error_px_median"), "boundary_error_px_p95": base_compare[v].get("boundary_error_px_p95")} for v in ("front", "side", "back")}
    fin_cmp = {v: {"iou": final_compare[v].get("iou"), "boundary_error_px_median": final_compare[v].get("boundary_error_px_median"), "boundary_error_px_p95": final_compare[v].get("boundary_error_px_p95")} for v in ("front", "side", "back")}
    base_mean_mae = (base_metrics["front"]["mae_px"] + base_metrics["side"]["mae_px"]) / 2; fin_mean_mae = (final_width["front"]["mae_px"] + final_width["side"]["mae_px"]) / 2
    rel_reduction = (base_mean_mae - fin_mean_mae) / max(base_mean_mae, 1e-9) * 100.0
    train_iou_ok = all(float(fin_cmp[v]["iou"]) >= float(base_cmp[v]["iou"]) - 1e-9 for v in ("front", "side"))
    holdout_ok = float(fin_cmp["back"]["iou"]) >= float(base_cmp["back"]["iou"]) - 0.005
    accepted = bool(rel_reduction >= 10.0 and train_iou_ok and holdout_ok)
    status = "CANDIDATO_APROXIMACION_ACEPTADO / NO APROBADO" if accepted else "CANDIDATO_APROXIMACION_RECHAZADO"
    registry = {"schema": "trazo.geometry_fit_registry/1", "generated_at": now(), "status": status, "objective": "acercar anchuras exteriores del hull a las medidas de las máscaras del video frame0", "source": {"base_blend": rel(BASE_BLEND), "base_blend_sha256": sha(BASE_BLEND), "target_masks": {v: rel(TARGET[v]) for v in TARGET}, "reference_images": {v: rel(REF_IMG[v]) for v in REF_IMG}, "training_views": ["front", "side"], "holdout_views": ["back_flip"], "edge": "frente/perfil ajustan; espalda solo verifica"},
                "method": "v0.2: iteración de campo suave de escala X/Y por altura + desplazamiento horizontal X por altura (centro); render real -> medir -> corregir robusto -> renderizar. Sin cambiar topología/Z. Verificación final TrazoCompare local.", "parameters": {"rows_for_width": N, "smooth_window": 11, "ratio_outlier_band": [0.95, 1.05], "clamp": [0.94, 1.06], "shift_x_clamp_px": 4.0, "max_iterations": 4, "acceptance_rule": "reducción ≥10 % del MAE medio de anchura frente/perfil; IoU frente/perfil no baja; IoU holdout espalda no baja más de 0.005"},
                "baseline": {"width_metrics": base_metrics, "compare": base_cmp}, "final": {"width_metrics": final_width, "compare": fin_cmp, "mean_train_mae_px": fin_mean_mae, "relative_reduction_pct": round(rel_reduction, 3), "front_iou_delta": round(float(fin_cmp["front"]["iou"]) - float(base_cmp["front"]["iou"]), 6), "side_iou_delta": round(float(fin_cmp["side"]["iou"]) - float(base_cmp["side"]["iou"]), 6), "back_holdout_iou_delta": round(float(fin_cmp["back"]["iou"]) - float(base_cmp["back"]["iou"]), 6)}, "iterations": iterations,
                "decision": {"accepted_as_approximation": accepted, "training_width_reduction_pct": round(rel_reduction, 3), "train_iou_not_worse": bool(train_iou_ok), "holdout_not_degraded_more_than_0_005": bool(holdout_ok), "status": status},
                "outputs": {"profile_json": rel(OUT / "HEIGHT_SCALE_PROFILE.json"), "blend": rel(cand_blend), "blend_sha256": sha(cand_blend), "glb": rel(cand_glb), "glb_sha256": sha(cand_glb), "renders": {v: rel(final_render[v]) for v in final_render}, "compare_reports": {v: rel(OUT / f"compare_final_{v}.json") for v in final_compare}},
                "limitations": ["Es una aproximación de silueta 2D del video vestido; ropa, pelo, pose y una sola orientación de referencia condicionan el hull y el campo de escala.", "No es reconstrucción anatómica interna ni malla de producción: no tocó topología, no añadió textura, rig, morphs ni R7.", "El holdout de espalda no es una verdad independiente: la espalda comparte el eje X con el frente y el vestido; la prueba es limitada.", "No valida R1–R6/R7 ni desbloquea measurement_fit; T8 sigue bloqueado.", "Si el usuario autoriza una nueva iteración, debe cambiarse una variable por pasada y conservar este candidato/registro."]}
    (OUT / "GEOMETRY_FIT_REGISTRY.json").write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")
    print("GEOMETRY_FIT_OK", json.dumps({"status": status, "baseline_train_mae_px": round(base_mean_mae, 4), "final_train_mae_px": round(fin_mean_mae, 4), "relative_reduction_pct": round(rel_reduction, 3), "base_cmp": base_cmp, "final_cmp": fin_cmp, "holdout_ok": holdout_ok, "train_iou_ok": train_iou_ok, "blend": str(cand_blend), "glb": str(cand_glb)}, ensure_ascii=False)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
