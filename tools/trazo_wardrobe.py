#!/usr/bin/env python3
"""T6 — armario 3D: guarda conjuntos MPFB reales en CharacterSpec3D v0.1.

Uso:
  python tools/trazo_wardrobe.py set
  python tools/trazo_wardrobe.py show
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "assets/characters/t4_mpfb_base/character.json"

OUTFITS = [
    {"id": "casual01", "name": "Casual 01 + shoes01", "source": "MPFB local",
     "items": [{"slot": "outfit", "asset": "female_casualsuit01"}, {"slot": "shoes", "asset": "shoes01"}],
     "color_tint": [0.62, 0.74, 0.86], "covers": ["top", "bottom", "shoes"]},
    {"id": "sports01", "name": "Sports 01 + shoes02", "source": "MPFB local",
     "items": [{"slot": "outfit", "asset": "female_sportsuit01"}, {"slot": "shoes", "asset": "shoes02"}],
     "color_tint": [1.0, 1.0, 1.0], "covers": ["top", "bottom", "shoes"]},
]


def main():
    ap = argparse.ArgumentParser(description="T6 armario 3D")
    ap.add_argument("cmd", choices=["set", "show"])
    ap.add_argument("--active", default="casual01")
    a = ap.parse_args()
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    if a.cmd == "set":
        spec["wardrobe"] = OUTFITS
        spec["active_outfit"] = a.active
        spec["wardrobe_evidence"] = {
            "integrator_report": "docs/references/t6_wardrobe_results.json",
            "blend": "assets/models/base_t3/trazo_base_t6_wardrobe_v01.blend",
            "glb": "assets/models/base_t3/trazo_base_t6_wardrobe_v01.glb",
            "note": "v0.1: trajes MPFB de una pieza que cubren torso+piernas, no prendas separadas; no siguen shape keys del cuerpo (solo rig).",
        }
        SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"active_outfit": spec.get("active_outfit"), "wardrobe": spec.get("wardrobe", []),
                      "morphs": list(spec.get("body", {}).get("morphs", {})),
                      "appearance": spec.get("appearance", {})}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
