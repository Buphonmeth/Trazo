#!/usr/bin/env python
"""Trazo — extrae la frontera exterior de una rejilla de vóxeles a OBJ.

Produce caras cuadradas en los seis sentidos, con vértices compartidos por índice
de esquina (sin duplicar por cara). Es una frontera de vóxeles cruda: la limpieza
(remesh, soldadura, decimación) se realiza después con Blender.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    z = np.load(args.npz, allow_pickle=False)
    occ = z["occ"].astype(bool)
    xs = z["x_px"].astype(np.float64)
    ys = z["depth_px"].astype(np.float64)
    step_x = float(np.median(np.diff(xs)))
    step_y = float(np.median(np.diff(ys)))
    p = np.pad(occ, 1)
    c = p[1:-1, 1:-1, 1:-1]
    vmap = {}
    verts = []
    faces = []

    def vid(k, j, i):
        key = (int(k), int(j), int(i))
        if key not in vmap:
            vmap[key] = len(verts) + 1
            verts.append((xs[0] - step_x / 2 + i * step_x, ys[0] - step_y / 2 + j * step_y, float(k)))
        return vmap[key]

    def add(mask, kind):
        zz, yy, xx = np.nonzero(mask)
        for k, j, i in zip(zz.tolist(), yy.tolist(), xx.tolist()):
            if kind == "+x": qs = [(k, j, i + 1), (k, j + 1, i + 1), (k + 1, j + 1, i + 1), (k + 1, j, i + 1)]
            elif kind == "-x": qs = [(k, j, i), (k + 1, j, i), (k + 1, j + 1, i), (k, j + 1, i)]
            elif kind == "+y": qs = [(k, j + 1, i), (k + 1, j + 1, i), (k + 1, j + 1, i + 1), (k, j + 1, i + 1)]
            elif kind == "-y": qs = [(k, j, i), (k, j, i + 1), (k + 1, j, i + 1), (k + 1, j, i)]
            elif kind == "+z": qs = [(k + 1, j, i), (k + 1, j, i + 1), (k + 1, j + 1, i + 1), (k + 1, j + 1, i)]
            elif kind == "-z": qs = [(k, j, i), (k, j + 1, i), (k, j + 1, i + 1), (k, j, i + 1)]
            else: raise ValueError(kind)
            faces.append(tuple(vid(*q) for q in qs))

    add(c & ~p[1:-1, 1:-1, 2:], "+x")
    add(c & ~p[1:-1, 1:-1, :-2], "-x")
    add(c & ~p[1:-1, 2:, 1:-1], "+y")
    add(c & ~p[1:-1, :-2, 1:-1], "-y")
    add(c & ~p[2:, 1:-1, 1:-1], "+z")
    add(c & ~p[:-2, 1:-1, 1:-1], "-z")
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        f.write("# Trazo voxel boundary — raw, requires Blender cleanup\n")
        for v in verts:
            f.write("v %.4f %.4f %.4f\n" % v)
        for q in faces:
            f.write("f %d %d %d %d\n" % q)
    reg = {"schema": "trazo.voxel_boundary/1", "input": args.npz, "output": str(out), "occupied_voxels": int(occ.sum()), "vertices": len(verts), "quads": len(faces), "step_x_px": step_x, "step_y_px": step_y, "note": "Frontera cruda en coordenadas px; limpiar/remallar con Blender. No es malla aprobada."}
    (out.with_suffix(".json")).write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("VOXEL_BOUNDARY_OK", json.dumps(reg, ensure_ascii=False))


if __name__ == "__main__":
    main()
