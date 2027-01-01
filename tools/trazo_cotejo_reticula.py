#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cotejo sin IA de la retícula 2D observada con los triángulos reales del T3.

Fuentes:
  - Observada: foto (alfa real o GrabCut clásico de OpenCV sembrado con el
    esqueleto manual de 15 puntos de la app) -> máscara -> retícula triangular
    (contorno + rejilla interior + articulaciones, Delaunay filtrada).
  - T3: anotaciones de la malla evaluada real del candidato (`angle_000`:
    13.380 vértices, 26.756 triángulos) proyectadas con la cámara de la órbita.
  - Alineación: similitud por segmento entre las 15 articulaciones T3 y el
    esqueleto manual (identidad exacta si coinciden, p.ej. render propio).
  - Correspondencias: vértices de contorno de la superficie T3 frontal ->
    punto más cercano del contorno observado (KD-tree), error por vértice.
  - Medida por triángulo T3: lados, ángulos, área, orientación, desplazamiento.
No usa Sapiens2/RTMW ni ningún modelo de IA. No modifica blends ni morphs.

Uso:
  python tools/trazo_cotejo_reticula.py --image <img> --joints <json> \
      --out-dir <dir> [--t3-angle 0] [--label texto]
"""
from __future__ import annotations
import argparse, csv, hashlib, json, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
ANNOT = ROOT / "docs/references/t3_triangle_annotations/actual_candidate"
JOINTS_T3 = ANNOT / "t3_manual_joints_000.json"
DEFAULT_OUT = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/cotejo_reticula_R1"

# Segmentos por los que se mezclan las similitudes (índices del esqueleto manual)
SEGMENTS = [
    ("head_top", 0, 2, "head"),      # cabeza-cuello
    ("head_chin", 0, 1, "head"),
    ("torso", 2, -1, "torso"),       # cuello -> centro de caderas (virtual)
    ("sh_line", 3, 4, "torso"),      # hombros
    ("hip_line", 9, 10, "torso"),    # caderas
    ("sh_side", 2, 3, "torso"), ("sh_side2", 2, 4, "torso"),
    ("hip_side", 2, 9, "torso"), ("hip_side2", 2, 10, "torso"),
    ("arm_ul", 3, 5, "arm_l"), ("arm_fr", 5, 7, "arm_l"),
    ("arm_ur", 4, 6, "arm_r"), ("arm_fr2", 6, 8, "arm_r"),
    ("leg_ul", 9, 11, "leg_l"), ("leg_ll", 11, 13, "leg_l"),
    ("leg_ur", 10, 12, "leg_r"), ("leg_lr", 12, 14, "leg_r"),
]


def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_image_rgb(path):
    from PIL import Image
    src = Image.open(path)
    rgba = src.convert("RGBA")
    rgb = rgba.convert("RGB")
    return rgb, np.array(rgba)[:, :, 3]


def resize_max(img_rgb, alpha, maxd=900):
    from PIL import Image
    import cv2
    W, H = img_rgb.size
    if max(W, H) <= maxd:
        return img_rgb, alpha
    sc = maxd / float(max(W, H))
    size = (max(1, int(W * sc)), max(1, int(H * sc)))
    return img_rgb.resize(size, Image.Resampling.LANCZOS), cv2.resize(alpha, size, interpolation=cv2.INTER_NEAREST)


def joints_image(path, w, h):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    if "joints_px" in d:
        j = np.array(d["joints_px"], float)
        j[:, 0] *= w / float(d.get("frame", [900, 1200])[0]); j[:, 1] *= h / float(d.get("frame", [900, 1200])[1])
    else:
        j = np.array(d["joints"], float) * np.array([w, h], float)
    return j


def build_mask(img_rgb, joints_px, alpha=None):
    """Máscara observada sin IA: alfa real o GrabCut clásico con semillas del esqueleto."""
    import cv2
    rgb = np.array(img_rgb)
    h, w = rgb.shape[:2]
    if alpha is not None:
        a = np.asarray(alpha)
        if a.shape[:2] != (h, w):
            a = cv2.resize(a, (w, h), interpolation=cv2.INTER_NEAREST)
        if a.size and int(a.min()) < 250 and int(a.max()) > 10:
            m = (a > 10).astype(np.uint8)
            if m.sum() > 0.002 * h * w:
                return m
    # reutiliza el sembrado y GrabCut del trabajador manual (mismo método)
    sys.path.insert(0, str(ROOT / "tools"))
    import trazo_trabajador_foto_manual as W
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return W.grip_mask(bgr, joints_px, h, w, None)


def mask_color(rgb, threshold=28.0):
    """Máscara por diferencia con el fondo en imágenes de fondo uniforme (render
    o estudio). Sin IA. No sustituye a GrabCut en fotos con fondo complejo."""
    import cv2
    arr = np.asarray(rgb).astype(float)
    h, w = arr.shape[:2]
    border = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]], axis=0)
    bg = np.median(border, axis=0)
    dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
    m = (dist > float(threshold)).astype(np.uint8)
    k = np.ones((3, 3), np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    # conservar el componente principal
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        m = (lab == big).astype(np.uint8)
    return m


def contour_points(mask):
    """Contorno observado completo: borde exterior + huecos (p. ej. el vano entre
    brazo y torso o entre las piernas cuando manos/pies los cierran)."""
    import cv2
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    if not cnts:
        return np.zeros((0, 2)), np.zeros((0, 2), np.uint8)
    c = max(cnts, key=cv2.contourArea)
    pts = np.concatenate([k.reshape(-1, 2) for k in cnts], axis=0).astype(float)
    return pts, c


def triangulate(mask, joints_px, step=14.0, grid=26.0):
    """Retícula 2D observada: contorno + rejilla interior + articulaciones, Delaunay."""
    import cv2
    from scipy.spatial import Delaunay
    h, w = mask.shape
    cp, c = contour_points(mask)
    if len(cp) < 3:
        raise RuntimeError("contorno_vacio")
    pts = list(cp[::max(1, int(step))])
    pts.append(cp[-1])
    ys, xs = np.mgrid[grid / 2: h - grid / 2: grid, grid / 2: w - grid / 2: grid]
    gy = ys.ravel(); gx = xs.ravel()
    sel = mask[gy.astype(int), gx.astype(int)] > 0
    for x, y in zip(gx[sel], gy[sel]):
        pts.append([float(x), float(y)])
    for p in joints_px:
        if 0 <= p[0] < w and 0 <= p[1] < h and mask[int(p[1]), int(p[0])]:
            pts.append([float(p[0]), float(p[1])])
    pts = np.array(pts, float)
    # deduplicar a 2 px
    keep = []
    for p in pts:
        if not keep or np.min(np.hypot(*(np.array(keep) - p).T)) > 2.0:
            keep.append(p)
    pts = np.array(keep, float)
    tri = Delaunay(pts).simplices.astype(np.int32)
    # filtrar: centro y lados dentro de la máscara
    cen = pts[tri].mean(axis=1)
    ci = np.clip(np.rint(cen).astype(int), [0, 0], [w - 1, h - 1])
    inside = mask[ci[:, 1], ci[:, 0]] > 0
    area = 0.5 * np.abs(cross2(pts[tri[:, 1]] - pts[tri[:, 0]], pts[tri[:, 2]] - pts[tri[:, 0]]))
    ok = inside & (area > 20.0)
    # comprobar puntos medios de aristas dentro
    mids = np.stack([(pts[tri[:, i]] + pts[tri[:, (i + 1) % 3]]) / 2 for i in range(3)], axis=1)
    for i in range(3):
        mi = np.clip(np.rint(mids[:, i]).astype(int), [0, 0], [w - 1, h - 1])
        ok &= mask[mi[:, 1], mi[:, 0]] > 0
    return pts, tri[ok], cp


def similarity(a, b, na, nb):
    """Similitud 2D que lleva na->nb y a->b (rotación+escala+traslación)."""
    va = b - a; vn = nb - na
    la = float(np.linalg.norm(va)); lb = float(np.linalg.norm(vn))
    if la < 1e-6 or lb < 1e-6:
        return np.array([[1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]]), 1.0, 0.0
    s = lb / la
    th = np.arctan2(vn[1], vn[0]) - np.arctan2(va[1], va[0])
    c, sn = np.cos(th), np.sin(th)
    R = np.array([[c, -sn], [sn, c]]) * s
    t = na - R @ a
    M = np.eye(3); M[:2, :2] = R; M[:2, 2] = t
    return M, s, float(np.degrees(th))


def anchor_points(j_pts, idx):
    if idx >= 0:
        return j_pts[idx]
    return j_pts[[9, 10]].mean(axis=0)


def segment_transforms(mj, pj):
    out = []
    for name, ia, ib, region in SEGMENTS:
        a = anchor_points(mj, ia); b = anchor_points(mj, ib)
        na = anchor_points(pj, ia); nb = anchor_points(pj, ib)
        M, s, th = similarity(a, b, na, nb)
        out.append({"name": name, "region": region, "a": a, "b": b, "M": M, "scale": s, "rot_deg": th})
    return out


def warp_vertices(pts, mj, segs, sigma=38.0):
    """Mezcla de similitudes por segmento (peso gaussiano por distancia al segmento)."""
    n = len(pts)
    d = np.zeros((len(segs), n), float)
    for k, sg in enumerate(segs):
        a = sg["a"][None, :]; b = sg["b"][None, :]
        ab = b - a; L2 = float(np.sum(ab * ab))
        if L2 < 1e-9:
            d[k] = np.linalg.norm(pts - a, axis=1)
        else:
            t = np.clip(((pts - a) @ ab.T) / L2, 0.0, 1.0)
            d[k] = np.linalg.norm(pts - (a + t * ab), axis=1)
    # solo los dos segmentos más cercanos
    order = np.argsort(d, axis=0)[:2]
    w = np.zeros_like(d)
    for r in range(2):
        idx = order[r]
        for k in range(len(segs)):
            sel = idx == k
            w[k, sel] = np.exp(-(d[k, sel] ** 2) / (2.0 * sigma * sigma))
    # fallback: si pesos nulos, usar distancia inversa de los dos más cercanos
    tot = w.sum(axis=0)
    w[:, tot < 1e-9] = 1.0
    w /= w.sum(axis=0, keepdims=True)
    out = np.zeros_like(pts)
    for k, sg in enumerate(segs):
        M = sg["M"]
        hom = np.concatenate([pts, np.ones((n, 1))], axis=1)
        out += (hom @ M.T)[:, :2] * w[k][:, None]
    return out


def region_of_triangle(cen, mj):
    # región por el segmento (no cabeza) más cercano en la imagen de modelo
    return None  # se calcula con segmentos en measure()


def cross2(a, b):
    """Producto cruz de vectores 2D (componente z)."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def raster_iou(mask, pts, tris, h, w):
    import cv2
    canvas = np.zeros((h, w), np.uint8)
    for t in tris:
        cv2.fillPoly(canvas, [np.rint(pts[t]).astype(np.int32)], 1)
    inter = np.logical_and(mask > 0, canvas > 0).sum()
    union = np.logical_or(mask > 0, canvas > 0).sum()
    return float(inter) / float(union) if union else 0.0, canvas


