#!/usr/bin/env python3
"""Trazo — baseline 3D (malla evaluada) del candidato T3 actual para R1–R3.

Usa las mismas bandas relativas u (bust/waist/hip/thigh/calf) que
docs/references/morph_tests/T3_MORPH_TESTS.json, aplicadas a la altura de la
malla evaluada del candidato. No guarda ni modifica el blend; no aplica morphs.

Uso:
  blender --background --python tools/blender_t3_candidato_3d_baseline.py
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
REGISTRY = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
DEFAULT_BLEND = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
DEFAULT_OUT = ROOT / "docs/references/anatomy_targets/T3_CANDIDATO_3D_BASELINE.json"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main() -> None:
    args = os.sys.argv[os.sys.argv.index("--") + 1:] if "--" in os.sys.argv else []
    blend = Path(args[args.index("--blend") + 1]) if "--blend" in args else DEFAULT_BLEND
    out = Path(args[args.index("--out") + 1]) if "--out" in args else DEFAULT_OUT
    if not blend.is_absolute():
        blend = ROOT / blend
    if not out.is_absolute():
        out = ROOT / out
    sh_before = sha(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    obj = bpy.data.objects.get(OBJ)
    if obj is None or obj.type != "MESH" or obj.data.shape_keys is None:
        raise SystemExit("T3_MESH_O_SHAPE_KEYS_NO_ENCONTRADOS")
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    guides_u = reg["interpretation"]["mesh_guides_u"]
    guide_z_abs = reg["interpretation"]["mesh_guides_z_m"]

    def verts():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        oe = obj.evaluated_get(dg)
        me = oe.to_mesh()
        V = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=np.float64)
        n = len(me.vertices)
        oe.to_mesh_clear()
        return V, n

    V, nverts = verts()
    zmin, zmax = float(V[:, 2].min()), float(V[:, 2].max())
    H = zmax - zmin
    half = 0.016 * H

    def slab(z):
        return V[np.abs(V[:, 2] - z) <= half]

    def clusters(W):
        if not len(W):
            return []
        order = np.argsort(W[:, 0])
        Ws = W[order]
        cuts = np.where(np.diff(Ws[:, 0]) > 0.015)[0]
        starts = np.r_[0, cuts + 1]
        ends = np.r_[cuts, len(Ws) - 1]
        return [(Ws[a:b + 1], a, b) for a, b in zip(starts, ends)]

    def central(W):
        cs = clusters(W)
        if not cs:
            return W
        for Wc, a, b in cs:
            if Wc[0, 0] <= 0.0 <= Wc[-1, 0]:
                return Wc
        # fallback: cluster closest to x=0
        return min(cs, key=lambda c: abs((float(c[0][0, 0]) + float(c[0][-1, 0])) / 2.0))[0]

    def right_leg(W):
        cs = clusters(W)
        pos = [c for c in cs if (float(c[0][0, 0]) + float(c[0][-1, 0])) / 2.0 > 0.0]
        if not pos:
            return W[:0]
        # la pierna derecha es el cluster positivo más cercano a la línea media;
        # descarta brazos/manos que caigan en la misma banda z.
        return min(pos, key=lambda c: (float(c[0][0, 0]) + float(c[0][-1, 0])) / 2.0)[0]

    def span(a, ax):
        return float(a[:, ax].max() - a[:, ax].min()) if len(a) else float("nan")

    def m_band(z, mode="central"):
        W = slab(z)
        if mode == "central":
            W = central(W)
        elif mode == "right_leg":
            W = right_leg(W)
        return {
            "x_width_m": round(span(W, 0), 6),
            "y_depth_m": round(span(W, 1), 6),
            "y_min_m": round(float(W[:, 1].min()), 6) if len(W) else None,
            "y_max_m": round(float(W[:, 1].max()), 6) if len(W) else None,
            "n": int(len(W)),
            "x_min_m": round(float(W[:, 0].min()), 6) if len(W) else None,
            "x_max_m": round(float(W[:, 0].max()), 6) if len(W) else None,
        }

    z_of = lambda u: zmin + float(u) * H
    bands = {
        "bust": m_band(z_of(guides_u["bust_u"]), "central"),
        "waist": m_band(z_of(guides_u["waist_u"]), "central"),
        "hip": m_band(z_of(guides_u["hip_u"]), "central"),
        "thigh": m_band(z_of(guides_u["thigh_u"]), "right_leg"),
        "calf": m_band(z_of(guides_u["calf_u"]), "right_leg"),
    }
    metrics = {
        "bust": bands["bust"],
        "waist": bands["waist"],
        "hip": bands["hip"],
        "thigh": bands["thigh"],
        "calf": bands["calf"],
        "bust_projection_front_m": round(-bands["bust"]["y_min_m"], 6) if bands["bust"]["y_min_m"] is not None else None,
        "bust_width_m": bands["bust"]["x_width_m"],
        "waist_width_m": bands["waist"]["x_width_m"],
        "waist_depth_m": bands["waist"]["y_depth_m"],
        "hip_width_m": bands["hip"]["x_width_m"],
        "glute_projection_back_m": bands["hip"]["y_max_m"],
        "thigh_width_m": bands["thigh"]["x_width_m"],
        "calf_width_m": bands["calf"]["x_width_m"],
    }
    audit = {
        "bust": {"auditable": bool(bands["bust"]["n"] >= 50 and bands["bust"]["x_width_m"] > 0.15), "reason": "cluster central amplio"},
        "waist": {"auditable": bool(bands["waist"]["n"] >= 50 and bands["waist"]["x_width_m"] > 0.10), "reason": "cluster central amplio"},
        "hip": {
            "auditable": bool(
                bands["hip"]["n"] >= 50
                and bands["hip"]["x_min_m"] is not None
                and bands["hip"]["x_max_m"] is not None
                and (bands["hip"]["x_max_m"] - bands["hip"]["x_min_m"]) > 0.20
            ),
            "reason": "cluster central que contiene x=0; si es estrecho, la banda cae en una zona sin superficie de cadera (entrepierna) y no mide cadera",
        },
        "thigh": {
            "auditable": bool(
                bands["thigh"]["n"] >= 30
                and bands["thigh"]["x_min_m"] is not None
                and bands["thigh"]["x_min_m"] > 0.0
            ),
            "reason": "cluster positivo unilateral (x_min>0); si cruza x=0 incluye ambos muslos y no es ancho unilateral",
        },
        "calf": {
            "auditable": bool(
                bands["calf"]["n"] >= 30
                and bands["calf"]["x_min_m"] is not None
                and bands["calf"]["x_min_m"] > 0.0
            ),
            "reason": "cluster positivo unilateral (x_min>0) separado de la línea media",
        },
    }
    sh_after = sha(blend)
    reg_out = {
        "schema": "trazo.t3_candidato_3d_baseline/1",
        "generated_at": now(),
        "status": "BASELINE_3D_DIAGNOSTICO_SIN_TARGET_DE_REFERENCIA / R1-R6 NO VALIDADOS",
        "purpose": "Medir el candidato actual en 3D con las mismas bandas relativas u del registro T3_MORPH_TESTS (malla evaluada, bandas z fijas por altura relativa). Sin target numérico de referencia 3D: solo baseline geométrico.",
        "source": {
            "blend": str(blend),
            "blend_sha256": sh_before,
            "sha256_after": sh_after,
            "unchanged": sh_before == sh_after,
            "object": OBJ,
            "basis_vertices": len(obj.data.vertices),
            "evaluated_vertices": nverts,
            "shape_keys": len(obj.data.shape_keys.key_blocks),
            "armature_bones": len([o for o in bpy.data.objects if o.type == "ARMATURE"][0].data.bones) if any(o.type == "ARMATURE" for o in bpy.data.objects) else None,
        },
        "guides": {
            "source": "docs/references/morph_tests/T3_MORPH_TESTS.json interpretation.mesh_guides_u",
            "u": guides_u,
            "z_abs_antiguas_m": guide_z_abs,
            "z_of_candidate_m": {k: round(z_of(guides_u[f"{k}_u"]), 6) for k in ("bust", "waist", "hip", "thigh", "calf")},
            "z_min_m": round(zmin, 6),
            "z_max_m": round(zmax, 6),
            "height_m": round(H, 6),
            "band_half_m": round(half, 6),
            "rule": "bandas u fijas de T3_MORPH_TESTS; z = zmin + u*H del candidato; bust/waist/hip: cluster x central que contiene 0; thigh/calf: cluster positivo más cercano a la línea media",
            "rule_measurement": "bust/waist/hip: cluster x central que contiene 0 (gap 0.015 m); thigh/calf: cluster positivo más cercano a la línea media (excluye brazos/manos en la banda); half=0.016*H",
        },
        "metrics": metrics,
        "audit": audit,
        "metrics_auditables": [k for k, v in audit.items() if v["auditable"]],
        "metrics_vs_baseline_T3_registry": {
            k: {"candidate": metrics[k], "baseline_T3": reg["baseline_metrics"].get(k)}
            for k in ("bust_width_m", "bust_projection_front_m", "waist_width_m", "waist_depth_m", "hip_width_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m")
        },
        "limits": [
            "Bandas 3D de la malla evaluada del candidato actual; no hay target numérico de referencia 3D para R1–R3 (las referencias sin ropa son 2D).",
            "La altura/forma del candidato puede diferir del T3 base; se usan las mismas u relativas, no una equivalencia anatómica demostrada.",
            "El cluster positivo más cercano a la línea media asume piernas separadas de brazos/manos en esa banda; se reportan n y extensión x para auditar.",
            "No valida R1–R6 ni measurement_fit; no se guarda blend ni se aplican morphs.",
        ],
        "measurement_fit": False,
        "r7_applied": 0,
        "t8": "BLOQUEADO",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(reg_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("T3_CANDIDATO_3D_BASELINE_OK", json.dumps({
        "source_unchanged": reg_out["source"]["unchanged"],
        "height": reg_out["guides"]["height_m"],
        "metrics": {k: metrics[k] for k in ("bust_width_m", "bust_projection_front_m", "glute_projection_back_m", "thigh_width_m", "calf_width_m")},
        "bands": {k: {"n": bands[k]["n"], "x": [bands[k]["x_min_m"], bands[k]["x_max_m"]]} for k in bands},
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
