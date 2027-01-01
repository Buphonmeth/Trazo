#!/usr/bin/env python3
"""Sesión local de escultura Trazo: init/show/rollback (sin esculpir automáticamente).

init: copia v03 a build/sculpt_sessions/<name>/checkpoint_000.blend, protege zonas,
renderiza front fijo y mide R6/R4/R5 baseline. No toca originales ni R7.
"""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys, os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "assets/models/candidates/t3_morph_v03_legs/trazo_t3_morph_v03_legs_candidate.blend"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
INIT = ROOT / "tools/blender_t3_sculpt_session_init.py"
CHOICE = ROOT.parent / "refs_privadas/r6_user_choice.json"
OUTREG = ROOT / "docs/references/sculpt_sessions"
SESS = ROOT / "build/sculpt_sessions"


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p): return __import__("hashlib").sha256(Path(p).read_bytes()).hexdigest()


def measure_r6(image, targets, prior_centers=None):
    """R6 visual §39 con RTMW local y centros de areola detectados o seguidos con prior."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    import cv2, numpy as np
    from scipy.ndimage import maximum_filter
    from rtmlib import Wholebody
    sys.path.insert(0, str(ROOT / "tools")); import trazo_r6_cleft as cleftmod
    im = cv2.imread(str(image)); x0, y0, x1, y1 = 340, 360, 560, 440
    a = cv2.cvtColor(im, cv2.COLOR_BGR2Lab)[:, :, 1].astype("float32"); ra = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 3.0); mx = maximum_filter(ra, size=31); ys, xs = np.where(ra == mx)
    cand = sorted([(float(ra[y, x]), int(x + x0), int(y + y0)) for x, y in zip(xs, ys)], reverse=True)
    detection = {"mode": "global_top2", "prior_centers": None, "radius_px": None}
    if prior_centers:
        peaks = []
        for px, py in prior_centers:
            near = [c for c in cand if (c[1] - px) ** 2 + (c[2] - py) ** 2 <= 35 ** 2]
            if near:
                peaks.append(near[0])
            else:
                near = sorted(cand, key=lambda c: (c[1] - px) ** 2 + (c[2] - py) ** 2)[:1]; peaks.append(near[0])
        detection = {"mode": "tracked_prior", "prior_centers": [list(p) for p in prior_centers], "radius_px": 35,
                     "chosen_candidates": [{"lab_a": round(v, 3), "x": x, "y": y} for v, x, y in peaks]}
    else:
        peaks = []
        for val, x, y in cand:
            if all(abs(x - p[1]) > 40 for p in peaks): peaks.append((val, x, y))
            if len(peaks) == 2: break
    peaks = sorted(peaks, key=lambda p: p[1]); c1, c2 = (peaks[0][1], peaks[0][2]), (peaks[1][1], peaks[1][2]); xL, xR = sorted([c1[0], c2[0]]); ymid = int(round((c1[1] + c2[1]) / 2)); sep = xR - xL
    wb = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu"); kp, sc = wb(im); k = np.asarray(kp[0]); scs = np.asarray(sc[0]); sw = float(np.linalg.norm(k[5] - k[6])); bg = im[5, 5].astype(float); diff = np.linalg.norm(im.astype(float) - bg, axis=2); m = diff > 18; row = np.where(m[ymid])[0]; splits = np.where(np.diff(row) > 1)[0]; runs = [(int(row[a0]), int(row[b0]), int(row[b0] - row[a0] + 1)) for a0, b0 in zip(np.r_[0, splits + 1], np.r_[splits, len(row) - 1])]; central = next((r for r in runs if r[0] <= im.shape[1] // 2 <= r[1]), None); torso = central[2] if central else None; cl = cleftmod.measure(im, xL, xR, ymid); sh = round(sep / sw, 4); tt = round(sep / torso, 4) if torso else None
    return {"areola_centers_px": [list(c1), list(c2)], "areola_detection": detection, "center_separation_px": sep, "rtmw_shoulder_scores": [round(float(scs[5]), 4), round(float(scs[6]), 4)], "rtmw_shoulders_px": round(sw, 3), "torso_central_run_px": torso, "sep_over_shoulder": sh, "sep_over_torso_central": tt, "cleft_center_min_gray": cl["central_min_luminance_gray"], "cleft_flank_median_gray": cl["flank_median_luminance_gray"], "cleft_depth_ratio": cl["cleft_depth_ratio"], "errors": {"sep_over_shoulder_abs": round(abs(sh - targets["sep_over_shoulder"]), 4), "sep_over_torso_abs": round(abs(tt - targets["sep_over_torso"]), 4), "cleft_abs": round(abs(cl["cleft_depth_ratio"] - targets["cleft_depth_ratio"]), 4)}, "within_target_tolerances": abs(sh - targets["sep_over_shoulder"]) <= .03 and abs(tt - targets["sep_over_torso"]) <= .03 and abs(cl["cleft_depth_ratio"] - targets["cleft_depth_ratio"]) <= .05}


def init(a):
    name = a.name; d = SESS / name; d.mkdir(parents=True, exist_ok=True); (ROOT / "docs/media/sculpt_sessions" / name).mkdir(parents=True, exist_ok=True)
    cp = d / "checkpoint_000.blend"; shutil.copy2(BASE, cp); render_rel = f"docs/media/sculpt_sessions/{name}/checkpoint_000_front.png"; out = ROOT / render_rel; metrics = d / "checkpoint_000_blend_metrics.json"
    cmd = [str(BLENDER), "--background", str(cp), "--python", str(INIT), "--", "--session-dir", str(d), "--render", render_rel, "--metrics", str(metrics), "--name", name]; print("SCULPT_INIT_RUN", json.dumps({"blend": str(cp), "render": render_rel})); r = subprocess.run(cmd, cwd=str(ROOT)); print("SCULPT_INIT_BLENDER_EXIT", r.returncode)
    if r.returncode != 0 or not metrics.is_file(): raise SystemExit("init Blender falló; no se registra sesión")
    mb = load(metrics); choice = load(CHOICE); targets = choice["targets"]; r6 = measure_r6(out, targets); reg = {"schema": "trazo.sculpt_session/1", "generated_at": now(), "name": name, "status": "CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_NO_INICIADA", "protocol": "docs/PROTOCOLO_COPIA_REFERENCIAS.md#49", "source": {"base": str(BASE.relative_to(ROOT)).replace("\\", "/"), "base_sha256": sha(BASE), "checkpoint_000_blend": str(cp.relative_to(ROOT)).replace("\\", "/"), "checkpoint_000_sha256": sha(cp)}, "user_choice": {"pose": choice.get("chosen_pose"), "areola": choice.get("chosen_areola"), "targets": targets}, "masks": {"vertex_groups": mb["vertex_groups"], "full_mesh_vertices": mb["full_mesh_vertices"], "editable_overlap_areola": mb["editable_overlap_areola"], "scope": mb["masks_scope"], "note": "Vertex groups de protección/selección; Face Sets/cepillos humanos se aplican en la sesión de escultura."}, "checkpoint_0": {"sculpting_done": False, "render": render_rel, "metrics_blend": mb, "r6": r6, "mesh_metrics": mb["mesh_metrics"], "mesh_deltas_vs_T3_guide_mm": mb["mesh_deltas_vs_T3_guide_mm"]}, "next_steps": ["Abrir checkpoint_000.blend en Blender (copia build; no originales).", "Con los vertex groups/máscara proteger PROTECT_AREOLA y PROTECT_REST; trabajar solo SCULPT_EDITABLE_BREAST.", "Multires nivel1–2 o editar malla actual; NO Voxel Remesh global, NO Dyntopo sobre malla final.", "Orden §49: Clay Strips/Draw → Inflate suave → Grab con máscara → Smooth/Clay; guardar checkpoint nuevo y medir R6/R4/R5; rollback si falla.", "No avanzar a R7/rig/export hasta forma aprobada; R6 no validado."], "limits": ["Checkpoint 0 no esculpido, no candidato, no aprobado.", "Métricas R6 son baseline v03, no éxito; target pose04 .7211.", "R7 0/368233; measurement_fit=false; T8 bloqueado."]}; OUTREG.mkdir(parents=True, exist_ok=True); (OUTREG / f"{name.upper()}_SESSION.json").write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); print("SCULPT_SESSION_REGISTERED", (OUTREG / f"{name.upper()}_SESSION.json")); print("SCULPT_CHECKPOINT0", json.dumps({"masks": mb["vertex_groups"], "overlap": mb["editable_overlap_areola"], "r6": {k: r6[k] for k in ("sep_over_shoulder", "sep_over_torso_central", "cleft_depth_ratio", "within_target_tolerances")}, "mesh_deltas_mm": mb["mesh_deltas_vs_T3_guide_mm"]}, ensure_ascii=False)); return 0


def show(a):
    p = OUTREG / (a.name.upper() + "_SESSION.json"); print(json.dumps(load(p), ensure_ascii=False, indent=2)[:6000]); return 0


def rollback(a):
    d = SESS / a.name; src = d / f"checkpoint_{a.checkpoint:03d}.blend"; dst = d / "working.blend"
    if not src.is_file(): raise SystemExit(f"checkpoint no existe: {src}")
    shutil.copy2(src, dst)
    rec = {"schema": "trazo.sculpt_rollback/1", "generated_at": now(), "session": a.name, "checkpoint": a.checkpoint,
           "from": str(src.relative_to(ROOT)).replace("\\", "/"), "from_sha256": sha(src),
           "to": str(dst.relative_to(ROOT)).replace("\\", "/"), "to_sha256": sha(dst),
           "note": "copia local de trabajo; no toca originales ni candidato"}
    (d / f"rollback_to_{a.checkpoint:03d}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ROLLBACK_COPY", json.dumps(rec, ensure_ascii=False)); return 0


def measure_checkpoint(a):
    """Mide malla+render fijo (si falta) y R6 completo local offline de un checkpoint."""
    d = SESS / a.name; n = a.checkpoint
    blend = d / f"checkpoint_{n:03d}.blend"
    if not blend.is_file(): raise SystemExit(f"checkpoint no existe: {blend}")
    sha_before = sha(blend)
    render_rel = a.render or f"docs/media/sculpt_sessions/{a.name}/checkpoint_{n:03d}_front.png"
    metrics_rel = a.metrics or f"build/sculpt_sessions/{a.name}/checkpoint_{n:03d}_metrics.json"
    render = ROOT / render_rel; metrics = ROOT / metrics_rel
    if n == 0 and a.metrics is None and not metrics.is_file():
        alt = d / "checkpoint_000_blend_metrics.json"
        if alt.is_file():
            metrics = alt; metrics_rel = str(alt.relative_to(ROOT)).replace("\\", "/")
    need = a.force or not render.is_file() or not metrics.is_file()
    if need:
        cmd = [str(BLENDER), "--background", "--disable-autoexec", str(blend), "--python", str(ROOT / "tools/blender_s01_checkpoint_measure.py"), "--",
               "--render", render_rel, "--metrics", str(metrics), "--label", f"checkpoint_{n:03d}"]
        print("SCULPT_MEASURE_RUN", json.dumps({"blend": str(blend.relative_to(ROOT)).replace("\\", "/"), "render": render_rel, "metrics": metrics_rel}))
        r = subprocess.run(cmd, cwd=str(ROOT))
        if r.returncode != 0 or not render.is_file() or not metrics.is_file(): raise SystemExit("measure Blender falló")
    choice = load(CHOICE); targets = choice["targets"]
    prior = None
    if n > 0:
        p0 = d / "checkpoint_000_r6.json"
        if p0.is_file(): prior = load(p0).get("areola_centers_px")
    r6 = measure_r6(render, targets, prior_centers=prior)
    r6.update({"checkpoint": f"checkpoint_{n:03d}", "render": render_rel, "metrics": metrics_rel, "target": targets,
               "method": "RTMW Wholebody local offline + deteccion areola Lab + cleft_depth_ratio §39; proxy, no validación",
               "r6_validated": False, "measurement_fit": False, "r7_applied": 0, "r7_total": 368233})
    r6_rel = f"build/sculpt_sessions/{a.name}/checkpoint_{n:03d}_r6.json"; (ROOT / r6_rel).write_text(json.dumps(r6, ensure_ascii=False, indent=2), encoding="utf-8")
    unchanged = sha(blend) == sha_before
    out = {"schema": "trazo.sculpt_checkpoint_measure_cli/1", "generated_at": now(), "checkpoint": r6["checkpoint"], "blend": str(blend.relative_to(ROOT)).replace("\\", "/"), "blend_sha256": sha_before, "blend_unchanged_after_measure": unchanged, "render": render_rel, "metrics": metrics_rel, "r6_file": r6_rel}
    print("SCULPT_MEASURE_OK", json.dumps({**out, "r6": r6}, ensure_ascii=False)); return 0 if unchanged else 1


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd"); i = sub.add_parser("init"); i.add_argument("name", nargs="?", default="s01"); s = sub.add_parser("show"); s.add_argument("name", nargs="?", default="s01"); r = sub.add_parser("rollback"); r.add_argument("name"); r.add_argument("--checkpoint", type=int, default=0); m = sub.add_parser("measure"); m.add_argument("name", nargs="?", default="s01"); m.add_argument("--checkpoint", type=int, default=0); m.add_argument("--render"); m.add_argument("--metrics"); m.add_argument("--force", action="store_true"); a = ap.parse_args()
    if a.cmd == "init": return init(a)
    if a.cmd == "show": return show(a)
    if a.cmd == "rollback": return rollback(a)
    if a.cmd == "measure": return measure_checkpoint(a)
    ap.print_help(); return 0


if __name__ == "__main__": raise SystemExit(main())
