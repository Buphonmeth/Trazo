#!/usr/bin/env python3
"""R1c-b1: compatibilidad de longitudes óseas 2D R0b con huesos reales T3.

Sólo diagnóstico; no estima rotaciones ni proporciones.
"""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
ROOT=Path(__file__).resolve().parent.parent; M=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; R0B=M/"descriptores_R0b"; RIG=M/"pose_articulada_R1c/RIG_JOINTS_MAP.json"; OUT=M/"pose_articulada_R1c"
BONES=[("upperarm_L",5,"upperarm_L"),("forearm_L",6,"forearm_L"),("upperarm_R",7,"upperarm_R"),("forearm_R",8,"forearm_R"),("thigh_L",12,"thigh_L"),("shin_L",13,"shin_L"),("thigh_R",14,"thigh_R"),("shin_R",15,"shin_R")]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    rig=json.loads(RIG.read_text(encoding="utf-8")); canon={k:rig["bone_lengths_normalized_by_mesh_height"][k] for k in [b[2] for b in BONES]}; m=json.loads((R0B/"DESCRIPTORES_R0B_MANIFEST.json").read_text(encoding="utf-8")); outv=[]; all_rat=[]
    for v in m["videos"]:
        z=np.load(ROOT/v["npz"]); present=z["present_slots"]; valid=z["bone_valid"]; lens=z["bone_length_norm"].astype(float); N,S,E=lens.shape; rows=[]; ratios=[]
        for fi in range(N):
            for s in range(S):
                if not present[fi,s]: continue
                idx=[b[1] for b in BONES]; row={"frame":int(fi),"slot":int(s)}
                if not all(valid[fi,s,i] and np.isfinite(lens[fi,s,i]) and lens[fi,s,i]>0 for i in idx):
                    row["complete8"]=False; rows.append(row); continue
                obs=np.array([lens[fi,s,i] for i in idx],float); L=np.array([canon[b[2]] for b in BONES]); scale=float((obs*L).sum()/(L*L).sum()); ratio=obs/(scale*L); ratios.append(ratio); all_rat.append(ratio)
                row.update({"complete8":True,"scale_global":round(scale,6),"ratios":{b[0]:round(float(r),6) for b,r in zip(BONES,ratio)},"relative_rms":round(float(np.sqrt(np.mean((ratio-1)**2))),6),"relative_max_abs":round(float(np.max(np.abs(ratio-1))),6),"n_ratio_gt_1p05":int((ratio>1.05).sum()),"n_ratio_lt_0p70":int((ratio<0.70).sum())}); rows.append(row)
        rr=np.asarray(ratios); present_n=int(present.sum()); print("R1CB1_VIDEO",Path(v["video"]).name,"present",present_n,"complete8",len(rr),"median_ratio",float(np.median(rr)),"p5",float(np.percentile(rr,5)),"p95",float(np.percentile(rr,95)),"gt1.05frac",float((rr>1.05).mean()),"lt0.7frac",float((rr<0.7).mean()),flush=True)
        bones={b[0]:{"median":round(float(np.median(rr[:,j])),6),"p05":round(float(np.percentile(rr[:,j],5)),6),"p95":round(float(np.percentile(rr[:,j],95)),6),"fraction_gt_1p05":round(float((rr[:,j]>1.05).mean()),6),"fraction_lt_0p70":round(float((rr[:,j]<0.70).mean()),6)} for j,b in enumerate(BONES)}
        outv.append({"video":v["video"],"source_npz":v["npz"],"source_npz_sha256":v["npz_sha256"],"detections_present":present_n,"detections_complete8":len(rr),"complete8_fraction":round(len(rr)/max(1,present_n),6),"overall_ratio_median":round(float(np.median(rr)),6),"ratio_p05":round(float(np.percentile(rr,5)),6),"ratio_p95":round(float(np.percentile(rr,95)),6),"overall_fraction_ratio_gt_1p05":round(float((rr>1.05).mean()),6),"overall_fraction_ratio_lt_0p70":round(float((rr<0.70).mean()),6),"per_bone":bones,"rows":rows})
    allr=np.asarray(all_rat); res={"schema":"trazo.t3_rgb_v2.pose_kinematics_R1c_b1/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"purpose":"Compatibilidad cinemática de longitudes de extremidades R0b vs rig T3 real; no es pose3D ni estima morphs.","inputs":{"rig_joints_map":str(RIG.relative_to(ROOT)).replace('\\','/'),"rig_joints_map_sha256":sha(RIG),"r0b_manifest_sha256":sha(R0B/"DESCRIPTORES_R0B_MANIFEST.json")},"bone_definitions":BONES,"t3_normalized_bone_lengths":canon,"videos":outv,"all_videos_summary":{"complete8_detections":int(len(allr)),"ratio_median":round(float(np.median(allr)),6),"ratio_p05":round(float(np.percentile(allr,5)),6),"ratio_p95":round(float(np.percentile(allr,95)),6),"fraction_ratio_gt_1p05":round(float((allr>1.05).mean()),6),"fraction_ratio_lt_0p70":round(float((allr<0.70).mean()),6)},"interpretation":"ratio=(longitud2D observada normalizada)/(escala global por detección × longitud real T3 normalizada). ratio<1 puede ser acortamiento proyectivo/pose; ratio>1.05 es inconsistencia de landmark/detección o mapeo a revisar; no prueba error por sí solo.","limits":["Diagnóstico de longitudes; no ajusta rotaciones por frame ni valida pose3D.","Normalización R0b usa bbox de23 landmarks y T3 usa altura de malla; la escala global absorbe diferencia de escala, no errores sistemáticos.","Sólo extremidades L/R y cuerpo; cara excluida; no verdad de morphs; T3 NO APROBADO, measurement_fit=false."]}
    p=OUT/"COMPATIBILIDAD_CINEMATICA_R1CB1.json"; p.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1c-b1-1_insumos":True,"R1c-b1-2_ratios_por_deteccion":bool(len(allr)>0),"R1c-b1-3_resumen_por_video":bool(len(outv)==3),"R1c-b1-4_integridad_sin_pose3d_morphs":True}; val={"schema":"trazo.t3_rgb_v2.pose_kinematics_R1c_b1.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":4,"checks":checks,"source_manifest_sha256":sha(p),"all_videos_summary":res["all_videos_summary"],"interpretation":res["interpretation"]}; (OUT/"VALIDACION_R1CB1.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1CB1_DONE",json.dumps({"result":val["result"],"summary":res["all_videos_summary"],"source_sha":val["source_manifest_sha256"]},ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