def run(image, joints_json, out_dir, t3_angle=0, label="", image_for_mask=None, mask_method="auto", max_dim=900):
    from PIL import Image, ImageDraw
    import cv2
    from scipy.spatial import cKDTree
    t0 = time.time()
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    img, alpha = load_image_rgb(image)
    img_s, alpha_s = resize_max(img, alpha, max_dim)
    w, h = img_s.size
    jp = joints_image(joints_json, w, h)
    if mask_method == "color":
        mask = mask_color(np.array(img_s))
    else:
        mask = build_mask(img_s, jp, alpha_s)
    pts_obs, tris_obs, contour = triangulate(mask, jp)

    ang_dir = ANNOT / f"angle_{t3_angle:03d}"
    z = np.load(ang_dir / "t3_triangle_projection.npz", allow_pickle=False)
    vids = [str(x) for x in z["vertex_ids"].tolist()] if "vertex_ids" in z else [f"TV{i:05d}" for i in range(len(z["vertices_px"]))]
    tids = [str(x) for x in z["triangle_ids"].tolist()] if "triangle_ids" in z else [f"TT{i:05d}" for i in range(len(z["triangles"]))]
    wxyz = z["vertices_world_xyz"].astype(float)
    vdepth = z["vertex_depth_camera"].astype(float)
    t3_px = np.stack([z["vertices_px"], z["vertices_py"]], axis=1).astype(float)
    tris = z["triangles"].astype(np.int32)
    front = z["triangle_front_facing"].astype(bool); inf = z["triangle_in_frame"].astype(bool)
    area2 = z["triangle_area_px2"].astype(float)
    keep = front & inf & (area2 > 0.25)
    # articulaciones T3 en el mismo encuadre 900x1200 (cámara órbita 0)
    tj = json.loads(JOINTS_T3.read_text(encoding="utf-8"))
    mj = np.array(tj["joints_px"], float)
    # llevamos las articulaciones T3 al encuadre de la imagen observada (si difiere)
    if (w, h) != tuple(tj["frame"]):
        mj = mj * np.array([w / float(tj["frame"][0]), h / float(tj["frame"][1])])
    # si la imagen observada es de distinto tamaño, los triángulos T3 se escalan igual
    sx = w / float(tj["frame"][0]); sy = h / float(tj["frame"][1])
    t3_px_s = t3_px * np.array([sx, sy])
    segs = segment_transforms(mj, jp)
    t3_w = warp_vertices(t3_px_s, mj, segs)
    # correspondencias de contorno: aristas con un solo triángulo frontal
    edges = {}
    for ti in np.nonzero(keep)[0]:
        tri = tris[ti]
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            key = (int(min(a, b)), int(max(a, b)))
            if key not in edges:
                edges[key] = [0, []]  # count, [triángulos, punto medido]
            edges[key][0] += 1
    bverts = set()
    for (a, b), (cnt, _) in edges.items():
        if cnt == 1:
            bverts.add(a); bverts.add(b)
    bverts = np.array(sorted(bverts), np.int32)
    # solo el borde EXTERIOR de la silueta T3: los pliegues internos (axila,
    # entrepierna) no tienen contorno observado que les corresponda.
    import cv2
    canvas_t3 = np.zeros((h, w), np.uint8)
    for ti in np.nonzero(keep)[0]:
        cv2.fillPoly(canvas_t3, [np.rint(t3_w[tris[ti]]).astype(np.int32)], 1)
    # solo el contorno EXTERIOR (fondo conectado al borde de la imagen): los
    # huecos internos (axila, manos-cadera, entrepierna) dependen de la
    # segmentación y se resuelven con el IoU, no con correspondencia de borde.
    bgm = (canvas_t3 == 0).astype(np.uint8)
    nlab, lab = cv2.connectedComponents(bgm, 4)
    labels_borde = set(lab[0].tolist()) | set(lab[-1].tolist()) | set(lab[:, 0].tolist()) | set(lab[:, -1].tolist())
    outside = np.zeros_like(bgm)
    for lb in labels_borde:
        if lb != 0:
            outside[lab == lb] = 1
    edge_t3 = canvas_t3 & cv2.dilate(outside, np.ones((3, 3), np.uint8))
    keep_b = []
    for v in bverts:
        x, y = t3_w[v]
        if 0 <= x < w and 0 <= y < h:
            xi, yi = int(round(x)), int(round(y))
            y0, y1 = max(0, yi - 1), min(h, yi + 2); x0, x1 = max(0, xi - 1), min(w, xi + 2)
            if edge_t3[y0:y1, x0:x1].any():
                keep_b.append(int(v))
    bverts = np.array(keep_b, np.int32)
    # KD-tree del contorno observado
    tree = cKDTree(contour)
    disp = np.full((len(t3_px_s), 2), np.nan)
    dist = np.full(len(t3_px_s), np.nan)
    inside_obs = mask > 0
    for i in bverts:
        x, y = t3_w[i]
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        d, k = tree.query([x, y])
        cpt = contour[k]
        disp[i] = cpt - t3_w[i]
        dist[i] = d
    # medir por triángulo T3 (solo los que contienen algún vértice de contorno evaluable)
    rows = []
    # distancia al segmento para región
    def nearest_region(p):
        best = None; bd = 1e18
        for sg in segs:
            if sg["name"].startswith(("head",)): cat = "head"
            elif sg["region"] == "torso": cat = "torso"
            elif sg["region"].startswith("arm"): cat = "arm"
            else: cat = "leg"
            a = sg["a"]; b = sg["b"]; ab = b - a; L2 = float(ab @ ab)
            tt = 0.0 if L2 < 1e-9 else float(np.clip((p - a) @ ab / L2, 0, 1))
            dd = float(np.linalg.norm(p - (a + tt * ab)))
            if dd < bd:
                bd = dd; best = cat
        return best
    # índice de triángulos por vértice
    vtris = {}
    for ti in np.nonzero(keep)[0]:
        for v in tris[ti]:
            vtris.setdefault(int(v), []).append(int(ti))
    # etiqueta de sección de la retícula (registro geométrico, sin IA)
    try:
        import trazo_secciones_reticula as SREG
        _keep_idx = np.nonzero(keep)[0]
        _cents = np.array([t3_px_s[tris[ti]].mean(axis=0) for ti in _keep_idx])
        _secs = SREG.section_labels(_cents, mj)
        sec_of = {int(ti): _secs[r] for r, ti in enumerate(_keep_idx)}
        vsec = SREG.section_labels(t3_px_s, mj)
    except Exception:
        sec_of = {}
        vsec = [""] * len(t3_px_s)
    tri_extra = {}
    for i in bverts:
        for ti in vtris.get(int(i), []):
            tri_extra.setdefault(ti, []).append(int(i))
    for ti in np.nonzero(keep)[0]:
        tri = tris[ti]
        p = t3_w[tri]  # ya alineado
        p0 = t3_px_s[tri]
        e = np.linalg.norm(p - np.roll(p, -1, axis=0), axis=1)
        e0 = np.linalg.norm(p0 - np.roll(p0, -1, axis=0), axis=1)
        a_new = 0.5 * abs(float(cross2(p[1] - p[0], p[2] - p[0])))
        a_old = 0.5 * abs(float(cross2(p0[1] - p0[0], p0[2] - p0[0])))
        ang_new = np.degrees(np.arccos(np.clip(np.sum((p - np.roll(p, -1, axis=0)) * (p - np.roll(p, 1, axis=0)), axis=1) /
                                              (np.maximum(e, 1e-9) * np.maximum(np.roll(e, 1), 1e-9)), -1, 1)))
        # la región se decide en el espacio del modelo (segmentos T3 originales)
        region = nearest_region(p0.mean(axis=0))
        vs = tri_extra.get(int(ti), [])
        dd = [dist[v] for v in vs if not np.isnan(dist[v])]
        rows.append({
            "triangle_id": tids[ti], "node_ids": ";".join([vids[tris[ti][0]], vids[tris[ti][1]], vids[tris[ti][2]]]), "region": region, "section": sec_of.get(int(ti), ""), "boundary": bool(vs),
            "displacement_px": round(float(np.mean(dd)), 4) if dd else "",
            "displacement_max_px": round(float(np.max(dd)), 4) if dd else "",
            "side0_px": round(float(e0[0]), 3), "side1_px": round(float(e[0]), 3),
            "area0_px2": round(a_old, 3), "area1_px2": round(a_new, 3),
            "area_ratio": round(a_new / a_old, 6) if a_old > 0 else "",
            "angle_deg_0": round(float(ang_new[0]), 4), "orientation_deg": round(float(np.degrees(np.arctan2(p[1, 1] - p[0, 1], p[1, 0] - p[0, 0]))), 4),
        })
    # resumen por región
    by_region = {}
    for r in rows:
        if not r["boundary"] or r["displacement_px"] == "":
            continue
        by_region.setdefault(r["region"], []).append(float(r["displacement_px"]))
    summary_regions = {}
    for k, v in sorted(by_region.items()):
        a = np.array(v, float)
        summary_regions[k] = {"triangles": int(len(a)), "mean_px": round(float(a.mean()), 4), "median_px": round(float(np.median(a)), 4),
                              "p95_px": round(float(np.percentile(a, 95)), 4), "max_px": round(float(a.max()), 4)}
    # resumen por sección del registro de retícula
    by_section = {}
    for r in rows:
        if not r["boundary"] or r["displacement_px"] == "":
            continue
        by_section.setdefault(r.get("section") or "", []).append(float(r["displacement_px"]))
    summary_sections = {}
    for k, v in sorted(by_section.items()):
        if not k:
            continue
        a = np.array(v, float)
        summary_sections[k] = {"triangles": int(len(a)), "mean_px": round(float(a.mean()), 4),
                               "median_px": round(float(np.median(a)), 4),
                               "p95_px": round(float(np.percentile(a, 95)), 4), "max_px": round(float(a.max()), 4)}
    # contorno: error por vértice
    ev = dist[~np.isnan(dist)]
    iou, canvas = raster_iou(mask, t3_w, tris[keep], h, w)
    # CSV de la retícula observada
    with (out_dir / "reticula_foto_vertices.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["vertex_id", "x_px", "y_px", "x_norm", "y_norm"])
        for i, p in enumerate(pts_obs):
            wr.writerow([f"V{i+1:05d}", round(float(p[0]), 3), round(float(p[1]), 3), round(float(p[0] / w), 6), round(float(p[1] / h), 6)])
    with (out_dir / "reticula_foto_triangulos.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["triangle_id", "v0", "v1", "v2", "area_px2", "perimeter_px", "cx_px", "cy_px"])
        for i, t in enumerate(tris_obs):
            p = pts_obs[t]
            ar = 0.5 * abs(float(cross2(p[1] - p[0], p[2] - p[0])))
            wr.writerow([f"T{i+1:05d}", f"V{t[0]+1:05d}", f"V{t[1]+1:05d}", f"V{t[2]+1:05d}", round(ar, 3), round(float(np.linalg.norm(p[1]-p[0])+np.linalg.norm(p[2]-p[1])+np.linalg.norm(p[0]-p[2])), 3), round(float(p[:,0].mean()), 3), round(float(p[:,1].mean()), 3)])
    np.savez_compressed(out_dir / "reticula_foto.npz", vertices_px=pts_obs.astype(np.float32), triangles=tris_obs.astype(np.int32), mask=mask.astype(np.uint8))
    # puntos de la retícula 2D y medida para la app (todos, normalizados 0..1)
    with (out_dir / "reticula_2d_app.txt").open("w", encoding="utf-8") as fa:
        fa.write("# trazo reticula 2d app v1\n")
        fa.write(f"PHOTO {image}\n")
        fa.write(f"SIZE {w} {h}\n")
        for p in pts_obs:
            fa.write(f"OBSV {p[0]/w:.6f} {p[1]/h:.6f}\n")
        for t in tris_obs:
            fa.write(f"OBST {int(t[0])} {int(t[1])} {int(t[2])}\n")
        for i in range(len(t3_w)):
            fa.write(f"T3V {t3_w[i,0]/w:.6f} {t3_w[i,1]/h:.6f}\n")
        for ti in np.nonzero(keep)[0]:
            t = tris[ti]
            fa.write(f"T3T {int(t[0])} {int(t[1])} {int(t[2])}\n")
        for i in range(len(t3_w)):
            if not np.isnan(dist[i]):
                fa.write(f"DISP {t3_w[i,0]/w:.6f} {t3_w[i,1]/h:.6f} {(t3_w[i,0]+disp[i,0])/w:.6f} {(t3_w[i,1]+disp[i,1])/h:.6f}\n")
    with (out_dir / "cotejo_triangulos_t3.csv").open("w", newline="", encoding="utf-8") as f:
        if rows:
            wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
    # medida por NODO (intersección de triángulos) enlazada a su ubicación espacial
    bset = set(int(v) for v in bverts)
    with (out_dir / "cotejo_vertices_t3.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["node_id", "section", "x_px", "y_px", "world_x_m", "world_y_m", "world_z_m", "depth_camera",
                     "boundary", "evaluable", "displacement_px", "dx_px", "dy_px", "target_x_px", "target_y_px"])
        for i in range(len(t3_px_s)):
            ev_i = not np.isnan(dist[i])
            row = [vids[i], vsec[i], round(float(t3_px_s[i, 0]), 3), round(float(t3_px_s[i, 1]), 3),
                   round(float(wxyz[i, 0]), 6), round(float(wxyz[i, 1]), 6), round(float(wxyz[i, 2]), 6),
                   round(float(vdepth[i]), 6), bool(i in bset), bool(ev_i)]
            if ev_i:
                row += [round(float(dist[i]), 4), round(float(disp[i, 0]), 4), round(float(disp[i, 1]), 4),
                        round(float(t3_w[i, 0] + disp[i, 0]), 3), round(float(t3_w[i, 1] + disp[i, 1]), 3)]
            else:
                row += ["", "", "", "", ""]
            wr.writerow(row)
    # overlay
    base = img_s.convert("RGBA"); ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for t in tris_obs:
        p = [tuple(map(float, pts_obs[i])) for i in t]
        d.line([p[0], p[1], p[2], p[0]], fill=(0, 200, 255, 70), width=1)
    for ti in np.nonzero(keep)[0]:
        p = [tuple(map(float, t3_w[i])) for i in tris[ti]]
        if all(0 <= q[0] < w and 0 <= q[1] < h for q in p):
            d.line([p[0], p[1], p[2], p[0]], fill=(255, 60, 200, 90), width=1)
    for i in bverts:
        if np.isnan(dist[i]):
            continue
        p = tuple(map(float, t3_w[i])); q = (p[0] + float(disp[i, 0]), p[1] + float(disp[i, 1]))
        d.line([p, q], fill=(255, 210, 0, 220), width=2)
    out = Image.alpha_composite(base, ov)
    out.convert("RGB").save(out_dir / "cotejo_reticula_overlay.png")
    # JSON
    doc = {"schema": "trazo.cotejo_reticula_t3/1", "generated_at_utc": now(), "label": label,
           "inputs": {"image": str(Path(image).resolve()), "image_sha256": sha(image), "joints": str(Path(joints_json).resolve()),
                      "t3_annotations": str((ang_dir / "t3_triangle_projection.npz").relative_to(ROOT)).replace("\\", "/"),
                      "t3_angle_deg": t3_angle},
           "observed": {"width": w, "height": h, "mask_pixels": int(mask.sum()), "reticle_vertices": int(len(pts_obs)),
                        "reticle_triangles": int(len(tris_obs)), "mask_method": ("color_fondo_uniforme" if mask_method == "color" else ("alpha" if (alpha is not None and int(alpha.min()) < 250) else "grabcut_clasico_esqueleto_manual"))},
           "t3": {"evaluated_vertices": int(len(t3_px)), "triangles_total": int(len(tris)), "triangles_front_in_frame": int(keep.sum()),
                  "boundary_vertices": int(len(bverts)), "evaluable_boundary_vertices": int(np.sum(~np.isnan(dist))),
                  "measured_vertices": {"count": int(len(t3_px_s)), "evaluable": int(np.sum(~np.isnan(dist))),
                                        "csv": "cotejo_vertices_t3.csv", "has_world_xyz": True, "has_depth": True}}, 
           "alignment": {"method": "similitud_por_segmento_mezcla_gaussiana", "sigma_px": 38.0,
                         "segments": [{"name": s["name"], "region": s["region"], "scale": round(s["scale"], 6), "rot_deg": round(s["rot_deg"], 4)} for s in segs]},
           "silhouette_iou_vs_t3_triangles": round(float(iou), 6),
           "boundary": {"evaluable": int(len(ev)), "mean_px": round(float(ev.mean()), 4) if len(ev) else None,
                        "median_px": round(float(np.median(ev)), 4) if len(ev) else None,
                        "p95_px": round(float(np.percentile(ev, 95)), 4) if len(ev) else None,
                        "max_px": round(float(ev.max()), 4) if len(ev) else None},
           "per_region": summary_regions, "per_section": summary_sections, "per_triangle": {"count": int(len(rows)), "csv": "cotejo_triangulos_t3.csv"},
           "files": {"overlay": "cotejo_reticula_overlay.png", "observed_vertices": "reticula_foto_vertices.csv",
                     "observed_triangles": "reticula_foto_triangulos.csv", "observed_npz": "reticula_foto.npz",
                     "t3_triangles_csv": "cotejo_triangulos_t3.csv", "measured_vertices_csv": "cotejo_vertices_t3.csv",
                     "app_points": "reticula_2d_app.txt"},
           "geometry_changed": False, "applied_to_model": False, "uses_ai": False,
           "limits": "Mide el contorno exterior; la medida por nodo queda enlazada a node_id, sección, px y world_xyz. No resuelve todavía dosis de morphs. La alineación por similitud de segmentos es una hipótesis 2D para la pose.",
           "elapsed_s": round(time.time() - t0, 2)}
    (out_dir / "COTEJO_RETICULA.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print("COTEJO_RETICULA_OK", json.dumps({"iou": doc["silhouette_iou_vs_t3_triangles"], "boundary_median_px": doc["boundary"]["median_px"],
          "evaluable": doc["boundary"]["evaluable"], "regions": {k: v["median_px"] for k, v in summary_regions.items()},
          "out": str(out_dir)}, ensure_ascii=True))
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--joints", required=True)
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT))
    ap.add_argument("--t3-angle", type=int, default=0)
    ap.add_argument("--label", default="")
    ap.add_argument("--mask-method", choices=["auto", "color"], default="auto")
    ap.add_argument("--max-dim", type=int, default=900)
    a = ap.parse_args()
    run(a.image, a.joints, a.out_dir, a.t3_angle, a.label, mask_method=a.mask_method, max_dim=a.max_dim)


if __name__ == "__main__":
    main()
