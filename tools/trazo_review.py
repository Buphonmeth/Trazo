#!/usr/bin/env python3
"""TrazoReview — revisión local unificada de referencias, encaje y R7.

Genera un HTML autocontenido (imágenes embebidas en base64) con el registro
maestro de medidas, auditoría de herramientas, informes TrazoFit y TrazoMarks v0.2.
Es solo lectura sobre los datos existentes; no modifica malla ni puertas.
Uso: python tools/trazo_review.py [--out docs/review/index.html]
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "docs/review/index.html"


def esc(x):
    return html.escape(str(x)) if x is not None else "—"


def img(path: Path, alt: str, maxh: str = "520px") -> str:
    if not path.exists():
        return f'<p class="missing">Imagen no encontrada: {esc(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)}</p>'
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f'<figure><img src="data:{mime};base64,{b64}" alt="{esc(alt)}" style="max-height:{maxh};max-width:100%"><figcaption>{esc(alt)}</figcaption></figure>'


def table(headers, rows) -> str:
    h = "".join(f"<th>{esc(x)}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{x if isinstance(x, str) and x.startswith('<') else esc(x)}</td>" for x in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>"


def card(label, value, cls=""):
    return f'<div class="card {cls}"><span>{esc(label)}</span><strong>{esc(value)}</strong></div>'


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def fit_section(fit_reports: list[Path]) -> str:
    out = []
    for p in fit_reports:
        d = load(p); view = d.get("view", p.stem)
        if not d:
            continue
        sil = d.get("silhouette", {}); conf = d.get("conformance_2d", {}); land = d.get("landmarks", {}).get("alignment", {})
        out.append(f'<article class="fit"><h3>{esc(view)} <small>{esc(p.relative_to(ROOT))}</small></h3>')
        out.append('<div class="cards">' + card("IoU", sil.get("iou"), "good" if sil.get("passed_iou") else "bad") +
                   card("Borde p95 px", sil.get("boundary_error_px_p95"), "good" if sil.get("passed_boundary_p95") else "bad") +
                   card("Landmarks inliers", f"{land.get('inliers','—')}/{land.get('valid_pairs','—')} · {land.get('quality','—')}") +
                   card("Error landmarks p95 px", (land.get("error") or {}).get("p95_px")) +
                   card("Estado diagnóstico", conf.get("status"), "warn") + "</div>")
        grp = land.get("groups") or {}
        rows = [[g, s.get("n"), s.get("median_px"), s.get("p95_px"), s.get("max_px")] for g, s in grp.items()]
        if rows:
            out.append("<h4>Error por grupo corporal (px de referencia, tras similarity RANSAC)</h4>" + table(["Grupo", "n", "mediana", "p95", "máx"], rows))
        out.append(f'<p class="note">Regiones: <b>{esc(d.get("regions", {}).get("status"))}</b> · Profundidad relativa: <b>{esc(d.get("relative_depth", {}).get("status"))}</b>. ' +
                   'Silueta con ropa/pose; no es 3D ni valida R1–R6/R7. <code>measurement_fit</code> sigue false.</p>')
        imgs = []
        base = p.parent
        for title, fn in [("TrazoFit: overlay de silueta", f"{view}_silhouette_overlay.png"), ("TrazoFit: landmarks alineados (verde ref / cian modelo)", f"{view}_landmarks_overlay.png")]:
            q = base / fn
            if q.exists(): imgs.append(img(q, title, "500px"))
        out.append('<div class="gallery">' + "".join(imgs) + "</div></article>")
    return "".join(out) or '<p class="missing">Sin informes TrazoFit.</p>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--fit-report", action="append", help="ruta de fit_report JSON; por defecto se descubren en build/trazo_fit/*/*_fit_report.json")
    ap.add_argument("--marks", default=str(ROOT / "docs/references/t2_mark_audit_v2.json"))
    ap.add_argument("--audit", default=str(ROOT / "docs/references/LOCAL_IMAGE_TOOLS_AUDIT.json"))
    ap.add_argument("--registry", default=str(ROOT / "docs/references/REFERENCE_MEASUREMENTS_MASTER.json"))
    args = ap.parse_args()
    outp = Path(args.out); outp = outp if outp.is_absolute() else ROOT / outp
    fits = [Path(x) if Path(x).is_absolute() else ROOT / x for x in (args.fit_report or [])]
    if not fits:
        fits = sorted((ROOT / "docs/references/trazo_fit_hull_front").glob("*_fit_report.json")) + sorted((ROOT / "docs/references/trazo_fit_selftest_front").glob("*_fit_report.json"))
        if not fits:
            fits = sorted((ROOT / "build/trazo_fit").glob("*/*_fit_report.json"))
    marks = load(Path(args.marks) if Path(args.marks).is_absolute() else ROOT / args.marks)
    audit = load(Path(args.audit) if Path(args.audit).is_absolute() else ROOT / args.audit)
    reg = load(Path(args.registry) if Path(args.registry).is_absolute() else ROOT / args.registry)
    intake_reg = load(ROOT / "docs/references/local_intake/INTAKE_REGISTRY.json")
    intake_profile = load(ROOT / "docs/references/local_intake/CALIBRATION_PROFILE.json")
    ref_db = load(ROOT / "docs/references/reference_database/REFERENCE_DB.json")
    wire_db = load(ROOT / "docs/references/wireframe/WIREFRAME_MEASUREMENTS.json")
    dense_db = load(ROOT / "docs/references/wireframe_dense/WIREFRAME_DENSE_MEASUREMENTS.json")
    mesh_db = load(ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json")
    consensus_db = load(ROOT / "docs/references/consensus/CONSENSUS_MEASUREMENTS.json")
    fit_db = load(ROOT / "docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json")
    cal_db = load(ROOT / "docs/references/synthetic_calibration/SYNTHETIC_CALIBRATION_REGISTRY.json")

    css = """
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#0d1117;color:#d7dee8;line-height:1.45}header{background:#101a28;border-bottom:1px solid #26364c;padding:24px 32px}h1{margin:0 0 8px;font-size:28px}h2{margin-top:30px;border-bottom:1px solid #2b3b50;padding-bottom:6px;color:#9dd8ff}h3{margin-bottom:8px}main{padding:20px 32px 48px;max-width:1500px;margin:auto}a{color:#8fd0ff}nav a{margin-right:16px}code{background:#192434;padding:1px 5px;border-radius:4px;font-size:.9em}.cards{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0}.card{background:#182332;border:1px solid #2a3e55;border-radius:9px;padding:10px 14px;min-width:170px}.card span{display:block;color:#9ab0c8;font-size:12px}.card strong{font-size:18px}.card.good strong{color:#73d69a}.card.bad strong{color:#ff8b84}.card.warn strong{color:#f5c86b}table{border-collapse:collapse;margin:12px 0;width:100%;font-size:13px}th,td{border:1px solid #31465f;padding:6px 8px;text-align:right}th:first-child,td:first-child{text-align:left}th{background:#172536}.gallery{display:flex;flex-wrap:wrap;gap:16px}figure{margin:5px 0;background:#101820;padding:8px;border:1px solid #2a3e55;border-radius:8px}figcaption{font-size:12px;color:#a8bfd6;padding-top:6px;max-width:620px}.missing,.note{color:#f2c16b}.fit{border:1px solid #2b4159;border-radius:10px;padding:14px 18px;margin:15px 0;background:#111b28}small{color:#8fa6bd;font-weight:400}.pill{background:#21354d;border:1px solid #365772;border-radius:20px;padding:4px 12px;display:inline-block;margin:4px 4px 4px 0}
"""
    wire_entries = wire_db.get("entries", [])
    wire_rows = []
    for e in wire_entries:
        x = e.get("reference_extra", {})
        wire_rows.append([x.get("source_name") or x.get("reference_id"), x.get("panel_index"), e.get("valid_landmarks"), e.get("valid_segments"), (e.get("silhouette_summary") or {}).get("valid_rows"), (e.get("reference_scale") or {}).get("source"), f'<a href="../references/wireframe/{esc(Path(e.get("overlay", "")).name)}">overlay</a>'])
    wire_table = table(["Referencia", "Panel", "Landmarks válidos", "Segmentos válidos", "Bandas válidas", "Escala", "Overlay"], wire_rows)
    wire_gallery = ""
    for rid_pick in ["referencia_azul_vestido_e79bff80c5_panel_1", "referencia_giro_3vistas_8bf6850033_panel_1", "referencia_reticula_tresvistas_gemini_585025_ef9a5be818_panel_2"]:
        q = ROOT / "docs/references/wireframe" / (rid_pick + ".png")
        if q.exists(): wire_gallery += img(q, "TrazoWire: " + rid_pick, "420px")
    dense_entries = dense_db.get("entries", [])
    dense_rows = []
    for e in dense_entries:
        x = e.get("reference_extra", {})
        dense_rows.append([x.get("source_name") or x.get("reference_id"), x.get("panel_index"), e.get("grid_points"), e.get("run_count"), e.get("longitudinal_edges"), e.get("contour_count"), e.get("contour_points"), f'<a href="../references/wireframe_dense/{esc(Path(e.get("overlay", "")).name)}">overlay</a>'])
    dense_table = table(["Referencia", "Panel", "Puntos grid", "Tramos/filas", "Aristas long.", "Contornos", "Puntos contorno", "Overlay"], dense_rows)
    dense_pick = ["referencia_azul_vestido_e79bff80c5_panel_1", "referencia_giro_3vistas_8bf6850033_panel_1"]
    dense_gallery = ""
    for rp in dense_pick:
        q = ROOT / "docs/references/wireframe_dense" / (rp + ".png")
        if q.exists(): dense_gallery += img(q, "TrazoWireDense: " + rp, "460px")
    mesh_entries = mesh_db.get("entries", [])
    mesh_rows = []
    for e in mesh_entries:
        x = e.get("reference_extra", {})
        jn = Path(e.get("json", "")).name
        ann = jn[:-5] + "_vertex_annotations.csv" if jn.endswith(".json") else ""
        ann_link = f'<a href="../references/wireframe_mesh/{esc(ann)}">CSV</a>' if ann and (ROOT / "docs/references/wireframe_mesh" / ann).exists() else "—"
        mesh_rows.append([x.get("source_name") or x.get("reference_id"), x.get("panel_index"), e.get("vertices"), e.get("triangles"), e.get("edges"), e.get("boundary_edges"), e.get("nonmanifold_edges"), e.get("components"), "sí" if all((e.get("checks") or {}).values()) else "NO", ann_link, "sí" if (e.get("annotation_validation") or {}).get("valid") else "NO"])
    mesh_table = table(["Referencia", "Panel", "Vértices", "Triángulos", "Aristas", "Borde", "No-manifold", "Componentes", "Checks", "Anotaciones", "Anno. válida"], mesh_rows)
    mesh_pick = ["referencia_azul_vestido_e79bff80c5_panel_1", "referencia_giro_3vistas_8bf6850033_panel_1"]
    mesh_gallery = ""
    for rp in mesh_pick:
        q = ROOT / "docs/references/wireframe_mesh" / (rp + ".png")
        if q.exists(): mesh_gallery += img(q, "TrazoWireMesh: " + rp, "460px")
    cons_rows = []
    for e in consensus_db.get("panels", []):
        x = e.get("reference_extra", {}); ma = e.get("mask_agreement", {}); sc = e.get("structural_checks", {}); w = e.get("estimator_weights", {})
        cons_rows.append([x.get("source_name") or e.get("reference_id"), x.get("panel_index"), e.get("chosen_candidate"), w.get("raw_corrected"), w.get("chosen"), ma.get("mean_abs_raw_vs_chosen_px"), ma.get("mean_spread_after_cal_px"), ma.get("rows_flagged_spread_gt_threshold"), sc.get("dense_vs_chosen_outer_max_abs_px"), "PASS" if sc.get("topology_checks_pass") and sc.get("annotations_valid") else "NO"])
    cons_table = table(["Referencia", "Panel", "Elegido", "Peso crudo corr.", "Peso elegido", "|crudo−elegido| media px", "Spread corr. medio px", "Filas a revisar", "Densa vs elegida máx. px", "Topo/anot PASS"], cons_rows)
    cons_acc = consensus_db.get("accuracy", {}); cons_sel = cons_acc.get("selected_improvement_LOO", {}); cons_base = cons_acc.get("baseline_synthetic", {})
    s = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>TrazoReview — revisión local</title><style>{css}</style></head><body>
<header><h1>TrazoReview — revisión local de la base</h1><p>Generado por <code>tools/trazo_review.py</code>. Todas las imágenes están embebidas: el archivo se puede abrir sin red.</p>
<p><span class="pill">BASE_ANATOMICA</span><span class="pill">measurement_fit = false</span><span class="pill">R7: 0 aplicadas a la malla</span><span class="pill">T8 bloqueado</span></p>
<nav><a href="#estado">Estado</a><a href="#referencias">Referencias</a><a href="#admisiones">Admisiones locales</a><a href="#wireframe">Wireframe</a><a href="#malla-densa">Malla densa</a><a href="#malla-topologica">Malla topológica</a><a href="#consenso">Consenso</a><a href="#ajuste-geometrico">Ajuste geométrico</a><a href="#calibracion-sintetica">Calibración sintética</a><a href="#trazofit">TrazoFit</a><a href="#r7">R7</a><a href="#herramientas">Herramientas</a></nav></header><main>
<section id="estado"><h2>1. Estado de puertas</h2><p>Esta revisión <b>no valida la base ni desbloquea la app</b>. El registro de medidas está completo como datos, pero corregir la malla y validar R1–R6/R7 sigue pendiente.</p>
{table(["Puerta", "Estado"], [["measurement_fit", "false"], ["R7 aplicado a la malla", "0 (inventario 368 233 px)"], ["Base aprobada", "No"], ["T8", "Bloqueado"]])}</section>
<section id="referencias"><h2>2. Referencias y medidas auditadas</h2><p><b>{len(reg.get('groups', []))}</b> grupos, <b>{sum(len(g.get('measurement_files', [])) for g in reg.get('groups', []))}</b> archivos de medidas, <b>{sum(1 for v in reg.get('checks', {}).values() if v)}/{len(reg.get('checks', {}))}</b> chequeos true. La retícula Gemini es ilustrativa, no malla 3D calibrada.</p>
{table(["Grupo", "Medidas"], [[g.get('title'), f"{len(g.get('measurement_files', []))} archivos; {esc(', '.join(g.get('expected_min_counts', {}).keys()))}"] for g in reg.get('groups', [])])}
<div class="gallery">{img(ROOT / 'docs/media/3d/reticula_gemini/overlay_nativo_tres_paneles.png', 'Retícula tres vistas: overlay nativo', '430px')}{img(ROOT / 'docs/media/3d/rig_ref_gemini/key_096_frontal.png', 'Video wireframe Gemini: frame 96 frontal', '430px')}{img(ROOT / 'docs/media/3d/raphael_ref_video/frame_000.png', 'Video Raphael: triptych inicial frente/perfil/espalda', '430px')}</div></section>
<section id="admisiones"><h2>2b. Referencias admitidas localmente</h2><p><b>Base de referencias:</b> {ref_db.get("admitted",0)}/{ref_db.get("image_files_total",0)} imágenes · <a href="../references/reference_database/REFERENCE_DB.json">REFERENCE_DB.json</a> · <a href="../references/reference_database/REFERENCE_DB.sqlite">REFERENCE_DB.sqlite</a> · generada por un solo botón en Inicio.</p><p>Imágenes locales procesadas dentro de la app con <b>IA local ONNX en CPU</b> y guardadas con hash, máscara y medidas. <b>Sin Internet.</b> Calibración local: <b>{esc(intake_profile.get("processed_images", 0))}</b> imágenes procesadas; candidato preferido <b>{esc(intake_profile.get("preferred_candidate", "—"))}</b>. Se conserva la máscara cruda y también la elegida. Esto no reentrena los pesos de la red ni sustituye la validación R1–R6/R7.</p>
{table(["ID / fuente", "Fecha", "Paneles", "Layout", "Medida por panel", "Registro"], [[r.get('id'), r.get('created_at'), r.get('panel_count'), r.get('layout_used'), '<br>'.join(f"{p.get('label')}: {esc(p.get('adaptive',{}).get('chosen_candidate','raw'))} · fg {p.get('measure',{}).get('foreground_px')} · bbox {p.get('measure',{}).get('bbox')}" for p in r.get('panels',[])), f"<a href='../references/local_intake/{esc(r.get('id',''))}/measurements.json'>measurements.json</a> · red usada: {esc(r.get('network_used'))}"] for r in intake_reg.get('records', [])])}
<p class="note">Registro: <code>docs/references/local_intake/INTAKE_REGISTRY.json</code>; perfil: <code>docs/references/local_intake/CALIBRATION_PROFILE.json</code>. Cada entrada guarda original intacto, SHA-256, máscara completa, máscaras cruda/elegida por panel, candidatos evaluados y JSON consolidado. La adaptación usa heurística local de borde/área; con corrección del usuario usa Dice.</p></section>
<section id="wireframe"><h2>3. TrazoWire — wireframe 2D de medición estandarizada</h2><p>Plan canónico <b>v{esc(wire_db.get('plan_version'))}</b> · SHA-256 <code>{esc((wire_db.get('plan_sha256') or '')[:16])}…</code> · <b>{wire_db.get('valid_panels',0)}/{wire_db.get('panel_count',0)} paneles</b> con wireframe. Mismos landmarks RTMW, mismos 12 segmentos, 5 estaciones y 21 bandas para todas las fotos; inválidos=null, no se rellenan. <b>Es 2D: no es mesh 3D ni valida R1–R6/R7.</b></p>{wire_table}<div class="gallery">{wire_gallery}</div><p class="note">Plan: <a href="../references/WIREFRAME_MEASUREMENT_PLAN.json">WIREFRAME_MEASUREMENT_PLAN.json</a> · Medidas: <a href="../references/wireframe/WIREFRAME_MEASUREMENTS.json">WIREFRAME_MEASUREMENTS.json</a>. Escala de referencia fija: hombros→caderas→bbox/3; se registra fuente. Normalizaciones no son milímetros ni volumen.</p></section>
<section id="malla-densa"><h2>3b. TrazoWireDense — malla densa que sigue contornos y curvas</h2><p>Plan <b>v{esc(dense_db.get('plan_version'))}</b> · SHA <code>{esc((dense_db.get('plan_sha256') or '')[:16])}…</code> · <b>{dense_db.get('valid_panels',0)}/{dense_db.get('panel_count',0)} paneles</b> · <b>{dense_db.get('total_grid_points',0)}</b> puntos de grid · <b>{dense_db.get('total_longitudinal_edges',0)}</b> aristas longitudinales · <b>{dense_db.get('total_contour_points',0)}</b> puntos de contorno · <b>{dense_db.get('total_runs',0)}</b> tramos-fila. Todos los vértices del grid se calculan entre borde izquierdo y derecho reales de la máscara; contornos remuestreados cada 2 px. <b>Es una malla 2D de silueta: sigue ropa/pelo/pose, no anatomía interna; no es 3D ni validación R1–R6/R7.</b></p>{dense_table}<div class="gallery">{dense_gallery}</div><p class="note">Plan: <a href="../references/WIREFRAME_DENSE_PLAN.json">WIREFRAME_DENSE_PLAN.json</a> · Agregado: <a href="../references/wireframe_dense/WIREFRAME_DENSE_MEASUREMENTS.json">WIREFRAME_DENSE_MEASUREMENTS.json</a>. Cada panel tiene NPZ con grid_xy, u, filas, tramos, anchos, aristas, contornos y offsets; JSON resumen + PNG.</p></section>
<section id="malla-topologica"><h2>3c. TrazoWireMesh v3 — malla topológica triangulada</h2><p>Plan <b>v{esc(mesh_db.get('plan_version'))}</b> · SHA <code>{esc((mesh_db.get('plan_sha256') or '')[:16])}…</code> · <b>{mesh_db.get('valid_panels',0)}/{mesh_db.get('panel_count',0)} paneles</b> · <b>{mesh_db.get('total_vertices',0)}</b> vértices · <b>{mesh_db.get('total_triangles',0)}</b> triángulos · <b>{mesh_db.get('total_edges',0)}</b> aristas · <b>{mesh_db.get('total_boundary_edges',0)}</b> aristas de borde · checks topológicos: <b>{'PASS' if mesh_db.get('topology_checks_all_pass') else 'FAIL'}</b>.</p><p>Vértices de todos los contornos (cada 2 px), grid denso v2, landmarks RTMW válidos y eje medial; triangulación Delaunay local con rechazo de caras fuera de la máscara o de aristas largas. Guarda <code>vertices_xy, triangles, edges, boundary_edges, vertex_valence, triangle_components</code> en NPZ por panel. <b>Es una triangulación 2D de la silueta observada (ropa/pelo/pose); no es anatomía interna ni una malla 3D; no valida R1–R6/R7.</b></p>{mesh_table}<div class="gallery">{mesh_gallery}</div><p class="note">Plan: <a href="../references/WIREFRAME_MESH_PLAN.json">WIREFRAME_MESH_PLAN.json</a> · Agregado: <a href="../references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json">WIREFRAME_MESH_MEASUREMENTS.json</a>. Es la capa de wireframe topológico; v2 queda como tabla densa de anchos y v1 como landmarks. <b>Anotaciones v3.1:</b> cada vértice tiene ID estable <code>V00001…</code> por panel; el CSV por panel contiene coordenadas px/normalizadas, fuente, componente, valencia, borde, aristas/triángulos incidentes y vecinos. IDs de aristas <code>E…</code> y triángulos <code>T…</code> corresponden al NPZ y se validan contra él.</p></section>
<section id="consenso"><h2>3e. Consenso cruzado y pruebas de mejora (verdad sintética)</h2><p>Baseline BiRefNet: MAE <b>{esc(cons_base.get('mae_px'))} px</b>, exactitud de anchura <b>{esc(cons_base.get('accuracy_pct'))} %</b>. Mejor método aceptado: <b>{esc(cons_sel.get('id'))}</b> → MAE <b>{esc(cons_sel.get('mae_px'))} px</b>, exactitud <b>{esc(cons_sel.get('accuracy_pct'))} %</b> (LOO contra alfa del phantom, 24×401 filas). <b>No es 100 % ni es una garantía en fotos reales.</b> El consenso de 16 paneles combina cruda corregida y elegida con pesos de error sintético; <b>{esc((consensus_db.get('summary') or {}).get('rows_flagged_spread_gt_threshold'))}</b> filas quedan marcadas para revisar por discrepancia. La densa coincide con la elegida (integridad); topología/anotaciones PASS; ninguna capa derivada cuenta como estimador independiente.</p>{cons_table}<p class="note">Experimentos: <a href="../references/consensus/EXPERIMENTS.json">EXPERIMENTS.json</a> (13 variantes; solo height_bias_LOO aceptada) · <a href="../references/consensus/CONSENSUS_MEASUREMENTS.json">CONSENSUS_MEASUREMENTS.json</a> · <a href="../references/consensus/HEIGHT_BIAS_PROFILE.json">HEIGHT_BIAS_PROFILE.json</a>. El consenso es un resultado provisional con incertidumbre; no sustituye la fuente canónica ni valida R1–R6/R7.</p></section>
<section id="ajuste-geometrico"><h2>3f. Ajuste geométrico iterativo del hull (video frame0)</h2><p><b>{esc(fit_db.get('status','SIN_AJUSTE'))}</b> · frente IoU {esc(((fit_db.get('baseline') or {}).get('compare') or {}).get('front', {}).get('iou'))} → {esc(((fit_db.get('final') or {}).get('compare') or {}).get('front', {}).get('iou'))} · perfil {esc(((fit_db.get('baseline') or {}).get('compare') or {}).get('side', {}).get('iou'))} → {esc(((fit_db.get('final') or {}).get('compare') or {}).get('side', {}).get('iou'))} · espalda holdout {esc(((fit_db.get('baseline') or {}).get('compare') or {}).get('back', {}).get('iou'))} → {esc(((fit_db.get('final') or {}).get('compare') or {}).get('back', {}).get('iou'))} · MAE anchura frente+perfil {esc((fit_db.get('baseline') or {}).get('width_metrics',{}).get('front',{}).get('mae_px'))}/{esc((fit_db.get('baseline') or {}).get('width_metrics',{}).get('side',{}).get('mae_px'))} → {esc((fit_db.get('final') or {}).get('width_metrics',{}).get('front',{}).get('mae_px'))}/{esc((fit_db.get('final') or {}).get('width_metrics',{}).get('side',{}).get('mae_px'))} px · reducción {esc((fit_db.get('final') or {}).get('relative_reduction_pct'))} %.</p><p>La reducción de anchura no compensa la pérdida de IoU: por la regla previa el candidato queda <b>RECHAZADO y no se promueve</b>. El hull original sigue siendo la referencia geométrica. Es una aproximación de silueta vestida, no base anatómica/R1–R6/R7. <a href="../references/geometry_fit/GEOMETRY_FIT_REGISTRY.json">Registro del ajuste</a>.</p></section>
<section id="calibracion-sintetica"><h2>3d. Calibración sintética con phantom 3D — 24 vistas</h2><p>Phantom 3D local T3 (NO base aprobada) renderizado en 24 vistas ortográficas; verdad = alpha del render, medida = TrazoMeasure local. <b>IoU medio {cal_db.get('aggregate',{}).get('iou',{}).get('mean')}</b> (mín. {cal_db.get('aggregate',{}).get('iou',{}).get('min')}) · borde p95 medio {cal_db.get('aggregate',{}).get('boundary_p95_px',{}).get('mean')} px · MAE anchura {cal_db.get('aggregate',{}).get('width_mae_px',{}).get('mean')} px · sesgo {cal_db.get('aggregate',{}).get('width_bias_px',{}).get('min')} a {cal_db.get('aggregate',{}).get('width_bias_px',{}).get('max')} px. Inferencia elíptica multi-vista: frontal error mediano {cal_db.get('ellipse_inference',{}).get('front_error',{}).get('median_abs_px')} px; sagital {cal_db.get('ellipse_inference',{}).get('sagittal_error',{}).get('median_abs_px')} px → la profundidad no es fiable. <b>Calibra el medidor de silueta/anchura en condiciones controladas; no valida R1–R6/R7.</b></p><p><a href="../references/synthetic_calibration/SYNTHETIC_CALIBRATION_REGISTRY.json">Registro de calibración</a> · <a href="../references/synthetic_calibration/view_metrics.csv">métricas por vista</a> · <a href="../references/synthetic_calibration/ellipse_inference.csv">inferencia multi-vista</a> · <a href="../references/synthetic_calibration/CALIBRATION_REPORT.md">informe</a></p></section>
<section id="trazofit"><h2>3. TrazoFit — encaje diagnóstico</h2><p>Silueta nativa + landmarks RTMW + alineación similarity RANSAC. Regiones SAM2 y profundidad relativa son opcionales y se muestran como pendientes si no hay datos. <b>No sustituye la puerta R1–R6/R7.</b></p>{fit_section(fits)}</section>
<section id="r7"><h2>4. TrazoMarks v0.2 — R7 por componentes y bandas</h2>
<div class="cards">{card("Cobertura global", f"{marks.get('coverage_percent','—')} %", 'warn')}{card("Presentes / total", f"{marks.get('present_px','—')} / {marks.get('foreground_px','—')}")}{card("Faltantes", marks.get('missing_px','—'), 'bad')}{card("Estado", marks.get('status','—'), 'warn')}</div>
<p><b>Decisión:</b> {esc(marks.get('decision'))}. La capa tiene {len(marks.get('components', []))} componente(s) conectado(s), {len(marks.get('bands', []))} bandas y {len(marks.get('missing_clusters', []))} cúmulos de faltantes.</p>
<p>Semántica de grupos: {esc((marks.get('semantic_groups') or {}).get('status'))}; UV: {esc((marks.get('uv_atlas') or {}).get('status'))}; base real: {esc(marks.get('base3d_coverage_percent', 'sin medir'))} %. <b>R7 no se declara aplicado.</b></p>
{table(["Banda", "Filas", "Foreground", "Presente", "Faltante", "Cobertura %"], [[b.get('index'), f"{b.get('y0')}–{b.get('y1')}", b.get('foreground_px'), b.get('present_px'), b.get('missing_px'), b.get('coverage_percent')] for b in sorted(marks.get('bands', []), key=lambda b: (b.get('coverage_percent') if b.get('coverage_percent') is not None else 100))[:8]])}
{table(["Caso v0.2", "Resultado"], [[k, str(v)] for k, v in marks.get('cases', {}).items()])}
<div class="gallery">{img(ROOT / 'docs/references/t2_mark_audit_v2_overlay.png', 'TrazoMarks v0.2 overlay: verde presente, rojo faltante, recuadros naranjas en mayores cúmulos', '430px')}</div></section>
<section id="herramientas"><h2>5. Herramientas locales y límites</h2><p>{esc(audit.get('recommendation', {}).get('headline', ''))}</p>
{table(["Objetivo", "Estado", "Herramienta"], [[c.get('goal'), c.get('state'), c.get('tool')] for c in audit.get('capability_matrix', [])])}
<p>Evidencia local: TrazoMeasure y TrazoCompare nativos; RTMW/Depth/SAM2 con pesos locales. Las capas de regiones y profundidad de TrazoFit quedan <b>pendientes</b> en esta ejecución porque no se suministraron máscaras/modelos de render; no se inventaron datos.</p>
</section>
<footer style="margin-top:30px;color:#8fa6bd;font-size:12px">TrazoReview es local y de solo lectura. Archivos fuente: <code>docs/references/REFERENCE_MEASUREMENTS_MASTER.json</code>, <code>build/trazo_fit/*/*_fit_report.json</code>, <code>docs/references/t2_mark_audit_v2.json</code>, <code>docs/references/LOCAL_IMAGE_TOOLS_AUDIT.json</code>.</footer>
</main></body></html>"""
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text(s, encoding="utf-8")
    print("TRAZOREVIEW_OK", json.dumps({"out": str(outp), "bytes": outp.stat().st_size, "fit_reports": len(fits),
                                         "sections": ["estado", "referencias", "admisiones", "wireframe", "malla-densa", "malla-topologica", "consenso", "ajuste-geometrico", "calibracion-sintetica", "trazofit", "r7", "herramientas"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
