#!/usr/bin/env python3
"""Reúne un resumen key=value de todos los módulos para la pantalla Módulos (C)."""
from __future__ import annotations
import hashlib, json, os, time
from datetime import datetime, timezone
from pathlib import Path
from trazo_calidad_pose import calificar_pose

ROOT = Path(__file__).resolve().parent.parent
REFS = next((p for p in (ROOT.parent / "refs_privadas", ROOT / "refs_privadas") if p.is_dir()), ROOT.parent / "refs_privadas")
OUT = ROOT / "docs/references/UI_MODULES_STATUS.txt"


def load(p):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return None

def sha(path):
    try: return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except Exception: return ""


def pct(a, b):
    return f"{a}/{b}" if b else "—"


def main():
    kv = {}
    db = load(ROOT / "docs/references/reference_database/REFERENCE_DB.json") or {}
    st = ROOT / "docs/references/reference_database/DB_BUILD_STATUS.txt"
    if st.exists():
        for line in st.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" in line:
                k, v = line.split("=", 1); kv["db_" + k.strip()] = v.strip()
    kv.update({
        "db_admitted": db.get("admitted", 0), "db_images_total": db.get("image_files_total", 0),
        "db_panels": len(db.get("panels", [])), "db_candidates": len(db.get("candidate_scores", [])) if isinstance(db.get("candidate_scores"), (list, dict)) else 0,
    })
    def ints(entries, key):
        a = [int(e.get(key, 0)) for e in entries if isinstance(e, dict) and key in e]
        return (min(a), max(a)) if a else (0, 0)
    wire = load(ROOT / "docs/references/wireframe/WIREFRAME_MEASUREMENTS.json") or {}
    we = wire.get("entries", []); kv.update({"wire_total": wire.get("panel_count", 0), "wire_valid": wire.get("valid_panels", 0), "wire_version": wire.get("plan_version", "—")})
    lm = [int(e.get("valid_landmarks", 0)) for e in we]; sg = [int(e.get("valid_segments", 0)) for e in we]; bd = [len(e.get("silhouette_bands", [])) for e in we]
    kv["wire_landmarks_min"] = min(lm) if lm else 0; kv["wire_landmarks_max"] = max(lm) if lm else 0
    kv["wire_segments_min"] = min(sg) if sg else 0; kv["wire_segments_max"] = max(sg) if sg else 0; kv["wire_bands"] = max(bd) if bd else 0
    dense = load(ROOT / "docs/references/wireframe_dense/WIREFRAME_DENSE_MEASUREMENTS.json") or {}
    kv.update({"dense_version": dense.get("plan_version", "—"), "dense_total": dense.get("panel_count", 0), "dense_valid": dense.get("valid_panels", 0), "dense_grid": dense.get("total_grid_points", 0), "dense_contour": dense.get("total_contour_points", 0), "dense_edges": dense.get("total_longitudinal_edges", 0)})
    mesh = load(ROOT / "docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json") or {}
    kv.update({"topo_version": mesh.get("plan_version", "—"), "topo_total": mesh.get("panel_count", 0), "topo_valid": mesh.get("valid_panels", 0), "topo_vertices": mesh.get("total_vertices", 0), "topo_triangles": mesh.get("total_triangles", 0), "topo_edges": mesh.get("total_edges", 0), "topo_boundary": mesh.get("total_boundary_edges", 0), "topo_annotations": mesh.get("total_annotation_rows", 0), "topo_annotations_valid": 1 if mesh.get("annotation_validation_all_pass") else 0, "topo_checks": 1 if mesh.get("topology_checks_all_pass") else 0})
    me = mesh.get("entries", []); kv["topo_components"] = sum(int(e.get("components", 0)) for e in me); kv["topo_nonmanifold"] = sum(int(e.get("nonmanifold_edges", 0)) for e in me)
    cal = load(ROOT / "docs/references/synthetic_calibration/SYNTHETIC_CALIBRATION_REGISTRY.json") or {}
    ag = cal.get("aggregate", {}); ei = cal.get("ellipse_inference", {})
    kv.update({"cal_views": cal.get("view_count", 0), "cal_iou": f"{ag.get('iou', {}).get('mean', 0):.5f}", "cal_iou_min": f"{ag.get('iou', {}).get('min', 0):.5f}", "cal_width_mae": f"{ag.get('width_mae_px', {}).get('mean', 0):.3f}", "cal_width_bias_min": ag.get("width_bias_px", {}).get("min", 0), "cal_width_bias_max": ag.get("width_bias_px", {}).get("max", 0), "cal_front_median": ei.get("front_error", {}).get("median_abs_px", 0), "cal_sagittal_median": ei.get("sagittal_error", {}).get("median_abs_px", 0)})
    pose_idx = load(ROOT / "docs/references/pose_gait_metrics/POSE_GAIT_INDEX.json") or {}
    if pose_idx:
        ph = pose_idx.get("improved_0_30", {}); pl = pose_idx.get("exploratory_wholebody_crop_0_10", {})
        kv.update({"pose_status": pose_idx.get("status", ""), "pose_high_valid_mean": (ph.get("valid_landmarks_per_frame") or {}).get("mean", 0), "pose_high_step_frames": ph.get("step_signal_n", 0), "pose_high_phase_valid": 0, "pose_low_valid_mean": (pl.get("valid_landmarks_per_frame") or {}).get("mean", 0), "pose_low_step_frames": pl.get("step_signal_n", 0), "pose_gait_validated": 0})
    atg = load(ROOT / "docs/references/anatomy_targets/R1_R6_TARGETS.json") or {}
    abase = load(ROOT / "docs/references/anatomy_targets/T3_BASELINE_AUDIT.json") or {}
    if atg:
        cc = abase.get("candidate_curve10", {})
        kv.update({"targets_status": atg.get("status", ""), "targets_r1_r6_validated": 0, "targets_missing": "R1,R2,R3,R4,R5,R6", "t3_hip_over_shoulder": cc.get("hip_over_shoulder", 0), "t3_sep_over_torso": cc.get("sep_over_torso", 0), "t3_sep_over_shoulder_derived": cc.get("sep_over_shoulder_derived", 0), "targets_morph_calibration_allowed": 0})
    mt = load(ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json") or {}
    if mt:
        iv = mt.get("interpretation", {}); g = mt.get("mesh_as_spatial_guide", {}); r4 = iv.get("R4", {})
        kv.update({"morph_tests_status": iv.get("status", mt.get("status", "")), "morph_tests_bust_z_m": (g.get("z") or {}).get("bust", 0), "morph_tests_waist_z_m": (g.get("z") or {}).get("waist", 0), "morph_tests_repeatability_mm": (iv.get("noise_floor_repeatability_mm", 0)), "morph_tests_waist_control_width_mm": ((r4.get("positive_control") or {}).get("waist_width_delta_mm", 0)), "morph_tests_waist_control_depth_mm": ((r4.get("positive_control") or {}).get("waist_depth_delta_mm", 0)), "morph_tests_waist_coupled_count": len(r4.get("coupled_nonwaist", [])), "morph_tests_tolerance_approved": 0})
    mc = load(ROOT / "docs/references/morph_candidates/T3_MORPH_V01_CANDIDATE.json") or {}
    am = load(ROOT / "docs/references/app_candidate_metrics/t3_morph_v01/APP_CANDIDATE_METRICS.json") or {}
    if mc:
        ar = {r.get("view"): r for r in am.get("rows", [])}
        kv.update({"t3_candidate_status": mc.get("status", ""), "t3_candidate_blend": mc.get("blend", ""), "t3_candidate_glb": mc.get("glb", ""), "t3_candidate_app_metrics": "docs/references/app_candidate_metrics/t3_morph_v01/APP_CANDIDATE_METRICS.json", "t3_candidate_contact_sheet": am.get("contact_sheet", "docs/references/app_candidate_metrics/t3_morph_v01/contact_sheet.png"), "t3_candidate_thigh_delta_mm": (mc.get("deltas") or {}).get("thigh_width_m", {}).get("delta_mm", 0), "t3_candidate_waist_delta_mm": (mc.get("deltas") or {}).get("waist_width_m", {}).get("delta_mm", 0), "t3_candidate_front_iou": (ar.get("front") or {}).get("iou", 0), "t3_candidate_side_iou": (ar.get("side") or {}).get("iou", 0), "t3_candidate_back_iou": (ar.get("back") or {}).get("iou", 0), "t3_candidate_approved": 0})
    sc = load(ROOT / "docs/references/morph_candidates/T3_SHOWCASE_V02.json") or {}
    sa = load(ROOT / "docs/references/app_candidate_metrics/t3_morph_v02_showcase/APP_SHOWCASE_METRICS.json") or {}
    if sc:
        gv = (sc.get("variants") or {}).get("global_showcase", {}); gd = (gv.get("deltas") or {}); sarows = {r.get("variant"): r for r in sa.get("rows", [])}; gr = sarows.get("global_showcase", {}); gios = gr.get("views", {})
        kv.update({"t3_showcase_status": sc.get("status", ""), "t3_showcase_global_blend": (sc.get("global_showcase") or {}).get("blend", ""), "t3_showcase_global_glb": ((sc.get("global_showcase") or {}).get("glb") or {}).get("path", ""), "t3_showcase_matrix": sa.get("showcase_matrix", ""), "t3_showcase_global_iou_front": (gios.get("front") or {}).get("iou", 0), "t3_showcase_global_iou_side": (gios.get("side") or {}).get("iou", 0), "t3_showcase_global_iou_back": (gios.get("back") or {}).get("iou", 0), "t3_showcase_global_hip_delta_mm": (gd.get("hip_width_m") or {}).get("delta_mm", 0), "t3_showcase_global_thigh_delta_mm": (gd.get("thigh_width_m") or {}).get("delta_mm", 0), "t3_showcase_global_r4_ok": 1 if (gv.get("guards") or {}).get("R4_waist_le_0_1mm") else 0, "t3_showcase_global_r5_hip_largest": 1 if (gv.get("guards") or {}).get("R5_hip_width_is_largest_growth") else 0, "t3_showcase_approved": 0})
    v3 = load(ROOT / "docs/references/morph_candidates/T3_MORPH_V03_LEGS_CANDIDATE.json") or {}
    va = load(ROOT / "docs/references/app_candidate_metrics/t3_morph_v03_legs/APP_CANDIDATE_METRICS.json") or {}
    if v3:
        ar = {r.get("view"): r for r in va.get("rows", [])}; vd = v3.get("deltas", {})
        kv.update({"t3_v03_status": v3.get("status", ""), "t3_v03_glb": v3.get("glb", ""), "t3_v03_contact_sheet": va.get("contact_sheet", ""), "t3_v03_thigh_delta_mm": (vd.get("thigh_width_m") or {}).get("delta_mm", 0), "t3_v03_calf_delta_mm": (vd.get("calf_width_m") or {}).get("delta_mm", 0), "t3_v03_waist_delta_mm": (vd.get("waist_width_m") or {}).get("delta_mm", 0), "t3_v03_iou_front": (ar.get("front") or {}).get("iou", 0), "t3_v03_iou_side": (ar.get("side") or {}).get("iou", 0), "t3_v03_iou_back": (ar.get("back") or {}).get("iou", 0), "t3_v03_approved": 0})
    r6h = load(ROOT / "docs/references/r6_homogeneous/R6_HOMOGENEO_T3.json") or {}
    if r6h:
        t3 = (r6h.get("t3") or {}).get("v03_legs", {}); rr = r6h.get("reference_metrics") or {}
        kv.update({"r6_homogeneous_status": r6h.get("status", ""), "r6_t3_sep_over_shoulder": t3.get("sep_over_shoulder", 0), "r6_t3_sep_over_torso_central": t3.get("sep_over_torso_central", 0), "r6_reference_sep_over_shoulder_median": (rr.get("sep_over_shoulder") or {}).get("median", 0), "r6_reference_sep_over_torso_median": (rr.get("sep_over_torso") or {}).get("median", 0), "r6_validated": 0})
    are = load(ROOT / "assets/textures/anatomy/areola_palette_v01/AREOLA_PALETTE_V01.json") or {}
    if are:
        ac = are.get("counts", {}); au = are.get("atlas_usable", {})
        kv.update({"areola_palette_status": are.get("status", ""), "areola_palette_usable_variants": ac.get("usable_variants", 0), "areola_palette_flagged": ac.get("flagged_pose07", 0), "areola_palette_rejected": ac.get("rejected_no_visible_areola", 0), "areola_palette_atlas": au.get("path", ""), "areola_palette_atlas_sha256": au.get("sha256", "")})
    pb = load(ROOT / "docs/references/perchance_batches/20261222_app_generated.json") or {}
    if pb:
        kv.update({"perchance_batch_status": "APP_GENERATED_SYNTHETIC_QUARANTINE", "perchance_batch_new_images": pb.get("total_generated", 0), "perchance_batch_queries": ",".join((pb.get("queries") or {}).keys()), "perchance_batch_contact_sheet": pb.get("contact_sheet", ""), "perchance_batch_canonical": 0})
    pbn = load(ROOT / "docs/references/perchance_batches/20261222_nude_areola_app_generated.json") or {}
    if pbn:
        vr = pbn.get("visual_review", {}); kv.update({"perchance_nude_batch_status": "APP_GENERATED_SYNTHETIC_QUARANTINE", "perchance_nude_new_images": pbn.get("total_generated", 0), "perchance_nude_with_areola": vr.get("visible_areola_nipple_at_least_one_breast", 0), "perchance_nude_queries": ",".join((pbn.get("queries") or {}).keys()), "perchance_nude_contact_sheet": pbn.get("contact_sheet", ""), "perchance_nude_canonical": 0})
    r6s = load(ROOT / "docs/references/r6_samples/R6_SAMPLES.json") or {}
    if r6s:
        ss = r6s.get("selected_sample") or {}; mg = r6s.get("mesh_guards") or {}
        kv.update({"r6_samples_status": r6s.get("status", ""), "r6_samples_selected_dose": r6s.get("decision", {}).get("selected_dose", 0), "r6_samples_sep_over_shoulder": ss.get("sep_over_shoulder", 0), "r6_samples_sep_over_torso": ss.get("sep_over_torso_central", 0), "r6_samples_waist_depth_delta_mm": (mg.get("delta_mm") or {}).get("waist_depth_m", 0), "r6_samples_mesh_guard_pass": 1 if (r6s.get("decision") or {}).get("mesh_guard_pass") else 0, "r7_prerequisites": "docs/references/r7/R7_PREREQUISITES_FROM_MEASUREMENTS.json"})
    rc = load(ROOT / "docs/references/r6_cleft/R6_CLEFT_PROFILE.json") or {}
    if rc:
        rs = rc.get("reference_stats") or {}; t3c = rc.get("t3_baseline") or {}
        kv.update({"r6_cleft_status": rc.get("status", ""), "r6_t3_cleft_depth_ratio": t3c.get("cleft_depth_ratio", 0), "r6_reference_cleft_median": rs.get("median", 0), "r6_reference_cleft_min": rs.get("min", 0), "r6_reference_cleft_max": rs.get("max", 0), "r6_root_origin_control_present": 0, "r6_corrected_validated": 0})
    ch = load(ROOT / "docs/references/r6_choices/R6_CHOICE_REGISTRY.json") or {}
    if ch:
        cc = ch.get("current_choice") or {}; tg = cc.get("targets") or {}
        kv.update({"r6_choice_status": ch.get("status", ""), "r6_choice_selected_pose": cc.get("chosen_pose") or "UNSET", "r6_choice_selected_areola": cc.get("chosen_areola") or "UNSET", "r6_choice_target_sep_shoulder": tg.get("sep_over_shoulder", 0), "r6_choice_target_sep_torso": tg.get("sep_over_torso", 0), "r6_choice_target_cleft": tg.get("cleft_depth_ratio", 0), "r6_choice_forms": len(ch.get("forms") or []), "r6_choice_autoassigned": 0})
    bo = load(ROOT / "docs/references/breast_origin_control/v03/BREAST_ORIGIN_CONTROL_REGISTRY.json") or {}
    if bo:
        rows = (bo.get("measurement_evidence") or {}).get("rows") or []
        kv.update({"breast_origin_v03_status": bo.get("status", ""), "breast_origin_v03_selected_dose": (bo.get("result") or {}).get("selected_dose") or "NONE", "breast_origin_v03_max_cleft_depth_ratio": max([r.get("cleft_depth_ratio", 0) for r in rows if r.get("dose", 0) <= .25] or [0]), "breast_origin_v03_target_cleft_depth_ratio": (bo.get("user_choice") or {}).get("targets", {}).get("cleft_depth_ratio", 0), "breast_origin_v03_v04_built": 0})
    ser = load(ROOT / "docs/references/breast_origin_control/SERIES_INDEX.json") or {}
    if ser:
        sm = ser.get("summary") or {}; kv.update({"breast_origin_series_status": ser.get("status", ""), "breast_origin_series_attempts": sm.get("attempts", 0), "breast_origin_series_candidate_found": 1 if sm.get("candidate_found") else 0, "breast_origin_series_v04_built": 1 if sm.get("v04_built") else 0, "breast_origin_series_best_cleft": (sm.get("best_cleft_any") or {}).get("value", 0), "breast_origin_series_best_cleft_R4_pass": sm.get("best_cleft_R4_pass", 0), "breast_origin_series_target_cleft": sm.get("target_cleft_depth_ratio", 0), "breast_origin_series_R4_pass_doses": json.dumps(sm.get("R4_pass_doses_by_version") or {}, ensure_ascii=False)})
        for att in ser.get("attempts") or []:
            ver = att.get("version", ""); kv[f"breast_origin_{ver}_series_status"] = att.get("status", ""); kv[f"breast_origin_{ver}_series_R4_pass_doses"] = ",".join(str(x) for x in (att.get("R4_pass_doses") or [])) or "NONE"; kv[f"breast_origin_{ver}_series_best_cleft"] = (att.get("best_cleft_any") or {}).get("cleft_depth_ratio", 0); kv[f"breast_origin_{ver}_series_no_candidate"] = 1 if att.get("no_candidate") else 0
            kv[f"breast_origin_{ver}_status"] = att.get("status", ""); kv[f"breast_origin_{ver}_R4_pass_doses_positive"] = ",".join(str(x) for x in (att.get("R4_pass_doses_positive") or [])) or "NONE"; kv[f"breast_origin_{ver}_best_cleft"] = (att.get("best_cleft_any") or {}).get("cleft_depth_ratio", 0); kv[f"breast_origin_{ver}_no_candidate"] = 1 if att.get("no_candidate") else 0
        kv["breast_origin_series_R4_pass_doses_positive"] = json.dumps(sm.get("R4_pass_doses_positive_by_version") or {}, ensure_ascii=False)
    bv = load(ROOT / "docs/references/breast_volume_control/v1/BREAST_VOLUME_CONTROL_REGISTRY.json") or {}
    if bv:
        res = bv.get("result") or {}; c = bv.get("controls") or {}
        kv.update({"breast_volume_v1_status": bv.get("status", ""), "breast_volume_v1_parameters": "medial_dose, anterior_dose", "breast_volume_v1_configurable": 1, "breast_volume_v1_validated": 0, "breast_volume_v1_selected_dose": "NONE", "breast_volume_v1_best_cleft_any": res.get("best_cleft_any", 0), "breast_volume_v1_best_cleft_R4_pass": res.get("best_cleft_R4_pass", 0), "breast_volume_v1_target_cleft": res.get("target_cleft", 0), "breast_volume_v1_v04_built": 0, "breast_volume_v1_medial_key": c.get("medial_key", ""), "breast_volume_v1_anterior_key": c.get("anterior_key", "")})
    bn = load(ROOT / "docs/references/breast_normal_inflate_v1/BREAST_NORMAL_INFLATE_CONTROL_REGISTRY.json") or {}
    if bn:
        r = bn.get("result") or {}; kv.update({"breast_normal_inflate_v1_status": bn.get("status", ""), "breast_normal_inflate_v1_best_cleft": r.get("best_clean_cleft", 0), "breast_normal_inflate_v1_best_R4_pass_cleft": r.get("best_R4_pass_cleft", 0), "breast_normal_inflate_v1_target_cleft": r.get("target_cleft", 0), "breast_normal_inflate_v1_validated": 0, "breast_normal_inflate_v1_v04_built": 0})
    nv = load(ROOT / "docs/references/breast_volume_new/BREAST_VOLUME_NEW_CONTROL_REGISTRY.json") or {}
    if nv:
        r = nv.get("result") or {}; kv.update({"breast_volume_new_status": nv.get("status", ""), "breast_volume_new_best_cleft": r.get("best_cleft", 0), "breast_volume_new_target_cleft": r.get("target_cleft", 0), "breast_volume_new_validated": 0, "breast_volume_new_candidate_found": 1 if r.get("selected_dose") else 0, "breast_volume_new_shape_keys_preserved": 0})
    sf = load(ROOT / "docs/references/breast_sculpt_fusion_v1/BREAST_SCULPT_FUSION_CONTROL_REGISTRY.json") or {}
    if sf:
        kv.update({"breast_sculpt_fusion_status": sf.get("status", ""), "breast_sculpt_fusion_uv_layers": sf.get("uv_layers", 0), "breast_sculpt_fusion_validated": 0, "breast_sculpt_fusion_candidate_found": 0, "breast_sculpt_fusion_retopo_attempted": 0, "breast_sculpt_fusion_stop_rule_reached": 1})
    sr = load(ROOT / "docs/references/sculpt_research/SCULPT_RESEARCH_20261222.json") or {}
    if sr:
        kv.update({"sculpt_research_status": sr.get("status", ""), "sculpt_research_sources": len(sr.get("sources") or []), "sculpt_research_local_ops_confirmed": len((sr.get("local_validation") or {}).get("operators_confirmed") or []), "sculpt_protocol_section": "49", "sculpt_protocol_validated_hypothesis_r6": 0})
    scs = load(ROOT / "docs/references/sculpt_sessions/S01_SESSION.json") or {}
    if scs:
        ck = scs.get("checkpoint_0") or {}; r6 = ck.get("r6") or {}; mk = (scs.get("masks") or {}).get("vertex_groups") or {}
        kv.update({"sculpt_session": scs.get("name", ""), "sculpt_session_status": scs.get("status", ""), "sculpt_editable_breast_verts": mk.get("SCULPT_EDITABLE_BREAST", 0), "sculpt_protect_areola_verts": mk.get("PROTECT_AREOLA", 0), "sculpt_protect_rest_verts": mk.get("PROTECT_REST", 0), "sculpt_editable_areola_overlap": (scs.get("masks") or {}).get("editable_overlap_areola", 0), "sculpt_checkpoint0_sep_shoulder": r6.get("sep_over_shoulder", 0), "sculpt_checkpoint0_sep_torso": r6.get("sep_over_torso_central", 0), "sculpt_checkpoint0_cleft": r6.get("cleft_depth_ratio", 0), "sculpt_checkpoint0_sculpting_done": 0})
    sph = load(ROOT / "docs/references/sculpt_sessions/S01_SCULPT_PROBE.json") or {}
    if sph:
        kv.update({"sculpt_headless_probe_status": sph.get("status", ""), "sculpt_headless_probe_moved_vertices": 0, "sculpt_headless_probe_crash": 1, "sculpt_headless_probe_checkpoint_intact": 1})
    uip = load(ROOT / "docs/references/sculpt_sessions/S01_UI_CUA_PROBE.json") or {}
    if uip:
        kv.update({"sculpt_ui_cua_probe_status": uip.get("status", ""), "sculpt_ui_cua_windows_left": 0, "sculpt_ui_cua_geometry_changed": 0})
    uip2 = load(ROOT / "docs/references/sculpt_sessions/S01_UI_RETRY_PROBE.json") or {}
    if uip2:
        kv.update({"sculpt_ui_retry_status": uip2.get("status", ""), "sculpt_ui_retry_file_opened_verified": 0, "sculpt_ui_retry_sculpt_attempted": 0, "sculpt_ui_retry_checkpoint_intact": 1})
    sip = load(ROOT / "docs/references/sculpt_sessions/S01_UI_SYSTEM_INPUT_PROBE.json") or {}
    if sip:
        kv.update({"sculpt_system_input_status": sip.get("status", ""), "sculpt_system_input_sent": 0, "sculpt_system_input_checkpoint_unchanged": 1})
    inc = load(ROOT / "docs/references/sculpt_sessions/S01_UI_INCIDENT_PROBE.json") or {}
    if inc:
        kv.update({"sculpt_ui_incident_status": inc.get("status", ""), "sculpt_ui_incident_disk_intact": 1, "sculpt_ui_incident_memory_dirty": 1})
    tr = load(ROOT / "docs/references/sculpt_sessions/S01_SCULPT_TRIALS.json") or {}
    if tr:
        kv.update({"sculpt_trials_status": tr.get("status", ""), "sculpt_trials_best_cleft": tr.get("r6_proxy", {}).get("best_experimental_checkpoint_009", ""), "sculpt_trials_baseline_cleft": tr.get("r6_proxy", {}).get("baseline_checkpoint_000", ""), "sculpt_trials_target_cleft": tr.get("r6_proxy", {}).get("target_pose04", ""), "sculpt_trials_r6_validated": 0, "sculpt_trials_best_balanced_cleft": tr.get("r6_proxy", {}).get("best_balanced_checkpoint_008", ""), "sculpt_trials_sheet": tr.get("sheet", "")})
    fit = load(ROOT / "docs/references/geometry_fit/GEOMETRY_FIT_REGISTRY.json") or {}
    if fit:
        b = fit.get("baseline", {}); f = fit.get("final", {}); bc = b.get("compare", {}); fc = f.get("compare", {}); dd = fit.get("decision", {})
        kv.update({"fit_status": fit.get("status", ""), "fit_accepted": 1 if dd.get("accepted_as_approximation") else 0, "fit_front_iou_before": bc.get("front", {}).get("iou", 0), "fit_front_iou_after": fc.get("front", {}).get("iou", 0), "fit_side_iou_before": bc.get("side", {}).get("iou", 0), "fit_side_iou_after": fc.get("side", {}).get("iou", 0), "fit_back_iou_before": bc.get("back", {}).get("iou", 0), "fit_back_iou_after": fc.get("back", {}).get("iou", 0), "fit_width_reduction_pct": f.get("relative_reduction_pct", 0), "fit_blend": "assets/blender/video_hull_frame0_measured_fit_v01_candidate.blend", "fit_glb": "assets/models/geometry_fit/trazo_hull_frame0_measured_fit_v01.glb"})
    cons = load(ROOT / "docs/references/consensus/CONSENSUS_MEASUREMENTS.json") or {}
    if cons:
        cs = cons.get("summary", {}); ca = cons.get("accuracy", {}); cb = ca.get("baseline_synthetic", {}); csel = ca.get("selected_improvement_LOO", {})
        kv.update({"consensus_panels": cons.get("panel_count", 0), "consensus_valid": cons.get("valid_panels", 0), "consensus_baseline_accuracy": cb.get("accuracy_pct", 0), "consensus_improved_accuracy": csel.get("accuracy_pct", 0), "consensus_baseline_mae": cb.get("mae_px", 0), "consensus_improved_mae": csel.get("mae_px", 0), "consensus_mean_spread": cs.get("mean_spread_after_cal_px", 0), "consensus_flagged": cs.get("rows_flagged_spread_gt_threshold", 0), "consensus_dense_max": cs.get("dense_vs_chosen_max_abs_px", 0), "consensus_topo_pass": 1 if cs.get("topology_checks_all_pass") else 0, "consensus_method": csel.get("id", "")})
    tm = load(ROOT / "assets/models/test_hull_frame0/TEST_MODEL_MANIFEST.json") or {}
    mm = tm.get("mesh", {}); kv.update({"test_status": tm.get("status", "SIN_MODELO"), "test_vertices": mm.get("vertices", 0), "test_triangles": mm.get("triangles", 0), "test_components": mm.get("connected_components", 0), "test_boundary": mm.get("boundary_edges", 0), "test_nonmanifold": mm.get("nonmanifold_edges", 0), "test_glb_sha": str(tm.get("output_glb_sha256", ""))[:16]})
    cfg = load(REFS / "perchance_consultas.json") or {}; queries = cfg.get("queries", [])
    kv["perch_queries"] = len(queries); kv["perch_enabled"] = sum(1 for q in queries if q.get("enabled", True)); s = cfg.get("settings", {}); kv["perch_style"] = s.get("style", ""); kv["perch_aspect"] = s.get("aspect", ""); kv["perch_count"] = s.get("count", 2)
    for i, q in enumerate(queries[:40]):
        kv[f"perch_q{i+1:03d}"] = f"{q.get('id', '')}|{q.get('text', '')}|{1 if q.get('enabled', True) else 0}"
    man = REFS / "perchance/PERCHANCE_MANIFEST.jsonl"
    rows = []
    if man.exists():
        for line in man.read_text(encoding="utf-8", errors="replace").splitlines():
            try: rows.append(json.loads(line))
            except Exception: pass
    kv["perch_candidates"] = len(rows); kv["perch_canonical"] = sum(1 for r in rows if r.get("canonical")); kv["perch_measured"] = sum(1 for r in rows if r.get("eligible_for_measurement"))
    solv = load(ROOT / "docs/references/reference_adaptation/giro_front_t3_v01/constrained_pilot/constrained_solver_result.json") or {}
    if solv:
        sf = solv.get("final", {})
        kv.update({"constrained_solver_status": solv.get("status", ""), "constrained_solver_passes": 1 if solv.get("passes") else 0, "constrained_solver_flips": sf.get("flips", ""), "constrained_solver_iou": sf.get("iou", ""), "constrained_solver_area_median": sf.get("area_ratio_median", ""), "constrained_solver_iterations": solv.get("iterations", ""), "constrained_solver_geometry_changed": 1 if solv.get("geometry_changed") else 0})
    # T3-RGB: estado real del informe local y sus modulos recientes (solo lectura).
    V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
    rep = load(V / "informe_local/INFORME_LOCAL_T3_RGB.json") or {}
    kv.update({
        "t3rgb_report_exists": 1 if rep else 0,
        "t3rgb_report_stage_count": rep.get("stage_count", 0),
        "t3rgb_report_hashes_ok": 1 if rep.get("all_hashes_ok") else 0,
        "t3rgb_report_consistent": 1 if rep.get("all_validations_consistent") else 0,
        "t3rgb_report_t3_hash_ok": 1 if rep.get("t3_hash_ok") else 0,
        "t3rgb_report_generated_at": rep.get("generated_at_utc", ""),
    })
    fu = (load(V / "fusion_R2_evidencia/VALIDACION_FUS.json") or {}).get("summary", {})
    cc = fu.get("categories", {})
    ue = (load(V / "estado_unificado_R2/VALIDACION_UEST.json") or {}).get("summary", {})
    so = load(V / "solver_align_R1/VALIDACION_SOL.json") or {}
    ag = so.get("aggregate", {})
    snu = load(V / "sapiens2_nude_refs_R1/VALIDACION_SNU.json") or {}
    b2 = (load(V / "espesores_cuerpo_R2/VALIDACION_BODY2.json") or {}).get("summary", {})
    pmp = load(V / "pointmap_nude_probe_R1/VALIDACION_PMP.json") or {}
    kv.update({
        "t3rgb_unified_detections": ue.get("total_detections", 0),
        "t3rgb_unified_silhouettes": ue.get("total_silhouettes", 0),
        "t3rgb_unified_matched": ue.get("matched_detections", 0),
        "t3rgb_unmatched_detections": ue.get("unmatched_detections", 0),
        "t3rgb_fusion_A": cc.get("A_dual_limpia", 0),
        "t3rgb_fusion_B": cc.get("B_solo_landmarks", 0),
        "t3rgb_fusion_C": cc.get("C_dual_dudosa", 0),
        "t3rgb_solver_verdict": so.get("verdict", ""),
        "t3rgb_solver_n": ag.get("n_cases", 0),
        "t3rgb_solver_iou_before": ag.get("before_mean_iou", 0),
        "t3rgb_solver_iou_after": ag.get("after_mean_iou", 0),
        "t3rgb_solver_landmark_before_px": ag.get("before_mean_landmark_error_px", 0),
        "t3rgb_solver_landmark_after_px": ag.get("after_mean_landmark_error_px", 0),
        "t3rgb_nude_usable_poses": snu.get("n_usable_poses", 0),
        "t3rgb_body_width_valid": sum(int(x.get("new_width_valid", 0)) for x in b2.values() if isinstance(x, dict)),
        "t3rgb_pointmap_poses": len(pmp.get("poses", [])),
        "t3rgb_legend": "Evidencia local T3-RGB; no es producto aprobado ni mide circunferencias reales.",
    })
    last_notify = {}
    nl = V / "notificaciones/NOTIFICACIONES_T3.jsonl"
    if nl.exists():
        for line in nl.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                ev = json.loads(line)
                if ev.get("kind") == "selftest_notificacion": continue
                if str((ev.get("summary") or {}).get("run_id", "")).startswith("ntf_selftest_"): continue
                last_notify = ev
            except Exception: pass
    kv.update({
        "t3rgb_notify_kind": last_notify.get("kind", ""),
        "t3rgb_notify_status": last_notify.get("status", ""),
        "t3rgb_notify_time": last_notify.get("timestamp_utc", ""),
        "t3rgb_notify_title": last_notify.get("title", ""),
        "t3rgb_notify_report": last_notify.get("report_path", ""),
        "t3rgb_notify_desktop_dispatched": 1 if (last_notify.get("desktop") or {}).get("dispatched") else 0,
    })
    # Simetría contralateral: rellenos frente a observados y asimetrías preservadas.
    sym = load(V / "simetria_R1/RESUMEN_SIMETRIA.json") or {}
    sm = sym.get("measurements", {}); sp = sym.get("pose", {}); sa = sym.get("appearance", {})
    p07 = sp.get("07_arrodillada_lago", {}); p01 = sp.get("01_sentada_pierna_arriba", {})
    kv.update({
        "t3rgb_sym_meas_filled": sm.get("relleno_contralateral", 0),
        "t3rgb_sym_meas_compatible": sm.get("simetria_compatible", 0),
        "t3rgb_sym_meas_asymmetric": sm.get("asimetria_robusta_observada", 0),
        "t3rgb_sym_meas_none": sm.get("sin_observacion_contralateral", 0),
        "t3rgb_sym_pose07_status": p07.get("status", ""),
        "t3rgb_sym_pose07_error": p07.get("symmetry_error", 0),
        "t3rgb_sym_pose01_status": p01.get("status", ""),
        "t3rgb_sym_pose01_error": p01.get("symmetry_error", 0),
        "t3rgb_sym_appearance_compatible": sa.get("compatible", 0),
        "t3rgb_sym_appearance_review": sa.get("diferencia_revisar", 0),
        "t3rgb_sym_inferred_measurements": sm.get("relleno_contralateral", 0),
    })
    # Progreso útil de forma: cobertura con inferencias trazables y confianza separada.
    prog = load(V / "forma_R1/PROGRESO_UTIL_FORMA.json") or {}
    kv.update({
        "t3rgb_forma_progreso_status": prog.get("status", "SIN_EJECUCION"),
        "t3rgb_forma_exito_util_pct": prog.get("exito_util_pct", 0),
        "t3rgb_forma_confianza_ponderada_pct": prog.get("confianza_ponderada_pct", 0),
        "t3rgb_forma_observado_directo_pct": prog.get("cobertura_observado_directo_pct", 0),
        "t3rgb_forma_objetivos_total": prog.get("n_total", 0),
        "t3rgb_forma_objetivos_usables": prog.get("n_usables", 0),
        "t3rgb_forma_observado_directo_n": prog.get("n_observado_directo", 0),
        "t3rgb_forma_inferidos_total": prog.get("n_inferidos", 0),
        "t3rgb_forma_inferidos_simetria": prog.get("n_inferido_por_simetria_contralateral", 0),
        "t3rgb_forma_inferidos_estandar": prog.get("n_inferido_estandar_proporcional", 0),
        "t3rgb_forma_peso_total": prog.get("peso_total", 0),
        "t3rgb_forma_peso_maximo": prog.get("peso_maximo_posible", 0),
    })
    # Estado de las mediciones y su auditoría: cobertura no equivale a fiabilidad.
    body2 = load(V / "forward_R1/medicion_BODY2_R1/MEDICION_BODY2_INDICE.json") or {}
    body2sum = body2.get("summary") or {}
    audit = load(V / "forward_R1/auditoria_BODY2_R1/AUDITORIA_BODY2.json") or {}
    auditsum = audit.get("summary") or {}
    equiv = load(V / "forward_R1/equivalencia_BODY2_R1/EQUIVALENCIA_INDICE.json") or {}
    kv.update({
        "t3rgb_body2_medicion_status": body2.get("status", "SIN_EJECUCION"),
        "t3rgb_body2_medicion_ok": body2sum.get("n_medidas_body2", 0),
        "t3rgb_body2_medicion_total": body2sum.get("n_cola", 0),
        "t3rgb_body2_auditoria_veredicto": audit.get("verdict", "SIN_EJECUCION"),
        "t3rgb_body2_auditoria_secciones_ok": auditsum.get("n_sections_direct_sensitivity_verified", 0),
        "t3rgb_body2_auditoria_secciones_total": auditsum.get("n_sections", 0),
        "t3rgb_proxy_equivalencia_veredicto": equiv.get("verdict", "SIN_EJECUCION"),
    })
    # Centro Laboratorio: último estado del despachador y disponibilidad de evidencias reales.
    lab = load(V / "laboratorio_R1/LAB_ESTADO.json") or {}
    kv.update({
        "t3rgb_lab_last_action": lab.get("last_action", "ninguna"),
        "t3rgb_lab_status": lab.get("status", "SIN_EJECUCION"),
        "t3rgb_lab_returncode": lab.get("returncode") if lab.get("returncode") is not None else -999,
        "t3rgb_lab_updated_at": lab.get("updated_at_utc", ""),
        "t3rgb_lab_message": lab.get("message", "Pulsa una acción local."),
        "t3rgb_lab_progress_current": lab.get("progress_current", 0),
        "t3rgb_lab_progress_total": lab.get("progress_total", 0),
        "t3rgb_lab_progress_pct": round(100.0 * float(lab.get("progress_current", 0) or 0) / max(1.0, float(lab.get("progress_total", 0) or 0)), 1),
    })
    evidence = {
        "render": ROOT / "docs/media/3d/candidates/t3_editor_state/after_custom_front.png",
        "medidas": V / "simetria_R1/MEDIDAS_SIMETRIA.json",
        "pose": V / "simetria_R1/POSE_SIMETRIA.json",
        "apariencia": V / "simetria_R1/APARIENCIA_SIMETRIA.json",
        "cp1": V / "cp1_observacion07_R1/CP1_OBSERVACION07.json",
        "perspectiva": V / "perspectiva_R1/PERSPECTIVA_07.json",
        "progreso_forma": V / "forma_R1/PROGRESO_UTIL_FORMA.json",
        "body2_medicion": V / "forward_R1/medicion_BODY2_R1/MEDICION_BODY2_INDICE.json",
        "body2_auditoria": V / "forward_R1/auditoria_BODY2_R1/AUDITORIA_BODY2.json",
        "proxy_equivalencia": V / "forward_R1/equivalencia_BODY2_R1/EQUIVALENCIA_INDICE.json",
        "forward_parcial": V / "forward_R1/forward_parcial_R1/J_PARCIAL.json",
        "propuesta_forma": V / "forward_R1/forward_parcial_R1/PROPUESTA_DOSIS_COMPLETA.json",
        "forward_completo": V / "forward_R1/forward_completo_R1/J_COMPLETO.json",
        "cp2": V / "cp2_posefit07_articulado_R1/CP2_METRICS.json",
        "formas": ROOT / "assets/recipes/salvado_senos_v01/BREAST_FORM_RECIPES_V01.json",
        "areolas": ROOT / "assets/recipes/salvado_senos_v01/AREOLA_APPEARANCE_RECIPES_V01.json",
        "overlay": V / "cp2_posefit07_articulado_R1/cp2_articulado07_overlay.png",
    }
    for k, path in evidence.items():
        kv["t3rgb_lab_ready_" + k] = 1 if path.exists() else 0
    pm=load(V/"cp2_posefit07_articulado_R1/CP2_METRICS.json") or {}
    pv=load(V/"cp2_posefit07_articulado_R1/VALIDACION_CP2_ART.json") or {}
    pose_quality=calificar_pose({"lower_all6_mean_pct":pm.get("lower_all6_mean_pct"),"upper_rest6_mean_pct":pm.get("upper_rest6_mean_pct"),"iou":(pm.get("silhouette") or {}).get("iou")})
    kv.update({"t3rgb_pose_status":pm.get("status","SIN_EJECUCION"),"t3rgb_pose_quality_level":pose_quality["nivel"],"t3rgb_pose_quality_aspects":pose_quality["aspectos_en_referencia"],"t3rgb_pose_lower_pct":pm.get("lower_all6_mean_pct",0),"t3rgb_pose_upper_pct":pm.get("upper_rest6_mean_pct",0),"t3rgb_pose_iou":(pm.get("silhouette") or {}).get("iou",0)})
    persp=load(V/"perspectiva_R1/PERSPECTIVA_07.json") or {}
    ps=persp.get("summary") or {}
    kv.update({"t3rgb_persp07_status":persp.get("status","SIN_EJECUCION"),"t3rgb_persp07_n_corregidas":ps.get("n_corregidas",0) or 0,"t3rgb_persp07_factor_min":ps.get("factor_min") or 0,"t3rgb_persp07_factor_max":ps.get("factor_max") or 0})
    jpar=load(V/"forward_R1/forward_parcial_R1/J_PARCIAL.json") or {}
    jstats=((jpar.get("holdout") or {}).get("stats_por_salida") or {})
    jstats_cal=((jpar.get("holdout") or {}).get("stats_por_salida_compensada") or {})
    jout=(jpar.get("outputs") or {})
    kv.update({
        "t3rgb_forward_parcial_status": jpar.get("status","SIN_EJECUCION"),
        "t3rgb_forward_parcial_pass_n": sum(1 for s in jstats.values() if s.get("pasa")),
        "t3rgb_forward_parcial_total": len(jstats),
        "t3rgb_forward_parcial_rmse_muslo_l": (jstats.get("upper_leg:left") or {}).get("rmse",0),
        "t3rgb_forward_parcial_rmse_muslo_r": (jstats.get("upper_leg:right") or {}).get("rmse",0),
        "t3rgb_forward_parcial_rmse_pierna_l": (jstats.get("lower_leg:left") or {}).get("rmse",0),
        "t3rgb_forward_parcial_signos_pierna_l": f"{((jstats.get('lower_leg:left') or {}).get('signos_resumen') or {}).get('correctos',0)}/{((jstats.get('lower_leg:left') or {}).get('signos_resumen') or {}).get('informativos',0)}",
        "t3rgb_forward_parcial_rmse_comp_muslo_l": (jstats_cal.get("upper_leg:left") or {}).get("rmse",0),
        "t3rgb_forward_parcial_rmse_comp_muslo_r": (jstats_cal.get("upper_leg:right") or {}).get("rmse",0),
        "t3rgb_forward_parcial_rmse_comp_pierna_l": (jstats_cal.get("lower_leg:left") or {}).get("rmse",0),
        "t3rgb_forward_parcial_sesgo_muslo_l": ((jout.get("upper_leg:left") or {}).get("compensacion_promedio") or {}).get("sesgo_medio",0),
        "t3rgb_forward_parcial_sesgo_muslo_r": ((jout.get("upper_leg:right") or {}).get("compensacion_promedio") or {}).get("sesgo_medio",0),
        "t3rgb_forward_parcial_sesgo_pierna_l": ((jout.get("lower_leg:left") or {}).get("compensacion_promedio") or {}).get("sesgo_medio",0),
        "t3rgb_forward_parcial_compensacion_promedio": 1 if jout else 0,
    })
    prop = load(V / "forward_R1/forward_parcial_R1/PROPUESTA_DOSIS_COMPLETA.json") or {}
    pl = prop.get("ledger") or {}
    pc = pl.get("conectados_a_forward") or {}
    pu = pl.get("con_peso_efectivo_positivo") or {}
    pz = pl.get("con_confianza_modelo_cero") or {}
    ppp = (prop.get("perdidas") or {}).get("mejora_datos_pct", 0)
    jcomp = load(V / "forward_R1/forward_completo_R1/J_COMPLETO.json") or {}
    kv.update({
        "t3rgb_forma_e2e_status": prop.get("status", "SIN_EJECUCION"),
        "t3rgb_forma_e2e_objetivos_total": (pl.get("total") or {}).get("n", 0),
        "t3rgb_forma_e2e_conectados": pc.get("n", 0),
        "t3rgb_forma_e2e_usados": pu.get("n", 0),
        "t3rgb_forma_e2e_directos_usados": pu.get("observado_directo", 0),
        "t3rgb_forma_e2e_inferidos_usados": pu.get("inferidos_total", 0),
        "t3rgb_forma_e2e_pendientes": (pl.get("pendientes_por_falta_de_forward") or {}).get("n", 0),
        "t3rgb_forma_e2e_inferidos_conectados": pc.get("inferidos_total", 0),
        "t3rgb_forma_e2e_confianza_cero": pz.get("n", 0),
        "t3rgb_forma_e2e_inferidos_confianza_cero": pz.get("inferidos_total", 0),
        "t3rgb_forma_e2e_mejora_perdida_pct": ppp or 0,
        "t3rgb_forma_e2e_propuesta_no_aplicada": 1 if prop.get("no_aplicado") else 0,
        "t3rgb_forward_completo_status": jcomp.get("status", "SIN_EJECUCION"),
        "t3rgb_forward_completo_salidas": len(jcomp.get("salidas") or {}),
    })
    resapply = load(V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json") or {}
    resstate = load(V / "editor_tamano/EDITOR_TAMANO_STATE.json") or {}
    reschanged = ((resapply.get("applied") or {}).get("changed_morphs") or {})
    resexport = load(ROOT / "exports/resultado_t3/EXPORT_RESULTADO_T3.json") or {}
    resapplyprop = load(V / "editor_tamano/APLICACION_PROPUESTA_RESULTADO.json") or {}
    kv.update({
        "t3rgb_result_exists": 1 if (ROOT / "docs/media/3d/candidates/t3_editor_state/after_custom_front.png").exists() else 0,
        "t3rgb_result_state_mode": resstate.get("mode", ""),
        "t3rgb_result_changed_count": len(reschanged),
        "t3rgb_result_changed_morphs": "; ".join(
            f"{k}={float((v.get('requested') if isinstance(v, dict) else v)):.3f}"
            for k, v in reschanged.items()),
        "t3rgb_result_apply_status": resapply.get("status", "SIN_APLICAR"),
        "t3rgb_result_generated_at": resapply.get("generated_at_utc", ""),
        "t3rgb_result_reopen_ok": 1 if resapply and not resapply.get("reopen_error") else 0,
        "t3rgb_result_glb_ok": 1 if (((resapply.get("candidate") or {}).get("glb_import") or {}).get("ok") is True) else 0,
        "t3rgb_result_exported": 1 if resexport.get("status") == "RESULTADO_EXPORTADO_PARA_REVISION_NO_APROBADO" else 0,
        "t3rgb_result_exported_at": resexport.get("exported_at_utc", ""),
        "t3rgb_propuesta_aplicacion_status": resapplyprop.get("status", "SIN_APLICAR"),
        "t3rgb_propuesta_aplicada": 1 if resapplyprop.get("status") == "PROPUESTA_APLICADA_Y_RENDERIZADA_NO_APROBADA" else 0,
        "t3rgb_propuesta_aplicacion_fecha": resapplyprop.get("finished_at_utc", ""),
        "t3rgb_propuesta_aplicacion_cambios": resapplyprop.get("changed_count", 0),
    })
    # Jiggle ligero: estado derivado, nunca sustituto del resultado estático.
    jigdir = ROOT / "assets/models/candidates/t3_jiggle_v1"
    jigman = load(jigdir / "TRAZO_JIGGLE_MANIFEST.json") or {}
    jigb = jigdir / "trazo_t3_jiggle_candidate.blend"; jigg = jigdir / "trazo_t3_jiggle_candidate.glb"
    jig_in = jigman.get("static_input") or {}; jig_cand = jigman.get("candidate") or {}; jig_anim = jigman.get("animation") or {}
    static_sha = ((resapply.get("candidate") or {}).get("blend") or {}).get("sha256", "")
    state_sha = (resapply.get("state") or {}).get("sha256", "")
    if not jigman or not jigb.exists() or not jigg.exists():
        jsync = "SIN_GENERAR"
    elif jig_in.get("sha256_before") != static_sha or jig_in.get("state_sha256") != state_sha:
        jsync = "DESINCRONIZADO"
    elif sha(jigb) != (jig_cand.get("blend") or {}).get("sha256") or sha(jigg) != (jig_cand.get("glb") or {}).get("sha256"):
        jsync = "ERROR_HASH"
    else:
        jsync = "ACTUALIZADO"
    jexp = load(ROOT / "exports/jiggle_ligero/EXPORT_JIGGLE_LIGERO.json") or {}
    jexpfiles = jexp.get("files") or {}
    jex_ok = bool(jexp.get("status") == "JIGGLE_EXPORTADO_PARA_MUESTRA_EXPERIMENTAL_NO_APROBADO" and jsync == "ACTUALIZADO" and (jexp.get("source") or {}).get("jiggle_manifest_sha256") == sha(jigdir / "TRAZO_JIGGLE_MANIFEST.json") and all((ROOT / (v or {}).get("path", "__missing__")).exists() and sha(ROOT / (v or {}).get("path", "__missing__")) == v.get("sha256") for v in jexpfiles.values() if isinstance(v, dict)) and len(jexpfiles) == 3)
    kv.update({
        "t3rgb_jiggle_exists": 1 if jigman else 0,
        "t3rgb_jiggle_sync": jsync,
        "t3rgb_jiggle_generated_at": jigman.get("generated_at_utc", ""),
        "t3rgb_jiggle_label": jigman.get("label", ""),
        "t3rgb_jiggle_action": jig_anim.get("name", ""),
        "t3rgb_jiggle_frames": jig_anim.get("frame_end", 0),
        "t3rgb_jiggle_fps": jig_anim.get("fps", 0),
        "t3rgb_jiggle_bones": (jigman.get("after") or {}).get("bones", 0),
        "t3rgb_jiggle_shape_keys": (jigman.get("after") or {}).get("shape_keys", 0),
        "t3rgb_jiggle_is_physical_softbody": 0,
        "t3rgb_jiggle_front_gif": 1 if (ROOT / "docs/media/ui/20261225_jiggle_ligero_frente.gif").exists() else 0,
        "t3rgb_jiggle_back_gif": 1 if (ROOT / "docs/media/ui/20261225_jiggle_ligero_espalda.gif").exists() else 0,
        "t3rgb_jiggle_exported": 1 if jex_ok else 0,
        "t3rgb_jiggle_exported_at": jexp.get("exported_at_utc", "") if jex_ok else "",
        "t3rgb_jiggle_export_status": jexp.get("status", "SIN_EXPORTAR") if jexp else "SIN_EXPORTAR",
    })
    # Traductor de medidas tomadas -> dosis del modelo. El plan sólo es aplicable
    # si coincide con el forward y el estado actual; tras aplicar se reconoce por
    # registro explícito y por el hash resultante.
    mplanp = V / "medidas_R1/TRADUCCION_MEDIDAS.json"
    mlastp = V / "medidas_R1/ULTIMA_APLICACION_MEDIDAS.json"
    mplan = load(mplanp) or {}; mlast = load(mlastp) or {}
    mplan_sha = sha(mplanp)
    msame = bool(mlast and mplan_sha and (mlast.get("propuesta_sha256") == mplan_sha or mlast.get("propuesta_sha256_despues") == mplan_sha))
    mstate_now = sha(V / "editor_tamano/EDITOR_TAMANO_STATE.json")
    mmodel_now = sha(V / "forward_R2/forward_completo_R2/J_COMPLETO_R2.json")
    if not mplan:
        msync = "SIN_TRADUCIR"
    elif msame and mlast.get("status") == "PROPUESTA_MEDIDAS_APLICADA_Y_RENDERIZADA_NO_APROBADA" and mlast.get("estado_nuevo_sha256") == mstate_now and mplan.get("no_aplicado") is False:
        msync = "APLICADA"
    elif msame and mlast.get("status") == "APLICANDO_PROPUESTA_MEDIDAS":
        msync = "APLICANDO"
    elif msame and str(mlast.get("status", "")).startswith("ERROR"):
        msync = "ERROR_APLICACION"
    elif (mplan.get("modelo") or {}).get("sha256") != mmodel_now or (mplan.get("inputs") or {}).get("estado_editable_actual_sha256") != mstate_now:
        msync = "DESACTUALIZADA"
    else:
        msync = "LISTA_PARA_APLICAR"
    mres = mplan.get("resumen") or {}; mper = mplan.get("perdidas") or {}
    fprog = load(V / "medidas_R1/ULTIMA_CAPTURA_FOTO.json") or {}
    fstat = fprog.get("status", "")
    fqual = fprog.get("calidad") or {}
    if fstat == "MIDIENDO_FOTO":
        msync = "MIDIENDO_FOTO"
    elif fstat == "ERROR_MEDICION_FOTO":
        msync = "ERROR_MEDICION_FOTO"
    elif fstat == "SIN_SENAL_SUFICIENTE":
        msync = "FOTO_SIN_SENAL"
    elif fstat == "FOTO_NO_APTA_PARA_PROPORCIONES":
        msync = "FOTO_NO_APTA_POR_POSE"
    kv.update({
        "t3rgb_medidas_plan_exists": 1 if mplan else 0,
        "t3rgb_medidas_plan_status": msync,
        "t3rgb_medidas_source_status": mplan.get("status", ""),
        "t3rgb_medidas_source_file": Path((mplan.get("entrada") or {}).get("path", "")).name if mplan else "",
        "t3rgb_medidas_validas": mres.get("medidas_validas", 0),
        "t3rgb_medidas_con_peso": mres.get("medidas_con_peso_positivo", 0),
        "t3rgb_medidas_invalidas": mres.get("medidas_invalidas", 0),
        "t3rgb_medidas_controles_cambiados": mres.get("controles_cambiados", 0),
        "t3rgb_medidas_mejora_pct": round(float(mper.get("mejora_datos_pct") or 0.0), 2),
        "t3rgb_medidas_generated_at": mplan.get("generated_at_utc", ""),
        "t3rgb_medidas_applied": 1 if msync == "APLICADA" else 0,
        "t3rgb_medidas_apply_status": mlast.get("status", "SIN_APLICAR") if msame else "SIN_APLICAR",
        "t3rgb_medidas_apply_returncode": mlast.get("apply_returncode", -1) if msame and mlast.get("status") in ("PROPUESTA_MEDIDAS_APLICADA_Y_RENDERIZADA_NO_APROBADA", "ERROR_AL_APLICAR_MEDIDAS", "ERROR_APLICACION_NO_COINCIDE") else -1,
        "t3rgb_medidas_plan_sha256": mplan_sha if mplan else "",
        "t3rgb_medidas_foto_status": fstat,
        "t3rgb_medidas_foto_phase": fprog.get("phase", ""),
        "t3rgb_medidas_foto_nombre": (fprog.get("input") or {}).get("name", ""),
        "t3rgb_medidas_foto_validas": (fprog.get("medidas") or {}).get("directas", 0) + (fprog.get("medidas") or {}).get("inferidas", 0),
        "t3rgb_medidas_foto_error": str(fprog.get("error", ""))[:300],
        "t3rgb_medidas_directas": mres.get("medidas_observadas_directas", mres.get("medidas_validas", 0)),
        "t3rgb_medidas_inferidas": mres.get("medidas_inferidas_contralateral", 0) + mres.get("medidas_inferidas_estandar_proporcional", 0),
        "t3rgb_medidas_inferidas_contralateral": mres.get("medidas_inferidas_contralateral", 0),
        "t3rgb_medidas_calidad_estado": fqual.get("estado", "NO_INFORMADA"),
        "t3rgb_medidas_calidad_mensaje": fqual.get("mensaje", ""),
        "t3rgb_medidas_calidad_resumen": fqual.get("resumen_ui", ""),
        "t3rgb_medidas_pose_simetrica": int(bool(fqual.get("pose_simetrica", False))),
        "t3rgb_medidas_puntos_fuertes": fqual.get("puntos_fuertes", 0),
        "t3rgb_medidas_asimetrias_robustas": len(fqual.get("pares_asimetria_robusta") or []),
    })
    kv["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # La app relee este archivo mientras su sondeo relanza el generador cada1.2s.
    # Escribir directo truncando permitía lecturas parciales (contadores en cero).
    # Temporal único + reemplazo atómico: el lector ve la versión anterior completa
    # o la nueva completa, nunca un archivo a medio escribir.
    text = "\n".join(f"{k}={str(v).replace(chr(10), ' ')}" for k, v in kv.items()) + "\n"
    tmp = OUT.with_name(OUT.name + f".tmp.{os.getpid()}.{time.time_ns()}")
    tmp.write_text(text, encoding="utf-8")
    for attempt in range(50):
        try:
            os.replace(tmp, OUT)
            break
        except PermissionError:
            if attempt == 49:
                try: tmp.unlink()
                except OSError: pass
                raise
            time.sleep(0.01)
    print("UI_MODULES_STATUS_OK", OUT, len(kv), "campos")


if __name__ == "__main__":
    main()
