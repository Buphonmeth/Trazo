#!/usr/bin/env python3
"""Genera el registro binario compacto de la retícula del candidato actual.

Entrada: registro_secciones_reticula/nodos_t3.csv, aristas_t3.csv,
actual_candidate/angle_000/t3_triangle_projection.npz, T3_TRIANGLES_ACTUAL.json.
Salida: assets/models/motor/reticula_modelo_registro.bin (+ .json de control).

Formato little-endian v3:
  magic[8]="TRZREG1\\0"; u32 version=3, n_nodes, n_edges, n_tris, n_sections,
  header_bytes; char candidate_sha[65], motor_bin_sha[65], npz_sha[65],
  annotation_json_sha[65];
  float32 world[n_nodes*3]; float32 ref_px_py_depth[n_nodes*3];
  uint8 section[n_nodes]; uint8 view_mask[n_nodes];
  float32 normal[n_nodes*3]; uint32 anchor[n_nodes];
  uint32 edges[n_edges*2]; uint32 tris[n_tris*3]; uint8 tri_view_mask[n_tris].

`view_mask` es la clasificación real: una máscara de bits, no un enum excluyente.
Bits: 1=FRONT, 2=BACK, 4=TOP, 8=BOTTOM, 16=LEFT, 32=RIGHT. Un vértice o triángulo
de transición puede tener varias banderas activas. La orientación se calcula en
la pose neutra con las normales exteriores medias de la malla:

  FRONT  si n_depth > tau; BACK si n_depth < -tau
  TOP    si n_z > tau y |n_z| domina sobre |n_x| y |n_depth|
  BOTTOM si n_z < -tau y |n_z| domina sobre |n_x| y |n_depth|
  LEFT   si |n_x| > tau, |n_x| domina sobre |n_depth| y x < 0
  RIGHT  si |n_x| > tau, |n_x| domina sobre |n_depth| y x > 0

En T3, X es lateral (izquierda de la imagen frontal = -X), Z es altura y el frente
es -Y; por eso n_depth = -n_y. Para los triángulos se usa la normal del triángulo
y el signo de su centroide x. Ambas listas usan el mismo umbral tau = 0.35.
`anchor[i]` es el índice del vértice kept del T3 que mueve el nodo i.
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
VIEWS = ("front", "back", "top", "bottom", "left", "right")
VIEW_BITS = {name: 1 << i for i, name in enumerate(VIEWS)}
VIEW_THRESHOLD = 0.35
ISO_X = 1e-9


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def compute_view_mask(normals, x):
    """Máscara uint8 por normal exterior y posición x respecto al plano sagital."""
    import numpy as np
    normals = np.asarray(normals, dtype=np.float64).reshape(-1, 3)
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    nx = normals[:, 0]
    ndepth = -normals[:, 1]  # frente = -Y en T3
    nup = normals[:, 2]
    ax, ad, az = np.abs(nx), np.abs(ndepth), np.abs(nup)
    tau = VIEW_THRESHOLD
    front = ndepth > tau
    back = ndepth < -tau
    vertical = az > tau
    vertical_dominant = vertical & (az >= np.maximum(ax, ad))
    top = (nup > tau) & vertical_dominant
    bottom = (nup < -tau) & vertical_dominant
    lateral = (ax > tau) & (ax > ad) & (np.abs(x) > ISO_X)
    left = lateral & (x < 0)
    right = lateral & (x > 0)
    mask = np.zeros(len(x), dtype=np.uint8)
    for bit, values in enumerate((front, back, top, bottom, left, right)):
        mask |= (values.astype(np.uint8) << bit)
    return mask


def counts_for(mask):
    import numpy as np
    m = np.asarray(mask, dtype=np.uint8)
    return {
        "total": int(len(m)),
        "marked": int(np.count_nonzero(m)),
        "multi_view": int(np.count_nonzero((m & (m - 1)) > 0)),
        "by_view": {name: int(np.count_nonzero(m & VIEW_BITS[name])) for name in VIEWS},
    }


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

    npz_path = ANN / "angle_000/t3_triangle_projection.npz"
    import numpy as np
    z = np.load(npz_path, allow_pickle=False)
    vertex_ids = [str(x) for x in z["vertex_ids"].tolist()]
    if vertex_ids != [r["node_id"] for r in nodes]:
        raise SystemExit("NODOS_NO_CORRESPONDEN_A_VERTICES_DEL_NPZ")
    world_npz = np.asarray(z["vertices_world_xyz"], dtype=np.float64)
    world_csv = np.array([[float(r["world_x_m"]), float(r["world_y_m"]),
                           float(r["world_z_m"])] for r in nodes], dtype=np.float64)
    if world_npz.shape != (n, 3) or world_csv.shape != (n, 3):
        raise SystemExit("WORLD_XYZ_INVALIDO")
    if float(np.max(np.abs(world_npz - world_csv))) > 1e-5:
        raise SystemExit("WORLD_XYZ_NO_COINCIDE_CON_LA_ANOTACION")

    tris_arr = np.asarray(z["triangles"], dtype=np.int64)
    if tris_arr.ndim != 2 or tris_arr.shape[1] != 3:
        raise SystemExit("TRIANGULOS_INVALIDOS")
    ntri = int(tris_arr.shape[0])
    p0 = world_npz[tris_arr[:, 0]]
    p1 = world_npz[tris_arr[:, 1]]
    p2 = world_npz[tris_arr[:, 2]]
    tri_normals = np.cross(p1 - p0, p2 - p0)

    # Normal media exterior por vértice (área ponderada) en la pose neutra.
    vnorm = np.zeros_like(world_npz)
    for k in range(3):
        np.add.at(vnorm, tris_arr[:, k], tri_normals)
    lens = np.linalg.norm(vnorm, axis=1)
    if np.any(~np.isfinite(lens)) or np.any(lens <= 1e-20):
        raise SystemExit("NORMAL_VERTICE_INVALIDA")
    vnorm = vnorm / lens[:, None]
    vertex_mask = compute_view_mask(vnorm, world_npz[:, 0])

    # Normal propia de cada triángulo y lado por el x de su centroide.
    t_lens = np.linalg.norm(tri_normals, axis=1)
    if np.any(~np.isfinite(t_lens)) or np.any(t_lens <= 1e-20):
        raise SystemExit("NORMAL_TRIANGULO_INVALIDA")
    tnorm = tri_normals / t_lens[:, None]
    centroids = world_npz[tris_arr].mean(axis=1)
    tri_mask = compute_view_mask(tnorm, centroids[:, 0])

    anchors = np.asarray(z["vertex_indices"], dtype=np.uint32)
    if anchors.shape != (n,):
        raise SystemExit("ANCLAS_INVALIDAS")
    if len(set(anchors.tolist())) != n or int(anchors.min()) < 0 or int(anchors.max()) >= n:
        raise SystemExit("ANCLAS_NO_UNICAS_O_FUERA_DE_RANGO")

    eidx = []
    for r in edges:
        a, b = idx.get(r["node_a"]), idx.get(r["node_b"])
        if a is None or b is None:
            raise SystemExit(f"ARISTA_NODO_DESCONOCIDO: {r}")
        eidx += [a, b]
    tris = tris_arr.astype("uint32").ravel().tolist()
    if ntri * 3 != len(tris):
        raise SystemExit("TRIANGULOS_INVALIDOS")
    if len(tris) and (min(tris) < 0 or max(tris) >= n):
        raise SystemExit("TRIANGULO_INDICE_FUERA_DE_RANGO")

    node_counts = counts_for(vertex_mask)
    tri_counts = counts_for(tri_mask)
    if node_counts["marked"] != n or node_counts["by_view"] == {}:
        raise SystemExit("MASCARA_VERTICES_INCOMPLETA")
    if tri_counts["marked"] != ntri:
        raise SystemExit("MASCARA_TRIANGULOS_INCOMPLETA")

    ann = json.loads((ANN / "T3_TRIANGLES_ACTUAL.json").read_text(encoding="utf-8"))
    current_candidate_sha = sha(CAND)
    annotation_candidate_sha = ann["source_blend"]["sha256"]
    # La anotación es la fuente geométrica de este registro. Si el .blend se
    # editó después, no se cambia la geometría anotada: se conserva su SHA y se
    # registra el SHA actual. La verificación definitiva la hace el motor C
    # contra el .bin con motor_t3_eval_kept_pose.
    c = annotation_candidate_sha.encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    b = sha(BIN).encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    nz = sha(npz_path).encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    aj = sha(ANN / "T3_TRIANGLES_ACTUAL.json").encode("ascii")[:64].ljust(64, b"\0") + b"\0"
    header = b"TRZREG1\0" + struct.pack("<6I", 3, n, len(edges), ntri, len(SECTIONS), 32 + 4 * 65) + c + b + nz + aj
    assert len(header) == 292, len(header)
    with open(OUT, "wb") as f:
        f.write(header)
        f.write(struct.pack("<%df" % len(world), *world))
        f.write(struct.pack("<%df" % len(ref), *ref))
        f.write(struct.pack("<%dB" % len(sec), *sec))
        f.write(struct.pack("<%dB" % n, *vertex_mask.tolist()))
        f.write(struct.pack("<%df" % (n * 3), *vnorm.astype("float32").ravel().tolist()))
        f.write(struct.pack("<%dI" % n, *anchors.tolist()))
        f.write(struct.pack("<%dI" % len(eidx), *eidx))
        f.write(struct.pack("<%dI" % len(tris), *tris))
        f.write(struct.pack("<%dB" % ntri, *tri_mask.tolist()))
    meta = {
        "schema": "trazo.reticula_modelo_registro/3",
        "version": 3,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {"candidate": str(CAND.relative_to(ROOT)).replace("\\", "/"), "candidate_sha256": annotation_candidate_sha,
                   "annotation_source_blend_sha256": annotation_candidate_sha,
                   "current_candidate_blend_sha256": current_candidate_sha,
                   "candidate_blend_changed_after_annotation": current_candidate_sha != annotation_candidate_sha,
                   "motor_bin": str(BIN.relative_to(ROOT)).replace("\\", "/"), "motor_bin_sha256": sha(BIN),
                   "npz": str(npz_path.relative_to(ROOT)).replace("\\", "/"), "npz_sha256": sha(npz_path),
                   "annotation_json_sha256": sha(ANN / "T3_TRIANGLES_ACTUAL.json")},
        "counts": {"nodes": n, "edges": len(edges), "triangles": ntri, "sections": len(SECTIONS),
                   "view_mask_nodes": node_counts, "view_mask_triangles": tri_counts,
                   "anchored_nodes": int(len(set(anchors.tolist())))},
        "sections": SECTIONS,
        "views": {
            "bits": VIEW_BITS,
            "order": list(VIEWS),
            "threshold": VIEW_THRESHOLD,
            "convention": "Pose neutra (Basis). X lateral: izquierda de la imagen frontal = -X; Z altura; frente = -Y, por eso n_depth = -n_y. El lado lateral se decide por el signo de x del vértice o del centroide, no por el signo de n_x.",
            "rules": {
                "front": "n_depth > threshold",
                "back": "n_depth < -threshold",
                "top": "n_z > threshold y |n_z| dominante sobre |n_x| y |n_depth|",
                "bottom": "n_z < -threshold y |n_z| dominante sobre |n_x| y |n_depth|",
                "left": "|n_x| > threshold, |n_x| > |n_depth| y x < 0",
                "right": "|n_x| > threshold, |n_x| > |n_depth| y x > 0",
            },
            "note": "La clasificación es la máscara de bits; no existe dirección principal excluyente. Vértices y triángulos usan la misma regla con su propia normal y su propia x (centroide en triángulos). Varias banderas pueden estar activas.",
        },
        "anchors": {
            "kind": "t3_kept_vertex_index",
            "nodes": n,
            "unique": True,
            "covers_all_kept_vertices": True,
            "note": "anchor[i] es el índice de vértice kept del T3 que mueve el nodo i; motor_registro_reticula_eval_pose recolecta la posición evaluada con la pose y los morphs.",
        },
        "header_bytes": 292,
        "format": "TRZREG1 v3 little-endian: header 292 + world f32*3n + ref_px_py_depth f32*3n + section u8*n + view_mask u8*n + normal f32*3n + anchor u32*n + edges u32*2E + tris u32*3T + tri_view_mask u8*T",
        "bin": {"path": str(OUT.relative_to(ROOT)).replace("\\", "/"), "bytes": OUT.stat().st_size, "sha256": sha(OUT)},
        "note": "Derivado de la anotación del candidato 39f2dbf0; el motor C lo verifica contra el .bin cargado (13.380 nodos, posiciones y anclas). Las etiquetas de orientación son de la retícula del modelo, no sustituyen la validación anatómica ni los gates.",
    }
    OUTJ.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("REGISTRO_RETICULA_BIN_OK", json.dumps({"version": 3, "nodes": n, "edges": len(edges), "tris": ntri, "sections": len(SECTIONS), "anchors": int(len(set(anchors.tolist()))), "nodes_views": node_counts, "triangles_views": tri_counts, "bytes": OUT.stat().st_size, "sha256": meta["bin"]["sha256"][:16], "json_sha256": sha(OUTJ)[:16]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
