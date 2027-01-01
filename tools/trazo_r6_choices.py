#!/usr/bin/env python3
"""Selector R6: el usuario decide espacio y forma de mama desde referencias reales.

CLI: python tools/trazo_r6_choices.py list|show|choose --pose <pose> [--areola <id>] [--out path]
No modifica malla; sin elección por defecto. write-only choice local en refs_privadas.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "docs/references/breast_separation_reference_metrics.json"
CLEFT = ROOT / "docs/references/r6_cleft/R6_CLEFT_PROFILE.json"
PALETTE = ROOT / "assets/textures/anatomy/areola_palette_v01/AREOLA_PALETTE_V01.json"
REG = ROOT / "docs/references/r6_choices/R6_CHOICE_REGISTRY.json"
CHOICE = ROOT.parent / "refs_privadas/r6_user_choice.json"


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))


def build():
    ref = load(REF); poses = ref["poses"]; cleft = load(CLEFT); cmap = {r["id"]: r for r in cleft["rows"] if r["kind"] == "reference_pose"}; pal = load(PALETTE); pal_by_pose = {}
    for e in pal["entries"]:
        if e["included_in_main_atlas"]: pal_by_pose.setdefault(e["pose"], []).append(e["id"])
    forms = []
    for pose in sorted(poses):
        if pose == "07_arrodillada_lago": continue
        v = poses[pose]; cr = cmap.get(pose, {}); forms.append({"pose": pose, "label": pose, "sep_over_shoulder": v["separation_over_shoulder"], "sep_over_torso": v["separation_over_torso"], "center_separation_px": v["center_separation_px"], "shoulder_joint_px": v["shoulder_joint_px"], "torso_width_at_row_px": v["torso_width_at_row_px"], "cleft_depth_ratio": cr.get("cleft_depth_ratio"), "areola_variants": pal_by_pose.get(pose, []), "source": "docs/references/breast_separation_reference_metrics.json; docs/references/r6_cleft/R6_CLEFT_PROFILE.json; palette real"})
    s = sorted(forms, key=lambda f: f["sep_over_shoulder"]); median = sorted(f["sep_over_shoulder"] for f in forms)[len(forms) // 2]
    anchors = {"mas_juntas": {"pose": s[0]["pose"], "sep_over_shoulder": s[0]["sep_over_shoulder"], "sep_over_torso": s[0]["sep_over_torso"], "cleft_depth_ratio": s[0]["cleft_depth_ratio"]}, "mediana": {"pose": min(s, key=lambda f: abs(f["sep_over_shoulder"] - median))["pose"], "sep_over_shoulder": min(s, key=lambda f: abs(f["sep_over_shoulder"] - median))["sep_over_shoulder"], "sep_over_torso": min(s, key=lambda f: abs(f["sep_over_shoulder"] - median))["sep_over_torso"], "cleft_depth_ratio": min(s, key=lambda f: abs(f["sep_over_shoulder"] - median))["cleft_depth_ratio"]}, "mas_separadas": {"pose": s[-1]["pose"], "sep_over_shoulder": s[-1]["sep_over_shoulder"], "sep_over_torso": s[-1]["sep_over_torso"], "cleft_depth_ratio": s[-1]["cleft_depth_ratio"]}}
    cur = load(CHOICE) if CHOICE.exists() else {"status": "UNSET", "note": "El usuario aún no ha elegido; no se autoasigna forma."}
    reg = {"schema": "trazo.r6_choices/1", "generated_at": now(), "status": "SELECTOR_R6_DISPONIBLE / ELECCION_USUARIO_" + ("REGISTRADA" if cur.get("status") == "ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA" else "UNSET"), "purpose": "El usuario decide el espacio entre mamas y la forma de referencia antes de cualquier control geométrico; R6 no se resuelve moviendo areola.", "selection_meaning": "Elegir una pose de referencia fija objetivos sep/hombros, sep/torso y pliegue interno; la variante de areola es cosmética/independiente y solo entre las 14 usables de la paleta real.", "spacing_anchors": anchors, "forms": forms, "how_to_choose": ["python tools/trazo_r6_choices.py list", "python tools/trazo_r6_choices.py choose --pose <pose> [--areola <id>]", "python tools/trazo_r6_choices.py show"], "current_choice": {"path": str(CHOICE).replace("\\", "/"), **cur}, "no_auto_choice": True, "sources": {"ref": {"path": str(REF.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(REF)}, "cleft": {"path": str(CLEFT.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(CLEFT)}, "palette": {"path": str(PALETTE.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(PALETTE)}}, "limits": ["Los valores son mediciones proxy de referencias (pose/iluminación variables); no son una escala clínica universal.", "La elección es un objetivo de diseño del usuario, no validación R1–R6 ni medición 3D.", "T3 no tiene aún control de origen mamario; la elección no cambia la malla hasta implementarlo.", "R7 sigue 0/368233 y bloqueado por gate de medidas previas."], "measurement_fit": False, "r6_validated": False, "r7_applied": 0, "t8": "BLOQUEADO"}
    REG.parent.mkdir(parents=True, exist_ok=True); REG.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8"); return reg


def cmd_list(reg, quiet=False):
    if not quiet:
        print("R6 selector — elige una pose de referencia para espacio/forma (sin autoasignación)")
        for f in reg["forms"]: print(f"{f['pose']}: sep/h {f['sep_over_shoulder']:.3f} · sep/torso {f['sep_over_torso']:.3f} · pliegue {f['cleft_depth_ratio']:.3f} · areola {','.join(f['areola_variants'])}")
        for k, v in reg["spacing_anchors"].items(): print(f"ANCLA {k}: {v['pose']} sep/h {v['sep_over_shoulder']:.3f} sep/torso {v['sep_over_torso']:.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__); sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list", help="lista formas de referencia y anclas"); sub.add_parser("show", help="muestra la elección actual")
    ch = sub.add_parser("choose", help="registra la elección del usuario"); ch.add_argument("--pose", required=True); ch.add_argument("--areola"); ch.add_argument("--out"); a = ap.parse_args()
    reg = build()
    if a.cmd == "list": cmd_list(reg); return
    if a.cmd == "show": print(json.dumps(reg.get("current_choice", {}), ensure_ascii=False, indent=2)); return
    if a.cmd == "choose":
        form = next((f for f in reg["forms"] if f["pose"] == a.pose), None)
        if form is None: raise SystemExit(f"pose no válida: {a.pose}; usa list")
        if a.areola and a.areola not in form["areola_variants"]: raise SystemExit(f"areola {a.areola} no pertenece a la pose {a.pose} ni a la paleta usable; disponibles: {form['areola_variants']}")
        outp = Path(a.out) if a.out else CHOICE; choice = {"schema": "trazo.r6_user_choice/1", "chosen_at": now(), "status": "ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA", "chosen_pose": form["pose"], "chosen_areola": a.areola, "targets": {"sep_over_shoulder": form["sep_over_shoulder"], "sep_over_torso": form["sep_over_torso"], "cleft_depth_ratio": form["cleft_depth_ratio"], "reference_center_separation_px": form["center_separation_px"]}, "geometry_control": "pendiente de control de origen/asiento mamario en T3; breast-dist-decr no es solución R6", "note": "Elección del usuario para guiar geometría futura; no cambia la malla ni valida R1–R6/R7."}; outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text(json.dumps(choice, ensure_ascii=False, indent=2), encoding="utf-8"); build(); print("ELECCION_REGISTRADA", json.dumps({"path": str(outp), "pose": form["pose"], "areola": a.areola, "targets": choice["targets"]}, ensure_ascii=False)); return
    ap.print_help()


if __name__ == "__main__":
    main()
