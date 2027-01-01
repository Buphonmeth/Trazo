#!/usr/bin/env python3
"""Genera el registro binario compacto de la retícula del candidato actual.

Entrada: registro_secciones_reticula/nodos_t3.csv, aristas_t3.csv,
actual_candidate/angle_000/t3_triangle_projection.npz, T3_TRIANGLES_ACTUAL.json.
Salida: assets/models/motor/reticula_modelo_registro.bin (+ .json de control).

Formato little-endian:
  magic[8]="TRZREG1\\0"; u32 version=1, n_nodes, n_edges, n_tris, n_sections,
  header_bytes; char candidate_sha[65], motor_bin_sha[65], npz_sha[65],
  annotation_json_sha[65];
  float32 world[n_nodes*3]; float32 ref_px_py_depth[n_nodes*3];
  uint8 section[n_nodes]; uint32 edges[n_edges*2]; uint32 tris[n_tris*3].
"""
from __future__ import annotations

import csv
import hashlib
import json
import struct
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/registro_secciones_reticula"
ANN = ROOT / "docs/references/t3_triangle_annotations/actual_candidate"
CAND = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"
BIN = ROOT / "assets/models/motor/t3_modelo_motor_v1.bin"
OUT = ROOT / "assets/models/motor/reticula_modelo_registro.bin"
OUTJ = ROOT / "assets/models/motor/reticula_modelo_registro.json"
SECTIONS = ["CABEZA", "CUELLO", "PECHO", "CINTURA", "CADERA", "BRAZO_SUP_L", "BRAZO_SUP_R",
            "ANTEBRAZO_L", "ANTEBRAZO_R", "MANO_L", "MANO_R", "MUSLO_L", "MUSLO_R",
            "PANTORRILLA_L", "PANTORRILLA_R", "PIE_L", "PIE_R"]
SEC_ID = {s: i for i, s in enumerate(SECTIONS)}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    with open(REG / "nodos_t3.csv", encoding="utf-8", newline="") as f:
        nodes = list(csv.DictReader(f))
    with open(REG / "aristas_t3.csv", encoding="utf-8", newline="") as f:
        edges = list(csv.DictReader(f))
    n = len(nodes)
    if n == 0:
        raise SystemExit("REGISTRO_SIN_NODOS")
    idx = {}
    world, ref, sec = [], [], []
    for i, r in enumerate(nodes):
        if r["node_id"] != f"TV{i + 1:05d}":
            raise SystemExit(f"NODO_FUERA_DE_ORDEN: {r['node_id']} en {i}")
        s = r["section_id"]
        if s not in SEC_ID:
            raise SystemExit(f"SECCION_DESCONOCIDA: {s}")
        idx[r["node_id"]] = i
        world += [float(r["world_x_m"]), float(r["world_y_m"]), float(r["world_z_m"])]
        ref += [float(r["x_px"]), float(r["y_px"]), float(r["depth_camera"])]
        sec.append(SEC_ID[s])
    eidx = []
    for r in edges:
        a, b = idx.get(r["node_a"]), idx.get(r["node_b"])
        if a is None or b is None:
            raise SystemExit(f"ARISTA_NODO_DESCONOCIDO: {r}")
        eidx += [a, b]
    npz_path = ANN / "angle_000/t3_triangle_projection.npz"
    import numpy as np
    z = np.load(npz_path, allow_pickle=False)
    tris = z["triangles"].astype("uint32").ravel().tolist()
    ntri = int(z["triangles"].shape[0])
    if ntri * 3 != len(tris):
        raise SystemExit("TRIANGULOS_INVALIDOS")
    if len(tris) and (min(tris) < 0 or max(tris) >= n):
        raise SystemExit("TRIANGULO_INDICE_FUERA_DE_RANGO")
    ann = json.loads((ANN / "T3_TRIANGLES_ACTUAL.json").read_text(encoding="utf-8"))
    candidate_sha = sha(CAND)
    if ann["source_blend"]["sha256"] != candidate_sha:
        raise SystemExit("ANOTACION_NO_CORRESPONDE_AL_CANDIDATO_ACTUAL")
    c = candidate_sha.encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    b = sha(BIN).encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    nz = sha(npz_path).encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    aj = sha(ANN / "T3_TRIANGLES_ACTUAL.json").encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    header = b"TRZREG1\0" + struct.pack("<6I", 1, n, len(edges), ntri, len(SECTIONS), 32 + 4 * 65) + c + b + nz + aj
    assert len(header) == 292, len(header)
    with open(OUT, "wb") as f:
        f.write(header)
        f.write(struct.pack("<%df" % len(world), *world))
        f.write(struct.pack("<%df" % len(ref), *ref))
        f.write(struct.pack("<%dB" % len(sec), *sec))
        f.write(struct.pack("<%dI" % len(eidx), *eidx))
        f.write(struct.pack("<%dI" % len(tris), *tris))
    meta = {
        "schema": "trazo.reticula_modelo_registro/1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {"candidate": str(CAND.relative_to(ROOT)).replace("\\", "/"), "candidate_sha256": candidate_sha,
                   "motor_bin": str(BIN.relative_to(ROOT)).replace("\\", "/"), "motor_bin_sha256": sha(BIN),
                   "npz": str(npz_path.relative_to(ROOT)).replace("\\", "/"), "npz_sha256": sha(npz_path),
                   "annotation_json_sha256": sha(ANN / "T3_TRIANGLES_ACTUAL.json")},
        "counts": {"nodes": n, "edges": len(edges), "triangles": ntri, "sections": len(SECTIONS)},
        "sections": SECTIONS,
        "header_bytes": 292,
        "format": "TRZREG1 little-endian: header 292 + world f32*3n + ref_px_py_depth f32*3n + section u8*n + edges u32*2E + tris u32*3T",
        "bin": {"path": str(OUT.relative_to(ROOT)).replace("\\", "/"), "bytes": OUT.stat().st_size, "sha256": sha(OUT)},
        "note": "Derivado de la anotación actual del candidato 39f2dbf0; el motor C lo verifica contra el .bin cargado (13.380 nodos y posiciones).",
    }
    OUTJ.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("REGISTRO_RETICULA_BIN_OK", json.dumps({"nodes": n, "edges": len(edges), "tris": ntri, "sections": len(SECTIONS), "bytes": OUT.stat().st_size, "sha256": meta["bin"]["sha256"][:16], "json_sha256": sha(OUTJ)[:16]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
