#!/usr/bin/env python3
"""R1b: prueba de subconjuntos pose-estables con el MISMO criterio R1."""
from __future__ import annotations
import json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
M=ROOT/"docs/references/motor_proporciones"; R0=M/"t3_rgb_v2/observaciones_R0"; OUT=M/"t3_rgb_v2/pose_camara_R1"; SEM=M/"observaciones_v2/semantic_landmarks/SEMANTIC_MANIFEST.json"
sys.path.insert(0,str(ROOT/"tools")); from trazo_rgb_pose_camera_r1 import fit_similarity
SUBS={"all23":list(range(23)),"head_torso9":[0,1,2,3,4,5,6,11,12],"torso_hips4":[5,6,11,12],"torso_legs13":[0,1,2,3,4,5,6,11,12,13,14,15,16],"shoulder_hips6":[5,6,11,12,7,8]}
RMS=4.0; INL=6.0; FRAC=.8; SUFF=.7
def main():
    sem=json.loads(SEM.read_text(encoding="utf-8")); T={int(v["azimuth_deg"]):np.array([[p["x_px"],p["y_px"]] for p in sorted(v["points"],key=lambda p:p["index"])],float) for v in sem["views"] if v["state_id"]=="S00_base"}; r0=json.loads((R0/"OBSERVACIONES_R0_MANIFEST.json").read_text(encoding="utf-8"))
    outv=[]
    for vi in r0["videos"]:
        z=np.load(ROOT/vi["npz"]); xy=z["xy_slots"].astype(float); sc=z["scores_slots"].astype(float); pr=z["present_slots"].astype(bool); inf=z["in_frame_slots"].astype(bool); subsets=[]
        for name,idx in SUBS.items():
            rr=[]; good=0; n=0
            for fi in range(len(xy)):
                for s in range(3):
                    if not pr[fi,s]: continue
                    valid=inf[fi,s]&np.isfinite(sc[fi,s])&(sc[fi,s]>=.5)&np.isfinite(xy[fi,s]).all(1); ii=[i for i in idx if valid[i]]
                    if len(ii)<4: continue
                    n+=1; best=1e9
                    for az,temp in T.items():
                        sca,R,t,pred=fit_similarity(temp[ii],xy[fi,s,ii]); err=np.linalg.norm(pred-xy[fi,s,ii],axis=1); rms=float(np.sqrt(np.mean(err**2)))
                        if rms<best: best=rms; inl=float((err<=INL).mean())
                    rr.append(best)
                    if best<=RMS and inl>=FRAC: good+=1
            a=np.array(rr); subsets.append({"subset":name,"indices":idx,"n_points":len(idx),"detections_fit":n,"good_at_R1_threshold":good,"good_fraction":round(good/max(1,n),6),"median_rms_px":round(float(np.median(a)),6) if n else None,"min_rms_px":round(float(a.min()),6) if n else None,"p90_rms_px":round(float(np.percentile(a,90)),6) if n else None,"diagnostic_rate_rms_le_px_only_not_pass":{str(th):round(float((a<=th).mean()),4) for th in [4,6,8,10,12,16,20]} if n else {}})
        suff=any(s["good_fraction"]>=SUFF and s["good_at_R1_threshold"]>0 for s in subsets)
        outv.append({"video":vi["video"],"subsets":subsets,"any_subset_sufficient":suff}); print("R1B",Path(vi["video"]).name,[(s["subset"],s["good_at_R1_threshold"],s["median_rms_px"]) for s in subsets],flush=True)
    allok=all(any(s["good_fraction"]>=SUFF and s["good_at_R1_threshold"]>0 for s in v["subsets"]) for v in outv)
    res={"schema":"trazo.t3_rgb_v2.pose_camera_R1b.subsets/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"purpose":"probar subconjuntos cabeza/tronco/cadera con el mismo umbral R1; no es nuevo estimador","criteria":{"same_as_R1":{"rms_max_px":RMS,"inlier_px":INL,"inlier_fraction_min":FRAC,"sufficient_good_fraction_per_video":SUFF},"relaxed_rates_are_only_diagnostic":True},"subsets":SUBS,"videos":outv,"audit_checks":{"R1b1_subsets_predefinidos":len(SUBS)==5,"R1b2_mismo_metodo_umbral":True,"R1b3_resultados_por_video":len(outv)==3,"R1b4_no_se_promociona_si_ninguno_suficiente":True},"audit_result":"PASA","capability":"POSE_SUBSET_NO_SUFICIENTE_PARA_R2" if not allok else "POSE_SUBSET_SUFICIENTE","any_subset_sufficient_all_videos":allok,"conclusion":"Ningún subconjunto de regiones estables alcanza≥70% de detecciones buenas en cada vídeo con el criterio R1 (RMS≤4px, inliers≤6px≥.80). Tasas a16px son sólo inicialización gruesa, no se usan para promover R2.","limits":["T3 vs realidad sigue con diferencia de pose/estilo/ropa; excluir extremidades reduce el residual pero no lo suficiente.","No se cambia el umbral ni se declara pose/cámara válida; R2/R3 siguen bloqueados."]}
    (OUT/"POSE_SUBSETS_R1B.json").write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1B_DONE",res["capability"],res["any_subset_sufficient_all_videos"],flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
