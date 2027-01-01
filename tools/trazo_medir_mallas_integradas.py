"""Pipeline de medición mamaria con malla 2D topológica y registro de malla 3D.

Genera observadores de contorno por intersección de las aristas reales de
TrazoWireMesh con filas horizontales. El registro 3D existente es checkpoint008
front,NO T3 base actual ni lateral;no se presume correspondencia con las fotos.
"""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trazo_forma_mamas_v2_interobservador import boundary_metrics


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def mesh_contour(mesh_json, anchors_json, name):
    d = json.loads(Path(mesh_json).read_text(encoding="utf-8")); nz = np.load(Path(mesh_json).with_suffix(".npz")); xy = nz["vertices_xy"].astype(float); edges = nz["edges"].astype(int); ad = json.loads(Path(anchors_json).read_text(encoding="utf-8")); xy_land = np.asarray(ad.get("xy23", ad.get("xy")), float); sh, hip = float(xy_land[5:7, 1].mean()), float(xy_land[11:13, 1].mean()); ys = np.arange(int(round(sh)), int(round(hip)) + 1)
    a, b = xy[edges[:, 0]], xy[edges[:, 1]]; front = []
    for y in ys:
        yy = float(y) + .5; ya, yb = a[:, 1], b[:, 1]; hits = ((ya <= yy) & (yb > yy)) | ((yb <= yy) & (ya > yy)); x = a[hits, 0] + (yy - ya[hits]) * (b[hits, 0] - a[hits, 0]) / (yb[hits] - ya[hits]); front.append(float(x.max()) if len(x) else np.nan)
    metrics = boundary_metrics(front, sh, hip)
    # Escala alternativa Sapiens, igual que v2; no se mezcla con px crudos.
    sarea = 192.0885212603814; r = metrics["raw_px"]; q = metrics["shape_normalized"]
    q.update({"projection_over_sqrt_sapiens_torso_area": round(r["max_anterior_projection"] / sarea, 5), "vertical_relief_over_sqrt_sapiens_torso_area": round(r["vertical_relief_extent"] / sarea, 5), "upper_pole_over_sqrt_sapiens_torso_area": round(r["upper_pole_length"] / sarea, 5), "lower_pole_over_sqrt_sapiens_torso_area": round(r["lower_pole_length"] / sarea, 5)})
    return metrics, {"mesh_json_sha256": sha(mesh_json), "mesh_npz_sha256": sha(Path(mesh_json).with_suffix(".npz")), "anchors_sha256": sha(anchors_json), "method": "intersección de todas las aristas de la malla2D con recta horizontal y+0.5;x máxima anterior;mediana móvil5 filas", "rows_sampled": len(ys), "missing_rows": int(np.isnan(front).sum()), "triangle_area_px2_total": float(np.asarray(nz["triangle_area_px2"], float).sum()) if "triangle_area_px2" in nz.files else None}


