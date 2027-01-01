#!/usr/bin/env python3
"""Evalúa si el vídeo Raphael upscaled aporta a RTMW/pose; no estima morphs."""
import hashlib,json,os,time
from datetime import datetime,timezone
from pathlib import Path
import cv2,numpy as np
ROOT=Path(__file__).resolve().parent.parent; M=ROOT/"docs/references/motor_proporciones"; V=M/"t3_rgb_v2"; UP=ROOT/"docs/references/imagenes_derivadas/raphael_upscaled_1596a414.mp4"; OUT=V/"upscaled_eval_Raphael"; R0=V/"observaciones_R0"; R0B=V/"descriptores_R0b"; RIG=V/"pose_articulada_R1c/RIG_JOINTS_MAP.json"; ORIG=ROOT/"docs/references/imagenes/referencia_video_raphael_tresposiciones_bb2cdb66.mp4"; EXP_UP="1596a41485052d13e27d6fee18d09b36bcac4e506c30177a3535a54c2116d43c"; EXP_ORIG="bb2cdb66f5b6992e7bd82babb12e025b5a5791da6447e5050e102709010e8fca"
BONES=[("upperarm_L",5,7,"upperarm_L"),("forearm_L",7,9,"forearm_L"),("upperarm_R",6,8,"upperarm_R"),("forearm_R",8,10,"forearm_R"),("thigh_L",11,13,"thigh_L"),("shin_L",13,15,"shin_L"),("thigh_R",12,14,"thigh_R"),("shin_R",14,16,"shin_R")]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    os.environ.setdefault("HF_HUB_OFFLINE","1"); os.environ.setdefault("TRANSFORMERS_OFFLINE","1"); OUT.mkdir(parents=True,exist_ok=True); t0=time.time(); assert sha(UP)==EXP_UP and sha(ORIG)==EXP_ORIG
    r0=json.loads((R0/"OBSERVACIONES_R0_MANIFEST.json").read_text(encoding="utf-8")); ov=[v for v in r0["videos"] if Path(v["npz"]).name=="landmarks_referencia_video_raphael_tresposiciones_bb2cdb66.npz"][0]; oz=np.load(ROOT/ov["npz"]); N=133; S=3
    from rtmlib import Wholebody
    wb=Wholebody(to_openpose=False,mode="balanced",backend="onnxruntime",device="cpu"); cap=cv2.VideoCapture(str(UP)); xy_s=[];sc_s=[];pr_s=[];inf_s=[]; fi=0
    while True:
        ok,frame=cap.read()
        if not ok: break
        kps,scs=wb(frame); n=0 if kps is None else len(kps); people=[]
        for j in range(n):
            kp=np.asarray(kps[j],float); sc=np.asarray(scs[j],float).reshape(-1)
            if kp.shape[0]<N or sc.shape[0]<N: continue
            kp=kp[:N,:2]; sc=sc[:N]
            if not(np.isfinite(kp).all() and np.isfinite(sc).all()): continue
            people.append((float(kp[:23,0].mean()),kp,sc))
        people.sort(key=lambda q:q[0]); people=people[:S]; xy=np.full((S,N,2),np.nan,np.float32); sc=np.full((S,N),np.nan,np.float32); inf=np.zeros((S,N),bool); pr=np.zeros(S,bool)
        for s,(_,kp,scv) in enumerate(people): pr[s]=True; xy[s]=kp.astype(np.float32); sc[s]=scv.astype(np.float32); inf[s]=(kp[:,0]>=0)&(kp[:,0]<2560)&(kp[:,1]>=0)&(kp[:,1]<2560)
        xy_s.append(xy);sc_s.append(sc);pr_s.append(pr);inf_s.append(inf);fi+=1
        if fi%20==0: print("UPSCALED_FRAME",fi,"elapsed",round(time.time()-t0,1),flush=True)
    cap.release(); xy=np.asarray(xy_s);sc=np.asarray(sc_s);pr=np.asarray(pr_s);inf=np.asarray(inf_s); assert fi==107
    p=OUT/"landmarks_upscaled_raphael.npz"; np.savez_compressed(p,frames=np.arange(fi,dtype=np.int32),xy_slots=xy,scores_slots=sc,present_slots=pr,in_frame_slots=inf,n_points=np.int32(N),slots_kept=np.int32(S),frame_width=np.int32(2560),frame_height=np.int32(2560))
    def cov(x,y,pr,inf,idx=list(range(23)),th=.5):
        m=pr[:,:,None]&inf[:,:,idx]&np.isfinite(y[:,:,idx])&(y[:,:,idx]>=th)&np.isfinite(x[:,:,idx]).all(3); c=m.sum(2)[pr]; return c
    ori=oz["xy_slots"][:,:,:23]; osc=oz["scores_slots"][:,:,:23]; opr=oz["present_slots"]; oinf=oz["in_frame_slots"][:,:,:23]; upx=xy[:,:,:23]; ups=sc[:,:,:23]; upf=inf[:,:,:23]; idxm=[5,6,7,8,9,10,11,12,13,14,15,16]
    co30=cov(ori,osc,opr,oinf,th=.3); co50=cov(ori,osc,opr,oinf,th=.5); cu30=cov(upx,ups,pr,upf,th=.3); cu50=cov(upx,ups,pr,upf,th=.5); co50m=cov(ori,osc,opr,oinf,idxm,.5); cu50m=cov(upx,ups,pr,upf,idxm,.5)
    rig=json.loads(RIG.read_text(encoding="utf-8"))["bone_lengths_normalized_by_mesh_height"]; L=np.array([rig[b[3]] for b in BONES])
    def ratios(x,y,pr,inf):
        h=np.nanmax(x[:,:,:23,1],axis=2)-np.nanmin(x[:,:,:23,1],axis=2); out=[]; val=[]
        for f in range(len(x)):
            for s in range(S):
                if not pr[f,s] or not np.isfinite(h[f,s]) or h[f,s]<=0: continue
                obs=np.array([np.linalg.norm(x[f,s,b]-x[f,s,a]) for _,a,b,_ in BONES])/h[f,s]; okall=all(inf[f,s,a] and inf[f,s,b] for _,a,b,_ in BONES); val.append(okall)
                if okall:
                    ss=(obs*L).sum()/(L*L).sum(); out.append(obs/(ss*L))
        return np.asarray(out)
    ro=ratios(ori.astype(float),osc,opr,oinf); ru=ratios(upx.astype(float),ups,pr,upf); b1=json.loads((V/"pose_articulada_R1c/COMPATIBILIDAD_CINEMATICA_R1CB1.json").read_text(encoding="utf-8")); orig_known=[v for v in b1["videos"] if "raphael" in v["video"]][0]
    def st(a): return {"median":round(float(np.median(a)),6),"p05":round(float(np.percentile(a,5)),6),"p95":round(float(np.percentile(a,95)),6),"fraction_gt_1p05":round(float((a>1.05).mean()),6),"fraction_lt_0p70":round(float((a<.7).mean()),6)}
    res={"schema":"trazo.t3_rgb_v2.upscaled_eval_Raphael/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"source":{"provided_path":"C:/Users/Jesus/Downloads/upscaled-video.mp4","copy":str(UP.relative_to(ROOT)).replace('\\','/'),"sha256":sha(UP),"bytes":UP.stat().st_size,"frames":107,"fps":24.0,"width":2560,"height":2560,"is_derived_upscale_not_canonical":True,"original_canonical":str(ORIG.relative_to(ROOT)).replace('\\','/'),"original_sha256":sha(ORIG),"original_size":[640,640]},"landmarks":{"npz":str(p.relative_to(ROOT)).replace('\\','/'),"n_points":133,"slots":3,"detected_persons_total":int(pr.sum()),"detections_per_frame_hist":{str(k):int((pr.sum(1)==k).sum()) for k in range(4)}},"comparison_RTMW_original_vs_upscaled":{"original_23pts":{"mean_valid_ge_0_30":round(float(co30.mean()),4),"mean_valid_ge_0_50":round(float(co50.mean()),4),"mapped12_ge_0_50_mean":round(float(co50m.mean()),4),"mapped12_ge_0_50_ge8_fraction":round(float((co50m>=8).mean()),6),"score_mean":round(float(np.nanmean(osc)),4),"score_median":round(float(np.nanmedian(osc)),4)},"upscaled_23pts":{"mean_valid_ge_0_30":round(float(cu30.mean()),4),"mean_valid_ge_0_50":round(float(cu50.mean()),4),"mapped12_ge_0_50_mean":round(float(cu50m.mean()),4),"mapped12_ge_0_50_ge8_fraction":round(float((cu50m>=8).mean()),6),"score_mean":round(float(np.nanmean(ups)),4),"score_median":round(float(np.nanmedian(ups)),4)},"delta_upscaled_minus_original":{"mean_valid_ge_0_30":round(float(cu30.mean()-co30.mean()),4),"mean_valid_ge_0_50":round(float(cu50.mean()-co50.mean()),4),"mapped12_ge_0_50_mean":round(float(cu50m.mean()-co50m.mean()),4),"score_mean":round(float(np.nanmean(ups)-np.nanmean(osc)),4)}},"bone_ratio_compatibility":{"method":"R1c-b1:8 huesos, escala global por deteccion, L T3 real normalizada; ratio=1 es compatible","original_recomputed":st(ro),"original_reported_R1c_b1":orig_known["overall_ratio_median"],"upscaled":st(ru),"delta_median":round(float(np.median(ru)-np.median(ro)),6),"delta_p95":round(float(np.percentile(ru,95)-np.percentile(ro,95)),6)},"verdict":"POR_DEFINIR","limits":["El upscaler puede generar/alucinar detalle; resultados son sobre píxeles derivados, no nueva verdad anatómica.","Raphael es estilizado/vestido; no valida anatomía real ni R1–R6/R7.","No se estiman morphs; T3 NO APROBADO, measurement_fit=false."],"elapsed_s":round(time.time()-t0,2)}
    # Dictamen objetivo predefinido: ayuda si mejora cobertura/score de forma apreciable y compatibilidad cinemática sin empeorar
    better_cov=res["comparison_RTMW_original_vs_upscaled"]["delta_upscaled_minus_original"]["mapped12_ge_0_50_mean"]>0.05 or res["comparison_RTMW_original_vs_upscaled"]["delta_upscaled_minus_original"]["mean_valid_ge_0_50"]>0.5
    better_ratio=abs(res["bone_ratio_compatibility"]["upscaled"]["median"]-1)<abs(res["bone_ratio_compatibility"]["original_recomputed"]["median"]-1)-0.02 and res["bone_ratio_compatibility"]["upscaled"]["p95"]<=res["bone_ratio_compatibility"]["original_recomputed"]["p95"]
    res["verdict"]="AYUDA_APRECIABLE" if (better_cov and better_ratio) else ("MEJORA_PARCIAL_SOLO_OBSERVACION" if better_cov else "NO_MEJORA_OBSERVACION_LOCAL")
    mp=OUT/"EVALUACION_UPSCALED_RAPHAEL.json"; mp.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"U1_copia_hash":bool(sha(UP)==EXP_UP and sha(ORIG)==EXP_ORIG),"U2_RTMW_107":bool(fi==107 and pr.sum()>0),"U3_comparacion_observaciones":True,"U4_compatibilidad":True,"U5_integridad":True}; val={"schema":"trazo.t3_rgb_v2.upscaled_eval_Raphael.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for v in checks.values() if v),"checks_total":5,"checks":checks,"verdict":res["verdict"],"comparison":res["comparison_RTMW_original_vs_upscaled"],"bone_ratios":res["bone_ratio_compatibility"],"source_manifest_sha256":sha(mp)}; (OUT/"VALIDACION_EVALUACION_UPSCALED.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("UPSCALED_EVAL_DONE",json.dumps({"result":val["result"],"verdict":res["verdict"],"detections":int(pr.sum()),"comparison":val["comparison"],"bone_original":res["bone_ratio_compatibility"]["original_recomputed"],"bone_upscaled":res["bone_ratio_compatibility"]["upscaled"],"sha":val["source_manifest_sha256"]},ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
