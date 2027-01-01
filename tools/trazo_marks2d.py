#!/usr/bin/env python3
"""TrazoMarks — auditor de cobertura de la capa R7 (T2, v0.1).

No aplica marcas ni modifica mallas. Compara un render alineado con la capa RGBA
de marcas y cuenta todos los píxeles de foreground de la capa: presentes (color
igual al original con tolerancia) y faltantes. Genera overlay diagnóstico.

Uso (desde trazo/):
  python tools/trazo_marks2d.py audit --render docs/media/3d/ref04_relief_v3_front.png \
      --out docs/references/t2_mark_audit.json --overlay docs/references/t2_mark_audit_overlay.png
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
LAYER = ROOT / "docs/references/ref04_lower_marks_r7"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="T2 Estudio de Marcas 2D/R7 — auditor de cobertura")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("audit", help="mide presencia de la capa R7 en un render alineado")
    a.add_argument("--layer", default=str(LAYER / "ref04_lower_marks_r7_rgba.png"))
    a.add_argument("--render", required=True)
    a.add_argument("--y0", type=int, default=850)
    a.add_argument("--tol", type=float, default=2.0, help="diferencia media RGB máxima por píxel")
    a.add_argument("--out", required=True)
    a.add_argument("--overlay", required=True)
    a.add_argument("--base3d-coverage", type=float, default=None,
                   help="cobertura medida en la base 3D real si ya existe aplicador (0-1); omitir = no medido")
    args = ap.parse_args()

    layer_path = Path(args.layer)
    if not layer_path.is_absolute():
        layer_path = ROOT / layer_path
    layer = cv2.imread(str(layer_path), cv2.IMREAD_UNCHANGED)
    if layer is None or layer.shape[2] != 4:
        raise SystemExit(f"Layer RGBA inválida: {layer_path}")
    fg = layer[:, :, 3] > 127
    h, w = fg.shape
    render_path = Path(args.render)
    if not render_path.is_absolute():
        render_path = ROOT / render_path
    render = cv2.imread(str(render_path), cv2.IMREAD_COLOR)
    if render is None:
        raise SystemExit(f"Render ilegible: {render_path}")
    if render.shape[0] < args.y0 + h or render.shape[1] < w:
        raise SystemExit(f"Render {render.shape[1]}x{render.shape[0]} no contiene la zona {w}x{h} desde y={args.y0}")
    crop = render[args.y0:args.y0 + h, :w, :3]
    original = layer[:, :, :3]
    diff = np.abs(crop.astype(np.int16) - original.astype(np.int16)).mean(axis=2)
    present = fg & (diff <= args.tol)
    missing = fg & ~present
    total = int(fg.sum())
    n_present = int(present.sum())
    coverage = n_present / total if total else 0.0
    # overlay: verde = presente, rojo = faltante / oscuro = fuera de máscara
    ov = np.zeros((h, w, 3), np.uint8)
    ov[fg] = (0, 0, 80)
    ov[missing] = (0, 0, 240)
    ov[present] = (0, 210, 0)
    overlay_path = Path(args.overlay)
    if not overlay_path.is_absolute():
        overlay_path = ROOT / overlay_path
    overlay_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(overlay_path), ov)

    cases = {
        "C1_layer_rgba_loaded": bool(layer is not None and layer.shape[2] == 4),
        "C2_render_aligned_shape": bool(render.shape[0] >= args.y0 + h and render.shape[1] >= w),
        "C3_coverage_reference_render_ge_98pct": bool(coverage >= 0.98),
        "C4_overlay_generated": bool(overlay_path.exists()),
        "C5_coverage_real_3d_base_ge_98pct": bool(args.base3d_coverage is not None and args.base3d_coverage >= 0.98),
    }
    success = round(100 * sum(cases.values()) / len(cases), 1)
    data = {
        "tool": "T2 Estudio de Marcas 2D/R7 — auditor de cobertura v0.1",
        "layer": str(layer_path.relative_to(ROOT)).replace("\\", "/") if layer_path.is_relative_to(ROOT) else str(layer_path),
        "layer_sha256": sha256(layer_path),
        "render": str(render_path.relative_to(ROOT)).replace("\\", "/") if render_path.is_relative_to(ROOT) else str(render_path),
        "render_sha256": sha256(render_path),
        "zone_y0": args.y0, "zone_height": h, "zone_width": w,
        "tolerance_mean_rgb": args.tol,
        "foreground_px": total, "present_px": n_present, "missing_px": int(missing.sum()),
        "coverage_percent": round(100 * coverage, 2),
        "base3d_coverage_percent": None if args.base3d_coverage is None else round(100 * args.base3d_coverage, 2),
        "overlay": str(overlay_path.relative_to(ROOT)).replace("\\", "/") if overlay_path.is_relative_to(ROOT) else str(overlay_path),
        "cases": cases, "success_percent": success, "threshold": 90.0,
        "decision": "PULE_T2" if success >= 90 and not cases["C5_coverage_real_3d_base_ge_98pct"] else ("AVANZA_T3" if not cases["C5_coverage_real_3d_base_ge_98pct"] else "R7_PRESENTE_EN_BASE"),
        "note": "v0.1 solo audita presencia; no aplica marcas ni corrige pose. C5 mide la base 3D real. El render de prueba alineado es TEST_ONLY relief, no una base 3D completa.",
    }
    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("T2_AUDIT_RESULT", json.dumps({k: data[k] for k in ["coverage_percent", "foreground_px", "present_px", "missing_px", "success_percent", "decision"]}, ensure_ascii=False))
    print("T2_AUDIT_REPORT", out)


if __name__ == "__main__":
    main()
