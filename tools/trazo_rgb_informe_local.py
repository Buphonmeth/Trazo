#!/usr/bin/env python3
"""Genera localmente el informe consolidado T3-RGB desde las validaciones y artefactos existentes.

No ejecuta modelos, no usa red y no modifica evidencia. Uso:
    python tools/trazo_rgb_informe_local.py
Salidas: docs/INFORME_LOCAL_T3_RGB.md y .../t3_rgb_v2/informe_local/INFORME_LOCAL_T3_RGB.json
"""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; OUTDOC=ROOT/"docs/INFORME_LOCAL_T3_RGB.md"; OUTJSON=V/"informe_local/INFORME_LOCAL_T3_RGB.json"; EXPECTED_T3="d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"; T3=ROOT/"assets/models/base_t3/trazo_base_t3_v01_rigged.blend"; BASELINE=ROOT/"docs/references/motor_proporciones/BASELINE_MANIFEST.json"
STAGES=[
 ("R0","Observador landmarks ONNX","observaciones_R0/VALIDACION_R0.json","observaciones_R0/OBSERVACIONES_R0_MANIFEST.json","manifest_sha256",""),
 ("R0b","Descriptores geométricos/apariencia","descriptores_R0b/VALIDACION_R0B.json","descriptores_R0b/DESCRIPTORES_R0B_MANIFEST.json","manifest_sha256",""),
 ("R0c","Catálogo133 candidatos (cara archivada)","landmarks_R0c/VALIDACION_R0C.json","landmarks_R0c/LANDMARKS_R0C_MANIFEST.json","manifest_sha256",""),
 ("R2a","Silueta densa piloto (máscaras existentes)","silueta_densa_R2a/VALIDACION_R2A.json","silueta_densa_R2a/SILUETA_DENSA_R2A_MANIFEST.json","manifest_sha256","COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3"),
 ("R2b","Silueta densa lote22 framas ONNX local","silueta_densa_R2b/VALIDACION_R2B.json","silueta_densa_R2b/SILUETA_DENSA_R2B_MANIFEST.json","manifest_sha256",""),
 ("R1c-a","Mapa real de12 articulaciones T3↔RTMW","pose_articulada_R1c/VALIDACION_R1C_A.json","pose_articulada_R1c/RIG_JOINTS_MAP.json","joint_map_sha256",""),
 ("R1c-b1","Compatibilidad cinemática landmarks↔rig","pose_articulada_R1c/VALIDACION_R1CB1.json","pose_articulada_R1c/COMPATIBILIDAD_CINEMATICA_R1CB1.json","source_manifest_sha256","COMPATIBILIDAD_NO_SATISFACTORIA"),
 ("R1c-b2","Calibración de sesgo sintético","pose_articulada_R1c/VALIDACION_R1CB2.json","pose_articulada_R1c/CALIBRACION_SESGO_R1CB2.json","source_sha256",""),
 ("R1d-a","Firma de101 anchuras real vs T3 reposo","pose_articulada_R1c/VALIDACION_R1D.json","pose_articulada_R1c/FIRMA_SILUETA_R1D.json","source_sha256",""),
 ("R1e-a","Imputación2D de articulaciones ocultas","imputacion_R1e/VALIDACION_R1E.json","imputacion_R1e/IMPUTACION_LANDMARKS_R1E.json","source_sha256",""),
 ("R1e-b1","Banco800 poses+MLP (histórico)","pose_inferencia_R1e_b/VALIDACION_R1E_B1.json","pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B1.json","source_sha256","INVALIDADO_POR_FUGA_DE_NORMALIZACION"),
 ("R1e-b2","Imputación sin fuga normalización visible","pose_inferencia_R1e_b/VALIDACION_R1E_B2.json","pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B2.json","source_sha256",""),
 ("R1e-b3","Transformer de articulaciones","pose_inferencia_R1e_b/VALIDACION_R1E_B3.json","pose_inferencia_R1e_b/IMPUTACION_POSES_R1E_B3.json","source_sha256",""),
 ("Upscaled Raphael","Evaluación de vídeo derivado","upscaled_eval_Raphael/VALIDACION_EVALUACION_UPSCALED.json","upscaled_eval_Raphael/EVALUACION_UPSCALED_RAPHAEL.json","source_manifest_sha256",""),
 ("Anny probe","Anny local CPU: probe de rig/fenotipos","anny_probe/VALIDACION_ANNY.json","anny_probe/ANNY_PROBE.json","source_sha256","PROBE_LOCAL_OK"),
 ("Anny 1D","Identificabilidad Anny1vista sintetica","anny_fit_R1/VALIDACION_ANNYF.json","anny_fit_R1/ANNY_IDENTIFICABILIDAD.json","source_sha256","AUN_NO_IDENTIFICABLES"),
 ("Anny 2V","Identificabilidad Anny2vistas sintetica","anny_fit_R2/VALIDACION_ANNY2V.json","anny_fit_R2/ANNY_IDENTIFICABILIDAD_2VISTAS.json","source_sha256","AUN_NO_IDENTIFICABLES_2VISTAS"),
 ("Multi-HMR Anny","Probe Multi-HMR local sobre lamina generada","multihmr_anny_probe/VALIDACION_MHMR.json","multihmr_anny_probe/MULTIHMR_ANNY_PROBE.json","source_sha256","PROBE_LOCAL_OK"),
 ("MHR Raphael","Multi-HMR sobre Raphael original","multihmr_raphael_R0/VALIDACION_MHR.json","multihmr_raphael_R0/MULTIHMR_RAPHAEL_PROBE.json","source_sha256","NO_CONSISTENTE_INTER_VISTAS"),
 ("MHR pose-silueta","Reproyeccion Multi-HMR vs silueta nativa","multihmr_pose_silueta_R1/VALIDACION_MHRP.json","multihmr_pose_silueta_R1/MULTIHMR_POSE_SILUETA.json","source_sha256","POSE_SILUETA_NO_SUFICIENTE"),
 ("MHR landmarks","Multi-HMR vs landmarks RTMW","multihmr_landmarks_R1/VALIDACION_MHRL.json","multihmr_landmarks_R1/MULTIHMR_LANDMARKS_COMPARE.json","source_sha256","NO_COHERENTE"),
 ("Raphael Ext1","Lamina generada1:5 poses","raphael_extension_R0/VALIDACION_RX.json","raphael_extension_R0/RAPHAEL_EXTENSION_MANIFEST.json","source_sha256","SINTETICA_CANDIDATA"),
 ("Raphael Ext2","Lamina generada2:7 poses","raphael_extension2_R0/VALIDACION_RX2.json","raphael_extension2_R0/RAPHAEL_EXTENSION2_MANIFEST.json","source_sha256","SINTETICA_CANDIDATA"),
 ("Estado unificado","Estado comun R0c+R2 con vinculos","estado_unificado_R2/VALIDACION_UEST.json","estado_unificado_R2/UESTADO_OBSERVACIONES.json","source_sha256","OBSERVACION_UNIFICADA"),
 ("Fusion R2","Consumidor multimodal landmarks+silueta","fusion_R2_evidencia/VALIDACION_FUS.json","fusion_R2_evidencia/EVIDENCIA_FUSIONADA.json","source_sha256","OBSERVACION_MULTIMODAL"),
 ("Solver align","Alineacion global2D de propuesta Multi-HMR","solver_align_R1/VALIDACION_SOL.json","solver_align_R1/SOLVER_ALIGN_RESULTS.json","source_sha256","SOLVER_MEJORA_ALINEACION"),
 ("PROP 2D","Proporciones2D por partes sobre53 A","proporciones2d_partes_R1/VALIDACION_PROP.json","proporciones2d_partes_R1/PROPORCIONES_2D_PARTES.json","source_sha256","DESCRIPTORES_2D_APROXIMADOS"),
 ("EST 2D","Estabilidad intra-frame de ratios2D","estabilidad_R1/VALIDACION_EST.json","estabilidad_R1/ESTABILIDAD_PROPORCIONES.json","source_sha256","INESTABLE_EN_MAYORIA"),
 ("Sapiens2 probe","Sapiens2 seg0.4B sobre panel vestido","sapiens2_seg_probe/VALIDACION_SAP.json","sapiens2_seg_probe/SAPIENS2_PROBE.json","source_sha256","SEGMENTACION_ANATOMICA_DISPONIBLE_PRELIMINAR"),
 ("Sapiens2 nude","Sapiens2 seg sobre8 referencias sin ropa","sapiens2_nude_refs_R1/VALIDACION_SNU.json","sapiens2_nude_refs_R1/SAPIENS2_NUDE_SUMMARY.json","source_sha256","COBERTURA_CORPORAL_8DE8"),
 ("BODY1 espesores","Espesores2D por partes en sin ropa","espesores_cuerpo_R1/VALIDACION_BODY1.json","espesores_cuerpo_R1/ESPESORES_CUERPO.json","source_sha256","OBSERVACION_CANDIDATA"),
 ("BODY2 calibrado","Ancho perpendicular calibrado al nucleo","espesores_cuerpo_R2/VALIDACION_BODY2.json","espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json","source_sha256","OBSERVACION_CANDIDATA_55"),
 ("Pointmap probe","Sapiens2 pointmap0.4B en2 poses sin ropa","pointmap_nude_probe_R1/VALIDACION_PMP.json","pointmap_nude_probe_R1/POINTMAP_PROBE.json","source_sha256","PROFUNDIDAD_DENSA_PRELIMINAR"),
 ("App T3-RGB","Pestaña nativa T3-RGB y limpieza de dist","app_integracion_t3rgb_R1/VALIDACION_APPT3.json","app_integracion_t3rgb_R1/APP_T3RGB_INTEGRACION.json","source_sha256","INTEGRACION_NATIVA_PARCIAL"),
 ("MORPHLEG semántica","Sensibilidad de morphs pierna con Sapiens2 (negativa)","morph_leg_signal_R1/VALIDACION_MORPHLEG.json","morph_leg_signal_R1/MORPH_LEG_SIGNAL.json","source_sha256","SIN_SENSIBILIDAD_SEMANTICA"),
 ("SILLEG silueta","Sensibilidad muslo/pantorrilla silueta+RTMW","morph_leg_signal_R2/VALIDACION_SILLEG.json","morph_leg_signal_R2/MORPH_LEG_SILHOUETTE.json","source_sha256","SENSIBILIDAD_SILUETA_LOGRADA"),
 ("S0a bucle muslo+calf","Bucle sintético rigado (rechazado por cadera)","s0_synthetic_loop/VALIDACION_S0.json","s0_synthetic_loop/S0_SYNTHETIC_LOOP.json","source_sha256","RECHAZADO_POR_ACOPLAMIENTO_CADERA"),
 ("S0b bucle pantorrilla","Bucle sintético rigado con pantorrilla limpia","s0_calf_loop/VALIDACION_S0B.json","s0_calf_loop/S0_CALF_LOOP.json","source_sha256","SINTETICO_NO_APROBADO_NO_T3_REAL"),
 ("CP1 obs01","Observación real01: RTMW+pointmap;tren inferior incompleto","cp1_observacion01_R1/VALIDACION_CP1.json","cp1_observacion01_R1/CP1_OBSERVACION01.json","source_sha256","CP1_FALLA_CP2_BLOQUEADO"),
 ("Rescate senos","Biblioteca de formas/areolas y 4 sliders nativos de busto","editor_tamano/RESCATE_SENOS_VALIDACION.json","../../../../assets/recipes/salvado_senos_v01/RESCATE_MANIFEST.json","source_sha256","RESCATE_RECETAS_Y_SLIDERS_BUSTO_NO_VALIDADO"),
 ("Paralelo bridge+CP2","Puente sliders→render T3 y CP1/CP2 con07;CP2 no logrado","parallel_integration_20261224/VALIDACION_PARALELA.json","parallel_integration_20261224/INTEGRACION_PARALELA.json","source_sha256","PUENTE_EDITOR_LISTO_CP1_07_PASA_CP2_NO_LOGRADO"),
 ("Simetría contralateral","Relleno L/R y asimetría en BODY2,pose y areola;4 rellenos en medidas,pose asimétrica sin espejo","simetria_R1/VALIDACION_SIMETRIA.json","simetria_R1/RESUMEN_SIMETRIA_CANONICO.json","source_sha256","SIMETRIA_IMPLEMENTADA_CLI_NO_APP"),
 ("Simetría en app","T3-RGB muestra conteos L/R y abre resumen de simetría","simetria_R1/VALIDACION_SIMETRIA_APP.json","simetria_R1/RESUMEN_SIMETRIA_CANONICO.json","source_sha256","SIMETRIA_VISIBLE_EN_APP_NO_APLICADA_A_SOLVER"),
]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def fmt(x):
    if isinstance(x,float): return f"{x:.4f}".rstrip("0").rstrip(".")
    return str(x)
