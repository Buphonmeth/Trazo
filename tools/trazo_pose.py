#!/usr/bin/env python3
"""T7 — Editor de Pose v0.1: biblioteca de presets en CharacterSpec3D.

Uso:
  python tools/trazo_pose.py set --pose arms_relaxed
  python tools/trazo_pose.py show
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "assets/characters/t4_mpfb_base/character.json"

# Rotaciones locales (radianes) de huesos del rig MPFB. rest es exactamente cero.
POSE_LIBRARY = {
    "rest": {},
    "arms_relaxed": {"upperarm02.L": [0.35, 0.0, 0.0], "upperarm02.R": [0.35, 0.0, 0.0]},
    "arms_raise": {"upperarm02.L": [-0.22, 0.0, 0.0], "upperarm02.R": [-0.22, 0.0, 0.0],
                   "lowerarm02.L": [0.18, 0.0, 0.0], "lowerarm02.R": [0.18, 0.0, 0.0]},
}


def main():
    ap = argparse.ArgumentParser(description="T7 pose editor")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sm = sub.add_parser("set")
    sm.add_argument("--pose", choices=list(POSE_LIBRARY), required=True)
    sub.add_parser("show")
    a = ap.parse_args()
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    if a.cmd == "set":
        spec["pose_library"] = POSE_LIBRARY
        spec["pose"] = {"name": a.pose, "data": POSE_LIBRARY[a.pose]}
        SPEC.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"pose": spec.get("pose"), "pose_library": list(spec.get("pose_library", {}).keys()),
                      "morphs": list(spec.get("body", {}).get("morphs", {})),
                      "wardrobe": len(spec.get("wardrobe", []))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
