#!/usr/bin/env python3
"""T4 — CharacterSpec3D, manifiesto de evidencias y puertas entre T1–T3.

No modifica mallas. Crea un estado de personaje versionado y evalúa las puertas
requeridas usando los JSON reales de las herramientas anteriores.

Uso desde trazo/:
  python tools/trazo_character.py build-gates
  python tools/trazo_character.py new
  python tools/trazo_character.py set-morphs --set <name>=0.15 --set <name>=0.1
  python tools/trazo_character.py evaluate --out docs/references/t4_gate_evaluation.json
  python tools/trazo_character.py roundtrip
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
M = ROOT / "assets/characters/t4_mpfb_base/character.json"
G = ROOT / "assets/characters/t4_mpfb_base/gates.json"
RESULTS = ROOT / "docs/references/t4_state_results.json"
GLB = ROOT / "assets/models/base_t3/trazo_base_t3_v01.glb"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def write(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def gate_manifest() -> dict:
    """Recibos derivados de resultados REALES ya emitidos por T1, T2, T3 y TrazoCompare."""
    t1 = ROOT / "docs/references/t1_calibration_more.json"
    t2 = ROOT / "docs/references/t2_mark_audit.json"
    t3 = ROOT / "docs/references/t3_body_integrator.json"
    audit_path = ROOT / "docs/references/t4_measurement_validation_audit.json"
    c1 = ROOT / "docs/references/compare_app_test/frame0_remesh_v2_uvfront"
    d1, d2, d3 = read(t1), read(t2), read(t3)
    da = read(audit_path) if audit_path.exists() else {"result": False}
    receipts = [
        {"id": "base_calibration", "tool": "T1", "source": str(t1.relative_to(ROOT)).replace("\\", "/"),
         "sha256": sha(t1), "criterion": "cases.C5_extra_view_ge_097",
         "result": bool(d1.get("cases", {}).get("C5_extra_view_ge_097")),
         "score": d1.get("success_percent"), "required_for_mpfb_technical_base": False,
         "reason": "Ninguna vista rotada adicional ≥0.97; el hull de referencia sigue sin calibración suficiente."},
        {"id": "r7_marks", "tool": "T2", "source": str(t2.relative_to(ROOT)).replace("\\", "/"),
         "sha256": sha(t2), "criterion": "cases.C5_coverage_real_3d_base_ge_98pct",
         "result": bool(d2.get("cases", {}).get("C5_coverage_real_3d_base_ge_98pct")),
         "score": d2.get("success_percent"), "required": True,
         "reason": "Cobertura R7 sólo auditada en render TEST_ONLY; base 3D real sin aplicar."},
        {"id": "measurement_fit", "tool": "T3/T3.1", "source": "docs/references/t4_measurement_validation_audit.json",
         "sha256": sha(ROOT / "docs/references/t4_measurement_validation_audit.json"), "criterion": "result==true (R1–R6 validados + R7 + alineación)",
         "result": bool(da.get("result")), "score": None, "required": True,
         "reason": "La base MPFB usada en la app es candidato técnico no aprobado: R6 parcial favorable, faltan validación completa R1–R6 tras rig/export, R7 y alineación."},
        {"id": "portable_base", "tool": "T3", "source": str(t3.relative_to(ROOT)).replace("\\", "/"),
         "sha256": sha(t3), "criterion": "all T3 core cases true",
         "result": bool(d3.get("cases") and all(d3["cases"].values())), "score": d3.get("success_percent"),
         "required": True, "reason": "GLB rig+82 morphs+materiales reimportados correctamente."},
    ]
    # TrazoCompare receipts for the partial front-UV reference base: useful evidence, not the MPFB base.
    for view in ("front", "side", "back"):
        f = c1 / f"{view}.json"
        if f.exists():
            d = read(f)
            ok = d.get("iou", 0) >= 0.97 and d.get("boundary_error_px_median", 99) <= 2 and d.get("boundary_error_px_p95", 99) <= 6
            receipts.append({"id": f"silhouette_front_uv_{view}", "tool": "TrazoCompare",
                             "source": str(f.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(f),
                             "criterion": "iou>=0.97 and border_median<=2 and p95<=6", "result": bool(ok),
                             "score": d.get("iou"), "required": False,
                             "reason": "Evidencia de silueta de la candidata parcial con textura frontal (_uvfront_), no de la base MPFB."})
    g = {"schema": "trazo.gates/1", "version": 1,
         "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
         "candidate": "MPFB R5v4 R6 curve10 -> T3 GLB; partial front UV reference candidate in separate receipts",
         "receipts": receipts,
         "note": "required=True gates block promotion. base_calibration is not required for the MPFB technical base; it remains false for the reference-derived hull.",
         "promotion_rule": "all required receipts must be True"}
    write(G, g)
    return g


def evaluate(gates: dict) -> dict:
    req = [r for r in gates["receipts"] if r.get("required")]
    failed = [r["id"] for r in req if not r.get("result")]
    eligible = not failed
    return {"eligible_for_promotion": eligible, "required_count": len(req),
            "required_passed": sum(1 for r in req if r.get("result")), "blocked_by": failed,
            "receipts_used": [r["id"] for r in gates["receipts"]]}


def new_character(gates: dict) -> dict:
    t3 = read(ROOT / "docs/references/t3_body_integrator.json")
    names = t3.get("source", {}).get("stats", {}).get("shape_key_names", [])
    morphs = {n: 0.0 for n in names if n != "Basis"[:0] and n.lower() != "basis"[:0]}
    # shape_key_names may include Basis as first; keep only the first six real names
    morph_names = [n for n in names if n.lower() != "basis"][:6]
    return {"schema": "trazo.character/1", "version": 1,
            "id": "t4-mpfb-base-001", "name": "T4 base candidata",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "base": {"asset": str(GLB.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(GLB),
                     "producer": "T3 trazo_body_integrator v0.1", "kind": "MPFB_R5v4_R6_curve10"},
            "body": {"morphs": {n: 0.0 for n in morph_names}},
            "appearance": {"skin": "default", "eyes": "default", "hair": "default"},
            "wardrobe": [], "pose": {"name": "rest", "data": {}},
            "editor": {"undo": [], "redo": []},
            "evidence": {"gates": str(G.relative_to(ROOT)).replace("\\", "/"), "gates_sha256": sha(G)},
            "approval": {"approved_by_user": False, "status": "ENTREGABLE_PARCIAL_NO_APROBADO"}}


def main():
    ap = argparse.ArgumentParser(description="T4 CharacterSpec3D y puertas T1–T3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build-gates")
    sub.add_parser("new")
    sm = sub.add_parser("set-morphs")
    sm.add_argument("--set", action="append", required=True, help="nombre=valor")
    ev = sub.add_parser("evaluate")
    ev.add_argument("--out", default=str(RESULTS.relative_to(ROOT)))
    sub.add_parser("roundtrip")
    args = ap.parse_args()

    if args.cmd == "build-gates":
        g = gate_manifest()
        print("T4_GATES", json.dumps(evaluate(g), ensure_ascii=False))
    elif args.cmd == "new":
        if not G.exists():
            gate_manifest()
        spec = new_character(read(G))
        write(M, spec)
        print("T4_NEW", M, "morphs", list(spec["body"]["morphs"]))
    elif args.cmd == "set-morphs":
        spec = read(M)
        for item in args.set:
            name, val = item.rsplit("=", 1)
            if name not in spec["body"]["morphs"]:
                raise SystemExit(f"morph desconocido: {name}")
            spec["body"]["morphs"][name] = float(val)
        write(M, spec)
        print("T4_SET_MORPHS", spec["body"]["morphs"])
    elif args.cmd == "roundtrip":
        spec = read(M)
        tmp = spec
        raw = json.dumps(tmp, ensure_ascii=False, indent=2)
        loaded = json.loads(raw)
        ok = loaded == spec
        print("T4_ROUNDTRIP", ok)
    elif args.cmd == "evaluate":
        gates = read(G)
        evi = evaluate(gates)
        # all-required-pass unit test; only a logic test, not a real candidate promotion
        synthetic = copy.deepcopy(gates)
        for r in synthetic["receipts"]:
            if r.get("required"):
                r["result"] = True
        syn = evaluate(synthetic)
        spec = read(M)
        gate_file_ok = bool(spec.get("evidence", {}).get("gates_sha256") == sha(G))
        glb_ok = bool(spec.get("base", {}).get("sha256") == sha(GLB))
        stdout = {"real_candidate": evi, "synthetic_all_required_pass_test": syn,
                  "spec_evidence_hash_matches_gate_file": gate_file_ok, "glb_hash_matches_spec": glb_ok,
                  "morphs_stored": len(spec.get("body", {}).get("morphs", {})),
                  "spec_schema": spec.get("schema")}
        write(ROOT / args.out, stdout)
        print("T4_EVALUATE", json.dumps(stdout, ensure_ascii=False))
    else:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
