#!/usr/bin/env python3
"""T5 — Estudio de Apariencia modular v0.1.

Actualiza en CharacterSpec3D los slots de piel/ojos/pelo con presets y colores
multiplicadores. No modifica el GLB ni la malla; el preview los aplica en material.

Uso:
  python tools/trazo_look.py set --skin tan --eyes blue --hair copper
  python tools/trazo_look.py show
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "assets/characters/t4_mpfb_base/character.json"
SKIN = {"default": [1.0, 1.0, 1.0], "fair": [1.06, 1.02, 0.98], "tan": [0.82, 0.68, 0.56], "olive": [0.88, 0.82, 0.64]}
EYES = {"default": [1.0, 1.0, 1.0], "blue": [0.55, 0.82, 1.20], "green": [0.66, 1.00, 0.66], "brown": [0.90, 0.72, 0.52]}
HAIR = {"none": None, "black": [0.08, 0.08, 0.10], "copper": [0.72, 0.35, 0.16], "blonde": [0.90, 0.76, 0.46]}


def load():
    return json.loads(SPEC.read_text(encoding="utf-8"))


def save(spec):
    SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")


def set_appearance(spec, skin=None, eyes=None, hair=None):
    ap = spec.setdefault("appearance", {})
    if skin:
        if skin not in SKIN:
            raise SystemExit(f"skin desconocido: {skin}; opciones {list(SKIN)}")
        ap["skin_preset"] = skin
        ap["skin_tint"] = SKIN[skin]
    if eyes:
        if eyes not in EYES:
            raise SystemExit(f"eyes desconocido: {eyes}; opciones {list(EYES)}")
        ap["eyes_preset"] = eyes
        ap["eyes_tint"] = EYES[eyes]
    if hair:
        if hair not in HAIR:
            raise SystemExit(f"hair desconocido: {hair}; opciones {list(HAIR)}")
        ap["hair_preset"] = hair
        ap["hair_tint"] = HAIR[hair]
    ap.setdefault("hair_preset", "none")
    ap.setdefault("hair_tint", None)
    return spec


def main():
    ap = argparse.ArgumentParser(description="T5 apariencia modular")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sm = sub.add_parser("set")
    sm.add_argument("--skin", choices=list(SKIN))
    sm.add_argument("--eyes", choices=list(EYES))
    sm.add_argument("--hair", choices=list(HAIR))
    sub.add_parser("show")
    a = ap.parse_args()
    spec = load()
    if a.cmd == "set":
        set_appearance(spec, a.skin, a.eyes, a.hair)
        save(spec)
    print(json.dumps(spec.get("appearance", {}), ensure_ascii=False))


if __name__ == "__main__":
    main()