def main():
    ap = argparse.ArgumentParser()
    for k in ["mesh-dir", "private-mesh-dir", "measure-v2", "anchors-rtmw", "anchors-rtmpose", "legacy-wire-dir", "annotations3d-dir", "out"]: ap.add_argument("--" + k, required=True)
    a = ap.parse_args(); v2 = json.loads(Path(a.measure_v2).read_text(encoding="utf-8")); obs = {}; meta = {}
    for mesh, an, label in [("lateral_izquierdo", a.anchors_rtmw, "O5_wiremesh2d_lateral_rtmw"), ("lateral_izquierdo", a.anchors_rtmpose, "O6_wiremesh2d_lateral_rtmpose")]:
        m, info = mesh_contour(Path(a.private_mesh_dir) / (mesh + ".json"), an, mesh); obs[label] = m; meta[label] = info
    mesh_stats = {}
    for label, root, filename in [("frontal_actual", a.private_mesh_dir, "frontal"), ("lateral_actual", a.private_mesh_dir, "lateral_izquierdo")]:
        j = json.loads((Path(root) / (filename + ".json")).read_text(encoding="utf-8")); z = np.load(Path(root) / (filename + ".npz")); mesh_stats[label] = {"schema": j["schema"], "plan_version": j["plan_version"], "json_sha256": sha(Path(root) / (filename + ".json")), "npz_sha256": sha(Path(root) / (filename + ".npz")), "counts": {"vertices": len(z["vertices_xy"]), "triangles": len(z["triangles"]), "edges": len(z["edges"]), "boundary_edges": len(z["boundary_edges"])}, "components": j.get("components"), "euler": j.get("euler_V_minus_E_plus_F"), "checks": j.get("checks"), "reference_scale_px": j.get("reference_scale_px"), "coordinate_space": "2D_IMAGE_PIXELS", "mesh_topology_is_not_anatomical_ground_truth": True}
    legacy = []
    for p in sorted(Path(a.legacy_wire_dir).glob("*.json")):
        j = json.loads(p.read_text(encoding="utf-8")); legacy.append({"file": p.name, "vertices": j.get("vertices"), "triangles": j.get("triangles"), "edges": j.get("edges"), "schema": j.get("schema")})
    p3 = Path(a.annotations3d_dir) / "t3_triangle_projection.json"; d3 = json.loads(p3.read_text(encoding="utf-8")); z3 = np.load(Path(a.annotations3d_dir) / "t3_triangle_projection.npz")
    three = {"status": "REGISTRADO_HISTORICO_NO_HOMOLOGADO_A_FOTOS_ACTUALES", "schema": d3["schema"], "label": d3["label"], "source_blend_sha256": d3["source_sha256"], "triangles": d3["triangles_annotated"], "evaluated_vertices": d3["evaluated_vertices_annotated"], "camera_type": d3["camera"]["type"], "coordinate_space": d3["coordinate_space"], "finite_vertices": int(np.isfinite(z3["vertices_world_xyz"]).all(axis=1).sum()), "finite_triangles": int(np.isfinite(z3["triangle_area_px2"]).sum()), "projection_json_sha256": sha(p3), "projection_npz_sha256": sha(Path(a.annotations3d_dir) / "t3_triangle_projection.npz"), "homologated_pairs_with_photo": 0, "reason": "checkpoint008 front old geometry,not T3 actual base/candidate nor lateral view; vertex IDs TV/TT not correspond to TrazoWireMesh V IDs; no camera-pose correspondence proven"}
    agg = {}
    allobs = {**v2["observers"], **obs}
    for k in v2["aggregate"]:
        vals = [o["shape_normalized"][k] for o in allobs.values()]; med = float(np.median(vals)); spread = max(vals) - min(vals); agg[k] = {"values": {name: o["shape_normalized"][k] for name, o in allobs.items()}, "median": round(med, 5), "range": round(spread, 5), "relative_range_pct": round(100 * spread / med, 2) if med else None}
    out = {"schema": "trazo.medicion_mamaria_mallas_integradas/1", "fecha": "2026-12-26", "status": "INTEGRADA_MALLA2D_OBSERVADA / MALLA3D_REGISTRADA_SIN_HOMOLOGAR / NO_APLICADA", "sources": {"measure_v2_sha256": sha(a.measure_v2), "private_actual_meshes": mesh_stats, "legacy_wire_dir": str(a.legacy_wire_dir), "legacy_wire_meshes": legacy, "legacy_counts": {"files": len(legacy), "vertices": sum(x["vertices"] or 0 for x in legacy), "triangles": sum(x["triangles"] or 0 for x in legacy)}}, "observers_mesh2d": obs, "observer_meta": meta, "annotations3d": three, "aggregate_with_mesh": agg, "pipeline": [{"stage": "mascara_Sapiens2", "state": "aplicada"}, {"stage": "TrazoWireMesh_v3_1_2D", "state": "generada_actual_frontal_lateral"}, {"stage": "frontera_por_aristas_2D", "state": "observadores O5/O6 calculados"}, {"stage": "features_proporcionales_v2", "state": "recalculadas por anclas RTMW y RTMPose"}, {"stage": "malla3D_T3_calibracion_forward", "state": "evaluada_vertices_y_momentos;no triangulada contra foto en esta pasada"}, {"stage": "t3_triangle_annotations_existentes", "state": "inventariadas_sin_homologar_checkpoint008_front"}, {"stage": "correspondencia_3D_a_2D_foto", "state": "NO_IMPLEMENTADA;requiere triangulación T3 actual en cámara lateral y correspondencias auditables"}], "limits": ["La malla2D actual añade una medición real desde aristas;no es ground truth anatómico,es triangulación de silueta.", "La malla2D lateral se generó de máscara Sapiens2 de primer plano completo;puede incluir brazo u otras partes conectadas en la frontera.", "Las antiguas17mallas2D se registran para trazabilidad,no se mezclan sus valores con las fotos actuales.", "La malla3D existente no se usó para calcular O5/O6 ni para afirmar correspondencia;cero pares homologos.", "La calibración forward sigue usando envolvente de vértices3D,no triangulada/proyectada;no se maquilla como cotejo2D↔3D.", "No modifica estado,dosis,modelo ni app."]}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("OUT", a.out, "SHA", sha(a.out));
    for k, o in obs.items(): print(k, o["shape_normalized"])
    for k in ["projection_over_torso_length", "projection_over_sqrt_sapiens_torso_area", "vertical_relief_over_torso_length", "lower_area_fraction"]: print("AGG", k, agg[k]["median"], agg[k]["relative_range_pct"], agg[k]["values"].get(next(iter(obs))))


if __name__ == "__main__": main()
