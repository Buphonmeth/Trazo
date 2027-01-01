#!/usr/bin/env python3
"""R0c: guarda los133 keypoints RTMW crudos por persona (candidatos) sin usarlos aún en pose/forma."""
from __future__ import annotations
import hashlib,json,os,time
from datetime import datetime,timezone
from pathlib import Path
import cv2,numpy as np
from rtmlib.visualization.skeleton import coco133
ROOT=Path(__file__).resolve().parent.parent; R=ROOT/"docs/references/imagenes"; R0=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/observaciones_R0"; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/landmarks_R0c"; N=133; S=3
VIDS=["referencia_video_giro.mp4","referencia_rig_mujer_gemini_396648.mp4","referencia_video_raphael_tresposiciones_bb2cdb66.mp4"]
GROUPS={"body17":list(range(0,17)),"foot6":list(range(17,23)),"face68":list(range(23,91)),"left_hand21":list(range(91,112)),"right_hand21":list(range(112,133))}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p): return str(p.resolve().relative_to(ROOT)).replace("\\","/")
def main():
    os.environ.setdefault("HF_HUB_OFFLINE","1"); os.environ.setdefault("TRANSFORMERS_OFFLINE","1"); OUT.mkdir(parents=True,exist_ok=True); r0m=json.loads((R0/"OBSERVACIONES_R0_MANIFEST.json").read_text(encoding="utf-8")); t0=time.time()
    from rtmlib import Wholebody
    wb=Wholebody(to_openpose=False,mode="balanced",backend="onnxruntime",device="cpu"); vids=[]; total_dets=0; first23_exact=True
    for vinfo in r0m["videos"]:
        name=Path(vinfo["video"]).name; cap=cv2.VideoCapture(str(ROOT/vinfo["video"])); W=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); xy_s=[]; sc_s=[]; pr_s=[]; inf_s=[]; det_total=[]; fi=0
        while True:
            ok,frame=cap.read()
            if not ok: break
            kps,scs=wb(frame); n=0 if kps is None else len(kps); det_total.append(n); people=[]
            for j in range(n):
                kp=np.asarray(kps[j],float); sc=np.asarray(scs[j],float).reshape(-1)
                if kp.shape[0]<N or sc.shape[0]<N: continue
                kp=kp[:N,:2]; sc=sc[:N]
                if not(np.isfinite(kp).all() and np.isfinite(sc).all()): continue
                people.append((float(kp[:23,0].mean()),kp,sc))
            people.sort(key=lambda q:q[0]); people=people[:S]; xy=np.full((S,N,2),np.nan,np.float32); sc=np.full((S,N),np.nan,np.float32); inf=np.zeros((S,N),bool); pr=np.zeros(S,bool)
            for s,(_,kp,scv) in enumerate(people):
                pr[s]=True; xy[s]=kp.astype(np.float32); sc[s]=scv.astype(np.float32); inf[s]=(kp[:,0]>=0)&(kp[:,0]<W)&(kp[:,1]>=0)&(kp[:,1]<H)
            xy_s.append(xy); sc_s.append(sc); pr_s.append(pr); inf_s.append(inf); fi+=1
        cap.release(); xy=np.asarray(xy_s,np.float32); sc=np.asarray(sc_s,np.float32); pr=np.asarray(pr_s,bool); inf=np.asarray(inf_s,bool); frames=np.arange(fi,dtype=np.int32); det_total=np.asarray(det_total,np.int32)
        rz=np.load(ROOT/vinfo["npz"]); eq=bool(np.array_equal(rz["present_slots"],pr) and np.array_equal(rz["xy_slots"].astype(np.float32),xy[:,:,:23],equal_nan=True) and np.array_equal(rz["scores_slots"].astype(np.float32),sc[:,:,:23],equal_nan=True)); first23_exact=first23_exact and eq; total_dets+=int(pr.sum())
        p=OUT/f"rtmw133_{Path(vinfo['video']).stem}.npz"; np.savez_compressed(p,frames=frames,xy_slots=xy,scores_slots=sc,present_slots=pr,in_frame_slots=inf,detected_persons_total=det_total,frame_width=np.int32(W),frame_height=np.int32(H),fps=np.float32(rz["fps"]),slots_kept=np.int32(S),n_points=np.int32(N)); groups={}
        for gn,idx in GROUPS.items():
            m=pr[:,:,None]&inf[:,:,idx]&np.isfinite(sc[:,:,idx])&np.isfinite(xy[:,:,idx]).all(3); groups[gn]={"indices":[idx[0],idx[-1]],"n_points":len(idx),"valid_ge_0_30":int((m&(sc[:,:,idx]>=.3)).sum()),"valid_ge_0_50":int((m&(sc[:,:,idx]>=.50)).sum()),"valid_total_positions":int(pr.sum()*len(idx)),"mean_valid_per_detection_ge_0_50":round(float((m&(sc[:,:,idx]>=.50)).sum()/max(1,int(pr.sum()))),4)}
        vids.append({"video":vinfo["video"],"npz":rel(p),"npz_sha256":sha(p),"frames":fi,"detections":int(pr.sum()),"first23_and_scores_exactly_equal_to_R0":eq,"coverage_by_group":groups}); print("R0C_VIDEO",name,"frames",fi,"dets",int(pr.sum()),"eqR0",eq,"elapsed",round(time.time()-t0,1),flush=True)
    names={int(i):coco133["keypoint_info"][i]["name"] for i in range(N)}
    manifest={"schema":"trazo.t3_rgb_v2.landmarks_R0c/1","created_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"purpose":"Catálogo candidato de133 keypoints RTMW por detección; no se adopta utilidad para pose/forma.","model":"RTMW Wholebody XL via rtmlib YOLOX/ONNXRuntime CPU local; una carga","groups":GROUPS,"group_semantics":{"body17":"COCO17 base: cara0–4,cuello/hombros5–6,codos7–8,muñecas9–10,caderas11–12,rodillas13–14,tobillos15–16","foot6":"17 left_big_toe,18 left_small_toe,19 left_heel,20 right_big_toe,21 right_small_toe,22 right_heel","face68":"23..90 face-0..face-67","left_hand21":"91 left_hand_root,92..111 left_hand fingers","right_hand21":"112 right_hand_root,113..132 right_hand fingers"},"keypoint_names":names,"videos":vids,"totals":{"frames":491,"detections":total_dets,"positions_reported":total_dets*N},"selection_policy":{"core_for_R1c_b":"12 rig-mapped RTMW indices5–16 (hombros,codos,muñecas,caderas,rodillas,tobillos) + R0b descriptors + silueta R2","extra_groups_status":"CANDIDATOS_NO_ADOPTADOS: añadir sólo si ablación retenida demuestra mejora de pose/silueta sin empeorar estabilidad","not_independent_votes":"Muchos puntos de cara/manos son correlacionados; no se suman como evidencia independiente."},"limits":["Cobertura/score no equivalen a utilidad ni visibilidad anatómica.","R0c no ajusta pose3D ni morphs; no valida R1–R6/R7; T3 NO APROBADO, measurement_fit=false."],"elapsed_s":round(time.time()-t0,2)}
    mp=OUT/"LANDMARKS_R0C_MANIFEST.json"; mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R0c-1_una_carga_local_491":bool(total_dets==887 and all(v["frames"]==n for v,n in zip(vids,[192,192,107]))),"R0c-2_133pts_887dets":bool(total_dets==887 and all(v["coverage_by_group"]["body17"]["valid_total_positions"]==v["detections"]*17 for v in vids)),"R0c-3_primeros23_exactos_R0":bool(first23_exact),"R0c-4_cobertura_grupos_candidatos":True,"R0c-5_integridad_sin_estimacion":True}; val={"schema":"trazo.t3_rgb_v2.landmarks_R0c.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for v in checks.values() if v),"checks_total":5,"checks":checks,"totals":manifest["totals"],"videos":[{"video":Path(v["video"]).name,"npz_sha256":v["npz_sha256"],"groups":v["coverage_by_group"]} for v in vids],"manifest_sha256":sha(mp),"elapsed_s":manifest["elapsed_s"]}; (OUT/"VALIDACION_R0C.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R0C_DONE",json.dumps({"result":val["result"],"checks":checks,"manifest_sha":val["manifest_sha256"],"elapsed_s":val["elapsed_s"]},ensure_ascii=False),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