def md_table(headers,rows):
    if rows and not isinstance(rows[0],(list,tuple)): rows=[rows]
    return "\n".join(["| "+" | ".join(headers)+" |","|"+"|".join(["---"]*len(headers))+"|"]+["| "+" | ".join(str(c) for c in r)+" |" for r in rows])
def validation_consistent(v):
    """True si checks_passed/total/result concuerdan exactamente con el diccionario checks."""
    ck=v.get("checks") if isinstance(v,dict) else None
    return bool(isinstance(ck,dict) and ck and all(isinstance(x,bool) for x in ck.values()) and v.get("checks_passed")==sum(ck.values()) and v.get("checks_total")==len(ck) and ((v.get("result")=="PASA")==all(ck.values())))
def main():
    OUTDOC.parent.mkdir(parents=True,exist_ok=True); OUTJSON.parent.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec="seconds"); records=[]; valid_hashes=True
    for sid,label,vrel,srel,key,manual in STAGES:
        vp=V/vrel; sp=V/srel
        if not vp.exists(): records.append({"id":sid,"label":label,"validation":vrel,"exists":False,"hash_ok":False}); valid_hashes=False; continue
        v=json.loads(vp.read_text(encoding="utf-8")); expected=v.get(key); actual=sha(sp) if sp.exists() else None; ok=bool(expected and actual and expected==actual); valid_hashes=valid_hashes and ok
        verdict=manual or v.get("decision") or v.get("capability") or v.get("coverage_declared") or ("PASA_DIAGNOSTICO" if v.get("result")=="PASA" else str(v.get("result")))
        cp=v.get("checks_passed"); ct=v.get("checks_total"); consistent=validation_consistent(v)
        records.append({"id":sid,"label":label,"exists":True,"result":v.get("result"),"checks_passed":cp,"checks_total":ct,"consistent":consistent,"verdict":verdict,"validation":vrel,"source":srel,"hash_field":key,"hash_expected":expected,"hash_actual":actual,"hash_ok":ok,"data":v})
    t3hash=sha(T3) if T3.exists() else None; baseline=json.loads(BASELINE.read_text(encoding="utf-8")); mf=baseline.get("gates",{}).get("measurement_fit",None); by={r["id"]:r for r in records}; all_consistent=all(r.get("consistent",False) for r in records)
    lines=[]; lines.append("# Informe local consolidado — T3-RGB"); lines.append(""); lines.append(f"Generado automáticamente en local por `tools/trazo_rgb_informe_local.py` · UTC `{now}`."); lines.append(""); lines.append("Este documento se reconstruye leyendo las validaciones y recalculando sus hashes. **No ejecuta modelos pesados, no usa red y no modifica evidencia.** Un `PASA` de la tabla significa que la auditoría/hito se ejecutó y sus checks se cumplieron; **no significa que la capacidad de estimación esté validada**."); lines.append(""); lines.append("## Estado de base y guardas"); lines.append(""); lines.append(md_table(["Comprobación","Valor","Estado"],[["SHA T3",t3hash,"OK" if t3hash==EXPECTED_T3 else "DESALINEADO"],["`measurement_fit`",str(mf),"Debe seguir false" if mf is False else "REVISAR"],["Hashes de artefactos",f"{sum(1 for r in records if r.get('hash_ok'))}/{len(records)}","OK" if valid_hashes else "REVISAR"],["Consistencia de validaciones",f"{sum(1 for r in records if r.get('consistent'))}/{len(records)}","OK" if all_consistent else "REVISAR"],["Validación de capacidad R3","BLOQUEADO","No abrir sin pose/forma real validada"]])); lines.append(""); lines.append("> T3 sigue **NO APROBADO**; R1–R6 no validados; R7 0/368233. La prioridad es **cuerpo**; cara en segundo plano. No se promedian tamaños como sustituto de medir."); lines.append(""); lines.append("## Etapas y dictamen"); lines.append(""); rows=[]
    for r in records:
        if not r.get("exists"): rows.append([r["id"],r["label"],"FALTA","","",""]); continue
        rows.append([r["id"],r["label"],f"{r.get('checks_passed')}/{r.get('checks_total')}",str(r.get("result")),str(r["verdict"]),f"`{r['validation']}`"])
    lines.append(md_table(["ID","Etapa","Checks","Auditoría","Dictamen/capacidad","Validación"],rows)); lines.append(""); lines.append("## Detalle numérico extraído de las validaciones"); lines.append("")
    # R2 coverage
    r=by.get("R2a",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        cov=data.get("coverage",{}); lines.append("### R2a — cobertura de silueta densa piloto"); lines.append(""); lines.append(md_table(["Máscaras","Descriptores","Frames únicos por vídeo sumados","Total frames","Cobertura","Declaración"],[cov.get("masks_input"),cov.get("descriptors"),cov.get("unique_frames_across_videos_summed"),cov.get("total_frames_videos"),f"{cov.get('coverage_pct_frames')} %",cov.get("declared")])); lines.append("")
        met=data.get("metrics",{}); lines.append(f"IoU reconstrucción exterior mínima en140 limpios: **{met.get('clean_min_reconstruction_iou_outer_filled')}**; IoU contra máscara cruda: **{met.get('clean_min_reconstruction_iou_raw_mask')}**. Intento previo N256 fallido: {met.get('attempt1_N256_failed_min_clean_raw_iou')}."); lines.append("")
    # R2b
    r=by.get("R2b",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        t=data.get("totals",{}); lines.append("### R2b — lote adicional de siluetas"); lines.append(""); lines.append(md_table(["Máscaras nuevas","Descriptores nuevos","Frames únicos antes","Frames únicos después","Total frames","Cobertura"],[t.get("new_masks_generated"),t.get("new_descriptors"),t.get("coverage_before_unique_frames"),t.get("coverage_after_unique_frames"),t.get("total_frames_videos"),f"{t.get('coverage_after_pct')} %"])); lines.append("")
    # R1c-b1
    r=by.get("R1c-b1",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        s=data.get("all_videos_summary",{}); lines.append("### R1c-b1 — compatibilidad de longitudes de extremidades vs T3"); lines.append(""); lines.append(md_table(["Detecciones completas8","Ratio mediano","p05","p95","Fracción>1,05","Fracción<0,70"],[s.get("complete8_detections"),s.get("ratio_median"),s.get("ratio_p05"),s.get("ratio_p95"),s.get("fraction_ratio_gt_1p05"),s.get("fraction_ratio_lt_0p70")])); lines.append("")
    # R1c-b2
    r=by.get("R1c-b2",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        rows=[]
        for x in data.get("summary",[]):
            b=x.get("before",{}); a=x.get("after",{}); rows.append([Path(x.get("video","")).name,fmt(b.get("median")),fmt(a.get("median")),f"{fmt(b.get('p95'))} → {fmt(a.get('p95'))}",f"{fmt(b.get('fraction_gt_1p05'))} → {fmt(a.get('fraction_gt_1p05'))}"])
        lines.append("### R1c-b2 — calibración de sesgo sintético (antes → después)"); lines.append(""); lines.append(md_table(["Vídeo","Mediana antes","Mediana después","p95 antes→después","Fracción>1,05 antes→después"],rows)); lines.append(""); lines.append(f"Decisión: `{data.get('decision')}`."); lines.append("")
    # R1d
    r=by.get("R1d-a",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        rows=[[g.get("group"),g.get("n"),g.get("rms_median"),g.get("rms_min"),g.get("rms_p90"),g.get("fraction_rms_le_0p05")] for g in data.get("groups",[])]; lines.append("### R1d-a — firma de101 anchuras real vs plantillas T3 en reposo"); lines.append(""); lines.append(md_table(["Grupo","n","RMS mediano","RMS mínimo","RMS p90","Fracción RMS≤0,05"],rows)); lines.append(""); lines.append(f"Capacidad: `{data.get('capability')}`."); lines.append("")
    # R1e-a
    r=by.get("R1e-a",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        rows=[]
        for k,x in data.get("patterns",{}).items():
            c=x.get("cv5_pooled",{}); rows.append([k,x.get("n_detections_complete_inputs_and_targets"),c.get("ridge_mean_error_pct_height"),c.get("baseline_mean_error_pct_height"),c.get("relative_improvement_pct")])
        lines.append("### R1e-a — imputación2D por correlación (landmarks reales casi estáticos)"); lines.append(""); lines.append(md_table(["Patrón","n","Error ridge % altura","Baseline % altura","Mejora %"],rows)); lines.append(""); lines.append(f"Capacidad: `{data.get('capability')}` — preliminar, oclusión simulada sobre landmarks observados; no es pose3D."); lines.append("")
    for sid,title in [("R1e-b2","R1e-b2 — MLP sin fuga, normalización sólo visible"),("R1e-b3","R1e-b3 — Transformer de articulaciones")]:
        r=by.get(sid,{}); data=r.get("data",{}) if r.get("exists") else {}
        if data:
            rows=[]
            for k,x in data.get("patterns",{}).items():
                key="mlp_test_mean_error_pct_height" if "mlp_test_mean_error_pct_height" in x else "transformer_test_mean_error_pct_height"; med="mlp_test_median_error_pct_height" if "mlp_test_median_error_pct_height" in x else "transformer_test_median_error_pct_height"; p95="mlp_test_p95_error_pct_height" if "mlp_test_p95_error_pct_height" in x else "transformer_test_p95_error_pct_height"; rows.append([k,x.get(key),x.get(med),x.get(p95),x.get("baseline_test_mean_error_pct_height"),x.get("relative_improvement_pct")])
            lines.append(f"### {title}"); lines.append(""); lines.append(md_table(["Patrón","Error test % altura","Mediana","p95","Baseline","Mejora %"],rows)); lines.append(""); lines.append(f"Capacidad: `{data.get('capability')}`; criterio: {data.get('criterion')}."); lines.append("")
    # Upscaled
    r=by.get("Upscaled Raphael",{}); data=r.get("data",{}) if r.get("exists") else {}
    if data:
        c=data.get("comparison_RTMW_original_vs_upscaled",{}); o=c.get("original_23pts",{}); u=c.get("upscaled_23pts",{}); b=data.get("bone_ratio_compatibility",{}); ob=b.get("original_recomputed",{}); ub=b.get("upscaled",{}); lines.append("### Evaluación del vídeo Raphael escalado (derivado IA)"); lines.append(""); lines.append(md_table(["Métrica","Original","Escalado"],[["Detecciones/personas",data.get("landmarks",{}).get("detected_persons_total"),data.get("landmarks",{}).get("detected_persons_total")],["Válidas≥0,50 de23 medio",o.get("mean_valid_ge_0_50"),u.get("mean_valid_ge_0_50")],["Score medio",o.get("score_mean"),u.get("score_mean")],["Ratio longitud mediano vs rig",ob.get("median"),ub.get("median")],["Ratio p95",ob.get("p95"),ub.get("p95")]])); lines.append(""); lines.append(f"Dictamen: `{data.get('verdict')}`. Es derivado visual, no nueva verdad anatómica."); lines.append("")
    lines.append("## Cadena reciente T3-RGB: observacion, fusion, solver y cuerpo"); lines.append("")
    u=by.get("Estado unificado",{}).get("data",{}).get("summary",{}); f=by.get("Fusion R2",{}).get("data",{}).get("summary",{}); so=by.get("Solver align",{}).get("data",{}); ag=so.get("aggregate",{}); props=by.get("PROP 2D",{}).get("data",{}); est=by.get("EST 2D",{}).get("data",{}); snu=by.get("Sapiens2 nude",{}).get("data",{}); b2=by.get("BODY2 calibrado",{}).get("data",{}); pmp=by.get("Pointmap probe",{}).get("data",{})
    lines.append(f"- **Estado unificado:** {u.get('total_detections')} detecciones, {u.get('total_silhouettes')} siluetas, {u.get('matched_detections')} emparejamientos uno-a-uno; {u.get('unmatched_detections')} detecciones sin evidencia densa de silueta.")
    lines.append(f"- **Fusion multimodal:** A_dual_limpia={f.get('categories',{}).get('A_dual_limpia')}, B_solo_landmarks={f.get('categories',{}).get('B_solo_landmarks')}, C_dual_dudosa={f.get('categories',{}).get('C_dual_dudosa')}. Son categorias heuristica de observacion, no pose validada.")
    lines.append(f"- **Solver de alineacion:** {ag.get('n_cases')} paneles; IoU {ag.get('before_mean_iou')} -> {ag.get('after_mean_iou')}; error landmarks {ag.get('before_mean_landmark_error_px')} -> {ag.get('after_mean_landmark_error_px')} px. Dictamen {so.get('verdict')}; forma y rotaciones internas fijas, no valida3D.")
    lines.append(f"- **Propiedades2D:** {props.get('n_observations')} observaciones A con longitudes y anchuras locales; ratios inestables por vista/pose en su mayoria. **EST:** grupos repetidos={est.get('groups_by_video_frame',{}).get('n_groups_size3')}; solo muslo/pierna de landmarks pasa la criba, tronco/pierna estable intra-Raphael pero no entre dominios.")
    lines.append(f"- **Sapiens2:** segmentacion por partes disponible en local CPU; **SNU:** {snu.get('n_usable_poses')}/8 poses sin ropa con torso, brazo y pierna observables. **BODY2:** anchuras calibradas al nucleo; cobertura agregada="+str(sum(x.get('new_width_valid',0) for x in b2.get('summary',{}).values()))+" de partes presentes; dispersion alta, observaciones candidatas.")
    lines.append(f"- **Pointmap:** {len(pmp.get('poses',[]))} poses sin ropa procesadas en CPU; profundidad densa finita. El rango Z por parte incluye la pose (no es espesor ni circunferencia); util como senal para secciones locales futuras.")
    lines.append(""); lines.append("**Lectura de la cadena:** hay una cadena tecnica local de observacion multimodal y una senal de profundidad; **no hay aun morphs aplicados, forma3D validada ni estimacion de proporciones reales**. La regla de producto sigue: cuerpo adulto sin ropa -> detalles -> vestir;los datos vestidos (PROP/EST) son del contorno vestido,no anatomia bajo tela. Los PASA de esta seccion son de ejecucion/cobertura,no de suficiencia de producto."); lines.append("")
    lines.append("### Launcher de barridos: estado de uso")
    lines.append("")
    lines.append("Estas pasadas fueron sondas deterministas de una sola ejecucion/validacion y **no usaron** `tools/trazo_local_sweep.py`; el unico sweep registrado es el selftest sintetico. El launcher no se usa para simulacros ni se presenta como integrado: su siguiente uso sera un barrido real con config y worker predeclarados (p.ej. `DT>=k*DTmax` / calibracion de secciones),presupuesto,ranking por validacion y test final. Hasta entonces su estado es **INFRA_DISPONIBLE_NO_USADA_EN_T3_REAL**."); lines.append("")
    sweeps=[]
    for sp in sorted((V/"sweeps").glob("*/*/SWEEP_INDEX.json")) if (V/"sweeps").exists() else []:
        try:
            sj=json.loads(sp.read_text(encoding="utf-8")); sweeps.append({"path":str(sp.relative_to(ROOT)).replace('\\','/'),"run_id":sj.get("run_id"),"verdict":sj.get("verdict"),"planned":sj.get("planned_trials"),"processed":sj.get("processed_trials",sj.get("executed_or_resumed")),"trials":len(sj.get("trials",[])),"selected":(sj.get("selected_by_validation") or {}).get("trial_id"),"final_value":sj.get("final_value"),"acceptance":sj.get("final_acceptance_passed")})
        except Exception as ex: sweeps.append({"path":str(sp.relative_to(ROOT)).replace('\\','/'),"error":str(ex)})
    tool_paths=["tools/trazo_rgb_informe_local.py","tools/trazo_local_sweep.py","tools/test_local_infra_t3rgb.py","tools/trazo_local_sweep_selftest_worker.py","tools/configs/sweep_selftest.json"]; tools_hashes={p:sha(ROOT/p) for p in tool_paths if (ROOT/p).exists()}
    lines.append("## Barridos locales registrados"); lines.append("")
    if sweeps:
        sr=[[x.get("run_id") or Path(x["path"]).parent.name,x.get("verdict") or x.get("error"),f"{x.get('planned')} plan/{x.get('trials')} reg/{x.get('processed')} proc",x.get("selected") or "—",x.get("final_value") if x.get("final_value") is not None else "—",x.get("acceptance"),f"`{x['path']}`"] for x in sweeps]; lines.append(md_table(["Run","Dictamen","Cobertura","Seleccionado","Test final","Acepta","Índice"],sr)); lines.append(""); lines.append("Los barridos de autoprueba son sintéticos y **no** son evidencia de capacidad anatómica; su dictamen sólo concierne al criterio configurado."); lines.append("")
    else: lines.append("No hay `SWEEP_INDEX.json` locales."); lines.append("")
    lines.append("## Hashes de herramientas de infraestructura"); lines.append(""); lines.append(md_table(["Archivo","SHA-256"],[[f"`{k}`",f"`{v}`"] for k,v in tools_hashes.items()])); lines.append("")
    lines.append("## Lectura consolidada"); lines.append(""); lines.append("- **R0/R0b/R0c/R2:** observaciones extraídas y auditadas; cobertura de silueta densa todavía parcial (ver R2a/R2b). R0c añade candidatos, no los adopta automáticamente; cara archivada."); lines.append("- **R1c guiado por landmarks:** similitud, subconjuntos, compatibilidad de longitudes y calibración de sesgo no superan la puerta → **NO SUFICIENTE** como pose real directa."); lines.append("- **R1d-a:** la firma de silueta real no coincide con T3 en reposo; no se abre optimización ciega."); lines.append("- **R1e-a:** hay correlación útil en landmarks reales casi estáticos (`UTIL_PRELIMINAR`, oclusión simulada,2D)."); lines.append("- **R1e-b1:** histórico **INVALIDADO** por fuga de normalización (usaba ocultas)."); lines.append("- **R1e-b2/R1e-b3:** con normalización sólo visible y retención, ≈14–16 % (MLP) y ≈18–26 % (Transformer) de error; no cumplen≤5 % → **NO DEMOSTRADO**. La línea sintética pequeña se pausa."); lines.append("- **R3 estimación de proporciones/morphs:** **BLOQUEADO**. No hay estimación de tamaño ni promedio de tamaños como resultado. Para continuar pose real hace falta un salto de datos/calibración (banco realista observado por RTMW o captura controlada), no otro ajuste menor."); lines.append(""); lines.append("## Trazabilidad e integridad"); lines.append(""); tr=[[r["id"],"OK" if r.get("hash_ok") else "DESALINEADO/FALTA",(r.get("hash_actual") or "")[:16],r.get("source","")] for r in records]; lines.append(md_table(["ID","Hash del artefacto vs validación","SHA256 actual (16)","Artefacto"],tr)); lines.append(""); lines.append(f"T3 SHA256: `{t3hash}`; esperado `{EXPECTED_T3}`; `measurement_fit={mf}`."); lines.append(""); lines.append("## Reproducción local"); lines.append(""); lines.append("```powershell"); lines.append("python tools/trazo_rgb_informe_local.py"); lines.append("# o con el Python gestionado:"); lines.append("& 'C:\\Users\\Jesus\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\python\\python.exe' tools/trazo_rgb_informe_local.py"); lines.append("```"); lines.append(""); lines.append("El script sólo lee evidencias locales y reescribe este informe y su índice JSON. Para reejecutar los análisis fuente se usan los scripts de `tools/` documentados en cada reporte de pasada; no se lanzan aquí para no repetir cómputo pesado ni red."); lines.append("")
    OUTDOC.write_text("\n".join(lines),encoding="utf-8"); idx={"schema":"trazo.t3_rgb_v2.informe_local/1","generated_at_utc":now,"generator":"tools/trazo_rgb_informe_local.py","markdown":str(OUTDOC.relative_to(ROOT)).replace('\\','/'),"t3_sha256":t3hash,"t3_expected":EXPECTED_T3,"t3_hash_ok":t3hash==EXPECTED_T3,"measurement_fit":mf,"all_hashes_ok":bool(valid_hashes and t3hash==EXPECTED_T3),"all_validations_consistent":bool(all_consistent),"measurement_fit_ok":mf is False,"tools":tools_hashes,"sweeps":sweeps,"stage_count":len(records),"stages":[{"id":r["id"],"label":r["label"],"exists":r.get("exists"),"result":r.get("result"),"checks_passed":r.get("checks_passed"),"checks_total":r.get("checks_total"),"verdict":r.get("verdict"),"hash_ok":r.get("hash_ok"),"validation":r.get("validation"),"source":r.get("source")} for r in records]}
    final_ok=bool(valid_hashes and all_consistent and t3hash==EXPECTED_T3 and mf is False)
    try:
        from trazo_notificacion import notify_report_ready
        idx["notification"]=notify_report_ready(title="Trazo - informe local listo",message=f"Informe listo: {len(records)} etapas; hashes={'OK' if idx['all_hashes_ok'] else 'REVISAR'}; consistencia={'OK' if idx['all_validations_consistent'] else 'REVISAR'}; measurement_fit={mf}",report_path=OUTDOC,kind="informe_listo",status="OK" if final_ok else "REVISAR",exit_code=0 if final_ok else 1,summary={"stage_count":len(records),"all_hashes_ok":idx["all_hashes_ok"],"all_validations_consistent":idx["all_validations_consistent"],"t3_hash_ok":idx["t3_hash_ok"],"measurement_fit":mf,"json":str(OUTJSON.relative_to(ROOT)).replace('\\','/')})
    except Exception as ex:
        idx["notification"]={"error":repr(ex)}
    OUTJSON.write_text(json.dumps(idx,ensure_ascii=False,indent=2),encoding="utf-8"); print("INFORME_LOCAL_OK",json.dumps({"markdown":str(OUTDOC),"json":str(OUTJSON),"stages":len(records),"all_hashes_ok":idx["all_hashes_ok"],"all_validations_consistent":idx["all_validations_consistent"],"t3_hash_ok":idx["t3_hash_ok"],"measurement_fit":mf},ensure_ascii=False)); return 0 if (valid_hashes and all_consistent and t3hash==EXPECTED_T3 and mf is False) else 1
if __name__=="__main__": raise SystemExit(main())
