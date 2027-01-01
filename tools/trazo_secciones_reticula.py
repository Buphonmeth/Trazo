#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Registro de secciones de la retícula (partición geométrica determinista, sin IA).

Divide la retícula triangular usando las 15 articulaciones del esqueleto:
cabeza, cuello, pecho, cintura, cadera, brazos (superior/antebrazo/mano L/R) y
piernas (muslo/pantorrilla/pie L/R). La misma regla se aplica a la retícula T3
proyectada y a la retícula observada de la foto. `_L` = izquierda de la imagen
(convención de la app). No usa modelos de IA.

Uso:
  python tools/trazo_secciones_reticula.py --out-dir <dir> [--observed <dir> ...]
"""
from __future__ import annotations
import argparse, csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if hasattr(__import__("sys").stdout, "reconfigure"):
    try: __import__("sys").stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
ANNOT = ROOT / "docs/references/t3_triangle_annotations/actual_candidate"
DEFAULT_OUT = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/registro_secciones_reticula"
COTEJO = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/cotejo_reticula_R1"
DEFAULT_OBS = [COTEJO / n for n in ("identidad_sintetica", "cambio_conocido_muslos", "cambio_conocido_brazos", "ultima_foto")]

SECTIONS = [
    ("CABEZA", "Cabeza", "segmento cabeza→barbilla, fuera del torso"),
    ("CUELLO", "Cuello", "segmento cuello→centro de hombros, fuera del torso"),
    ("PECHO", "Pecho", "torso (casco convexo hombros-caderas), eje hombros→caderas t∈[0;0,40)"),
    ("CINTURA", "Cintura", "torso, t∈[0,40;0,72)"),
    ("CADERA", "Cadera / pelvis", "torso, t∈[0,72;1]"),
    ("BRAZO_SUP_L", "Brazo superior izquierdo (imagen)", "segmento hombro→codo izquierdo"),
    ("BRAZO_SUP_R", "Brazo superior derecho (imagen)", "segmento hombro→codo derecho"),
    ("ANTEBRAZO_L", "Antebrazo izquierdo (imagen)", "segmento codo→muñeca izquierdo"),
    ("ANTEBRAZO_R", "Antebrazo derecho (imagen)", "segmento codo→muñeca derecho"),
    ("MANO_L", "Mano izquierda (imagen)", "muñeca→extensión de mano izquierda"),
    ("MANO_R", "Mano derecha (imagen)", "muñeca→extensión de mano derecha"),
    ("MUSLO_L", "Muslo izquierdo (imagen)", "segmento cadera→rodilla izquierdo"),
    ("MUSLO_R", "Muslo derecho (imagen)", "segmento cadera→rodilla derecho"),
    ("PANTORRILLA_L", "Pantorrilla izquierda (imagen)", "segmento rodilla→tobillo izquierdo"),
    ("PANTORRILLA_R", "Pantorrilla derecha (imagen)", "segmento rodilla→tobillo derecho"),
    ("PIE_L", "Pie izquierdo (imagen)", "tobillo→extensión de pie izquierdo"),
    ("PIE_R", "Pie derecho (imagen)", "tobillo→extensión de pie derecho"),
]
SECTION_IDS = [s[0] for s in SECTIONS]
SECTION_LABEL = {s[0]: s[1] for s in SECTIONS}


def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _seg_dist(p, a, b):
    ab = b - a; L2 = float(ab @ ab)
    if L2 < 1e-9:
        return float(np.linalg.norm(p - a))
    t = float(np.clip((p - a) @ ab / L2, 0.0, 1.0))
    return float(np.linalg.norm(p - (a + t * ab)))


def _torso_poly(j):
    import cv2
    quad = np.array([j[3], j[4], j[10], j[9]], float)
    try:
        from scipy.spatial import ConvexHull
        h = ConvexHull(quad)
        poly = quad[h.vertices]
    except Exception:
        poly = quad
    return poly


def section_labels(points, joints):
    """Etiqueta geométrica determinista de cada punto (px) con las 15 articulaciones."""
    import cv2
    pts = np.asarray(points, float).reshape(-1, 2)
    j = np.asarray(joints, float)
    if j.shape != (15, 2):
        raise ValueError("se esperaban 15 articulaciones (15x2)")
    sh_mid = (j[3] + j[4]) / 2.0
    hip_mid = (j[9] + j[10]) / 2.0
    handL = j[7] + 0.55 * (j[7] - j[5]); handR = j[8] + 0.55 * (j[8] - j[6])
    footL = j[13] + 0.85 * (j[13] - j[11]); footR = j[14] + 0.85 * (j[14] - j[12])
    segs = [
        ("CABEZA", j[0], j[1]), ("CUELLO", j[2], sh_mid),
        ("BRAZO_SUP_L", j[3], j[5]), ("ANTEBRAZO_L", j[5], j[7]), ("MANO_L", j[7], handL),
        ("BRAZO_SUP_R", j[4], j[6]), ("ANTEBRAZO_R", j[6], j[8]), ("MANO_R", j[8], handR),
        ("MUSLO_L", j[9], j[11]), ("PANTORRILLA_L", j[11], j[13]), ("PIE_L", j[13], footL),
        ("MUSLO_R", j[10], j[12]), ("PANTORRILLA_R", j[12], j[14]), ("PIE_R", j[14], footR),
    ]
    poly = _torso_poly(j).astype(np.float32)
    axis = hip_mid - sh_mid; L2 = float(axis @ axis)
    # Radio característico por segmento (múltiplo del ancho de hombros): evita
    # que el segmento vecino más fino (mano/pie) se apropie del muslo o cadera.
    S = float(np.linalg.norm(j[4] - j[3])) or 1.0
    RAD = {"CABEZA": 0.26, "CUELLO": 0.12, "BRAZO_SUP": 0.16, "ANTEBRAZO": 0.12,
           "MANO": 0.09, "MUSLO": 0.22, "PANTORRILLA": 0.15, "PIE": 0.10}
    def _base(name):
        return name.rsplit("_L", 1)[0].rsplit("_R", 1)[0]
    out = []
    for p in pts:
        t = float(((p - sh_mid) @ axis) / L2) if L2 > 1e-9 else 0.0
        inside = cv2.pointPolygonTest(poly, (float(p[0]), float(p[1])), False) >= 0
        if inside and -0.08 <= t <= 1.08:
            out.append("PECHO" if t < 0.40 else ("CINTURA" if t < 0.72 else "CADERA"))
        else:
            best = None; bs = 1e18
            for name, a, b in segs:
                d = _seg_dist(p, a, b) / (RAD[_base(name)] * S)
                if d < bs:
                    bs = d; best = name
            out.append(best)
    return out


def _areas(pts, tris):
    p = pts[tris]
    return 0.5 * np.abs((p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0]))


def label_mesh(pts, tris, joints, tri_ids=None, visible=None):
    """Devuelve filas por triángulo y por vértice con su sección."""
    pts = np.asarray(pts, float); tris = np.asarray(tris, int)
    cen = pts[tris].mean(axis=1)
    sec = section_labels(cen, joints)
    area = _areas(pts, tris)
    rows = []
    for i, t in enumerate(tris):
        rows.append({"triangle_id": (tri_ids[i] if tri_ids is not None else f"T{i+1:05d}"), "section_id": sec[i],
                     "section_label": SECTION_LABEL[sec[i]], "cx_px": round(float(cen[i, 0]), 3), "cy_px": round(float(cen[i, 1]), 3),
                     "area_px2": round(float(area[i]), 3), "front_in_frame": (bool(visible[i]) if visible is not None else "")})
    vsec = section_labels(pts, joints)
    vrows = [{"vertex_id": f"V{i+1:05d}", "section_id": vsec[i], "section_label": SECTION_LABEL[vsec[i]],
              "x_px": round(float(pts[i, 0]), 3), "y_px": round(float(pts[i, 1]), 3)} for i in range(len(pts))]
    return rows, vrows, sec, area, vsec


def _nodes_edges(pts, tris, tri_ids, vids, vsec, sec_tri, visible, world=None, depth=None):
    """Nodos = intersecciones (vértices) donde se juntan los triángulos, con su
    incidencia, vecinos, sección y ubicación; y aristas con sus triángulos."""
    pts = np.asarray(pts, float); tris = np.asarray(tris, int)
    nv = len(pts)
    vis = np.zeros(len(tris), bool) if visible is None else np.asarray(visible, bool)
    inc = {i: [] for i in range(nv)}
    edges = {}
    for k, t in enumerate(tris):
        for v in t:
            inc[int(v)].append(k)
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            key = (int(min(a, b)), int(max(a, b)))
            edges.setdefault(key, []).append(k)
    bvis = set()
    for key, ks in edges.items():
        if int(vis[ks].sum()) == 1:
            bvis.add(key[0]); bvis.add(key[1])
    node_rows, node_json = [], []
    for i in range(nv):
        kinc = inc[i]
        nbr = sorted({int(x) for k in kinc for x in tris[k] if int(x) != i})
        secs = sorted({sec_tri[k] for k in kinc})
        row = {"node_id": vids[i], "section_id": vsec[i], "sections_incident": ";".join(secs),
               "valence": len(nbr), "incident_triangles": ";".join(tri_ids[k] for k in kinc),
               "neighbors": ";".join(vids[x] for x in nbr),
               "x_px": round(float(pts[i, 0]), 3), "y_px": round(float(pts[i, 1]), 3)}
        if depth is not None:
            row["depth_camera"] = round(float(depth[i]), 6)
        if world is not None:
            row["world_x_m"] = round(float(world[i, 0]), 6)
            row["world_y_m"] = round(float(world[i, 1]), 6)
            row["world_z_m"] = round(float(world[i, 2]), 6)
        row["front_visible"] = bool(any(bool(vis[k]) for k in kinc))
        row["boundary_visible"] = bool(i in bvis)
        node_rows.append(row)
        j = {"id": vids[i], "section": vsec[i], "sections_incident": secs, "valence": len(nbr),
             "triangles": [tri_ids[k] for k in kinc], "neighbors": [vids[x] for x in nbr],
             "px": [round(float(pts[i, 0]), 3), round(float(pts[i, 1]), 3)],
             "front_visible": row["front_visible"], "boundary_visible": row["boundary_visible"]}
        if depth is not None:
            j["depth_camera"] = round(float(depth[i]), 6)
        if world is not None:
            j["world_xyz_m"] = [round(float(world[i, 0]), 6), round(float(world[i, 1]), 6), round(float(world[i, 2]), 6)]
        node_json.append(j)
    edge_rows = []
    for n, key in enumerate(sorted(edges.keys())):
        ks = edges[key]
        edge_rows.append({"edge_id": f"E{n+1:05d}", "node_a": vids[key[0]], "node_b": vids[key[1]],
                          "triangles": ";".join(tri_ids[k] for k in ks), "visible_triangles": int(vis[ks].sum()),
                          "section_id": sec_tri[ks[0]]})
    return node_rows, node_json, edge_rows


def _counts(rows, sec, area):
    out = {}
    for sid in SECTION_IDS:
        idx = [i for i, s in enumerate(sec) if s == sid]
        out[sid] = {"label": SECTION_LABEL[sid], "triangles": int(len(idx)), "area_px2": round(float(sum(area[i] for i in idx)), 3)}
    return out


def _write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8"); return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


def build(out_dir, observed_dirs=None, t3_npz=None, t3_joints=None, fresh=True):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    t3_npz = Path(t3_npz) if t3_npz else ANNOT / "angle_000/t3_triangle_projection.npz"
    t3_joints = Path(t3_joints) if t3_joints else ANNOT / "t3_manual_joints_000.json"
    z = np.load(t3_npz, allow_pickle=False)
    pts = np.stack([z["vertices_px"], z["vertices_py"]], axis=1).astype(float)
    tris = z["triangles"].astype(np.int32)
    tri_ids = z["triangle_ids"].tolist() if "triangle_ids" in z else None
    vis = (z["triangle_front_facing"] & z["triangle_in_frame"] & (z["triangle_area_px2"] > 0.25))
    jt = json.loads(t3_joints.read_text(encoding="utf-8"))
    mj = np.array(jt["joints_px"], float)
    trows, vrows, sec, area, vsec = label_mesh(pts, tris, mj, tri_ids, vis)
    _write_csv(out_dir / "secciones_t3_triangulos.csv", trows)
    _write_csv(out_dir / "secciones_t3_vertices.csv", vrows)
    vids_t = [str(x) for x in z["vertex_ids"].tolist()]
    tids_t = [str(x) for x in tri_ids] if tri_ids is not None else [f"T{k+1:05d}" for k in range(len(tris))]
    nrows, njson, erows = _nodes_edges(pts, tris, tids_t, vids_t, vsec, sec, vis,
                                       world=z["vertices_world_xyz"], depth=z["vertex_depth_camera"])
    _write_csv(out_dir / "nodos_t3.csv", nrows)
    _write_csv(out_dir / "aristas_t3.csv", erows)
    doc = {
        "schema": "trazo.registro_secciones_reticula/1", "version": "1", "created_at_utc": now(),
        "method": "Partición geométrica determinista con las 15 articulaciones: casco convexo hombros-caderas para el torso (bandas pecho/cintura/cadera por proyección en el eje) y segmento más cercano para cabeza, cuello, brazos y piernas. Sin IA.",
        "convention": "_L = izquierda de la imagen (igual que la app).",
        "sections": [{"id": s[0], "label": s[1], "rule": s[2]} for s in SECTIONS],
        "t3": {"npz": str(t3_npz.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(t3_npz),
               "joints": str(t3_joints.relative_to(ROOT)).replace("\\", "/"), "joints_sha256": sha(t3_joints),
               "frame": [900, 1200], "vertices": int(len(pts)), "triangles": int(len(tris)),
               "triangles_front_in_frame": int(vis.sum()), "counts": _counts(trows, sec, area),
               "files": {"triangles_csv": "secciones_t3_triangulos.csv", "vertices_csv": "secciones_t3_vertices.csv"},
               "nodes": {"count": int(len(nrows)), "csv": "nodos_t3.csv", "edges": int(len(erows)),
                         "edges_csv": "aristas_t3.csv", "has_world_xyz": True, "has_depth": True,
                         "data": njson}},
        "observed": {}, "uses_ai": False, "geometry_changed": False,
        "notes": "Etiquetado por triángulo y por vértice. Los nodos son las intersecciones (vértices) donde se juntan los triángulos: llevan sección, incidencia, vecinos, px y, en T3, world_xyz (metros de la malla) y profundidad de cámara. Las aristas van aparte. La etiqueta de un triángulo es la de su centroide; los bordes entre secciones son geométricos y pueden variar con la pose.",
    }
    for d in (observed_dirs if observed_dirs is not None else DEFAULT_OBS):
        d = Path(d)
        rp = d / "reticula_foto.npz"; cj = d / "COTEJO_RETICULA.json"
        if not (rp.exists() and cj.exists()):
            doc["observed"][d.name] = {"skipped": "sin retícula/cotejo en la carpeta"}; continue
        zz = np.load(rp, allow_pickle=False)
        op = zz["vertices_px"].astype(float); ot = zz["triangles"].astype(np.int32)
        cd = json.loads(cj.read_text(encoding="utf-8"))
        w = cd["observed"]["width"]; h = cd["observed"]["height"]
        jpath = Path(cd["inputs"]["joints"])
        jd = json.loads(jpath.read_text(encoding="utf-8"))
        oj = np.array(jd["joints"], float) * np.array([w, h], float)
        orows, ovrows, osec, oarea, ovsec = label_mesh(op, ot, oj, None, None)
        _write_csv(out_dir / f"secciones_observada_{d.name}_triangulos.csv", orows)
        _write_csv(out_dir / f"secciones_observada_{d.name}_vertices.csv", ovrows)
        ovids = [f"V{i+1:05d}" for i in range(len(op))]
        otids = [f"T{k+1:05d}" for k in range(len(ot))]
        onrows, onjson, oerows = _nodes_edges(op, ot, otids, ovids, ovsec, osec, None)
        _write_csv(out_dir / f"nodos_observada_{d.name}.csv", onrows)
        _write_csv(out_dir / f"aristas_observada_{d.name}.csv", oerows)
        doc["observed"][d.name] = {"dir": str(d.relative_to(ROOT)).replace("\\", "/"), "reticle_npz_sha256": sha(rp),
                                   "width": w, "height": h, "triangles": int(len(ot)), "vertices": int(len(op)),
                                   "counts": _counts(orows, osec, oarea),
                                   "files": {"triangles_csv": f"secciones_observada_{d.name}_triangulos.csv", "vertices_csv": f"secciones_observada_{d.name}_vertices.csv"},
                                   "nodes": {"count": int(len(onrows)), "csv": f"nodos_observada_{d.name}.csv",
                                             "edges": int(len(oerows)), "edges_csv": f"aristas_observada_{d.name}.csv",
                                             "has_world_xyz": False, "spatial_location": "px de la imagen observada (2D); sin 3D",
                                             "data": onjson}}
    (out_dir / "REGISTRO_SECCIONES_RETICULA.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("REGISTRO_SECCIONES_OK", json.dumps({"out": str(out_dir), "t3_triangles": int(len(tris)),
          "t3_counts": {k: v["triangles"] for k, v in doc["t3"]["counts"].items()},
          "t3_nodes": int(doc["t3"]["nodes"]["count"]),
          "observed": {k: (v.get("triangles") if "counts" in v else "skipped") for k, v in doc["observed"].items()}}, ensure_ascii=True))
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT))
    ap.add_argument("--observed", nargs="*", default=None)
    ap.add_argument("--t3-npz", default=None)
    ap.add_argument("--t3-joints", default=None)
    a = ap.parse_args()
    build(a.out_dir, a.observed, a.t3_npz, a.t3_joints)


if __name__ == "__main__":
    main()
