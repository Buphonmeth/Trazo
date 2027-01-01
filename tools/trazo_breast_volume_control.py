#!/usr/bin/env python3
"""Control de volumen mamario opción A (experimental, no validado).

El usuario elige referencia/areola (de R6_CHOICE_REGISTRY) y ajusta dos
parámetros independientes: medial_dose y anterior_dose. Escribe config local en
refs_privadas (no modifica la malla canónica, UV, R6 ni R7). `preview` lanza
Blender sobre el seed experimental y produce un render frontal de inspección.
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHOICES = ROOT / "docs/references/r6_choices/R6_CHOICE_REGISTRY.json"
REG = ROOT / "docs/references/breast_volume_control/v1/BREAST_VOLUME_CONTROL_REGISTRY.json"
CONFIG = ROOT.parent / "refs_privadas/r6_breast_volume_config.json"
SEED = ROOT / "build/t3_breast_volume_control_v1_seed.blend"
PREVIEW = ROOT / "tools/blender_t3_breast_volume_preview.py"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))


def choices(): return load(CHOICES)


def default_config():
    ch = load(ROOT.parent / "refs_privadas/r6_user_choice.json")
    return {"schema": "trazo.r6_breast_volume_config/1", "updated_at": None, "status": "DEFAULT_EXPERIMENTAL_NO_VALIDADO", "medial_dose": .25, "anterior_dose": 0.0, "pose": ch.get("chosen_pose"), "areola": ch.get("chosen_areola"), "targets": ch.get("targets"), "note": "Parámetros experimentales de volumen A; ningún ajuste ha demostrado cumplir R6. No aplica a T3 canónica/UV/R7.", "validated": False}


def current():
    return load(CONFIG) if CONFIG.exists() else default_config()


def show():
    c = current(); print("CONFIG ACTUAL (experimental, no validado)"); print(json.dumps(c, ensure_ascii=False, indent=2)); return c


def cmd_list():
    ch = choices(); print("REFERENCIAS R6 (también se puede elegir pose/areola con trazo_r6_choices.py choose):")
    for f in ch["forms"]: print(f"{f['pose']}: sep/h {f['sep_over_shoulder']:.3f} · sep/torso {f['sep_over_torso']:.3f} · pliegue {f['cleft_depth_ratio']:.3f} · areola {','.join(f['areola_variants'])}")
    print("ANCLAS:", ", ".join(f"{k}={v['pose']}" for k, v in ch["spacing_anchors"].items()))
    print("Parámetros: --medial <0..1> (relleno/desplazamiento medial, key v03) · --anterior <0..1> (proyección interna, key v1).")


def cmd_set(a):
    ch = choices(); pose = a.pose or current().get("pose") or ch.get("current_choice", {}).get("chosen_pose"); areola = a.areola if a.areola is not None else current().get("chosen_areola")
    form = next((f for f in ch["forms"] if f["pose"] == pose), None)
    if form is None: raise SystemExit(f"pose no válida o sin elegir: {pose}; usa list o trazo_r6_choices.py choose")
    if areola and areola not in form["areola_variants"]: raise SystemExit(f"areola {areola} no válida para {pose}; disponibles: {form['areola_variants']}")
    if not (0 <= a.medial <= 1) or not (0 <= a.anterior <= 1): raise SystemExit("medial_dose y anterior_dose deben estar entre 0 y 1")
    cfg = {"schema": "trazo.r6_breast_volume_config/1", "updated_at": now(), "status": "CONFIGURACION_USUARIO_EXPERIMENTAL_NO_VALIDADA", "medial_dose": a.medial, "anterior_dose": a.anterior, "pose": form["pose"], "areola": areola, "targets": {"sep_over_shoulder": form["sep_over_shoulder"], "sep_over_torso": form["sep_over_torso"], "cleft_depth_ratio": form["cleft_depth_ratio"]}, "note": "Configuración del usuario para experimento de volumen A. No aprobada: ninguna dosis ha cumplido R6; no aplica a canónica/UV/R7.", "validated": False}
    outp = Path(a.out) if getattr(a, "out", None) else CONFIG; outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"); print("CONFIG_GUARDADA", json.dumps({"path": str(outp), "medial_dose": a.medial, "anterior_dose": a.anterior, "pose": pose, "areola": areola}, ensure_ascii=False)); return cfg


def cmd_preview(a):
    cfg = current(); out = Path(a.out) if a.out else ROOT / "build/breast_volume_preview.png"; out.parent.mkdir(parents=True, exist_ok=True)
    if not SEED.is_file() or not PREVIEW.is_file(): raise SystemExit("seed/preview no existen; no hay preview")
    if not BLENDER.is_file(): raise SystemExit(f"Blender no encontrado: {BLENDER}")
    cmd = [str(BLENDER), "--background", str(SEED), "--python", str(PREVIEW), "--", "--medial", str(cfg["medial_dose"]), "--anterior", str(cfg["anterior_dose"]), "--out", str(out)]
    print("PREVIEW_EXPERIMENTAL", json.dumps({"medial_dose": cfg["medial_dose"], "anterior_dose": cfg["anterior_dose"], "out": str(out), "note": "solo inspección; no validación ni candidato"}, ensure_ascii=False)); r = subprocess.run(cmd); print("PREVIEW_EXIT", r.returncode, "OUT", out); return r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__); sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list"); sub.add_parser("show"); s = sub.add_parser("set"); s.add_argument("--medial", type=float, required=True); s.add_argument("--anterior", type=float, required=True); s.add_argument("--pose"); s.add_argument("--areola"); s.add_argument("--out")
    p = sub.add_parser("preview"); p.add_argument("--out"); a = ap.parse_args()
    if a.cmd == "list": cmd_list(); return 0
    if a.cmd == "show": show(); return 0
    if a.cmd == "set": cmd_set(a); return 0
    if a.cmd == "preview": return cmd_preview(a)
    ap.print_help(); return 0


if __name__ == "__main__": raise SystemExit(main())
